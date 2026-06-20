import { FormEvent, useEffect, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { UserPlus, ArrowRight } from 'lucide-react'
import { api, Department } from '../api/client'
import { useAuth } from '../context/AuthContext'

export default function RegisterPage() {
  const { user, register, loading } = useAuth()
  const [departments, setDepartments] = useState<Department[]>([])
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [departmentId, setDepartmentId] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    api.departments().then(setDepartments).catch(() => {})
  }, [])

  if (!loading && user) return <Navigate to="/dashboard" replace />

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    const domain = email.toLowerCase().split('@')[1] || ''
    if (domain !== 'sentientai.com' && domain !== 'lms.local' && domain !== 'test.local') {
      setError('Registration is limited to @sentientai.com employee accounts.')
      return
    }
    if (password.length < 8 || !/[A-Za-z]/.test(password) || !/\d/.test(password)) {
      setError('Password must be 8+ chars with a letter and number.')
      return
    }
    setSubmitting(true)
    try {
      await register({ email, password, full_name: fullName, department_id: departmentId || undefined })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Registration failed')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center gradient-mesh bg-base-200 p-6">
      <motion.div
        initial={{ opacity: 0, scale: 0.96, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        className="w-full max-w-md glass-panel rounded-3xl p-8 md:p-10 shadow-2xl border border-base-300/40"
      >
        <div className="flex justify-center mb-6">
          <div className="w-14 h-14 rounded-2xl gradient-primary flex items-center justify-center text-white shadow-glow">
            <UserPlus className="w-7 h-7" />
          </div>
        </div>
        <h1 className="font-display text-2xl font-bold text-center">Create account</h1>
        <p className="text-center text-sm text-base-content/50 mt-1 mb-8">Join your team&apos;s learning hub</p>
        {error && <div className="alert alert-error rounded-xl text-sm mb-4">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-4">
          <input className="input input-bordered w-full rounded-xl" placeholder="Full name" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
          <input type="email" className="input input-bordered w-full rounded-xl" placeholder="you@sentientai.com" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <input type="password" className="input input-bordered w-full rounded-xl" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          <select className="select select-bordered w-full rounded-xl" value={departmentId} onChange={(e) => setDepartmentId(e.target.value)}>
            <option value="">Department (optional)</option>
            {departments.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
          <motion.button whileTap={{ scale: 0.98 }} type="submit" disabled={submitting} className="btn btn-primary w-full rounded-xl btn-glow h-12 gap-2">
            {submitting ? <span className="loading loading-spinner" /> : <>Register <ArrowRight className="w-5 h-5" /></>}
          </motion.button>
        </form>
        <p className="text-center text-sm mt-6 text-base-content/60">
          Have an account? <Link to="/login" className="link link-primary font-semibold">Sign in</Link>
        </p>
      </motion.div>
    </div>
  )
}
