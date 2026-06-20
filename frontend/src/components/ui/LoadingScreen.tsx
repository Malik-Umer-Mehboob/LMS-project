import { motion } from 'framer-motion'

export default function LoadingScreen() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center gradient-mesh bg-base-200">
      <motion.div
        className="relative"
        animate={{ rotate: 360 }}
        transition={{ duration: 1.2, repeat: Infinity, ease: 'linear' }}
      >
        <div className="w-14 h-14 rounded-2xl gradient-primary opacity-90" />
        <div className="absolute inset-0 w-14 h-14 rounded-2xl border-2 border-primary/30 border-t-transparent animate-spin" />
      </motion.div>
      <motion.p
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3 }}
        className="mt-6 text-sm font-medium text-base-content/50"
      >
        Loading your workspace…
      </motion.p>
    </div>
  )
}
