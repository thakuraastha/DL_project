import { useState, useCallback, useRef } from 'react'
import { useDropzone } from 'react-dropzone'
import { motion, AnimatePresence } from 'framer-motion'

const TIPS = [
  { icon: '🖼️', title: 'Clear Photo',    desc: 'Use a well-lit, clear photo of the monument' },
  { icon: '📐', title: 'Full View',      desc: 'Capture the entire structure or distinctive features' },
  { icon: '✨', title: 'Best Results',   desc: 'Avoid blurry, heavily filtered, or cropped images' },
  { icon: '💡', title: 'Add a Hint',     desc: 'Optionally type the monument name for higher accuracy' },
]

const STAGES = [
  { id: 'uploading', text: 'Uploading image…',           sub: 'Sending to AI server',                                    color: 'var(--teal-lt)' },
  { id: 'analyzing', text: 'Deep Learning Analysis…',    sub: 'ML model predicting monument category from image',        color: 'var(--gold)'    },
  { id: 'enriching', text: 'AI Identification…',         sub: 'Groq LLaMA identifying specific monument + fetching history', color: '#74C69D'   },
]

export default function ImageUpload({ setResults, loading, setLoading }) {
  const [preview,     setPreview]     = useState(null)
  const [error,       setError]       = useState(null)
  const [stage,       setStage]       = useState('')
  const [contextHint, setContextHint] = useState('')
  const [fileName,    setFileName]    = useState('')
  const [fileSize,    setFileSize]    = useState(0)

  // Refs to avoid stale closures
  const setResultsRef  = useRef(setResults)
  const setLoadingRef  = useRef(setLoading)
  setResultsRef.current = setResults
  setLoadingRef.current = setLoading

  const handleUpload = useCallback(async (file, hint = '') => {
    setLoadingRef.current(true)
    setError(null)
    setResultsRef.current(null)
    setStage('uploading')

    try {
      const fd = new FormData()
      fd.append('file', file)
      fd.append('include_info', 'true')
      fd.append('include_similar', 'true')
      fd.append('context_hint', hint || '')

      setStage('analyzing')
      const res = await fetch('http://localhost:8000/predict', { method: 'POST', body: fd })

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }))
        throw new Error(err.detail || `HTTP ${res.status}`)
      }

      setStage('enriching')
      const data = await res.json()
      setResultsRef.current(data)
    } catch (e) {
      setError(e.message || 'Failed to process image. Please try again.')
    } finally {
      setLoadingRef.current(false)
      setStage('')
    }
  }, [])

  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    if (rejectedFiles?.length > 0) {
      const reason = rejectedFiles[0]?.errors?.[0]?.message || 'Invalid file'
      setError(`File rejected: ${reason}`)
      return
    }
    const file = acceptedFiles[0]
    if (!file) return

    setFileName(file.name)
    setFileSize(file.size)

    const reader = new FileReader()
    reader.onload = () => setPreview(reader.result)
    reader.readAsDataURL(file)
    handleUpload(file, contextHint)
  }, [handleUpload, contextHint])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpg', '.jpeg', '.png', '.webp'] },
    multiple: false,
    maxSize: 15 * 1024 * 1024,  // 15MB
  })

  const currentStage = STAGES.find(s => s.id === stage)
  const stageIndex   = STAGES.findIndex(s => s.id === stage)

  const formatSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / 1024 / 1024).toFixed(1) + ' MB'
  }

  const resetUpload = () => {
    setPreview(null)
    setError(null)
    setFileName('')
    setFileSize(0)
    setResultsRef.current(null)
  }

  return (
    <div className="max-w-4xl mx-auto">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="card">

        {/* Optional context hint */}
        <div className="mb-5">
          <label className="block text-sm font-bold mb-2" style={{ color: 'var(--gold)' }}>
            💡 Optional: Monument Name Hint
            <span className="ml-2 text-xs font-normal" style={{ color: 'var(--ivory-dim)' }}>
              (helps AI identify the monument more accurately)
            </span>
          </label>
          <input
            type="text"
            value={contextHint}
            onChange={e => setContextHint(e.target.value)}
            placeholder="e.g. Taj Mahal, Mehrangarh Fort, Konark Sun Temple…"
            className="input-royal w-full"
            disabled={loading}
          />
        </div>

        {/* Drop zone */}
        <div
          {...getRootProps()}
          className={`relative border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all duration-300 ${
            isDragActive
              ? 'border-[var(--gold)] bg-[rgba(212,175,55,0.06)] scale-[1.01]'
              : 'border-[rgba(212,175,55,0.25)] hover:border-[rgba(212,175,55,0.5)] hover:bg-[rgba(212,175,55,0.03)]'
          }`}
        >
          <input {...getInputProps()} />

          <AnimatePresence mode="wait">
            {loading ? (
              <motion.div key="loading" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                className="flex flex-col items-center gap-4">
                {/* Animated loader */}
                <div className="relative w-20 h-20">
                  <div className="absolute inset-0 rounded-full border-4 border-[rgba(212,175,55,0.15)]" />
                  <div className="absolute inset-0 rounded-full border-4 border-t-[var(--gold)] border-r-transparent border-b-transparent border-l-transparent animate-spin" />
                  <div className="absolute inset-3 rounded-full border-2 border-t-[var(--teal-lt)] border-r-transparent border-b-transparent border-l-transparent animate-spin"
                    style={{ animationDirection: 'reverse', animationDuration: '0.8s' }} />
                  <div className="absolute inset-0 flex items-center justify-center text-2xl">🏛️</div>
                </div>
                <div className="text-center">
                  <p className="text-lg font-bold" style={{ color: currentStage?.color || 'var(--gold)' }}>
                    {currentStage?.text || 'Processing…'}
                  </p>
                  <p className="text-sm mt-1 font-medium" style={{ color: 'var(--ivory-muted)' }}>
                    {currentStage?.sub || ''}
                  </p>
                </div>
                {/* Stage progress dots */}
                <div className="flex items-center gap-2 mt-1">
                  {STAGES.map((s, i) => (
                    <div key={s.id} className="flex items-center gap-2">
                      <div className={`rounded-full transition-all duration-300 ${
                        stage === s.id
                          ? 'w-3 h-3 shadow-[0_0_8px_rgba(212,175,55,0.6)]'
                          : stageIndex > i ? 'w-2.5 h-2.5' : 'w-2 h-2'
                      }`}
                        style={{
                          background: stage === s.id ? s.color : stageIndex > i ? '#74C69D' : 'rgba(212,175,55,0.2)',
                        }} />
                      {i < STAGES.length - 1 && (
                        <div className="w-8 h-px transition-all"
                          style={{ background: stageIndex > i ? '#74C69D' : 'rgba(212,175,55,0.2)' }} />
                      )}
                    </div>
                  ))}
                </div>
              </motion.div>

            ) : preview ? (
              <motion.div key="preview" initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }}
                className="flex flex-col items-center gap-3">
                <img src={preview} alt="Preview"
                  className="max-h-64 rounded-xl shadow-[0_8px_32px_rgba(0,0,0,0.5)] border border-[rgba(212,175,55,0.3)]"
                  style={{ objectFit: 'contain' }} />
                <div className="flex items-center gap-3 flex-wrap justify-center">
                  <p className="text-sm font-semibold" style={{ color: 'var(--jade-lt)' }}>
                    ✅ Analysed — results below
                  </p>
                  {fileName && (
                    <span className="text-xs font-medium px-2 py-0.5 rounded-full"
                      style={{ background: 'rgba(255,255,255,0.05)', color: 'var(--ivory-dim)', border: '1px solid rgba(255,255,255,0.08)' }}>
                      {fileName} · {formatSize(fileSize)}
                    </span>
                  )}
                </div>
                <button
                  onClick={(e) => { e.stopPropagation(); resetUpload() }}
                  className="text-xs font-semibold px-3 py-1.5 rounded-lg transition-all hover:scale-105"
                  style={{ background: 'rgba(212,175,55,0.1)', border: '1px solid rgba(212,175,55,0.25)', color: 'var(--gold)' }}>
                  🔄 Try Another Image
                </button>
              </motion.div>

            ) : (
              <motion.div key="empty" initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                className="flex flex-col items-center gap-4">
                <div className="text-6xl animate-float" style={{ filter: 'drop-shadow(0 0 16px rgba(212,175,55,0.3))' }}>
                  📸
                </div>
                <div>
                  <p className="text-xl font-bold mb-1" style={{ color: 'var(--ivory)' }}>
                    {isDragActive ? '📂 Drop it here!' : 'Drag & drop a monument image'}
                  </p>
                  <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                    or click to select from your computer
                  </p>
                </div>
                <div className="flex gap-2 flex-wrap justify-center">
                  <span className="badge-gold">JPG · JPEG · PNG · WEBP</span>
                  <span className="badge-teal">Max 15MB</span>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Error */}
        <AnimatePresence>
          {error && (
            <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
              className="mt-4 p-4 rounded-xl border border-[rgba(178,34,34,0.4)] bg-[rgba(139,26,26,0.15)]">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="font-bold text-[#F08080]">⚠️ Error</p>
                  <p className="text-sm mt-1 font-medium" style={{ color: 'var(--ivory-muted)' }}>{error}</p>
                  <p className="text-xs mt-2" style={{ color: 'var(--ivory-dim)' }}>
                    Make sure the backend is running at http://localhost:8000
                  </p>
                </div>
                <button onClick={() => setError(null)}
                  className="text-xs font-bold px-2 py-1 rounded-lg flex-shrink-0"
                  style={{ background: 'rgba(178,34,34,0.2)', color: '#F08080', border: '1px solid rgba(178,34,34,0.3)' }}>
                  ✕
                </button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Tips */}
        <div className="mt-8 pt-6 border-t border-[rgba(212,175,55,0.1)] grid grid-cols-2 md:grid-cols-4 gap-4">
          {TIPS.map((tip, i) => (
            <div key={i} className="flex items-start gap-3">
              <div className="w-9 h-9 rounded-lg flex items-center justify-center text-lg flex-shrink-0"
                style={{ background: 'rgba(212,175,55,0.08)', border: '1px solid rgba(212,175,55,0.2)' }}>
                {tip.icon}
              </div>
              <div>
                <h4 className="text-sm font-bold" style={{ color: 'var(--gold)' }}>{tip.title}</h4>
                <p className="text-xs mt-0.5 font-medium" style={{ color: 'var(--ivory-muted)' }}>{tip.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  )
}
