// ============================================================
// src/components/ui/EmptyState.jsx
// ============================================================
import { motion } from 'framer-motion'
import { FADE_UP } from '@/utils/motion'
import { cn } from '@/utils/cn'

export function EmptyState({ 
  icon: Icon, 
  title, 
  description, 
  action, 
  className,
  minimal = false 
}) {
  return (
    <motion.div 
      {...FADE_UP}
      className={cn(
        'flex flex-col items-center justify-center text-center',
        minimal ? 'py-8' : 'py-20 px-4 min-h-[400px]',
        className
      )}
    >
      {Icon && (
        <div className="mb-6 p-4 rounded-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] shadow-inner text-[var(--color-secondary)]">
          <Icon size={minimal ? 24 : 32} strokeWidth={1.5} />
        </div>
      )}
      
      <h3 className={cn(
        'font-medium text-[var(--text-primary)] mb-2',
        minimal ? 'text-lg' : 'text-xl'
      )}>
        {title}
      </h3>
      
      {description && (
        <p className="text-[var(--text-secondary)] text-sm max-w-sm mx-auto mb-8 leading-relaxed">
          {description}
        </p>
      )}
      
      {action && (
        <div className="mt-2">
          {action}
        </div>
      )}
    </motion.div>
  )
}

export default EmptyState
