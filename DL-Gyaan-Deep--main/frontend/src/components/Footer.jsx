import { motion } from 'framer-motion'

const TEAM = [
  { name: 'Aman Jain',        roll: '230C2030133' },
  { name: 'Jhalak Kapila',    roll: '230C2030137' },
  { name: 'Khushi Hooda',     roll: '230C2030126' },
  { name: 'Aastha Thakur',    roll: '230C2030113' },
  { name: 'Harsh Pratap Singh', roll: '230C2030079' },
]

export default function Footer() {
  return (
    <footer className="mt-20 border-t border-[rgba(212,175,55,0.15)]" style={{ background: 'var(--royal-deep)' }}>
      <div className="tricolor" />

      <div className="container mx-auto px-4 py-12">

        {/* Sacred blessing */}
        <motion.div
          initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}
          className="text-center mb-10 pb-10 border-b border-[rgba(212,175,55,0.1)]"
        >
          <div className="flex items-center justify-center gap-4 mb-3">
            <span className="text-3xl animate-pulse">🪷</span>
            <h3 className="font-hindi text-3xl md:text-4xl font-black gradient-gold">
              जय भवानी, जय एकलिंग जी, जय मेवाड़
            </h3>
            <span className="text-3xl animate-pulse">🪷</span>
          </div>
          <p className="font-hindi text-xl font-bold" style={{ color: 'var(--gold)' }}>
            भारत माता की जय 🇮🇳
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-10">
          {/* About */}
          <div>
            <h3 className="font-hindi text-2xl font-black gradient-gold mb-3">विरासत</h3>
            <p className="text-sm leading-relaxed mb-4" style={{ color: 'var(--ivory-muted)' }}>
              An AI-powered platform to discover, explore, and learn about India's rich cultural heritage using deep learning and generative AI.
            </p>
            <div className="flex flex-wrap gap-2">
              <span className="badge-gold">🇮🇳 Made in India</span>
              <span className="badge-jade">🎓 Academic Project</span>
            </div>
          </div>

          {/* Features */}
          <div>
            <h3 className="text-base font-bold mb-4" style={{ color: 'var(--gold)' }}>✨ Features</h3>
            <ul className="space-y-2">
              {[
                '📸 Image Recognition',
                '🎬 YouTube Video Analysis',
                '🧠 Heritage Quiz',
                '🎭 Virtual Tour',
                '⏳ Heritage Timeline',
                '🗺️ Travel Planner',
                '⚖️ Compare Monuments',
                '🤖 AI Heritage Chatbot',
                '🗺️ Interactive Map',
                '🔍 Monument Search',
              ].map((f, i) => (
                <li key={i} className="flex items-center gap-2 text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                  <span style={{ color: 'var(--gold)' }}>▸</span>{f}
                </li>
              ))}
            </ul>
          </div>

          {/* Tech Stack */}
          <div>
            <h3 className="text-base font-bold mb-4" style={{ color: 'var(--teal-lt)' }}>⚙️ Technology</h3>
            <ul className="space-y-2">
              {[
                'TensorFlow & EfficientNetB3',
                'FastAPI Backend',
                'React 18 + Vite',
                'Tailwind CSS',
                'Groq AI (LLaMA 3.3 70B)',
                'Framer Motion',
                'OpenStreetMap + Leaflet',
                'yt-dlp Video Processing',
                'Multi-class Classification',
                'Streaming AI Responses',
              ].map((t, i) => (
                <li key={i} className="flex items-center gap-2 text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                  <span style={{ color: 'var(--teal-lt)' }}>▸</span>{t}
                </li>
              ))}
            </ul>
          </div>

          {/* Team */}
          <div>
            <h3 className="text-base font-bold mb-4" style={{ color: '#C084FC' }}>👥 Team</h3>
            <ul className="space-y-3">
              {TEAM.map((m, i) => (
                <li key={i} className="flex items-start gap-2">
                  <div className="w-7 h-7 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0 mt-0.5"
                    style={{ background: 'rgba(192,132,252,0.15)', border: '1px solid rgba(192,132,252,0.3)', color: '#C084FC' }}>
                    {m.name.charAt(0)}
                  </div>
                  <div>
                    <p className="text-sm font-bold" style={{ color: 'var(--ivory)' }}>{m.name}</p>
                    <p className="text-xs font-medium" style={{ color: 'var(--ivory-dim)' }}>{m.roll}</p>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Problem statement summary */}
        <motion.div
          initial={{ opacity: 0 }} whileInView={{ opacity: 1 }} viewport={{ once: true }}
          className="mb-10 p-5 rounded-xl"
          style={{ background: 'rgba(212,175,55,0.04)', border: '1px solid rgba(212,175,55,0.12)' }}>
          <p className="text-xs font-bold uppercase tracking-widest mb-3" style={{ color: 'var(--gold)' }}>
            🎯 Project Mission
          </p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {[
              { icon: '🧳', title: 'Tourism Enhancement', desc: 'Helps tourists instantly identify monuments they encounter' },
              { icon: '📚', title: 'Educational Tool',    desc: 'Students can learn about Indian heritage interactively' },
              { icon: '🏛️', title: 'Cultural Preservation', desc: 'Promoting awareness of India\'s 145+ monument categories' },
            ].map((m, i) => (
              <div key={i} className="flex items-start gap-3">
                <span className="text-xl flex-shrink-0">{m.icon}</span>
                <div>
                  <p className="text-sm font-bold" style={{ color: 'var(--ivory)' }}>{m.title}</p>
                  <p className="text-xs font-medium mt-0.5" style={{ color: 'var(--ivory-dim)' }}>{m.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        <div className="border-t border-[rgba(212,175,55,0.1)] pt-8 text-center">
          <p className="font-hindi text-lg font-bold mb-1" style={{ color: 'var(--gold)' }}>
            अनेकता में एकता ये भारत की विशेषता
          </p>
          <p className="text-sm mb-4" style={{ color: 'var(--ivory-dim)' }}>Unity in Diversity — This is India's Specialty</p>
          <p className="text-xs" style={{ color: 'var(--ivory-dim)' }}>
            © 2026 Virasat — Indian Heritage Monument Recognition System · Team Virasat
          </p>
          <p className="text-base mt-3 font-bold" style={{ color: 'var(--gold)' }}>
            🕉️ वसुधैव कुटुम्बकम् — The World is One Family 🕉️
          </p>
        </div>
      </div>

      <div className="tricolor" />
    </footer>
  )
}
