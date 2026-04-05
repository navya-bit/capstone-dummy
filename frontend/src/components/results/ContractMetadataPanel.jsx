import SeverityBadge from './SeverityBadge'

export default function ContractMetadataPanel({ metadata, onClose }) {
  if (!metadata) {
    return (
      <div className="p-4 font-mono text-xs text-surface-500 italic">
        No metadata available
      </div>
    )
  }

  const severityBorderColor = (level) => {
    switch (level) {
      case 'CRITICAL': return 'border-l-red-500'
      case 'HIGH': return 'border-l-orange-500'
      case 'MEDIUM': return 'border-l-amber-500'
      default: return 'border-l-emerald-500'
    }
  }

  const severityBgColor = (level) => {
    switch (level) {
      case 'CRITICAL': return 'bg-red-50'
      case 'HIGH': return 'bg-orange-50'
      case 'MEDIUM': return 'bg-amber-50'
      default: return 'bg-emerald-50'
    }
  }

  return (
    <div className="flex flex-col gap-5">
      {/* Header */}
      <div className="flex justify-between items-center -mt-1">
        <div className="font-sans font-bold text-sm text-surface-900">
          Contract Details
        </div>
        {onClose && (
          <button
            onClick={onClose}
            className="bg-transparent border-none text-surface-400 hover:text-surface-700 cursor-pointer text-base font-bold transition-colors p-1"
          >
            ✕
          </button>
        )}
      </div>

      {/* Basic Information Grid */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <div className="font-mono text-[9px] text-surface-400 uppercase tracking-widest mb-1 font-bold">Party A</div>
          <div className="font-mono text-xs text-surface-700 font-medium">{metadata.party_a || 'N/A'}</div>
        </div>
        <div>
          <div className="font-mono text-[9px] text-surface-400 uppercase tracking-widest mb-1 font-bold">Party B</div>
          <div className="font-mono text-xs text-surface-700 font-medium">{metadata.party_b || 'N/A'}</div>
        </div>
        <div>
          <div className="font-mono text-[9px] text-surface-400 uppercase tracking-widest mb-1 font-bold">Effective Date</div>
          <div className="font-mono text-xs text-surface-700 font-medium">{metadata.effective_date || 'N/A'}</div>
        </div>
        <div>
          <div className="font-mono text-[9px] text-surface-400 uppercase tracking-widest mb-1 font-bold">Jurisdiction</div>
          <div className="font-mono text-xs text-surface-700 font-medium">{metadata.jurisdiction || 'N/A'}</div>
        </div>
      </div>

      {/* Additional Parties */}
      {metadata.additional_parties && metadata.additional_parties.length > 0 && (
        <div>
          <div className="font-mono text-[9px] text-surface-400 uppercase tracking-widest mb-1 font-bold">Additional Parties</div>
          <div className="font-mono text-xs text-surface-700 font-medium">{metadata.additional_parties.join(', ')}</div>
        </div>
      )}

      {/* Deal Value */}
      <div>
        <div className="font-mono text-[9px] text-surface-400 uppercase tracking-widest mb-1 font-bold">Deal Value</div>
        <div className="font-mono text-sm font-semibold text-brand-600">
          ${(metadata.deal_value_usd || 0).toLocaleString()}
        </div>
      </div>

      {/* Outcome Summary */}
      {metadata.outcome_summary && (
        <div>
          <div className="font-mono text-[9px] text-surface-400 uppercase tracking-widest mb-1 font-bold">Outcome Summary</div>
          <div className="font-mono text-xs text-surface-700 italic leading-relaxed bg-white border border-surface-200 p-3 rounded-lg shadow-sm">
            {metadata.outcome_summary}
          </div>
        </div>
      )}

      {/* Clause Mapping */}
      {metadata.clause_mapping && metadata.clause_mapping.length > 0 && (
        <div className="mt-2">
          <div className="font-mono text-[9px] text-surface-400 uppercase tracking-widest mb-2 font-bold">
            Clause Mapping
          </div>
          <div className="flex flex-col gap-2 max-h-64 overflow-y-auto pr-1">
            {metadata.clause_mapping.map((clause, idx) => (
              <div
                key={idx}
                className={`border-l-[3px] p-3 rounded-r-lg ${severityBorderColor(clause.risk_level)} ${severityBgColor(clause.risk_level)}`}
              >
                <div className="flex justify-between items-start gap-2">
                  <div>
                    <div className="font-sans font-semibold text-xs text-surface-900">
                      {clause.clause_type}
                    </div>
                    <div className="font-mono text-[10px] text-surface-500 mt-1">
                      {clause.playbook_match_id}
                    </div>
                  </div>
                  <SeverityBadge severity={clause.risk_level} />
                </div>
                <div className="font-mono text-[11px] text-surface-700 mt-2 leading-relaxed">
                  {clause.analysis_summary}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
