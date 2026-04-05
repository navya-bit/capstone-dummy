import { useState, useRef } from 'react'
import { Upload } from 'lucide-react'
import UploadProgress from './UploadProgress'

export default function ContractUpload({ onUpload, onReview, isUploading, isReviewing, uploadProgress, extractedClauses }) {
  const [isDragOver, setIsDragOver] = useState(false)
  const [fileName, setFileName] = useState('')
  const [fileSize, setFileSize] = useState(0)
  const [uploadError, setUploadError] = useState('')
  const fileInputRef = useRef(null)

  const handleDragOver = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(true)
  }

  const handleDragLeave = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(false)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(false)
    
    const files = e.dataTransfer.files
    if (files.length > 0) {
      handleFile(files[0])
    }
  }

  const handleFileInput = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFile(e.target.files[0])
    }
  }

  const handleFile = (file) => {
    const validTypes = ['application/pdf', 'text/plain']
    const extension = file.name.split('.').pop().toLowerCase()
    if (!validTypes.includes(file.type) && !['pdf', 'txt'].includes(extension)) {
      setUploadError('Only PDF and TXT files are supported')
      return
    }

    setUploadError('')
    setFileName(file.name)
    setFileSize(file.size)
    onUpload(file)
  }

  return (
    <div className="w-[280px] shrink-0 border-l border-surface-200 bg-surface-50 flex flex-col p-5 hidden md:flex">
      <h2 className="font-mono text-[10px] font-bold tracking-widest uppercase text-surface-500 mb-4">
        Upload Contract
      </h2>
      
      {!isUploading && !extractedClauses.length ? (
        <>
          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`flex-1 border-2 border-dashed rounded-xl flex flex-col items-center justify-center gap-3 p-6 cursor-pointer transition-all duration-200 min-h-[180px]
              ${isDragOver 
                ? 'border-brand-500 bg-brand-50' 
                : 'border-surface-300 hover:border-brand-400 hover:bg-white bg-surface-50'}`}
          >
            <Upload 
              size={24} 
              className={`transition-colors duration-200 ${isDragOver ? 'text-brand-600' : 'text-surface-400'}`} 
            />
            <p className="font-mono text-xs text-surface-600 text-center leading-relaxed">
              Drag and drop your contract<br/>
              <span className="text-brand-600 font-medium pb-0.5 border-b border-brand-200">or click to browse</span>
            </p>
            <span className="text-[10px] tracking-widest uppercase text-surface-400">
              PDF · TXT
            </span>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            onChange={handleFileInput}
            accept=".pdf,.txt"
            className="hidden"
          />

          {uploadError && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-600 font-mono text-xs">
              {uploadError}
            </div>
          )}
        </>
      ) : isUploading ? (
        <>
          <UploadProgress progress={uploadProgress} fileName={fileName} />
        </>
      ) : extractedClauses.length > 0 ? (
        <div className="flex flex-col h-full animate-fade-in">
          <div className="bg-emerald-50 border border-emerald-200 rounded-lg p-3 mb-4">
            <div className="text-emerald-700 font-sans font-semibold text-xs flex items-center gap-1.5">
              <span>✓</span> Upload Successful
            </div>
            <div className="text-emerald-600 text-[10px] mt-1 font-mono">
              {extractedClauses.length} clauses extracted
            </div>
          </div>

          <div className="flex-1 overflow-y-auto mb-4">
            <div className="font-mono text-[10px] font-bold text-surface-500 mb-2 uppercase tracking-wider">
              Extracted Clauses:
            </div>
            <div className="flex flex-col gap-2">
              {extractedClauses.slice(0, 5).map((clause, idx) => (
                <div key={idx} className="text-[10px] bg-white p-2.5 rounded-lg text-surface-700 border border-surface-200 font-mono shadow-sm">
                  {clause.substring(0, 70)}...
                </div>
              ))}
              {extractedClauses.length > 5 && (
                <div className="text-[10px] text-surface-500 italic mt-1 text-center font-mono">
                  +{extractedClauses.length - 5} more clauses
                </div>
              )}
            </div>
          </div>

          <button
            onClick={onReview}
            disabled={isReviewing}
            className="w-full bg-brand-600 text-white py-3 px-4 rounded-lg font-sans font-semibold text-sm transition-all hover:bg-brand-700 hover:shadow-md hover:-translate-y-0.5 active:translate-y-0 disabled:opacity-75 disabled:cursor-not-allowed"
          >
            {isReviewing ? (
              <span className="flex items-center justify-center gap-2">
                <span className="w-4 h-4 border-2 border-white/20 border-t-white rounded-full animate-spin"></span>
                Analyzing... (May take 1-2 mins)
              </span>
            ) : 'Start Full Review'}
          </button>
        </div>
      ) : null}
    </div>
  )
}
