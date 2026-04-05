import { Trash2, MessageSquare } from 'lucide-react'

export default function Sidebar({ messages, onSelectMessage, onClearHistory }) {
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

  const userMessages = messages.filter(m => m.role === 'user')

  return (
    <aside className="w-64 border-r border-surface-200 bg-surface-50 flex flex-col h-full z-10">
      {/* Header */}
      <div className="p-4 border-b border-surface-200 border-t-2 border-t-brand-600 flex flex-col gap-1 bg-white">
        <h3 className="text-xs font-semibold text-surface-900 tracking-wide uppercase">
          Conversation History
        </h3>
        <p className="font-mono text-[10px] text-surface-800 opacity-60">
          Quick access to recent queries
        </p>
      </div>

      {/* Messages List */}
      <div className="flex-1 overflow-y-auto">
        {userMessages.length === 0 ? (
          <div className="p-6 text-center flex flex-col items-center justify-center min-h-full">
            <div className="w-12 h-12 rounded-full bg-surface-100 flex items-center justify-center mb-3 text-surface-800 opacity-50">
              <MessageSquare size={24} />
            </div>
            <p className="text-sm text-surface-900 font-medium opacity-80">
              No conversations yet
            </p>
            <p className="text-xs text-surface-800 opacity-60 mt-1">
              Start a new analysis to begin
            </p>
          </div>
        ) : (
          <div className="p-2 flex flex-col gap-1">
            {userMessages.map((msg, idx) => (
              <button
                key={msg.id}
                onClick={() => onSelectMessage(msg.id)}
                className="w-full text-left p-3 rounded-lg transition-all duration-200 group border border-transparent hover:border-surface-200 hover:bg-white animate-fade-in"
                style={{ animationDelay: `${idx * 50}ms` }}
              >
                <p className="text-xs text-surface-900 truncate font-mono">
                  {msg.content}
                </p>
                <p className="text-[10px] text-surface-800 opacity-60 mt-1.5 font-mono">
                  {formatTime(msg.timestamp)}
                </p>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-surface-200 bg-white">
        <button
          onClick={onClearHistory}
          disabled={userMessages.length === 0}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-white border border-surface-200 text-surface-800 text-xs font-semibold rounded-lg transition-all disabled:opacity-40 disabled:cursor-not-allowed hover:not:disabled:border-red-200 hover:not:disabled:text-red-600 hover:not:disabled:bg-red-50"
        >
          <Trash2 size={14} />
          <span>Clear History</span>
        </button>
      </div>
    </aside>
  )
}
