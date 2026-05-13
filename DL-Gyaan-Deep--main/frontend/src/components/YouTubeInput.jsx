import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const STAGES = [
  { id: 'metadata',  label: 'Fetching metadata',      icon: '📋' },
  { id: 'validating',label: 'Validating heritage',     icon: '🔍' },
  { id: 'download',  label: 'Downloading video',       icon: '⬇️' },
  { id: 'frames',    label: 'Extracting frames',       icon: '🎞️' },
  { id: 'ml',        label: 'Deep Learning analysis',  icon: '🧠' },
  { id: 'ai',        label: 'AI insights generation',  icon: '✨' },
]

export default function YouTubeInput({ setResults, loading, setLoading }) {
  const [url,         setUrl]         = useState('')
  const [error,       setError]       = useState(null)
  const [notHeritage, setNotHeritage] = useState(null)
  const [stageIdx,    setStageIdx]    = useState(0)

  const getVideoId = (u) => {
    if (!u) return null
    // Standard: ?v=VIDEO_ID
    let m = u.match(/[?&]v=([^#&?]{11})/)
    if (m) return m[1]
    // Short URL: youtu.be/VIDEO_ID
    m = u.match(/youtu\.be\/([^#&?]{11})/)
    if (m) return m[1]
    // YouTube Shorts: /shorts/VIDEO_ID
    m = u.match(/\/shorts\/([^#&?]{11})/)
    if (m) return m[1]
    // Embed: /embed/VIDEO_ID
    m = u.match(/\/embed\/([^#&?]{11})/)
    if (m) return m[1]
    return null
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!url.trim())      { setError('Please enter a YouTube URL'); return }
    if (!getVideoId(url)) { setError('Invalid YouTube URL. Please check and try again.'); return }

    setLoading(true)
    setError(null)
    setNotHeritage(null)
    setResults(null)
    setStageIdx(0)

    // Simulate stage progression — faster for Shorts
    const isShorts = url.includes('/shorts/')
    const stageInterval = isShorts ? 8000 : 15000
    const stageTimer = setInterval(() => {
      setStageIdx(prev => Math.min(prev + 1, STAGES.length - 1))
    }, stageInterval)

    try {
      const params = new URLSearchParams({
        youtube_url:          url.trim(),
        fps:                  '1',
        max_frames:           '90',
        confidence_threshold: '0.15',
        video_title:          '',
      })

      const res = await fetch('http://localhost:8000/process-youtube', {
        method:  'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body:    params.toString(),
      })

      clearInterval(stageTimer)

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }))
        if (res.status === 422 && err.detail?.error_type === 'not_indian_heritage') {
          setNotHeritage(err.detail)
          return
        }
        throw new Error(typeof err.detail === 'string' ? err.detail : JSON.stringify(err.detail))
      }

      const data = await res.json()
      setResults(data)
    } catch (e) {
      setError(e.message || 'Failed to process video. Please try again.')
    } finally {
      clearInterval(stageTimer)
      setLoading(false)
      setStageIdx(0)
    }
  }

  const videoId = getVideoId(url)

  return (
    <div className="max-w-4xl mx-auto">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="card">
        <form onSubmit={handleSubmit} className="space-y-5">

          {/* URL input */}
          <div>
            <label className="block text-sm font-bold mb-2" style={{ color: 'var(--gold)' }}>
              🎬 YouTube Video URL
            </label>
            <div className="flex gap-3">
              <input
                type="text"
                value={url}
                onChange={e => setUrl(e.target.value)}
                placeholder="https://www.youtube.com/watch?v=..."
                className="input-royal flex-1"
                disabled={loading}
              />
              <button type="submit" disabled={loading || !url.trim()} className="btn-gold flex-shrink-0 disabled:opacity-40 disabled:cursor-not-allowed">
                {loading ? (
                  <span className="flex items-center gap-2">
                    <span className="w-4 h-4 border-2 border-[#0D1020] border-t-transparent rounded-full animate-spin" />
                    Processing…
                  </span>
                ) : '▶ Analyze'}
              </button>
            </div>
          </div>

          {/* Video preview */}
          {videoId && !loading && (
            <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}
              className="aspect-video rounded-xl overflow-hidden shadow-[0_8px_32px_rgba(0,0,0,0.5)] border border-[rgba(212,175,55,0.25)]">
              <iframe width="100%" height="100%"
                src={`https://www.youtube.com/embed/${videoId}`}
                title="YouTube preview" frameBorder="0"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowFullScreen />
            </motion.div>
          )}

          {/* Loading — multi-stage */}
          {loading && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
              className="py-8 px-6 rounded-xl text-center"
              style={{ background: 'rgba(26,31,58,0.8)', border: '1px solid rgba(212,175,55,0.2)' }}>
              <div className="relative w-20 h-20 mx-auto mb-5">
                <div className="absolute inset-0 rounded-full border-4 border-[rgba(212,175,55,0.1)]" />
                <div className="absolute inset-0 rounded-full border-4 border-t-[var(--gold)] border-r-transparent border-b-transparent border-l-transparent animate-spin" />
                <div className="absolute inset-3 rounded-full border-2 border-t-[var(--teal-lt)] border-r-transparent border-b-transparent border-l-transparent animate-spin" style={{ animationDirection: 'reverse', animationDuration: '0.7s' }} />
                <div className="absolute inset-0 flex items-center justify-center text-2xl">🎬</div>
              </div>
              <p className="text-lg font-bold mb-1" style={{ color: 'var(--gold)' }}>
                {STAGES[stageIdx]?.icon} {STAGES[stageIdx]?.label}…
              </p>
              <p className="text-sm font-medium mb-5" style={{ color: 'var(--ivory-muted)' }}>
                {url.includes('/shorts/')
                  ? 'Shorts video — usually completes in 30–60 seconds'
                  : 'This may take 1–3 minutes depending on video length'}
              </p>
              {/* Stage dots */}
              <div className="flex items-center justify-center gap-1.5">
                {STAGES.map((s, i) => (
                  <div key={i} className="flex items-center gap-1.5">
                    <div className={`rounded-full transition-all duration-500 ${
                      i < stageIdx  ? 'w-2 h-2 bg-[var(--jade-lt)]' :
                      i === stageIdx ? 'w-3 h-3 bg-[var(--gold)] shadow-[0_0_8px_rgba(212,175,55,0.6)]' :
                      'w-2 h-2 bg-[rgba(212,175,55,0.2)]'
                    }`} />
                    {i < STAGES.length - 1 && (
                      <div className={`h-px w-4 transition-all ${i < stageIdx ? 'bg-[var(--jade-lt)]' : 'bg-[rgba(212,175,55,0.15)]'}`} />
                    )}
                  </div>
                ))}
              </div>
            </motion.div>
          )}

          {/* Not heritage rejection */}
          <AnimatePresence>
            {notHeritage && (
              <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0 }}
                className="p-5 rounded-xl" style={{ background: 'rgba(139,26,26,0.12)', border: '1px solid rgba(178,34,34,0.35)' }}>
                <div className="flex items-start gap-4 mb-4">
                  <div className="w-12 h-12 rounded-xl flex items-center justify-center text-2xl flex-shrink-0"
                    style={{ background: 'rgba(139,26,26,0.2)', border: '1px solid rgba(178,34,34,0.4)' }}>🚫</div>
                  <div>
                    <p className="text-base font-black" style={{ color: '#F08080' }}>Not Indian Heritage Content</p>
                    <p className="text-sm font-medium mt-0.5" style={{ color: 'var(--ivory-muted)' }}>
                      This video does not belong to the class of Indian Heritage or Monuments
                    </p>
                  </div>
                </div>

                {notHeritage.video_title && (
                  <div className="p-3 rounded-lg mb-3" style={{ background: 'rgba(13,16,32,0.6)', border: '1px solid rgba(178,34,34,0.2)' }}>
                    <p className="text-[10px] font-bold uppercase tracking-widest mb-1" style={{ color: '#F08080' }}>Detected Title</p>
                    <p className="text-sm font-semibold" style={{ color: 'var(--ivory-muted)' }}>"{notHeritage.video_title}"</p>
                  </div>
                )}

                <div className="p-3 rounded-lg mb-4" style={{ background: 'rgba(139,26,26,0.1)', border: '1px solid rgba(178,34,34,0.2)' }}>
                  <p className="text-[10px] font-bold uppercase tracking-widest mb-1" style={{ color: '#F08080' }}>Reason</p>
                  <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{notHeritage.reason}</p>
                </div>

                <div className="p-3 rounded-lg mb-4" style={{ background: 'rgba(212,175,55,0.05)', border: '1px solid rgba(212,175,55,0.15)' }}>
                  <p className="text-xs font-bold mb-2" style={{ color: 'var(--gold)' }}>💡 This system accepts:</p>
                  <div className="grid grid-cols-2 gap-1.5">
                    {['🏰 Forts & Citadels','🛕 Temples & Shrines','🏯 Palaces','🗿 Archaeological Sites',
                      '🪨 Caves & Rock-cut','🌊 Ghats & Stepwells','🏛️ Museums','🌿 UNESCO Sites'].map((item, i) => (
                      <span key={i} className="text-xs font-medium" style={{ color: 'var(--ivory-muted)' }}>{item}</span>
                    ))}
                  </div>
                </div>

                <button onClick={() => { setNotHeritage(null); setUrl('') }} className="btn-outline-gold w-full text-sm">
                  🔄 Try a Different Video
                </button>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Error */}
          <AnimatePresence>
            {error && (
              <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
                className="p-4 rounded-xl" style={{ background: 'rgba(139,26,26,0.12)', border: '1px solid rgba(178,34,34,0.35)' }}>
                <p className="font-bold text-[#F08080]">⚠️ Error</p>
                <p className="text-sm mt-1 font-medium" style={{ color: 'var(--ivory-muted)' }}>{error}</p>
                <p className="text-xs mt-2" style={{ color: 'var(--ivory-dim)' }}>
                  Make sure yt-dlp is installed: <code className="px-1.5 py-0.5 rounded text-[#F08080]" style={{ background: 'rgba(139,26,26,0.2)' }}>pip install yt-dlp</code>
                </p>
              </motion.div>
            )}
          </AnimatePresence>
        </form>

        {/* How it works */}
        <div className="mt-8 pt-6 border-t border-[rgba(212,175,55,0.1)]">
          <p className="text-sm font-bold mb-4" style={{ color: 'var(--gold)' }}>How it works:</p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {[
              { n: '1', t: 'Paste URL',    d: 'Any YouTube video about Indian heritage monuments', color: 'var(--gold)' },
              { n: '2', t: 'AI Analysis',  d: 'Downloads, extracts frames, runs deep learning + AI', color: 'var(--teal-lt)' },
              { n: '3', t: 'Get Insights', d: 'Monument journey, scene analysis, historical facts', color: 'var(--jade-lt)' },
            ].map((s, i) => (
              <div key={i} className="flex items-start gap-3">
                <div className="w-8 h-8 rounded-full flex items-center justify-center text-sm font-black flex-shrink-0"
                  style={{ background: `${s.color}20`, border: `1px solid ${s.color}50`, color: s.color }}>
                  {s.n}
                </div>
                <div>
                  <h4 className="text-sm font-bold" style={{ color: s.color }}>{s.t}</h4>
                  <p className="text-xs mt-0.5 font-medium" style={{ color: 'var(--ivory-muted)' }}>{s.d}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </motion.div>
    </div>
  )
}
