// ============================================================
// src/utils/formatters.js
// Date, number, status label formatters
// ============================================================

import { SCREENPLAY_STATUS, SCENE_STATUS, DOCUMENT_STATUS, CHARACTER_ROLE_TYPES as CHARACTER_ROLES } from './constants'
import { Star, Shield, Users, Eye, HelpCircle } from 'lucide-react'

// ── Date Formatters ──────────────────────────────────────────
export function formatDate(dateStr) {
  if (!dateStr) return '—'
  return new Date(dateStr).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

export function formatDateTime(dateStr) {
  if (!dateStr) return '—'
  return new Date(dateStr).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

export function formatRelativeTime(dateStr) {
  if (!dateStr) return '—'
  const now = new Date()
  const date = new Date(dateStr)
  const diffMs = now - date
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMins / 60)
  const diffDays = Math.floor(diffHours / 24)

  if (diffMins < 1)   return 'just now'
  if (diffMins < 60)  return `${diffMins}m ago`
  if (diffHours < 24) return `${diffHours}h ago`
  if (diffDays < 7)   return `${diffDays}d ago`
  return formatDate(dateStr)
}

// ── Number Formatters ────────────────────────────────────────
export function formatPageCount(count) {
  if (count === null || count === undefined) return '—'
  return `${count} ${count === 1 ? 'page' : 'pages'}`
}

export function formatPercent(value) {
  if (value === null || value === undefined) return '0%'
  return `${Math.round(value)}%`
}

export function formatScore(score) {
  if (score === null || score === undefined) return '—'
  return Number(score).toFixed(1)
}

// ── Status Label Formatters ──────────────────────────────────
export function getScreenplayStatusInfo(status) {
  return SCREENPLAY_STATUS[status] || {
    label: status || 'Unknown',
    badgeClass: 'badge-neutral'
  }
}

export function getHealthClass(score) {
  if (score >= 80) return 'text-[var(--color-success)]'
  if (score >= 60) return 'text-[var(--color-warning)]'
  return 'text-[var(--color-danger)]'
}

export function getSceneStatusInfo(status) {
  return SCENE_STATUS[status] || {
    label: status || 'Unknown',
    badgeClass: 'badge-neutral'
  }
}

export function getDocumentStatusInfo(status) {
  return DOCUMENT_STATUS[status] || {
    label: status || 'Unknown',
    badgeClass: 'badge-neutral'
  }
}

// ── Role Label ───────────────────────────────────────────────
export function capitalizeFirst(str) {
  if (!str) return ''
  return str.charAt(0).toUpperCase() + str.slice(1)
}

export function formatRoleLabel(role) {
  if (!role) return ''
  return role
    .split('_')
    .map(word => capitalizeFirst(word))
    .join(' ')
}

export function getRoleInfo(roleType) {
  const base = CHARACTER_ROLES[roleType] || { value: 'unknown', label: 'Unknown' }
  const mapping = {
    protagonist: { icon: Star,       colorClass: 'bg-amber-600/30 text-white border border-amber-500/40' },
    antagonist:  { icon: Shield,     colorClass: 'bg-red-600/30 text-white border border-red-500/40' },
    supporting:  { icon: Users,      colorClass: 'bg-sky-500/20 text-sky-300 border border-sky-500/30' },
    minor:       { icon: Users,      colorClass: 'bg-slate-500/20 text-slate-300 border border-slate-500/30' },
    narrator:    { icon: Eye,        colorClass: 'bg-violet-500/20 text-violet-300 border border-violet-500/30' }
  }
  const styling = mapping[roleType] || { icon: HelpCircle, colorClass: 'bg-slate-500/20 text-slate-300 border border-slate-500/30' }
  return { ...base, ...styling }
}

// ── File Size ────────────────────────────────────────────────
export function formatSize(bytes) {
  if (!bytes) return '—'
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / 1048576).toFixed(1)} MB`
}

export function formatFileSize(bytes) { return formatSize(bytes) }

// ── Word Count ───────────────────────────────────────────────
export function wordCount(text) {
  if (!text) return 0
  return text.trim().split(/\s+/).filter(Boolean).length
}

// ── Initials from name ───────────────────────────────────────
export function getInitials(firstName, lastName) {
  const f = firstName?.charAt(0)?.toUpperCase() || ''
  const l = lastName?.charAt(0)?.toUpperCase() || ''
  return f + l || '?'
}

// ── Consistent color from string hash ────────────────────────
export function colorFromString(str) {
  const colors = [
    '#C15986', '#4E7EC9', '#3D9E72', '#D4883A',
    '#7B68EE', '#20B2AA', '#FF6B6B', '#4ECDC4'
  ]
  let hash = 0
  for (let i = 0; i < (str || '').length; i++) {
    hash = str.charCodeAt(i) + ((hash << 5) - hash)
  }
  return colors[Math.abs(hash) % colors.length]
}

// ── Truncate string ──────────────────────────────────────────
export function truncate(str, maxLen = 80) {
  if (!str) return ''
  if (str.length <= maxLen) return str
  return str.slice(0, maxLen).trimEnd() + '…'
}

// ── Scene heading format ─────────────────────────────────────
export function formatSceneHeading(scene) {
  if (!scene) return ''
  const parts = []
  if (scene.scene_type) parts.push(scene.scene_type)
  if (scene.heading) parts.push(scene.heading)
  return parts.join('. ') || `Scene ${scene.scene_number}`
}
