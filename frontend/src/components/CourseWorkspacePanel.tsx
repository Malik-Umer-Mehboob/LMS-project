import { useCallback, useEffect, useState } from 'react'
import { CheckSquare, Square, StickyNote, Trash2 } from 'lucide-react'
import { api } from '../api/client'

type Todo = { id: string; text: string; is_done: boolean }

export function CourseWorkspacePanel({ courseId }: { courseId: string }) {
  const [notes, setNotes] = useState('')
  const [todos, setTodos] = useState<Todo[]>([])
  const [newTodo, setNewTodo] = useState('')
  const [saving, setSaving] = useState(false)

  const load = useCallback(() => {
    api.courseWorkspace(courseId).then((w) => {
      setNotes(w.notes)
      setTodos(w.todos)
    }).catch(() => {})
  }, [courseId])

  useEffect(() => { load() }, [load])

  const saveNotes = async () => {
    setSaving(true)
    try {
      const w = await api.updateCourseWorkspace(courseId, notes)
      setNotes(w.notes)
      setTodos(w.todos)
    } finally {
      setSaving(false)
    }
  }

  const addTodo = async () => {
    const text = newTodo.trim()
    if (!text) return
    await api.addCourseTodo(courseId, text)
    setNewTodo('')
    load()
  }

  const toggleTodo = async (t: Todo) => {
    await api.updateCourseTodo(courseId, t.id, { is_done: !t.is_done })
    load()
  }

  const removeTodo = async (id: string) => {
    await api.deleteCourseTodo(courseId, id)
    load()
  }

  return (
    <div className="glass-panel rounded-2xl p-4 border border-base-300/40 mt-6">
      <p className="text-xs font-semibold text-base-content/50 uppercase tracking-wider mb-3 flex items-center gap-2">
        <StickyNote className="w-4 h-4" /> My notes & tasks
      </p>

      <textarea
        className="textarea textarea-bordered w-full text-sm rounded-xl min-h-24"
        placeholder="Personal notes for this course..."
        value={notes}
        onChange={(e) => setNotes(e.target.value)}
        onBlur={saveNotes}
      />
      <button
        type="button"
        className="btn btn-xs btn-ghost mt-1"
        onClick={saveNotes}
        disabled={saving}
      >
        {saving ? 'Saving...' : 'Save notes'}
      </button>

      <ul className="mt-4 space-y-2 max-h-40 overflow-y-auto">
        {todos.map((t) => (
          <li key={t.id} className="flex items-start gap-2 text-sm group">
            <button type="button" className="mt-0.5 shrink-0" onClick={() => toggleTodo(t)} aria-label="Toggle task">
              {t.is_done ? <CheckSquare className="w-4 h-4 text-success" /> : <Square className="w-4 h-4 text-base-content/40" />}
            </button>
            <span className={`flex-1 ${t.is_done ? 'line-through text-base-content/40' : ''}`}>{t.text}</span>
            <button type="button" className="opacity-0 group-hover:opacity-100 btn btn-ghost btn-xs px-1" onClick={() => removeTodo(t.id)}>
              <Trash2 className="w-3.5 h-3.5" />
            </button>
          </li>
        ))}
      </ul>

      <div className="flex gap-2 mt-3">
        <input
          className="input input-sm input-bordered flex-1 rounded-xl"
          placeholder="Add a task..."
          value={newTodo}
          onChange={(e) => setNewTodo(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && addTodo()}
        />
        <button type="button" className="btn btn-sm btn-primary rounded-xl" onClick={addTodo}>Add</button>
      </div>
    </div>
  )
}
