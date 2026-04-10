// ============================================================
// src/services/endpoints.js
// ALL API calls live here. Field names match PROJECT_CONTEXT
// exactly. No direct axios calls in components.
// Functions named using domain vocabulary.
// ============================================================
import api from './api'

// ─────────────────────────────────────────────────────────────
// AUTH & PROFILE
// ─────────────────────────────────────────────────────────────

/** POST /api/auth/register/ */
export const registerScreenwriter = (data) =>
  api.post('auth/register/', data)

/** POST /api/auth/token/ */
export const loginScreenwriter = (data) =>
  api.post('auth/token/', data)

/** POST /api/auth/token/refresh/ */
export const refreshToken = (refresh) =>
  api.post('auth/token/refresh/', { refresh })

/** GET /api/auth/me/ */
export const fetchCurrentUser = () =>
  api.get('auth/me/')

/** PATCH /api/auth/me/ */
export const updateUserProfile = (data) =>
  api.patch('auth/me/', data)

/** POST /api/auth/onboarding-complete/ */
export const completeOnboarding = (data) =>
  api.post('auth/onboarding-complete/', data)

// ─────────────────────────────────────────────────────────────
// SCREENPLAYS (Сценарии)
// ─────────────────────────────────────────────────────────────

/** GET /api/screenplay/screenplays/ */
export const fetchScreenplays = (params = {}) =>
  api.get('screenplay/screenplays/', { params })

/** POST /api/screenplay/screenplays/ */
export const createScreenplay = (data) =>
  api.post('screenplay/screenplays/', data)

/** GET /api/screenplay/screenplays/:id/ */
export const fetchScreenplay = (id) =>
  api.get(`screenplay/screenplays/${id}/`)

/** PATCH /api/screenplay/screenplays/:id/ */
export const updateScreenplay = (id, data) =>
  api.patch(`screenplay/screenplays/${id}/`, data)

/** GET /api/screenplay/screenplays/:id/collaborators/ */
export const fetchCollaborators = (screenplayId) =>
  api.get(`screenplay/screenplays/${screenplayId}/collaborators/`)

/** POST /api/screenplay/screenplays/:id/collaborators/ */
export const addCollaborator = (screenplayId, data) =>
  api.post(`screenplay/screenplays/${screenplayId}/collaborators/`, data)

/** GET /api/screenplay/screenplays/:id/story-health/ */
export const fetchStoryHealth = (screenplayId) =>
  api.get(`screenplay/screenplays/${screenplayId}/story-health/`)

// ─────────────────────────────────────────────────────────────
// CHARACTERS (Персонажи)
// ─────────────────────────────────────────────────────────────

/** GET /api/screenplay/characters/ */
export const fetchCharacters = (params = {}) =>
  api.get('screenplay/characters/', { params })

/** POST /api/screenplay/characters/ */
export const createCharacter = (data) =>
  api.post('screenplay/characters/', data)

/** GET /api/screenplay/characters/:id/ */
export const fetchCharacter = (id) =>
  api.get(`screenplay/characters/${id}/`)

/** PATCH /api/screenplay/characters/:id/ */
export const updateCharacter = (id, data) =>
  api.patch(`screenplay/characters/${id}/`, data)

/** DELETE /api/screenplay/characters/:id/ */
export const deleteCharacter = (id, charId) =>
  api.delete(`screenplay/characters/${charId || id}/`)

/** POST /api/screenplay/characters/:id/voice-check/ — North Star AI Moment */
export const runVoiceCheck = (characterId, data) =>
  api.post(`screenplay/characters/${characterId}/voice-check/`, data)

/** GET /api/screenplay/characters/:id/arc/ */
export const fetchCharacterArc = (characterId) =>
  api.get(`screenplay/characters/${characterId}/arc/`)

// ─────────────────────────────────────────────────────────────
// SCENES (Сцены)
// ─────────────────────────────────────────────────────────────

/** POST /api/screenplay/scenes/ */
export const createScene = (data) =>
  api.post('screenplay/scenes/', data)

/** GET /api/screenplay/scenes/:id/ */
export const fetchScene = (id) =>
  api.get(`screenplay/scenes/${id}/`)

/** PATCH /api/screenplay/scenes/:id/ */
export const updateScene = (id, data) =>
  api.patch(`screenplay/scenes/${id}/`, data)

/** POST /api/screenplay/scenes/:id/lock/ */
export const lockScene = (sceneId) =>
  api.post(`screenplay/scenes/${sceneId}/lock/`)

/** POST /api/screenplay/scenes/:id/unlock/ */
export const unlockScene = (sceneId) =>
  api.post(`screenplay/scenes/${sceneId}/unlock/`)

/** POST /api/screenplay/scenes/:id/promote-version/ */
export const promoteSceneVersion = (sceneId, version_id) =>
  api.post(`screenplay/scenes/${sceneId}/promote-version/`, { version_id })

/** GET /api/screenplay/scenes/:id/notes/ */
export const fetchSceneNotes = (sceneId) =>
  api.get(`screenplay/scenes/${sceneId}/notes/`)

/** POST /api/screenplay/scenes/:id/notes/ */
export const createSceneNote = (sceneId, data) =>
  api.post(`screenplay/scenes/${sceneId}/notes/`, data)

// ─────────────────────────────────────────────────────────────
// AI DOCUMENTS (База знаний)
// ─────────────────────────────────────────────────────────────

/** GET /api/ai/documents/ */
export const fetchDocuments = () =>
  api.get('ai/documents/')

/** POST /api/ai/documents/ */
export const uploadDocument = (data) => {
  const isFile = data instanceof FormData
  return api.post('ai/documents/', data, {
    headers: isFile ? { 'Content-Type': 'multipart/form-data' } : {}
  })
}

/** POST /api/ai/documents/:id/analyze/ */
export const analyzeDocument = (id) =>
  api.post(`ai/documents/${id}/analyze/`)

/** DELETE /api/ai/documents/:id/ */
export const deleteDocument = (id) =>
  api.delete(`ai/documents/${id}/`)

// ─────────────────────────────────────────────────────────────
// AI CHAT (ИИ-соавтор)
// ─────────────────────────────────────────────────────────────

/** POST /api/ai/sessions/ */
export const createChatSession = (data) =>
  api.post('ai/sessions/', data)

/** GET /api/ai/sessions/ */
export const fetchChatSessions = () =>
  api.get('ai/sessions/')

/** DELETE /api/ai/sessions/:id/ */
export const deleteChatSession = (id) =>
  api.delete(`ai/sessions/${id}/`)

/** POST /api/ai/sessions/:id/chat/ */
export const sendChatMessage = (sessionId, data) =>
  api.post(`ai/sessions/${sessionId}/chat/`, data)

// ─────────────────────────────────────────────────────────────
// AI ANALYSIS
// ─────────────────────────────────────────────────────────────

/** POST /api/ai/story-logic/ */
export const generateStoryLogicReport = (screenplay_id) =>
  api.post('ai/story-logic/', { screenplay_id })

/** POST /api/ai/dialogue-alternatives/ */
export const fetchDialogueAlternatives = (data) =>
  api.post('ai/dialogue-alternatives/', data)
