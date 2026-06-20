import { useEffect, useState } from 'react'
import { skillsApi } from '../api/skills'
import { useAuth } from '../context/AuthContext'

export default function SkillsPage() {
  useAuth()
  const [mySkills, setMySkills] = useState<{ skill: { id: string; name: string }; self_rated_level: number }[]>([])
  const [catalog, setCatalog] = useState<{ id: string; name: string }[]>([])

  useEffect(() => {
    skillsApi.mySkills().then(setMySkills)
    skillsApi.list().then((s) => setCatalog(s.map((x) => ({ id: x.id, name: x.name }))))
  }, [])

  const rate = async (skillId: string, level: number) => {
    await skillsApi.rate(skillId, level)
    const updated = await skillsApi.mySkills()
    setMySkills(updated)
  }

  const ratedIds = new Set(mySkills.map((s) => s.skill.id))

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">My Skills</h1>
      <div className="grid gap-4">
        {mySkills.map((s) => (
          <div key={s.skill.id} className="card bg-base-100 shadow-sm">
            <div className="card-body py-4 flex-row justify-between items-center">
              <span className="font-medium">{s.skill.name}</span>
              <div className="flex gap-1">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button
                    key={n}
                    className={`btn btn-xs ${n <= s.self_rated_level ? 'btn-primary' : 'btn-ghost'}`}
                    onClick={() => rate(s.skill.id, n)}
                  >
                    {n}
                  </button>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
      <h2 className="text-xl font-semibold mt-8 mb-4">Add skill</h2>
      <div className="flex flex-wrap gap-2">
        {catalog.filter((c) => !ratedIds.has(c.id)).slice(0, 15).map((c) => (
          <button key={c.id} className="btn btn-outline btn-sm" onClick={() => rate(c.id, 3)}>
            + {c.name}
          </button>
        ))}
      </div>
    </div>
  )
}
