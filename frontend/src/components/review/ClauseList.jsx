import { useState } from 'react'
import { truncateText } from '../../utils/formatters'

export default function ClauseList({ clauses, onSelectClause, selectedClauseId, isLoading }) {
  const [searchTerm, setSearchTerm] = useState('')
  const [filterSeverity, setFilterSeverity] = useState('ALL')

  const filteredClauses = clauses.filter(clause => {
    const matchesSearch = !searchTerm || 
      clause.clause_type?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      clause.text?.toLowerCase().includes(searchTerm.toLowerCase())
    
    const matchesSeverity = !filterSeverity || 
      filterSeverity === 'ALL' || 
      clause.risk_level === filterSeverity

    return matchesSearch && matchesSeverity
  })

  const severityBadgeStyle = (level) => {
    const styles = {
      CRITICAL: { bg: 'bg-red-50', color: 'text-red-600', border: 'border-red-200' },
      HIGH: { bg: 'bg-orange-50', color: 'text-orange-600', border: 'border-orange-200' },
      MEDIUM: { bg: 'bg-amber-50', color: 'text-amber-600', border: 'border-amber-200' },
      LOW: { bg: 'bg-emerald-50', color: 'text-emerald-600', border: 'border-emerald-200' },
    }
    return styles[level] || styles.LOW
  }

  if (isLoading) {
    return (
      <div className="flex flex-col gap-2">
        {[1, 2, 3].map(i => (
          <div key={i} className="h-16 bg-surface-100 rounded-lg animate-pulse" />
        ))}
      </div>
    )
  }

  if (!clauses || clauses.length === 0) {
    return (
      <div className="text-center p-8 font-mono text-xs text-surface-500 italic">
        No clauses available
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-4">
      {/* Search and Filter */}
      <div className="flex gap-2">
        <input
          type="text"
          placeholder="Search clauses..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="input-field flex-1 text-xs px-3 py-2 bg-white border border-surface-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-brand-500 transition-all font-mono"
        />
        <select
          value={filterSeverity}
          onChange={(e) => setFilterSeverity(e.target.value)}
          className="text-xs px-3 py-2 bg-white border border-surface-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-brand-500 transition-all font-sans text-surface-700"
        >
          <option value="ALL">All Severities</option>
          <option value="CRITICAL">Critical</option>
          <option value="HIGH">High</option>
          <option value="MEDIUM">Medium</option>
          <option value="LOW">Low</option>
        </select>
      </div>

      {/* Clause Count */}
      <div className="font-mono text-[10px] text-surface-500 font-medium">
        Showing {filteredClauses.length} of {clauses.length} clauses
      </div>

      {/* Clause List */}
      <div className="flex flex-col gap-2 max-h-96 overflow-y-auto pr-1">
        {filteredClauses.map((clause, idx) => {
          const isSelected = selectedClauseId === idx
          const sevStyle = severityBadgeStyle(clause.risk_level)
          return (
            <button
              key={idx}
              onClick={() => onSelectClause?.(clause)}
              className={`w-full text-left p-3.5 rounded-xl border transition-all duration-200 ${
                isSelected 
                  ? 'border-brand-500 bg-brand-50 shadow-sm ring-1 ring-brand-500' 
                  : 'border-surface-200 bg-white hover:border-brand-300 hover:bg-surface-50 hover:shadow-sm'
              }`}
            >
              <div className="flex justify-between items-start gap-2">
                <div className="flex-1 min-w-0">
                  <p className="font-sans font-semibold text-xs text-surface-900 m-0 truncate">
                    {clause.clause_type || 'Unknown Clause'}
                  </p>
                  <p className="font-mono text-[10px] text-surface-500 mt-1.5 truncate">
                    {truncateText(clause.text, 80)}
                  </p>
                </div>
                {clause.risk_level && (
                  <span className={`font-mono text-[9px] font-bold px-2 py-1 rounded border min-w-[65px] text-center tracking-widest uppercase shrink-0 ${sevStyle.bg} ${sevStyle.color} ${sevStyle.border}`}>
                    {clause.risk_level}
                  </span>
                )}
              </div>
            </button>
          )
        })}
      </div>

      {filteredClauses.length === 0 && (
        <div className="text-center p-6 font-mono text-[11px] text-surface-500 italic">
          No clauses match your search
        </div>
      )}
    </div>
  )
}
