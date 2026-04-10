// ============================================================
// src/components/ui/Input.jsx
// Form input with floating label animation and error states
// ============================================================
import { useState, forwardRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { cn } from '@/utils/cn'

export const Input = forwardRef(({
  label,
  id,
  type = 'text',
  error,
  hint,
  icon: Icon,
  className,
  wrapperClassName,
  disabled,
  ...props
}, ref) => {
  const [focused, setFocused] = useState(false)
  const inputId = id || label?.replace(/\s+/g, '-').toLowerCase()
  const hasValue = Boolean(props.value || props.defaultValue)

  return (
    <div className={cn('relative w-full', wrapperClassName)}>
      <div className="relative">
        {Icon && (
          <div className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--color-secondary)] pointer-events-none">
            <Icon size={18} />
          </div>
        )}
        <input
          ref={ref}
          id={inputId}
          type={type}
          disabled={disabled}
          className={cn(
            'w-full bg-[var(--color-surface)] border text-[var(--text-primary)]',
            'transition-colors duration-200 outline-none',
            'disabled:opacity-50 disabled:cursor-not-allowed',
            // Sizing
            'h-12 px-4 rounded-xl',
            // Icon padding
            Icon && 'pl-10',
            // Label padding (if floating label)
            label ? 'pt-4 pb-1 text-sm' : 'py-3 text-base',
            // Border colors
            error
              ? 'border-[var(--color-danger)] focus:border-[var(--color-danger)] focus:ring-1 focus:ring-[var(--color-danger)]'
              : 'border-[var(--color-surface-border)] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)]',
            className
          )}
          onFocus={(e) => {
            setFocused(true)
            props.onFocus?.(e)
          }}
          onBlur={(e) => {
            setFocused(false)
            props.onBlur?.(e)
          }}
          {...props}
        />
        {label && (
          <label
            htmlFor={inputId}
            className={cn(
              'absolute left-4 transition-all duration-200 pointer-events-none',
              Icon && 'left-10',
              focused || hasValue
                ? 'top-2 text-[10px] text-[var(--text-secondary)] uppercase tracking-wider'
                : 'top-1/2 -translate-y-1/2 text-sm text-[var(--text-muted)]'
            )}
          >
            {label}
          </label>
        )}
      </div>

      <AnimatePresence>
        {(error || hint) && (
          <motion.div
            initial={{ opacity: 0, height: 0, marginTop: 0 }}
            animate={{ opacity: 1, height: 'auto', marginTop: 4 }}
            exit={{ opacity: 0, height: 0, marginTop: 0 }}
            className={cn(
              'text-xs px-1',
              error ? 'text-[var(--color-danger)]' : 'text-[var(--text-secondary)]'
            )}
          >
            {error || hint}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
})

Input.displayName = 'Input'
export default Input
