export const extractContractIds = (text) => {
  // Match patterns like "Contract ID: abc123def456..."
  // Contract IDs are 32-character hex strings
  const regex = /[a-f0-9]{32}/gi
  return [...new Set(text.match(regex) || [])]
}

export const parseAgentResponse = (responseText) => {
  const blocks = []
  
  // Split using lookahead so we keep the headers and group their subsequent sections together
  const sections = responseText.split(/(?=\*\*RISK IDENTIFIED\*\*|\*\*ASSESSMENT\*\*|\*\*ESCALATION\*\*)/i)
  
  for (const section of sections) {
    const trimmed = section.trim()
    if (!trimmed) continue
    
    // Detect block type based on the leading header
    if (trimmed.startsWith('**RISK IDENTIFIED**')) {
      // Treat UNR_RF_01 as ESCALATION even if it's under RISK IDENTIFIED
      if (trimmed.includes('UNR_RF_01')) {
        const block = parseEscalationBlock(trimmed)
        if (block) blocks.push(block)
      } else {
        const block = parseRiskBlock(trimmed)
        if (block) blocks.push(block)
      }
    } else if (trimmed.startsWith('**ASSESSMENT**')) {
      const block = parseAssessmentBlock(trimmed)
      if (block) blocks.push(block)
    } else if (trimmed.startsWith('**ESCALATION**')) {
      const block = parseEscalationBlock(trimmed)
      if (block) blocks.push(block)
    }
  }
  
  return blocks
}

const parseRiskBlock = (text) => {
  try {
    const block = { type: 'RISK' }
    
    // Extract Clause Type
    const clauseMatch = text.match(/Clause Type\s*:\s*(.+?)(?=\n|$)/i)
    block.clauseType = clauseMatch ? clauseMatch[1].trim() : ''
    
    // Extract Violation
    const violationMatch = text.match(/Violation\s*:\s*(.+?)(?=\n|$)/i)
    if (violationMatch) {
      const violationText = violationMatch[1].trim()
      const idMatch = violationText.match(/([A-Z_0-9]+)\s*-\s*(.+)/)
      if (idMatch) {
        block.violationId = idMatch[1]
        block.violation = violationText
      } else {
        block.violation = violationText
      }
    }
    
    // Extract Severity
    const severityMatch = text.match(/Severity\s*:\s*(CRITICAL|HIGH|MEDIUM|LOW)/i)
    block.severity = severityMatch ? severityMatch[1].toUpperCase() : 'MEDIUM'
    
    // Extract Replacement
    const replacementMatch = text.match(/Replace with\s*:\s*"([^"]+)"|Replace with\s*:\s*(.+?)(?=\n.*Position ID|$)/is)
    block.suggestion = replacementMatch ? (replacementMatch[1] || replacementMatch[2]).trim() : ''
    
    // Extract Position ID
    const positionIdMatch = text.match(/Position ID\s*:\s*([A-Z_0-9]+)/i)
    block.positionId = positionIdMatch ? positionIdMatch[1] : ''
    
    // Extract Position Type
    const positionTypeMatch = text.match(/Position Type\s*:\s*(.+?)(?=\n|$)/i)
    block.positionType = positionTypeMatch ? positionTypeMatch[1].trim() : ''
    
    // Extract Justification - grabs everything after JUSTIFICATION to the end of the chunk
    const justificationMatch = text.match(/JUSTIFICATION.*?\n([\s\S]+)/is)
    if (justificationMatch) {
      block.justification = justificationMatch[1].trim()
    } else {
      block.justification = ''
    }
    
    // Extract Contract IDs
    block.contractIds = extractContractIds(block.justification)
    
    return block
  } catch (e) {
    console.error('Error parsing RISK block:', e)
    return null
  }
}

const parseAssessmentBlock = (text) => {
  try {
    const block = { type: 'ASSESSMENT' }
    
    // Extract Clause Type
    const clauseMatch = text.match(/Clause Type\s*:\s*(.+?)(?=\n|$)/i)
    block.clauseType = clauseMatch ? clauseMatch[1].trim() : ''
    
    // Extract Status
    const statusMatch = text.match(/Status\s*:\s*(.+?)(?=\n|$)/i)
    block.status = statusMatch ? statusMatch[1].trim() : ''
    
    // Extract Recommendation
    const recMatch = text.match(/Recommendation\s*:\s*(.+?)(?=\n|$)/i)
    block.recommendation = recMatch ? recMatch[1].trim() : ''
    
    // Extract fallback ID (e.g., GOV_101)
    const fallbackMatch = text.match(/fallback position\s+([A-Z_0-9]+)/i)
    block.fallbackId = fallbackMatch ? fallbackMatch[1] : ''
    
    // Extract standard ID (e.g., GOV_100)
    const standardMatch = text.match(/standard position\s+([A-Z_0-9]+)/i)
    block.standardId = standardMatch ? standardMatch[1] : ''
    
    return block
  } catch (e) {
    console.error('Error parsing ASSESSMENT block:', e)
    return null
  }
}

const parseEscalationBlock = (text) => {
  try {
    const block = { type: 'ESCALATION' }
    
    // Extract Clause Type
    const clauseMatch = text.match(/Clause Type\s*:\s*(.+?)(?=\n|$)/i)
    block.clauseType = clauseMatch ? clauseMatch[1].trim() : ''
    
    block.violation = 'UNR_RF_01'
    block.severity = 'OUT OF SCOPE'
    
    // Extract Justification - grabs everything after JUSTIFICATION to the end of the chunk
    const justificationMatch = text.match(/JUSTIFICATION.*?\n([\s\S]+)/is)
    if (justificationMatch) {
      block.justification = justificationMatch[1].trim()
    } else {
      block.justification = 'This clause falls outside the current NDA playbook scope. Escalate to senior legal counsel for manual review.'
    }
    
    return block
  } catch (e) {
    console.error('Error parsing ESCALATION block:', e)
    return null
  }
}
