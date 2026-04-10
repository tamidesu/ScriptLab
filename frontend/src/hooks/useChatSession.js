// ============================================================
// src/hooks/useChatSession.js
// Manages AI chat sessions: CRUD, active session, messages,
// typing indicator. Used in AI Chat page and Scene Editor panel.
// ============================================================
import { useState, useCallback, useRef } from 'react'
import toast from 'react-hot-toast'
import { createChatSession, sendChatMessage } from '@/services/endpoints'

export function useChatSession() {
  const [sessions, setSessions]     = useState([])
  const [activeSession, setActiveSession] = useState(null)
  const [messages, setMessages]     = useState([])
  const [isTyping, setIsTyping]     = useState(false)
  const [error, setError]           = useState(null)
  const abortRef = useRef(null)

  // ── Create a new session ──────────────────────────────────
  const createSession = useCallback(async (data) => {
    try {
      const res = await createChatSession(data)
      const session = res.data?.data || res.data
      setSessions(prev => [session, ...prev])
      setActiveSession(session)
      setMessages([])
      return session
    } catch (err) {
      const msg = err.response?.data?.message || 'Failed to create session'
      toast.error(msg)
      throw err
    }
  }, [])

  // ── Switch active session ─────────────────────────────────
  const selectSession = useCallback((session) => {
    setActiveSession(session)
    setMessages([])
    setIsTyping(false)
  }, [])

  // ── Send a message ────────────────────────────────────────
  const sendMessage = useCallback(async (userMessage, options = {}) => {
    if (!activeSession?.id) {
      toast.error('No active session. Start a new chat first.')
      return
    }

    // Optimistically add user message
    const tempUserMsg = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content: userMessage,
      created_at: new Date().toISOString()
    }
    setMessages(prev => [...prev, tempUserMsg])
    setIsTyping(true)
    setError(null)

    try {
      const res = await sendChatMessage(activeSession.id, {
        user_message: userMessage,
        options: {
          screenplay_id: options.screenplay_id || null,
          scene_id:      options.scene_id      || null,
          character_id:  options.character_id  || null,
        }
      })
      const aiResponse = res.data?.data || res.data
      setMessages(prev => [
        ...prev,
        {
          id: aiResponse.id || `ai-${Date.now()}`,
          role: 'assistant',
          content: aiResponse.content || aiResponse.message || '',
          sources_used:   aiResponse.sources_used   || [],
          action_buttons: aiResponse.action_buttons || [],
          metadata:       aiResponse.metadata       || {},
          created_at:     aiResponse.created_at     || new Date().toISOString()
        }
      ])
      return aiResponse
    } catch (err) {
      const msg = err.response?.data?.message || 'AI response failed'
      setError(msg)
      toast.error(msg)
      // Remove the optimistic user message on error
      setMessages(prev => prev.filter(m => m.id !== tempUserMsg.id))
      throw err
    } finally {
      setIsTyping(false)
    }
  }, [activeSession])

  // ── Reset messages for current session ───────────────────
  const clearMessages = useCallback(() => setMessages([]), [])

  return {
    sessions,
    setSessions,
    activeSession,
    setActiveSession,
    messages,
    setMessages,
    isTyping,
    error,
    createSession,
    selectSession,
    sendMessage,
    clearMessages
  }
}

export default useChatSession
