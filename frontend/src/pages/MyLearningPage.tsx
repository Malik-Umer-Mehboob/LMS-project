import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'

export default function MyLearningPage() {
  const [tab, setTab] = useState<'courses' | 'certs' | 'external'>('courses')
  const [enrollments, setEnrollments] = useState<
    { id: string; course: { slug: string; title: string }; progress_percent: number; completed_at: string | null }[]
  >([])

  useEffect(() => {
    api.myEnrollments().then(setEnrollments)
  }, [])

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">My Learning</h1>
      <div role="tablist" className="tabs tabs-boxed mb-6 w-fit">
        <button role="tab" className={`tab ${tab === 'courses' ? 'tab-active' : ''}`} onClick={() => setTab('courses')}>Courses</button>
        <button role="tab" className={`tab ${tab === 'certs' ? 'tab-active' : ''}`} onClick={() => setTab('certs')}>Certificates</button>
        <button role="tab" className={`tab ${tab === 'external' ? 'tab-active' : ''}`} onClick={() => setTab('external')}>External</button>
      </div>

      {tab === 'courses' && (
        <div className="grid gap-4">
          {enrollments.map((e) => (
            <div key={e.id} className="card bg-base-100 shadow">
              <div className="card-body">
                <h2 className="card-title">{e.course.title}</h2>
                <progress className="progress progress-primary w-full" value={e.progress_percent} max={100} />
                <p className="text-sm">
                  {e.progress_percent}%
                  {e.completed_at && (
                    <> · Completed {new Date(e.completed_at).toLocaleString()}</>
                  )}
                </p>
                <Link className="btn btn-primary btn-sm w-fit" to={`/courses/${e.course.slug}`}>Continue</Link>
              </div>
            </div>
          ))}
          {enrollments.length === 0 && <p className="text-base-content/60">No enrollments. <Link to="/courses">Browse courses</Link></p>}
        </div>
      )}

      {tab === 'certs' && <Link to="/my-learning/certifications" className="link">View all certificates →</Link>}
      {tab === 'external' && <Link to="/my-learning/external" className="link">Manage external learning →</Link>}
    </div>
  )
}
