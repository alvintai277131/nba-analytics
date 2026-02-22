"""
Load all active NBA players into the players table.
Usage: python -m etl.load_players
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from nba_api.stats.static import players as nba_players_static
from app.database import SessionLocal
from app.models import Player
from etl.helpers import get_logger
from config import SAMPLE_MODE, SAMPLE_PLAYER_LIMIT

logger = get_logger("load_players")


def run():
    db = SessionLocal()
    try:
        all_players = nba_players_static.get_active_players()
        logger.info(f"Found {len(all_players)} active players")

        if SAMPLE_MODE:
            all_players = all_players[:SAMPLE_PLAYER_LIMIT]
            logger.info(f"SAMPLE_MODE: loading only {SAMPLE_PLAYER_LIMIT} players")

        for p in all_players:
            existing = db.query(Player).filter(Player.id == p["id"]).first()
            if existing:
                existing.full_name = p["full_name"]
                existing.first_name = p["first_name"]
                existing.last_name = p["last_name"]
                existing.is_active = p["is_active"]
            else:
                db.add(Player(
                    id=p["id"],
                    full_name=p["full_name"],
                    first_name=p["first_name"],
                    last_name=p["last_name"],
                    is_active=p["is_active"],
                ))

        db.commit()
        logger.info(f"Upserted {len(all_players)} players")
    except Exception as e:
        db.rollback()
        logger.error(f"Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run()
