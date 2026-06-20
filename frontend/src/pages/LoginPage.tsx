import { FormEvent, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Mail, Lock, ArrowRight, Sparkles } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function LoginPage() {
  const { user, login, loading } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  if (!loading && user) return <Navigate to="/dashboard" replace />

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await login(email, password)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen flex gradient-mesh bg-base-200">
      <motion.div
        initial={{ opacity: 0, x: -40 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="hidden lg:flex lg:w-1/2 relative overflow-hidden items-center justify-center p-12"
      >
        <div className="absolute inset-0 gradient-primary opacity-90" />
        <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZyBmaWxsPSJub25lIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiPjxwYXRoIGQ9Ik0zNiAxOGMtOS45NDEgMC0xOCA4LjA1OS0xOCAxOHM4LjA1OSAxOCAxOCAxOCAxOC04LjA1OSAxOC0xOC04LjA1OS0xOC0xOC0xOHoiIHN0cm9rZT0icmdiYSgyNTUsMjU1LDI1NSwwLjA4KSIgc3Ryb2tlLXdpZHRoPSIuNSIvPjwvZz48L3N2Zz4=')] opacity-40" />
        <div className="relative z-10 text-primary-content max-w-md">
          <motion.div animate={{ y: [0, -8, 0] }} transition={{ duration: 4, repeat: Infinity }} className="mb-8">
            <Sparkles className="w-12 h-12 opacity-90" />
          </motion.div>
          <h1 className="font-display text-4xl font-bold leading-tight mb-4">
            Grow your data career with clarity
          </h1>
          <p className="text-primary-content/80 text-lg leading-relaxed">
            Tracks, skill gaps, certificates, and manager insights — built for analytics teams.
          </p>
          <div className="flex gap-6 mt-10 text-sm text-primary-content/70">
            <div><span className="block text-2xl font-bold text-white">40+</span> Skills</div>
            <div><span className="block text-2xl font-bold text-white">3</span> Learning tracks</div>
            <div><span className="block text-2xl font-bold text-white">∞</span> Growth</div>
          </div>
        </div>
      </motion.div>

      <div className="flex-1 flex items-center justify-center p-6 md:p-12">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="w-full max-w-md"
        >
          <div className="glass-panel rounded-3xl p-8 md:p-10 shadow-2xl">
            <div className="lg:hidden flex justify-center mb-6">
              <div className="w-12 h-12 rounded-2xl gradient-primary flex items-center justify-center text-white font-display font-bold shadow-glow">
                L
              </div>
            </div>
            <h2 className="font-display text-2xl font-bold text-center mb-1">Welcome back</h2>
            <p className="text-center text-base-content/50 text-sm mb-8">Sign in to continue learning</p>

            {error && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="alert alert-error text-sm mb-4 rounded-xl"
              >
                {error}
              </motion.div>
            )}

            <form onSubmit={handleSubmit} className="space-y-5">
              <label className="form-control">
                <span className="label-text font-medium mb-1">Email</span>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-base-content/40" />
                  <input
                    type="email"
                    className="input input-bordered w-full pl-11 rounded-xl focus:input-primary transition-all"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="you@sentientai.com"
                    required
                  />
                </div>
              </label>
              <label className="form-control">
                <span className="label-text font-medium mb-1">Password</span>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-base-content/40" />
                  <input
                    type="password"
                    className="input input-bordered w-full pl-11 rounded-xl focus:input-primary transition-all"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                  />
                </div>
              </label>
              <motion.button
                whileHover={{ scale: 1.01 }}
                whileTap={{ scale: 0.98 }}
                type="submit"
                disabled={submitting}
                className="btn btn-primary w-full rounded-xl btn-glow gap-2 h-12 text-base"
              >
                {submitting ? (
                  <span className="loading loading-spinner" />
                ) : (
                  <>
                    Sign in <ArrowRight className="w-5 h-5" />
                  </>
                )}
              </motion.button>
            </form>

            <p className="text-center text-sm mt-8 text-base-content/60">
              New here?{' '}
              <Link to="/register" className="link link-primary font-semibold hover:underline">
                Create account
              </Link>
            </p>
            <p className="text-center text-xs mt-4 text-base-content/40">
              SentientAI employees only (@sentientai.com). Demo: learner1@lms.local / learner1234
            </p>
          </div>
        </motion.div>
      </div>
    </div>
  )
}
