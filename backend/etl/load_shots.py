"""
Load shot chart data for players.
Usage:
  Single player:  python -m etl.load_shots --season=2024-25 --player_id=2544
  Batch (all DB players): python -m etl.load_shots --season=2024-25
"""
import sys
import os
import argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from nba_api.stats.endpoints import shotchartdetail
from app.database import SessionLocal
from app.models import Player, Shot
from etl.helpers import get_logger, fetch_with_retry
from config import NBA_SEASON, SAMPLE_MODE, SAMPLE_PLAYER_LIMIT

logger = get_logger("load_shots")


def load_player_shots(db, player_id: int, season: str):
    try:
        result = fetch_with_retry(
            shotchartdetail.ShotChartDetail,
            team_id=0,
            player_id=player_id,
            season_nullable=season,
            season_type_all_star="Regular Season",
            context_measure_simple="FGA",
        )
        df = result.get_data_frames()[0]
        if df.empty:
            logger.info(f"  No shots for player {player_id}")
            return 0

        # Remove existing shots for this player+season to avoid duplicates
        db.query(Shot).filter(Shot.player_id == player_id, Shot.season == season).delete()

        count = 0
        for _, row in df.iterrows():
            db.add(Shot(
                player_id=player_id,
                game_id=str(row.get("GAME_ID", "")),
                season=season,
                period=int(row.get("PERIOD", 0) or 0),
                minutes_remaining=int(row.get("MINUTES_REMAINING", 0) or 0),
                seconds_remaining=int(row.get("SECONDS_REMAINING", 0) or 0),
                shot_made_flag=bool(row.get("SHOT_MADE_FLAG", 0)),
                shot_type=str(row.get("SHOT_TYPE", "")),
                shot_distance=int(row.get("SHOT_DISTANCE", 0) or 0),
                loc_x=float(row.get("LOC_X", 0) or 0),
                loc_y=float(row.get("LOC_Y", 0) or 0),
                action_type=str(row.get("ACTION_TYPE", "")),
                shot_zone_basic=str(row.get("SHOT_ZONE_BASIC", "")),
                shot_zone_area=str(row.get("SHOT_ZONE_AREA", "")),
                shot_zone_range=str(row.get("SHOT_ZONE_RANGE", "")),
            ))
            count += 1

        db.commit()
        return count
    except Exception as e:
        db.rollback()
        logger.warning(f"  Failed for player {player_id}: {e}")
        return 0


def run(season: str, player_id: int = None):
    db = SessionLocal()
    try:
        if player_id:
            players = db.query(Player).filter(Player.id == player_id).all()
        else:
            players = db.query(Player).filter(Player.is_active == True).all()
            if SAMPLE_MODE:
                players = players[:SAMPLE_PLAYER_LIMIT]

        logger.info(f"Loading shots for {len(players)} players, season={season}")

        for i, p in enumerate(players):
            logger.info(f"[{i+1}/{len(players)}] {p.full_name} ({p.id})")
            count = load_player_shots(db, p.id, season)
            logger.info(f"  -> {count} shots loaded")

        logger.info("Done!")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", default=NBA_SEASON)
    parser.add_argument("--player_id", type=int, default=None)
    args = parser.parse_args()
    run(args.season, args.player_id)
