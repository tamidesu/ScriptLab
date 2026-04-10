// ============================================================
// src/pages/Auth/LoginPage.jsx
// Centered glass card over storyline background. Handles both login & registration.
// ============================================================
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Clapperboard } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import Input from '@/components/ui/Input'
import Button from '@/components/ui/Button'
import { PAGE_TRANSITION, SLIDE_IN_RIGHT, SLIDE_IN_LEFT } from '@/utils/motion'

export function LoginPage() {
  const [isLogin, setIsLogin] = useState(true)
  const [formData, setFormData] = useState({ email: '', password: '', password_confirm: '' })
  const [loading, setLoading] = useState(false)
  const [errorMsg, setErrorMsg] = useState(null)
  
  const { login, register } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setErrorMsg(null)
    setLoading(true)
    
    try {
      if (isLogin) {
        await login(formData.email, formData.password)
        navigate('/studio')
      } else {
        if (formData.password !== formData.password_confirm) {
          throw new Error('Passwords do not match')
        }
        await register({ email: formData.email, password: formData.password, password_confirm: formData.password_confirm })
        // After register, redirect to onboarding 
        navigate('/onboarding')
      }
    } catch (err) {
      setErrorMsg(
        err.response?.data?.message || 
        err.response?.data?.detail || 
        err.message || 
        'Authentication failed'
      )
    } finally {
      setLoading(false)
    }
  }

  // Visual background from Phase 0
  const RenderBackgroundLines = () => (
    <div className="bg-animated-lines">
      <svg xmlns="http://www.w3.org/2000/svg">
        {Array.from({ length: 12 }).map((_, i) => (
          <path
            key={i}
            className={i === 4 || i === 9 ? 'bg-line-accent' : 'bg-line'}
            style={{
              '--duration': `${15 + (i % 5) * 3}s`,
              '--delay': `-${i * 3}s`
            }}
            d={`M -100 ${100 + i * 80} Q ${400 + i * 50} ${i * -20} ${1500} ${200 + i * 90}`}
          />
        ))}
      </svg>
    </div>
  )

  return (
    <motion.div 
      {...PAGE_TRANSITION}
      className="min-h-screen bg-[var(--color-bg)] flex items-center justify-center p-4 relative overflow-hidden"
    >
      <RenderBackgroundLines />
      
      <div className="w-full max-w-md z-10">
        <div className="mb-8 flex flex-col items-center">
          <div className="w-12 h-12 rounded-xl bg-[var(--color-accent-10)] border border-[var(--color-accent-20)] flex items-center justify-center text-[var(--color-accent)] mb-4 shadow-accent-glow">
            <Clapperboard size={24} />
          </div>
          <h1 className="text-2xl font-semibold text-[var(--text-primary)] tracking-wide">
            ScriptLab
          </h1>
          <p className="text-[var(--text-secondary)] mt-2">Your AI Screenwriting Studio</p>
        </div>

        <div className="glass-dark rounded-2xl shadow-2xl overflow-hidden backdrop-blur-xl border border-[var(--color-surface-border)]">
          <div className="p-8">
            <h2 className="text-xl font-medium text-[var(--text-primary)] mb-6 text-center">
              {isLogin ? 'Welcome back' : 'Create your account'}
            </h2>

            {errorMsg && (
              <div className="mb-6 p-3 rounded-lg bg-[var(--color-danger)] bg-opacity-10 border border-[var(--color-danger)] border-opacity-30 text-[var(--color-danger)] text-sm">
                {errorMsg}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              <Input
                label="Email"
                type="email"
                required
                value={formData.email}
                onChange={e => setFormData({ ...formData, email: e.target.value })}
              />
              <Input
                label="Password"
                type="password"
                required
                value={formData.password}
                onChange={e => setFormData({ ...formData, password: e.target.value })}
              />
              
              <AnimatePresence mode="wait">
                {!isLogin && (
                  <motion.div
                    {...SLIDE_IN_RIGHT}
                    className="overflow-hidden"
                  >
                    <Input
                      label="Confirm Password"
                      type="password"
                      required={!isLogin}
                      value={formData.password_confirm}
                      onChange={e => setFormData({ ...formData, password_confirm: e.target.value })}
                    />
                  </motion.div>
                )}
              </AnimatePresence>

              <div className="pt-2">
                <Button
                  type="submit"
                  variant="primary"
                  className="w-full h-12 text-lg"
                  loading={loading}
                >
                  {isLogin ? 'Sign In' : 'Sign Up'}
                </Button>
              </div>
            </form>

            <div className="mt-6 text-center">
              <button
                type="button"
                onClick={() => {
                  setIsLogin(!isLogin)
                  setErrorMsg(null)
                }}
                className="text-sm text-[var(--text-secondary)] hover:text-[var(--color-primary)] transition-colors"
                disabled={loading}
              >
                {isLogin 
                  ? "Don't have an account? Sign up" 
                  : "Already have an account? Sign in"}
              </button>
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  )
}

export default LoginPage
