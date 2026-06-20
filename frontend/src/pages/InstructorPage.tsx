import { useEffect, useState } from 'react'
import { api, API_URL } from '../api/client'
import { useAuth } from '../context/AuthContext'
import { FileText, Link2, FileDown, Clock, User } from 'lucide-react'

type Submission = Awaited<ReturnType<typeof api.instructorSubmissions>>[number]

export default function InstructorPage() {
  const { user } = useAuth()
  const [subs, setSubs] = useState<Submission[]>([])
  const [grading, setGrading] = useState<Submission | null>(null)
  const [score, setScore] = useState(85)
  const [feedback, setFeedback] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    if (user?.roles.some((r) => ['instructor', 'admin'].includes(r))) {
      api.instructorSubmissions().then(setSubs).catch(() => setSubs([]))
    }
  }, [user])

  const openGrade = (s: Submission) => {
    setGrading(s)
    setScore(85)
    setFeedback('')
  }

  const grade = async () => {
    if (!grading) return
    setSubmitting(true)
    try {
      await api.gradeSubmission(grading.id, score, feedback)
      setGrading(null)
      setSubs(await api.instructorSubmissions())
    } finally {
      setSubmitting(false)
    }
  }

  if (!user?.roles.some((r) => ['instructor', 'admin'].includes(r))) {
    return <div className="alert alert-warning">Instructor access only.</div>
  }

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Grading queue</h1>
      <table className="table bg-base-100">
        <thead>
          <tr>
            <th>Learner</th>
            <th>Course</th>
            <th>Assignment</th>
            <th>Submitted</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {subs.map((s) => (
            <tr key={s.id}>
              <td className="font-medium">{s.learner}</td>
              <td className="text-base-content/70">{s.course}</td>
              <td>{s.assignment}</td>
              <td className="text-xs text-base-content/50">
                {s.submitted_at ? new Date(s.submitted_at).toLocaleDateString() : '—'}
              </td>
              <td className="flex gap-2">
                <button className="btn btn-sm btn-primary" onClick={() => openGrade(s)}>
                  Grade
                </button>
                {s.file_url && (
                  <a
                    className="btn btn-sm btn-ghost"
                    href={`${API_URL}${s.file_url}`}
                    target="_blank"
                    rel="noreferrer"
                  >
                    <FileDown className="w-4 h-4" /> File
                  </a>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {subs.length === 0 && <p className="text-base-content/60 mt-4">No pending submissions.</p>}

      {grading && (
        <dialog className="modal modal-open">
          <div className="modal-box max-w-2xl">
            {/* Header */}
            <h3 className="font-bold text-lg mb-1">Grade submission</h3>
            <div className="flex flex-wrap gap-4 text-sm text-base-content/60 mb-5">
              <span className="flex items-center gap-1">
                <User className="w-3.5 h-3.5" /> {grading.learner}
              </span>
              <span className="font-medium text-base-content">{grading.assignment}</span>
              {grading.submitted_at && (
                <span className="flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5" />
                  {new Date(grading.submitted_at).toLocaleString()}
                </span>
              )}
            </div>

            {/* ── Submission content ── */}
            <div className="bg-base-200 rounded-xl p-4 mb-5 border border-base-300/60">
              <p className="text-xs font-semibold text-base-content/50 uppercase tracking-wider mb-3">
                Learner's submission
              </p>

              {grading.content_text ? (
                <div className="flex gap-2">
                  <FileText className="w-4 h-4 mt-0.5 shrink-0 text-primary" />
                  <p className="text-sm whitespace-pre-wrap leading-relaxed">{grading.content_text}</p>
                </div>
              ) : grading.url ? (
                <div className="flex gap-2 items-center">
                  <Link2 className="w-4 h-4 shrink-0 text-primary" />
                  <a
                    href={grading.url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-sm text-primary underline break-all"
                  >
                    {grading.url}
                  </a>
                </div>
              ) : grading.file_url ? (
                <div className="flex gap-2 items-center">
                  <FileDown className="w-4 h-4 shrink-0 text-primary" />
                  <a
                    href={`${API_URL}${grading.file_url}`}
                    target="_blank"
                    rel="noreferrer"
                    className="text-sm text-primary underline"
                  >
                    Download submitted file
                  </a>
                </div>
              ) : (
                <p className="text-sm text-base-content/40 italic">No submission content available.</p>
              )}
            </div>

            {/* ── Grade inputs ── */}
            <label className="block text-sm font-semibold mb-1">Score (0–100)</label>
            <input
              type="number"
              min={0}
              max={100}
              className="input input-bordered w-full mb-3"
              value={score}
              onChange={(e) => setScore(+e.target.value)}
            />
            <label className="block text-sm font-semibold mb-1">Feedback for learner</label>
            <textarea
              className="textarea textarea-bordered w-full"
              rows={4}
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
              placeholder="Write your feedback here..."
            />

            <div className="modal-action">
              <button className="btn" onClick={() => setGrading(null)} disabled={submitting}>
                Cancel
              </button>
              <button className="btn btn-primary" onClick={grade} disabled={submitting}>
                {submitting ? <span className="loading loading-spinner loading-sm" /> : 'Submit grade'}
              </button>
            </div>
          </div>
          <form method="dialog" className="modal-backdrop" onClick={() => setGrading(null)} />
        </dialog>
      )}
    </div>
  )
}
