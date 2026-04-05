import { useState } from 'react'
import ResultsPanel from '../results/ResultsPanel'
import SeverityBadge from '../results/SeverityBadge'

export default function ClauseReviewCard({ result, index }) {
  const highestSeverity = result.blocks?.reduce((max, block) => {
    const severities = { CRITICAL: 4, HIGH: 3, MEDIUM: 2, LOW: 1 }
    const blockSev = severities[block.severity] || 0
    const maxSev = severities[max] || 0
    return blockSev > maxSev ? block.severity : max
  }, 'LOW')

  const [isExpanded, setIsExpanded] = useState(
    highestSeverity === 'CRITICAL' || highestSeverity === 'HIGH'
  )

  const borderColors = {
    CRITICAL: 'border-l-red-500',
    HIGH: 'border-l-orange-500',
    MEDIUM: 'border-l-amber-500',
    LOW: 'border-l-emerald-500',
  }

  const borderClass = borderColors[highestSeverity] || 'border-l-surface-300'

  return (
    <div className={`bg-white border rounded-xl shadow-sm mb-3 overflow-hidden border-l-4 transition-all duration-300 ${borderClass} border-t-surface-200 border-r-surface-200 border-b-surface-200 hover:shadow-md`}>
      {/* Header Button */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-5 py-4 flex justify-between items-center bg-transparent transition-colors hover:bg-surface-50"
      >
        <div className="flex items-center gap-3">
          <span className="font-sans font-semibold text-sm text-surface-900">
            Clause {index + 1}
          </span>
          {highestSeverity && <SeverityBadge severity={highestSeverity} />}
        </div>
        <span className={`text-surface-400 text-xs transition-transform duration-300 ${isExpanded ? 'rotate-180' : 'rotate-0'}`}>
          ▾
        </span>
      </button>

      {/* Collapsed Preview */}
      {!isExpanded && (
        <div className="px-5 pb-4 font-mono text-xs text-surface-500 border-t border-surface-100 pt-3 leading-relaxed truncate">
          {result.clause_text.substring(0, 120)}...
        </div>
      )}

      {/* Expanded Content */}
      {isExpanded && (
        <div className="border-t border-surface-100 animate-fade-in bg-surface-50">
          <div className="p-5">
            {/* Clause Text */}
            <div className="mb-6">
              <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-2">
                Clause Text
              </div>
              <div className="bg-white border border-surface-200 p-4 rounded-lg font-mono text-xs text-surface-700 leading-relaxed shadow-sm">
                {result.clause_text}
              </div>
            </div>

            {/* Analysis */}
            <div>
              <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-2">
                Analysis
              </div>
              <ResultsPanel blocks={result.blocks} />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
