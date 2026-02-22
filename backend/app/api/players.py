from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import Optional, List
from app.database import get_db
from app.models import Player, GameLog, Shot, PlayerTeamSeason, Team
from app.services.analytics import compute_player_summary, compute_shot_profile
from config import NBA_SEASON

router = APIRouter(prefix="/players", tags=["players"])


@router.get("")
def list_players(
    search: Optional[str] = None,
    season: str = NBA_SEASON,
    db: Session = Depends(get_db),
):
    q = db.query(Player)
    if search:
        q = q.filter(Player.full_name.ilike(f"%{search}%"))
    players = q.limit(100).all()
    result = []
    for p in players:
        pts_row = (
            db.query(PlayerTeamSeason, Team)
            .join(Team, PlayerTeamSeason.team_id == Team.id)
            .filter(PlayerTeamSeason.player_id == p.id, PlayerTeamSeason.season == season)
            .first()
        )
        result.append({
            "id": p.id,
            "full_name": p.full_name,
            "is_active": p.is_active,
            "team_abbreviation": pts_row[1].abbreviation if pts_row else None,
        })
    return result


@router.get("/{player_id}/summary")
def player_summary(
    player_id: int,
    season: str = NBA_SEASON,
    db: Session = Depends(get_db),
):
    summary = compute_player_summary(db, player_id, season)
    if not summary:
        raise HTTPException(status_code=404, detail="No data found for this player/season")
    return summary


@router.get("/{player_id}/gamelogs")
def player_gamelogs(
    player_id: int,
    season: str = NBA_SEASON,
    db: Session = Depends(get_db),
):
    logs = (
        db.query(GameLog)
        .filter(GameLog.player_id == player_id, GameLog.season == season)
        .order_by(GameLog.game_date)
        .all()
    )
    return [
        {
            "id": g.id,
            "game_id": g.game_id,
            "game_date": str(g.game_date) if g.game_date else None,
            "matchup": g.matchup,
            "minutes": g.minutes,
            "pts": g.pts,
            "ast": g.ast,
            "reb": g.reb,
            "stl": g.stl,
            "blk": g.blk,
            "tov": g.tov,
            "fgm": g.fgm,
            "fga": g.fga,
            "fg3m": g.fg3m,
            "fg3a": g.fg3a,
            "ftm": g.ftm,
            "fta": g.fta,
            "plus_minus": g.plus_minus,
        }
        for g in logs
    ]


@router.get("/{player_id}/shots")
def player_shots(
    player_id: int,
    season: str = NBA_SEASON,
    db: Session = Depends(get_db),
):
    shots = (
        db.query(Shot)
        .filter(Shot.player_id == player_id, Shot.season == season)
        .limit(5000)
        .all()
    )
    profile = compute_shot_profile(db, player_id, season)
    return {
        "shots": [
            {
                "id": s.id,
                "game_id": s.game_id,
                "period": s.period,
                "shot_made_flag": s.shot_made_flag,
                "shot_type": s.shot_type,
                "shot_distance": s.shot_distance,
                "loc_x": s.loc_x,
                "loc_y": s.loc_y,
                "action_type": s.action_type,
                "shot_zone_basic": s.shot_zone_basic,
                "shot_zone_area": s.shot_zone_area,
                "shot_zone_range": s.shot_zone_range,
            }
            for s in shots
        ],
        "profile": profile,
    }
