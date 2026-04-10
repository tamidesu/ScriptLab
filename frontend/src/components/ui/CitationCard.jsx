// ============================================================
// src/components/ui/CitationCard.jsx
// Renders a single RAG source reference returned from AI chat
// Passes action info to click handler for SCROLL_TO_CHUNK
// ============================================================
import { FileText, ChevronRight } from 'lucide-react'

export function CitationCard({ citation, onClick }) {
  if (!citation) return null

  // Assuming citation object resembles { document_title, section_title, excerpt, relevance_score }
  const docTitle = citation.document_title || 'Reference Document'
  const section  = citation.section_title || 'Relevant Section'
  const excerpt  = citation.excerpt || ''
  
  // Optional visually show relevance score with opacity or color
  const score = citation.relevance_score || 0
  const isHighScore = score > 0.8

  return (
    <div 
      onClick={() => onClick?.(citation)}
      className="card p-3 my-2 cursor-pointer border border-[var(--color-surface-border)] hover:border-[var(--color-accent-30)] transition-colors group flex flex-col gap-2 relative overflow-hidden"
    >
      <div className="absolute top-0 left-0 w-1 h-full bg-[var(--color-accent)] opacity-20 group-hover:opacity-100 transition-opacity" />
      
      <div className="flex items-center justify-between ml-2">
        <div className="flex items-center gap-2 text-[var(--color-accent)]">
          <FileText size={14} />
          <span className="text-xs font-semibold uppercase tracking-wider">{docTitle}</span>
        </div>
        {isHighScore && (
          <span className="text-[10px] bg-[var(--color-accent-10)] text-[var(--color-accent)] px-1.5 py-0.5 rounded">
            High Match
          </span>
        )}
      </div>

      <div className="ml-2 text-[var(--text-secondary)] text-[11px] font-medium flex items-center justify-between">
        <span className="truncate">{section}</span>
        <ChevronRight size={14} className="opacity-0 group-hover:opacity-100 transition-opacity transform translate-x-2 group-hover:translate-x-0" />
      </div>

      {excerpt && (
        <div className="ml-2 mt-1 text-[var(--text-primary)] text-sm leading-relaxed border-l-2 border-transparent group-hover:border-[var(--color-surface-border)] pl-3 italic opacity-90 line-clamp-3">
          "{excerpt}"
        </div>
      )}
    </div>
  )
}

export default CitationCard
