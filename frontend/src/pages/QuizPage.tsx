import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Trophy, XCircle } from 'lucide-react'
import { api } from '../api/client'

export default function QuizPage() {
  const { slug, lessonId } = useParams()
  const [quiz, setQuiz] = useState<Awaited<ReturnType<typeof api.quiz>> | null>(null)
  const [step, setStep] = useState(0)
  const [answers, setAnswers] = useState<Record<string, string>>({})
  const [attemptId, setAttemptId] = useState('')
  const [result, setResult] = useState<{ score_percent: number; passed: boolean } | null>(null)

  useEffect(() => {
    if (lessonId) api.quiz(lessonId).then(setQuiz)
  }, [lessonId])

  const start = async () => {
    if (!quiz) return
    const { attempt_id } = await api.startQuiz(quiz.id)
    setAttemptId(attempt_id)
    setStep(0)
  }

  const submit = async () => {
    const res = await api.submitQuiz(attemptId, answers)
    setResult(res)
  }

  if (!quiz) return <div className="flex justify-center py-20"><span className="loading loading-spinner loading-lg text-primary" /></div>

  if (result) {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="max-w-md mx-auto text-center glass-panel rounded-3xl p-10 border border-base-300/40"
      >
        {result.passed ? (
          <Trophy className="w-16 h-16 text-warning mx-auto mb-4" />
        ) : (
          <XCircle className="w-16 h-16 text-error mx-auto mb-4" />
        )}
        <h1 className="font-display text-3xl font-bold">{result.score_percent}%</h1>
        <p className={`mt-2 text-lg ${result.passed ? 'text-success' : 'text-error'}`}>
          {result.passed ? 'Passed!' : 'Try again'}
        </p>
        <Link className="btn btn-primary rounded-xl mt-8" to={`/learn/${slug}/${lessonId}`}>Back to lesson</Link>
      </motion.div>
    )
  }

  if (!attemptId) {
    return (
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="max-w-md mx-auto text-center glass-panel rounded-3xl p-10">
        <h1 className="font-display text-2xl font-bold">{quiz.title}</h1>
        <p className="text-base-content/60 my-4">{quiz.questions.length} questions · {quiz.pass_threshold_percent}% to pass</p>
        <motion.button whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.97 }} className="btn btn-primary btn-lg rounded-xl btn-glow" onClick={start}>
          Start quiz
        </motion.button>
      </motion.div>
    )
  }

  const q = quiz.questions[step]
  return (
    <div className="max-w-lg mx-auto">
      <progress className="progress progress-primary w-full h-2 rounded-full mb-8" value={step + 1} max={quiz.questions.length} />
      <AnimatePresence mode="wait">
        <motion.div
          key={step}
          initial={{ opacity: 0, x: 24 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -24 }}
          className="glass-panel rounded-2xl p-8 border border-base-300/40"
        >
          <p className="text-sm text-primary font-semibold mb-2">Question {step + 1} of {quiz.questions.length}</p>
          <h2 className="font-display text-xl font-bold mb-6">{q?.question_text}</h2>
          <div className="space-y-3">
            {q?.options.map((o) => (
              <label
                key={o.id}
                className={`flex items-center gap-3 p-4 rounded-xl border-2 cursor-pointer transition-all ${
                  answers[q.id] === o.id ? 'border-primary bg-primary/10' : 'border-base-300 hover:border-primary/40'
                }`}
              >
                <input type="radio" name="answer" className="radio radio-primary" checked={answers[q.id] === o.id} onChange={() => setAnswers({ ...answers, [q.id]: o.id })} />
                {o.option_text}
              </label>
            ))}
          </div>
        </motion.div>
      </AnimatePresence>
      <div className="flex gap-3 mt-6">
        {step > 0 && <button type="button" className="btn rounded-xl" onClick={() => setStep(step - 1)}>Previous</button>}
        {step < quiz.questions.length - 1 ? (
          <button type="button" className="btn btn-primary rounded-xl flex-1" disabled={!answers[q.id]} onClick={() => setStep(step + 1)}>Next</button>
        ) : (
          <button type="button" className="btn btn-primary rounded-xl btn-glow flex-1" onClick={submit}>Submit</button>
        )}
      </div>
    </div>
  )
}
