// ============================================================
// src/pages/Studio/StudioPage.jsx
// Main user dashboard: Grid of screenplays + Creation modal (for Screenwriters only).
// ============================================================
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus, Clapperboard, Filter, TrendingUp, BookOpen, Clock } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useApi } from '@/hooks/useApi'
import { useTheme } from '@/hooks/useTheme'
import { fetchScreenplays, createScreenplay } from '@/services/endpoints'
import { STAGGER_CONTAINER, STAGGER_ITEM, CARD_HOVER } from '@/utils/motion'
import { formatScore, getScreenplayStatusInfo, formatPercent } from '@/utils/formatters'
import { GENRES, ACT_STRUCTURES } from '@/utils/constants'
import Button from '@/components/ui/Button'
import Badge from '@/components/ui/Badge'
import Modal from '@/components/ui/Modal'
import Input from '@/components/ui/Input'
import Skeleton, { SkeletonCard } from '@/components/ui/Skeleton'
import EmptyState from '@/components/ui/EmptyState'
import toast from 'react-hot-toast'
import cn from 'clsx'

export function StudioPage() {
  const { user, isScreenwriter } = useAuth()
  const { data: screenplays, loading, refetch } = useApi(fetchScreenplays, [])
  
  const [filter, setFilter] = useState('all') // all, active, completed
  const [search, setSearch] = useState('')
  const [isNewModalOpen, setIsNewModalOpen] = useState(false)

  // Normalize: backend StandardPagination returns {results: [...]} or plain array
  const screenplayList = Array.isArray(screenplays) ? screenplays : (screenplays?.results || [])

  // Filtering
  const filtered = screenplayList.filter(s => {
    if (search && !s.title.toLowerCase().includes(search.toLowerCase())) return false
    if (filter === 'active' && s.status === 'locked') return false
    if (filter === 'completed' && s.status !== 'locked') return false
    return true
  })

  // Global KPIs stats calculation
  const totalProjects = screenplayList.length || 0
  const totalPages = screenplayList.reduce((sum, s) => sum + (s.current_page_count || 0), 0) || 0
  const activeCount = screenplayList.filter(s => s.status !== 'locked').length || 0

  return (
    <div className="w-full">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-12">
        <div>
          <h1 className="text-3xl font-semibold mb-2">My Studio</h1>
          <p className="text-[var(--text-secondary)] font-medium">Welcome back, {user?.first_name}. You have {activeCount} active projects.</p>
        </div>
        
        <div className="flex items-center gap-4">
          <div className="bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-lg p-1 flex">
            {['all', 'active', 'completed'].map(f => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={cn(
                  "px-4 py-1.5 rounded-md text-sm font-medium transition-all",
                  filter === f
                    ? "bg-[var(--color-surface-raised)] text-[var(--text-primary)] shadow-sm"
                    : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                )}
              >
                {f.charAt(0).toUpperCase() + f.slice(1)}
              </button>
            ))}
          </div>
          
          {isScreenwriter && (
            <Button icon={Plus} variant="primary" onClick={() => setIsNewModalOpen(true)}>
              New Screenplay
            </Button>
          )}
        </div>
      </div>

      {/* KPI DASHBOARD */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
        <div className="card p-5 flex items-center gap-4 group hover:border-[var(--color-secondary)]">
          <div className="w-12 h-12 rounded-full bg-[var(--color-surface-raised)] border border-[var(--color-surface-border)] flex items-center justify-center text-[var(--color-primary)] group-hover:scale-110 transition-transform">
            <Clapperboard size={20} />
          </div>
          <div>
            <p className="text-sm text-[var(--text-secondary)] font-medium">Total Projects</p>
            <div className="text-2xl font-bold">{loading ? <Skeleton className="h-8 w-12 mt-1" /> : totalProjects}</div>
          </div>
        </div>
        <div className="card p-5 flex items-center gap-4 group hover:border-[var(--color-accent-30)]">
          <div className="w-12 h-12 rounded-full bg-[var(--color-accent-10)] border border-[var(--color-accent-20)] flex items-center justify-center text-[var(--color-accent)] group-hover:scale-110 transition-transform">
            <BookOpen size={20} />
          </div>
          <div>
            <p className="text-sm text-[var(--text-secondary)] font-medium">Pages Written</p>
            <div className="text-2xl font-bold">{loading ? <Skeleton className="h-8 w-16 mt-1" /> : totalPages}</div>
          </div>
        </div>
        <div className="card p-5 flex items-center gap-4 group hover:border-[var(--color-primary-20)]">
          <div className="w-12 h-12 rounded-full bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400 group-hover:scale-110 transition-transform">
            <TrendingUp size={20} />
          </div>
          <div>
            <p className="text-sm text-[var(--text-secondary)] font-medium">In Development</p>
            <div className="text-2xl font-bold">{loading ? <Skeleton className="h-8 w-12 mt-1" /> : activeCount}</div>
          </div>
        </div>
      </div>

      {/* CONTENT GRID */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState 
          icon={Clapperboard}
          title="No screenplays found"
          description={filter === 'all' ? "Start writing your next masterpiece." : "No projects match this filter."}
          action={
            isScreenwriter ? (
              <Button variant="primary" icon={Plus} onClick={() => setIsNewModalOpen(true)}>
                New Screenplay
              </Button>
            ) : null
          }
        />
      ) : (
        <motion.div 
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 py-4 gap-6 perspective-card"
          variants={STAGGER_CONTAINER}
          initial="initial"
          animate="animate"
        >
          {filtered.map(screenplay => (
            <motion.div key={screenplay.id} variants={STAGGER_ITEM} className="perspective-card-inner">
              <Link to={`/screenplays/${screenplay.id}`}>
                <motion.div {...CARD_HOVER} className="card h-full p-6 flex flex-col group relative overflow-hidden border border-[var(--color-surface-border)]">
                  {/* Subtle gradient overlay on hover */}
                  <div className="absolute inset-0 bg-gradient-to-br from-transparent to-[var(--color-surface-raised)] opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                  
                  <div className="relative z-10 flex justify-between items-start mb-4">
                    <Badge variantClass={getScreenplayStatusInfo(screenplay.status).badgeClass}>
                      {getScreenplayStatusInfo(screenplay.status).label}
                    </Badge>
                    <div className="flex gap-1 items-center">
                      <span className="text-xs font-semibold text-[var(--color-accent)] bg-[var(--color-accent-10)] px-2 py-0.5 rounded-md">
                        {formatScore(screenplay.ai_metadata?.story_logic?.story_health_score || 0)} Health
                      </span>
                    </div>
                  </div>
                  
                  <div className="relative z-10 flex-1">
                    <h3 className="text-lg font-bold text-[var(--text-primary)] mb-2 group-hover:text-white transition-colors">
                      {screenplay.title}
                    </h3>
                    <p className="text-sm text-[var(--text-secondary)] line-clamp-3 mb-6 leading-relaxed">
                      {screenplay.logline || 'Expand your screenplay concept in the studio.'}
                    </p>
                  </div>
                  
                  <div className="relative z-10 mt-auto pt-4 border-t border-[var(--color-surface-border)] flex items-center justify-between">
                    <div className="flex items-center gap-2 text-xs text-[var(--text-muted)] font-medium">
                      <Clock size={14} />
                      {screenplay.genre || 'Unspecified genre'}
                    </div>
                    
                    <div className="flex items-center gap-3">
                      <div className="h-1.5 w-16 bg-[var(--color-bg)] rounded-full overflow-hidden border border-[var(--color-surface-border)]">
                        <div 
                          className="h-full bg-[var(--color-primary)] rounded-full"
                          style={{ width: `${screenplay.completion_percentage || 0}%` }}
                        />
                      </div>
                      <span className="text-[10px] font-mono text-[var(--text-secondary)]">
                        {formatPercent(screenplay.completion_percentage || 0)}
                      </span>
                    </div>
                  </div>
                  
                </motion.div>
              </Link>
            </motion.div>
          ))}
        </motion.div>
      )}

      {/* CREATE MODAL */}
      <CreateScreenplayModal 
        isOpen={isNewModalOpen} 
        onClose={() => setIsNewModalOpen(false)} 
        onSuccess={refetch}
      />
    </div>
  )
}

function CreateScreenplayModal({ isOpen, onClose, onSuccess }) {
  const [loading, setLoading] = useState(false)
  const [formData, setFormData] = useState({
    title: '',
    logline: '',
    genre: 'drama',
    act_structure: 'three_act',
    target_pages: 90
  })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await createScreenplay({
        ...formData,
        target_pages: parseInt(formData.target_pages, 10)
      })
      toast.success('Project created successfully')
      onSuccess?.()
      onClose()
    } catch (err) {
      toast.error(err.response?.data?.message || 'Failed to create project')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="New Screenplay" maxWidth="max-w-md">
      <form onSubmit={handleSubmit} className="space-y-5">
        <Input
          label="Title"
          required
          autoFocus
          value={formData.title}
          onChange={e => setFormData({ ...formData, title: e.target.value })}
        />
        
        <div className="relative">
          <label className="absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold">
            Logline
          </label>
          <textarea
            required
            className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl p-4 text-[var(--text-primary)] min-h-[100px] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none resize-none transition-colors"
            value={formData.logline}
            onChange={e => setFormData({ ...formData, logline: e.target.value })}
            placeholder="A brief summary of your story..."
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div className="relative">
            <label className="absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold">
              Genre
            </label>
            <select
              className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl px-4 h-[52px] text-[var(--text-primary)] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none appearance-none cursor-pointer"
              value={formData.genre}
              onChange={e => setFormData({ ...formData, genre: e.target.value })}
            >
              {GENRES.map(g => <option key={g.value} value={g.value} className="bg-[#131825]">{g.label}</option>)}
            </select>
          </div>
          <div className="relative">
            <label className="absolute -top-2 left-3 bg-[#131825] px-1 text-[10px] tracking-wider uppercase text-[var(--text-secondary)] z-10 font-semibold">
              Act Structure
            </label>
            <select
              className="w-full bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-xl px-4 h-[52px] text-[var(--text-primary)] focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] outline-none appearance-none cursor-pointer"
              value={formData.act_structure}
              onChange={e => setFormData({ ...formData, act_structure: e.target.value })}
            >
              {ACT_STRUCTURES.map(a => <option key={a.value} value={a.value} className="bg-[#131825]">{a.label}</option>)}
            </select>
          </div>
        </div>

        <div>
          <Input
            label="Target Pages"
            type="number"
            min="1"
            value={formData.target_pages}
            onChange={e => setFormData({ ...formData, target_pages: e.target.value })}
          />
        </div>

        <div className="pt-2 flex gap-3">
          <Button variant="ghost" onClick={onClose} className="w-full">Cancel</Button>
          <Button type="submit" variant="primary" loading={loading} className="w-full">Create Project</Button>
        </div>
      </form>
    </Modal>
  )
}

export default StudioPage
