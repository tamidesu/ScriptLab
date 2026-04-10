// ============================================================
// src/pages/Auth/OnboardingPage.jsx
// Step-by-step master for getting First Name, Last Name, Bio and Role
// Redirects to /studio on complete (AuthGuard handles this implicitly).
// ============================================================
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuth } from '@/hooks/useAuth'
import { completeOnboarding } from '@/services/endpoints'
import Input from '@/components/ui/Input'
import Button from '@/components/ui/Button'
import { PAGE_TRANSITION, FADE_UP } from '@/utils/motion'
import toast from 'react-hot-toast'
import { USER_ROLES } from '@/utils/constants'
import { cn } from '@/utils/cn'

export function OnboardingPage() {
  const { user, refreshUser } = useAuth()
  const navigate = useNavigate()
  
  const [step, setStep] = useState(1)
  const [loading, setLoading] = useState(false)
  
  const [formData, setFormData] = useState({
    first_name: user?.first_name || '',
    last_name: user?.last_name || '',
    bio: user?.bio || '',
    role: user?.role || ''
  })

  // We only show screenwriter and co_author as options during registration.
  // Editors and Producers are usually invited to specific projects,
  // but if the business rule allows selecting them globally, they are here.
  const roleOptions = [
    { ...USER_ROLES.screenwriter, description: 'Owns projects & invites others.' },
    { ...USER_ROLES.co_author,    description: 'Writes alongside the owner.' },
    { ...USER_ROLES.editor,       description: 'Leaves notes, cannot write.' }
  ]

  const handleNext = () => setStep(prev => prev + 1)
  const handlePrev = () => setStep(prev => prev - 1)

  const handleSubmit = async (e) => {
    if (e) e.preventDefault()
    if (!formData.first_name || !formData.role) {
      toast.error('Name and Role are required')
      return
    }

    setLoading(true)
    try {
      await completeOnboarding(formData)
      await refreshUser()
      navigate('/studio')
      toast.success('Welcome to ScriptLab!')
    } catch (err) {
      toast.error('Failed to save profile')
    } finally {
      setLoading(false)
    }
  }

  const stepVariants = {
    initial: { opacity: 0, x: 20 },
    animate: { opacity: 1, x: 0 },
    exit: { opacity: 0, x: -20 },
    transition: { duration: 0.3, ease: 'easeOut' }
  }

  return (
    <motion.div 
      {...PAGE_TRANSITION}
      className="min-h-screen bg-[var(--color-bg)] flex items-center justify-center p-4"
    >
      <div className="w-full max-w-lg">
        {/* Progress indicator */}
        <div className="mb-8 flex gap-2 w-full justify-center">
          {[1, 2, 3].map(i => (
            <div 
              key={i} 
              className={cn(
                "h-1.5 rounded-full transition-all duration-300",
                i <= step ? "w-12 bg-[var(--color-accent)]" : "w-6 bg-[var(--color-surface-border)]"
              )} 
            />
          ))}
        </div>

        <div className="glass rounded-2xl p-8 lg:p-12 shadow-card relative overflow-hidden">
          <AnimatePresence mode="wait">
            
            {step === 1 && (
              <motion.div key="step1" {...stepVariants}>
                <h2 className="text-2xl font-semibold mb-2">Welcome! Let's get to know you.</h2>
                <p className="text-[var(--text-secondary)] mb-8">How should we address you?</p>
                <div className="space-y-5">
                  <Input
                    label="First Name"
                    value={formData.first_name}
                    onChange={e => setFormData({ ...formData, first_name: e.target.value })}
                    autoFocus
                  />
                  <Input
                    label="Last Name (Optional)"
                    value={formData.last_name}
                    onChange={e => setFormData({ ...formData, last_name: e.target.value })}
                  />
                  <Button 
                    variant="primary" 
                    className="w-full mt-4" 
                    onClick={handleNext}
                    disabled={!formData.first_name.trim()}
                  >
                    Continue
                  </Button>
                </div>
              </motion.div>
            )}

            {step === 2 && (
              <motion.div key="step2" {...stepVariants}>
                <h2 className="text-2xl font-semibold mb-2">What is your primary role?</h2>
                <p className="text-[var(--text-secondary)] mb-8">This helps us tailor your workspace.</p>
                <div className="space-y-4">
                  {roleOptions.map(role => (
                    <div 
                      key={role.value}
                      onClick={() => setFormData({ ...formData, role: role.value })}
                      className={cn(
                        "p-4 rounded-xl border cursor-pointer transition-all duration-200",
                        formData.role === role.value 
                          ? "bg-[var(--color-accent-10)] border-[var(--color-accent)]"
                          : "bg-[var(--color-surface)] border-[var(--color-surface-border)] hover:border-[var(--color-secondary)]"
                      )}
                    >
                      <div className="flex items-center gap-3 w-full">
                        <div className={cn(
                          "w-5 h-5 rounded-full border-2 flex items-center justify-center flex-none",
                          formData.role === role.value ? "border-[var(--color-accent)]" : "border-[var(--color-surface-border)]"
                        )}>
                          {formData.role === role.value && <div className="w-2.5 h-2.5 rounded-full bg-[var(--color-accent)]" />}
                        </div>
                        <div>
                          <p className="font-medium text-[var(--text-primary)]">{role.label}</p>
                          <p className="text-xs text-[var(--text-secondary)] mt-0.5">{role.description}</p>
                        </div>
                      </div>
                    </div>
                  ))}
                  <div className="flex gap-3 pt-4">
                    <Button variant="ghost" onClick={handlePrev} className="flex-1">Back</Button>
                    <Button 
                      variant="primary" 
                      onClick={handleNext} 
                      className="flex-1"
                      disabled={!formData.role}
                    >
                      Continue
                    </Button>
                  </div>
                </div>
              </motion.div>
            )}

            {step === 3 && (
              <motion.div key="step3" {...stepVariants}>
                <h2 className="text-2xl font-semibold mb-2">A quick bio?</h2>
                <p className="text-[var(--text-secondary)] mb-8">Optional. Your collaborators will see this.</p>
                <div className="space-y-5">
                  <div className="relative">
                    <textarea
                      value={formData.bio}
                      onChange={e => setFormData({ ...formData, bio: e.target.value })}
                      className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl p-4 text-[var(--text-primary)] min-h-[120px] focus:outline-none focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] transition-all resize-none"
                      placeholder="e.g. Award-winning screenwriter obsessed with non-linear storytelling."
                    />
                  </div>
                  <div className="flex gap-3 pt-4">
                    <Button variant="ghost" onClick={handlePrev} className="flex-1" disabled={loading}>Back</Button>
                    <Button 
                      variant="accent" 
                      onClick={handleSubmit} 
                      className="flex-1"
                      loading={loading}
                    >
                      Complete Setup
                    </Button>
                  </div>
                </div>
              </motion.div>
            )}

          </AnimatePresence>
        </div>
      </div>
    </motion.div>
  )
}

export default OnboardingPage
