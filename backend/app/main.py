from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.database import engine, get_db
from app.api import players, leaderboards, teams
from app.models import Player, Team, GameLog, Shot, PlayerTeamSeason  # ensure models loaded
from config import NBA_SEASON
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="NBA Analytics API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(players.router)
app.include_router(leaderboards.router)
app.include_router(teams.router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/seasons")
def list_seasons():
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        rows = db.execute(text("SELECT DISTINCT season FROM game_logs ORDER BY season DESC")).fetchall()
        return [r[0] for r in rows]
    except Exception:
        return [NBA_SEASON]
    finally:
        db.close()
