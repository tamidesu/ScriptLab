// ============================================================
// src/pages/AiChat/AiChatPage.jsx
// Dedicated chat interface. Left: History. Right: Active session.
// Maps rich AI response elements (sources, actions, metadata).
// ============================================================
import { useEffect, useState, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { MessageSquare, Plus, Send, MoreVertical, Trash2 } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useChatSession } from '@/hooks/useChatSession'
import { useActionHandler } from '@/hooks/useActionHandler'
import { fetchChatSessions, deleteChatSession } from '@/services/endpoints'
import { CHAT_MESSAGE, FADE_UP } from '@/utils/motion'
import { formatDate } from '@/utils/formatters'
import Button from '@/components/ui/Button'
import ActionButton from '@/components/ui/ActionButton'
import CitationCard from '@/components/ui/CitationCard'
import AiMetaBadge from '@/components/ui/AiMetaBadge'
import Avatar from '@/components/ui/Avatar'
import EmptyState from '@/components/ui/EmptyState'
import Skeleton from '@/components/ui/Skeleton'
import toast from 'react-hot-toast'
import cn from 'clsx'

export function AiChatPage() {
  const { user } = useAuth()
  const [loadingHistory, setLoadingHistory] = useState(true)
  const messagesEndRef = useRef(null)

  // Hooks
  const {
    sessions,
    setSessions,
    activeSession,
    messages,
    isTyping,
    createSession,
    selectSession,
    sendMessage
  } = useChatSession()

  const { handleAction } = useActionHandler()

  const [input, setInput] = useState('')

  // Load history on mount
  useEffect(() => {
    const loadData = async () => {
      try {
        const res = await fetchChatSessions()
        const data = res.data?.data || res.data || []
        setSessions(data)
        if (data.length > 0) {
          selectSession(data[0]) // Auto-select first
        } else {
          // Auto-create initial session
          await createSession({ title: 'New Conversation' })
        }
      } catch {
        toast.error('Failed to load chat history')
      } finally {
        setLoadingHistory(false)
      }
    }
    loadData()
  }, []) // eslint-disable-line

  // Scroll to bottom when messages change
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, isTyping])

  const handleSend = async (e) => {
    e?.preventDefault()
    if (!input.trim() || isTyping) return
    const text = input
    setInput('')
    await sendMessage(text)
  }

  const handleDeleteSession = async (e, id) => {
    e.stopPropagation()
    try {
      await deleteChatSession(id)
      setSessions(prev => prev.filter(s => s.id !== id))
      if (activeSession?.id === id) {
        selectSession(null)
      }
      toast.success('Session deleted')
    } catch {
      toast.error('Failed to delete session')
    }
  }

  const handleNewChat = () => {
    createSession({ title: 'New Conversation' })
  }

  return (
    <div className="flex h-[calc(100vh-64px)] w-full overflow-hidden bg-[var(--color-bg)]">
      
      {/* ── LEFT PANEL: Session History ──────────────────────── */}
      <div className="w-[300px] flex-none border-r border-[var(--color-surface-border)] bg-[var(--color-surface)] flex flex-col hidden md:flex z-10 shadow-[5px_0_15px_rgba(0,0,0,0.1)]">
        <div className="p-4 border-b border-[var(--color-surface-border)] flex items-center justify-between">
          <h2 className="font-semibold text-[var(--text-primary)]">Chat History</h2>
          <Button variant="ghost" size="icon" onClick={handleNewChat}>
            <Plus size={18} />
          </Button>
        </div>

        <div className="flex-1 overflow-y-auto w-full custom-scrollbar">
          {loadingHistory ? (
            <div className="p-4 space-y-3">
              {[1,2,3].map(i => <Skeleton key={i} className="h-16 w-full rounded-xl" />)}
            </div>
          ) : sessions.length === 0 ? (
            <div className="p-6 text-center text-[var(--text-muted)] text-sm">
              No previous conversations.
            </div>
          ) : (
            <div className="p-2 space-y-1">
              {sessions.map(session => (
                <div 
                  key={session.id}
                  onClick={() => selectSession(session)}
                  className={cn(
                    "w-full text-left p-3 rounded-xl transition-all cursor-pointer group flex items-start justify-between",
                    activeSession?.id === session.id 
                      ? "bg-[var(--color-accent-10)] text-[var(--color-accent)] border border-[var(--color-accent-20)]"
                      : "hover:bg-[var(--color-surface-raised)] text-[var(--text-secondary)] border border-transparent"
                  )}
                >
                  <div className="min-w-0 flex-1">
                    <p className="font-medium text-sm truncate">
                      {session.title || 'Untitled Session'}
                    </p>
                    <p className="text-[10px] uppercase tracking-wider mt-1 opacity-70">
                      {formatDate(session.updated_at || session.created_at)}
                    </p>
                  </div>
                  <button 
                    onClick={(e) => handleDeleteSession(e, session.id)}
                    className="p-1.5 opacity-0 group-hover:opacity-100 hover:text-[var(--color-danger)] transition-all"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* ── RIGHT PANEL: Active Chat Thread ──────────────────── */}
      <div className="flex-1 flex flex-col bg-[var(--color-bg)] relative">
        <div className="absolute inset-0 bg-animated-lines opacity-30 pointer-events-none" />

        {/* Chat Header */}
        <div className="h-14 border-b border-[var(--color-surface-border)] bg-[var(--color-surface)]/80 backdrop-blur flex items-center px-6 sticky top-0 z-10 shrink-0">
          <MessageSquare size={18} className="text-[var(--color-accent)] mr-3" />
          <span className="font-semibold text-sm tracking-wide">
            {activeSession ? (activeSession.title || 'Current Session') : 'Select or Start a Chat'}
          </span>
        </div>

        {/* Message Thread */}
        <div className="flex-1 overflow-y-auto px-4 md:px-8 lg:px-24 py-8 custom-scrollbar relative z-0">
          {!activeSession ? (
            <EmptyState 
              icon={MessageSquare} 
              title="Welcome to ScriptLab Copilot" 
              description="I can help you brainstorm, analyze lore, or rewrite dialogue."
              action={<Button variant="primary" onClick={handleNewChat}>Start Chat</Button>}
            />
          ) : messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-[var(--text-secondary)]">
              <Sparkles size={32} className="text-[var(--color-surface-border)] mb-4" />
              <p>How can I help you construct your narrative today?</p>
            </div>
          ) : (
            <AnimatePresence initial={false}>
              {messages.map((msg, idx) => {
                const isUser = msg.role === 'user'
                return (
                  <motion.div 
                    key={msg.id || idx}
                    {...CHAT_MESSAGE}
                    className={cn(
                      "flex gap-4 w-full mb-8",
                      isUser ? "flex-row-reverse" : "flex-row"
                    )}
                  >
                    {/* Avatar */}
                    {isUser ? (
                      <Avatar user={user} size="sm" />
                    ) : (
                      <div className="w-8 h-8 rounded-full bg-[var(--color-accent-10)] border border-[var(--color-accent-20)] flex items-center justify-center text-[var(--color-accent)] flex-none shadow-sm">
                        <Sparkles size={14} />
                      </div>
                    )}

                    {/* Bubble */}
                    <div className={cn(
                      "max-w-[85%] rounded-2xl p-5 text-[15px] leading-relaxed shadow-sm",
                      isUser 
                        ? "bg-[var(--color-primary)] text-[var(--text-on-primary)] rounded-tr-sm" 
                        : "bg-[var(--color-surface)] border border-[var(--color-surface-border)] text-[var(--text-primary)] rounded-tl-sm"
                    )}>
                      {/* Text Content */}
                      <div className={cn("prose-ai max-w-none", isUser ? "text-current" : "")}>
                        {msg.content?.split('\n').map((line, i) => <p key={i} className="mb-2 last:mb-0">{line}</p>)}
                      </div>

                      {/* AI Rich Elements Map */}
                      {!isUser && (
                        <div className="mt-4 flex flex-col gap-4">
                          
                          {/* Metadata Badges */}
                          {msg.metadata && Object.keys(msg.metadata).length > 0 && (
                            <div className="flex flex-wrap gap-x-4 gap-y-2 pt-3 border-t border-[var(--color-surface-border)]">
                              {Object.entries(msg.metadata).map(([k, v]) => (
                                <AiMetaBadge key={k} label={k.replace(/_/g, ' ')} value={v} />
                              ))}
                            </div>
                          )}

                          {/* Sources */}
                          {msg.sources_used?.length > 0 && (
                            <div className="pt-3 border-t border-[var(--color-surface-border)]">
                              <h4 className="text-[10px] uppercase tracking-widest text-[var(--text-muted)] font-bold mb-2">Sources Referenced</h4>
                              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                                {msg.sources_used.map((src, i) => (
                                  <CitationCard key={i} citation={src} />
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Action Buttons */}
                          {msg.action_buttons?.length > 0 && (
                            <div className="flex flex-wrap gap-2 pt-3 border-t border-[var(--color-surface-border)]">
                              {msg.action_buttons.map((btn, i) => (
                                <ActionButton 
                                  key={i} 
                                  actionButton={btn} 
                                  onExecute={handleAction} 
                                />
                              ))}
                            </div>
                          )}

                        </div>
                      )}
                    </div>
                  </motion.div>
                )
              })}
              
              {isTyping && (
                <motion.div {...FADE_UP} className="flex gap-4 w-full mb-8">
                  <div className="w-8 h-8 rounded-full bg-[var(--color-accent-10)] border border-[var(--color-accent-20)] flex items-center justify-center text-[var(--color-accent)] flex-none">
                    <Sparkles size={14} className="animate-pulse" />
                  </div>
                  <div className="bg-[var(--color-surface)] border border-[var(--color-surface-border)] rounded-2xl rounded-tl-sm p-4 w-24 flex items-center justify-center gap-1.5 shadow-sm">
                    <div className="w-2 h-2 bg-[var(--text-muted)] rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-2 h-2 bg-[var(--text-muted)] rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-2 h-2 bg-[var(--text-muted)] rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          )}

          <div ref={messagesEndRef} className="h-4" />
        </div>

        {/* Input Area */}
        <div className="p-4 md:px-8 lg:px-24 pb-6 bg-gradient-to-t from-[var(--color-bg)] via-[var(--color-bg)] to-transparent sticky bottom-0 z-10 shrink-0">
          <form 
            onSubmit={handleSend}
            className="flex items-end gap-3 max-w-4xl mx-auto relative group"
          >
            {/* Soft glow behind input */}
            <div className="absolute inset-0 bg-[var(--color-accent)] opacity-5 rounded-2xl blur-xl group-hover:opacity-10 transition-opacity pointer-events-none" />
            
            <textarea
              className="flex-1 bg-[var(--color-surface)] border border-[var(--color-surface-border)] text-[var(--text-primary)] rounded-2xl px-5 py-4 min-h-[60px] max-h-[200px] resize-none focus:outline-none focus:border-[var(--color-accent)] focus:ring-1 focus:ring-[var(--color-accent)] transition-all shadow-glass"
              placeholder="Ask me to rewrite a block of dialogue, or query your knowledge base..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  handleSend()
                }
              }}
              disabled={!activeSession || isTyping}
            />
            <Button 
              type="submit" 
              variant="accent" 
              className="h-[60px] w-[60px] flex-none rounded-2xl shadow-[0_0_15px_rgba(var(--color-accent-rgb),0.3)]"
              disabled={!input.trim() || !activeSession || isTyping}
            >
              <Send size={20} className={input.trim() ? "translate-x-0.5 -translate-y-0.5 transition-transform" : ""} />
            </Button>
          </form>
          <div className="text-center mt-3 text-[10px] text-[var(--text-muted)] uppercase tracking-widest font-semibold flex items-center justify-center gap-1.5">
            <Sparkles size={10} /> Copilot Intelligence
          </div>
        </div>

      </div>
    </div>
  )
}

export default AiChatPage
