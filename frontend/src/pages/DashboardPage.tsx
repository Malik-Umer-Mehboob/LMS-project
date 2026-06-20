import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { BookOpen, Target, GraduationCap, ArrowUpRight, Zap } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/ui/PageHeader'
import { HoverCard, staggerContainer, staggerItem } from '../components/ui/motion'

const cards = [
  {
    title: 'My Learning',
    desc: 'Continue enrolled courses and track progress',
    to: '/my-learning',
    icon: GraduationCap,
    gradient: 'from-violet-500 to-purple-600',
  },
  {
    title: 'Skill Gap',
    desc: 'See where you stand vs your target role',
    to: '/profile/skill-gap',
    icon: Target,
    gradient: 'from-sky-500 to-blue-600',
  },
  {
    title: 'Course Catalog',
    desc: 'Data Engineering, SQL Mastery, and more tracks',
    to: '/courses',
    icon: BookOpen,
    gradient: 'from-indigo-500 to-primary',
  },
]

export default function DashboardPage() {
  const { user } = useAuth()

  return (
    <div>
      <PageHeader
        badge="Workspace"
        title={`Welcome back, ${user?.full_name?.split(' ')[0] ?? 'Learner'}`}
        subtitle={`${user?.department?.name ?? 'Team member'} · ${user?.roles.join(' · ')}`}
        action={
          <Link to="/courses" className="btn btn-primary rounded-xl btn-glow gap-2">
            <Zap className="w-4 h-4" /> Explore courses
          </Link>
        }
      />

      <motion.div
        variants={staggerContainer}
        initial="initial"
        animate="animate"
        className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10"
      >
        {cards.map((card) => {
          const Icon = card.icon
          return (
            <motion.div key={card.title} variants={staggerItem}>
              <HoverCard className="glass-panel border border-base-300/40 overflow-hidden h-full">
                <Link to={card.to} className="block h-full">
                  <div className={`h-2 bg-gradient-to-r ${card.gradient}`} />
                  <div className="card-body">
                    <div className={`w-12 h-12 rounded-2xl bg-gradient-to-br ${card.gradient} flex items-center justify-center text-white shadow-lg mb-2`}>
                      <Icon className="w-6 h-6" />
                    </div>
                    <h2 className="font-display font-bold text-lg">{card.title}</h2>
                    <p className="text-base-content/60 text-sm mt-1">{card.desc}</p>
                    <span className="inline-flex items-center gap-1 text-primary text-sm font-semibold mt-4 group-hover:gap-2 transition-all">
                      Open <ArrowUpRight className="w-4 h-4" />
                    </span>
                  </div>
                </Link>
              </HoverCard>
            </motion.div>
          )
        })}
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.35 }}
        className="glass-panel rounded-2xl p-6 border border-base-300/40"
      >
        <h3 className="font-display font-semibold text-lg mb-4">Quick tips</h3>
        <ul className="grid sm:grid-cols-3 gap-4 text-sm text-base-content/70">
          <li className="flex gap-2 items-start">
            <span className="badge badge-primary badge-sm">1</span>
            Enroll in a course from the catalog
          </li>
          <li className="flex gap-2 items-start">
            <span className="badge badge-secondary badge-sm">2</span>
            Complete lessons to earn points & badges
          </li>
          <li className="flex gap-2 items-start">
            <span className="badge badge-accent badge-sm">3</span>
            Check skill gap to plan your next course
          </li>
        </ul>
      </motion.div>
    </div>
  )
}
