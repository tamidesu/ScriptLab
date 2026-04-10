// ============================================================
// src/components/ui/Badge.jsx
// Visual badge tracking STATUS_CHOICES from domain
// ============================================================
import { cn } from '@/utils/cn'

export function Badge({ children, className, variantClass = 'badge-neutral', icon: Icon }) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium',
        variantClass,
        className
      )}
    >
      {Icon && <Icon size={12} />}
      {children}
    </span>
  )
}

export default Badge
