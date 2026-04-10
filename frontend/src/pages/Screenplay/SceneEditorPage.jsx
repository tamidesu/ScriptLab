// ============================================================
// src/pages/Screenplay/SceneEditorPage.jsx
// Full-screen focused editor. Courier Prime font.
// Left: Text Area. Right: AI ToolsPanel & Chat.
// ============================================================
import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { ArrowLeft, Save, Lock, Unlock, PlayCircle, SplitSquareVertical, MessageSquareIcon, Sparkles } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useApi } from '@/hooks/useApi'
import { fetchScene, updateScene, fetchScreenplay, createChatSession, sendChatMessage } from '@/services/endpoints'
import useDebounce from '@/hooks/useDebounce'
import ReactMarkdown from 'react-markdown'
import Button from '@/components/ui/Button'
import Badge from '@/components/ui/Badge'
import Skeleton from '@/components/ui/Skeleton'
import toast from 'react-hot-toast'
import cn from 'clsx'

export function SceneEditorPage() {
  const { id, scene_id } = useParams()
  const navigate = useNavigate()
  
  const { data: screenplay } = useApi(() => fetchScreenplay(id), [id])
  const { data: scene, loading, refetch } = useApi(() => fetchScene(scene_id), [scene_id])
  
  const { canEditScreenplay } = useAuth()
  const canEdit = canEditScreenplay(screenplay)

  const [content, setContent] = useState('')
  const [isAiPanelOpen, setIsAiPanelOpen] = useState(true)
  const [isSaving, setIsSaving] = useState(false)
  const isInitialMount = useRef(true)

  // Scene copilot chat state
  const [chatMessages, setChatMessages] = useState([])
  const [chatInput, setChatInput] = useState('')
  const [isChatLoading, setIsChatLoading] = useState(false)
  const [chatSessionId, setChatSessionId] = useState(null)
  const chatEndRef = useRef(null)

  // Sync initial content
  useEffect(() => {
    if (scene && isInitialMount.current) {
      setContent(scene.content || '')
      isInitialMount.current = false
    }
  }, [scene])

  const debouncedContent = useDebounce(content, 2000)

  // Auto-save
  useEffect(() => {
    if (!isInitialMount.current && canEdit && !scene?.is_locked) {
      saveScene(debouncedContent)
    }
    // eslint-disable-next-deps
  }, [debouncedContent])

  const saveScene = async (newContent) => {
    if (scene?.is_locked || !canEdit) return
    setIsSaving(true)
    try {
      await updateScene(scene_id, { content: newContent })
    } catch {
      toast.error('Auto-save failed')
    } finally {
      setIsSaving(false)
    }
  }

  const handleManualSave = async () => {
    await saveScene(content)
    toast.success('Saved')
    refetch()
  }

  const toggleLock = async () => {
    if (!canEdit) return
    setIsSaving(true)
    try {
      await updateScene(scene_id, { is_locked: !scene.is_locked })
      toast.success(scene.is_locked ? 'Scene unlocked' : 'Scene locked')
      refetch()
    } catch {
      toast.error('Failed to change lock status')
    } finally {
      setIsSaving(false)
    }
  }

  const handleChatSend = async () => {
    const msg = chatInput.trim()
    if (!msg || isChatLoading) return
    setChatInput('')
    setChatMessages(prev => [...prev, { role: 'user', content: msg }])
    setIsChatLoading(true)
    try {
      let sessionId = chatSessionId
      if (!sessionId) {
        const sessRes = await createChatSession({
          title: `Scene ${scene?.scene_number} Copilot`,
          session_type: 'screenplay_assistant',
          screenplay: parseInt(id)
        })
        sessionId = (sessRes.data?.data || sessRes.data).id
        setChatSessionId(sessionId)
      }
      const res = await sendChatMessage(sessionId, {
        user_message: msg,
        options: { scene_id: parseInt(scene_id) }
      })
      const aiData = res.data?.data || res.data
      setChatMessages(prev => [...prev, { role: 'assistant', content: aiData.content || aiData.response || aiData.message || 'Done.' }])
      setTimeout(() => chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }), 100)
    } catch {
      toast.error('AI response failed')
      setChatMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, something went wrong.' }])
    } finally {
      setIsChatLoading(false)
    }
  }

  if (loading && !scene) return <div className="p-10"><Skeleton className="h-full w-full" /></div>

  if (!scene) return null

  // Forced focus mode. Note: AppShell manages the top bar via location.pathname
  return (
    <div className="flex w-full h-screen bg-[#111111] overflow-hidden text-[#e0e0e0]">
      
      {/* ── LEFT: Editor Area ───────────────────────────────────── */}
      <div className={cn(
        "flex-1 flex flex-col transition-all duration-300 relative",
        isAiPanelOpen ? "mr-[400px]" : "mr-0" // The panel is fixed absolute to avoid layout jumps on resize, or we use flex width. Let's use flex.
      )}>
        {/* Editor Top Bar */}
        <header className="h-14 flex-none border-b border-[#222] bg-[#1a1a1a] flex items-center justify-between px-4 z-10 shadow-sm">
          <div className="flex items-center gap-4">
            <Link to={`/screenplays/${id}`} className="text-gray-400 hover:text-white transition-colors">
              <ArrowLeft size={18} />
            </Link>
            <div className="flex items-center gap-2">
              <span className="font-mono text-[var(--color-accent)] font-bold text-sm">
                SCENE {scene.scene_number}
              </span>
              <span className="font-bold uppercase tracking-widest text-[#cfcfcf] text-sm">
                {scene.scene_type} {scene.heading}
              </span>
            </div>
            {scene.is_locked && (
              <Badge variantClass="badge-warning" className="py-0.5"><Lock size={10} className="mr-1"/> Locked</Badge>
            )}
          </div>
          
          <div className="flex items-center gap-3">
            <span className="text-xs text-gray-500 font-medium">
              {isSaving ? 'Saving...' : 'Saved'}
            </span>
            {canEdit && (
              <div className="flex items-center gap-2">
                <Button variant="ghost" size="xs" onClick={toggleLock} className={scene.is_locked ? "text-yellow-500" : "text-gray-400"}>
                  {scene.is_locked ? <Lock size={14}/> : <Unlock size={14}/>}
                </Button>
                <Button variant="primary" size="xs" onClick={handleManualSave} disabled={scene.is_locked || isSaving}>
                  <Save size={14} />
                </Button>
              </div>
            )}
            <Button variant="outline" size="xs" onClick={() => setIsAiPanelOpen(!isAiPanelOpen)} className={isAiPanelOpen ? "bg-[#333] border-[#444]" : ""}>
              <SplitSquareVertical size={14} />
            </Button>
          </div>
        </header>

        {/* Editor Canvas */}
        <div className="flex-1 overflow-y-auto bg-[#161616] flex justify-center py-10 px-4 custom-scrollbar">
          <textarea
            className="w-full max-w-[800px] h-full min-h-[800px] bg-transparent resize-none outline-none font-script text-lg leading-relaxed text-[#f4f4f5] placeholder:text-[#444]"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            disabled={scene.is_locked || !canEdit}
            placeholder={`Start writing scene ${scene.scene_number}...`}
            spellCheck="false"
          />
        </div>
      </div>

      {/* ── RIGHT: AI Panel ─────────────────────────────────────── */}
      <AnimatePresence>
        {isAiPanelOpen && (
          <motion.div
            initial={{ w: 0, x: 400 }}
            animate={{ w: 400, x: 0 }}
            exit={{ w: 0, x: 400 }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
            className="w-[400px] flex-none border-l border-[#222] bg-[#111] flex flex-col fixed right-0 top-0 bottom-0 z-20 shadow-[-10px_0_30px_rgba(0,0,0,0.5)]"
          >
            <div className="h-14 border-b border-[#222] bg-[#1a1a1a] flex items-center justify-between px-4">
              <h3 className="font-semibold text-sm flex items-center gap-2 text-white">
                <Sparkles size={16} className="text-[var(--color-accent)]" />
                Scene Copilot
              </h3>
              <button onClick={() => setIsAiPanelOpen(false)} className="text-gray-400 hover:text-white">
                <ArrowLeft size={16} className="rotate-180" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 custom-scrollbar flex flex-col gap-6">
              
              {/* Scene Analytics placeholder */}
              <div className="rounded-xl border border-[#333] bg-[#161616] p-4">
                <h4 className="text-xs uppercase tracking-wider text-gray-500 font-semibold mb-3">Health & Pacing</h4>
                <div className="space-y-4">
                  <div className="flex justify-between items-center text-sm">
                    <span className="text-gray-400">Word Count</span>
                    <span className="font-mono">{content.trim().split(/\s+/).filter(Boolean).length}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-gray-400 text-sm w-16">Pacing</span>
                    <div className="flex-1 h-1.5 bg-[#222] rounded-full overflow-hidden">
                      <div className="h-full bg-blue-500 w-[65%]" />
                    </div>
                  </div>
                </div>
              </div>

              {/* Chat Integration */}
              <div className="flex-1 rounded-xl border border-[#333] bg-[#161616] flex flex-col min-h-0">
                <h4 className="text-xs uppercase tracking-wider text-gray-500 font-semibold p-4 pb-3 flex items-center gap-2 border-b border-[#2a2a2a]">
                  <MessageSquareIcon size={14} /> Scene Copilot
                </h4>

                {/* Messages */}
                <div className="flex-1 overflow-y-auto p-4 space-y-3 custom-scrollbar">
                  {chatMessages.length === 0 ? (
                    <p className="text-sm text-gray-500 text-center pt-4">
                      Ask AI to rewrite, analyze, or improve this scene.
                    </p>
                  ) : (
                    chatMessages.map((m, i) => (
                      <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                        <div className={`max-w-[92%] rounded-xl px-3.5 py-2.5 text-sm ${
                          m.role === 'user'
                            ? 'bg-[var(--color-accent)] text-white'
                            : 'bg-[#1a1a1a] text-gray-200 border border-[#2a2a2a] leading-relaxed markdown-content prose-invert'
                        }`}>
                          {m.role === 'user' ? (
                            m.content
                          ) : (
                            <ReactMarkdown>{m.content}</ReactMarkdown>
                          ) || m.content}
                        </div>
                      </div>
                    ))
                  )}
                  {isChatLoading && (
                    <div className="flex justify-start">
                      <div className="bg-[#222] border border-[#333] rounded-xl px-3 py-2 text-sm text-gray-400 animate-pulse">Thinking...</div>
                    </div>
                  )}
                  <div ref={chatEndRef} />
                </div>

                {/* Input */}
                <div className="p-3 border-t border-[#2a2a2a] flex gap-2">
                  <input
                    className="flex-1 bg-[#111] border border-[#333] rounded-lg px-3 py-2 text-sm text-white focus:border-[var(--color-accent)] outline-none"
                    placeholder="Ask Scene Copilot..."
                    value={chatInput}
                    onChange={e => setChatInput(e.target.value)}
                    onKeyDown={e => e.key === 'Enter' && !e.shiftKey && handleChatSend()}
                    disabled={isChatLoading}
                  />
                  <button
                    onClick={handleChatSend}
                    disabled={!chatInput.trim() || isChatLoading}
                    className="w-8 h-8 flex items-center justify-center rounded-lg bg-[var(--color-accent)] text-white disabled:opacity-40 hover:opacity-90 transition-opacity flex-none"
                  >
                    <PlayCircle size={16} />
                  </button>
                </div>
              </div>

            </div>
          </motion.div>
        )}
      </AnimatePresence>

    </div>
  )
}

export default SceneEditorPage
