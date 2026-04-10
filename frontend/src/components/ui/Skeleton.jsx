// ============================================================
// src/components/ui/Skeleton.jsx
// Visual placeholder during loading state
// ============================================================
import { cn } from '@/utils/cn'

export function Skeleton({ className, rounded = 'rounded-md', ...props }) {
  return (
    <div
      className={cn(
        'skeleton', // from globals.css
        rounded,
        className
      )}
      {...props}
    />
  )
}

export function SkeletonCard({ className }) {
  return (
    <div className={cn('card p-6 flex flex-col gap-4', className)}>
      <Skeleton className="h-6 w-1/3" />
      <Skeleton className="h-4 w-full mt-2" />
      <Skeleton className="h-4 w-5/6" />
      <div className="flex justify-between mt-auto pt-4">
        <Skeleton className="h-4 w-1/4 rounded-full" />
        <Skeleton className="h-8 w-24 rounded-lg" />
      </div>
    </div>
  )
}

export default Skeleton
