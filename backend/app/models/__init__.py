from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Float,
    ForeignKey, Date, UniqueConstraint, Index, text
)
from sqlalchemy.orm import relationship
from app.database import Base


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True)  # NBA player_id
    full_name = Column(String, nullable=False)
    first_name = Column(String)
    last_name = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    game_logs = relationship("GameLog", back_populates="player")
    shots = relationship("Shot", back_populates="player")
    team_seasons = relationship("PlayerTeamSeason", back_populates="player")


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True)  # NBA team_id
    abbreviation = Column(String(10))
    full_name = Column(String)
    city = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    player_seasons = relationship("PlayerTeamSeason", back_populates="team")


class PlayerTeamSeason(Base):
    __tablename__ = "player_team_season"

    player_id = Column(Integer, ForeignKey("players.id"), primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"))
    season = Column(String(10), primary_key=True)

    player = relationship("Player", back_populates="team_seasons")
    team = relationship("Team", back_populates="player_seasons")

    __table_args__ = (
        Index("ix_pts_season_team", "season", "team_id"),
    )


class GameLog(Base):
    __tablename__ = "game_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    game_id = Column(String(20))
    season = Column(String(10))
    game_date = Column(Date)
    matchup = Column(String(30))
    minutes = Column(Float)
    pts = Column(Float)
    ast = Column(Float)
    reb = Column(Float)
    stl = Column(Float)
    blk = Column(Float)
    tov = Column(Float)
    fgm = Column(Float)
    fga = Column(Float)
    fg3m = Column(Float)
    fg3a = Column(Float)
    ftm = Column(Float)
    fta = Column(Float)
    plus_minus = Column(Float)

    player = relationship("Player", back_populates="game_logs")

    __table_args__ = (
        UniqueConstraint("player_id", "game_id", name="uq_gamelog_player_game"),
        # Index for common leaderboard/profile queries
        Index("ix_gamelogs_player_season", "player_id", "season"),
        Index("ix_gamelogs_season", "season"),
    )


class Shot(Base):
    __tablename__ = "shots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    game_id = Column(String(20))
    season = Column(String(10))
    period = Column(Integer)
    minutes_remaining = Column(Integer)
    seconds_remaining = Column(Integer)
    shot_made_flag = Column(Boolean)
    shot_type = Column(String(30))       # 2PT / 3PT
    shot_distance = Column(Integer)
    loc_x = Column(Float)
    loc_y = Column(Float)
    action_type = Column(String(60))
    shot_zone_basic = Column(String(60))
    shot_zone_area = Column(String(60))
    shot_zone_range = Column(String(60))

    player = relationship("Player", back_populates="shots")

    __table_args__ = (
        # Indexes for shot chart and profile queries
        Index("ix_shots_player_season", "player_id", "season"),
        Index("ix_shots_game_id", "game_id"),
    )
