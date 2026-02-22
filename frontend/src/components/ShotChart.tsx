'use client'

import { Shot } from '@/lib/api'
import { useState } from 'react'

interface Props {
  shots: Shot[]
}

type Filter = 'all' | 'made' | 'missed' | '3pt'

// NBA court dimensions: 500 x 470 tenths of feet (nba_api units)
// loc_x range: ~-250 to 250, loc_y range: ~-50 to 420
const COURT_W = 500
const COURT_H = 470
const VIEW_W = 500
const VIEW_H = 470

function toSvgX(loc_x: number) { return loc_x + COURT_W / 2 }
function toSvgY(loc_y: number) { return COURT_H - (loc_y + 50) }  // flip y

export default function ShotChart({ shots }: Props) {
  const [filter, setFilter] = useState<Filter>('all')

  const filtered = shots.filter(s => {
    if (filter === 'made') return s.shot_made_flag === true
    if (filter === 'missed') return s.shot_made_flag === false
    if (filter === '3pt') return s.shot_type === '3PT Field Goal'
    return true
  })

  const FILTERS: { key: Filter; label: string }[] = [
    { key: 'all', label: 'All' },
    { key: 'made', label: 'Made' },
    { key: 'missed', label: 'Missed' },
    { key: '3pt', label: '3PT Only' },
  ]

  return (
    <div>
      {/* Filter buttons */}
      <div className="flex gap-2 mb-4">
        {FILTERS.map(f => (
          <button
            key={f.key}
            onClick={() => setFilter(f.key)}
            className={`px-3 py-1 rounded text-xs font-semibold border transition-colors ${
              filter === f.key
                ? 'bg-court-accent border-court-accent text-black'
                : 'border-court-border text-gray-400 hover:border-court-accent'
            }`}
          >
            {f.label}
          </button>
        ))}
        <span className="ml-auto text-xs text-gray-500 self-center">{filtered.length} shots</span>
      </div>

      {/* Court SVG */}
      <div className="relative overflow-hidden rounded-lg bg-[#1a1205] border border-court-border">
        <svg
          viewBox={`0 0 ${VIEW_W} ${VIEW_H}`}
          className="w-full"
          style={{ maxHeight: 440 }}
        >
          {/* Court lines - NBA half court */}
          <g stroke="#c9a84c" strokeWidth="1.5" fill="none" opacity="0.5">
            {/* Baseline */}
            <line x1="0" y1={VIEW_H} x2={VIEW_W} y2={VIEW_H} />
            {/* Sidelines */}
            <line x1="0" y1="0" x2="0" y2={VIEW_H} />
            <line x1={VIEW_W} y1="0" x2={VIEW_W} y2={VIEW_H} />
            {/* Half court */}
            <line x1="0" y1="0" x2={VIEW_W} y2="0" />

            {/* Paint / key */}
            <rect x="170" y={VIEW_H - 190} width="160" height="190" />
            {/* Free throw circle */}
            <circle cx="250" cy={VIEW_H - 190} r="60" strokeDasharray="8 4" />
            {/* Restricted area */}
            <path d="M 215 470 A 40 40 0 0 1 285 470" />
            {/* Backboard */}
            <line x1="220" y1={VIEW_H - 10} x2="280" y2={VIEW_H - 10} strokeWidth="3" />
            {/* Rim */}
            <circle cx="250" cy={VIEW_H - 18} r="8" stroke="#c8102e" />

            {/* Three-point arc */}
            <path d={`M 30 ${VIEW_H} L 30 ${VIEW_H - 140} A 237.5 237.5 0 0 1 470 ${VIEW_H - 140} L 470 ${VIEW_H}`} />

            {/* Corner three lines */}
            <line x1="0" y1={VIEW_H - 140} x2="30" y2={VIEW_H - 140} />
            <line x1="470" y1={VIEW_H - 140} x2={VIEW_W} y2={VIEW_H - 140} />
          </g>

          {/* Shot dots */}
          {filtered.map(s => {
            if (s.loc_x == null || s.loc_y == null) return null
            const cx = toSvgX(s.loc_x)
            const cy = toSvgY(s.loc_y)
            const made = s.shot_made_flag
            return (
              <circle
                key={s.id}
                cx={cx}
                cy={cy}
                r="4"
                fill={made ? '#4ade80' : '#f87171'}
                fillOpacity={0.7}
                stroke={made ? '#16a34a' : '#dc2626'}
                strokeWidth="0.5"
              >
                <title>{s.action_type} — {made ? 'Made' : 'Missed'} — {s.shot_distance} ft</title>
              </circle>
            )
          })}
        </svg>

        {/* Legend */}
        <div className="absolute bottom-3 right-3 flex gap-3 text-xs">
          <span className="flex items-center gap-1"><span className="w-3 h-3 rounded-full bg-green-400 inline-block" />Made</span>
          <span className="flex items-center gap-1"><span className="w-3 h-3 rounded-full bg-red-400 inline-block" />Missed</span>
        </div>
      </div>
    </div>
  )
}
