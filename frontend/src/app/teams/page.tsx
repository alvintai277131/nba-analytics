'use client'

import { useEffect, useState } from 'react'
import { getTeams } from '@/lib/api'
import Link from 'next/link'

export default function TeamsPage() {
  const [teams, setTeams] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getTeams()
      .then(t => setTeams(t))
      .catch(() => setError('Failed to load teams.'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="animate-spin w-10 h-10 border-2 border-court-accent border-t-transparent rounded-full" />
    </div>
  )

  return (
    <div>
      <h1 className="text-3xl font-bold mb-2"><span className="text-court-accent">NBA</span> Teams</h1>
      <p className="text-gray-400 text-sm mb-8">Click a team to view their roster and stats</p>

      {error && <div className="card text-red-400 text-sm">{error}</div>}

      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
        {teams.map(t => (
          <Link key={t.id} href={`/teams/${t.id}`}
            className="card hover:border-court-accent transition-colors text-center group"
          >
            <div className="text-2xl font-bold text-court-accent group-hover:scale-110 transition-transform mb-1">
              {t.abbreviation}
            </div>
            <div className="text-sm text-gray-300">{t.city}</div>
            <div className="text-xs text-gray-500">{t.full_name.replace(t.city + ' ', '')}</div>
          </Link>
        ))}
        {teams.length === 0 && (
          <div className="col-span-full card text-center py-12 text-gray-500">
            No teams found. Run <code className="text-court-accent">python -m etl.load_team_data</code>
          </div>
        )}
      </div>
    </div>
  )
}
