// ============================================================
// src/components/ui/Avatar.jsx
// Visual avatar with automatic initials fallback and consistent color
// ============================================================
import { cn } from '@/utils/cn'
import { getInitials, colorFromString } from '@/utils/formatters'

export function Avatar({ 
  user, 
  size = 'md', 
  className 
}) {
  const sizeMap = {
    xs: 'w-6 h-6 text-[10px]',
    sm: 'w-8 h-8 text-xs',
    md: 'w-10 h-10 text-sm',
    lg: 'w-12 h-12 text-base',
    xl: 'w-16 h-16 text-lg'
  }

  const { first_name, last_name, avatar_url, email } = user || {}
  const identifier = first_name ? `${first_name} ${last_name}` : email || '?'

  const fallbackColor = colorFromString(identifier)
  const initials = getInitials(first_name, last_name) || identifier.charAt(0).toUpperCase()

  return (
    <div
      className={cn(
        'relative inline-flex items-center justify-center overflow-hidden rounded-full font-medium shadow-sm flex-none',
        sizeMap[size],
        className
      )}
      style={{
        backgroundColor: !avatar_url ? fallbackColor : undefined,
        color: '#ffffff'
      }}
      title={identifier}
    >
      {avatar_url ? (
        <img 
          src={avatar_url} 
          alt={identifier} 
          className="w-full h-full object-cover" 
        />
      ) : (
        <span>{initials}</span>
      )}
    </div>
  )
}

export default Avatar
