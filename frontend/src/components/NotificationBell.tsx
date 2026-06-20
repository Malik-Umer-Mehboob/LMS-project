import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Bell } from 'lucide-react'
import { api } from '../api/client'

export default function NotificationBell() {
  const [unread, setUnread] = useState(0)
  const [list, setList] = useState<{ id: string; title: string; body: string }[]>([])
  const load = () => {
    api.notifications().then((d) => {
      setUnread(d.unread_count)
      setList(d.notifications)
    }).catch(() => {})
  }

  useEffect(() => {
    load()
    const id = setInterval(load, 30000)
    return () => clearInterval(id)
  }, [])

  const markRead = async () => {
    await api.markNotificationsRead()
    setUnread(0)
  }

  return (
    <div className="dropdown dropdown-end">
      <motion.button
        type="button"
        tabIndex={0}
        whileTap={{ scale: 0.9 }}
        whileHover={{ scale: 1.05 }}
        className="btn btn-ghost btn-circle relative"
        onClick={() => {
          if (unread > 0) markRead()
        }}
      >
        <Bell className="w-5 h-5" />
        <AnimatePresence>
          {unread > 0 && (
            <motion.span
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0 }}
              className="absolute -top-0.5 -right-0.5 flex h-5 w-5"
            >
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-error opacity-60" />
              <span className="relative inline-flex rounded-full h-5 w-5 bg-error text-[10px] font-bold text-white items-center justify-center">
                {unread > 9 ? '9+' : unread}
              </span>
            </motion.span>
          )}
        </AnimatePresence>
      </motion.button>
      <ul tabIndex={0} className="dropdown-content glass-panel rounded-2xl z-[1] w-80 p-3 shadow-xl mt-3 max-h-96 overflow-auto border border-base-300/40">
        <li className="menu-title text-xs px-2">Notifications</li>
        {list.length === 0 && <li className="text-sm text-base-content/50 p-4 text-center">All caught up</li>}
        {list.map((n, i) => (
          <motion.li
            key={n.id}
            initial={{ opacity: 0, x: 8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className="p-3 rounded-xl hover:bg-base-200/80 transition-colors mb-1"
          >
            <p className="font-semibold text-sm">{n.title}</p>
            <p className="text-xs text-base-content/60 mt-0.5">{n.body}</p>
          </motion.li>
        ))}
      </ul>
    </div>
  )
}
