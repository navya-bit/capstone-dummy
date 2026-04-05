import { User, Bot } from 'lucide-react'
import ResultsPanel from '../results/ResultsPanel'

export default function ChatMessage({ message }) {
  const formatTime = (date) => {
    const now = new Date()
    const diff = now - new Date(date)
    const minutes = Math.floor(diff / 60000)
    const hours = Math.floor(diff / 3600000)
    const days = Math.floor(diff / 86400000)
    
    if (minutes < 1) return 'just now'
    if (minutes < 60) return `${minutes}m ago`
    if (hours < 24) return `${hours}h ago`
    if (days < 7) return `${days}d ago`
    return new Date(date).toLocaleDateString()
  }

  if (message.role === 'user') {
    return (
      <div className="flex justify-end mb-6 animate-fade-in pr-2 md:pr-4">
        <div className="flex gap-3 max-w-xl">
          <div className="flex flex-col items-end">
            <div className="rounded-2xl rounded-tr-sm px-4 py-3 bg-brand-600 text-white shadow-sm">
              <p className="font-mono text-[13px] leading-relaxed">
                {message.content}
              </p>
            </div>
            <p className="font-mono text-[10px] text-surface-500 mt-1.5 opacity-80">
              {formatTime(message.timestamp)}
            </p>
          </div>
          <div className="shrink-0 w-8 h-8 rounded-full flex items-center justify-center bg-brand-100 text-brand-700 mt-1">
            <User size={16} />
          </div>
        </div>
      </div>
    )
  } else {
    return (
      <div className="mb-6 w-full animate-fade-in pl-2 md:pl-4">
        <div className="flex gap-3">
          <div className="shrink-0 w-8 h-8 rounded-full flex items-center justify-center bg-surface-200 text-surface-600 mt-1 shadow-sm border border-surface-300">
            <Bot size={16} />
          </div>
          <div className="flex-1 max-w-3xl">
            <div className="rounded-2xl rounded-tl-sm p-5 bg-white border border-surface-200 shadow-sm">
              {message.blocks && message.blocks.length > 0 ? (
                <ResultsPanel blocks={message.blocks} />
              ) : (
                <p className="font-mono text-[13px] leading-relaxed text-surface-900">
                  {message.content}
                </p>
              )}
            </div>
            <p className="font-mono text-[10px] text-surface-500 mt-1.5 ml-1 opacity-80">
              {formatTime(message.timestamp)}
            </p>
          </div>
        </div>
      </div>
    )
  }
}
