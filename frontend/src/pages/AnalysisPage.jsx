import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getHistory } from '../services/api'
import Sidebar from '../components/layout/Sidebar'
import ChatHistory from '../components/chat/ChatHistory'
import ChatInput from '../components/chat/ChatInput'
import ContractUpload from '../components/upload/ContractUpload'
import { useChatStore } from '../store/useChatStore'
import { useReviewStore } from '../store/useReviewStore'

export default function AnalysisPage() {
  const navigate = useNavigate()
  const chatStore = useChatStore()
  const reviewStore = useReviewStore()

  useEffect(() => {
    // Load chat history on mount
    const loadHistory = async () => {
      try {
        const data = await getHistory()
        // Could populate chat here if needed
      } catch (error) {
        console.error('Error loading history:', error)
      }
    }
    loadHistory()
  }, [])

  const handleSendMessage = (question) => {
    chatStore.sendMessage(question)
  }

  const handleNewSession = () => {
    chatStore.clearHistory()
  }

  const handleUpload = async (file) => {
    await reviewStore.uploadFile(file)
  }

  const handleStartReview = async () => {
    await reviewStore.startReview()
    navigate('/review')
  }

  const handleSelectMessage = (messageId) => {
    // Scroll to message logic
    const element = document.getElementById(`msg-${messageId}`)
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' })
    }
  }

  return (
    <div className="flex w-full h-full bg-surface-50">
      <Sidebar messages={chatStore.messages} onSelectMessage={handleSelectMessage} onClearHistory={handleNewSession} />
      
      <div className="flex-1 flex flex-col bg-white">
        <ChatHistory messages={chatStore.messages} isLoading={chatStore.isLoading} />
        <ChatInput onSend={handleSendMessage} isLoading={chatStore.isLoading} />
      </div>

      <ContractUpload
        onUpload={handleUpload}
        onReview={handleStartReview}
        isUploading={reviewStore.isUploading}
        isReviewing={reviewStore.isReviewing}
        uploadProgress={reviewStore.uploadProgress}
        extractedClauses={reviewStore.extractedClauses}
      />
    </div>
  )
}
