import { AlertCircle, AlertTriangle, AlertOctagon, CheckCircle } from 'lucide-react'

export default function SeverityBadge({ severity }) {
  const severityConfig = {
    CRITICAL: {
      bg: 'bg-red-50',
      text: 'text-red-600',
      border: 'border-red-200',
      icon: AlertOctagon,
      label: 'CRITICAL'
    },
    HIGH: {
      bg: 'bg-orange-50',
      text: 'text-orange-600',
      border: 'border-orange-200',
      icon: AlertTriangle,
      label: 'HIGH'
    },
    MEDIUM: {
      bg: 'bg-amber-50',
      text: 'text-amber-600',
      border: 'border-amber-200',
      icon: AlertCircle,
      label: 'MEDIUM'
    },
    LOW: {
      bg: 'bg-emerald-50',
      text: 'text-emerald-600',
      border: 'border-emerald-200',
      icon: CheckCircle,
      label: 'LOW'
    },
  }
  
  const config = severityConfig[severity] || severityConfig.LOW
  const Icon = config.icon
  
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 ${config.bg} ${config.text} border ${config.border} rounded-md text-[10px] font-bold font-mono tracking-widest uppercase shadow-sm`}>
      <Icon size={12} className="shrink-0" />
      <span>{config.label}</span>
    </span>
  )
}
