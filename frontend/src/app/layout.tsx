import type { Metadata } from 'next'
import { Barlow, Barlow_Condensed } from 'next/font/google'
import './globals.css'

const barlow = Barlow({
  subsets: ['latin'],
  weight: ['300', '400', '500', '600', '700'],
  variable: '--font-barlow',
})

export const metadata: Metadata = {
  title: 'NBA Analytics',
  description: 'Basketball Savant – NBA Stats Platform',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={barlow.variable}>
      <body className="bg-court-dark text-white min-h-screen">
        <nav className="border-b border-court-border px-6 py-4 flex items-center justify-between sticky top-0 z-50 bg-court-dark/95 backdrop-blur">
          <a href="/" className="flex items-center gap-2">
            <div className="w-8 h-8 bg-court-accent rounded-sm flex items-center justify-center text-black font-bold text-sm">
              NBA
            </div>
            <span className="font-bold text-lg tracking-wide">Analytics</span>
          </a>
          <div className="flex gap-6 text-sm text-gray-400">
            <a href="/" className="hover:text-white transition-colors">Leaderboards</a>
            <a href="/teams" className="hover:text-white transition-colors">Teams</a>
          </div>
        </nav>
        <main className="max-w-7xl mx-auto px-4 py-8">
          {children}
        </main>
      </body>
    </html>
  )
}
