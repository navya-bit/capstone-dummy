import { create } from 'zustand'
import { queryAgent, clearHistory } from '../services/api'
import { parseAgentResponse } from '../utils/parseAgentResponse'

let messageId = 0

const getId = () => {
  messageId += 1
  return messageId.toString()
}

export const useChatStore = create((set, get) => ({
  messages: [],
  isLoading: false,
  error: null,
  sessionId: 'default',

  sendMessage: async (question) => {
    if (!question.trim()) return

    const userMessage = {
      id: getId(),
      role: 'user',
      content: question,
      timestamp: new Date(),
      blocks: []
    }
    
    set(state => ({
        messages: [...state.messages, userMessage],
        isLoading: true,
        error: null
    }))

    try {
      const response = await queryAgent(question, get().sessionId)
      
      // Parse the agent response into blocks
      const blocks = parseAgentResponse(response.answer || response.content || '')
      
      const assistantMessage = {
        id: getId(),
        role: 'assistant',
        content: response.answer || response.content || '',
        timestamp: new Date(response.timestamp || new Date()),
        blocks: blocks
      }
      
      set(state => ({ messages: [...state.messages, assistantMessage] }))
    } catch (err) {
      set({ error: err.message || 'Failed to get response from agent' })
      console.error('Error querying agent:', err)
    } finally {
      set({ isLoading: false })
    }
  },

  clearHistory: async () => {
    try {
      await clearHistory()
      set({ messages: [], error: null })
      messageId = 0
    } catch (err) {
      set({ error: err.message || 'Failed to clear history' })
      console.error('Error clearing history:', err)
    }
  },

  setError: (msg) => set({ error: msg })
}))
