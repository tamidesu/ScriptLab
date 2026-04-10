// ============================================================
// src/hooks/useApi.js
// Generic data-fetching hook: { data, loading, error, refetch }
// ============================================================
import { useState, useEffect, useCallback, useRef } from 'react'

/**
 * @param {Function} apiFn - async function that returns an axios response
 * @param {Array}    deps  - dependency array (re-fetches when changed)
 * @param {Object}   opts  - { immediate: bool, initialData: any }
 */
export function useApi(apiFn, deps = [], opts = {}) {
  const { immediate = true, initialData = null } = opts
  const [data, setData]       = useState(initialData)
  const [loading, setLoading] = useState(immediate)
  const [error, setError]     = useState(null)
  const mountedRef = useRef(true)

  const execute = useCallback(async (...args) => {
    if (!apiFn) return
    setLoading(true)
    setError(null)
    try {
      const res = await apiFn(...args)
      // Unwrap standard { success, data } envelope
      const payload = res.data?.data !== undefined ? res.data.data : res.data
      if (mountedRef.current) setData(payload)
      return payload
    } catch (err) {
      if (mountedRef.current) {
        setError(
          err.response?.data?.message ||
          err.response?.data?.detail ||
          err.message ||
          'Something went wrong'
        )
      }
      throw err
    } finally {
      if (mountedRef.current) setLoading(false)
    }
  }, [apiFn]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    mountedRef.current = true
    if (immediate) execute()
    return () => { mountedRef.current = false }
  }, deps) // eslint-disable-line react-hooks/exhaustive-deps

  return { data, loading, error, refetch: execute, setData }
}

export default useApi
