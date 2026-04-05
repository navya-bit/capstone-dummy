/**
 * Formatting utilities for displaying data in the UI
 */

/**
 * Format a date to a relative time string (e.g., "2 hours ago")
 */
export const formatRelativeTime = (date) => {
  const now = new Date()
  const diff = now - new Date(date)
  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)

  if (seconds < 60) return 'just now'
  if (minutes < 60) return `${minutes}m ago`
  if (hours < 24) return `${hours}h ago`
  if (days < 7) return `${days}d ago`
  return new Date(date).toLocaleDateString()
}

/**
 * Format currency as USD with commas and dollar sign
 */
export const formatCurrency = (value) => {
  if (!value && value !== 0) return 'N/A'
  return `$${Number(value).toLocaleString('en-US', {
    minimumFractionDigits: 0,
    maximumFractionDigits: 0
  })}`
}

/**
 * Format a date string to a readable format
 */
export const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

/**
 * Truncate text to a specified length with ellipsis
 */
export const truncateText = (text, maxLength = 100) => {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

/**
 * Convert severity level to display label
 */
export const formatSeverity = (severity) => {
  const severityMap = {
    CRITICAL: 'Critical Risk',
    HIGH: 'High Risk',
    MEDIUM: 'Medium Risk',
    LOW: 'Low Risk'
  }
  return severityMap[severity] || severity
}

/**
 * Format clause type for display (convert underscores to spaces, title case)
 */
export const formatClauseType = (clauseType) => {
  if (!clauseType) return 'Unknown'
  return clauseType
    .replace(/_/g, ' ')
    .split(' ')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(' ')
}

/**
 * Format a list of items as a comma-separated string
 */
export const formatList = (items) => {
  if (!items || items.length === 0) return 'None'
  if (items.length === 1) return items[0]
  return items.slice(0, -1).join(', ') + ' and ' + items[items.length - 1]
}

/**
 * Get initials from a name (e.g., "John Doe" → "JD")
 */
export const getInitials = (name) => {
  if (!name) return '?'
  return name
    .split(' ')
    .map(part => part.charAt(0).toUpperCase())
    .join('')
    .substring(0, 2)
}

/**
 * Format file size in bytes to human-readable format
 */
export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}

/**
 * Convert violation ID to a readable description
 * e.g., "CI_RF_01" → "Confidential Info Risk Flag 01"
 */
export const formatViolationId = (violationId) => {
  if (!violationId) return 'Unknown Violation'
  
  const parts = violationId.split('_')
  const codeMap = {
    CI: 'Confidential Information',
    GOV: 'Governing Law',
    LIM: 'Limitation',
    IND: 'Indemnification',
    UNR: 'Unresolved'
  }
  
  const codeType = codeMap[parts[0]] || parts[0]
  return `${codeType} - ${parts.join(' ')}`
}
