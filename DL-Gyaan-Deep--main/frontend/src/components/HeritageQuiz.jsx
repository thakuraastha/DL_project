import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const POPULAR_MONUMENTS = [
  'Taj Mahal', 'Red Fort', 'Qutub Minar', 'India Gate', 'Chittorgarh Fort',
  'Mehrangarh Fort', 'Amber Fort', 'Mysore Palace', 'Hampi', 'Konark Sun Temple',
  'Meenakshi Temple', 'Ajanta Caves', 'Ellora Caves', 'Sanchi Stupa',
  'Gateway of India', 'Hawa Mahal', 'Fatehpur Sikri', "Humayun's Tomb",
  'Khajuraho Temples', 'Mahabalipuram', 'Victoria Memorial', 'Gwalior Fort',
  'Kumbhalgarh Fort', 'Jaisalmer Fort', 'Brihadeeswarar Temple',
]

const DIFFICULTY_CONFIG = {
  easy:   { color: '#74C69D', bg: 'rgba(116,198,157,0.12)', border: 'rgba(116,198,157,0.35)', label: 'Easy',   icon: '🌱', desc: 'Basic facts & location' },
  medium: { color: 'var(--gold)',    bg: 'rgba(212,175,55,0.12)',  border: 'rgba(212,175,55,0.35)',  label: 'Medium', icon: '⚡', desc: 'Architecture & history' },
  hard:   { color: '#F08080',        bg: 'rgba(240,128,128,0.12)', border: 'rgba(240,128,128,0.35)', label: 'Hard',   icon: '🔥', desc: 'Expert-level details' },
}

const CATEGORY_COLORS = {
  history:      { color: 'var(--gold)',    icon: '📜' },
  architecture: { color: 'var(--teal-lt)', icon: '🏛️' },
  culture:      { color: '#F08080',        icon: '🎭' },
  geography:    { color: 'var(--jade-lt)', icon: '🗺️' },
  facts:        { color: 'var(--amber)',   icon: '✨' },
}

function ScoreRing({ score, total }) {
  const pct = total > 0 ? (score / total) * 100 : 0
  const r = 54
  const circ = 2 * Math.PI * r
  const dash = (pct / 100) * circ
  const color = pct >= 80 ? '#74C69D' : pct >= 50 ? 'var(--gold)' : '#F08080'

  return (
    <div className="relative w-36 h-36 mx-auto">
      <svg className="w-full h-full -rotate-90" viewBox="0 0 128 128">
        <circle cx="64" cy="64" r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="10" />
        <motion.circle
          cx="64" cy="64" r={r} fill="none"
          stroke={color} strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={circ}
          initial={{ strokeDashoffset: circ }}
          animate={{ strokeDashoffset: circ - dash }}
          transition={{ duration: 1.2, ease: 'easeOut' }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-3xl font-black" style={{ color }}>{score}</span>
        <span className="text-xs font-semibold" style={{ color: 'var(--ivory-dim)' }}>/ {total}</span>
      </div>
    </div>
  )
}

export default function HeritageQuiz() {
  const [monument,    setMonument]    = useState('')
  const [difficulty,  setDifficulty]  = useState('medium')
  const [quiz,        setQuiz]        = useState(null)
  const [loading,     setLoading]     = useState(false)
  const [error,       setError]       = useState(null)
  const [current,     setCurrent]     = useState(0)
  const [selected,    setSelected]    = useState(null)
  const [answered,    setAnswered]    = useState(false)
  const [score,       setScore]       = useState(0)
  const [answers,     setAnswers]     = useState([])
  const [finished,    setFinished]    = useState(false)
  const [showDropdown,setShowDropdown]= useState(false)
  const [timeLeft,    setTimeLeft]    = useState(30)
  const timerRef = useRef(null)

  // Timer per question
  useEffect(() => {
    if (!quiz || answered || finished) return
    setTimeLeft(30)
    timerRef.current = setInterval(() => {
      setTimeLeft(t => {
        if (t <= 1) {
          clearInterval(timerRef.current)
          handleAnswer(-1) // time out = wrong
          return 0
        }
        return t - 1
      })
    }, 1000)
    return () => clearInterval(timerRef.current)
  }, [current, quiz])

  const handleAnswer = (idx) => {
    if (answered) return
    clearInterval(timerRef.current)
    setSelected(idx)
    setAnswered(true)
    const q = quiz.questions[current]
    const correct = idx === q.correct_answer
    if (correct) setScore(s => s + 1)
    setAnswers(prev => [...prev, { question: q.question, selected: idx, correct: q.correct_answer, isCorrect: correct }])
  }

  const nextQuestion = () => {
    if (current + 1 >= quiz.questions.length) {
      setFinished(true)
    } else {
      setCurrent(c => c + 1)
      setSelected(null)
      setAnswered(false)
    }
  }

  const startQuiz = async () => {
    if (!monument.trim()) { setError('Please enter a monument name'); return }
    setLoading(true)
    setError(null)
    setQuiz(null)
    setScore(0)
    setCurrent(0)
    setSelected(null)
    setAnswered(false)
    setFinished(false)
    setAnswers([])
    try {
      const res = await fetch('http://localhost:8000/heritage-quiz', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ monument_name: monument, difficulty, num_questions: 5 }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setQuiz(data)
    } catch (e) {
      setError(e.message || 'Failed to generate quiz. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const resetQuiz = () => {
    setQuiz(null)
    setScore(0)
    setCurrent(0)
    setSelected(null)
    setAnswered(false)
    setFinished(false)
    setAnswers([])
  }

  const pct = quiz ? Math.round((score / quiz.questions.length) * 100) : 0
  const grade = pct >= 90 ? { label: 'Heritage Expert! 🏆', color: '#74C69D' }
              : pct >= 70 ? { label: 'History Scholar! 📜', color: 'var(--gold)' }
              : pct >= 50 ? { label: 'Heritage Learner! 📚', color: 'var(--amber)' }
              : { label: 'Keep Exploring! 🌱', color: '#F08080' }

  // ── Setup screen ──────────────────────────────────────────────────────────
  if (!quiz && !loading) {
    return (
      <div className="max-w-2xl mx-auto">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="card">

          {/* Header */}
          <div className="text-center mb-8">
            <div className="w-16 h-16 rounded-2xl flex items-center justify-center text-3xl mx-auto mb-4 animate-glow-gold"
              style={{ background: 'linear-gradient(135deg, rgba(212,175,55,0.2), rgba(212,175,55,0.08))', border: '1px solid rgba(212,175,55,0.4)' }}>
              🧠
            </div>
            <h2 className="text-3xl font-black gradient-gold mb-2">Heritage Quiz</h2>
            <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
              Test your knowledge about India's magnificent monuments
            </p>
          </div>

          {/* Monument input */}
          <div className="mb-6">
            <label className="block text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--gold)' }}>
              Choose a Monument
            </label>
            <div className="relative">
              <input
                value={monument}
                onChange={e => { setMonument(e.target.value); setShowDropdown(true) }}
                onFocus={() => setShowDropdown(true)}
                onBlur={() => setTimeout(() => setShowDropdown(false), 200)}
                placeholder="e.g. Taj Mahal, Red Fort, Hampi…"
                className="input-royal w-full"
              />
              <AnimatePresence>
                {showDropdown && (
                  <motion.div
                    initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
                    className="absolute top-full left-0 right-0 mt-1 rounded-xl overflow-hidden z-20 max-h-52 overflow-y-auto"
                    style={{ background: '#1A1F3A', border: '1px solid rgba(212,175,55,0.3)', boxShadow: '0 8px 32px rgba(0,0,0,0.6)' }}>
                    {POPULAR_MONUMENTS.filter(p => !monument || p.toLowerCase().includes(monument.toLowerCase())).map((p, i) => (
                      <button key={i} onMouseDown={() => { setMonument(p); setShowDropdown(false) }}
                        className="w-full text-left px-4 py-2.5 text-sm font-medium transition-colors hover:bg-[rgba(212,175,55,0.1)]"
                        style={{ color: 'var(--ivory-muted)', borderBottom: '1px solid rgba(212,175,55,0.06)' }}>
                        🏛️ {p}
                      </button>
                    ))}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>

          {/* Difficulty */}
          <div className="mb-8">
            <label className="block text-xs font-bold uppercase tracking-widest mb-3" style={{ color: 'var(--ivory-dim)' }}>
              Difficulty Level
            </label>
            <div className="grid grid-cols-3 gap-3">
              {Object.entries(DIFFICULTY_CONFIG).map(([key, cfg]) => (
                <button key={key} onClick={() => setDifficulty(key)}
                  className="p-4 rounded-xl text-center transition-all duration-200 hover:scale-105"
                  style={{
                    background: difficulty === key ? cfg.bg : 'rgba(26,31,58,0.6)',
                    border: `1.5px solid ${difficulty === key ? cfg.border : 'rgba(212,175,55,0.1)'}`,
                    boxShadow: difficulty === key ? `0 0 16px ${cfg.color}20` : 'none',
                  }}>
                  <div className="text-2xl mb-1">{cfg.icon}</div>
                  <p className="text-sm font-black" style={{ color: difficulty === key ? cfg.color : 'var(--ivory-muted)' }}>{cfg.label}</p>
                  <p className="text-xs font-medium mt-0.5" style={{ color: 'var(--ivory-dim)' }}>{cfg.desc}</p>
                </button>
              ))}
            </div>
          </div>

          {/* Error */}
          <AnimatePresence>
            {error && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                className="mb-4 p-3 rounded-xl text-sm font-semibold text-[#F08080]"
                style={{ background: 'rgba(139,26,26,0.12)', border: '1px solid rgba(178,34,34,0.35)' }}>
                ⚠️ {error}
              </motion.div>
            )}
          </AnimatePresence>

          <button onClick={startQuiz} disabled={!monument.trim()}
            className="btn-gold w-full text-base disabled:opacity-40 disabled:cursor-not-allowed">
            🧠 Start Quiz
          </button>

          {/* Info pills */}
          <div className="flex justify-center gap-3 mt-6 flex-wrap">
            {['5 Questions', '30s per question', 'AI-powered', 'Instant feedback'].map((t, i) => (
              <span key={i} className="badge-teal text-xs">{t}</span>
            ))}
          </div>
        </motion.div>
      </div>
    )
  }

  // ── Loading ───────────────────────────────────────────────────────────────
  if (loading) {
    return (
      <div className="max-w-2xl mx-auto">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
          className="card text-center py-16">
          <div className="relative w-20 h-20 mx-auto mb-6">
            <div className="absolute inset-0 rounded-full border-4 border-[rgba(212,175,55,0.15)]" />
            <div className="absolute inset-0 rounded-full border-4 border-t-[var(--gold)] border-r-transparent border-b-transparent border-l-transparent animate-spin" />
            <div className="absolute inset-0 flex items-center justify-center text-3xl">🧠</div>
          </div>
          <p className="text-xl font-bold gradient-gold mb-2">Generating Quiz…</p>
          <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
            AI is crafting questions about {monument}
          </p>
        </motion.div>
      </div>
    )
  }

  // ── Finished screen ───────────────────────────────────────────────────────
  if (finished && quiz) {
    return (
      <div className="max-w-2xl mx-auto">
        <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="card">
          <div className="text-center mb-8">
            <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ type: 'spring', stiffness: 200, delay: 0.2 }}
              className="text-6xl mb-4">
              {pct >= 80 ? '🏆' : pct >= 50 ? '🎖️' : '📚'}
            </motion.div>
            <h2 className="text-3xl font-black mb-1" style={{ color: grade.color }}>{grade.label}</h2>
            <p className="text-sm font-medium mb-6" style={{ color: 'var(--ivory-muted)' }}>
              Quiz completed for {quiz.monument}
            </p>
            <ScoreRing score={score} total={quiz.questions.length} />
            <p className="text-lg font-bold mt-4" style={{ color: grade.color }}>{pct}% Correct</p>
          </div>

          {/* Answer review */}
          <div className="space-y-3 mb-6">
            <p className="text-xs font-bold uppercase tracking-widest mb-3" style={{ color: 'var(--ivory-dim)' }}>Answer Review</p>
            {answers.map((a, i) => (
              <div key={i} className="flex items-start gap-3 p-3 rounded-xl"
                style={{
                  background: a.isCorrect ? 'rgba(116,198,157,0.08)' : 'rgba(240,128,128,0.08)',
                  border: `1px solid ${a.isCorrect ? 'rgba(116,198,157,0.25)' : 'rgba(240,128,128,0.25)'}`,
                }}>
                <span className="text-lg flex-shrink-0">{a.isCorrect ? '✅' : '❌'}</span>
                <div>
                  <p className="text-sm font-semibold" style={{ color: 'var(--ivory)' }}>Q{i + 1}: {a.question}</p>
                  {!a.isCorrect && (
                    <p className="text-xs font-medium mt-1" style={{ color: '#74C69D' }}>
                      Correct: {quiz.questions[i]?.options[a.correct]}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>

          {/* Fun fact */}
          {quiz.fun_fact && (
            <div className="p-4 rounded-xl mb-6"
              style={{ background: 'rgba(212,175,55,0.06)', border: '1px solid rgba(212,175,55,0.2)' }}>
              <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--gold)' }}>✨ Did You Know?</p>
              <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{quiz.fun_fact}</p>
            </div>
          )}

          <div className="flex gap-3">
            <button onClick={resetQuiz} className="btn-gold flex-1">🔄 Try Again</button>
            <button onClick={() => { setMonument(''); resetQuiz() }} className="btn-outline-gold flex-1">🏛️ New Monument</button>
          </div>
        </motion.div>
      </div>
    )
  }

  // ── Active quiz ───────────────────────────────────────────────────────────
  if (quiz && !finished) {
    const q = quiz.questions[current]
    const diff = DIFFICULTY_CONFIG[quiz.difficulty] || DIFFICULTY_CONFIG.medium
    const catMeta = CATEGORY_COLORS[q?.category] || CATEGORY_COLORS.facts
    const timerPct = (timeLeft / 30) * 100
    const timerColor = timeLeft > 15 ? '#74C69D' : timeLeft > 7 ? 'var(--gold)' : '#F08080'

    return (
      <div className="max-w-2xl mx-auto">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="card">

          {/* Progress header */}
          <div className="flex items-center justify-between mb-5">
            <div className="flex items-center gap-2">
              <span className="badge-gold">{diff.icon} {diff.label}</span>
              <span className="text-xs font-semibold" style={{ color: 'var(--ivory-dim)' }}>
                {quiz.monument}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-sm font-black" style={{ color: timerColor }}>⏱ {timeLeft}s</span>
              <span className="text-xs font-semibold" style={{ color: 'var(--ivory-dim)' }}>
                {current + 1}/{quiz.questions.length}
              </span>
            </div>
          </div>

          {/* Progress bar */}
          <div className="mb-2">
            <div className="h-1.5 rounded-full overflow-hidden mb-1" style={{ background: 'rgba(255,255,255,0.06)' }}>
              <motion.div className="h-full rounded-full"
                style={{ background: `linear-gradient(90deg, var(--gold), var(--amber))` }}
                animate={{ width: `${((current) / quiz.questions.length) * 100}%` }}
                transition={{ duration: 0.4 }} />
            </div>
            {/* Timer bar */}
            <div className="h-1 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.04)' }}>
              <motion.div className="h-full rounded-full transition-all duration-1000"
                style={{ width: timerPct + '%', background: timerColor }} />
            </div>
          </div>

          {/* Score */}
          <div className="flex justify-end mb-5">
            <span className="text-xs font-bold px-2 py-1 rounded-full"
              style={{ background: 'rgba(116,198,157,0.12)', border: '1px solid rgba(116,198,157,0.3)', color: '#74C69D' }}>
              Score: {score}/{current}
            </span>
          </div>

          {/* Question */}
          <AnimatePresence mode="wait">
            <motion.div key={current}
              initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -30 }}
              transition={{ duration: 0.25 }}>

              <div className="mb-6">
                <div className="flex items-center gap-2 mb-3">
                  <span className="text-sm">{catMeta.icon}</span>
                  <span className="text-xs font-bold uppercase tracking-widest" style={{ color: catMeta.color }}>
                    {q?.category}
                  </span>
                </div>
                <h3 className="text-xl font-bold leading-relaxed" style={{ color: 'var(--ivory)' }}>
                  {q?.question}
                </h3>
              </div>

              {/* Options */}
              <div className="space-y-3 mb-6">
                {q?.options.map((opt, i) => {
                  const isCorrect = i === q.correct_answer
                  const isSelected = i === selected
                  let bg = 'rgba(26,31,58,0.8)'
                  let border = 'rgba(212,175,55,0.15)'
                  let color = 'var(--ivory-muted)'
                  if (answered) {
                    if (isCorrect) { bg = 'rgba(116,198,157,0.12)'; border = 'rgba(116,198,157,0.5)'; color = '#74C69D' }
                    else if (isSelected) { bg = 'rgba(240,128,128,0.12)'; border = 'rgba(240,128,128,0.5)'; color = '#F08080' }
                  } else if (isSelected) {
                    bg = 'rgba(212,175,55,0.12)'; border = 'rgba(212,175,55,0.5)'; color = 'var(--gold)'
                  }

                  return (
                    <motion.button key={i}
                      whileHover={!answered ? { scale: 1.01, x: 4 } : {}}
                      whileTap={!answered ? { scale: 0.99 } : {}}
                      onClick={() => handleAnswer(i)}
                      disabled={answered}
                      className="w-full text-left p-4 rounded-xl transition-all duration-200 flex items-center gap-3"
                      style={{ background: bg, border: `1.5px solid ${border}`, color }}>
                      <span className="w-7 h-7 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0"
                        style={{ background: answered && isCorrect ? 'rgba(116,198,157,0.2)' : 'rgba(212,175,55,0.1)', color }}>
                        {answered && isCorrect ? '✓' : answered && isSelected ? '✗' : String.fromCharCode(65 + i)}
                      </span>
                      <span className="text-sm font-semibold">{opt}</span>
                    </motion.button>
                  )
                })}
              </div>

              {/* Explanation */}
              <AnimatePresence>
                {answered && (
                  <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
                    className="p-4 rounded-xl mb-5"
                    style={{
                      background: selected === q.correct_answer ? 'rgba(116,198,157,0.08)' : 'rgba(240,128,128,0.08)',
                      border: `1px solid ${selected === q.correct_answer ? 'rgba(116,198,157,0.3)' : 'rgba(240,128,128,0.3)'}`,
                    }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-1"
                      style={{ color: selected === q.correct_answer ? '#74C69D' : '#F08080' }}>
                      {selected === q.correct_answer ? '✅ Correct!' : selected === -1 ? '⏰ Time\'s Up!' : '❌ Incorrect'}
                    </p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{q.explanation}</p>
                  </motion.div>
                )}
              </AnimatePresence>

              {answered && (
                <motion.button initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                  onClick={nextQuestion} className="btn-gold w-full">
                  {current + 1 >= quiz.questions.length ? '🏆 See Results' : 'Next Question →'}
                </motion.button>
              )}
            </motion.div>
          </AnimatePresence>
        </motion.div>
      </div>
    )
  }

  return null
}
