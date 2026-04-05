import { useRef, useState } from 'react'
import { Send, Loader } from 'lucide-react'

export default function ChatInput({ onSend, isLoading }) {
  const textareaRef = useRef(null)
  const [input, setInput] = useState('')

  const handleKeyDown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      handleSend()
    }
  }

  const handleSend = () => {
    if (input.trim() && !isLoading) {
      onSend(input)
      setInput('')
      if (textareaRef.current) {
        textareaRef.current.style.height = '60px'
      }
    }
  }

  const handleChange = (e) => {
    setInput(e.target.value)
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
      textareaRef.current.style.height = Math.min(e.target.scrollHeight, 200) + 'px'
    }
  }

  return (
    <div className="shrink-0 border-t border-surface-200 bg-white">
      <div className="p-4 md:p-6 flex flex-col gap-3 max-w-4xl mx-auto">
        <div className="flex gap-3 items-end">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            placeholder="Ask about an NDA clause... e.g. 'What is our position on confidentiality?'"
            className="flex-1 min-h-[48px] max-h-[200px] font-mono text-xs p-3.5 bg-surface-50 border border-surface-200 text-surface-900 rounded-xl resize-none outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 transition-all placeholder:text-surface-400"
            disabled={isLoading}
          />
          <button
            onClick={handleSend}
            disabled={isLoading || !input.trim()}
            className="flex items-center justify-center h-12 w-12 shrink-0 rounded-xl bg-brand-600 text-white transition-all disabled:opacity-50 disabled:cursor-not-allowed hover:not:disabled:bg-brand-700 hover:not:disabled:shadow-md hover:not:disabled:-translate-y-0.5"
          >
            {isLoading ? (
              <Loader size={20} className="animate-spin" />
            ) : (
              <Send size={20} className="ml-1" />
            )}
          </button>
        </div>
        <div className="flex justify-between items-center px-2">
          <span className="font-mono text-[10px] text-surface-500 font-medium">
            {input.length} characters
          </span>
          <span className="font-mono text-[10px] text-surface-500 font-medium hidden sm:inline-block">
            ⌘ + Enter to send
          </span>
        </div>
      </div>
    </div>
  )
}
