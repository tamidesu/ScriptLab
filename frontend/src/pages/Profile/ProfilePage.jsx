// ============================================================
// src/pages/Profile/ProfilePage.jsx
// ============================================================
import { useState } from 'react'
import { motion } from 'framer-motion'
import { User, Mail, Shield, Save } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { PAGE_TRANSITION } from '@/utils/motion'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Avatar from '@/components/ui/Avatar'
import toast from 'react-hot-toast'

export function ProfilePage() {
  const { user } = useAuth()
  
  const [formData, setFormData] = useState({
    first_name: user?.first_name || '',
    last_name: user?.last_name || '',
    bio: user?.bio || ''
  })
  
  const [loading, setLoading] = useState(false)

  const handleSave = async () => {
    setLoading(true)
    // mock save
    setTimeout(() => {
      setLoading(false)
      toast.success('Profile updated (mock)')
    }, 800)
  }

  return (
    <motion.div {...PAGE_TRANSITION} className="max-w-3xl mx-auto py-10">
      <div className="flex items-center gap-4 mb-10">
        <Avatar user={user} size="xl" className="border-4 border-[var(--color-surface)] shadow-md" />
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-2">
            {user?.first_name} {user?.last_name}
          </h1>
          <p className="text-[var(--text-secondary)] flex items-center gap-2 mt-1">
            <Mail size={14}/> {user?.email}
          </p>
          <div className="inline-flex mt-2 items-center gap-1.5 px-3 py-1 rounded-full bg-[var(--color-surface-raised)] border border-[var(--color-surface-border)] text-xs font-semibold uppercase tracking-wider text-[var(--color-primary)]">
            <Shield size={12}/> {user?.role?.replace('_', ' ')}
          </div>
        </div>
      </div>

      <div className="card p-8 space-y-6">
        <h3 className="text-lg font-semibold border-b border-[var(--color-surface-border)] pb-4 flex items-center gap-2">
          <User size={18}/> Personal Information
        </h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Input 
            label="First Name" 
            value={formData.first_name}
            onChange={e => setFormData({ ...formData, first_name: e.target.value })}
          />
          <Input 
            label="Last Name" 
            value={formData.last_name}
            onChange={e => setFormData({ ...formData, last_name: e.target.value })}
          />
        </div>

        <div className="relative">
          <label className="absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold">
            Bio
          </label>
          <textarea
            className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl p-4 text-[var(--text-primary)] min-h-[120px] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none resize-none"
            value={formData.bio}
            onChange={e => setFormData({ ...formData, bio: e.target.value })}
          />
        </div>

        <div className="pt-4 flex justify-end">
          <Button variant="primary" icon={Save} onClick={handleSave} loading={loading}>
            Save Changes
          </Button>
        </div>
      </div>
    </motion.div>
  )
}

export default ProfilePage
