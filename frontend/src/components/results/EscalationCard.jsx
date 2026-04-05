export default function EscalationCard({ block }) {
  return (
    <div className="bg-white border rounded-xl p-5 mb-4 border-l-4 shadow-sm transition-all duration-300 border-l-purple-500 border-t-surface-200 border-r-surface-200 border-b-surface-200 animate-fade-in">
      {/* Header */}
      <div className="font-sans text-xs font-bold uppercase tracking-wider flex items-center gap-1.5 text-purple-600 mb-5">
        <span className="text-[10px]">⚡</span> MANUAL REVIEW REQUIRED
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
            Violation
          </div>
          <div className="font-mono text-xs text-purple-600 font-medium border border-purple-200 bg-purple-50 inline-block p-2 rounded-lg">
            {block.violation || 'UNR_RF_01'}
          </div>
        </div>

        <div className="bg-surface-50 border border-surface-200 p-3.5 rounded-lg">
          <div className="font-mono text-[11px] text-surface-700 leading-relaxed shadow-sm">
            <strong className="text-purple-600">⚠ Warning:</strong> This clause is outside the current NDA playbook scope.
            No AI analysis or replacement language can be provided.
            Please escalate to your legal team.
          </div>
        </div>
      </div>
    </div>
  )
}
