import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api/client'

export default function AssignmentPage() {
  const { slug, lessonId } = useParams()
  const [assignment, setAssignment] = useState<Awaited<ReturnType<typeof api.assignment>> | null>(null)
  const [text, setText] = useState('')
  const [url, setUrl] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [done, setDone] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (lessonId) api.assignment(lessonId).then(setAssignment)
  }, [lessonId])

  const submit = async () => {
    if (!assignment) return
    try {
      if (assignment.submission_type === 'file' && file) {
        const form = new FormData()
        form.append('file', file)
        await api.submitAssignment(assignment.id, form)
      } else if (assignment.submission_type === 'url') {
        await api.submitAssignment(assignment.id, { url })
      } else {
        await api.submitAssignment(assignment.id, { content_text: text })
      }
      setDone(true)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed')
    }
  }

  if (!assignment) return <span className="loading loading-spinner" />

  return (
    <div className="max-w-2xl">
      <Link to={`/learn/${slug}/${lessonId}`} className="link text-sm">← Back</Link>
      <h1 className="text-2xl font-bold mt-4">{assignment.title}</h1>
      <div className="prose bg-base-100 p-4 rounded-lg my-4 whitespace-pre-wrap">{assignment.instructions_markdown}</div>
      {done ? (
        <div className="alert alert-success">Submitted successfully! Your instructor will grade it.</div>
      ) : (
        <>
          {error && <div className="alert alert-error">{error}</div>}
          {assignment.submission_type === 'text' && (
            <textarea className="textarea textarea-bordered w-full h-40" value={text} onChange={(e) => setText(e.target.value)} placeholder="Paste your SQL or answer..." />
          )}
          {assignment.submission_type === 'url' && (
            <input className="input input-bordered w-full" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://..." />
          )}
          {assignment.submission_type === 'file' && (
            <input type="file" className="file-input file-input-bordered w-full" onChange={(e) => setFile(e.target.files?.[0] || null)} />
          )}
          <button className="btn btn-primary mt-4" onClick={submit}>Submit</button>
        </>
      )}
    </div>
  )
}
