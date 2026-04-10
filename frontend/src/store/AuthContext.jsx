// ============================================================
// src/store/AuthContext.jsx
// Global auth state: user object, tokens, role helpers.
// Role separation is enforced via helper functions here.
// ============================================================
import { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { fetchCurrentUser, loginScreenwriter, registerScreenwriter } from '@/services/endpoints'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser]       = useState(null)
  const [loading, setLoading] = useState(true)  // true until we know auth state
  const [error, setError]     = useState(null)

  // ── Bootstrap: re-hydrate from stored token ──────────────
  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (token) {
      fetchCurrentUser()
        .then(res => setUser(res.data?.data || res.data))
        .catch(() => {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
        })
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [])

  // ── Login ─────────────────────────────────────────────────
  const login = useCallback(async (email, password) => {
    setError(null)
    const res = await loginScreenwriter({ email, password })
    const { access, refresh } = res.data?.data?.tokens || res.data
    localStorage.setItem('access_token', access)
    if (refresh) localStorage.setItem('refresh_token', refresh)

    const meRes = await fetchCurrentUser()
    const userData = meRes.data?.data || meRes.data
    setUser(userData)
    return userData
  }, [])

  // ── Register ──────────────────────────────────────────────
  const register = useCallback(async (payload) => {
    setError(null)
    const res = await registerScreenwriter(payload)
    const responseData = res.data?.data || res.data
    const tokens = responseData?.tokens
    if (tokens?.access) {
      localStorage.setItem('access_token', tokens.access)
      if (tokens.refresh) localStorage.setItem('refresh_token', tokens.refresh)
    }
    const meRes = await fetchCurrentUser()
    const userData = meRes.data?.data || meRes.data
    setUser(userData)
    return userData
  }, [])

  // ── Logout ────────────────────────────────────────────────
  const logout = useCallback(() => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    setUser(null)
  }, [])

  // ── Refresh user ──────────────────────────────────────────
  const refreshUser = useCallback(async () => {
    const res = await fetchCurrentUser()
    const userData = res.data?.data || res.data
    setUser(userData)
    return userData
  }, [])

  // ── Role Helpers (Global role from /api/auth/me/) ─────────
  const isScreenwriter = user?.role === 'screenwriter'
  const isCoAuthor     = user?.role === 'co_author'
  const isEditor       = user?.role === 'editor'
  const isProducer     = user?.role === 'producer'

  // ── Per-screenplay role (from collaborators array) ────────
  const getScreenplayRole = useCallback((screenplay) => {
    if (!screenplay || !user) return null
    // Owner always has screenwriter rights on their project
    if (screenplay.owner?.id === user.id) return 'screenwriter'
    const collab = screenplay.collaborators?.find(c => c.user?.id === user.id)
    return collab?.role || null
  }, [user])

  const canEditScreenplay = useCallback((screenplay) => {
    const role = getScreenplayRole(screenplay)
    return role === 'screenwriter' || role === 'co_author'
  }, [getScreenplayRole])

  const canDeleteFromScreenplay = useCallback((screenplay) => {
    const role = getScreenplayRole(screenplay)
    return role === 'screenwriter'
  }, [getScreenplayRole])

  const canLeaveNotes = useCallback((screenplay) => {
    const role = getScreenplayRole(screenplay)
    return role === 'screenwriter' || role === 'co_author' || role === 'editor'
  }, [getScreenplayRole])

  const isOwner = useCallback((screenplay) => {
    return screenplay?.owner?.id === user?.id
  }, [user])

  const value = {
    user,
    loading,
    error,
    login,
    register,
    logout,
    refreshUser,
    isScreenwriter,
    isCoAuthor,
    isEditor,
    isProducer,
    getScreenplayRole,
    canEditScreenplay,
    canDeleteFromScreenplay,
    canLeaveNotes,
    isOwner,
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuthContext() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuthContext must be used within AuthProvider')
  return ctx
}

export default AuthContext
