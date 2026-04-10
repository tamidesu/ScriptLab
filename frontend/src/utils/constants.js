// ============================================================
// src/utils/constants.js
// All status choices, action types, and domain vocabulary.
// Values MUST match PROJECT_CONTEXT exactly.
// ============================================================

// ── Screenplay Status Choices ────────────────────────────────
export const SCREENPLAY_STATUS = {
  development: {
    value: 'development',
    label: 'In Development',
    badgeClass: 'badge-neutral',
    colorVar: 'var(--color-neutral)'
  },
  first_draft: {
    value: 'first_draft',
    label: 'First Draft',
    badgeClass: 'badge-warning',
    colorVar: 'var(--color-warning)'
  },
  revision: {
    value: 'revision',
    label: 'Revision',
    badgeClass: 'badge-info',
    colorVar: 'var(--color-info)'
  },
  polish: {
    value: 'polish',
    label: 'Polish',
    badgeClass: 'badge-accent',
    colorVar: 'var(--color-accent)'
  },
  locked: {
    value: 'locked',
    label: 'Locked',
    badgeClass: 'badge-success',
    colorVar: 'var(--color-success)'
  }
}

// ── Scene Status Choices ─────────────────────────────────────
export const SCENE_STATUS = {
  draft: {
    value: 'draft',
    label: 'Draft',
    badgeClass: 'badge-neutral',
    colorVar: 'var(--color-neutral)'
  },
  in_review: {
    value: 'in_review',
    label: 'In Review',
    badgeClass: 'badge-warning',
    colorVar: 'var(--color-warning)'
  },
  approved: {
    value: 'approved',
    label: 'Approved',
    badgeClass: 'badge-success',
    colorVar: 'var(--color-success)'
  },
  cut: {
    value: 'cut',
    label: 'Cut',
    badgeClass: 'badge-danger',
    colorVar: 'var(--color-danger)'
  }
}

// ── Document Parse Status ────────────────────────────────────
export const DOCUMENT_STATUS = {
  pending: {
    value: 'pending',
    label: 'Pending',
    badgeClass: 'badge-neutral',
    isProcessing: true
  },
  processing: {
    value: 'processing',
    label: 'Processing',
    badgeClass: 'badge-warning',
    isProcessing: true
  },
  ready: {
    value: 'ready',
    label: 'Ready',
    badgeClass: 'badge-success',
    isProcessing: false
  },
  failed: {
    value: 'failed',
    label: 'Failed',
    badgeClass: 'badge-danger',
    isProcessing: false
  }
}

// ── Character Role Types ─────────────────────────────────────
export const CHARACTER_ROLE_TYPES = {
  protagonist: { value: 'protagonist', label: 'Protagonist', colorClass: 'bg-yellow-500/15 text-yellow-400 border-yellow-500/30' },
  antagonist:  { value: 'antagonist',  label: 'Antagonist',  colorClass: 'bg-red-500/15 text-red-400 border-red-500/30' },
  supporting:  { value: 'supporting',  label: 'Supporting',  colorClass: 'bg-blue-500/15 text-blue-400 border-blue-500/30' },
  minor:       { value: 'minor',       label: 'Minor',       colorClass: 'bg-gray-500/15 text-gray-400 border-gray-500/30' },
  narrator:    { value: 'narrator',    label: 'Narrator',    colorClass: 'bg-purple-500/15 text-purple-400 border-purple-500/30' }
}

// ── Chat Session Types ────────────────────────────────────────
export const SESSION_TYPES = {
  general: {
    value: 'general',
    label: 'General',
    description: 'Open-ended creative discussion'
  },
  document_qa: {
    value: 'document_qa',
    label: 'Document Q&A',
    description: 'Query your reference documents'
  },
  screenplay_assistant: {
    value: 'screenplay_assistant',
    label: 'Screenplay Assistant',
    description: 'Story structure & plot analysis'
  },
  character_coach: {
    value: 'character_coach',
    label: 'Character Coach',
    description: 'Voice, arc, and motivation deep-dive'
  }
}

// ── AI Action Button Types ────────────────────────────────────
export const ACTION_TYPES = {
  CREATE_ENTITY:     'create_entity',
  OPEN_FORM_PREFILLED: 'open_form_prefilled',
  REPLACE_DIALOGUE:  'replace_dialogue',
  PATCH_ENTITY:      'patch_entity',
  NAVIGATE:          'navigate',
  SCROLL_TO_CHUNK:   'scroll_to_chunk'
}

// ── User Roles ────────────────────────────────────────────────
export const USER_ROLES = {
  screenwriter: {
    value: 'screenwriter',
    label: 'Screenwriter',
    canEdit: true,
    canDelete: true,
    canManageCollaborators: true
  },
  co_author: {
    value: 'co_author',
    label: 'Co-Author',
    canEdit: true,
    canDelete: false,
    canManageCollaborators: false
  },
  editor: {
    value: 'editor',
    label: 'Editor',
    canEdit: false,
    canDelete: false,
    canManageCollaborators: false,
    canLeaveNotes: true
  },
  producer: {
    value: 'producer',
    label: 'Producer',
    canEdit: false,
    canDelete: false,
    canManageCollaborators: false,
    readOnly: true
  }
}

// ── Genre Options ─────────────────────────────────────────────
export const GENRES = [
  { value: 'drama', label: 'Drama' },
  { value: 'comedy', label: 'Comedy' },
  { value: 'thriller', label: 'Thriller' },
  { value: 'horror', label: 'Horror' },
  { value: 'sci_fi', label: 'Sci-Fi' },
  { value: 'romance', label: 'Romance' },
  { value: 'action', label: 'Action' },
  { value: 'documentary', label: 'Documentary' },
  { value: 'other', label: 'Other' }
]

// ── Tone Options ─────────────────────────────────────────────
export const TONES = [
  { value: 'dark', label: 'Dark' },
  { value: 'light', label: 'Light' },
  { value: 'satirical', label: 'Satirical' },
  { value: 'grounded', label: 'Grounded' },
  { value: 'stylized', label: 'Stylized' }
]

// ── Act Structure Options ────────────────────────────────────
export const ACT_STRUCTURES = [
  { value: 'three_act', label: 'Three-Act Structure' },
  { value: 'four_act', label: 'Four-Act Structure' },
  { value: 'six_act', label: 'Six-Act Structure' },
  { value: 'hero_journey', label: "Hero's Journey" }
]

// ── Document Source Types ────────────────────────────────────
export const DOCUMENT_SOURCE_TYPES = [
  { value: 'pdf',       label: 'PDF Document' },
  { value: 'txt',       label: 'Text File' },
  { value: 'raw_text',  label: 'Pasted Text' },
  { value: 'url',       label: 'Web URL' }
]

// ── Scene Types ──────────────────────────────────────────────
export const SCENE_TYPES = [
  { value: 'dialogue', label: 'Dialogue' },
  { value: 'action', label: 'Action' },
  { value: 'montage', label: 'Montage' },
  { value: 'transition', label: 'Transition' },
  { value: 'intercut', label: 'Intercut' }
]

// ── Act Numbers ──────────────────────────────────────────────
export const ACT_NUMBERS = [
  { value: 1, label: 'Act 1' },
  { value: 2, label: 'Act 2' },
  { value: 3, label: 'Act 3' },
  { value: 4, label: 'Act 4' }
]

// ── Note Types ───────────────────────────────────────────────
export const NOTE_TYPES = {
  general:     { value: 'general',     label: 'General Note' },
  continuity:  { value: 'continuity',  label: 'Continuity' },
  dialogue:    { value: 'dialogue',    label: 'Dialogue' },
  pacing:      { value: 'pacing',      label: 'Pacing' },
  character:   { value: 'character',   label: 'Character' },
  action:      { value: 'action',      label: 'Action Line' }
}

// ── Health Score Thresholds ───────────────────────────────────
export const HEALTH_THRESHOLDS = {
  excellent: { min: 85, label: 'Excellent', className: 'health-excellent' },
  good:      { min: 70, label: 'Good',      className: 'health-good' },
  fair:      { min: 50, label: 'Fair',      className: 'health-fair' },
  poor:      { min: 0,  label: 'Needs Work', className: 'health-poor' }
}

// ── Debounce Delays (ms) ─────────────────────────────────────
export const DEBOUNCE = {
  SEARCH:    300,
  AUTOSAVE:  2500,
  VOICE_CHECK: 800
}

// ── Helper: get health class ──────────────────────────────────
export function getHealthClass(score) {
  if (score >= 85) return HEALTH_THRESHOLDS.excellent.className
  if (score >= 70) return HEALTH_THRESHOLDS.good.className
  if (score >= 50) return HEALTH_THRESHOLDS.fair.className
  return HEALTH_THRESHOLDS.poor.className
}

// ── Helper: get health label ──────────────────────────────────
export function getHealthLabel(score) {
  if (score >= 85) return HEALTH_THRESHOLDS.excellent.label
  if (score >= 70) return HEALTH_THRESHOLDS.good.label
  if (score >= 50) return HEALTH_THRESHOLDS.fair.label
  return HEALTH_THRESHOLDS.poor.label
}
