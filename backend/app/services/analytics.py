from sqlalchemy.orm import Session
from sqlalchemy import func, case, and_
from app.models import Player, GameLog, Shot, PlayerTeamSeason, Team
from typing import Optional


def safe_div(num, den):
    if den and den != 0:
        return round(num / den, 4)
    return None


def compute_player_summary(db: Session, player_id: int, season: str) -> dict:
    logs = (
        db.query(GameLog)
        .filter(GameLog.player_id == player_id, GameLog.season == season)
        .all()
    )
    if not logs:
        return None

    n = len(logs)

    def avg(attr):
        vals = [getattr(g, attr) for g in logs if getattr(g, attr) is not None]
        return round(sum(vals) / len(vals), 2) if vals else 0.0

    total_pts = sum(g.pts or 0 for g in logs)
    total_fga = sum(g.fga or 0 for g in logs)
    total_fta = sum(g.fta or 0 for g in logs)
    total_fgm = sum(g.fgm or 0 for g in logs)
    total_fg3m = sum(g.fg3m or 0 for g in logs)
    total_fg3a = sum(g.fg3a or 0 for g in logs)
    total_ftm = sum(g.ftm or 0 for g in logs)

    ts_denom = 2 * (total_fga + 0.44 * total_fta)
    ts_pct = safe_div(total_pts, ts_denom)

    efg_denom = total_fga
    efg_pct = safe_div(total_fgm + 0.5 * total_fg3m, efg_denom)

    fg_pct = safe_div(total_fgm, total_fga)
    fg3_pct = safe_div(total_fg3m, total_fg3a)
    ft_pct = safe_div(total_ftm, sum(g.fta or 0 for g in logs))

    # Get team abbreviation
    pts_row = (
        db.query(PlayerTeamSeason, Team)
        .join(Team, PlayerTeamSeason.team_id == Team.id)
        .filter(PlayerTeamSeason.player_id == player_id, PlayerTeamSeason.season == season)
        .first()
    )
    team_abbr = pts_row[1].abbreviation if pts_row else None

    player = db.query(Player).filter(Player.id == player_id).first()

    return {
        "player_id": player_id,
        "full_name": player.full_name if player else str(player_id),
        "team_abbreviation": team_abbr,
        "season": season,
        "games_played": n,
        "ppg": avg("pts"),
        "apg": avg("ast"),
        "rpg": avg("reb"),
        "spg": avg("stl"),
        "bpg": avg("blk"),
        "mpg": avg("minutes"),
        "fg_pct": fg_pct,
        "fg3_pct": fg3_pct,
        "ft_pct": ft_pct,
        "ts_pct": ts_pct,
        "efg_pct": efg_pct,
    }


def compute_shot_profile(db: Session, player_id: int, season: str) -> list:
    rows = (
        db.query(
            Shot.shot_zone_basic,
            func.count(Shot.id).label("attempts"),
            func.sum(case((Shot.shot_made_flag == True, 1), else_=0)).label("makes"),
        )
        .filter(Shot.player_id == player_id, Shot.season == season)
        .group_by(Shot.shot_zone_basic)
        .all()
    )
    total = sum(r.attempts for r in rows) or 1
    return [
        {
            "zone": r.shot_zone_basic,
            "attempts": r.attempts,
            "makes": r.makes,
            "fg_pct": safe_div(r.makes, r.attempts),
            "frequency": round(r.attempts / total, 4),
        }
        for r in rows
    ]
