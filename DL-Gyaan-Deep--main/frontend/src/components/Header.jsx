import { motion } from 'framer-motion'
import { useState, useEffect } from 'react'

export default function Header({ onSearchOpen }) {
  const [scrolled, setScrolled] = useState(false)
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', onScroll)
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 60000)
    return () => clearInterval(timer)
  }, [])

  const greeting = () => {
    const h = time.getHours()
    if (h < 12) return { en: 'Good Morning', hi: 'सुप्रभात 🌅' }
    if (h < 17) return { en: 'Good Afternoon', hi: 'नमस्कार 🌞' }
    return { en: 'Good Evening', hi: 'शुभ संध्या 🌙' }
  }
  const g = greeting()

  return (
    <header className={`sticky top-0 z-50 transition-all duration-300 ${
      scrolled
        ? 'bg-[#0D1020]/97 backdrop-blur-xl shadow-[0_4px_30px_rgba(0,0,0,0.7)] border-b border-[rgba(212,175,55,0.2)]'
        : 'bg-[#0D1020]/85 backdrop-blur-md border-b border-[rgba(212,175,55,0.12)]'
    }`}>

      {/* Tricolor top bar — fixed using CSS gradient */}
      <div className="tricolor" />

      {/* Sacred blessing marquee */}
      <div className="overflow-hidden border-b border-[rgba(212,175,55,0.1)]"
        style={{ background: 'linear-gradient(90deg, #1A1F3A, rgba(212,175,55,0.06), #1A1F3A)', padding: '6px 0' }}>
        <motion.div
          animate={{ x: ['0%', '-50%'] }}
          transition={{ duration: 35, repeat: Infinity, ease: 'linear' }}
          className="whitespace-nowrap inline-flex gap-0"
        >
          {[1, 2].map(n => (
            <span key={n} className="hindi-gold text-sm px-8 inline-block">
              🙏 जय भवानी, जय एकलिंग जी, जय मेवाड़ &nbsp;•&nbsp;
              भारत माता की जय 🇮🇳 &nbsp;•&nbsp;
              वसुधैव कुटुम्बकम् — The World is One Family &nbsp;•&nbsp;
              अनेकता में एकता ये भारत की विशेषता &nbsp;•&nbsp;
              🕉️ सत्यमेव जयते — Truth Alone Triumphs &nbsp;•&nbsp;
              🏛️ Discover India's Timeless Heritage &nbsp;•&nbsp;
            </span>
          ))}
        </motion.div>
      </div>

      {/* Main header */}
      <div className="container mx-auto px-4 py-3">
        <div className="flex items-center justify-between gap-4">

          {/* Logo + Title */}
          <div className="flex items-center gap-3">
            <motion.div whileHover={{ scale: 1.06, rotate: 3 }} className="relative w-12 h-12 flex-shrink-0">
              <div className="w-12 h-12 rounded-xl flex items-center justify-center text-2xl"
                style={{
                  background: 'linear-gradient(135deg, #D4AF37, #A08020)',
                  boxShadow: '0 0 20px rgba(212,175,55,0.4)',
                  border: '1px solid rgba(212,175,55,0.5)',
                }}>
                🏛️
              </div>
              <div className="absolute -bottom-1 -right-1 w-5 h-5 rounded-full flex items-center justify-center text-xs border-2 border-[#0D1020]"
                style={{ background: '#138808' }}>
                🇮🇳
              </div>
            </motion.div>

            <div>
              <h1 className="text-3xl md:text-4xl font-black font-hindi gradient-gold leading-none"
                style={{ textShadow: '0 0 30px rgba(212,175,55,0.25)' }}>
                विरासत
              </h1>
              <p className="text-[10px] md:text-xs font-semibold tracking-widest uppercase"
                style={{ color: 'var(--ivory-muted)', letterSpacing: '0.15em' }}>
                Indian Heritage · AI Recognition
              </p>
            </div>
          </div>

          {/* Center — greeting + tagline (desktop) */}
          <div className="hidden lg:flex flex-col items-center flex-1 max-w-sm mx-auto">
            <p className="hindi-gold text-sm font-bold">{g.hi}</p>
            <p className="text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>
              {g.en} · Discover · Explore · Learn
            </p>
          </div>

          {/* Right — stats pills + search */}
          <div className="hidden md:flex items-center gap-2">
            {[
              { label: '145+', sub: 'Categories', color: 'var(--gold)',    border: 'rgba(212,175,55,0.25)',  bg: 'rgba(212,175,55,0.06)' },
              { label: '11K+', sub: 'Images',     color: 'var(--teal-lt)', border: 'rgba(42,157,143,0.25)', bg: 'rgba(42,157,143,0.06)' },
              { label: '75%+', sub: 'Accuracy',   color: '#74C69D',        border: 'rgba(116,198,157,0.25)',bg: 'rgba(116,198,157,0.06)' },
            ].map((s, i) => (
              <div key={i} className="text-center px-3 py-1.5 rounded-lg"
                style={{ border: `1px solid ${s.border}`, background: s.bg }}>
                <p className="text-sm font-black leading-none" style={{ color: s.color }}>{s.label}</p>
                <p className="text-[9px] font-semibold mt-0.5" style={{ color: 'var(--ivory-dim)' }}>{s.sub}</p>
              </div>
            ))}

            {/* Search button */}
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={onSearchOpen}
              className="flex items-center gap-2 px-3 py-2 rounded-lg transition-all"
              style={{ background: 'rgba(212,175,55,0.08)', border: '1px solid rgba(212,175,55,0.25)', color: 'var(--ivory-muted)' }}
              title="Search monuments">
              <span className="text-base">🔍</span>
              <span className="text-xs font-semibold hidden lg:block">Search</span>
            </motion.button>
          </div>

          {/* Spinning Ashoka Chakra */}
          <div className="hidden sm:block text-2xl animate-spin-slow opacity-50"
            style={{ filter: 'drop-shadow(0 0 8px rgba(212,175,55,0.4))' }}>
            ☸️
          </div>
        </div>
      </div>

      {/* Tricolor bottom bar */}
      <div className="tricolor" />
    </header>
  )
}
