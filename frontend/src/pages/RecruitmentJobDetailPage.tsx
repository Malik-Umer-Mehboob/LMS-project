import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowLeft, Download, Star, Send, FileText, Users, Lightbulb } from 'lucide-react'
import { api } from '../api/client'
import { useAuth } from '../context/AuthContext'

interface JobDetail {
  id: string
  title: string
  department: string
  description: string
  deadline: string | null
  is_active: boolean
  posted_by: string | null
  created_at: string
}

interface ApplicantRow {
  id: string
  name: string
  email: string
  phone: string
  applied_at: string
  resume_file: string
}

interface Suggestion {
  id: string
  name: string
  email: string
  previous_job_title: string
  rating: number
}

export default function RecruitmentJobDetailPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const { user } = useAuth()
  const [job, setJob] = useState<JobDetail | null>(null)
  const [applicants, setApplicants] = useState<ApplicantRow[]>([])
  const [suggestions, setSuggestions] = useState<Suggestion[]>([])
  const [loading, setLoading] = useState(true)
  const [msg, setMsg] = useState('')
  const [err, setErr] = useState('')

  // Review modal
  const [reviewTarget, setReviewTarget] = useState<ApplicantRow | null>(null)
  const [rating, setRating] = useState('5')
  const [notes, setNotes] = useState('')
  const [reviewStatus, setReviewStatus] = useState('Pending')
  const [submittingReview, setSubmittingReview] = useState(false)

  // Rejection
  const [rejectingId, setRejectingId] = useState<string | null>(null)

  const isAllowed = user?.roles.some((r) => ['manager', 'admin'].includes(r)) ?? false

  const loadData = async () => {
    if (!jobId) return
    try {
      const [j, a, s] = await Promise.all([
        api.recruitmentJob(jobId),
        api.recruitmentApplicants(jobId),
        api.recruitmentSuggestions(jobId),
      ])
      setJob(j)
      setApplicants(a)
      setSuggestions(s)
    } catch {
      setErr('Failed to load job details.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (isAllowed) loadData()
    else setLoading(false)
  }, [jobId, user, isAllowed])

  const handleReview = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!reviewTarget) return
    setSubmittingReview(true)
    setErr('')
    try {
      await api.recruitmentReview(reviewTarget.id, {
        rating: parseInt(rating),
        notes,
        status: reviewStatus,
      })
      setMsg(`Review saved for ${reviewTarget.name}.`)
      setReviewTarget(null)
      setNotes('')
      setRating('5')
      setReviewStatus('Pending')
    } catch (error: unknown) {
      setErr(error instanceof Error ? error.message : 'Failed to save review.')
    } finally {
      setSubmittingReview(false)
    }
  }

  const handleReject = async (applicant: ApplicantRow) => {
    setRejectingId(applicant.id)
    setErr('')
    try {
      await api.recruitmentRejectEmail(applicant.id)
      setMsg(`Rejection email sent to ${applicant.name}.`)
    } catch (error: unknown) {
      setErr(error instanceof Error ? error.message : 'Failed to send rejection email.')
    } finally {
      setRejectingId(null)
    }
  }

  if (!isAllowed) {
    return <div className="alert alert-warning">Manager or Admin access only.</div>
  }

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <span className="loading loading-spinner loading-lg text-primary" />
      </div>
    )
  }

  if (!job) {
    return <div className="alert alert-error">Job not found.</div>
  }

  return (
    <div>
      <Link to="/recruitment/jobs" className="btn btn-ghost btn-sm gap-2 mb-4">
        <ArrowLeft className="w-4 h-4" /> Back to Jobs
      </Link>

      {msg && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="alert alert-success mb-4 rounded-xl">
          {msg}
          <button type="button" className="btn btn-ghost btn-xs" onClick={() => setMsg('')}>✕</button>
        </motion.div>
      )}
      {err && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="alert alert-error mb-4 rounded-xl">
          {err}
          <button type="button" className="btn btn-ghost btn-xs" onClick={() => setErr('')}>✕</button>
        </motion.div>
      )}

      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="card bg-base-100 shadow-md mb-8">
        <div className="card-body">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <h1 className="text-2xl font-bold">{job.title}</h1>
              <p className="text-sm text-base-content/60 mt-1">
                {job.department}
                {job.deadline && <> · Deadline: {new Date(job.deadline).toLocaleDateString()}</>}
              </p>
            </div>
            <span className={`badge ${job.is_active ? 'badge-success' : 'badge-ghost'}`}>
              {job.is_active ? 'Active' : 'Inactive'}
            </span>
          </div>
          <p className="text-sm text-base-content/80 mt-3 whitespace-pre-wrap">{job.description}</p>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
        <div className="stat bg-base-100 shadow rounded-xl">
          <div className="stat-figure text-primary"><Users className="w-6 h-6" /></div>
          <div className="stat-title">Applicants</div>
          <div className="stat-value text-primary">{applicants.length}</div>
        </div>
        <div className="stat bg-base-100 shadow rounded-xl">
          <div className="stat-figure text-accent"><Lightbulb className="w-6 h-6" /></div>
          <div className="stat-title">Suggestions</div>
          <div className="stat-value text-accent">{suggestions.length}</div>
        </div>
      </div>

      <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
        <FileText className="w-5 h-5 text-primary" /> Applicants
      </h2>
      <div className="overflow-x-auto mb-10">
        <table className="table bg-base-100 shadow-sm rounded-xl">
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Applied</th>
              <th>Resume</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {applicants.length === 0 && (
              <tr>
                <td colSpan={5} className="text-center text-base-content/50 py-8">
                  No applicants yet.
                </td>
              </tr>
            )}
            {applicants.map((a) => (
              <tr key={a.id}>
                <td className="font-medium">{a.name}</td>
                <td className="text-sm">{a.email}</td>
                <td className="text-sm">{new Date(a.applied_at).toLocaleDateString()}</td>
                <td>
                  <a
                    href={a.resume_file}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="btn btn-ghost btn-xs gap-1"
                  >
                    <Download className="w-3.5 h-3.5" /> PDF
                  </a>
                </td>
                <td>
                  <div className="flex gap-1">
                    <button
                      type="button"
                      className="btn btn-outline btn-xs gap-1"
                      onClick={() => {
                        setReviewTarget(a)
                        setRating('5')
                        setNotes('')
                        setReviewStatus('Pending')
                      }}
                    >
                      <Star className="w-3.5 h-3.5" /> Review
                    </button>
                    <button
                      type="button"
                      className="btn btn-error btn-outline btn-xs gap-1"
                      disabled={rejectingId === a.id}
                      onClick={() => handleReject(a)}
                    >
                      {rejectingId === a.id ? (
                        <span className="loading loading-spinner loading-xs" />
                      ) : (
                        <><Send className="w-3.5 h-3.5" /> Reject</>
                      )}
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {suggestions.length > 0 && (
        <>
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <Lightbulb className="w-5 h-5 text-accent" /> Suggested Past Applicants
          </h2>
          <div className="overflow-x-auto mb-8">
            <table className="table bg-base-100/60 shadow-sm rounded-xl">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Previous Role</th>
                  <th>Rating</th>
                </tr>
              </thead>
              <tbody>
                {suggestions.map((s) => (
                  <tr key={s.id}>
                    <td className="font-medium">{s.name}</td>
                    <td className="text-sm">{s.email}</td>
                    <td className="text-sm">{s.previous_job_title}</td>
                    <td>
                      <div className="flex items-center gap-1">
                        <Star className="w-4 h-4 text-warning fill-warning" />
                        <span className="font-semibold">{s.rating}</span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}

      {reviewTarget && (
        <dialog open className="modal modal-open">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="modal-box max-w-md"
          >
            <h3 className="font-bold text-lg mb-1">Review Applicant</h3>
            <p className="text-sm text-base-content/60 mb-4">{reviewTarget.name} — {reviewTarget.email}</p>
            <form onSubmit={handleReview} className="space-y-4">
              <label className="form-control">
                <span className="label-text text-sm font-medium mb-1">Rating *</span>
                <select
                  className="select select-bordered w-full rounded-xl"
                  value={rating}
                  onChange={(e) => setRating(e.target.value)}
                >
                  {[1, 2, 3, 4, 5].map((v) => (
                    <option key={v} value={v}>
                      {'★'.repeat(v)}{'☆'.repeat(5 - v)} ({v})
                    </option>
                  ))}
                </select>
              </label>
              <label className="form-control">
                <span className="label-text text-sm font-medium mb-1">Notes</span>
                <textarea
                  className="textarea textarea-bordered w-full rounded-xl"
                  rows={3}
                  placeholder="Your assessment..."
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                />
              </label>
              <label className="form-control">
                <span className="label-text text-sm font-medium mb-1">Status</span>
                <select
                  className="select select-bordered w-full rounded-xl"
                  value={reviewStatus}
                  onChange={(e) => setReviewStatus(e.target.value)}
                >
                  <option value="Pending">Pending</option>
                  <option value="Shortlisted">Shortlisted</option>
                  <option value="Rejected">Rejected</option>
                </select>
              </label>
              <div className="modal-action">
                <button type="button" className="btn btn-ghost" onClick={() => setReviewTarget(null)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={submittingReview}>
                  {submittingReview ? <span className="loading loading-spinner loading-sm" /> : 'Save Review'}
                </button>
              </div>
            </form>
          </motion.div>
          <form method="dialog" className="modal-backdrop">
            <button type="button" onClick={() => setReviewTarget(null)}>close</button>
          </form>
        </dialog>
      )}
    </div>
  )
}
