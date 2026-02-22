from pydantic import BaseModel
from typing import Optional, List
from datetime import date


class PlayerBase(BaseModel):
    id: int
    full_name: str
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool

    class Config:
        from_attributes = True


class PlayerSummary(BaseModel):
    player_id: int
    full_name: str
    team_abbreviation: Optional[str]
    season: str
    games_played: int
    ppg: float
    apg: float
    rpg: float
    spg: float
    bpg: float
    mpg: float
    fg_pct: Optional[float]
    fg3_pct: Optional[float]
    ft_pct: Optional[float]
    ts_pct: Optional[float]
    efg_pct: Optional[float]


class GameLogOut(BaseModel):
    id: int
    game_id: str
    game_date: Optional[date]
    matchup: Optional[str]
    minutes: Optional[float]
    pts: Optional[float]
    ast: Optional[float]
    reb: Optional[float]
    stl: Optional[float]
    blk: Optional[float]
    tov: Optional[float]
    fgm: Optional[float]
    fga: Optional[float]
    fg3m: Optional[float]
    fg3a: Optional[float]
    ftm: Optional[float]
    fta: Optional[float]
    plus_minus: Optional[float]

    class Config:
        from_attributes = True


class ShotOut(BaseModel):
    id: int
    game_id: Optional[str]
    period: Optional[int]
    shot_made_flag: Optional[bool]
    shot_type: Optional[str]
    shot_distance: Optional[int]
    loc_x: Optional[float]
    loc_y: Optional[float]
    action_type: Optional[str]
    shot_zone_basic: Optional[str]
    shot_zone_area: Optional[str]
    shot_zone_range: Optional[str]

    class Config:
        from_attributes = True


class LeaderboardEntry(BaseModel):
    player_id: int
    full_name: str
    team_abbreviation: Optional[str]
    games_played: int
    value: float
    ts_pct: Optional[float]
    efg_pct: Optional[float]


class TeamSummary(BaseModel):
    team_id: int
    full_name: str
    abbreviation: Optional[str]
    city: Optional[str]
    season: str
    num_players: int
    top_players: List[dict]
