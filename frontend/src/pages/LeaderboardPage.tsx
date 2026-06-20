import { useEffect, useState } from 'react'
import { api } from '../api/client'

export default function LeaderboardPage() {
  const [data, setData] = useState<{ leaderboard: { rank: number; name: string; points: number }[]; my_points: number } | null>(null)

  useEffect(() => {
    api.leaderboard().then(setData)
  }, [])

  return (
    <div>
      <h1 className="text-3xl font-bold mb-2">Leaderboard</h1>
      <p className="mb-6">Your points: <strong>{data?.my_points ?? 0}</strong></p>
      <table className="table bg-base-100">
        <thead><tr><th>Rank</th><th>Name</th><th>Points</th></tr></thead>
        <tbody>
          {data?.leaderboard.map((r) => (
            <tr key={r.rank}><td>{r.rank}</td><td>{r.name}</td><td>{r.points}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
