// ============================================================
// src/components/ui/Spinner.jsx
// ============================================================
import { cn } from '@/utils/cn'

export function Spinner({ size = 'md', className, colorClass = 'text-[var(--color-primary)]' }) {
  const sizeMap = {
    sm: 'w-4 h-4 border-2',
    md: 'w-6 h-6 border-2',
    lg: 'w-10 h-10 border-3',
    xl: 'w-16 h-16 border-4'
  }

  return (
    <div className={cn('flex justify-center items-center', className)}>
      <div 
        className={cn(
          'rounded-full animate-spin',
          sizeMap[size],
          colorClass
        )}
        style={{
          borderBottomColor: 'transparent',
          borderRightColor: 'transparent'
        }}
      />
    </div>
  )
}

export default Spinner
