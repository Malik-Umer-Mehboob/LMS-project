import { useEffect, useState } from 'react'
import { Chart, RadialLinearScale, PointElement, LineElement, Filler, RadarController } from 'chart.js'
import { Radar } from 'react-chartjs-2'
import { motion } from 'framer-motion'
import { skillsApi, GapItem } from '../api/skills'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/ui/PageHeader'
import { staggerContainer, staggerItem } from '../components/ui/motion'

Chart.register(RadialLinearScale, PointElement, LineElement, Filler, RadarController)

export default function SkillGapPage() {
  const { user } = useAuth()
  const [gaps, setGaps] = useState<GapItem[]>([])
  const [roleName, setRoleName] = useState('')

  useEffect(() => {
    if (user) {
      skillsApi.skillGap(user.id).then((d) => {
        setGaps(d.gaps)
        setRoleName(d.job_role?.name || 'No role assigned')
      })
    }
  }, [user])

  const topGaps = gaps.slice(0, 8)
  const chartData = {
    labels: topGaps.map((g) => g.skill.name),
    datasets: [
      {
        label: 'Your level',
        data: topGaps.map((g) => g.current_level),
        backgroundColor: 'rgba(79, 70, 229, 0.25)',
        borderColor: '#4f46e5',
        borderWidth: 2,
      },
      {
        label: 'Required',
        data: topGaps.map((g) => g.required_level),
        backgroundColor: 'rgba(14, 165, 233, 0.15)',
        borderColor: '#0ea5e9',
        borderWidth: 2,
      },
    ],
  }

  return (
    <div>
      <PageHeader badge="Career growth" title="Skill gap analysis" subtitle={`Target role: ${roleName}`} />

      <div className="grid lg:grid-cols-2 gap-8">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="glass-panel rounded-2xl p-6 border border-base-300/40 flex items-center justify-center min-h-[320px]"
        >
          {topGaps.length > 0 ? (
            <Radar
              data={chartData}
              options={{ responsive: true, scales: { r: { min: 0, max: 5, ticks: { stepSize: 1 } } } }}
            />
          ) : (
            <p className="text-base-content/50">Assign a job role to see gaps</p>
          )}
        </motion.div>

        <motion.div variants={staggerContainer} initial="initial" animate="animate" className="space-y-3">
          {gaps.map((g) => (
            <motion.div
              key={g.skill.id}
              variants={staggerItem}
              className="glass-panel rounded-xl p-4 border border-base-300/40 flex items-center justify-between gap-4"
            >
              <div>
                <p className="font-semibold">{g.skill.name}</p>
                <p className="text-xs text-base-content/50">{g.skill.category}</p>
              </div>
              <div className="flex items-center gap-3 text-sm">
                <span>{g.current_level}/{g.required_level}</span>
                <span className={`badge ${g.gap >= 2 ? 'badge-error' : g.gap ? 'badge-warning' : 'badge-success'}`}>
                  gap {g.gap}
                </span>
              </div>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </div>
  )
}
