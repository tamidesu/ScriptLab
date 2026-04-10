// ============================================================
// src/utils/motion.js
// Single source of truth for all Framer Motion variants.
// Components import from here — no inline variant objects.
// Tone: Fast & precise (professional screenwriting tool)
// ============================================================

// ── Core Transition ─────────────────────────────────────────
export const DEFAULT_TRANSITION = {
  duration: 0.2,
  ease: 'easeOut'
}

export const SPRING_TRANSITION = {
  type: 'spring',
  stiffness: 380,
  damping: 28
}

export const SLOW_TRANSITION = {
  duration: 0.35,
  ease: [0.16, 1, 0.3, 1]
}

// ── Page Transitions ─────────────────────────────────────────
export const PAGE_TRANSITION = {
  initial: { opacity: 0, y: 10 },
  animate: { opacity: 1, y: 0 },
  exit:    { opacity: 0, y: -6 },
  transition: DEFAULT_TRANSITION
}

export const PAGE_SLIDE_TRANSITION = {
  initial: { opacity: 0, x: 20 },
  animate: { opacity: 1, x: 0 },
  exit:    { opacity: 0, x: -20 },
  transition: DEFAULT_TRANSITION
}

// ── Element Entrance ─────────────────────────────────────────
export const FADE_UP = {
  initial: { opacity: 0, y: 16 },
  animate: { opacity: 1, y: 0 },
  transition: DEFAULT_TRANSITION
}

export const FADE_IN = {
  initial: { opacity: 0 },
  animate: { opacity: 1 },
  transition: DEFAULT_TRANSITION
}

export const SCALE_IN = {
  initial: { opacity: 0, scale: 0.95 },
  animate: { opacity: 1, scale: 1 },
  exit:    { opacity: 0, scale: 0.97 },
  transition: { duration: 0.18, ease: 'easeOut' }
}

export const SCALE_IN_SPRING = {
  initial: { opacity: 0, scale: 0.92 },
  animate: { opacity: 1, scale: 1 },
  exit:    { opacity: 0, scale: 0.96 },
  transition: SPRING_TRANSITION
}

// ── Slide Directions ─────────────────────────────────────────
export const SLIDE_IN_RIGHT = {
  initial: { opacity: 0, x: 24 },
  animate: { opacity: 1, x: 0 },
  exit:    { opacity: 0, x: 24 },
  transition: DEFAULT_TRANSITION
}

export const SLIDE_IN_LEFT = {
  initial: { opacity: 0, x: -24 },
  animate: { opacity: 1, x: 0 },
  exit:    { opacity: 0, x: -24 },
  transition: DEFAULT_TRANSITION
}

export const SLIDE_IN_UP = {
  initial: { opacity: 0, y: 24 },
  animate: { opacity: 1, y: 0 },
  exit:    { opacity: 0, y: 24 },
  transition: DEFAULT_TRANSITION
}

export const SLIDE_DOWN = {
  initial: { opacity: 0, y: -12 },
  animate: { opacity: 1, y: 0 },
  exit:    { opacity: 0, y: -12 },
  transition: DEFAULT_TRANSITION
}

// ── List / Stagger ───────────────────────────────────────────
export const STAGGER_CONTAINER = {
  animate: {
    transition: {
      staggerChildren: 0.06,
      delayChildren: 0.05
    }
  }
}

export const STAGGER_ITEM = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0 },
  transition: DEFAULT_TRANSITION
}

export const STAGGER_CONTAINER_FAST = {
  animate: {
    transition: {
      staggerChildren: 0.04
    }
  }
}

// ── Hover / Interactive ──────────────────────────────────────
export const CARD_HOVER = {
  whileHover: { y: -3, transition: { duration: 0.15, ease: 'easeOut' } },
  whileTap:   { scale: 0.98, transition: { duration: 0.1 } }
}

export const BUTTON_TAP = {
  whileTap: { scale: 0.96, transition: { duration: 0.08 } }
}

export const ICON_HOVER = {
  whileHover: { scale: 1.1, rotate: 5, transition: { duration: 0.15 } }
}

// ── Modal / Overlay ──────────────────────────────────────────
export const MODAL_BACKDROP = {
  initial: { opacity: 0 },
  animate: { opacity: 1 },
  exit:    { opacity: 0 },
  transition: { duration: 0.15 }
}

export const MODAL_CONTENT = {
  initial: { opacity: 0, scale: 0.94, y: 10 },
  animate: { opacity: 1, scale: 1,    y: 0 },
  exit:    { opacity: 0, scale: 0.96, y: 6 },
  transition: SPRING_TRANSITION
}

export const DRAWER_RIGHT = {
  initial: { opacity: 0, x: '100%' },
  animate: { opacity: 1, x: 0 },
  exit:    { opacity: 0, x: '100%' },
  transition: { duration: 0.25, ease: [0.16, 1, 0.3, 1] }
}

export const DRAWER_LEFT = {
  initial: { opacity: 0, x: '-100%' },
  animate: { opacity: 1, x: 0 },
  exit:    { opacity: 0, x: '-100%' },
  transition: { duration: 0.25, ease: [0.16, 1, 0.3, 1] }
}

// ── Special: Floating Toolbar ────────────────────────────────
export const FLOATING_TOOLBAR = {
  initial: { opacity: 0, scale: 0.9, y: 4 },
  animate: { opacity: 1, scale: 1,   y: 0 },
  exit:    { opacity: 0, scale: 0.9, y: 4 },
  transition: { duration: 0.12, ease: 'easeOut' }
}

// ── Special: Chat Message ────────────────────────────────────
export const CHAT_MESSAGE = {
  initial: { opacity: 0, y: 8, scale: 0.98 },
  animate: { opacity: 1, y: 0, scale: 1 },
  transition: { duration: 0.18, ease: 'easeOut' }
}

// ── Special: Number CountUp (for KPI) ────────────────────────
export const NUMBER_SPRING = {
  type: 'spring',
  stiffness: 120,
  damping: 20,
  mass: 1
}
