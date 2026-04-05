import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 120000,  // 2 minutes — LLM calls can be slow
})

export const queryAgent = async (question, sessionId = 'default') => {
  const response = await api.post('/api/query', {
    question,
    session_id: sessionId
  })
  return response.data
}

export const getContractMetadata = async (contractId) => {
  const response = await api.get(`/api/contract/${contractId}`)
  return response.data
}

export const uploadContract = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  const response = await api.post('/api/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return response.data
}

export const reviewContract = async (clauses, sessionId = 'default') => {
  const response = await api.post('/api/review', {
    clauses,
    session_id: sessionId
  })
  return response.data
}

export const downloadReport = async (payload) => {
  const response = await api.post('/api/report', payload, {
    responseType: 'blob'
  })
  return response.data
}

export const getHistory = async () => {
  const response = await api.get('/api/history')
  return response.data
}

export const clearHistory = async () => {
  const response = await api.delete('/api/history')
  return response.data
}

export const checkHealth = async () => {
  const response = await api.get('/api/health')
  return response.data
}
