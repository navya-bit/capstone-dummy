import SeverityBadge from '../results/SeverityBadge'

export default function ReviewSummary({ riskSummary, totalClauses, onDownload, isDownloading }) {
  const total = Object.values(riskSummary).reduce((a, b) => a + b, 0)
  
  const severityData = [
    { key: 'CRITICAL', label: 'Critical', color: 'text-red-600', bg: 'bg-red-50', border: 'border-red-200', hex: '#dc2626' },
    { key: 'HIGH', label: 'High', color: 'text-orange-600', bg: 'bg-orange-50', border: 'border-orange-200', hex: '#ea580c' },
    { key: 'MEDIUM', label: 'Medium', color: 'text-amber-600', bg: 'bg-amber-50', border: 'border-amber-200', hex: '#d97706' },
    { key: 'LOW', label: 'Low', color: 'text-emerald-600', bg: 'bg-emerald-50', border: 'border-emerald-200', hex: '#059669' },
  ]

  return (
    <div className="bg-white border border-surface-200 rounded-2xl p-6 md:p-8 shadow-sm">
      {/* Title */}
      <div className="flex items-center gap-3 mb-2">
        <div className="w-8 h-8 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center shrink-0">
          ✓
        </div>
        <h1 className="text-2xl md:text-3xl font-bold text-surface-900 tracking-tight">
          Full Contract Review Complete
        </h1>
      </div>
      <p className="font-mono text-xs text-surface-500 mb-8 ml-11">
        {totalClauses} clauses analyzed across all risk categories
      </p>
      
      {/* Severity Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {severityData.map((sev, idx) => (
          <div
            key={sev.key}
            className={`border rounded-xl p-5 flex flex-col items-center justify-center transition-all animate-fade-in ${sev.bg} ${sev.border}`}
            style={{ animationDelay: `${idx * 100}ms` }}
          >
            <div className={`text-3xl md:text-4xl font-bold font-sans ${sev.color}`}>
              {riskSummary[sev.key] || 0}
            </div>
            <div className={`font-mono text-[10px] uppercase font-bold tracking-widest mt-2 ${sev.color} opacity-80`}>
              {sev.label}
            </div>
          </div>
        ))}
      </div>

      {/* Stacked Bar */}
      <div className="mb-8">
        <div className="flex justify-between items-center mb-3">
          <span className="font-sans font-semibold text-sm text-surface-900">
            Risk Distribution
          </span>
          <span className="font-mono text-[10px] text-surface-500 font-medium">
            {total} findings total
          </span>
        </div>
        <div className="w-full h-2.5 bg-surface-100 rounded-full overflow-hidden flex">
          {total > 0 && severityData.map((sev) => {
            const count = riskSummary[sev.key] || 0
            if (count === 0) return null
            return (
              <div
                key={sev.key}
                style={{
                  width: `${(count / total) * 100}%`,
                  backgroundColor: sev.hex,
                }}
                className="h-full transition-all duration-700 ease-out first:rounded-l-full last:rounded-r-full"
              />
            )
          })}
        </div>
      </div>

      {/* Download Button */}
      <div className="flex justify-start">
        <button
          onClick={onDownload}
          disabled={isDownloading}
          className="btn-primary"
        >
          {isDownloading ? 'Generating report...' : 'Download Report'}
        </button>
      </div>
    </div>
  )
}
