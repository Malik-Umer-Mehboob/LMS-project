import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { useAuth } from '../context/AuthContext'

export default function AdminPage() {
  const { user } = useAuth()
  const [stats, setStats] = useState<Record<string, number>>({})
  const [logs, setLogs] = useState<{ action: string; user: string; created_at: string }[]>([])

  useEffect(() => {
    if (user?.roles.includes('admin')) {
      api.adminOverview().then(setStats).catch(() => {})
      api.auditLogs().then(setLogs).catch(() => {})
    }
  }, [user])

  if (!user?.roles.includes('admin')) {
    return <div className="alert alert-warning">Admin access only.</div>
  }

  const chartData = [
    { label: 'Users', value: stats.total_users || 0 },
    { label: 'Active (week)', value: stats.active_this_week || 0 },
    { label: 'Enrollments', value: stats.total_enrollments || 0 },
    { label: 'Certs', value: stats.certificates_issued || 0 },
  ]
  const max = Math.max(...chartData.map((d) => d.value), 1)

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Admin Analytics</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <div className="stat bg-base-100 shadow rounded-lg"><div className="stat-title">Users</div><div className="stat-value text-primary">{stats.total_users}</div></div>
        <div className="stat bg-base-100 shadow rounded-lg"><div className="stat-title">Active this week</div><div className="stat-value">{stats.active_this_week}</div></div>
        <div className="stat bg-base-100 shadow rounded-lg"><div className="stat-title">Completion rate</div><div className="stat-value">{stats.completion_rate}%</div></div>
        <div className="stat bg-base-100 shadow rounded-lg"><div className="stat-title">Certificates</div><div className="stat-value">{stats.certificates_issued}</div></div>
      </div>

      <h2 className="text-xl font-semibold mb-4">Overview chart</h2>
      <div className="bg-base-100 p-6 rounded-lg mb-8 flex items-end gap-4 h-48">
        {chartData.map((d) => (
          <div key={d.label} className="flex-1 flex flex-col items-center gap-2">
            <div className="w-full bg-primary rounded-t" style={{ height: `${(d.value / max) * 100}%`, minHeight: d.value ? 8 : 0 }} />
            <span className="text-xs">{d.label}</span>
            <span className="font-bold">{d.value}</span>
          </div>
        ))}
      </div>

      <h2 className="text-xl font-semibold mb-4">Audit log</h2>
      <table className="table table-sm bg-base-100">
        <thead><tr><th>Action</th><th>User</th><th>When</th></tr></thead>
        <tbody>
          {logs.map((l, i) => (
            <tr key={i}><td>{l.action}</td><td>{l.user || '—'}</td><td>{new Date(l.created_at).toLocaleString()}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
