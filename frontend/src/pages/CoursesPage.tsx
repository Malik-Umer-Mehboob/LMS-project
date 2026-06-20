import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Search, Clock, BarChart3, ArrowRight } from 'lucide-react'
import { api } from '../api/client'
import PageHeader from '../components/ui/PageHeader'
import { HoverCard, staggerContainer, staggerItem } from '../components/ui/motion'

export default function CoursesPage() {
  const [courses, setCourses] = useState<{ id: string; slug: string; title: string; summary: string; difficulty?: string; estimated_minutes?: number }[]>([])
  const [q, setQ] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    api.courses(q || undefined).then((c) => setCourses(c as never)).finally(() => setLoading(false))
  }, [q])

  const difficultyColor: Record<string, string> = {
    beginner: 'badge-success',
    intermediate: 'badge-warning',
    advanced: 'badge-error',
  }

  return (
    <div>
      <PageHeader
        badge="Catalog"
        title="Courses"
        subtitle="Structured paths for data engineers, analysts, and BI developers"
      />

      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        className="relative max-w-xl mb-8"
      >
        <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-base-content/40" />
        <input
          className="input input-bordered w-full pl-12 rounded-2xl h-12 glass-panel focus:outline-none focus:ring-2 focus:ring-primary/30 transition-all"
          placeholder="Search courses…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
      </motion.div>

      {loading ? (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <div key={i} className="rounded-2xl h-56 skeleton-shimmer" />
          ))}
        </div>
      ) : (
        <motion.div
          variants={staggerContainer}
          initial="initial"
          animate="animate"
          className="grid md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          {courses.map((c) => (
            <motion.div key={c.slug} variants={staggerItem}>
              <HoverCard className="glass-panel border border-base-300/40 h-full overflow-hidden">
                <Link to={`/courses/${c.slug}`} className="block h-full group">
                  <div className="h-32 bg-gradient-to-br from-primary/20 via-secondary/10 to-accent/20 relative overflow-hidden">
                    <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 bg-gradient-to-t from-primary/30 to-transparent" />
                    <BarChart3 className="absolute bottom-4 right-4 w-10 h-10 text-primary/30" />
                  </div>
                  <div className="card-body">
                    <div className="flex gap-2 flex-wrap mb-2">
                      {c.difficulty && (
                        <span className={`badge badge-sm ${difficultyColor[c.difficulty] || 'badge-ghost'}`}>
                          {c.difficulty}
                        </span>
                      )}
                      {c.estimated_minutes && (
                        <span className="badge badge-ghost badge-sm gap-1">
                          <Clock className="w-3 h-3" /> {c.estimated_minutes}m
                        </span>
                      )}
                    </div>
                    <h2 className="font-display font-bold text-lg group-hover:text-primary transition-colors">
                      {c.title}
                    </h2>
                    <p className="text-sm text-base-content/60 line-clamp-2 mt-2">{c.summary}</p>
                    <span className="inline-flex items-center gap-1 text-primary text-sm font-semibold mt-4">
                      View course <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                    </span>
                  </div>
                </Link>
              </HoverCard>
            </motion.div>
          ))}
        </motion.div>
      )}
      {!loading && courses.length === 0 && (
        <p className="text-center text-base-content/50 py-16">No courses match your search.</p>
      )}
    </div>
  )
}
