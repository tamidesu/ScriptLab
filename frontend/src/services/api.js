// ============================================================
// src/services/api.js
// Axios instance + JWT interceptors + token refresh
// ============================================================
import axios from 'axios'

const api = axios.create({
  baseURL: '/api/',
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' }
})

// ── Request: attach Bearer token ─────────────────────────────
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// ── Response: auto-refresh on 401 ────────────────────────────
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config

    if (error.response?.status === 401 && !original._retry) {
      original._retry = true
      try {
        const { data } = await axios.post('/api/auth/token/refresh/', {
          refresh: localStorage.getItem('refresh_token')
        })
        localStorage.setItem('access_token', data.access)
        original.headers.Authorization = `Bearer ${data.access}`
        return api(original)
      } catch {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        window.location.href = '/auth'
      }
    }
    return Promise.reject(error)
  }
)

export default api
