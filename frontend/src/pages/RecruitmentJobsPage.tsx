import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Briefcase, Plus, Calendar, Building2, ExternalLink } from 'lucide-react'
import { api } from '../api/client'
import { useAuth } from '../context/AuthContext'

interface Job {
  id: string
  title: string
  department: string
  description: string
  deadline: string | null
  is_active: boolean
  posted_by: string | null
  created_at: string
}

export default function RecruitmentJobsPage() {
  const { user } = useAuth()
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [showCreate, setShowCreate] = useState(false)
  const [title, setTitle] = useState('')
  const [department, setDepartment] = useState('')
  const [description, setDescription] = useState('')
  const [deadline, setDeadline] = useState('')
  const [creating, setCreating] = useState(false)
  const [msg, setMsg] = useState('')
  const [err, setErr] = useState('')

  const isAllowed = user?.roles.some((r) => ['manager', 'admin'].includes(r)) ?? false
  const isAdmin = user?.roles.includes('admin') ?? false

  const loadJobs = () => {
    api.recruitmentJobs()
      .then(setJobs)
      .catch(() => setJobs([]))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    if (isAllowed) loadJobs()
    else setLoading(false)
  }, [user, isAllowed])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title || !department || !description) return
    setCreating(true)
    setErr('')
    try {
      await api.recruitmentCreateJob({ title, department, description, deadline: deadline || undefined })
      setMsg('Job posting created successfully.')
      setShowCreate(false)
      setTitle('')
      setDepartment('')
      setDescription('')
      setDeadline('')
      loadJobs()
    } catch (error: unknown) {
      setErr(error instanceof Error ? error.message : 'Failed to create job.')
    } finally {
      setCreating(false)
    }
  }

  if (!isAllowed) {
    return <div className="alert alert-warning">Manager or Admin access only.</div>
  }

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-3xl font-display font-bold">
            <span className="text-gradient gradient-primary bg-clip-text">Recruitment</span>
          </h1>
          <p className="text-sm text-base-content/60 mt-1">Manage job postings and applicants</p>
        </div>
        {isAdmin && (
          <motion.button
            whileTap={{ scale: 0.95 }}
            className="btn btn-primary btn-glow gap-2"
            onClick={() => setShowCreate(true)}
          >
            <Plus className="w-4 h-4" /> Create Job
          </motion.button>
        )}
      </div>

      {msg && <div className="alert alert-success mb-4 rounded-xl">{msg}</div>}
      {err && <div className="alert alert-error mb-4 rounded-xl">{err}</div>}

      {loading ? (
        <div className="flex justify-center py-20">
          <span className="loading loading-spinner loading-lg text-primary" />
        </div>
      ) : jobs.length === 0 ? (
        <div className="text-center py-20 text-base-content/50">
          <Briefcase className="w-16 h-16 mx-auto mb-4 opacity-30" />
          <p className="text-lg">No job postings yet.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {jobs.map((job, i) => (
            <motion.div
              key={job.id}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <Link
                to={`/recruitment/jobs/${job.id}`}
                className="card bg-base-100 shadow-md card-interactive hover:shadow-card-hover transition-all duration-300 h-full"
              >
                <div className="card-body">
                  <div className="flex items-start justify-between gap-2">
                    <h2 className="card-title text-base">{job.title}</h2>
                    <span
                      className={`badge badge-sm shrink-0 ${
                        job.is_active ? 'badge-success' : 'badge-ghost'
                      }`}
                    >
                      {job.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                  <div className="flex items-center gap-2 text-sm text-base-content/60">
                    <Building2 className="w-3.5 h-3.5" />
                    <span>{job.department}</span>
                  </div>
                  {job.deadline && (
                    <div className="flex items-center gap-2 text-sm text-base-content/60">
                      <Calendar className="w-3.5 h-3.5" />
                      <span>Deadline: {new Date(job.deadline).toLocaleDateString()}</span>
                    </div>
                  )}
                  <p className="text-sm text-base-content/70 line-clamp-2 mt-1">
                    {job.description}
                  </p>
                  <div className="card-actions justify-end mt-2">
                    <span className="text-xs text-primary flex items-center gap-1">
                      View details <ExternalLink className="w-3 h-3" />
                    </span>
                  </div>
                </div>
              </Link>
            </motion.div>
          ))}
        </div>
      )}

      {showCreate && (
        <dialog open className="modal modal-open">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="modal-box max-w-lg"
          >
            <h3 className="font-bold text-lg mb-4">Create Job Posting</h3>
            <form onSubmit={handleCreate} className="space-y-4">
              <label className="form-control">
                <span className="label-text text-sm font-medium mb-1">Title *</span>
                <input
                  className="input input-bordered w-full rounded-xl"
                  placeholder="e.g. Backend Engineer"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  required
                />
              </label>
              <label className="form-control">
                <span className="label-text text-sm font-medium mb-1">Department *</span>
                <input
                  className="input input-bordered w-full rounded-xl"
                  placeholder="e.g. Engineering"
                  value={department}
                  onChange={(e) => setDepartment(e.target.value)}
                  required
                />
              </label>
              <label className="form-control">
                <span className="label-text text-sm font-medium mb-1">Description *</span>
                <textarea
                  className="textarea textarea-bordered w-full rounded-xl"
                  rows={4}
                  placeholder="Job description..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  required
                />
              </label>
              <label className="form-control">
                <span className="label-text text-sm font-medium mb-1">Deadline (optional)</span>
                <input
                  type="date"
                  className="input input-bordered w-full rounded-xl"
                  value={deadline}
                  onChange={(e) => setDeadline(e.target.value)}
                />
              </label>
              <div className="modal-action">
                <button type="button" className="btn btn-ghost" onClick={() => setShowCreate(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={creating}>
                  {creating ? <span className="loading loading-spinner loading-sm" /> : 'Create'}
                </button>
              </div>
            </form>
          </motion.div>
          <form method="dialog" className="modal-backdrop">
            <button type="button" onClick={() => setShowCreate(false)}>close</button>
          </form>
        </dialog>
      )}
    </div>
  )
}
