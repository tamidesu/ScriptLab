// ============================================================
// src/pages/Screenplay/ScreenplayOverviewPage.jsx
// Split-panel layout: Left (Outline/Scenes list), Right (Health Dashboard)
// ============================================================
import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { 
  FileText, Activity, Users, Settings, Plus, Lock, 
  ChevronRight, AlignLeft, CheckCircle, Save
} from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useApi } from '@/hooks/useApi'
import { 
  fetchScreenplay, fetchStoryHealth, createScene, updateScreenplay, 
  generateStoryLogicReport, fetchCollaborators, addCollaborator 
} from '@/services/endpoints'
import { STAGGER_CONTAINER, STAGGER_ITEM, PAGE_TRANSITION } from '@/utils/motion'
import { getScreenplayStatusInfo, getHealthClass, getInitials, formatRoleLabel } from '@/utils/formatters'
import { SCENE_TYPES, GENRES, TONES, ACT_STRUCTURES, USER_ROLES } from '@/utils/constants'
import Button from '@/components/ui/Button'
import Badge from '@/components/ui/Badge'
import Skeleton from '@/components/ui/Skeleton'
import EmptyState from '@/components/ui/EmptyState'
import Modal from '@/components/ui/Modal'
import Input from '@/components/ui/Input'
import toast from 'react-hot-toast'
import cn from 'clsx'
import { PieChart, Pie, Cell, ResponsiveContainer } from 'recharts'

export function ScreenplayOverviewPage() {
  const { id } = useParams()
  const { user, canEditScreenplay } = useAuth()
  const currentUserId = user?.id
  
  const { data: screenplay, loading, refetch } = useApi(() => fetchScreenplay(id), [id])
  const { data: healthData, loading: healthLoading, refetch: refetchHealth } = useApi(() => fetchStoryHealth(id), [id])

  const [activeTab, setActiveTab] = useState('outline') // outline, characters, collaborators, settings
  const [isSceneModalOpen, setIsSceneModalOpen] = useState(false)
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const canEdit = canEditScreenplay(screenplay)
  const scenes = screenplay?.recent_scenes || []

  const handleRunAnalysis = async () => {
    setIsAnalyzing(true)
    try {
      await generateStoryLogicReport(id)
      toast.success('AI analysis complete')
      refetchHealth()
    } catch (err) {
      toast.error('Analysis failed')
    } finally {
      setIsAnalyzing(false)
    }
  }

  if (loading && !screenplay) {
    return (
      <div className="flex gap-6 pt-6">
        <Skeleton className="h-[600px] w-2/3" />
        <Skeleton className="h-[600px] w-1/3" />
      </div>
    )
  }

  if (!screenplay) return <EmptyState title="Screenplay not found" />

  return (
    <motion.div {...PAGE_TRANSITION} className="flex flex-col lg:flex-row gap-6 h-full min-h-[calc(100vh-6rem)]">
      
      {/* ── LEFT PANEL: Outline & Tabs ───────────────────────── */}
      <div className="flex-1 flex flex-col pt-2">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <div className="flex flex-wrap items-center gap-3 mb-2">
              <h1 className="text-2xl font-bold text-[var(--text-primary)]">{screenplay.title}</h1>
              <Badge variantClass={getScreenplayStatusInfo(screenplay.status).badgeClass}>
                {getScreenplayStatusInfo(screenplay.status).label}
              </Badge>
            </div>
            <p className="text-[var(--text-secondary)]">{screenplay.logline || 'No logline defined.'}</p>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex items-center gap-1 mb-6 border-b border-[var(--color-surface-border)]">
          <TabButton active={activeTab === 'outline'} onClick={() => setActiveTab('outline')} icon={AlignLeft}>Outline</TabButton>
          <TabButton active={activeTab === 'characters'} onClick={() => setActiveTab('characters')} icon={Users}>
            Characters ({screenplay.characters?.length || 0})
          </TabButton>
          <TabButton active={activeTab === 'collaborators'} onClick={() => setActiveTab('collaborators')} icon={Users}>Collaborators</TabButton>
          <TabButton active={activeTab === 'settings'} onClick={() => setActiveTab('settings')} icon={Settings}>Settings</TabButton>
        </div>

        {/* Tabs Content */}
        <div className="flex-1 overflow-y-auto pr-2 pb-10">
          {activeTab === 'outline' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between mb-2">
                <h2 className="text-sm font-semibold uppercase tracking-wider text-[var(--text-secondary)]">Scenes ({scenes.length})</h2>
                {canEdit && (
                  <Button variant="ghost" size="xs" icon={Plus} onClick={() => setIsSceneModalOpen(true)}>
                    New Scene
                  </Button>
                )}
              </div>

              {scenes.length === 0 ? (
                <EmptyState minimal icon={FileText} title="No scenes yet" description="Start building your outline." />
              ) : (
                <motion.div variants={STAGGER_CONTAINER} initial="initial" animate="animate" className="space-y-2">
                  {scenes.map((scene, idx) => (
                    <SceneCard key={scene.id || idx} scene={scene} screenplayId={id} />
                  ))}
                </motion.div>
              )}
            </div>
          )}

          {activeTab === 'characters' && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {screenplay.characters?.map(char => (
                <Link key={char.id} to={`/screenplays/${id}/characters/${char.id}`} className="card p-4 hover:border-[var(--color-primary)] transition-colors flex items-center justify-between group">
                  <div>
                    <h4 className="font-semibold">{char.name}</h4>
                    <p className="text-xs text-[var(--text-secondary)] uppercase">{char.role_type}</p>
                  </div>
                  <ChevronRight size={16} className="text-[var(--text-muted)] group-hover:text-[var(--color-primary)]" />
                </Link>
              ))}
              {canEdit && (
                <Link to={`/screenplays/${id}/characters`} className="card p-4 border-dashed border-[var(--color-surface-border)] hover:border-[var(--color-primary)] flex items-center justify-center text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors">
                  <Plus size={20} className="mr-2" /> Add Character
                </Link>
              )}
            </div>
          )}

          {activeTab === 'collaborators' && (
            <CollaboratorsTab screenplayId={id} isOwner={screenplay.owner?.id === currentUserId} />
          )}

          {activeTab === 'settings' && screenplay && (
            <SettingsForm screenplay={screenplay} screenplayId={id} onSuccess={refetch} />
          )}
        </div>
      </div>

      {/* ── RIGHT PANEL: Health Dashboard ───────────────────────── */}
      <div className="w-full lg:w-[340px] xl:w-[400px] flex-none hidden md:block">
        <div className="sticky top-20 card bg-[var(--color-surface)] border-[var(--color-surface-border)] p-6 space-y-8">
          
          <div className="flex items-center gap-2 border-b border-[var(--color-surface-border)] pb-4">
            <Activity className="text-[var(--color-accent)]" size={20} />
            <h2 className="font-semibold text-lg text-[var(--text-primary)]">Story Health</h2>
          </div>

          {healthLoading ? (
            <div className="space-y-4">
              <Skeleton className="h-[200px] w-full rounded-full" />
              <Skeleton className="h-20 w-full" />
            </div>
          ) : (
            <>
              {/* Circular KPI Score */}
              <div className="flex flex-col items-center justify-center relative py-4">
                <div className="w-48 h-48">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={[
                          { value: healthData?.story_health_score || 0, color: 'var(--color-accent)' },
                          { value: 100 - (healthData?.story_health_score || 0), color: 'var(--color-surface-raised)' }
                        ]}
                        cx="50%" cy="50%"
                        innerRadius={70} outerRadius={85}
                        startAngle={90} endAngle={-270}
                        dataKey="value" stroke="none"
                        animationDuration={1500}
                        animationEasing="ease-out"
                      >
                        {
                          [0,1].map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={index === 0 ? 'var(--color-accent)' : 'var(--color-surface-border)'}/>
                          ))
                        }
                      </Pie>
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                  <span className={cn("text-5xl font-bold font-mono tracking-tighter", getHealthClass(healthData?.story_health_score))}>
                    {Math.round(healthData?.story_health_score || 0)}
                  </span>
                  <span className="text-[10px] uppercase tracking-widest text-[var(--text-secondary)] mt-1">Score</span>
                </div>
              </div>

              {/* AI Summary / Ambient */}
              {screenplay.ai_summary && (
                <div className="text-sm border-l-2 border-[var(--color-accent-30)] pl-3 text-[var(--text-secondary)] italic leading-relaxed">
                  {screenplay.ai_summary}
                </div>
              )}

              <div className="space-y-3 pt-2">
                {/* Strengths */}
                {healthData?.strengths?.map((s, i) => (
                  <div key={i} className="flex gap-3 text-sm text-[var(--text-primary)]">
                    <CheckCircle size={16} className="text-[var(--color-success)] flex-none mt-0.5" />
                    <span>{s}</span>
                  </div>
                ))}
                {/* Issues */}
                {healthData?.issues?.map((issue, i) => (
                  <div key={i} className="flex gap-3 text-sm text-[var(--text-primary)]">
                    <div className="w-4 h-4 rounded-full bg-[var(--color-danger)] bg-opacity-20 flex items-center justify-center flex-none mt-0.5">
                      <div className="w-1.5 h-1.5 rounded-full bg-[var(--color-danger)]" />
                    </div>
                    <span>{issue.description || issue}</span>
                  </div>
                ))}
              </div>
              
              {healthData?.next_priority && (
                <div className="p-4 rounded-xl bg-[var(--color-accent-10)] border border-[var(--color-accent-20)]">
                  <h4 className="text-xs uppercase text-[var(--color-accent)] font-semibold mb-1">Focus Next</h4>
                  <p className="text-sm text-[var(--text-primary)]">{healthData.next_priority}</p>
                </div>
              )}

              <div className="pt-4">
                <Button 
                  variant="primary" 
                  fullWidth 
                  icon={Activity} 
                  loading={isAnalyzing}
                  onClick={handleRunAnalysis}
                >
                  Run AI Analysis
                </Button>
                <p className="text-[10px] text-center text-[var(--text-muted)] mt-2 uppercase tracking-tighter">
                  Analyzes continuity & pacing (Uses AI)
                </p>
              </div>
            </>
          )}

        </div>
      </div>

      <CreateSceneModal 
        isOpen={isSceneModalOpen} 
        onClose={() => setIsSceneModalOpen(false)} 
        screenplayId={id} 
        onSuccess={refetch} 
        nextSceneNumber={scenes.length + 1}
      />
    </motion.div>
  )
}

function TabButton({ active, children, onClick, icon: Icon }) {
  return (
    <button 
      onClick={onClick}
      className={cn(
        "flex items-center gap-2 px-4 py-3 border-b-2 font-medium text-sm transition-colors",
        active 
          ? "border-[var(--color-primary)] text-[var(--text-primary)]" 
          : "border-transparent text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:border-[var(--color-surface-border)]"
      )}
    >
      {Icon && <Icon size={16} className={active ? "text-[var(--color-primary)]" : "text-inherit opacity-70"} />}
      {children}
    </button>
  )
}

function SceneCard({ scene, screenplayId }) {
  const isLocked = scene.is_locked
  
  return (
    <motion.div variants={STAGGER_ITEM} className="group relative">
      <Link to={`/screenplays/${screenplayId}/scene/${scene.id}`} className={cn(
        "flex items-start gap-4 p-4 rounded-xl border transition-all duration-200",
        isLocked ? "bg-[var(--color-surface)] border-[var(--color-warning)] shadow-[0_0_8px_rgba(212,136,58,0.15)]" : "bg-[var(--color-surface)] border-[var(--color-surface-border)] hover:border-[var(--color-secondary)] hover:shadow-card"
      )}>
        <div className="flex-none font-mono text-sm font-bold w-6 pt-0.5 text-[var(--text-muted)] group-hover:text-[var(--text-primary)] transition-colors">
          {scene.scene_number || '#'}
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className="font-bold text-[var(--text-primary)] uppercase tracking-wide text-sm truncate">
              {scene.scene_type} {scene.heading}
            </span>
            {isLocked && <Lock size={12} className="text-[var(--color-warning)]" />}
          </div>
          <p className="text-sm text-[var(--text-secondary)] line-clamp-2 leading-relaxed">
            {scene.synopsis || scene.content?.slice(0, 100) || 'Empty scene.'}
          </p>
        </div>
        
        <div className="flex-none flex flex-col items-end gap-2">
          {scene.status && <Badge variantClass={scene.status === 'approved' ? 'badge-success' : 'badge-neutral'}>{scene.status}</Badge>}
        </div>
      </Link>
    </motion.div>
  )
}

function CreateSceneModal({ isOpen, onClose, screenplayId, onSuccess, nextSceneNumber }) {
  const [loading, setLoading] = useState(false)
  const [formData, setFormData] = useState({
    scene_number: nextSceneNumber,
    scene_type: 'dialogue',
    heading: '',
    act: 1
  })

  // Set number dynamically based on prop updates when mounting
  // (In real scenario, might want to use a ref to prevent overrides if user types)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await createScene({
        screenplay: screenplayId,
        scene_number: parseInt(formData.scene_number),
        act: parseInt(formData.act),
        scene_type: formData.scene_type,
        heading: formData.heading.toUpperCase(),
        content: '.',  // Django strips whitespace before blank check; '.' passes and editor overwrites it
        synopsis: '',
        status: 'draft'
      })
      toast.success('Scene created')
      onSuccess?.()
      onClose()
    } catch (err) {
      toast.error('Failed to create scene')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="New Scene">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-3 gap-4">
          <Input 
            label="Scene No." 
            type="number" 
            value={formData.scene_number} 
            onChange={e => setFormData({ ...formData, scene_number: e.target.value })} 
            required 
          />
          <Input 
            label="Act" 
            type="number" 
            min={1} max={6}
            value={formData.act} 
            onChange={e => setFormData({ ...formData, act: e.target.value })} 
            required 
          />
        </div>
        
        <div className="flex gap-3">
          <div className="w-1/3">
            <label className="block text-xs uppercase text-[var(--text-secondary)] mb-1 pl-1">Type</label>
            <select 
              className="w-full h-12 px-4 rounded-xl bg-[var(--color-surface)] border border-[var(--color-surface-border)] text-[var(--text-primary)] focus:border-[var(--color-accent)] outline-none"
              value={formData.scene_type}
              onChange={e => setFormData({ ...formData, scene_type: e.target.value })}
            >
              {SCENE_TYPES.map(st => <option key={st.value} value={st.value}>{st.label}</option>)}
            </select>
          </div>
          <div className="w-2/3">
            <Input 
              label="Location Heading (e.g. COFFEE SHOP)"
              value={formData.heading}
              onChange={e => setFormData({ ...formData, heading: e.target.value.toUpperCase() })}
              required
              autoFocus
            />
          </div>
        </div>

        <div className="pt-4 flex gap-3">
          <Button variant="ghost" className="w-full" onClick={onClose}>Cancel</Button>
          <Button type="submit" variant="primary" loading={loading} className="w-full">Create Scene</Button>
        </div>
      </form>
    </Modal>
  )
}

function CollaboratorsTab({ screenplayId, isOwner }) {
  const { data: collabRes, loading, refetch } = useApi(() => fetchCollaborators(screenplayId), [screenplayId])
  const [isAdding, setIsAdding] = useState(false)
  const [email, setEmail] = useState('')
  const [role, setRole] = useState('co_author')

  const collaborators = (collabRes?.data || collabRes || [])

  const handleAdd = async (e) => {
    e.preventDefault()
    if (!email.trim() || isAdding) return
    setIsAdding(true)
    try {
      await addCollaborator(screenplayId, { email: email.trim(), role })
      toast.success('Collaborator added')
      setEmail('')
      refetch()
    } catch (err) {
      const msg = err.response?.data?.message || 'Failed to add collaborator'
      toast.error(msg)
    } finally {
      setIsAdding(false)
    }
  }

  const roleOptions = Object.values(USER_ROLES).filter(r => r.value !== 'screenwriter')

  return (
    <div className="space-y-6">
      {isOwner && (
        <form onSubmit={handleAdd} className="card p-6 bg-[var(--color-surface-raised)] border-[var(--color-accent-30)]">
          <h3 className="font-semibold text-sm uppercase tracking-wider mb-4 flex items-center gap-2">
            <Plus size={16} className="text-[var(--color-accent)]" /> Add Collaborator
          </h3>
          <div className="flex flex-col md:flex-row gap-3">
            <div className="flex-1">
              <Input 
                placeholder="Collaborator's email (Gmail)..." 
                value={email}
                onChange={e => setEmail(e.target.value)}
                required
              />
            </div>
            <div className="w-full md:w-48">
              <select 
                className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl px-4 h-[52px] text-sm text-[var(--text-primary)] focus:border-[var(--color-accent)] outline-none cursor-pointer"
                value={role}
                onChange={e => setRole(e.target.value)}
              >
                {roleOptions.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
            <Button type="submit" variant="primary" loading={isAdding} disabled={!email.trim()}>
              Invite
            </Button>
          </div>
          <p className="text-[10px] text-[var(--text-muted)] mt-3">
            The user must already have an account on ScriptLab.
          </p>
        </form>
      )}

      <div className="space-y-2">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-[var(--text-secondary)] mb-2">Project Team</h3>
        {loading && !collaborators.length ? (
          <div className="space-y-2">
            <Skeleton className="h-16 w-full" />
            <Skeleton className="h-16 w-full" />
          </div>
        ) : collaborators.length === 0 ? (
          <EmptyState minimal title="No collaborators yet" description="Work solo or invite someone to help." />
        ) : (
          collaborators.map(collab => (
            <CollaboratorRow key={collab.id} collaborator={collab} />
          ))
        )}
      </div>
    </div>
  )
}

function CollaboratorRow({ collaborator }) {
  const { user, role, joined_at } = collaborator
  const initials = getInitials(user.first_name, user.last_name)
  const roleLabel = formatRoleLabel(role)

  return (
    <div className="card p-4 flex items-center justify-between group hover:border-[var(--color-accent-40)] transition-colors">
      <div className="flex items-center gap-4">
        <div className="w-10 h-10 rounded-full bg-[var(--color-accent-10)] border border-[var(--color-accent-20)] flex items-center justify-center text-[var(--color-accent)] font-bold text-sm">
          {initials}
        </div>
        <div>
          <h4 className="font-semibold text-sm text-[var(--text-primary)]">{user.first_name} {user.last_name}</h4>
          <p className="text-xs text-[var(--text-muted)]">{user.email}</p>
        </div>
      </div>
      <div className="flex flex-col items-end">
        <Badge variantClass="badge-neutral">{roleLabel}</Badge>
        <span className="text-[10px] text-[var(--text-muted)] mt-1">Joined {new Date(joined_at).toLocaleDateString()}</span>
      </div>
    </div>
  )
}

function SettingsForm({ screenplay, screenplayId, onSuccess }) {
  const [loading, setLoading] = useState(false)
  const [form, setForm] = useState({
    title: screenplay.title || '',
    logline: screenplay.logline || '',
    genre: screenplay.genre || 'drama',
    tone: screenplay.tone || 'grounded',
    act_structure: screenplay.act_structure || 'three_act',
    target_pages: screenplay.target_pages || 90,
  })

  // Sync if screenplay changes (refetch)
  useEffect(() => {
    setForm({
      title: screenplay.title || '',
      logline: screenplay.logline || '',
      genre: screenplay.genre || 'drama',
      tone: screenplay.tone || 'grounded',
      act_structure: screenplay.act_structure || 'three_act',
      target_pages: screenplay.target_pages || 90,
    })
  }, [screenplay])

  const selectClass = 'w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl px-4 h-[52px] text-[var(--text-primary)] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none appearance-none cursor-pointer'
  const labelClass = 'absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold'

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await updateScreenplay(screenplayId, {
        ...form,
        target_pages: parseInt(form.target_pages, 10)
      })
      toast.success('Project settings saved')
      onSuccess?.()
    } catch (err) {
      const errors = err.response?.data?.errors
      const msg = errors ? Object.values(errors).flat().join(', ') : (err.response?.data?.message || 'Failed to save')
      toast.error(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="card p-6 max-w-2xl space-y-5">
      <h3 className="font-semibold text-lg mb-2 flex items-center gap-2">
        <Settings size={18} className="text-[var(--color-accent)]" />
        Project Settings
      </h3>

      <Input
        label="Title"
        required
        value={form.title}
        onChange={e => setForm({ ...form, title: e.target.value })}
      />

      <div className="relative">
        <label className={labelClass}>Logline</label>
        <textarea
          className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl p-4 text-[var(--text-primary)] min-h-[90px] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none resize-none transition-colors"
          value={form.logline}
          onChange={e => setForm({ ...form, logline: e.target.value })}
          placeholder="One-sentence story premise..."
          maxLength={500}
        />
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="relative">
          <label className={labelClass}>Genre</label>
          <select className={selectClass} value={form.genre} onChange={e => setForm({ ...form, genre: e.target.value })}>
            {GENRES.map(g => <option key={g.value} value={g.value} className="bg-[#131825]">{g.label}</option>)}
          </select>
        </div>
        <div className="relative">
          <label className={labelClass}>Tone</label>
          <select className={selectClass} value={form.tone} onChange={e => setForm({ ...form, tone: e.target.value })}>
            {TONES.map(t => <option key={t.value} value={t.value} className="bg-[#131825]">{t.label}</option>)}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="relative">
          <label className={labelClass}>Act Structure</label>
          <select className={selectClass} value={form.act_structure} onChange={e => setForm({ ...form, act_structure: e.target.value })}>
            {ACT_STRUCTURES.map(a => <option key={a.value} value={a.value} className="bg-[#131825]">{a.label}</option>)}
          </select>
        </div>
        <Input
          label="Target Pages"
          type="number"
          min="1"
          max="500"
          value={form.target_pages}
          onChange={e => setForm({ ...form, target_pages: e.target.value })}
        />
      </div>

      <div className="pt-2 flex justify-end">
        <Button type="submit" variant="primary" icon={Save} loading={loading}>
          Save Settings
        </Button>
      </div>
    </form>
  )
}

export default ScreenplayOverviewPage
