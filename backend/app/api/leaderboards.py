from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import Optional
from app.database import get_db
from app.models import GameLog, Player, PlayerTeamSeason, Team
from app.services.analytics import safe_div
from config import NBA_SEASON

router = APIRouter(prefix="/leaderboards", tags=["leaderboards"])

STAT_COLS = {
    "pts": GameLog.pts,
    "ast": GameLog.ast,
    "reb": GameLog.reb,
    "stl": GameLog.stl,
    "blk": GameLog.blk,
    "minutes": GameLog.minutes,
}


@router.get("")
def leaderboards(
    season: str = NBA_SEASON,
    stat: str = "pts",
    min_games: int = 10,
    limit: int = 50,
    sort: str = "desc",
    db: Session = Depends(get_db),
):
    col = STAT_COLS.get(stat, GameLog.pts)

    rows = (
        db.query(
            GameLog.player_id,
            func.count(GameLog.id).label("games_played"),
            func.avg(col).label("value"),
            func.sum(GameLog.pts).label("total_pts"),
            func.sum(GameLog.fga).label("total_fga"),
            func.sum(GameLog.fta).label("total_fta"),
            func.sum(GameLog.fgm).label("total_fgm"),
            func.sum(GameLog.fg3m).label("total_fg3m"),
        )
        .filter(GameLog.season == season)
        .group_by(GameLog.player_id)
        .having(func.count(GameLog.id) >= min_games)
        .all()
    )

    # Compute TS% and eFG% per player
    results = []
    for r in rows:
        ts_denom = 2 * ((r.total_fga or 0) + 0.44 * (r.total_fta or 0))
        ts_pct = safe_div(r.total_pts or 0, ts_denom)
        efg_pct = safe_div((r.total_fgm or 0) + 0.5 * (r.total_fg3m or 0), r.total_fga or 0)
        results.append({
            "player_id": r.player_id,
            "games_played": r.games_played,
            "value": round(r.value or 0, 2),
            "ts_pct": ts_pct,
            "efg_pct": efg_pct,
        })

    # Apply TS%/eFG% as sort if requested
    if stat == "ts_pct":
        results = [r for r in results if r["ts_pct"] is not None]
        results.sort(key=lambda x: x["ts_pct"], reverse=(sort == "desc"))
    elif stat == "efg_pct":
        results = [r for r in results if r["efg_pct"] is not None]
        results.sort(key=lambda x: x["efg_pct"], reverse=(sort == "desc"))
    else:
        results.sort(key=lambda x: x["value"], reverse=(sort == "desc"))

    results = results[:limit]

    # Enrich with player names and teams
    player_ids = [r["player_id"] for r in results]
    players = {p.id: p for p in db.query(Player).filter(Player.id.in_(player_ids)).all()}
    team_map = {}
    pts_rows = (
        db.query(PlayerTeamSeason, Team)
        .join(Team, PlayerTeamSeason.team_id == Team.id)
        .filter(PlayerTeamSeason.player_id.in_(player_ids), PlayerTeamSeason.season == season)
        .all()
    )
    for pts_row, team in pts_rows:
        team_map[pts_row.player_id] = team.abbreviation

    for r in results:
        p = players.get(r["player_id"])
        r["full_name"] = p.full_name if p else "Unknown"
        r["team_abbreviation"] = team_map.get(r["player_id"])

    return results
