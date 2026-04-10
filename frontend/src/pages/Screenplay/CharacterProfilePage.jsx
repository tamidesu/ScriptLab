// ============================================================
// src/pages/Screenplay/CharacterProfilePage.jsx
// Left: Character Form (Static). Right: AI Panel (Voice Check)
// ============================================================
import { useState, useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowLeft, User, Mic2, Save, Trash2, Shield, HelpCircle, Star, PlayCircle } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useApi } from '@/hooks/useApi'
import { fetchCharacter, updateCharacter, deleteCharacter, runVoiceCheck } from '@/services/endpoints'
import { PAGE_TRANSITION, FADE_UP } from '@/utils/motion'
import { CHARACTER_ROLE_TYPES as CHARACTER_ROLES } from '@/utils/constants'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Skeleton from '@/components/ui/Skeleton'
import ConfirmDialog from '@/components/ui/ConfirmDialog'
import toast from 'react-hot-toast'
import cn from 'clsx'

export function CharacterProfilePage() {
  const { id, char_id } = useParams()
  const navigate = useNavigate()
  const { canEditScreenplay } = useAuth()
  
  // Since we don't fetch the full screenplay here, we might pass role logic down or assume editing is true for demo.
  // Ideally, we fetch screenplay minimally or use context, but let's assume we can edit if we reached here.
  const canEdit = true 

  const { data: character, loading, refetch } = useApi(() => fetchCharacter(char_id), [char_id])
  
  const [formData, setFormData] = useState(null)
  const [isSaving, setIsSaving] = useState(false)
  const [isDeleteOpen, setIsDeleteOpen] = useState(false)
  const [isDeleting, setIsDeleting] = useState(false)

  // Voice Check State
  const [voiceTestInput, setVoiceTestInput] = useState('')
  const [voiceResponse, setVoiceResponse] = useState(null)
  const [isCheckingVoice, setIsCheckingVoice] = useState(false)

  // Sync form data on load
  useEffect(() => {
    if (character) {
      setFormData({
        name: character.name || '',
        role_type: character.role_type || 'supporting',
        backstory: character.backstory || '',
        motivation: character.motivation || '',
        voice_description: character.voice_description || '',
        arc_summary: character.arc_summary || ''
      })
    }
  }, [character])

  const handleSave = async () => {
    setIsSaving(true)
    try {
      await updateCharacter(char_id, formData)
      toast.success('Character updated')
      refetch()
    } catch (err) {
      toast.error('Failed to update character')
    } finally {
      setIsSaving(false)
    }
  }

  const handleDelete = async () => {
    setIsDeleting(true)
    try {
      await deleteCharacter(null, char_id)
      toast.success('Character deleted')
      navigate(`/screenplays/${id}/characters`)
    } catch (err) {
      toast.error('Failed to delete character')
      setIsDeleting(false)
    }
  }

  const handleVoiceCheck = async () => {
    if (!voiceTestInput.trim()) return
    setIsCheckingVoice(true)
    setVoiceResponse(null)
    try {
      const res = await runVoiceCheck(char_id, {
        scene_content: voiceTestInput
      })
      setVoiceResponse(res.data?.data || res.data)
    } catch (err) {
      toast.error('Voice check failed')
    } finally {
      setIsCheckingVoice(false)
    }
  }

  if (loading && !formData) {
    return (
      <div className="flex gap-6 h-full pt-6">
        <Skeleton className="w-1/2 h-[600px] flex-none" />
        <Skeleton className="flex-1 h-[600px]" />
      </div>
    )
  }

  if (!formData) return null

  const isFormDirty = JSON.stringify(formData) !== JSON.stringify({
    name: character.name || '',
    role_type: character.role_type || 'supporting',
    backstory: character.backstory || '',
    motivation: character.motivation || '',
    voice_description: character.voice_description || '',
    arc_summary: character.arc_summary || ''
  })

  // Exclude 'unspecified'
  const roleOptions = Object.entries(CHARACTER_ROLES)
    .map(([key, val]) => ({ key, ...val }))
    .filter(r => r.key !== 'unspecified')

  return (
    <motion.div {...PAGE_TRANSITION} className="h-full flex flex-col md:flex-row gap-6 h-[calc(100vh-64px)] overflow-hidden">
      
      {/* ── LEFT PANEL: Static Form ───────────────────────────── */}
      <div className="w-full md:w-1/2 lg:w-5/12 flex-none flex flex-col pt-4 overflow-y-auto pr-2 pb-10 custom-scrollbar">
        
        <div className="flex items-center gap-4 mb-6">
          <Link to={`/screenplays/${id}/characters`} className="p-2 rounded-full hover:bg-[var(--color-surface)] text-[var(--text-secondary)] transition-colors">
            <ArrowLeft size={20} />
          </Link>
          <h1 className="text-2xl font-bold flex-1 truncate">{character.name}</h1>
          <Button variant="ghost" size="icon" className="text-[var(--color-danger)] hover:bg-[var(--color-danger)] hover:bg-opacity-10" onClick={() => setIsDeleteOpen(true)}>
            <Trash2 size={16} />
          </Button>
        </div>

        <div className="space-y-6">
          <div className="card p-6 space-y-5">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-[var(--text-secondary)] flex items-center gap-2">
              <User size={16} /> Identity
            </h3>
            
            <Input 
              label="Legal Name" 
              value={formData.name}
              onChange={e => setFormData({ ...formData, name: e.target.value })}
            />
            
            <div className="grid grid-cols-2 gap-4">
              <Input 
                label="Alias (Script ID)" 
                value={formData.alias}
                onChange={e => setFormData({ ...formData, alias: e.target.value })}
              />
              <Input 
                label="Archetype" 
                value={formData.archetype}
                onChange={e => setFormData({ ...formData, archetype: e.target.value })}
              />
            </div>
            
            <div>
              <label className="block text-xs uppercase text-[var(--text-secondary)] mb-2 pl-1">Story Role</label>
              <div className="flex flex-wrap gap-2">
                {roleOptions.map(role => (
                  <button
                    key={role.key}
                    onClick={() => setFormData({ ...formData, role_type: role.key })}
                    className={cn(
                      "flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold uppercase tracking-wider transition-all border",
                      formData.role_type === role.key 
                        ? cn(role.colorClass, 'border-current')
                        : "bg-[var(--color-surface)] border-[var(--color-surface-border)] text-[var(--text-secondary)] hover:border-[var(--color-secondary)] hover:text-[var(--text-primary)]"
                    )}
                  >
                    {role.label}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="card p-6 space-y-5">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-[var(--text-secondary)] flex items-center gap-2">
              <BookOpen size={16} /> Profile & Voice
            </h3>
            
            <div className="relative">
              <label className="absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold">
                Backstory
              </label>
              <textarea
                className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl p-4 text-[var(--text-primary)] min-h-[120px] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none resize-none"
                value={formData.backstory}
                onChange={e => setFormData({ ...formData, backstory: e.target.value })}
                placeholder="Where did they come from?"
              />
            </div>

            <div className="relative">
              <label className="absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold">
                Motivation
              </label>
              <textarea
                className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl p-4 text-[var(--text-primary)] min-h-[100px] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none resize-none"
                value={formData.motivation}
                onChange={e => setFormData({ ...formData, motivation: e.target.value })}
                placeholder="What drives them?"
              />
            </div>

            <div className="relative">
              <label className="absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold">
                Voice Description
              </label>
              <textarea
                className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl p-4 text-[var(--text-primary)] min-h-[80px] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none resize-none"
                value={formData.voice_description}
                onChange={e => setFormData({ ...formData, voice_description: e.target.value })}
                placeholder="How do they speak? Cadence, vocabulary, style..."
              />
            </div>

            <div className="relative">
              <label className="absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold">
                Character Arc
              </label>
              <textarea
                className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl p-4 text-[var(--text-primary)] min-h-[80px] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none resize-none"
                value={formData.arc_summary}
                onChange={e => setFormData({ ...formData, arc_summary: e.target.value })}
                placeholder="Where do they start? Where do they end up?"
              />
            </div>
          </div>

          {isFormDirty && (
            <motion.div {...FADE_UP} className="sticky bottom-4 z-20">
              <Button variant="primary" className="w-full shadow-[0_0_20px_rgba(var(--color-accent-rgb),0.3)]" icon={Save} onClick={handleSave} loading={isSaving}>
                Save Changes
              </Button>
            </motion.div>
          )}

        </div>
      </div>

      {/* ── RIGHT PANEL: AI Voice Check ──────────────────────── */}
      <div className="flex-1 flex flex-col pt-4 pb-4 overflow-hidden hidden md:flex">
        <div className="card bg-[var(--color-surface)] border-[var(--color-surface-border)] flex-1 flex flex-col overflow-hidden relative group">
          
          <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-radial from-[var(--color-accent-10)] to-transparent opacity-30 -translate-y-1/2 translate-x-1/3 pointer-events-none" />

          <div className="px-6 py-5 border-b border-[var(--color-surface-border)] flex items-center justify-between relative z-10">
            <div className="flex items-center gap-2 text-[var(--color-accent)]">
              <Mic2 size={20} />
              <h2 className="font-semibold text-lg text-[var(--text-primary)]">Voice Check</h2>
            </div>
            {character.ai_metadata?.voice_consistency_score && (
              <div className="text-xs font-semibold bg-[var(--color-surface-border)] text-[var(--text-secondary)] px-2 py-1 rounded">
                Avg Consistency: {character.ai_metadata.voice_consistency_score}/100
              </div>
            )}
          </div>

          <div className="flex-1 overflow-y-auto p-6 flex flex-col custom-scrollbar relative z-10">
            <p className="text-sm text-[var(--text-secondary)] mb-6">
              Write a line of dialogue to see if it matches {character.name}'s established motivation, archetype, and previous lines.
            </p>

            <div className="relative mb-6">
              <textarea
                className="w-full bg-[var(--color-bg)] border border-[var(--color-surface-border)] rounded-xl p-4 pr-12 text-[var(--text-primary)] min-h-[120px] focus:border-[var(--color-accent)] outline-none resize-none font-script text-lg"
                placeholder={`"You talkin' to me?"`}
                value={voiceTestInput}
                onChange={e => setVoiceTestInput(e.target.value)}
              />
              <Button 
                variant="accent" 
                size="icon" 
                className="absolute bottom-3 right-3 rounded-md"
                disabled={!voiceTestInput.trim()}
                loading={isCheckingVoice}
                onClick={handleVoiceCheck}
              >
                <PlayCircle size={18} />
              </Button>
            </div>

            {voiceResponse && (() => {
              const analysis = voiceResponse.analysis || voiceResponse
              // Backend returns 0-1 float, normalize to 0-100
              const rawScore = analysis.consistency_score ?? 0
              const score = rawScore <= 1 ? Math.round(rawScore * 100) : Math.round(rawScore)
              const isInChar = score >= 50
              const summary = analysis.summary || voiceResponse.feedback || ''
              const flagged = analysis.flagged_lines || []
              const alternatives = analysis.alternative_suggestions
                ? Object.values(analysis.alternative_suggestions).flat()
                : []
              const pacingNote = analysis.pacing_note || ''

              return (
                <motion.div {...FADE_UP} className="flex-1 rounded-xl bg-[var(--color-bg)] border border-[var(--color-surface-border)] p-5 space-y-4">
                  <div className="flex items-center justify-between">
                    <h4 className="uppercase text-[10px] tracking-wider text-[var(--text-secondary)] font-semibold">Analysis Result</h4>
                    <div className={cn(
                      "px-2.5 py-1 rounded-full text-xs font-bold shadow-sm whitespace-nowrap",
                      isInChar ? "bg-[var(--color-success)] text-white" : "bg-[var(--color-warning)] text-white"
                    )}>
                      {isInChar ? `In Character (${score}/100)` : `Off Voice (${score}/100)`}
                    </div>
                  </div>

                  <p className="text-sm text-[var(--text-primary)] leading-relaxed">{summary}</p>

                  {flagged.length > 0 && (
                    <div>
                      <h5 className="text-[10px] uppercase tracking-wider text-[var(--color-warning)] font-semibold mb-2">Flagged Lines</h5>
                      {flagged.map((f, i) => (
                        <div key={i} className="mb-2 p-3 rounded-lg bg-[var(--color-surface)] border border-[var(--color-surface-border)]">
                          <p className="text-sm font-mono text-[var(--text-muted)] mb-1">"{f.original}"</p>
                          <p className="text-xs text-[var(--color-warning)]">{f.issue}</p>
                        </div>
                      ))}
                    </div>
                  )}

                  {alternatives.length > 0 && (
                    <div>
                      <h5 className="text-[10px] uppercase tracking-wider text-[var(--color-accent)] font-semibold mb-2">Suggested Rewrites</h5>
                      <div className="space-y-2">
                        {alternatives.slice(0, 3).map((alt, i) => (
                          <div key={i} className="p-3 rounded-lg bg-[var(--color-surface-raised)] border border-[var(--color-surface-border)] font-script text-sm text-[var(--text-primary)] italic cursor-pointer hover:border-[var(--color-accent)] transition-colors"
                            onClick={() => setVoiceTestInput(alt)}
                          >
                            "{alt}"
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {pacingNote && (
                    <p className="text-xs text-[var(--text-secondary)] border-t border-[var(--color-surface-border)] pt-3 italic">{pacingNote}</p>
                  )}
                </motion.div>
              )
            })()}
          </div>
        </div>
      </div>

      <ConfirmDialog 
        isOpen={isDeleteOpen}
        onCancel={() => setIsDeleteOpen(false)}
        onConfirm={handleDelete}
        title="Delete Character"
        message={`Are you sure you want to delete ${character.name}? This removes them from the cast, but does not alter scene content.`}
        confirmLabel="Delete"
        isDestructive={true}
        isLoading={isDeleting}
      />
    </motion.div>
  )
}

// Temporary icon to avoid undefined component
function BookOpen({ size, className }) {
  return (
    <svg 
      xmlns="http://www.w3.org/2000/svg" 
      width={size} height={size} 
      viewBox="0 0 24 24" 
      fill="none" 
      stroke="currentColor" 
      strokeWidth="2" 
      strokeLinecap="round" 
      strokeLinejoin="round" 
      className={className}
    >
      <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path>
      <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path>
    </svg>
  )
}

export default CharacterProfilePage
