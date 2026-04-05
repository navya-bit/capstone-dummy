import RiskCard from './RiskCard'
import AssessmentCard from './AssessmentCard'
import EscalationCard from './EscalationCard'

export default function ResultsPanel({ blocks }) {
  if (!blocks || blocks.length === 0) {
    return (
      <div className="font-mono text-xs text-surface-500 italic p-4 text-center">
        No analysis blocks found
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {blocks.map((block, idx) => {
        if (block.type === 'RISK') {
          return <RiskCard key={idx} block={block} />
        } else if (block.type === 'ASSESSMENT') {
          return <AssessmentCard key={idx} block={block} />
        } else if (block.type === 'ESCALATION') {
          return <EscalationCard key={idx} block={block} />
        }
        return null
      })}
    </div>
  )
}
