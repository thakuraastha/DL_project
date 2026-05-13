import { motion } from 'framer-motion'

const FEATURES = [
  { icon: '📸', title: 'Image Recognition',    desc: 'Upload any monument photo — AI identifies it instantly with deep learning',  color: '#D4AF37', bg: 'rgba(212,175,55,0.08)',  border: 'rgba(212,175,55,0.25)' },
  { icon: '🎬', title: 'Video Analysis',        desc: 'Analyze YouTube heritage videos frame-by-frame with scene detection',         color: '#2A9D8F', bg: 'rgba(42,157,143,0.08)', border: 'rgba(42,157,143,0.25)' },
  { icon: '🧠', title: 'Heritage Quiz',         desc: 'Test your knowledge with AI-generated quizzes on any monument',               color: '#74C69D', bg: 'rgba(116,198,157,0.08)', border: 'rgba(116,198,157,0.25)' },
  { icon: '🎭', title: 'Virtual Tour',          desc: 'Immersive AI storytelling — walk through monuments without leaving home',      color: '#C084FC', bg: 'rgba(192,132,252,0.08)', border: 'rgba(192,132,252,0.25)' },
  { icon: '⏳', title: 'Heritage Timeline',     desc: 'Explore the complete historical journey of any monument across centuries',     color: '#E8A020', bg: 'rgba(232,160,32,0.08)',  border: 'rgba(232,160,32,0.25)' },
  { icon: '🗺️', title: 'Travel Planner',       desc: 'AI-generated day-by-day heritage travel itineraries with local tips',         color: '#40916C', bg: 'rgba(64,145,108,0.08)',  border: 'rgba(64,145,108,0.25)' },
  { icon: '⚖️', title: 'Compare Monuments',    desc: 'Side-by-side AI comparison of any two Indian heritage monuments',             color: '#B22222', bg: 'rgba(178,34,34,0.08)',  border: 'rgba(178,34,34,0.25)' },
  { icon: '🤖', title: 'AI Heritage Guide',     desc: 'Chat with Virasat AI — your personal Indian heritage expert, 24/7',           color: '#2A9D8F', bg: 'rgba(42,157,143,0.08)', border: 'rgba(42,157,143,0.25)' },
]

const FLOATING = ['🕌', '🏯', '⛩️', '🛕', '🏰', '🗿', '🪷', '☸️']

const STATS = [
  { num: '145+',  label: 'Monument Categories', color: 'var(--gold)',    border: 'rgba(212,175,55,0.3)' },
  { num: '11K+',  label: 'Training Images',     color: 'var(--teal-lt)', border: 'rgba(42,157,143,0.3)' },
  { num: '75%+',  label: 'Top-5 Accuracy',      color: '#74C69D',        border: 'rgba(116,198,157,0.3)' },
  { num: '8',     label: 'AI Features',          color: '#C084FC',        border: 'rgba(192,132,252,0.3)' },
]

export default function Hero({ onSearchOpen }) {
  return (
    <section className="relative py-16 overflow-hidden heritage-pattern">

      {/* Floating background icons */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        {FLOATING.map((icon, i) => (
          <div key={i} className="absolute text-6xl opacity-[0.04] animate-float select-none"
            style={{
              left:              `${5 + i * 12}%`,
              top:               `${8 + (i % 3) * 28}%`,
              animationDelay:    `${i * 0.6}s`,
              animationDuration: `${4 + i * 0.4}s`,
            }}>
            {icon}
          </div>
        ))}
      </div>

      <div className="container mx-auto px-4 relative z-10">

        {/* Main title block */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, ease: 'easeOut' }}
          className="text-center mb-14"
        >
          {/* Badge */}
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.2 }}
            className="inline-flex items-center gap-2 mb-6 px-5 py-2 rounded-full border border-[rgba(212,175,55,0.3)] bg-[rgba(212,175,55,0.06)]"
          >
            <span className="w-2 h-2 rounded-full bg-[#74C69D] animate-pulse" />
            <span className="text-xs font-bold tracking-widest uppercase" style={{ color: 'var(--gold)' }}>
              AI-Powered Heritage Recognition · 8 Features
            </span>
          </motion.div>

          {/* Hindi headline */}
          <h2
            className="text-5xl md:text-7xl font-black font-hindi mb-3 gradient-gold"
            style={{ textShadow: '0 0 40px rgba(212,175,55,0.2)', lineHeight: 1.2 }}
          >
            भारत की विरासत
          </h2>
          <p className="text-xl md:text-2xl font-serif font-bold mb-2" style={{ color: 'var(--ivory-muted)' }}>
            Discover India's Timeless Heritage
          </p>

          {/* Sacred quote */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.5 }}
            className="max-w-2xl mx-auto mt-6 mb-8 p-5 rounded-xl border border-[rgba(212,175,55,0.2)] bg-[rgba(212,175,55,0.04)]"
          >
            <p className="font-hindi text-lg font-bold" style={{ color: 'var(--gold-light)', textShadow: '0 0 12px rgba(212,175,55,0.2)' }}>
              "भारत की संस्कृति और विरासत विश्व की सबसे प्राचीन और समृद्ध है"
            </p>
            <p className="text-sm mt-2 font-semibold" style={{ color: 'var(--ivory-dim)' }}>
              India's culture and heritage is the world's most ancient and prosperous
            </p>
          </motion.div>

          {/* Search CTA */}
          {onSearchOpen && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.6 }}
              className="flex justify-center mb-8"
            >
              <button
                onClick={onSearchOpen}
                className="flex items-center gap-3 px-6 py-3 rounded-xl transition-all hover:scale-105 hover:shadow-[0_0_24px_rgba(212,175,55,0.2)]"
                style={{
                  background: 'rgba(26,31,58,0.8)',
                  border: '1.5px solid rgba(212,175,55,0.3)',
                  color: 'var(--ivory-dim)',
                  minWidth: '320px',
                }}>
                <span className="text-lg">🔍</span>
                <span className="text-sm font-medium flex-1 text-left">Search any monument, dynasty, or style…</span>
                <span className="text-xs font-bold px-2 py-0.5 rounded"
                  style={{ background: 'rgba(212,175,55,0.1)', border: '1px solid rgba(212,175,55,0.2)', color: 'var(--gold)' }}>
                  Enter
                </span>
              </button>
            </motion.div>
          )}

          {/* Stats row */}
          <div className="flex justify-center gap-4 flex-wrap">
            {STATS.map((s, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 + i * 0.1 }}
                whileHover={{ scale: 1.08, y: -4 }}
                className="stat-card min-w-[110px]"
                style={{ borderColor: s.border }}
              >
                <div className="text-3xl font-black" style={{ color: s.color }}>{s.num}</div>
                <div className="text-xs font-semibold mt-1" style={{ color: 'var(--ivory-dim)' }}>{s.label}</div>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Feature cards — 2 rows of 4 */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {FEATURES.map((f, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 + i * 0.07 }}
              whileHover={{ y: -8, scale: 1.03 }}
              className="rounded-xl p-4 text-center cursor-default transition-all duration-300"
              style={{
                background: f.bg,
                border:     `1px solid ${f.border}`,
                boxShadow:  `0 4px 20px rgba(0,0,0,0.3)`,
              }}
            >
              <div className="text-3xl mb-2 mx-auto w-12 h-12 rounded-xl flex items-center justify-center"
                style={{ background: f.bg, border: `1px solid ${f.border}` }}>
                {f.icon}
              </div>
              <h3 className="text-sm font-bold mb-1" style={{ color: f.color }}>{f.title}</h3>
              <p className="text-xs leading-relaxed font-medium hidden sm:block" style={{ color: 'var(--ivory-muted)' }}>{f.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
