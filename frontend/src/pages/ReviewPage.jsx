import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import ReviewSummary from '../components/review/ReviewSummary'
import ClauseReviewCard from '../components/review/ClauseReviewCard'
import { downloadReport } from '../services/api'
import { useReviewStore } from '../store/useReviewStore'

export default function ReviewPage() {
  const navigate = useNavigate()
  const reviewStore = useReviewStore()
  const [isDownloading, setIsDownloading] = useState(false)

  const handleDownloadReport = async () => {
    if (!reviewStore.reviewResults || reviewStore.reviewResults.length === 0) return
    setIsDownloading(true)

    try {
      const payload = {
        review_results: reviewStore.reviewResults.map((result) => ({
          clause_text: result.clause_text,
          analysis: result.analysis,
        })),
        risk_summary: reviewStore.riskSummary,
        total_clauses: reviewStore.reviewResults.length,
        filename: reviewStore.uploadedFile?.name?.replace(/\.[^.]+$/, '') || 'nda_review_report',
      }

      const blob = await downloadReport(payload)
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `${payload.filename}-review.pdf`
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Download report failed:', error)
      alert('Report download failed. Please try again.')
    } finally {
      setIsDownloading(false)
    }
  }

  if (!reviewStore.reviewResults || reviewStore.reviewResults.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center bg-surface-50 animate-fade-in">
        <div className="text-center">
          <div className="w-16 h-16 rounded-full bg-brand-50 flex items-center justify-center mx-auto mb-5 text-2xl shadow-sm text-brand-600">
            📋
          </div>
          <p className="text-2xl font-bold text-surface-900 mb-2 tracking-tight">
            No review results available
          </p>
          <p className="text-sm font-mono text-surface-800 opacity-60 mb-6">
            Upload a contract from the Analysis page to begin
          </p>
          <button
            onClick={() => navigate('/analysis')}
            className="btn-primary"
          >
            Back to Analysis
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="flex-1 flex flex-col bg-surface-50 h-full animate-slide-up">
      {/* Top Bar */}
      <div className="flex justify-between items-center px-6 py-4 border-b border-surface-200 bg-white shadow-sm z-10">
        <button
          onClick={() => navigate('/analysis')}
          className="btn-ghost !py-1.5 !px-3 font-mono !text-xs"
        >
          ← Back to Analysis
        </button>
        <button
          onClick={handleDownloadReport}
          disabled={isDownloading || !reviewStore.reviewResults.length}
          className="btn-primary !py-1.5 !px-3 font-mono !text-xs"
        >
          {isDownloading ? 'Generating report...' : 'Download Report'}
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-5xl mx-auto py-8 px-6">
          <ReviewSummary 
            riskSummary={reviewStore.riskSummary} 
            totalClauses={reviewStore.reviewResults.length}
            onDownload={handleDownloadReport}
            isDownloading={isDownloading}
          />

          <div className="mt-8">
            {reviewStore.isReviewing ? (
              <div className="flex items-center justify-center p-12">
                <div className="text-center">
                  <div className="w-12 h-12 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin mx-auto mb-4" />
                  <p className="font-mono text-sm text-surface-800 opacity-60">
                    Reviewing clause {Math.floor(Math.random() * reviewStore.reviewResults.length) + 1} of {reviewStore.reviewResults.length}...
                  </p>
                </div>
              </div>
            ) : (
              <div className="flex flex-col gap-4">
                {reviewStore.reviewResults.map((result, idx) => (
                  <ClauseReviewCard key={idx} result={result} index={idx} />
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
