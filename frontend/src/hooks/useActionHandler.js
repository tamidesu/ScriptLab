// ============================================================
// src/hooks/useActionHandler.js
// Handles AI chat action_buttons from ChatMessage responses.
// Maps every action_type from PROJECT_CONTEXT to a handler.
// ============================================================
import { useCallback, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import api from '@/services/api'
import { ACTION_TYPES } from '@/utils/constants'

export function useActionHandler({ onEntityCreated, onDialogueReplaced, onFormPrefill } = {}) {
  const navigate = useNavigate()
  const [pendingConfirm, setPendingConfirm] = useState(null)

  const handleAction = useCallback(async (actionButton, context = {}) => {
    const { action_type, endpoint, method = 'POST', payload, confirm_required } = actionButton

    // ── Show confirm dialog before proceeding ──────────────
    if (confirm_required) {
      return new Promise((resolve) => {
        setPendingConfirm({
          actionButton,
          context,
          onConfirm: async () => {
            setPendingConfirm(null)
            await executeAction(action_type, endpoint, method, payload, context)
            resolve()
          },
          onCancel: () => {
            setPendingConfirm(null)
            resolve()
          }
        })
      })
    }

    return executeAction(action_type, endpoint, method, payload, context)
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const executeAction = async (action_type, endpoint, method, payload, context) => {
    try {
      switch (action_type) {

        // ── Immediately call the endpoint to create an entity ──
        case ACTION_TYPES.CREATE_ENTITY: {
          const res = await api[method?.toLowerCase() || 'post'](endpoint, payload)
          const created = res.data?.data || res.data
          toast.success('Created successfully')
          onEntityCreated?.(created, payload)
          return created
        }

        // ── Open a pre-filled form modal — NO API call ─────────
        case ACTION_TYPES.OPEN_FORM_PREFILLED: {
          onFormPrefill?.(payload)
          return null
        }

        // ── Replace dialogue text in scene editor ──────────────
        case ACTION_TYPES.REPLACE_DIALOGUE: {
          onDialogueReplaced?.(payload)
          // PATCH the scene with the updated scene content happens inside SceneEditor
          toast.success('Dialogue replaced')
          return null
        }

        // ── PATCH an entity with AI-recommended values ─────────
        case ACTION_TYPES.PATCH_ENTITY: {
          const res = await api.patch(endpoint, payload)
          const updated = res.data?.data || res.data
          toast.success('Updated successfully')
          onEntityCreated?.(updated, payload)
          return updated
        }

        // ── Client-side navigation only ────────────────────────
        case ACTION_TYPES.NAVIGATE: {
          navigate(payload?.route || payload?.url || '/')
          return null
        }

        // ── Open document chunk in RAG drawer ─────────────────
        case ACTION_TYPES.SCROLL_TO_CHUNK: {
          if (endpoint) {
            const res = await api.get(endpoint)
            const chunk = res.data?.data || res.data
            context?.onChunkLoaded?.(chunk)
          }
          return null
        }

        default:
          console.warn(`Unknown action_type: ${action_type}`)
          return null
      }
    } catch (err) {
      const msg = err.response?.data?.message ||
                  err.response?.data?.detail ||
                  err.message || 'Action failed'
      toast.error(msg)
      throw err
    }
  }

  return { handleAction, pendingConfirm, dismissConfirm: () => setPendingConfirm(null) }
}

export default useActionHandler
