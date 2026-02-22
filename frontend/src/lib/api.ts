import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({ baseURL: API_URL })

export interface LeaderboardEntry {
  player_id: number
  full_name: string
  team_abbreviation: string | null
  games_played: number
  value: number
  ts_pct: number | null
  efg_pct: number | null
}

export interface PlayerSummary {
  player_id: number
  full_name: string
  team_abbreviation: string | null
  season: string
  games_played: number
  ppg: number
  apg: number
  rpg: number
  spg: number
  bpg: number
  mpg: number
  fg_pct: number | null
  fg3_pct: number | null
  ft_pct: number | null
  ts_pct: number | null
  efg_pct: number | null
}

export interface GameLog {
  id: number
  game_id: string
  game_date: string | null
  matchup: string | null
  pts: number | null
  ast: number | null
  reb: number | null
  stl: number | null
  blk: number | null
  minutes: number | null
  fgm: number | null
  fga: number | null
  fg3m: number | null
  fg3a: number | null
  ftm: number | null
  fta: number | null
  plus_minus: number | null
}

export interface Shot {
  id: number
  game_id: string | null
  period: number | null
  shot_made_flag: boolean | null
  shot_type: string | null
  shot_distance: number | null
  loc_x: number | null
  loc_y: number | null
  action_type: string | null
  shot_zone_basic: string | null
  shot_zone_area: string | null
  shot_zone_range: string | null
}

export interface ShotProfile {
  zone: string
  attempts: number
  makes: number
  fg_pct: number | null
  frequency: number
}

export const getSeasons = () => api.get<string[]>('/seasons').then(r => r.data)
export const getLeaderboard = (params: Record<string, string | number>) =>
  api.get<LeaderboardEntry[]>('/leaderboards', { params }).then(r => r.data)
export const getPlayers = (search?: string, season?: string) =>
  api.get('/players', { params: { search, season } }).then(r => r.data)
export const getPlayerSummary = (id: number, season?: string) =>
  api.get<PlayerSummary>(`/players/${id}/summary`, { params: { season } }).then(r => r.data)
export const getPlayerGamelogs = (id: number, season?: string) =>
  api.get<GameLog[]>(`/players/${id}/gamelogs`, { params: { season } }).then(r => r.data)
export const getPlayerShots = (id: number, season?: string) =>
  api.get<{ shots: Shot[], profile: ShotProfile[] }>(`/players/${id}/shots`, { params: { season } }).then(r => r.data)
export const getTeams = (season?: string) =>
  api.get('/teams', { params: { season } }).then(r => r.data)
export const getTeamSummary = (id: number, season?: string) =>
  api.get(`/teams/${id}/summary`, { params: { season } }).then(r => r.data)
