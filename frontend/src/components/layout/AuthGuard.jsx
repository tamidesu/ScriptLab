// ============================================================
// src/components/layout/AuthGuard.jsx
// Protects routes from unauthenticated users. Role-based checks
// can be added here if needed, but basic auth is the minimum.
// ============================================================
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'
import { Spinner } from '@/components/ui/Spinner'

export function AuthGuard() {
  const { user, loading } = useAuth()
  const location = useLocation()

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[var(--color-bg)]">
        <Spinner size="lg" className="text-[var(--color-primary)]" />
      </div>
    )
  }

  if (!user) {
    // Redirect to login but remember where they tried to go
    return <Navigate to="/auth" state={{ from: location }} replace />
  }

  // If user is authenticated but hasn't completed onboarding,
  // and they aren't already on the onboarding page, redirect them there.
  if (!user.first_name || !user.role) {
    if (location.pathname !== '/onboarding') {
      return <Navigate to="/onboarding" replace />
    }
  } else if (location.pathname === '/onboarding') {
      // If user has completed onboarding and is trying to access onboarding, redirect to studio
      return <Navigate to="/studio" replace />
  }

  // User is authenticated and fully onboarded (or currently onboarding)
  return <Outlet />
}

export default AuthGuard
