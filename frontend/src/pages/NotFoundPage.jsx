// ============================================================
// src/pages/NotFoundPage.jsx
// ============================================================
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Search, Home } from 'lucide-react'
import Button from '@/components/ui/Button'
import { PAGE_TRANSITION, FADE_UP } from '@/utils/motion'

export function NotFoundPage() {
  return (
    <motion.div {...PAGE_TRANSITION} className="min-h-screen bg-[var(--color-bg)] flex items-center justify-center p-4 relative overflow-hidden">
      <div className="absolute inset-0 bg-animated-lines opacity-20 pointer-events-none" />
      
      <div className="relative z-10 text-center max-w-md">
        <motion.div 
          {...FADE_UP}
          className="w-24 h-24 bg-[var(--color-surface-raised)] border border-[var(--color-surface-border)] rounded-3xl flex items-center justify-center text-[var(--color-accent)] mx-auto mb-8 shadow-[0_0_40px_rgba(var(--color-accent-rgb),0.15)]"
        >
          <Search size={40} className="opacity-80" />
        </motion.div>
        
        <motion.h1 {...FADE_UP} transition={{ delay: 0.1 }} className="text-6xl font-bold font-mono tracking-tighter text-[var(--text-primary)] mb-4">
          404
        </motion.h1>
        
        <motion.p {...FADE_UP} transition={{ delay: 0.2 }} className="text-xl text-[var(--text-secondary)] mb-8">
          This scene was cut from the final script.
        </motion.p>
        
        <motion.div {...FADE_UP} transition={{ delay: 0.3 }}>
          <Link to="/">
            <Button variant="primary" size="lg" icon={Home} className="shadow-lg hover:shadow-xl transition-shadow w-full sm:w-auto">
              Return to Studio
            </Button>
          </Link>
        </motion.div>
      </div>
    </motion.div>
  )
}

export default NotFoundPage
