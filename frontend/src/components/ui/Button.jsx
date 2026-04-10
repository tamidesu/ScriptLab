// ============================================================
// src/components/ui/Button.jsx
// Variants: primary | ghost | danger | outline | accent
// Role-aware: accepts `disabled` prop for role-gated actions
// ============================================================
import { motion } from 'framer-motion'
import { BUTTON_TAP } from '@/utils/motion'
import { cn } from '@/utils/cn'

const variants = {
  primary: [
    'bg-[var(--color-primary)] text-[var(--text-on-primary)]',
    'hover:opacity-90 shadow-sm'
  ].join(' '),

  accent: [
    'bg-[var(--color-accent)] text-[var(--text-on-accent)]',
    'hover:opacity-90 shadow-[0_0_16px_var(--color-accent-20)]'
  ].join(' '),

  ghost: [
    'bg-transparent text-[var(--text-secondary)]',
    'hover:bg-[var(--color-primary-05)] hover:text-[var(--text-primary)]'
  ].join(' '),

  outline: [
    'bg-transparent text-[var(--text-primary)]',
    'border border-[var(--color-surface-border)]',
    'hover:border-[var(--color-secondary)] hover:bg-[var(--color-primary-05)]'
  ].join(' '),

  danger: [
    'bg-[var(--color-danger)] text-[var(--text-on-accent)]',
    'hover:opacity-90'
  ].join(' '),

  surface: [
    'bg-[var(--color-surface-raised)] text-[var(--text-primary)]',
    'border border-[var(--color-surface-border)]',
    'hover:border-[var(--color-secondary)]'
  ].join(' ')
}

const sizes = {
  xs:  'h-7  px-2.5 text-xs  gap-1.5 rounded-md',
  sm:  'h-8  px-3   text-sm  gap-1.5 rounded-lg',
  md:  'h-10 px-4   text-sm  gap-2   rounded-lg',
  lg:  'h-11 px-6   text-base gap-2  rounded-xl',
  xl:  'h-13 px-8   text-base gap-2.5 rounded-xl',
  icon:'h-9  w-9    rounded-lg flex-none p-0 justify-center',
}

export function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled = false,
  icon: Icon,
  iconRight,
  children,
  className,
  onClick,
  type = 'button',
  fullWidth = false,
  'aria-label': ariaLabel,
  ...props
}) {
  const isDisabled = disabled || loading
  const isFullWidth = fullWidth || className?.includes('w-full')

  return (
    <motion.button
      type={type}
      onClick={onClick}
      disabled={isDisabled}
      aria-label={ariaLabel}
      aria-busy={loading}
      {...BUTTON_TAP}
      className={cn(
        'inline-flex items-center justify-center font-medium',
        'transition-all duration-150 select-none',
        'focus-visible:outline-none focus-visible:ring-2',
        'focus-visible:ring-[var(--color-accent)] focus-visible:ring-offset-2',
        'focus-visible:ring-offset-[var(--color-bg)]',
        variants[variant] || variants.primary,
        sizes[size] || sizes.md,
        isDisabled && 'opacity-40 cursor-not-allowed pointer-events-none',
        isFullWidth && 'w-full',
        className
      )}
      {...props}
    >
      {loading ? (
        <Spinner size="sm" className="text-current" />
      ) : Icon && (
        <Icon size={size === 'xs' || size === 'sm' ? 14 : 16} className="flex-none" />
      )}
      {children && <span>{children}</span>}
      {iconRight && !loading && (
        <span className="ml-auto">{iconRight}</span>
      )}
    </motion.button>
  )
}

// ── Inline Spinner for Button ─────────────────────────────────
function Spinner({ size = 'sm', className }) {
  const sizeMap = { sm: 'w-4 h-4', md: 'w-5 h-5', lg: 'w-6 h-6' }
  return (
    <svg
      className={cn('animate-spin flex-none', sizeMap[size], className)}
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
      aria-hidden="true"
    >
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
      <path className="opacity-75" fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
    </svg>
  )
}

export default Button
