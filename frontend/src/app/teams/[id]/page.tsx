'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { getTeamSummary } from '@/lib/api'
import Link from 'next/link'

function fmt(v: any, d = 1) {
  if (v == null) return '—'
  return Number(v).toFixed(d)
}

export default function TeamPage() {
  const params = useParams()
  const teamId = Number(params.id)
  const [team, setTeam] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getTeamSummary(teamId)
      .then(t => setTeam(t))
      .catch(() => setError('Team not found or no data loaded yet.'))
      .finally(() => setLoading(false))
  }, [teamId])

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="animate-spin w-10 h-10 border-2 border-court-accent border-t-transparent rounded-full" />
    </div>
  )

  if (error || !team) return (
    <div className="card text-center py-12 text-red-400">{error}</div>
  )

  return (
    <div>
      <div className="mb-2">
        <a href="/teams" className="text-gray-500 hover:text-gray-300 text-sm transition-colors">← Teams</a>
      </div>

      <div className="flex items-end gap-4 mb-8">
        <div className="text-6xl font-black text-court-accent">{team.abbreviation}</div>
        <div>
          <h1 className="text-3xl font-bold">{team.full_name}</h1>
          <p className="text-gray-400 text-sm">{team.season} • {team.num_players} players</p>
        </div>
      </div>

      <div className="card">
        <h2 className="text-sm font-semibold text-gray-400 uppercase tracking-wide mb-4">Top Players by PPG</h2>
        <table className="w-full text-sm">
          <thead>
            <tr className="text-gray-400 border-b border-court-border text-right">
              <th className="pb-2 text-left">#</th>
              <th className="pb-2 text-left">Player</th>
              <th className="pb-2">GP</th>
              <th className="pb-2">MPG</th>
              <th className="pb-2 text-court-accent">PPG</th>
              <th className="pb-2">RPG</th>
              <th className="pb-2">APG</th>
            </tr>
          </thead>
          <tbody>
            {team.top_players.map((p: any, i: number) => (
              <tr key={p.player_id} className="border-b border-court-border/30 hover:bg-white/5 text-right">
                <td className="py-3 text-gray-500 text-left">{i + 1}</td>
                <td className="py-3 text-left">
                  <Link href={`/players/${p.player_id}`} className="hover:text-court-accent transition-colors font-medium">
                    {p.full_name}
                  </Link>
                </td>
                <td className="py-3 text-gray-300">{p.games}</td>
                <td className="py-3 text-gray-300">{fmt(p.mpg)}</td>
                <td className="py-3 font-bold text-court-accent">{fmt(p.ppg)}</td>
                <td className="py-3 text-gray-300">{fmt(p.rpg)}</td>
                <td className="py-3 text-gray-300">{fmt(p.apg)}</td>
              </tr>
            ))}
            {team.top_players.length === 0 && (
              <tr><td colSpan={7} className="py-8 text-center text-gray-500">No player data found for this team.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
