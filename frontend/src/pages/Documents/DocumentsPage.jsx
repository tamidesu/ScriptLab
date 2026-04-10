// ============================================================
// src/pages/Documents/DocumentsPage.jsx
// Workspace Knowledge Base for RAG. Upload and analyze lore documents.
// Uses useDocument hook for polling parse_status.
// ============================================================
import { useState } from 'react'
import { motion } from 'framer-motion'
import { Book, UploadCloud, FileText, CheckCircle, Clock, Search, Trash2, ShieldAlert } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useDocument } from '@/hooks/useDocument'
import { deleteDocument } from '@/services/endpoints'
import { PAGE_TRANSITION, STAGGER_CONTAINER, STAGGER_ITEM } from '@/utils/motion'
import { DOCUMENT_STATUS } from '@/utils/constants'
import { formatSize, formatDate } from '@/utils/formatters'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Badge from '@/components/ui/Badge'
import Skeleton, { SkeletonCard } from '@/components/ui/Skeleton'
import EmptyState from '@/components/ui/EmptyState'
import Modal from '@/components/ui/Modal'
import ConfirmDialog from '@/components/ui/ConfirmDialog'
import toast from 'react-hot-toast'
import cn from 'clsx'

export function DocumentsPage() {
  const { user } = useAuth()
  const { documents, loading, uploading, upload, analyze, loadDocuments } = useDocument()
  
  const [search, setSearch] = useState('')
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false)

  const [deleteId, setDeleteId] = useState(null)
  const [isDeleting, setIsDeleting] = useState(false)

  // Filter docs
  const filtered = documents.filter(d => 
    !search || d.title.toLowerCase().includes(search.toLowerCase())
  )

  const handleDelete = async () => {
    setIsDeleting(true)
    try {
      await deleteDocument(deleteId)
      toast.success('Document deleted')
      setDeleteId(null)
      loadDocuments()
    } catch {
      toast.error('Failed to delete document')
    } finally {
      setIsDeleting(false)
    }
  }

  return (
    <motion.div {...PAGE_TRANSITION} className="h-full">
      <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4 border-b border-[var(--color-surface-border)] pb-6">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2 mb-1">
            <Book size={24} className="text-[var(--color-accent)]" />
            Knowledge Base
          </h1>
          <p className="text-[var(--text-secondary)]">Upload universe lore, rules, and research for AI reference.</p>
        </div>
        
        <div className="flex items-center gap-4">
          <div className="w-64">
            <Input 
              icon={Search} 
              placeholder="Search documents..." 
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
          </div>
          <Button variant="primary" icon={UploadCloud} onClick={() => setIsUploadModalOpen(true)}>
            Upload File
          </Button>
        </div>
      </div>

      {loading && documents.length === 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Skeleton className="h-32 rounded-xl" />
          <Skeleton className="h-32 rounded-xl" />
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState 
          icon={FileText}
          title="No documents found"
          description="Upload world-building bibles, character sheets, or research to make the AI smarter about your universe."
          action={<Button variant="primary" icon={UploadCloud} onClick={() => setIsUploadModalOpen(true)}>Upload First File</Button>}
        />
      ) : (
        <motion.div variants={STAGGER_CONTAINER} initial="initial" animate="animate" className="grid grid-cols-1 lg:grid-cols-2 gap-6 pb-10">
          {filtered.map(doc => (
            <DocCard 
              key={doc.id} 
              doc={doc} 
              onDelete={() => setDeleteId(doc.id)} 
              onAnalyze={() => analyze(doc.id)} 
            />
          ))}
        </motion.div>
      )}

      {/* Upload Modal */}
      <UploadModal 
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        uploading={uploading}
        onUpload={upload}
      />

      <ConfirmDialog 
        isOpen={!!deleteId}
        onCancel={() => setDeleteId(null)}
        onConfirm={handleDelete}
        title="Delete Document"
        message="This will remove the document from the Knowledge Base. The AI will no longer use it as context. Are you sure?"
        confirmLabel="Delete"
        isDestructive={true}
        isLoading={isDeleting}
      />
    </motion.div>
  )
}

function DocCard({ doc, onDelete, onAnalyze }) {
  const isPending = doc.parse_status === DOCUMENT_STATUS.pending.value
  const isProcessing = doc.parse_status === DOCUMENT_STATUS.processing.value
  const isReady = doc.parse_status === DOCUMENT_STATUS.ready.value
  const isFailed = doc.parse_status === DOCUMENT_STATUS.failed.value

  const progress = doc.parsing_progress || 0

  return (
    <motion.div variants={STAGGER_ITEM} className="card p-5 group flex flex-col sm:flex-row gap-5 border border-[var(--color-surface-border)] hover:border-[var(--color-secondary)] transition-colors relative overflow-hidden">
      
      {/* File type icon */}
      <div className="w-14 h-14 rounded-xl bg-[var(--color-surface-raised)] border border-[var(--color-surface-border)] flex items-center justify-center flex-none">
        <FileText className={isReady ? "text-[var(--color-primary)]" : "text-[var(--text-secondary)]"} size={24} />
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between mb-1">
          <h3 className="font-semibold text-[var(--text-primary)] truncate pr-4">{doc.title}</h3>
          
          <div className="flex items-center gap-2">
            {isPending && <Badge variantClass="badge-neutral" icon={Clock}>Pending Analysis</Badge>}
            {isProcessing && <Badge variantClass="badge-accent" icon={Clock}>Analyzing ({progress}%)</Badge>}
            {isReady && <Badge variantClass="badge-success" icon={CheckCircle}>Ready for AI</Badge>}
            {isFailed && <Badge variantClass="badge-warning" icon={ShieldAlert}>Parse Failed</Badge>}
            
            <button onClick={onDelete} className="p-1 text-[var(--text-muted)] hover:text-[var(--color-danger)] transition-colors rounded">
              <Trash2 size={16} />
            </button>
          </div>
        </div>
        
        <p className="text-xs text-[var(--text-muted)] mb-4">{formatSize(doc.file_size)} • Uploaded {formatDate(doc.uploaded_at)}</p>

        {/* Progress Bar if processing */}
        {isProcessing && (
          <div className="w-full h-1.5 bg-[var(--color-surface-raised)] rounded-full overflow-hidden mt-2 border border-[var(--color-surface-border)]">
            <motion.div 
              className="h-full bg-[var(--color-accent)]" 
              initial={{ width: 0 }}
              animate={{ width: `${progress}%` }}
              transition={{ duration: 0.5 }}
            />
          </div>
        )}

        {/* Actions if pending/failed */}
        {(isPending || isFailed) && (
          <Button variant="outline" size="xs" onClick={onAnalyze} className="mt-2 text-xs h-7">
            {isFailed ? 'Retry Analysis' : 'Start Analysis'}
          </Button>
        )}
      </div>

    </motion.div>
  )
}

function UploadModal({ isOpen, onClose, uploading, onUpload }) {
  const [file, setFile] = useState(null)
  const [title, setTitle] = useState('')

  const handleFileChange = (e) => {
    if (e.target.files?.[0]) {
      const f = e.target.files[0]
      setFile(f)
      if (!title) {
        setTitle(f.name.replace(/\.[^/.]+$/, '')) // strip extension for default title
      }
    }
  }

  const getSourceType = (f) => {
    if (!f) return 'text'
    const ext = f.name.split('.').pop().toLowerCase()
    if (ext === 'pdf') return 'pdf'
    if (ext === 'docx') return 'docx'
    return 'text'
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!file) return
    
    const formData = new FormData()
    // Backend field is 'file', not 'file_upload'
    formData.append('file', file)
    formData.append('title', title || file.name)
    // Must send source_type so backend validation picks 'pdf' branch, not 'text'
    formData.append('source_type', getSourceType(file))
    
    try {
      await onUpload(formData)
      onClose()
      setFile(null)
      setTitle('')
    } catch {
      // Error handled in hook
    }
  }

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Upload to Knowledge Base" maxWidth="max-w-md">
      <form onSubmit={handleSubmit} className="space-y-6">
        
        <div className="border-2 border-dashed border-[var(--color-surface-border)] hover:border-[var(--color-accent)] transition-colors rounded-xl p-8 flex flex-col items-center justify-center text-center cursor-pointer relative bg-[var(--color-surface)]">
          <input 
            type="file" 
            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer" 
            onChange={handleFileChange}
            accept=".pdf,.txt"
            required
            disabled={uploading}
          />
          <UploadCloud size={32} className="text-[var(--color-accent)] mb-3" />
          {file ? (
            <p className="text-sm font-semibold text-[var(--color-accent)]">{file.name}</p>
          ) : (
            <>
              <p className="text-sm font-medium text-[var(--text-primary)]">Click or drag file to this area</p>
              <p className="text-xs text-[var(--text-secondary)] mt-1">Accepts .PDF and .TXT files</p>
            </>
          )}
        </div>

        {file && (
          <Input 
            label="Document Title" 
            value={title} 
            onChange={e => setTitle(e.target.value)} 
            required 
            autoFocus
          />
        )}

        <div className="flex gap-3">
          <Button variant="ghost" onClick={onClose} className="w-full" disabled={uploading}>Cancel</Button>
          <Button variant="primary" type="submit" loading={uploading} disabled={!file} className="w-full">Upload</Button>
        </div>
      </form>
    </Modal>
  )
}

export default DocumentsPage
