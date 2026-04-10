// ============================================================
// src/components/ui/ActionButton.jsx
// Specialized button to render action_buttons from AI chat
// Passes action config to useActionHandler
// ============================================================
import { useState } from 'react'
import { Sparkles } from 'lucide-react'
import Button from './Button'

/**
 * 
 * @param {Object} actionButton - From AI chat response (action_type, payload, etc)
 * @param {Function} onExecute - The handler function (usually from useActionHandler)
 */
export function ActionButton({ actionButton, onExecute, className }) {
  const [loading, setLoading] = useState(false)
  
  const handleClick = async () => {
    if (!onExecute) return
    setLoading(true)
    try {
      await onExecute(actionButton)
      // Some actions might unmount this component before it reaches finally block.
    } catch {
      // Error handled by useActionHandler
    } finally {
      setLoading(false)
    }
  }

  const label = actionButton.label || 'Apply Action'

  return (
    <Button
      variant="accent"
      size="xs"
      onClick={handleClick}
      loading={loading}
      icon={Sparkles}
      className={className}
    >
      {label}
    </Button>
  )
}

export default ActionButton
