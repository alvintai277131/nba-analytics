"""
Load game logs for all players in DB for a given season.
Usage: python -m etl.load_game_logs --season=2024-25
"""
import sys
import os
import argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from datetime import datetime
from nba_api.stats.endpoints import playergamelog
from nba_api.stats.static import teams as nba_teams_static
from app.database import SessionLocal
from app.models import Player, GameLog, PlayerTeamSeason, Team
from etl.helpers import get_logger, fetch_with_retry
from config import NBA_SEASON, SAMPLE_MODE, SAMPLE_PLAYER_LIMIT

logger = get_logger("load_game_logs")


def load_player_gamelogs(db, player_id: int, season: str):
    try:
        result = fetch_with_retry(
            playergamelog.PlayerGameLog,
            player_id=player_id,
            season=season,
            season_type_all_star="Regular Season",
        )
        df = result.get_data_frames()[0]
        if df.empty:
            logger.info(f"  No data for player {player_id}")
            return 0

        # Detect team from last game log entry
        team_abbr = df["MATCHUP"].iloc[0].split(" ")[0] if not df.empty else None
        all_teams = {t["abbreviation"]: t["id"] for t in nba_teams_static.get_teams()}
        team_id = all_teams.get(team_abbr)

        # Upsert PlayerTeamSeason
        if team_id:
            existing_pts = db.query(PlayerTeamSeason).filter_by(player_id=player_id, season=season).first()
            if not existing_pts:
                db.add(PlayerTeamSeason(player_id=player_id, team_id=team_id, season=season))
            elif existing_pts.team_id != team_id:
                existing_pts.team_id = team_id

        count = 0
        for _, row in df.iterrows():
            game_id = str(row.get("Game_ID", ""))
            existing = db.query(GameLog).filter_by(player_id=player_id, game_id=game_id).first()
            if existing:
                continue

            try:
                game_date = datetime.strptime(str(row.get("GAME_DATE", "")), "%b %d, %Y").date()
            except Exception:
                game_date = None

            min_str = str(row.get("MIN", "0"))
            try:
                minutes = float(min_str.split(":")[0]) if ":" in min_str else float(min_str)
            except Exception:
                minutes = None

            db.add(GameLog(
                player_id=player_id,
                game_id=game_id,
                season=season,
                game_date=game_date,
                matchup=str(row.get("MATCHUP", "")),
                minutes=minutes,
                pts=float(row.get("PTS", 0) or 0),
                ast=float(row.get("AST", 0) or 0),
                reb=float(row.get("REB", 0) or 0),
                stl=float(row.get("STL", 0) or 0),
                blk=float(row.get("BLK", 0) or 0),
                tov=float(row.get("TOV", 0) or 0),
                fgm=float(row.get("FGM", 0) or 0),
                fga=float(row.get("FGA", 0) or 0),
                fg3m=float(row.get("FG3M", 0) or 0),
                fg3a=float(row.get("FG3A", 0) or 0),
                ftm=float(row.get("FTM", 0) or 0),
                fta=float(row.get("FTA", 0) or 0),
                plus_minus=float(row.get("PLUS_MINUS", 0) or 0),
            ))
            count += 1

        db.commit()
        return count
    except Exception as e:
        db.rollback()
        logger.warning(f"  Failed for player {player_id}: {e}")
        return 0


def run(season: str):
    db = SessionLocal()
    try:
        players = db.query(Player).filter(Player.is_active == True).all()
        if SAMPLE_MODE:
            players = players[:SAMPLE_PLAYER_LIMIT]
        logger.info(f"Loading game logs for {len(players)} players, season={season}")

        for i, p in enumerate(players):
            logger.info(f"[{i+1}/{len(players)}] {p.full_name} ({p.id})")
            count = load_player_gamelogs(db, p.id, season)
            logger.info(f"  -> {count} new game logs")

        logger.info("Done!")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", default=NBA_SEASON)
    args = parser.parse_args()
    run(args.season)
