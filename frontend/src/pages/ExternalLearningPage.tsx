import { useEffect, useState } from 'react'
import { api } from '../api/client'

const STATUSES = ['planned', 'in_progress', 'completed'] as const

export default function ExternalLearningPage() {
  const [items, setItems] = useState<{ id: string; title: string; provider: string; status: string }[]>([])
  const [showForm, setShowForm] = useState(false)
  const [title, setTitle] = useState('')
  const [provider, setProvider] = useState('')

  const load = () => api.externalLearning().then(setItems)
  useEffect(() => { load() }, [])

  const add = async () => {
    await api.createExternalLearning({ title, provider, item_type: 'course', status: 'planned' })
    setTitle('')
    setProvider('')
    setShowForm(false)
    load()
  }

  const byStatus = (s: string) => items.filter((i) => i.status === s)

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">External Learning</h1>
        <button className="btn btn-primary" onClick={() => setShowForm(true)}>Add item</button>
      </div>
      {showForm && (
        <div className="card bg-base-100 shadow mb-6">
          <div className="card-body gap-2">
            <input className="input input-bordered" placeholder="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
            <input className="input input-bordered" placeholder="Provider (Coursera, book...)" value={provider} onChange={(e) => setProvider(e.target.value)} />
            <button className="btn btn-primary" onClick={add}>Save</button>
          </div>
        </div>
      )}
      <div className="grid md:grid-cols-3 gap-4">
        {STATUSES.map((status) => (
          <div key={status}>
            <h2 className="font-semibold capitalize mb-2">{status.replace('_', ' ')}</h2>
            {byStatus(status).map((item) => (
              <div key={item.id} className="card bg-base-100 shadow-sm mb-2">
                <div className="card-body py-3">
                  <p className="font-medium">{item.title}</p>
                  <p className="text-xs text-base-content/60">{item.provider}</p>
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>
    </div>
  )
}
