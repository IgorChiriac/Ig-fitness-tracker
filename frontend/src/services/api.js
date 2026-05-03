import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('authToken')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const syncGarmin = (daysBack = 7) => api.post('/sync/garmin', { days_back: daysBack })
export const getHealthSummary = () => api.get('/health/summary')
export const getWorkouts = (days = 30) => api.get('/health/workouts', { params: { days } })
export const getSleepData = (days = 30) => api.get('/health/sleep', { params: { days } })
export const getFatigueMetrics = (days = 30) => api.get('/health/fatigue', { params: { days } })

export const sendChatMessage = (message, includeContext = true) =>
  api.post('/chat/message', { message, include_context: includeContext })

export const getChatHistory = (limit = 50) => api.get('/chat/history', { params: { limit } })
export const createChatSession = () => api.post('/chat/session')

export const uploadDocument = (file, description) => {
  const formData = new FormData()
  formData.append('file', file)
  if (description) formData.append('description', description)

  return api.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export const listDocuments = () => api.get('/documents/list')
export const getDocument = (documentId) => api.get(`/documents/${documentId}`)
export const deleteDocument = (documentId) => api.delete(`/documents/${documentId}`)

export default api
