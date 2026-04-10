// ============================================================
// src/components/layout/AppShell.jsx
// Implements the "Focused Workspace" shell constraint from Phase 0.
// Minimal top bar, full-screen canvas.
// ============================================================
import { useState, useEffect } from 'react'
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Bell, Book, Clapperboard, Layers, LogOut, Moon, Sun, User as UserIcon } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useTheme } from '@/hooks/useTheme'
import { PAGE_TRANSITION } from '@/utils/motion'
import Avatar from '@/components/ui/Avatar'
import { cn } from '@/utils/cn'
import toast from 'react-hot-toast'

export function AppShell() {
  const { user, logout } = useAuth()
  const { isDark, toggleTheme } = useTheme()
  const location = useLocation()
  const navigate = useNavigate()
  
  // Minimal top bar is hidden when taking full-screen focus (e.g. Scene Editor)
  const isFocusMode = location.pathname.includes('/scene/')
  
  const [menuOpen, setMenuOpen] = useState(false)

  // Animated background from Phase 0
  const RenderBackgroundLines = () => (
    <div className="bg-animated-lines">
      <svg xmlns="http://www.w3.org/2000/svg">
        {Array.from({ length: 8 }).map((_, i) => (
          <path
            key={i}
            className={i % 3 === 0 ? 'bg-line-accent' : 'bg-line'}
            style={{
              '--duration': `${12 + (i % 4) * 4}s`,
              '--delay': `-${i * 2}s`
            }}
            d={`M -100 ${50 + i * 120} Q ${300 + i * 50} ${100 - i * 30} ${1500} ${200 + i * 80}`}
          />
        ))}
      </svg>
    </div>
  )

  return (
    <div className="min-h-screen bg-[var(--color-bg)] flex flex-col relative overflow-hidden transition-colors duration-300">
      <RenderBackgroundLines />

      <AnimatePresence>
        {!isFocusMode && (
          <motion.header
            initial={{ y: -64 }}
            animate={{ y: 0 }}
            exit={{ y: -64 }}
            transition={{ type: 'spring', stiffness: 300, damping: 30 }}
            className="flex-none h-16 border-b border-[var(--color-surface-border)] glass sticky top-0 z-[100]"
          >
            <div className="h-full px-6 flex items-center justify-between">
              
              {/* BRAND / NAV */}
              <div className="flex items-center gap-8">
                <Link to="/studio" className="flex items-center gap-2 group">
                  <div className="w-8 h-8 rounded bg-[var(--color-accent-10)] border border-[var(--color-accent-20)] flex items-center justify-center text-[var(--color-accent)] group-hover:scale-105 transition-transform">
                    <Clapperboard size={16} />
                  </div>
                  <span className="font-semibold tracking-wide text-[var(--text-primary)]">ScriptLab</span>
                </Link>

                <nav className="hidden md:flex items-center gap-1 text-sm font-medium">
                  <NavLink to="/studio" icon={Layers}>Studio</NavLink>
                  <NavLink to="/documents" icon={Book}>Base</NavLink>
                </nav>
              </div>

              {/* USER / ACTIONS */}
              <div className="flex items-center gap-3">
                <button 
                  onClick={toggleTheme}
                  className="p-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)] rounded-full hover:bg-[var(--color-surface)] transition-colors"
                  aria-label="Toggle Theme"
                >
                  {isDark ? <Sun size={18} /> : <Moon size={18} />}
                </button>
                
                <button 
                  onClick={() => toast.success('Notifications coming soon!')}
                  className="p-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)] rounded-full hover:bg-[var(--color-surface)] transition-colors relative"
                >
                  <Bell size={18} />
                  <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-[var(--color-accent)] rounded-full border border-[var(--color-bg)]" />
                </button>

                <div className="relative ml-2">
                  <button 
                    onClick={() => setMenuOpen(!menuOpen)}
                    className="focus:outline-none ring-2 ring-transparent focus:ring-[var(--color-accent)] rounded-full transition-all"
                  >
                    <Avatar user={user} size="sm" className="border border-[var(--color-surface-border)] cursor-pointer hover:border-[var(--color-secondary)]" />
                  </button>

                  <AnimatePresence>
                    {menuOpen && (
                      <motion.div
                        initial={{ opacity: 0, scale: 0.95, y: 10 }}
                        animate={{ opacity: 1, scale: 1, y: 0 }}
                        exit={{ opacity: 0, scale: 0.95, y: 10 }}
                        className="absolute right-0 mt-2 w-56 bg-[var(--color-surface)] border border-[var(--color-surface-border)] shadow-xl rounded-xl overflow-hidden z-[110] flex flex-col py-1"
                      >
                        <div className="px-4 py-3 border-b border-[var(--color-surface-border)]">
                          <p className="text-sm font-medium text-[var(--text-primary)] truncate">{user?.first_name} {user?.last_name}</p>
                          <p className="text-xs text-[var(--text-secondary)] truncate">{user?.email}</p>
                        </div>
                        
                        <div className="py-1">
                          <Link 
                            to="/profile" 
                            onClick={() => setMenuOpen(false)}
                            className="w-full text-left px-4 py-2 text-sm text-[var(--text-primary)] hover:bg-[var(--color-surface-raised)] flex items-center gap-2"
                          >
                            <UserIcon size={14} className="text-[var(--text-secondary)]" />
                            Profile
                          </Link>
                        </div>
                        
                        <div className="py-1 border-t border-[var(--color-surface-border)]">
                          <button 
                            onClick={() => {
                              logout()
                              navigate('/auth')
                            }} 
                            className="w-full text-left px-4 py-2 text-sm text-[var(--text-primary)] hover:bg-[var(--color-surface-raised)] flex items-center gap-2 hover:text-[var(--color-danger)]"
                          >
                            <LogOut size={14} className="text-[var(--text-secondary)] transition-colors" />
                            Log out
                          </button>
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              </div>
            </div>
          </motion.header>
        )}
      </AnimatePresence>

      {/* OVERLAY to dismiss dropdowns */}
      {menuOpen && <div className="fixed inset-0 z-[90] pointer-events-auto bg-black/0" onClick={() => setMenuOpen(false)} />}

      {/* PAGE CONTENT */}
      <main className={cn(
        "flex-1 relative z-10 w-full overflow-x-hidden flex flex-col",
        isFocusMode ? "" : "page-content container mx-auto px-4 py-8"
      )}>
        <AnimatePresence mode="wait">
          <motion.div
            key={location.pathname}
            {...PAGE_TRANSITION}
            className="flex-1 flex flex-col w-full h-full"
          >
            <Outlet />
          </motion.div>
        </AnimatePresence>
      </main>

    </div>
  )
}

function NavLink({ to, children, icon: Icon }) {
  const location = useLocation()
  const isActive = location.pathname.startsWith(to)
  
  return (
    <Link
      to={to}
      className={cn(
        "relative px-3 py-2 flex items-center gap-1.5 transition-colors duration-200",
        isActive ? "text-[var(--text-primary)]" : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
      )}
    >
      <Icon size={14} className={isActive ? "text-[var(--color-accent)]" : "opacity-70"} />
      {children}
      {isActive && (
        <motion.div 
          layoutId="nav-pill"
          className="absolute inset-0 bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-lg -z-10 shadow-sm"
          transition={{ type: "spring", stiffness: 400, damping: 30 }}
        />
      )}
    </Link>
  )
}

export default AppShell
