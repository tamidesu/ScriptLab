// ============================================================
// src/hooks/useDocument.js
// Document upload, polling parse_status, analyze, inline Q&A
// Blocks chat if parse_status !== 'ready' (business rule)
// ============================================================
import { useState, useCallback, useEffect, useRef } from 'react'
import toast from 'react-hot-toast'
import { fetchDocuments, uploadDocument, analyzeDocument } from '@/services/endpoints'
import { DOCUMENT_STATUS } from '@/utils/constants'

const POLL_INTERVAL = 4000 // 4 seconds

export function useDocument() {
  const [documents, setDocuments]   = useState([])
  const [loading, setLoading]       = useState(false)
  const [uploading, setUploading]   = useState(false)
  const [error, setError]           = useState(null)
  const pollingRef = useRef(null)

  // ── Fetch all documents ────────────────────────────────────
  const loadDocuments = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetchDocuments()
      const docs = res.data?.data || res.data || []
      setDocuments(Array.isArray(docs) ? docs : docs.results || [])
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load documents')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadDocuments()
  }, [loadDocuments])

  // ── Poll for processing documents ─────────────────────────
  useEffect(() => {
    const hasProcessing = documents.some(
      d => d.parse_status === DOCUMENT_STATUS.pending.value ||
           d.parse_status === DOCUMENT_STATUS.processing.value
    )

    if (hasProcessing && !pollingRef.current) {
      pollingRef.current = setInterval(async () => {
        try {
          const res = await fetchDocuments()
          const docs = res.data?.data || res.data || []
          const updated = Array.isArray(docs) ? docs : docs.results || []
          setDocuments(updated)

          const stillProcessing = updated.some(
            d => d.parse_status === DOCUMENT_STATUS.pending.value ||
                 d.parse_status === DOCUMENT_STATUS.processing.value
          )
          if (!stillProcessing && pollingRef.current) {
            clearInterval(pollingRef.current)
            pollingRef.current = null
            toast.success('Document is ready!')
          }
        } catch {
          // Silently retry on polling errors
        }
      }, POLL_INTERVAL)
    } else if (!hasProcessing && pollingRef.current) {
      clearInterval(pollingRef.current)
      pollingRef.current = null
    }

    return () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current)
        pollingRef.current = null
      }
    }
  }, [documents])

  // ── Upload a document ──────────────────────────────────────
  const upload = useCallback(async (data) => {
    setUploading(true)
    try {
      const res = await uploadDocument(data)
      const doc = res.data?.data || res.data
      setDocuments(prev => [doc, ...prev])
      toast.success(`"${doc.title}" uploaded. Processing…`)
      return doc
    } catch (err) {
      const msg = err.response?.data?.message || 'Upload failed'
      toast.error(msg)
      throw err
    } finally {
      setUploading(false)
    }
  }, [])

  // ── Trigger analysis ───────────────────────────────────────
  const analyze = useCallback(async (docId) => {
    try {
      await analyzeDocument(docId)
      toast.success('Analysis started')
      loadDocuments()
    } catch (err) {
      toast.error('Failed to start analysis')
    }
  }, [loadDocuments])

  // ── Business rule: is doc ready for chat? ─────────────────
  const isDocumentReady = useCallback((doc) => {
    return doc?.parse_status === DOCUMENT_STATUS.ready.value
  }, [])

  return {
    documents,
    loading,
    uploading,
    error,
    loadDocuments,
    upload,
    analyze,
    isDocumentReady
  }
}

export default useDocument
