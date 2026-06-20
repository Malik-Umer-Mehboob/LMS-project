import DOMPurify from 'dompurify'
import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { CheckCircle2, Circle, PlayCircle, ChevronLeft, Sparkles, Link2, Send, Pencil } from 'lucide-react'
import { api, LessonDetail } from '../api/client'
import { AnimatedProgress } from '../components/ui/motion'
import { CourseWorkspacePanel } from '../components/CourseWorkspacePanel'
import { useAuth } from '../context/AuthContext'

function markdownToHtml(md: string) {
  return md
    .replace(/^# (.*)/gm, '<h2 class="text-xl font-bold mt-4 mb-2">$1</h2>')
    .replace(/\n\n/g, '</p><p class="mb-3">')
    .replace(/\n/g, '<br/>')
}

const statusIcon = (s: string) => {
  if (s === 'completed') return <CheckCircle2 className="w-4 h-4 text-success shrink-0" />
  if (s === 'in_progress') return <PlayCircle className="w-4 h-4 text-warning shrink-0" />
  return <Circle className="w-4 h-4 text-base-content/30 shrink-0" />
}

// ── Add Video Link Panel (instructors / admins) ──────────────────────────────
function AddVideoPanel({ lessonId, onSaved }: { lessonId: string; onSaved: () => void }) {
  const [url, setUrl] = useState('')
  const [saving, setSaving] = useState(false)
  const [err, setErr] = useState('')

  const save = async () => {
    if (!url.trim()) return
    setSaving(true)
    setErr('')
    try {
      await api.setLessonVideo(lessonId, url.trim())
      setUrl('')
      onSaved()
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : 'Invalid URL or unsupported provider')
    } finally {
      setSaving(false)
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl border-2 border-dashed border-primary/30 bg-primary/5 p-6"
    >
      <div className="flex items-center gap-2 mb-3">
        <Link2 className="w-5 h-5 text-primary" />
        <p className="font-semibold text-sm">Add video link for this lesson</p>
      </div>
      <p className="text-xs text-base-content/50 mb-4">
        Paste a YouTube, Vimeo, Google Drive, or Loom URL. Learners will see the embedded player.
      </p>
      <div className="flex gap-2">
        <input
          id={`video-url-${lessonId}`}
          type="url"
          className="input input-bordered flex-1 text-sm"
          placeholder="https://www.youtube.com/watch?v=..."
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && save()}
        />
        <button
          id="save-video-url-btn"
          className="btn btn-primary gap-2"
          onClick={save}
          disabled={saving || !url.trim()}
        >
          {saving ? <span className="loading loading-spinner loading-sm" /> : <Send className="w-4 h-4" />}
          Save
        </button>
      </div>
      {err && <p className="text-error text-xs mt-2">{err}</p>}
    </motion.div>
  )
}

// ── Edit Video Link (inline) ─────────────────────────────────────────────────
function EditVideoButton({ lessonId, onSaved }: { lessonId: string; onSaved: () => void }) {
  const [open, setOpen] = useState(false)
  const [url, setUrl] = useState('')
  const [saving, setSaving] = useState(false)
  const [err, setErr] = useState('')

  const save = async () => {
    if (!url.trim()) return
    setSaving(true)
    setErr('')
    try {
      await api.setLessonVideo(lessonId, url.trim())
      setOpen(false)
      setUrl('')
      onSaved()
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : 'Invalid URL')
    } finally {
      setSaving(false)
    }
  }

  if (!open) {
    return (
      <button
        id="edit-video-url-btn"
        className="btn btn-sm btn-ghost gap-1"
        onClick={() => setOpen(true)}
      >
        <Pencil className="w-3.5 h-3.5" /> Change video
      </button>
    )
  }

  return (
    <div className="flex gap-2 flex-wrap">
      <input
        type="url"
        className="input input-sm input-bordered flex-1 min-w-48"
        placeholder="Paste new video URL..."
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && save()}
        autoFocus
      />
      <button className="btn btn-sm btn-primary" onClick={save} disabled={saving || !url.trim()}>
        {saving ? <span className="loading loading-spinner loading-xs" /> : 'Save'}
      </button>
      <button className="btn btn-sm btn-ghost" onClick={() => { setOpen(false); setErr('') }}>Cancel</button>
      {err && <p className="text-error text-xs w-full mt-1">{err}</p>}
    </div>
  )
}

// ── Main page ────────────────────────────────────────────────────────────────
export default function LearnPlayerPage() {
  const { slug, lessonId } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()
  const [lesson, setLesson] = useState<LessonDetail | null>(null)
  const [error, setError] = useState('')
  const [dwell, setDwell] = useState(0)
  const [completed, setCompleted] = useState(false)
  const videoRef = useRef<HTMLVideoElement>(null)
  const lastPost = useRef(0)

  const isInstructor = user?.roles.some((r) => ['instructor', 'admin'].includes(r)) ?? false

  const reload = () => {
    if (lessonId) api.lessonDetail(lessonId).then(setLesson).catch((e) => setError(e.message))
  }

  useEffect(() => { reload() }, [lessonId])

  useEffect(() => {
    if (!lesson?.video || lesson.video.supports_progress_tracking) return
    const t = setInterval(() => setDwell((d) => d + 1), 1000)
    return () => clearInterval(t)
  }, [lesson])

  useEffect(() => {
    const v = videoRef.current
    if (!v || !lesson?.video?.supports_progress_tracking) return
    const onTime = () => {
      if (v.currentTime - lastPost.current > 10) {
        lastPost.current = v.currentTime
        api.lessonProgress(lesson.id, {
          seconds_watched: Math.round(v.currentTime),
          last_position_seconds: Math.round(v.currentTime),
          status: 'in_progress',
        })
      }
      if (v.duration && v.currentTime / v.duration > 0.9 && !completed && lesson.progress.can_mark_complete !== false) {
        api.completeLesson(lesson.id, 'auto').then(() => setCompleted(true)).catch(() => {})
      }
    }
    v.addEventListener('timeupdate', onTime)
    return () => v.removeEventListener('timeupdate', onTime)
  }, [lesson, completed])

  const markComplete = async () => {
    try {
      await api.completeLesson(lesson!.id, 'manual')
      setCompleted(true)
      setLesson((l) => (l ? { ...l, progress: { ...l.progress, status: 'completed', can_mark_complete: false } } : l))
      reload()
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Cannot mark complete yet')
    }
  }

  if (error) {
    return (
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="alert alert-warning rounded-2xl">
        {error}. <Link to={`/courses/${slug}`} className="link font-semibold">Enroll first</Link>
      </motion.div>
    )
  }
  if (!lesson) {
    return (
      <div className="flex justify-center py-24">
        <span className="loading loading-spinner loading-lg text-primary" />
      </div>
    )
  }

  const needDwell = lesson.video && !lesson.video.supports_progress_tracking
  const dwellReady = dwell >= Math.max((lesson.video?.duration_seconds || 120) * 0.5, 60)
  const isDone = completed || lesson.progress.status === 'completed'
  const canMark = lesson.progress.can_mark_complete !== false && !isDone
  const gateMessage = lesson.progress.gate_message
  const pendingQuizzes = lesson.pending_gating_quizzes || []

  return (
    <div className="flex flex-col lg:flex-row gap-6">
      {/* Sidebar */}
      <motion.aside
        initial={{ opacity: 0, x: -16 }}
        animate={{ opacity: 1, x: 0 }}
        className="lg:w-72 shrink-0"
      >
        <Link
          to={`/courses/${slug}`}
          className="inline-flex items-center gap-2 text-sm text-base-content/60 hover:text-primary mb-4 transition-colors"
        >
          <ChevronLeft className="w-4 h-4" /> {lesson.course.title}
        </Link>
        <div className="glass-panel rounded-2xl p-4 border border-base-300/40 sticky top-24">
          <p className="text-xs font-semibold text-base-content/50 uppercase tracking-wider mb-3">Progress</p>
          <AnimatedProgress value={lesson.progress.progress_percent} className="mb-4" />
          <p className="text-sm font-medium mb-4">{lesson.progress.progress_percent}% complete</p>
          <ul className="space-y-1 max-h-[50vh] overflow-y-auto">
            {lesson.sidebar.map((l, i) => (
              <motion.li
                key={l.id}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.03 }}
              >
                <Link
                  to={`/learn/${slug}/${l.id}`}
                  className={`flex items-center gap-2 px-3 py-2.5 rounded-xl text-sm transition-all ${
                    l.id === lessonId ? 'bg-primary/15 text-primary font-medium' : 'hover:bg-base-200'
                  }`}
                >
                  {statusIcon(l.status)}
                  <span className="truncate">{l.title}</span>
                </Link>
              </motion.li>
            ))}
          </ul>
          <CourseWorkspacePanel courseId={lesson.course.id} />
        </div>
      </motion.aside>

      {/* Main content */}
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex-1 min-w-0"
      >
        <h1 className="font-display text-2xl md:text-3xl font-bold mb-6">{lesson.title}</h1>

        {/* ── Video lesson ── */}
        {lesson.content_type === 'video' && (
          <>
            {lesson.video ? (
              <div className="rounded-2xl overflow-hidden shadow-2xl border border-base-300/40 bg-black/5">
                {lesson.video.provider === 'direct' ? (
                  <video ref={videoRef} src={lesson.video.embed_url} controls className="w-full aspect-video" />
                ) : (
                  <iframe
                    src={lesson.video.embed_url}
                    className="w-full aspect-video"
                    allowFullScreen
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                    title={lesson.title}
                    referrerPolicy="strict-origin-when-cross-origin"
                  />
                )}
                <div className="p-4 flex flex-wrap items-center justify-between gap-4 bg-base-100">
                  <div className="flex items-center gap-3 flex-wrap">
                    <span className="badge badge-primary badge-outline capitalize">{lesson.video.provider}</span>
                    {isInstructor && <EditVideoButton lessonId={lesson.id} onSaved={reload} />}
                  </div>
                  {needDwell && (
                    <div className="flex-1 max-w-xs">
                      <div className="flex justify-between text-xs mb-1">
                        <span>Watch time</span>
                        <span>{dwell}s / {Math.max(Math.round((lesson.video.duration_seconds || 120) * 0.5), 60)}s</span>
                      </div>
                      <progress
                        className="progress progress-primary w-full h-2"
                        value={Math.min(100, (dwell / Math.max((lesson.video.duration_seconds || 120) * 0.5, 60)) * 100)}
                        max={100}
                      />
                    </div>
                  )}
                  {!canMark && !isDone && gateMessage && (
                    <p className="text-warning text-xs w-full">{gateMessage}</p>
                  )}
                  {pendingQuizzes.length > 0 && !isDone && (
                    <div className="text-xs w-full space-y-1">
                      {pendingQuizzes.map((q) => (
                        <Link key={q.lesson_id} to={`/learn/${slug}/${q.lesson_id}/quiz`} className="link link-primary block">
                          Complete quiz: {q.title}
                        </Link>
                      ))}
                    </div>
                  )}
                  <motion.button
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    id="mark-complete-btn"
                    className={`btn rounded-xl ${isDone ? 'btn-success' : 'btn-primary btn-glow'}`}
                    disabled={(needDwell && !dwellReady) || isDone || !canMark}
                    onClick={markComplete}
                  >
                    {isDone ? <><CheckCircle2 className="w-4 h-4" /> Completed</> : 'Mark complete'}
                  </motion.button>
                </div>
              </div>
            ) : (
              /* No video yet */
              <div className="space-y-4">
                {isInstructor ? (
                  <AddVideoPanel lessonId={lesson.id} onSaved={reload} />
                ) : (
                  <div className="glass-panel rounded-2xl p-8 border border-base-300/40 text-center">
                    <PlayCircle className="w-14 h-14 text-base-content/20 mx-auto mb-3" />
                    <p className="text-base-content/50">Video coming soon — check back later.</p>
                  </div>
                )}
                {/* Mark complete even without video */}
                {!canMark && !isDone && gateMessage && (
                  <p className="text-warning text-sm">{gateMessage}</p>
                )}
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  id="mark-complete-btn"
                  className={`btn rounded-xl ${isDone ? 'btn-success' : 'btn-primary btn-glow'}`}
                  disabled={isDone || !canMark}
                  onClick={markComplete}
                >
                  {isDone ? <><CheckCircle2 className="w-4 h-4" /> Completed</> : 'Mark as done'}
                </motion.button>
              </div>
            )}
          </>
        )}

        {/* ── Article lesson ── */}
        {lesson.content_type === 'article' && lesson.article && (
          <div className="glass-panel rounded-2xl p-8 prose max-w-none border border-base-300/40">
            <div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(`<p>${markdownToHtml(lesson.article.body_markdown)}</p>`) }} />
            {!canMark && !isDone && gateMessage && (
              <p className="text-warning text-sm mt-4">{gateMessage}</p>
            )}
            {pendingQuizzes.length > 0 && !isDone && (
              <ul className="mt-4 text-sm space-y-1">
                {pendingQuizzes.map((q) => (
                  <li key={q.lesson_id}>
                    <Link to={`/learn/${slug}/${q.lesson_id}/quiz`} className="link link-primary">
                      Complete required quiz: {q.title}
                    </Link>
                  </li>
                ))}
              </ul>
            )}
            <motion.button
              whileTap={{ scale: 0.98 }}
              id="mark-complete-btn"
              className="btn btn-primary rounded-xl btn-glow mt-6"
              disabled={isDone || !canMark}
              onClick={markComplete}
            >
              {isDone ? 'Completed' : 'Mark as complete'}
            </motion.button>
          </div>
        )}

        {/* ── Quiz lesson ── */}
        {lesson.content_type === 'quiz' && (
          <div className="space-y-4">
            {isDone ? (
              <div className="alert alert-success rounded-xl">
                <CheckCircle2 className="w-5 h-5" /> Quiz passed — lesson complete
              </div>
            ) : (
              <>
                <p className="text-base-content/60 text-sm">
                  You must view and pass this quiz before progress can be marked as done.
                </p>
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  id="take-quiz-btn"
                  className="btn btn-primary btn-lg rounded-xl btn-glow gap-2"
                  onClick={() => navigate(`/learn/${slug}/${lessonId}/quiz`)}
                >
                  <Sparkles className="w-5 h-5" /> Take quiz
                </motion.button>
              </>
            )}
          </div>
        )}

        {/* ── Assignment lesson ── */}
        {lesson.content_type === 'assignment' && (
          <motion.button
            whileHover={{ scale: 1.02 }}
            id="open-assignment-btn"
            className="btn btn-secondary btn-lg rounded-xl gap-2"
            onClick={() => navigate(`/learn/${slug}/${lessonId}/assignment`)}
          >
            Open assignment
          </motion.button>
        )}
      </motion.div>
    </div>
  )
}
