import { Link, Outlet, useLocation } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import {
  LayoutDashboard,
  BookOpen,
  GraduationCap,
  Target,
  Trophy,
  Users,
  Shield,
  UserCircle,
  Globe,
  PenLine,
  Moon,
  Sun,
  Briefcase,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import NotificationBell from './NotificationBell'
import { useMemo, useState } from 'react'
import { pageVariants } from './ui/motion'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const navConfig = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard, roles: null },
  { to: '/my-learning', label: 'My Learning', icon: GraduationCap, roles: null },
  { to: '/courses', label: 'Courses', icon: BookOpen, roles: null },
  { to: '/profile/skill-gap', label: 'Skill Gap', icon: Target, roles: null },
  { to: '/leaderboard', label: 'Leaderboard', icon: Trophy, roles: null },
  { to: '/my-learning/external', label: 'External', icon: Globe, roles: null },
  { to: '/instructor', label: 'Instructor', icon: PenLine, roles: ['instructor', 'admin'] },
  { to: '/manager', label: 'Manager', icon: Users, roles: ['manager', 'admin'] },
  { to: '/recruitment/jobs', label: 'Recruitment', icon: Briefcase, roles: ['manager', 'admin'] },
  { to: '/admin', label: 'Admin', icon: Shield, roles: ['admin'] },
  { to: '/profile', label: 'Profile', icon: UserCircle, roles: null },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const location = useLocation()
  const [theme, setTheme] = useState(() =>
    document.documentElement.getAttribute('data-theme')?.includes('dark') ? 'dark' : 'light',
  )
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const navLinks = useMemo(() => {
    if (!user) return navConfig
    return navConfig.filter((l) => !l.roles || l.roles.some((r) => user.roles.includes(r)))
  }, [user])

  const toggleTheme = () => {
    const next = theme === 'light' ? 'lms-dark' : 'lms'
    document.documentElement.setAttribute('data-theme', next)
    setTheme(theme === 'light' ? 'dark' : 'light')
  }

  const avatarSrc = user?.avatar_url
    ? user.avatar_url.startsWith('http') ? user.avatar_url : `${API_URL}${user.avatar_url}`
    : undefined

  return (
    <div className="min-h-screen bg-base-200 gradient-mesh">
      <motion.header
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="sticky top-0 z-40 glass-panel border-b border-base-300/40"
      >
        <div className="navbar max-w-[1600px] mx-auto px-4">
          <div className="flex-none lg:hidden">
            <button type="button" className="btn btn-ghost btn-square" onClick={() => setSidebarOpen(!sidebarOpen)}>
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" className="w-6 h-6 stroke-current">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
          </div>
          <div className="flex-1">
            <Link to="/dashboard" className="flex items-center gap-2 group">
              <motion.div
                whileHover={{ scale: 1.12, rotate: [0, -6, 6, 0] }}
                transition={{ duration: 0.4 }}
                className="w-9 h-9 shrink-0"
              >
                <img
                  src="/logo.png"
                  alt="SentientAI logo"
                  className="w-full h-full object-contain drop-shadow-[0_0_8px_rgba(0,212,255,0.7)]"
                />
              </motion.div>
              <span className="font-display font-bold text-lg hidden sm:inline group-hover:text-primary transition-colors">
                SentientAI
              </span>
            </Link>
          </div>
          <div className="flex-none gap-1">
            <NotificationBell />
            <motion.button
              whileTap={{ scale: 0.92 }}
              type="button"
              className="btn btn-ghost btn-circle"
              onClick={toggleTheme}
              aria-label="Toggle theme"
            >
              {theme === 'light' ? <Moon className="w-5 h-5" /> : <Sun className="w-5 h-5" />}
            </motion.button>
            <div className="dropdown dropdown-end">
              <motion.div tabIndex={0} role="button" whileHover={{ scale: 1.05 }} className="btn btn-ghost btn-circle avatar">
                <div className="w-10 rounded-full ring-2 ring-primary/20 ring-offset-2 ring-offset-base-100 overflow-hidden bg-gradient-to-br from-primary to-secondary">
                  {avatarSrc ? (
                    <img src={avatarSrc} alt="" className="object-cover" />
                  ) : (
                    <span className="flex items-center justify-center h-full text-sm font-bold text-white">
                      {user?.full_name?.charAt(0)}
                    </span>
                  )}
                </div>
              </motion.div>
              <ul tabIndex={0} className="dropdown-content menu menu-sm glass-panel rounded-2xl z-[1] mt-3 w-52 p-2 shadow-xl">
                <li className="menu-title text-xs">{user?.full_name}</li>
                <li><Link to="/profile">Profile</Link></li>
                <li><Link to="/my-learning/certifications">Certificates</Link></li>
                <li><button type="button" onClick={() => logout()}>Logout</button></li>
              </ul>
            </div>
          </div>
        </div>
      </motion.header>

      <div className="flex max-w-[1600px] mx-auto">
        <motion.aside
          initial={false}
          animate={{ x: sidebarOpen ? 0 : undefined }}
          className={`
            fixed lg:sticky top-[4.5rem] left-0 z-30 h-[calc(100vh-4.5rem)] w-64 p-4
            glass-panel border-r lg:border-0 lg:bg-transparent lg:backdrop-blur-none
            transition-transform lg:translate-x-0
            ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
          `}
        >
          <nav className="space-y-1">
            {navLinks.map((link, i) => {
              const Icon = link.icon
              const active = location.pathname === link.to || location.pathname.startsWith(link.to + '/')
              return (
                <motion.div
                  key={link.to}
                  initial={{ opacity: 0, x: -12 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.04 }}
                >
                  <Link
                    to={link.to}
                    onClick={() => setSidebarOpen(false)}
                    className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${
                      active ? 'nav-item-active shadow-sm' : 'hover:bg-base-300/50 text-base-content/80'
                    }`}
                  >
                    <Icon className={`w-5 h-5 shrink-0 ${active ? 'text-primary' : ''}`} />
                    <span className="font-medium text-sm">{link.label}</span>
                  </Link>
                </motion.div>
              )
            })}
          </nav>
        </motion.aside>

        {sidebarOpen && (
          <button
            type="button"
            className="fixed inset-0 z-20 bg-black/20 lg:hidden backdrop-blur-sm"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close menu"
          />
        )}

        <main className="flex-1 p-4 md:p-8 min-w-0">
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname}
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
              transition={{ duration: 0.3 }}
            >
              <Outlet />
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  )
}
