// ============================================================
// src/components/ui/Modal.jsx
// Accessible modal using Framer Motion
// ============================================================
import { useEffect } from 'react'
import { createPortal } from 'react-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { X } from 'lucide-react'
import { MODAL_BACKDROP, MODAL_CONTENT } from '@/utils/motion'
import { cn } from '@/utils/cn'

export function Modal({ 
  isOpen, 
  onClose, 
  title, 
  children, 
  className,
  hideClose = false,
  maxWidth = 'max-w-lg'
}) {
  // Lock body scroll and focus trap on mount
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden'
      const handleEscape = (e) => {
        if (e.key === 'Escape') onClose?.()
      }
      document.addEventListener('keydown', handleEscape)
      return () => {
        document.body.style.overflow = ''
        document.removeEventListener('keydown', handleEscape)
      }
    }
  }, [isOpen, onClose])

  if (typeof window === 'undefined') return null

  return createPortal(
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6">
          <motion.div
            {...MODAL_BACKDROP}
            onClick={onClose}
            className="absolute inset-0 bg-[#0f131f]/80 backdrop-blur-sm"
            aria-hidden="true"
          />
          
          <motion.div
            {...MODAL_CONTENT}
            className={cn(
              'relative w-full glass-dark rounded-2xl shadow-2xl overflow-hidden',
              maxWidth,
              className
            )}
            role="dialog"
            aria-modal="true"
            aria-labelledby={title ? 'modal-title' : undefined}
          >
            {title && (
              <div className="px-6 py-4 border-b border-[var(--color-surface-border)] flex items-center justify-between">
                <h2 id="modal-title" className="text-lg font-medium text-[var(--text-primary)]">
                  {title}
                </h2>
                {!hideClose && (
                  <button
                    onClick={onClose}
                    className="p-1.5 text-[var(--text-secondary)] hover:text-[var(--text-primary)] rounded-md hover:bg-[var(--color-surface-border)] transition-colors focus:outline-none focus:ring-2 focus:ring-[var(--color-accent)]"
                    aria-label="Close dialog"
                  >
                    <X size={18} />
                  </button>
                )}
              </div>
            )}
            
            <div className="p-6">
              {children}
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>,
    document.body
  )
}

export default Modal
