import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { useAuth } from '../context/AuthContext'

export default function ManagerPage() {
  const { user } = useAuth()
  const [team, setTeam] = useState<
    { id: string; full_name: string; email: string; progress_percent: number; last_completed_at: string | null }[]
  >([])
  const [overview, setOverview] = useState({ team_size: 0, avg_completion: 0 })
  const [courseHeatmap, setCourseHeatmap] = useState<{
    users: { id: string; name: string }[]
    courses: { id: string; title: string }[]
    matrix: number[][]
  } | null>(null)
  const [completions, setCompletions] = useState<
    { user_name: string; course_title: string; completed_at: string; progress_percent: number }[]
  >([])
  const [courses, setCourses] = useState<{ id: string; title: string }[]>([])
  const [selected, setSelected] = useState<string[]>([])
  const [courseId, setCourseId] = useState('')
  const [msg, setMsg] = useState('')
  const [err, setErr] = useState('')
  const [assigning, setAssigning] = useState(false)
  const [showAssign, setShowAssign] = useState(false)

  const isManager = user?.roles.some((r) => ['manager', 'admin'].includes(r)) ?? false

  const loadDashboard = () => {
    api.managerTeam().then(setTeam).catch(() => setTeam([]))
    api.managerOverview().then(setOverview).catch(() => {})
    api.managerCourseHeatmap().then(setCourseHeatmap).catch(() => setCourseHeatmap(null))
    api.managerCompletions().then(setCompletions).catch(() => setCompletions([]))
    api.courses().then((c) => setCourses(c.map((x) => ({ id: x.id, title: x.title })))).catch(() => {})
  }

  useEffect(() => {
    if (isManager) loadDashboard()
  }, [user, isManager])

  const assign = async () => {
    if (!courseId || selected.length === 0) {
      setErr('Select a course and at least one team member.')
      return
    }
    setAssigning(true)
    setErr('')
    setMsg('')
    try {
      const res = await api.managerAssign(courseId, selected)
      setMsg(`Assigned to ${res.assigned_count} employee(s).`)
      setSelected([])
      setShowAssign(false)
      loadDashboard()
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : 'Assignment failed')
    } finally {
      setAssigning(false)
    }
  }

  const nudge = async (userId: string) => {
    await api.managerNudge(userId, 'Please continue your learning path.')
    setMsg('Nudge sent!')
  }

  const progressColor = (pct: number) => {
    if (pct >= 100) return 'bg-success text-success-content'
    if (pct >= 50) return 'bg-warning text-warning-content'
    if (pct > 0) return 'bg-orange-400 text-white'
    return 'bg-base-300 text-base-content/60'
  }

  const formatTs = (iso: string | null) => (iso ? new Date(iso).toLocaleString() : '—')

  if (!isManager) {
    return <div className="alert alert-warning">Manager access only.</div>
  }

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
        <h1 className="text-3xl font-bold">Manager Dashboard</h1>
        <button type="button" className="btn btn-primary" onClick={() => setShowAssign(true)}>
          Assign course
        </button>
      </div>

      {msg && <div className="alert alert-success mb-4">{msg}</div>}
      {err && <div className="alert alert-error mb-4">{err}</div>}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
        <div className="stat bg-base-100 shadow rounded-lg">
          <div className="stat-title">Team size</div>
          <div className="stat-value">{overview.team_size}</div>
        </div>
        <div className="stat bg-base-100 shadow rounded-lg">
          <div className="stat-title">Avg progress</div>
          <div className="stat-value">{overview.avg_completion}%</div>
        </div>
      </div>

      <h2 className="text-xl font-semibold mb-4">Team</h2>
      <div className="overflow-x-auto mb-8">
        <table className="table bg-base-100">
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Progress</th>
              <th>Last completion</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {team.length === 0 && (
              <tr><td colSpan={5} className="text-center text-base-content/50">No team members found</td></tr>
            )}
            {team.map((m) => (
              <tr key={m.id}>
                <td className="font-medium">{m.full_name}</td>
                <td className="text-sm">{m.email}</td>
                <td>
                  <div className="flex items-center gap-2">
                    <progress className="progress progress-primary w-32" value={m.progress_percent} max={100} />
                    <span className="text-sm">{m.progress_percent}%</span>
                  </div>
                </td>
                <td className="text-sm">{formatTs(m.last_completed_at)}</td>
                <td>
                  <button type="button" className="btn btn-xs btn-outline" onClick={() => nudge(m.id)}>Nudge</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h2 className="text-xl font-semibold mb-4">Completion audit</h2>
      <div className="overflow-x-auto mb-8">
        <table className="table table-sm bg-base-100">
          <thead>
            <tr><th>Employee</th><th>Course</th><th>Completed at</th><th>Progress</th></tr>
          </thead>
          <tbody>
            {completions.length === 0 && (
              <tr><td colSpan={4} className="text-center text-base-content/50">No completions yet</td></tr>
            )}
            {completions.map((c, i) => (
              <tr key={i}>
                <td>{c.user_name}</td>
                <td>{c.course_title}</td>
                <td>{formatTs(c.completed_at)}</td>
                <td>{c.progress_percent}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {courseHeatmap && courseHeatmap.courses.length > 0 && (
        <>
          <h2 className="text-xl font-semibold mb-4">Course progress heatmap</h2>
          <p className="text-sm text-base-content/50 mb-2">All team members × published courses (live from database)</p>
          <div className="overflow-x-auto mb-8">
            <table className="table table-sm bg-base-100">
              <thead>
                <tr>
                  <th className="sticky left-0 bg-base-100 z-10">Employee</th>
                  {courseHeatmap.courses.map((c) => (
                    <th key={c.id} className="text-xs whitespace-nowrap max-w-[8rem] truncate" title={c.title}>{c.title}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {courseHeatmap.users.map((u, i) => (
                  <tr key={u.id}>
                    <td className="font-medium sticky left-0 bg-base-100 z-10">{u.name}</td>
                    {courseHeatmap.matrix[i]?.map((pct, j) => (
                      <td key={j}>
                        <span className={`badge badge-sm ${progressColor(pct)}`} title={`${pct}%`}>
                          {pct}%
                        </span>
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}

      {showAssign && (
        <dialog open className="modal modal-open">
          <div className="modal-box max-w-lg">
            <h3 className="font-bold text-lg mb-4">Assign course</h3>
            <select
              className="select select-bordered w-full mb-4"
              value={courseId}
              onChange={(e) => setCourseId(e.target.value)}
            >
              <option value="">Select course</option>
              {courses.map((c) => (
                <option key={c.id} value={c.id}>{c.title}</option>
              ))}
            </select>
            <p className="text-sm font-medium mb-2">Team members</p>
            <div className="flex flex-col gap-2 max-h-48 overflow-y-auto mb-4">
              {team.map((m) => (
                <label key={m.id} className="label cursor-pointer justify-start gap-3 py-1">
                  <input
                    type="checkbox"
                    className="checkbox checkbox-sm"
                    checked={selected.includes(m.id)}
                    onChange={(e) => {
                      setSelected(e.target.checked ? [...selected, m.id] : selected.filter((id) => id !== m.id))
                    }}
                  />
                  <span>{m.full_name}</span>
                </label>
              ))}
            </div>
            <div className="modal-action">
              <button type="button" className="btn btn-ghost" onClick={() => setShowAssign(false)}>Cancel</button>
              <button type="button" className="btn btn-primary" disabled={assigning} onClick={assign}>
                {assigning ? <span className="loading loading-spinner loading-sm" /> : 'Assign'}
              </button>
            </div>
          </div>
          <form method="dialog" className="modal-backdrop"><button type="button" onClick={() => setShowAssign(false)}>close</button></form>
        </dialog>
      )}
    </div>
  )
}
