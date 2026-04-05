export default function AssessmentCard({ block }) {
  return (
    <div className="bg-white border rounded-xl p-5 mb-4 border-l-4 shadow-sm transition-all duration-300 border-l-blue-500 border-t-surface-200 border-r-surface-200 border-b-surface-200 animate-fade-in">
      {/* Header */}
      <div className="font-sans text-xs font-bold uppercase tracking-wider flex items-center gap-1.5 text-blue-600 mb-5">
        <span className="text-[10px]">✓</span> ACCEPTABLE
      </div>

      <div className="space-y-5">
        <div>
          <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-1.5">
            Clause Type
          </div>
          <div className="font-mono text-xs text-surface-900 font-medium">
            {block.clauseType || 'Unknown'}
          </div>
        </div>

        <div>
          <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-1.5">
            Status
          </div>
          <div className="font-mono text-xs p-3 rounded-lg border bg-blue-50 text-blue-700 border-blue-200 inline-block font-medium">
            {block.status || 'Acceptable'}
          </div>
        </div>

        <div>
          <div className="font-mono text-[10px] font-bold text-surface-500 uppercase tracking-widest mb-1.5">
            Recommendation
          </div>
          <div className="font-mono text-xs text-surface-700 leading-relaxed">
            {block.recommendation || 'No recommendation'}
          </div>
        </div>

        <div className="bg-blue-50 border border-blue-100 p-3.5 rounded-lg font-mono text-[11px] text-surface-700 leading-relaxed shadow-sm">
          This matches fallback position <span className="text-blue-600 font-semibold">{block.fallbackId || 'N/A'}</span>. 
          Push for standard position <span className="text-blue-600 font-semibold">{block.standardId || 'N/A'}</span> if possible.
        </div>
      </div>
    </div>
  )
}
