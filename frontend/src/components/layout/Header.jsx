import { useState, useEffect } from 'react'
import { checkHealth } from '../../services/api'

export default function Header({ onNewSession }) {
  const [health, setHealth] = useState({
    neo4j: 'unknown',
    chromadb: 'unknown',
    llm: 'unknown',
    contract_count: 0,
    playbook_count: 0
  })

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const data = await checkHealth()
        setHealth(data)
      } catch (error) {
        console.error('Error fetching health:', error)
      }
    }

    fetchHealth()
    const interval = setInterval(fetchHealth, 30000)
    return () => clearInterval(interval)
  }, [])

  const getStatusColor = (status) => {
    if (status === 'connected' || status === 'ready') return 'bg-emerald-500'
    return 'bg-amber-500'
  }

  return (
    <header className="fixed top-0 left-0 right-0 h-[52px] bg-white border-b border-surface-200 flex items-center px-6 z-50 justify-between shadow-sm">
      {/* Left: Logo */}
      <div className="flex items-center gap-3 shrink-0">
        <div className="w-8 h-8 flex items-center justify-center text-sm font-bold bg-brand-600 text-white rounded-lg shadow-sm">
          L
        </div>
        <div className="flex flex-col">
          <span className="font-sans text-sm font-bold text-surface-900 leading-none">
            LexAI
          </span>
          <span className="font-mono text-[9px] text-brand-600 font-semibold tracking-wider mt-0.5">
            INTELLIGENT REVIEW
          </span>
        </div>
      </div>

      {/* Center: Status */}
      <div className="hidden md:flex items-center gap-6 font-mono text-[10px] text-surface-800 opacity-60">
        {/* Neo4j Status */}
        <div className="flex items-center gap-1.5">
          <div className={`w-2 h-2 rounded-full ${getStatusColor(health.neo4j)}`} />
          <span>Neo4j</span>
        </div>

        {/* Divider */}
        <div className="w-px h-3 bg-surface-200" />

        {/* Vector Status */}
        <div className="flex items-center gap-1.5">
          <div className={`w-2 h-2 rounded-full ${getStatusColor(health.chromadb)}`} />
          <span>Vector</span>
        </div>

        {/* Divider */}
        <div className="w-px h-3 bg-surface-200" />

        {/* LLM Status */}
        <div className="flex items-center gap-1.5">
          <div className={`w-2 h-2 rounded-full ${getStatusColor(health.llm)}`} />
          <span>LLM Ready</span>
        </div>
      </div>

      {/* Right: Actions */}
      <button
        onClick={onNewSession}
        className="btn-ghost !py-1.5 !px-3 font-mono !text-xs !bg-brand-50 !text-brand-700 !border-brand-200 hover:!bg-brand-100"
      >
        ⚡ New Session
      </button>
    </header>
  )
}
