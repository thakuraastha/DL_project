import { useState, lazy, Suspense } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import Header          from './components/Header'
import Hero            from './components/Hero'
import ImageUpload     from './components/ImageUpload'
import YouTubeInput    from './components/YouTubeInput'
import CompareMonuments from './components/CompareMonuments'
import Results         from './components/Results'
import Footer          from './components/Footer'
import ChatBot         from './components/ChatBot'
import HeritageQuiz    from './components/HeritageQuiz'
import VirtualTour     from './components/VirtualTour'
import HeritageTimeline from './components/HeritageTimeline'
import TravelPlanner   from './components/TravelPlanner'

const MonumentSearch = lazy(() => import('./components/MonumentSearch'))

const TABS = [
  { id: 'image',    label: '📸 Image Analysis',   desc: 'Upload a monument photo',        color: 'var(--gold)' },
  { id: 'youtube',  label: '🎬 Video Analysis',    desc: 'Analyze heritage videos',         color: 'var(--teal-lt)' },
  { id: 'compare',  label: '⚖️ Compare',           desc: 'Side-by-side AI comparison',     color: '#F08080' },
  { id: 'quiz',     label: '🧠 Heritage Quiz',     desc: 'Test your knowledge',             color: '#74C69D' },
  { id: 'tour',     label: '🎭 Virtual Tour',      desc: 'Immersive storytelling',          color: '#C084FC' },
  { id: 'timeline', label: '⏳ Timeline',          desc: 'Historical journey',              color: 'var(--amber)' },
  { id: 'planner',  label: '🗺️ Travel Planner',   desc: 'AI trip itinerary',              color: 'var(--jade-lt)' },
]

function LoadingSpinner() {
  return (
    <div className="flex items-center justify-center py-16">
      <div className="w-10 h-10 border-2 border-[rgba(212,175,55,0.2)] border-t-[var(--gold)] rounded-full animate-spin" />
    </div>
  )
}

export default function App() {
  const [tab,          setTab]          = useState('image')
  const [results,      setResults]      = useState(null)
  const [loading,      setLoading]      = useState(false)
  const [searchOpen,   setSearchOpen]   = useState(false)

  const monumentContext = results?.specific_monument || results?.monument_name
    || results?.primary_monument?.primary_monument || null

  const handleTabChange = (id) => {
    setTab(id)
    setResults(null)
  }

  const activeTabCfg = TABS.find(t => t.id === tab)

  return (
    <div className="min-h-screen flex flex-col" style={{ background: 'var(--royal-deep)' }}>
      <Header onSearchOpen={() => setSearchOpen(true)} />

      {/* Search overlay */}
      <AnimatePresence>
        {searchOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-[100] flex items-start justify-center pt-20 px-4"
            style={{ background: 'rgba(0,0,0,0.85)', backdropFilter: 'blur(8px)' }}
            onClick={(e) => { if (e.target === e.currentTarget) setSearchOpen(false) }}>
            <motion.div
              initial={{ opacity: 0, y: -20, scale: 0.96 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -20, scale: 0.96 }}
              className="w-full max-w-2xl rounded-2xl p-6"
              style={{ background: 'linear-gradient(135deg, #1A1F3A, #141830)', border: '1px solid rgba(212,175,55,0.3)', boxShadow: '0 24px 80px rgba(0,0,0,0.8)' }}>
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-black gradient-gold">Search Heritage Monuments</h3>
                <button onClick={() => setSearchOpen(false)}
                  className="w-8 h-8 rounded-lg flex items-center justify-center text-base font-bold transition-all hover:bg-[rgba(212,175,55,0.1)]"
                  style={{ color: 'var(--ivory-dim)' }}>✕</button>
              </div>
              <Suspense fallback={<LoadingSpinner />}>
                <MonumentSearch onClose={() => setSearchOpen(false)} />
              </Suspense>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <main className="flex-grow">
        <Hero onSearchOpen={() => setSearchOpen(true)} />

        <div className="container mx-auto px-4 py-12">

          {/* Tab navigation */}
          <div className="mb-10">
            {/* Primary tabs */}
            <div className="flex justify-center gap-2 mb-2 flex-wrap">
              {TABS.slice(0, 3).map(t => (
                <button
                  key={t.id}
                  onClick={() => handleTabChange(t.id)}
                  className={`tab-btn flex flex-col items-center gap-0.5 px-5 py-3 ${tab === t.id ? 'active' : ''}`}
                  style={tab === t.id ? { borderColor: t.color + '80', color: t.color } : {}}>
                  <span className="text-sm font-bold">{t.label}</span>
                  <span className="text-[10px] font-normal opacity-60">{t.desc}</span>
                </button>
              ))}
            </div>
            {/* Secondary tabs */}
            <div className="flex justify-center gap-2 flex-wrap">
              {TABS.slice(3).map(t => (
                <button
                  key={t.id}
                  onClick={() => handleTabChange(t.id)}
                  className={`tab-btn flex flex-col items-center gap-0.5 px-4 py-2.5 text-sm ${tab === t.id ? 'active' : ''}`}
                  style={tab === t.id ? { borderColor: t.color + '80', color: t.color } : {}}>
                  <span className="text-sm font-bold">{t.label}</span>
                  <span className="text-[10px] font-normal opacity-60">{t.desc}</span>
                </button>
              ))}
            </div>

            {/* Active tab indicator */}
            {activeTabCfg && (
              <motion.div
                key={tab}
                initial={{ opacity: 0, y: -4 }}
                animate={{ opacity: 1, y: 0 }}
                className="flex justify-center mt-3">
                <div className="flex items-center gap-2 px-4 py-1.5 rounded-full"
                  style={{ background: `${activeTabCfg.color}10`, border: `1px solid ${activeTabCfg.color}30` }}>
                  <span className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: activeTabCfg.color }} />
                  <span className="text-xs font-bold" style={{ color: activeTabCfg.color }}>
                    {activeTabCfg.label} — {activeTabCfg.desc}
                  </span>
                </div>
              </motion.div>
            )}
          </div>

          {/* Tab content */}
          <AnimatePresence mode="wait">
            <motion.div
              key={tab}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              transition={{ duration: 0.25 }}>

              {tab === 'image' && (
                <>
                  <ImageUpload setResults={setResults} loading={loading} setLoading={setLoading} />
                  {results && <Results results={results} type="image" />}
                </>
              )}

              {tab === 'youtube' && (
                <>
                  <YouTubeInput setResults={setResults} loading={loading} setLoading={setLoading} />
                  {results && <Results results={results} type="youtube" />}
                </>
              )}

              {tab === 'compare' && <CompareMonuments />}

              {tab === 'quiz' && <HeritageQuiz />}

              {tab === 'tour' && <VirtualTour />}

              {tab === 'timeline' && <HeritageTimeline />}

              {tab === 'planner' && <TravelPlanner />}

            </motion.div>
          </AnimatePresence>
        </div>
      </main>

      <Footer />
      <ChatBot monumentContext={monumentContext} />
    </div>
  )
}
