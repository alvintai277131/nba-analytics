# 🏀 NBA Analytics — Basketball Savant

A full-stack NBA analytics platform with leaderboards, player profiles, shot charts, and advanced metrics. Built with FastAPI, PostgreSQL, and Next.js.

---

## What You'll Get

| Page | Features |
|------|---------|
| **Leaderboards** `/` | Filter by season, stat, min games. Paginated table with TS% and eFG%. |
| **Player Profile** `/players/[id]` | KPI cards, points-over-time chart, shot chart, game logs |
| **Teams** `/teams/[id]` | Roster with per-game stats |

---

## Prerequisites

Before you start, install these:

1. **Docker Desktop** — [https://www.docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop)
2. **Python 3.11+** — [https://www.python.org/downloads/](https://www.python.org/downloads/)
3. **Node.js 20+** — [https://nodejs.org](https://nodejs.org)
4. **pnpm** — after Node is installed, run: `npm install -g pnpm`

---

## Quick Start (Step by Step)

### Step 1 — Start the database and services

```bash
# From the repo root:
docker compose up -d db
```

Wait ~5 seconds for Postgres to be ready, then:

```bash
docker compose up -d backend frontend
```

> **Tip:** Check logs with `docker compose logs -f backend`

### Step 2 — Install Python dependencies (for ETL)

```bash
cd backend
pip install -r requirements.txt
```

### Step 3 — Run database migrations

```bash
cd backend
alembic upgrade head
```

This creates all tables and indexes in Postgres.

### Step 4 — Load data (ETL)

Run these scripts in order. They call the official NBA stats API, so they take a few minutes.

```bash
cd backend

# 1. Load teams (~1 second)
python -m etl.load_team_data

# 2. Load players (sample mode: 50 players by default)
python -m etl.load_players

# 3. Load game logs (this takes 3-10 min for 50 players — be patient!)
python -m etl.load_game_logs --season=2024-25

# 4. Load shot charts for a specific player (e.g., LeBron James = 2544)
python -m etl.load_shots --player_id=2544 --season=2024-25

# OR load shots for all 50 sampled players (takes 15-30 min)
python -m etl.load_shots --season=2024-25
```

> **Want more players?** Edit `backend/.env` and set `SAMPLE_PLAYER_LIMIT=100` or `SAMPLE_MODE=false` (loads ALL ~500 active players — takes hours).

### Step 5 — Open the app

- **Frontend:** [http://localhost:3000](http://localhost:3000)
- **API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Project Structure

```
nba-analytics/
├── docker-compose.yml          # Runs Postgres + backend + frontend
├── README.md
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── config.py               # ← Season and sample mode config
│   ├── .env                    # ← Edit this to change season/limits
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       └── 0001_initial_schema.py   # All tables + indexes
│   ├── app/
│   │   ├── main.py             # FastAPI app entry point
│   │   ├── database.py         # SQLAlchemy engine + session
│   │   ├── models/             # DB table definitions
│   │   ├── schemas/            # Pydantic response models
│   │   ├── api/
│   │   │   ├── players.py      # /players/* endpoints
│   │   │   ├── leaderboards.py # /leaderboards endpoint
│   │   │   └── teams.py        # /teams/* endpoints
│   │   └── services/
│   │       └── analytics.py    # TS%, eFG%, shot profiles
│   └── etl/
│       ├── load_players.py
│       ├── load_team_data.py
│       ├── load_game_logs.py
│       └── load_shots.py
│
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── tailwind.config.js
    ├── next.config.js
    └── src/
        ├── app/
        │   ├── layout.tsx       # Nav + global layout
        │   ├── globals.css      # Tailwind + custom styles
        │   ├── page.tsx         # Leaderboards (home)
        │   ├── players/[id]/page.tsx   # Player profile
        │   └── teams/
        │       ├── page.tsx     # Teams list
        │       └── [id]/page.tsx # Team detail
        ├── components/
        │   └── ShotChart.tsx    # SVG half-court shot chart
        └── lib/
            └── api.ts           # All API calls
```

---

## Database Indexes

Defined in `alembic/versions/0001_initial_schema.py`:

| Index | Purpose |
|-------|---------|
| `ix_gamelogs_player_season` | Fast player profile + leaderboard queries |
| `ix_gamelogs_season` | Season-wide aggregations |
| `ix_shots_player_season` | Shot chart loading by player |
| `ix_shots_game_id` | Per-game shot filtering |
| `ix_pts_season_team` | Team roster queries |

---

## Advanced Metrics

Calculated in `backend/app/services/analytics.py`:

- **TS% (True Shooting %)** = PTS ÷ (2 × (FGA + 0.44 × FTA))
- **eFG% (Effective FG%)** = (FGM + 0.5 × FG3M) ÷ FGA
- **Shot Profile** = frequency + FG% by shot zone (Restricted Area, Mid-Range, Above the Break 3, etc.)

---

## API Endpoints

| Method | Endpoint | Description |
|--------|---------|-------------|
| GET | `/health` | Health check |
| GET | `/seasons` | Available seasons in DB |
| GET | `/players?search=&season=` | Search players |
| GET | `/players/{id}/summary?season=` | Per-game averages + advanced stats |
| GET | `/players/{id}/gamelogs?season=` | All game logs |
| GET | `/players/{id}/shots?season=` | Shot chart data + zone profile |
| GET | `/leaderboards?stat=pts&min_games=10` | Ranked player leaderboard |
| GET | `/teams?season=` | All teams |
| GET | `/teams/{id}/summary?season=` | Team roster + top players |

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Common Issues

**"Connection refused" on API calls**
→ Make sure Docker is running: `docker compose ps`

**ETL script fails with rate limit error**
→ The NBA API has rate limits. The ETL scripts retry automatically. Just wait and try again.

**No data on leaderboard**
→ Run Step 4 (ETL scripts) first. The app requires data to be loaded.

**Shot chart is empty for a player**
→ Run `python -m etl.load_shots --player_id=PLAYER_ID --season=2024-25`

---

## Changing the Season

Edit `backend/.env`:
```
NBA_SEASON=2023-24
```
Then re-run migrations and ETL.

---

## Data Source

All data comes from the official NBA stats API via the [nba_api](https://github.com/swar/nba_api) Python library. No private tracking data is used — only publicly accessible endpoints.
