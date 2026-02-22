"""
Load all NBA teams into the teams table.
Usage: python -m etl.load_team_data
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from nba_api.stats.static import teams as nba_teams_static
from app.database import SessionLocal
from app.models import Team
from etl.helpers import get_logger

logger = get_logger("load_team_data")


def run():
    db = SessionLocal()
    try:
        all_teams = nba_teams_static.get_teams()
        logger.info(f"Found {len(all_teams)} teams")

        for t in all_teams:
            existing = db.query(Team).filter(Team.id == t["id"]).first()
            if existing:
                existing.abbreviation = t["abbreviation"]
                existing.full_name = t["full_name"]
                existing.city = t["city"]
            else:
                db.add(Team(
                    id=t["id"],
                    abbreviation=t["abbreviation"],
                    full_name=t["full_name"],
                    city=t["city"],
                ))

        db.commit()
        logger.info(f"Upserted {len(all_teams)} teams")
    except Exception as e:
        db.rollback()
        logger.error(f"Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run()
