import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://nba:nba@localhost:5432/nbadb")
NBA_SEASON = os.getenv("NBA_SEASON", "2024-25")
SAMPLE_MODE = os.getenv("SAMPLE_MODE", "true").lower() == "true"
SAMPLE_PLAYER_LIMIT = int(os.getenv("SAMPLE_PLAYER_LIMIT", "50"))
