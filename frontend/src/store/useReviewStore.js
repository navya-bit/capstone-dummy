import { create } from 'zustand'
import { uploadContract, reviewContract } from '../services/api'
import { parseAgentResponse } from '../utils/parseAgentResponse'

export const useReviewStore = create((set, get) => ({
  uploadedFile: null,
  extractedClauses: [],
  reviewResults: [],
  riskSummary: { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 },
  isUploading: false,
  isReviewing: false,
  uploadProgress: 0,
  error: null,

  uploadFile: async (file) => {
    if (!file) return
    
    set({ uploadedFile: file, isUploading: true, error: null })
    
    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        set(state => {
          if (state.uploadProgress >= 90) clearInterval(progressInterval)
          return { uploadProgress: state.uploadProgress + 10 }
        })
      }, 200)

      const response = await uploadContract(file)
      
      clearInterval(progressInterval)
      set({ uploadProgress: 100 })
      
      // Extract clauses from response
      if (response.clauses) {
        const clauses = response.clauses.map(c => c.text || c)
        set({ extractedClauses: clauses })
      }
    } catch (err) {
      set({ error: err.message || 'File upload failed' })
      console.error('Error uploading file:', err)
    } finally {
      set({ isUploading: false })
      setTimeout(() => set({ uploadProgress: 0 }), 1000)
    }
  },

  startReview: async () => {
    const { extractedClauses } = get()
    if (!extractedClauses || extractedClauses.length === 0) {
      set({ error: 'No clauses to review' })
      return
    }

    set({ isReviewing: true, error: null })
    
    try {
      const response = await reviewContract(extractedClauses)
      
      // Process review results
      if (response.results) {
        const results = response.results.map(result => {
          const blocks = parseAgentResponse(result.analysis || '')
          return {
            clause_text: result.clause_text,
            analysis: result.analysis,
            blocks: blocks
          }
        })
        set({ reviewResults: results })
      }
      
      // Set risk summary
      if (response.risk_summary) {
        set({ riskSummary: response.risk_summary })
      }
    } catch (err) {
      set({ error: err.message || 'Review failed' })
      console.error('Error reviewing contract:', err)
    } finally {
      set({ isReviewing: false })
    }
  },

  reset: () => {
    set({
      uploadedFile: null,
      extractedClauses: [],
      reviewResults: [],
      riskSummary: { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 },
      isUploading: false,
      isReviewing: false,
      uploadProgress: 0,
      error: null
    })
  }
}))
