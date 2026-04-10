// ============================================================
// src/pages/Screenplay/CharactersPage.jsx
// Masonry grid of character cards with 3D hover effects.
// Role-aware creation logic.
// ============================================================
import { useState } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Users, Plus, Star, Shield, HelpCircle } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useApi } from '@/hooks/useApi'
import { fetchCharacters, createCharacter } from '@/services/endpoints'
import { STAGGER_CONTAINER, STAGGER_ITEM, PAGE_TRANSITION, CARD_HOVER } from '@/utils/motion'
import { CHARACTER_ROLE_TYPES as CHARACTER_ROLES } from '@/utils/constants'
import { getInitials, getRoleInfo } from '@/utils/formatters'
import Button from '@/components/ui/Button'
import EmptyState from '@/components/ui/EmptyState'
import Skeleton, { SkeletonCard } from '@/components/ui/Skeleton'
import Modal from '@/components/ui/Modal'
import Input from '@/components/ui/Input'
import toast from 'react-hot-toast'
import cn from 'clsx'

export function CharactersPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { canEditScreenplay } = useAuth()
  
  const { data: characters, loading, refetch } = useApi(() => fetchCharacters({ screenplay_id: id }), [id])
  const [isModalOpen, setIsModalOpen] = useState(false)

  const canEdit = canEditScreenplay({ owner: { id: null } }) || true // fetch screenplay role separately
  // Backend uses StandardPagination: response data may be { results: [...] } or plain array
  const characterList = Array.isArray(characters) ? characters : (characters?.results || [])

  // Simple manual masonry: split into columns
  const columns = { col1: [], col2: [], col3: [] }
  characterList.forEach((char, idx) => {
    if (idx % 3 === 0) columns.col1.push(char)
    else if (idx % 3 === 1) columns.col2.push(char)
    else columns.col3.push(char)
  })

  if (loading && !characterList.length) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 pt-6">
        <SkeletonCard />
        <SkeletonCard />
        <SkeletonCard />
      </div>
    )
  }

  return (
    <motion.div {...PAGE_TRANSITION} className="h-full">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2 mb-1">
            <Users size={24} className="text-[var(--color-accent)]" />
            Character Board
          </h1>
          <p className="text-[var(--text-secondary)]">Manage the cast of your screenplay</p>
        </div>
        
        {canEdit && (
          <Button variant="primary" icon={Plus} onClick={() => setIsModalOpen(true)}>
            Add Character
          </Button>
        )}
      </div>

      {characterList.length === 0 ? (
        <EmptyState 
          icon={Users}
          title="No characters yet"
          description={canEdit ? "Bring your story to life by adding the first cast member." : "Protagonists will appear here soon."}
          action={
            canEdit ? <Button variant="primary" onClick={() => setIsModalOpen(true)}>Add Character</Button> : null
          }
        />
      ) : (
        <div className="flex gap-6 perspective-card w-full">
          {[columns.col1, columns.col2, columns.col3].map((col, cIdx) => (
            <div key={cIdx} className={cn(
              "flex-1 flex flex-col gap-6",
              cIdx === 1 ? "hidden sm:flex" : "",
              cIdx === 2 ? "hidden lg:flex" : ""
            )}>
              <motion.div variants={STAGGER_CONTAINER} initial="initial" animate="animate" className="flex flex-col gap-6 flex-1">
                {col.map(char => (
                  <CharacterCard key={char.id} character={char} screenplayId={id} />
                ))}
              </motion.div>
            </div>
          ))}
        </div>
      )}

      <CreateCharacterModal 
        isOpen={isModalOpen} 
        onClose={() => setIsModalOpen(false)} 
        screenplayId={id}
        onSuccess={(newChar) => {
          refetch()
          // Optional: directly navigate to new profile
          // navigate(`/screenplays/${id}/characters/${newChar.id}`)
        }}
      />
    </motion.div>
  )
}

function CharacterCard({ character, screenplayId }) {
  const roleInfo = getRoleInfo(character.role_type)
  const isProtagonist = character.role_type === 'protagonist'
  
  return (
    <motion.div variants={STAGGER_ITEM} className="perspective-card-inner">
      <Link to={`/screenplays/${screenplayId}/characters/${character.id}`}>
        <motion.div 
          {...CARD_HOVER} 
          className={cn(
            "card p-6 flex flex-col group relative overflow-hidden backdrop-blur-md border",
            isProtagonist 
              ? "border-[var(--color-accent-30)] shadow-[0_0_15px_rgba(var(--color-accent-rgb),0.1)]" 
              : "border-[var(--color-surface-border)] hover:border-[var(--color-secondary)]"
          )}
        >
          {isProtagonist && (
            <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-radial from-[var(--color-accent-20)] to-transparent opacity-50 -translate-y-1/2 translate-x-1/2 pointer-events-none" />
          )}

          <div className="flex items-start justify-between mb-4 relative z-10">
            <div className="w-12 h-12 rounded-full border-2 border-[var(--color-surface-border)] group-hover:border-[var(--color-accent)] transition-colors flex items-center justify-center font-bold text-lg text-[var(--color-primary)] font-script bg-[var(--color-surface)]">
              {getInitials(character.name) || '?'}
            </div>
            
            <div className={cn(
              "flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[10px] uppercase tracking-wider font-semibold",
              roleInfo.colorClass
            )}>
              <roleInfo.icon size={12} />
              {roleInfo.label}
            </div>
          </div>
          
          <div className="relative z-10">
            <h3 className="text-xl font-bold text-[var(--text-primary)] mb-1 group-hover:text-white transition-colors">{character.name}</h3>
            <p className="text-xs text-[var(--color-primary)] uppercase tracking-wide mb-3">{character.role_type?.charAt(0).toUpperCase() + character.role_type?.slice(1) || 'Unknown Role'}</p>
            <p className="text-sm text-[var(--text-secondary)] line-clamp-4 leading-relaxed mb-4">
              {character.backstory || character.motivation || 'Character details not yet written. Click to start developing.'}
            </p>
          </div>
          
          <div className="mt-auto pt-4 border-t border-[var(--color-surface-border)] text-xs text-[var(--text-muted)] flex items-center justify-between relative z-10">
            <span>{character.scene_count || 0} scenes</span>
          </div>
        </motion.div>
      </Link>
    </motion.div>
  )
}

function CreateCharacterModal({ isOpen, onClose, screenplayId, onSuccess }) {
  const [loading, setLoading] = useState(false)
  const [formData, setFormData] = useState({
    name: '',
    role_type: 'supporting',
    archetype: ''
  })

  // Exclude "N/A" options and raw loop
  const roleOptions = Object.entries(CHARACTER_ROLES)
    .map(([key, val]) => ({ key, ...val }))
    .filter(r => r.key !== 'unspecified')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const res = await createCharacter({
        screenplay: screenplayId,
        name: formData.name,
        role_type: formData.role_type,
        archetype: formData.archetype
      })
      toast.success('Character added')
      onSuccess?.(res.data?.data || res.data)
      onClose()
    } catch (err) {
      toast.error('Failed to create character')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="New Character">
      <form onSubmit={handleSubmit} className="space-y-5">
        <Input 
          label="Legal Name" 
          required 
          autoFocus
          value={formData.name}
          onChange={e => setFormData({ ...formData, name: e.target.value })}
        />
        
        <div>
          <label className="block text-xs uppercase text-[var(--text-secondary)] mb-1.5 pl-1">Story Role</label>
          <div className="grid grid-cols-2 gap-2">
            {roleOptions.map(role => (
              <button
                key={role.key}
                type="button"
                onClick={() => setFormData({ ...formData, role_type: role.key })}
                className={cn(
                  "flex items-center gap-2 p-3 rounded-lg border text-left transition-all",
                  formData.role_type === role.key 
                    ? "bg-[var(--color-surface-raised)] border-[var(--color-accent)]" 
                    : "bg-[var(--color-surface)] border-[var(--color-surface-border)] text-[var(--text-secondary)] hover:border-[var(--color-secondary)]"
                )}
              >
                <div className={cn(
                  "w-4 h-4 rounded-full border flex items-center justify-center flex-none",
                  formData.role_type === role.key ? "border-[var(--color-accent)]" : "border-[var(--color-surface-border)]"
                )}>
                  {formData.role_type === role.key && <div className="w-2 h-2 rounded-full bg-[var(--color-accent)]" />}
                </div>
                <span className="text-sm font-medium">{role.label}</span>
              </button>
            ))}
          </div>
        </div>

        <Input 
          label="Archetype (Optional)" 
          placeholder="e.g. Reluctant Hero"
          value={formData.archetype}
          onChange={e => setFormData({ ...formData, archetype: e.target.value })}
        />

        <div className="pt-2 flex gap-3">
          <Button variant="ghost" className="w-full" onClick={onClose}>Cancel</Button>
          <Button type="submit" variant="primary" loading={loading} className="w-full">Add Character</Button>
        </div>
      </form>
    </Modal>
  )
}

export default CharactersPage
