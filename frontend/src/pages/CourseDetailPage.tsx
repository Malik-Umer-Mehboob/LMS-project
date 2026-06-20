import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Play, BookOpen, HelpCircle, FileText, ChevronDown } from 'lucide-react'
import { api, CourseDetail } from '../api/client'
import { CourseWorkspacePanel } from '../components/CourseWorkspacePanel'

const typeIcon: Record<string, typeof Play> = {
  video: Play,
  article: BookOpen,
  quiz: HelpCircle,
  assignment: FileText,
}

export default function CourseDetailPage() {
  const { slug } = useParams()
  const [course, setCourse] = useState<CourseDetail | null>(null)
  const [enrolled, setEnrolled] = useState(false)

  useEffect(() => {
    if (slug) {
      api.course(slug).then(setCourse)
      api.myEnrollments().then((list) => {
        if (slug && list.some((e) => e.course.slug === slug)) setEnrolled(true)
      }).catch(() => {})
    }
  }, [slug])

  const handleEnroll = async () => {
    if (!course) return
    await api.enroll(course.id)
    setEnrolled(true)
  }

  if (!course) {
    return (
      <div className="space-y-4">
        <div className="skeleton-shimmer h-12 w-64 rounded-xl" />
        <div className="skeleton-shimmer h-48 rounded-2xl" />
      </div>
    )
  }

  const modules = course.modules || []
  const firstLesson = modules[0]?.lessons?.[0]

  return (
    <div>
      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        className="rounded-3xl overflow-hidden mb-8 relative min-h-[200px] bg-gradient-to-br from-primary/30 via-secondary/20 to-accent/20 border border-base-300/40"
      >
        <div className="absolute inset-0 bg-gradient-to-t from-base-100 via-transparent to-transparent" />
        <div className="relative p-8 md:p-10">
          <span className="badge badge-primary badge-outline mb-3 capitalize">{course.difficulty || 'course'}</span>
          <h1 className="font-display text-3xl md:text-4xl font-bold">{course.title}</h1>
          <p className="text-base-content/70 mt-3 max-w-2xl">{course.summary}</p>
          <div className="flex flex-wrap gap-3 mt-6">
            <motion.button whileTap={{ scale: 0.98 }} className="btn btn-primary rounded-xl btn-glow" onClick={handleEnroll} disabled={enrolled}>
              {enrolled ? 'Enrolled ✓' : 'Enroll now'}
            </motion.button>
            {firstLesson && (
              <Link to={`/learn/${slug}/${firstLesson.id}`} className="btn btn-outline rounded-xl gap-2">
                <Play className="w-4 h-4" /> Start learning
              </Link>
            )}
          </div>
        </div>
      </motion.div>

      <h2 className="font-display font-semibold text-xl mb-4">Curriculum</h2>
      <div className="space-y-3">
        {modules.map((m, mi) => (
          <motion.div
            key={m.id}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: mi * 0.08 }}
            className="collapse collapse-arrow glass-panel rounded-2xl border border-base-300/40"
          >
            <input type="checkbox" defaultChecked={mi === 0} />
            <div className="collapse-title font-semibold flex items-center gap-2">
              <ChevronDown className="w-4 h-4" /> {m.title}
            </div>
            <div className="collapse-content">
              <ul className="space-y-2 pb-2">
                {m.lessons?.map((l) => {
                  const Icon = typeIcon[l.content_type] || BookOpen
                  return (
                    <li key={l.id}>
                      <Link
                        to={`/learn/${slug}/${l.id}`}
                        className="flex items-center gap-3 px-4 py-3 rounded-xl hover:bg-primary/10 transition-colors group"
                      >
                        <Icon className="w-4 h-4 text-primary" />
                        <span className="group-hover:text-primary transition-colors">{l.title}</span>
                        <span className="badge badge-ghost badge-sm ml-auto capitalize">{l.content_type}</span>
                      </Link>
                    </li>
                  )
                })}
              </ul>
            </div>
          </motion.div>
        ))}
      </div>

      {enrolled && <CourseWorkspacePanel courseId={course.id} />}
    </div>
  )
}
