from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Team, Player, PlayerTeamSeason, GameLog
from config import NBA_SEASON

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("")
def list_teams(season: str = NBA_SEASON, db: Session = Depends(get_db)):
    teams = db.query(Team).all()
    return [{"id": t.id, "full_name": t.full_name, "abbreviation": t.abbreviation, "city": t.city} for t in teams]


@router.get("/{team_id}/summary")
def team_summary(team_id: int, season: str = NBA_SEASON, db: Session = Depends(get_db)):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    player_ids_rows = (
        db.query(PlayerTeamSeason.player_id)
        .filter(PlayerTeamSeason.team_id == team_id, PlayerTeamSeason.season == season)
        .all()
    )
    player_ids = [r[0] for r in player_ids_rows]

    top_players = []
    for pid in player_ids:
        stats = (
            db.query(
                func.count(GameLog.id).label("games"),
                func.avg(GameLog.pts).label("ppg"),
                func.avg(GameLog.reb).label("rpg"),
                func.avg(GameLog.ast).label("apg"),
                func.avg(GameLog.minutes).label("mpg"),
            )
            .filter(GameLog.player_id == pid, GameLog.season == season)
            .first()
        )
        player = db.query(Player).filter(Player.id == pid).first()
        if stats and stats.games and stats.mpg:
            top_players.append({
                "player_id": pid,
                "full_name": player.full_name if player else str(pid),
                "games": stats.games,
                "ppg": round(stats.ppg or 0, 1),
                "rpg": round(stats.rpg or 0, 1),
                "apg": round(stats.apg or 0, 1),
                "mpg": round(stats.mpg or 0, 1),
            })

    top_players.sort(key=lambda x: x["ppg"], reverse=True)

    return {
        "team_id": team_id,
        "full_name": team.full_name,
        "abbreviation": team.abbreviation,
        "city": team.city,
        "season": season,
        "num_players": len(player_ids),
        "top_players": top_players[:10],
    }
