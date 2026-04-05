export default function UploadProgress({ progress, fileName }) {
  return (
    <div className="flex-1 flex flex-col gap-4 animate-fade-in">
      <div>
        <p className="font-sans font-semibold text-xs text-surface-900 mb-1">
          Uploading:
        </p>
        <p className="font-mono text-[10px] text-surface-600 truncate">
          {fileName}
        </p>
      </div>

      <div className="flex flex-col gap-2">
        <div className="w-full h-1.5 bg-surface-200 rounded-full overflow-hidden">
          <div
            className="h-full bg-brand-500 rounded-full transition-all duration-300 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
        <p className="font-mono text-[10px] text-brand-600 text-right font-medium">
          {progress}%
        </p>
      </div>

      <p className="font-mono text-[10px] text-surface-500 text-center italic mt-2 animate-pulse">
        Extracting clauses & analyzing...
      </p>
    </div>
  )
}
