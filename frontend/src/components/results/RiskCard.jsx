import SeverityBadge from './SeverityBadge'
import ContractLink from './ContractLink'

export default function RiskCard({ block }) {
  const isCritical = block.severity === 'CRITICAL'
  const isHigh = block.severity === 'HIGH'
  
  const borderColor = isCritical ? 'border-l-red-500' : isHigh ? 'border-l-orange-500' : 'border-l-amber-500'
  const headerColor = isCritical ? 'text-red-600' : isHigh ? 'text-orange-600' : 'text-amber-600'
  const bgViolation = isCritical ? 'bg-red-50 text-red-700 border-red-200' : isHigh ? 'bg-orange-50 text-orange-700 border-orange-200' : 'bg-amber-50 text-amber-700 border-amber-200'

  return (
    <div className={`bg-white border rounded-xl p-5 mb-4 border-l-4 shadow-sm transition-all duration-300 ${borderColor} border-t-surface-200 border-r-surface-200 border-b-surface-200 animate-fade-in`}>
      {/* Header */}
      <div className="flex justify-between items-start mb-4">
        <div className={`font-sans text-xs font-bold uppercase tracking-wider flex items-center gap-1.5 ${headerColor}`}>
          <span className="text-[10px]">⚠</span> RISK IDENTIFIED
        </div>
        <SeverityBadge severity={block.severity || 'MEDIUM'} />
      </div>

      <div className="space-y-5">
        {/* Clause Type */}
        <div>
          <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-1.5">
            Clause Type
          </div>
          <div className="font-mono text-xs text-surface-900 font-medium">
            {block.clauseType || 'Unknown'}
          </div>
        </div>

        {/* Violation */}
        <div>
          <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-1.5">
            Violation
          </div>
          <div className={`font-mono text-xs p-3 rounded-lg border ${bgViolation}`}>
            {block.violation || 'Unknown'}
          </div>
        </div>

        <div className="border-y border-surface-200 py-4 space-y-4">
          {/* Suggested Replacement */}
          <div>
            <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-1.5">
              Suggested Replacement
            </div>
            <div className="bg-emerald-50 border border-emerald-200 p-3 font-mono text-xs text-emerald-700 rounded-lg">
              {block.suggestion || 'No replacement provided'}
            </div>
          </div>

          {/* Position Info */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="font-mono text-[9px] font-bold text-surface-400 uppercase tracking-widest mb-1">
                Position ID
              </div>
              <div className="font-mono text-xs text-surface-700">
                {block.positionId || 'N/A'}
              </div>
            </div>
            <div>
              <div className="font-mono text-[9px] font-bold text-surface-400 uppercase tracking-widest mb-1">
                Position Type
              </div>
              <div className="font-mono text-xs text-surface-700">
                {block.positionType || 'N/A'}
              </div>
            </div>
          </div>
        </div>

        {/* Justification */}
        <div>
          <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-1.5">
            Justification
          </div>
          <div className="font-mono text-xs text-surface-700 leading-relaxed mb-3">
            {block.justification || 'No justification provided'}
          </div>
          
          {block.contractIds && block.contractIds.length > 0 && (
            <div className="space-y-2 mt-3">
              {block.contractIds.map((id, idx) => (
                <ContractLink key={idx} contractId={id} />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
