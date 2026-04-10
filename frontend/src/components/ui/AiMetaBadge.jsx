// ============================================================
// src/components/ui/AiMetaBadge.jsx
// Displays string or array values from the ai_metadata object 
// as styled tags/chips representing AI analysis
// ============================================================
import { Sparkles } from 'lucide-react'

export function AiMetaBadge({ label, value }) {
  if (!value) return null

  const isArray = Array.isArray(value)
  const displayValues = isArray ? value : [value]

  return (
    <div className="flex flex-col gap-1.5">
      {label && (
        <span className="text-[10px] uppercase tracking-wider text-[var(--color-accent)] font-medium flex items-center gap-1">
          <Sparkles size={10} />
          {label}
        </span>
      )}
      <div className="flex flex-wrap gap-2">
        {displayValues.map((val, idx) => (
          <span 
            key={idx} 
            className="inline-flex items-center px-2 py-1 rounded bg-[var(--color-surface-raised)] border border-[var(--color-surface-border)] text-xs text-[var(--text-primary)] shadow-sm"
          >
            {val}
          </span>
        ))}
      </div>
    </div>
  )
}

export default AiMetaBadge
