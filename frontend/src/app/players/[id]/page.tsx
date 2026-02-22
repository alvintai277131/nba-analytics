'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { getPlayerSummary, getPlayerGamelogs, getPlayerShots, PlayerSummary, GameLog, Shot, ShotProfile } from '@/lib/api'
import ShotChart from '@/components/ShotChart'
import dynamic from 'next/dynamic'

const Plot = dynamic(() => import('react-plotly.js'), { ssr: false })

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="stat-card">
      <div className="text-2xl font-bold text-court-accent mb-1">{value}</div>
      <div className="text-xs text-gray-400 uppercase tracking-wider">{label}</div>
    </div>
  )
}

function pct(v: number | null | undefined) {
  if (v == null) return '—'
  return (v * 100).toFixed(1) + '%'
}

function fmt(v: number | null | undefined, d = 1) {
  if (v == null) return '—'
  return v.toFixed(d)
}

export default function PlayerPage() {
  const params = useParams()
  const playerId = Number(params.id)

  const [summary, setSummary] = useState<PlayerSummary | null>(null)
  const [logs, setLogs] = useState<GameLog[]>([])
  const [shots, setShots] = useState<Shot[]>([])
  const [profile, setProfile] = useState<ShotProfile[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'overview' | 'shots' | 'gamelogs'>('overview')

  useEffect(() => {
    if (!playerId) return
    setLoading(true)
    Promise.all([
      getPlayerSummary(playerId),
      getPlayerGamelogs(playerId),
      getPlayerShots(playerId),
    ])
      .then(([s, l, sh]) => {
        setSummary(s)
        setLogs(l)
        setShots(sh.shots)
        setProfile(sh.profile)
      })
      .catch(e => setError('Failed to load player data.'))
      .finally(() => setLoading(false))
  }, [playerId])

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="animate-spin w-10 h-10 border-2 border-court-accent border-t-transparent rounded-full" />
    </div>
  )

  if (error || !summary) return (
    <div className="card text-center py-12 text-red-400">{error || 'Player not found.'}</div>
  )

  const recentLogs = logs.slice(-20)

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-1">
          <a href="/" className="text-gray-500 hover:text-gray-300 text-sm transition-colors">← Leaderboards</a>
        </div>
        <div className="flex items-end gap-4">
          <div>
            <h1 className="text-4xl font-bold">{summary.full_name}</h1>
            <div className="flex gap-3 mt-2">
              {summary.team_abbreviation && <span className="badge text-sm px-3 py-1">{summary.team_abbreviation}</span>}
              <span className="text-gray-400 text-sm">{summary.season}</span>
              <span className="text-gray-400 text-sm">{summary.games_played} GP</span>
            </div>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3 mb-8">
        <StatCard label="PPG" value={fmt(summary.ppg)} />
        <StatCard label="RPG" value={fmt(summary.rpg)} />
        <StatCard label="APG" value={fmt(summary.apg)} />
        <StatCard label="SPG" value={fmt(summary.spg)} />
        <StatCard label="BPG" value={fmt(summary.bpg)} />
        <StatCard label="TS%" value={pct(summary.ts_pct)} />
        <StatCard label="eFG%" value={pct(summary.efg_pct)} />
      </div>

      {/* Secondary stats */}
      <div className="grid grid-cols-3 gap-3 mb-8">
        <div className="card text-center">
          <div className="text-lg font-semibold">{pct(summary.fg_pct)}</div>
          <div className="text-xs text-gray-400 mt-1">FG%</div>
        </div>
        <div className="card text-center">
          <div className="text-lg font-semibold">{pct(summary.fg3_pct)}</div>
          <div className="text-xs text-gray-400 mt-1">3P%</div>
        </div>
        <div className="card text-center">
          <div className="text-lg font-semibold">{pct(summary.ft_pct)}</div>
          <div className="text-xs text-gray-400 mt-1">FT%</div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-6 border-b border-court-border">
        {(['overview', 'shots', 'gamelogs'] as const).map(tab => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 text-sm font-medium capitalize border-b-2 transition-colors ${
              activeTab === tab
                ? 'border-court-accent text-court-accent'
                : 'border-transparent text-gray-400 hover:text-white'
            }`}
          >
            {tab === 'gamelogs' ? 'Game Logs' : tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="grid lg:grid-cols-2 gap-6">
          {/* Points over time */}
          <div className="card">
            <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wide mb-4">Points — Last 20 Games</h3>
            {recentLogs.length > 0 ? (
              <Plot
                data={[{
                  x: recentLogs.map(g => g.game_date || g.matchup || String(g.id)),
                  y: recentLogs.map(g => g.pts ?? 0),
                  type: 'scatter',
                  mode: 'lines+markers',
                  line: { color: '#c9a84c', width: 2 },
                  marker: { color: '#c9a84c', size: 5 },
                  fill: 'tozeroy',
                  fillcolor: 'rgba(201,168,76,0.1)',
                }]}
                layout={{
                  paper_bgcolor: 'transparent',
                  plot_bgcolor: 'transparent',
                  font: { color: '#9ca3af', size: 11 },
                  margin: { t: 10, r: 10, b: 50, l: 40 },
                  xaxis: { showgrid: false, tickangle: -45, color: '#6b7280' },
                  yaxis: { gridcolor: '#1f2937', color: '#6b7280' },
                  height: 220,
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: '100%' }}
              />
            ) : <p className="text-gray-500 text-sm">No game log data.</p>}
          </div>

          {/* Shot profile */}
          <div className="card">
            <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wide mb-4">Shot Profile by Zone</h3>
            {profile.length > 0 ? (
              <Plot
                data={[{
                  x: profile.map(p => p.zone),
                  y: profile.map(p => +(p.frequency * 100).toFixed(1)),
                  type: 'bar',
                  marker: { color: '#1d428a', line: { color: '#c9a84c', width: 1 } },
                  text: profile.map(p => `${(p.frequency * 100).toFixed(1)}%`),
                  textposition: 'outside',
                  textfont: { color: '#9ca3af', size: 10 },
                }]}
                layout={{
                  paper_bgcolor: 'transparent',
                  plot_bgcolor: 'transparent',
                  font: { color: '#9ca3af', size: 10 },
                  margin: { t: 10, r: 10, b: 80, l: 40 },
                  xaxis: { showgrid: false, tickangle: -30, color: '#6b7280' },
                  yaxis: { gridcolor: '#1f2937', color: '#6b7280', title: 'Frequency %' },
                  height: 220,
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: '100%' }}
              />
            ) : <p className="text-gray-500 text-sm">No shot data. Run load_shots.py for this player.</p>}
          </div>
        </div>
      )}

      {/* Shots Tab */}
      {activeTab === 'shots' && (
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wide mb-4">Shot Chart</h3>
          {shots.length > 0
            ? <ShotChart shots={shots} />
            : <p className="text-gray-500 text-sm">No shot data. Run <code className="text-court-accent">python -m etl.load_shots --player_id={playerId}</code></p>
          }
        </div>
      )}

      {/* Game Logs Tab */}
      {activeTab === 'gamelogs' && (
        <div className="card overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="text-gray-400 border-b border-court-border text-right">
                <th className="pb-2 text-left">Date</th>
                <th className="pb-2 text-left pl-2">Matchup</th>
                <th className="pb-2">MIN</th>
                <th className="pb-2">PTS</th>
                <th className="pb-2">REB</th>
                <th className="pb-2">AST</th>
                <th className="pb-2">STL</th>
                <th className="pb-2">BLK</th>
                <th className="pb-2">TOV</th>
                <th className="pb-2">FGM</th>
                <th className="pb-2">FGA</th>
                <th className="pb-2">+/-</th>
              </tr>
            </thead>
            <tbody>
              {[...logs].reverse().map(g => (
                <tr key={g.id} className="border-b border-court-border/30 hover:bg-white/5 text-right">
                  <td className="py-2 text-gray-400 text-left">{g.game_date || '—'}</td>
                  <td className="py-2 text-gray-300 pl-2 text-left">{g.matchup || '—'}</td>
                  <td className="py-2">{fmt(g.minutes, 0)}</td>
                  <td className="py-2 font-semibold text-white">{fmt(g.pts, 0)}</td>
                  <td className="py-2">{fmt(g.reb, 0)}</td>
                  <td className="py-2">{fmt(g.ast, 0)}</td>
                  <td className="py-2">{fmt(g.stl, 0)}</td>
                  <td className="py-2">{fmt(g.blk, 0)}</td>
                  <td className="py-2">{fmt(g.tov, 0)}</td>
                  <td className="py-2">{fmt(g.fgm, 0)}</td>
                  <td className="py-2">{fmt(g.fga, 0)}</td>
                  <td className={`py-2 font-medium ${(g.plus_minus ?? 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {g.plus_minus != null ? (g.plus_minus >= 0 ? '+' : '') + g.plus_minus : '—'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
