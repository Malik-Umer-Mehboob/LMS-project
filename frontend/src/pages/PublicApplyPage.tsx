import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Briefcase, Upload, CheckCircle, AlertCircle, User, Mail, Phone } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface JobInfo {
  id: string
  title: string
  department: string
  description: string
  deadline: string | null
}

export default function PublicApplyPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const [job, setJob] = useState<JobInfo | null>(null)
  const [loading, setLoading] = useState(true)
  const [jobError, setJobError] = useState('')

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [success, setSuccess] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch(`${API_URL}/api/public/jobs/`)
      .then((r) => r.json())
      .then((jobs: JobInfo[]) => {
        const found = jobs.find((j) => j.id === jobId)
        if (found) setJob(found)
        else setJobError('Job posting not found or no longer active.')
      })
      .catch(() => setJobError('Failed to load job details.'))
      .finally(() => setLoading(false))
  }, [jobId])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!file || !name || !email) return
    setSubmitting(true)
    setError('')

    const formData = new FormData()
    formData.append('job_id', jobId!)
    formData.append('name', name)
    formData.append('email', email)
    formData.append('phone', phone)
    formData.append('resume_file', file)

    try {
      const res = await fetch(`${API_URL}/api/public/apply/`, {
        method: 'POST',
        body: formData,
      })
      const data = await res.json()
      if (res.ok) {
        setSuccess(true)
      } else {
        setError(data.error || 'Something went wrong.')
      }
    } catch {
      setError('Network error. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 via-indigo-950 to-violet-950">
        <span className="loading loading-spinner loading-lg text-primary" />
      </div>
    )
  }

  if (jobError) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 via-indigo-950 to-violet-950 p-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-panel rounded-3xl p-8 md:p-10 shadow-2xl max-w-md w-full text-center"
        >
          <AlertCircle className="w-16 h-16 text-error mx-auto mb-4" />
          <h1 className="text-2xl font-bold mb-2">Position Not Found</h1>
          <p className="text-base-content/60">{jobError}</p>
        </motion.div>
      </div>
    )
  }

  if (success) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 via-indigo-950 to-violet-950 p-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="glass-panel rounded-3xl p-8 md:p-10 shadow-2xl max-w-md w-full text-center"
        >
          <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ delay: 0.2, type: 'spring' }}>
            <CheckCircle className="w-20 h-20 text-success mx-auto mb-6" />
          </motion.div>
          <h1 className="text-2xl font-bold mb-3">Application Received!</h1>
          <p className="text-base-content/70">
            Thank you, your application has been received. We will be in touch.
          </p>
        </motion.div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 via-indigo-950 to-violet-950 p-4">
      <div
        className="absolute inset-0 opacity-30"
        style={{
          background:
            'radial-gradient(ellipse at 20% 50%, rgba(99,102,241,0.3) 0%, transparent 60%), radial-gradient(ellipse at 80% 20%, rgba(139,92,246,0.25) 0%, transparent 50%), radial-gradient(ellipse at 50% 80%, rgba(14,165,233,0.2) 0%, transparent 50%)',
        }}
      />
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="relative glass-panel rounded-3xl p-8 md:p-10 shadow-2xl max-w-lg w-full"
      >
        <div className="flex items-center gap-3 mb-2">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center shadow-glow">
            <Briefcase className="w-5 h-5 text-white" />
          </div>
          <span className="font-display font-bold text-lg">SentientAI</span>
        </div>

        <div className="mb-6">
          <h1 className="text-2xl font-bold mt-4 mb-1">{job?.title}</h1>
          <p className="text-sm text-base-content/60">
            {job?.department}
            {job?.deadline && <> · Deadline: {new Date(job.deadline).toLocaleDateString()}</>}
          </p>
        </div>

        {error && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="alert alert-error rounded-xl mb-4 text-sm">
            <AlertCircle className="w-4 h-4" />
            <span>{error}</span>
          </motion.div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <label className="form-control">
            <span className="label-text text-sm font-medium mb-1">Full Name *</span>
            <div className="relative">
              <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-base-content/40" />
              <input
                type="text"
                className="input input-bordered w-full rounded-xl pl-10"
                placeholder="Your full name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
              />
            </div>
          </label>

          <label className="form-control">
            <span className="label-text text-sm font-medium mb-1">Email *</span>
            <div className="relative">
              <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-base-content/40" />
              <input
                type="email"
                className="input input-bordered w-full rounded-xl pl-10"
                placeholder="your.email@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
          </label>

          <label className="form-control">
            <span className="label-text text-sm font-medium mb-1">Phone (optional)</span>
            <div className="relative">
              <Phone className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-base-content/40" />
              <input
                type="tel"
                className="input input-bordered w-full rounded-xl pl-10"
                placeholder="+1 (555) 000-0000"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
              />
            </div>
          </label>

          <label className="form-control">
            <span className="label-text text-sm font-medium mb-1">Resume (PDF only, max 5MB) *</span>
            <div
              className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-colors ${
                file ? 'border-success bg-success/5' : 'border-base-300 hover:border-primary/50'
              }`}
              onClick={() => document.getElementById('resume-input')?.click()}
            >
              <Upload className={`w-8 h-8 mx-auto mb-2 ${file ? 'text-success' : 'text-base-content/30'}`} />
              {file ? (
                <p className="text-sm font-medium text-success">{file.name}</p>
              ) : (
                <p className="text-sm text-base-content/50">Click to select your resume PDF</p>
              )}
              <input
                id="resume-input"
                type="file"
                accept=".pdf,application/pdf"
                className="hidden"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
              />
            </div>
          </label>

          <motion.button
            whileTap={{ scale: 0.98 }}
            type="submit"
            className="btn btn-primary w-full rounded-xl btn-glow mt-2"
            disabled={submitting || !name || !email || !file}
          >
            {submitting ? <span className="loading loading-spinner loading-sm" /> : 'Submit Application'}
          </motion.button>
        </form>
      </motion.div>
    </div>
  )
}
