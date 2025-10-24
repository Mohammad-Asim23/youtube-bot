import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const apiService = {
  // Health check
  async healthCheck() {
    const response = await api.get('/health')
    return response.data
  },

  // Add video
  async addVideo(videoUrl) {
    const response = await api.post('/videos/add', { video_url: videoUrl })
    return response.data
  },

  // List videos
  async listVideos() {
    const response = await api.get('/videos')
    return response.data
  },

  // Chat
  async chat(question, videoIds = null, sessionId = null) {
    const response = await api.post('/chat', {
      question,
      video_ids: videoIds,
      session_id: sessionId,
    })
    return response.data
  },

  // Chat Sessions
  async listSessions(videoId) {
    const response = await api.get(`/videos/${videoId}/sessions`)
    return response.data
  },

  async createSession(videoId) {
    const response = await api.post(`/videos/${videoId}/sessions`)
    return response.data
  },

  async getSession(videoId, sessionId) {
    const response = await api.get(`/videos/${videoId}/sessions/${sessionId}`)
    return response.data
  },

  async deleteSession(videoId, sessionId) {
    const response = await api.delete(`/videos/${videoId}/sessions/${sessionId}`)
    return response.data
  },

  // Get config
  async getConfig() {
    const response = await api.get('/config')
    return response.data
  },
}

export default api
