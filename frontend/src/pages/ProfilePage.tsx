import { ChangeEvent, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, API_URL } from '../api/client'
import { useAuth } from '../context/AuthContext'

export default function ProfilePage() {
  const { user, refreshUser } = useAuth()
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')
  const [tab, setTab] = useState<'info' | 'timeline' | 'badges'>('info')
  const [timeline, setTimeline] = useState<{ type: string; title: string; date: string; status: string }[]>([])
  const [gamification, setGamification] = useState<{ total_points: number; badges: { name: string }[] } | null>(null)

  useEffect(() => {
    if (user && tab === 'timeline') api.learningTimeline(user.id).then(setTimeline)
    if (user && tab === 'badges') api.gamification().then(setGamification)
  }, [user, tab])

  const avatarSrc = user?.avatar_url
    ? user.avatar_url.startsWith('http') ? user.avatar_url : `${API_URL}${user.avatar_url}`
    : undefined

  const handleAvatarChange = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    try {
      await api.uploadAvatar(file)
      await refreshUser()
      setMessage('Avatar updated!')
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="max-w-3xl">
      <h1 className="text-3xl font-bold mb-6">Profile</h1>
      <div role="tablist" className="tabs tabs-boxed mb-6 w-fit">
        <button className={`tab ${tab === 'info' ? 'tab-active' : ''}`} onClick={() => setTab('info')}>Info</button>
        <button className={`tab ${tab === 'timeline' ? 'tab-active' : ''}`} onClick={() => setTab('timeline')}>Timeline</button>
        <button className={`tab ${tab === 'badges' ? 'tab-active' : ''}`} onClick={() => setTab('badges')}>Badges & points</button>
      </div>

      {message && <div className={`alert mb-4 ${message.includes('updated') ? 'alert-success' : 'alert-error'}`}>{message}</div>}

      {tab === 'info' && (
        <div className="card bg-base-100 shadow">
          <div className="card-body">
            <div className="flex items-center gap-6">
              <div className="avatar">
                <div className="w-24 rounded-full ring ring-primary overflow-hidden bg-primary text-primary-content flex items-center justify-center">
                  {avatarSrc ? <img src={avatarSrc} alt="" /> : <span className="text-3xl font-bold">{user?.full_name?.charAt(0)}</span>}
                </div>
              </div>
              <label className="btn btn-outline btn-sm">
                {uploading ? <span className="loading loading-spinner loading-sm" /> : 'Upload avatar'}
                <input type="file" className="hidden" accept="image/*" onChange={handleAvatarChange} disabled={uploading} />
              </label>
            </div>
            <div className="divider" />
            <p><strong>Name:</strong> {user?.full_name}</p>
            <p><strong>Email:</strong> {user?.email}</p>
            <p><strong>Department:</strong> {user?.department?.name ?? '—'}</p>
            <p><strong>Roles:</strong> {user?.roles.join(', ')}</p>
            <div className="flex gap-2 mt-4">
              <Link to="/profile/skills" className="btn btn-sm btn-outline">My skills</Link>
              <Link to="/profile/skill-gap" className="btn btn-sm btn-outline">Skill gap</Link>
            </div>
          </div>
        </div>
      )}

      {tab === 'timeline' && (
        <ul className="timeline timeline-vertical">
          {timeline.map((item, i) => (
            <li key={i}>
              <div className="timeline-start text-xs">{item.date.slice(0, 10)}</div>
              <div className="timeline-middle">{item.type === 'platform' ? '📚' : '🌐'}</div>
              <div className="timeline-end timeline-box mb-4">
                <p className="font-medium">{item.title}</p>
                <span className="badge badge-sm">{item.status}</span>
              </div>
            </li>
          ))}
          {timeline.length === 0 && <p className="text-base-content/60">No activity yet.</p>}
        </ul>
      )}

      {tab === 'badges' && gamification && (
        <div>
          <p className="text-2xl font-bold mb-4">{gamification.total_points} points</p>
          <div className="flex flex-wrap gap-2">
            {gamification.badges.map((b, i) => (
              <span key={i} className="badge badge-lg badge-primary">{b.name}</span>
            ))}
            {gamification.badges.length === 0 && <p className="text-base-content/60">Complete lessons to earn badges.</p>}
          </div>
        </div>
      )}
    </div>
  )
}
