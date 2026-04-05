import { useState, useCallback } from 'react'
import { getContractMetadata } from '../../services/api'
import ContractMetadataPanel from './ContractMetadataPanel'

export default function ContractLink({ contractId }) {
  const [isExpanded, setIsExpanded] = useState(false)
  const [metadata, setMetadata] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [cached, setCached] = useState({})

  const handleClick = useCallback(async () => {
    if (isExpanded) {
      setIsExpanded(false)
      return
    }

    // Use cached data if available
    if (cached[contractId]) {
      setMetadata(cached[contractId])
      setIsExpanded(true)
      return
    }

    setIsLoading(true)
    setError(null)
    
    try {
      const data = await getContractMetadata(contractId)
      setMetadata(data)
      setCached(prev => ({ ...prev, [contractId]: data }))
      setIsExpanded(true)
    } catch (err) {
      setError('Contract not found')
      console.error('Error fetching contract:', err)
    } finally {
      setIsLoading(false)
    }
  }, [contractId, isExpanded, cached])

  return (
    <div className="mt-2">
      <button
        onClick={handleClick}
        className="font-mono text-xs text-brand-600 bg-transparent border-none cursor-pointer hover:underline underline-offset-4 flex items-center gap-1.5 p-0 transition-opacity opacity-90 hover:opacity-100 disabled:opacity-50"
        disabled={isLoading}
      >
        {isLoading && (
          <span className="inline-block w-3.5 h-3.5 border-2 border-brand-600 border-t-transparent rounded-full animate-spin" />
        )}
        <span className="text-[10px]">{isExpanded ? '▾' : '▸'}</span>
        {contractId}
      </button>
      
      {error && (
        <div className="font-mono text-[11px] text-red-500 mt-2">
          {error}
        </div>
      )}
      
      {isExpanded && metadata && (
        <div className="border-l-[3px] border-brand-500 bg-brand-50 p-4 mt-2 rounded-r-lg shadow-sm animate-fade-in">
          <ContractMetadataPanel metadata={metadata} onClose={() => setIsExpanded(false)} />
        </div>
      )}
    </div>
  )
}
