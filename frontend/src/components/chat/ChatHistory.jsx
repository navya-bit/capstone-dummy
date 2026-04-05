import { useEffect, useRef } from 'react'
import ChatMessage from './ChatMessage'

export default function ChatHistory({ messages, isLoading }) {
  const scrollRef = useRef(null)
  const lastMessageRef = useRef(null)

  useEffect(() => {
    if (lastMessageRef.current) {
      lastMessageRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, isLoading])

  if (messages.length === 0 && !isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center p-8 overflow-y-auto bg-surface-50">
        <div className="w-full max-w-3xl animate-fade-in">
          <div className="text-center mb-10">
            <h1 className="text-4xl md:text-5xl font-extrabold text-surface-900 mb-3 tracking-tight">
              Legal AI Co-Pilot
            </h1>
            <p className="font-mono text-sm text-surface-800 opacity-60">
              Powered by hybrid KG + RAG + LLM architecture
            </p>
          </div>
          
          <div className="flex flex-col gap-3 max-w-xl mx-auto mb-8">
            {[
              "Marking-only confidentiality clause risk",
              "1-year term with no trade secret carve-out",
              "Counterparty insisting on foreign jurisdiction",
              "Residuals clause in exclusions"
            ].map((query, idx) => (
              <button
                key={idx}
                className="w-full flex items-center justify-between px-5 py-4 transition-all duration-200 bg-white border border-surface-200 rounded-lg text-surface-800 font-mono text-xs hover:border-brand-300 hover:shadow-sm hover:-translate-y-0.5 group"
              >
                <span>{query}</span>
                <span className="text-surface-300 ml-3 transition-colors group-hover:text-brand-500">→</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div 
      className="flex-1 overflow-y-auto p-4 md:p-6 bg-surface-50"
      ref={scrollRef}
    >
      <div className="max-w-4xl mx-auto flex flex-col gap-4">
        {messages.map((message) => (
          <div key={message.id} ref={lastMessageRef}>
            <ChatMessage message={message} />
          </div>
        ))}
        
        {isLoading && (
          <div className="mb-4 opacity-90 animate-fade-in">
            <div className="rounded-xl p-5 border border-surface-200 bg-white shadow-sm max-w-[80%] ml-4">
              <div className="space-y-3 mb-5">
                <div className="h-3 bg-gradient-to-r from-surface-100 via-surface-200 to-surface-100 bg-[length:200%_100%] animate-[shimmer_1.5s_infinite] rounded" />
                <div className="h-2.5 bg-gradient-to-r from-surface-100 via-surface-200 to-surface-100 bg-[length:200%_100%] animate-[shimmer_1.5s_infinite_0.2s] rounded w-5/6" />
                <div className="h-2.5 bg-gradient-to-r from-surface-100 via-surface-200 to-surface-100 bg-[length:200%_100%] animate-[shimmer_1.5s_infinite_0.4s] rounded w-4/6" />
              </div>
              <div className="space-y-2 font-mono text-xs">
                <div className="flex items-center gap-2 text-emerald-600">
                  <span>✓</span> Searching 368 historical contracts...
                </div>
                <div className="flex items-center gap-2 text-emerald-600">
                  <span>✓</span> Querying knowledge graph...
                </div>
                <div className="flex items-center gap-2 text-emerald-600">
                  <span>✓</span> Retrieving playbook positions...
                </div>
                <div className="flex items-center gap-2 text-brand-600">
                  <span className="animate-spin inline-block">⟳</span> Generating analysis...
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      <style>{`
        @keyframes shimmer {
          0% { background-position: -200% 0; }
          100% { background-position: 200% 0; }
        }
      `}</style>
    </div>
  )
}
