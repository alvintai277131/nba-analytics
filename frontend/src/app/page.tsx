'use client'

import { useEffect, useState } from 'react'
import { getLeaderboard, getSeasons, LeaderboardEntry } from '@/lib/api'
import Link from 'next/link'

const STATS = [
  { value: 'pts', label: 'Points' },
  { value: 'ast', label: 'Assists' },
  { value: 'reb', label: 'Rebounds' },
  { value: 'stl', label: 'Steals' },
  { value: 'blk', label: 'Blocks' },
  { value: 'ts_pct', label: 'TS%' },
  { value: 'efg_pct', label: 'eFG%' },
]

function pct(v: number | null) {
  if (v == null) return '—'
  return (v * 100).toFixed(1) + '%'
}

export default function HomePage() {
  const [seasons, setSeasons] = useState<string[]>(['2024-25'])
  const [season, setSeason] = useState('2024-25')
  const [stat, setStat] = useState('pts')
  const [minGames, setMinGames] = useState(10)
  const [data, setData] = useState<LeaderboardEntry[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [page, setPage] = useState(0)
  const PAGE_SIZE = 20

  useEffect(() => {
    getSeasons().then(s => { if (s.length) { setSeasons(s); setSeason(s[0]) } }).catch(() => {})
  }, [])

  useEffect(() => {
    setLoading(true)
    setError(null)
    setPage(0)
    getLeaderboard({ season, stat, min_games: minGames, limit: 200 })
      .then(d => setData(d))
      .catch(() => setError('Failed to load leaderboard. Make sure the backend is running and data is loaded.'))
      .finally(() => setLoading(false))
  }, [season, stat, minGames])

  const statLabel = STATS.find(s => s.value === stat)?.label || stat
  const isPct = stat === 'ts_pct' || stat === 'efg_pct'
  const paged = data.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE)
  const totalPages = Math.ceil(data.length / PAGE_SIZE)

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-1">
          <span className="text-court-accent">NBA</span> Leaderboards
        </h1>
        <p className="text-gray-400 text-sm">Player statistics leaderboard — click any player to view their profile</p>
      </div>

      {/* Filters */}
      <div className="card mb-6 flex flex-wrap gap-4 items-end">
        <div>
          <label className="block text-xs text-gray-400 mb-1">Season</label>
          <select
            className="bg-court-dark border border-court-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-court-accent"
            value={season}
            onChange={e => setSeason(e.target.value)}
          >
            {seasons.map(s => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-gray-400 mb-1">Stat</label>
          <select
            className="bg-court-dark border border-court-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-court-accent"
            value={stat}
            onChange={e => setStat(e.target.value)}
          >
            {STATS.map(s => <option key={s.value} value={s.value}>{s.label}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-gray-400 mb-1">Min Games</label>
          <input
            type="number"
            min={1}
            max={82}
            value={minGames}
            onChange={e => setMinGames(Number(e.target.value))}
            className="bg-court-dark border border-court-border rounded-lg px-3 py-2 text-sm text-white w-20 focus:outline-none focus:border-court-accent"
          />
        </div>
      </div>

      {/* Table */}
      <div className="card overflow-x-auto">
        {loading && (
          <div className="text-center py-12 text-gray-400">
            <div className="animate-spin w-8 h-8 border-2 border-court-accent border-t-transparent rounded-full mx-auto mb-3" />
            Loading...
          </div>
        )}
        {error && (
          <div className="text-center py-12 text-red-400 text-sm">{error}</div>
        )}
        {!loading && !error && (
          <>
            <table className="w-full text-sm">
              <thead>
                <tr className="text-gray-400 border-b border-court-border text-left">
                  <th className="pb-3 pr-4 w-8">#</th>
                  <th className="pb-3 pr-4">Player</th>
                  <th className="pb-3 pr-4">Team</th>
                  <th className="pb-3 pr-4 text-right">GP</th>
                  <th className="pb-3 pr-4 text-right font-semibold text-white">{statLabel}</th>
                  <th className="pb-3 pr-4 text-right">TS%</th>
                  <th className="pb-3 text-right">eFG%</th>
                </tr>
              </thead>
              <tbody>
                {paged.map((row, i) => (
                  <tr key={row.player_id} className="border-b border-court-border/50 hover:bg-white/5 transition-colors">
                    <td className="py-3 pr-4 text-gray-500">{page * PAGE_SIZE + i + 1}</td>
                    <td className="py-3 pr-4">
                      <Link href={`/players/${row.player_id}`} className="font-medium hover:text-court-accent transition-colors">
                        {row.full_name}
                      </Link>
                    </td>
                    <td className="py-3 pr-4">
                      {row.team_abbreviation ? (
                        <span className="badge">{row.team_abbreviation}</span>
                      ) : <span className="text-gray-500">—</span>}
                    </td>
                    <td className="py-3 pr-4 text-right text-gray-300">{row.games_played}</td>
                    <td className="py-3 pr-4 text-right font-bold text-court-accent">
                      {isPct ? pct(row.value) : row.value.toFixed(1)}
                    </td>
                    <td className="py-3 pr-4 text-right text-gray-300">{pct(row.ts_pct)}</td>
                    <td className="py-3 text-right text-gray-300">{pct(row.efg_pct)}</td>
                  </tr>
                ))}
                {paged.length === 0 && (
                  <tr><td colSpan={7} className="py-12 text-center text-gray-500">No data found. Run the ETL scripts to load data.</td></tr>
                )}
              </tbody>
            </table>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between mt-4 pt-4 border-t border-court-border">
                <span className="text-xs text-gray-400">{data.length} players</span>
                <div className="flex gap-2">
                  <button
                    onClick={() => setPage(p => Math.max(0, p - 1))}
                    disabled={page === 0}
                    className="px-3 py-1 rounded border border-court-border text-sm disabled:opacity-30 hover:border-court-accent transition-colors"
                  >←</button>
                  <span className="px-3 py-1 text-sm text-gray-400">{page + 1} / {totalPages}</span>
                  <button
                    onClick={() => setPage(p => Math.min(totalPages - 1, p + 1))}
                    disabled={page === totalPages - 1}
                    className="px-3 py-1 rounded border border-court-border text-sm disabled:opacity-30 hover:border-court-accent transition-colors"
                  >→</button>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
