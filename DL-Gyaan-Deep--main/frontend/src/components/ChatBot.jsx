import { useState, useRef, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const SUGGESTION_GROUPS = [
  {
    label: '🏰 Forts & Palaces',
    color: 'var(--gold)',
    bg: 'rgba(212,175,55,0.08)',
    border: 'rgba(212,175,55,0.25)',
    items: [
      'History of Chittorgarh Fort?',
      'Tell me about Mehrangarh Fort',
      'What makes Amber Fort unique?',
      'Jaisalmer Fort — the living fort',
      'Compare Red Fort and Agra Fort',
      'Kumbhalgarh Fort wall length?',
    ],
  },
  {
    label: '🛕 Temples & Shrines',
    color: 'var(--teal-lt)',
    bg: 'rgba(42,157,143,0.08)',
    border: 'rgba(42,157,143,0.25)',
    items: [
      'Significance of Konark Sun Temple?',
      'Tell me about Meenakshi Temple',
      'History of Brihadeeswarar Temple',
      'What is special about Khajuraho?',
      'Golden Temple history and significance',
      'Somnath Temple — destruction and rebuilding',
    ],
  },
  {
    label: '🏛️ UNESCO & Heritage',
    color: '#74C69D',
    bg: 'rgba(116,198,157,0.08)',
    border: 'rgba(116,198,157,0.25)',
    items: [
      'How many UNESCO sites does India have?',
      'Tell me about Hampi ruins',
      'Ajanta vs Ellora Caves — difference?',
      'History of Sanchi Stupa',
      'What is Rani ki Vav stepwell?',
      'Mahabalipuram Shore Temple history',
    ],
  },
  {
    label: '🕌 Mughal Architecture',
    color: '#F08080',
    bg: 'rgba(240,128,128,0.08)',
    border: 'rgba(240,128,128,0.25)',
    items: [
      'How long did it take to build Taj Mahal?',
      'History of Red Fort Delhi',
      "Humayun's Tomb architecture?",
      'What is Fatehpur Sikri?',
      'Who built the Qutub Minar?',
      'Mughal garden design principles',
    ],
  },
  {
    label: '🌊 Ghats & Stepwells',
    color: '#C084FC',
    bg: 'rgba(192,132,252,0.08)',
    border: 'rgba(192,132,252,0.25)',
    items: [
      'Varanasi ghats — how many are there?',
      'Chand Baori stepwell facts',
      'Har Ki Pauri Haridwar significance',
      'Rani ki Vav UNESCO stepwell',
    ],
  },
]

const QUICK_ACTIONS = [
  { icon: '🗺️', label: 'Best time',       template: 'What is the best time to visit {monument}? Include weather and crowd tips.' },
  { icon: '🎟️', label: 'Entry & timings', template: 'What are the entry fees and opening timings for {monument}?' },
  { icon: '🏗️', label: 'Architecture',    template: 'Describe the architecture style, materials, and distinctive features of {monument}' },
  { icon: '📜', label: '5 facts',          template: 'Give me 5 fascinating and lesser-known historical facts about {monument}' },
  { icon: '🚗', label: 'How to reach',     template: 'How to reach {monument}? What are the nearest airport, railway station, and road options?' },
  { icon: '📸', label: 'Photo tips',       template: 'Best photography spots, angles, and tips for visiting {monument}' },
  { icon: '👑', label: 'Who built it',     template: 'Who built {monument}? Tell me about the ruler, dynasty, and historical context.' },
  { icon: '🏆', label: 'UNESCO status',    template: 'Is {monument} a UNESCO World Heritage Site? What is its significance?' },
]

function TypingIndicator() {
  return (
    <div className="flex gap-2 items-center">
      <div className="w-7 h-7 rounded-full flex items-center justify-center text-xs flex-shrink-0"
        style={{ background: 'rgba(26,107,124,0.2)', border: '1px solid rgba(42,157,143,0.4)', color: 'var(--teal-lt)' }}>
        🏛️
      </div>
      <div className="px-4 py-3 rounded-2xl rounded-tl-sm"
        style={{ background: 'linear-gradient(135deg, rgba(26,107,124,0.15), rgba(26,31,58,0.9))', border: '1px solid rgba(42,157,143,0.25)' }}>
        <div className="flex gap-1.5 items-center">
          {[0, 1, 2].map(i => (
            <span key={i} className="w-2 h-2 rounded-full"
              style={{
                background: 'var(--teal-lt)',
                animation: `bounce 1.2s ease-in-out ${i * 0.2}s infinite`,
              }} />
          ))}
          <span className="text-xs ml-1 font-medium" style={{ color: 'var(--ivory-dim)' }}>Virasat AI is thinking…</span>
        </div>
      </div>
    </div>
  )
}

function MessageBubble({ msg, onRetry }) {
  const isUser = msg.role === 'user'
  const [copied, setCopied] = useState(false)

  const copyText = () => {
    navigator.clipboard.writeText(msg.content).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    })
  }

  // Render content: detect numbered list items and paragraphs
  const renderContent = (text) => {
    if (!text) return null
    const lines = text.split('\n')
    const elements = []
    let i = 0

    while (i < lines.length) {
      const line = lines[i]
      // Numbered list item: starts with "1." "2." etc.
      const listMatch = line.match(/^(\d+)\.\s+(.+)/)
      if (listMatch) {
        elements.push(
          <div key={i} className="flex items-start gap-2 my-1">
            <span className="flex-shrink-0 w-5 h-5 rounded-full flex items-center justify-center text-xs font-black mt-0.5"
              style={{ background: isUser ? 'rgba(212,175,55,0.25)' : 'rgba(42,157,143,0.25)', color: isUser ? 'var(--gold)' : 'var(--teal-lt)', fontSize: '10px' }}>
              {listMatch[1]}
            </span>
            <span>{listMatch[2]}</span>
          </div>
        )
      } else if (line.trim() === '') {
        // Empty line = paragraph break
        if (elements.length > 0) {
          elements.push(<div key={`br-${i}`} className="h-2" />)
        }
      } else {
        elements.push(<span key={i}>{line}<br /></span>)
      }
      i++
    }
    return elements
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 10, scale: 0.96 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ type: 'spring', stiffness: 300, damping: 25 }}
      className={`flex gap-2 group ${isUser ? 'flex-row-reverse' : 'flex-row'}`}
    >
      {/* Avatar */}
      <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs flex-shrink-0 font-bold mt-1 ${
        isUser
          ? 'bg-[rgba(212,175,55,0.2)] border border-[rgba(212,175,55,0.4)] text-[var(--gold)]'
          : 'bg-[rgba(26,107,124,0.2)] border border-[rgba(42,157,143,0.4)] text-[var(--teal-lt)]'
      }`}>
        {isUser ? '👤' : '🏛️'}
      </div>

      {/* Bubble + actions */}
      <div className={`flex flex-col gap-1 max-w-[82%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div className={`px-3.5 py-2.5 text-sm leading-relaxed font-medium ${
          isUser ? 'chat-bubble-user' : 'chat-bubble-ai'
        }`}>
          {renderContent(msg.content)}
          {msg.streaming && (
            <span className="inline-flex gap-0.5 ml-1.5 align-middle">
              {[0, 1, 2].map(i => (
                <span key={i} className="w-1.5 h-1.5 rounded-full"
                  style={{ background: 'var(--teal-lt)', animation: `bounce 1s ease-in-out ${i * 0.15}s infinite` }} />
              ))}
            </span>
          )}
          {msg.isError && onRetry && (
            <button onClick={onRetry}
              className="mt-2 text-xs font-bold px-2 py-1 rounded-lg block"
              style={{ background: 'rgba(178,34,34,0.2)', color: '#F08080', border: '1px solid rgba(178,34,34,0.3)' }}>
              🔄 Retry
            </button>
          )}
        </div>

        {/* Copy button — shows on hover, only for completed messages */}
        {!msg.streaming && msg.content && !isUser && (
          <button
            onClick={copyText}
            className="opacity-0 group-hover:opacity-100 transition-opacity text-[10px] font-semibold px-2 py-0.5 rounded-full"
            style={{ background: 'rgba(255,255,255,0.05)', color: 'var(--ivory-dim)', border: '1px solid rgba(255,255,255,0.08)' }}>
            {copied ? '✓ Copied' : '📋 Copy'}
          </button>
        )}
      </div>
    </motion.div>
  )
}

export default function ChatBot({ monumentContext }) {
  const [open,        setOpen]        = useState(false)
  const [messages,    setMessages]    = useState([])
  const [input,       setInput]       = useState('')
  const [loading,     setLoading]     = useState(false)
  const [unread,      setUnread]      = useState(0)
  const [activeGroup, setActiveGroup] = useState(0)
  const [showSug,     setShowSug]     = useState(true)
  const [charCount,   setCharCount]   = useState(0)
  const bottomRef    = useRef(null)
  const inputRef     = useRef(null)
  const messagesRef  = useRef(messages)   // always-current ref to avoid stale closures
  const loadingRef   = useRef(loading)

  // Keep refs in sync
  useEffect(() => { messagesRef.current = messages }, [messages])
  useEffect(() => { loadingRef.current  = loading  }, [loading])

  // Initialize welcome message — only once on mount
  useEffect(() => {
    const welcome = monumentContext
      ? `नमस्ते! 🙏 I see you're exploring ${monumentContext.replace(/_/g, ' ')}.\n\nI'm Virasat AI — your personal Indian heritage expert. Ask me anything about this monument — its history, architecture, best time to visit, nearby places, or any other details!`
      : `नमस्ते! 🙏 I'm Virasat AI — your personal Indian heritage guide.\n\nI can help you explore India's magnificent monuments, temples, forts, palaces, caves, stepwells, and archaeological sites.\n\nAsk me anything about Indian heritage!`
    setMessages([{ role: 'assistant', content: welcome }])
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  // Update context when monument changes — skip first render
  const prevContextRef = useRef(null)
  useEffect(() => {
    if (!monumentContext) return
    if (prevContextRef.current === monumentContext) return
    if (prevContextRef.current === null) {
      prevContextRef.current = monumentContext
      return
    }
    prevContextRef.current = monumentContext
    const name = monumentContext.replace(/_/g, ' ')
    setMessages(prev => [...prev, {
      role: 'assistant',
      content: `I see you've identified ${name}! I now have detailed knowledge about this monument loaded. What would you like to know — its history, architecture, how to visit, or interesting facts?`,
    }])
    setShowSug(true)
  }, [monumentContext])

  // Auto-scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Unread badge — only when chat is closed and a new AI message arrives
  useEffect(() => {
    const last = messages[messages.length - 1]
    if (!open && messages.length > 1 && last?.role === 'assistant' && !last?.streaming) {
      setUnread(u => u + 1)
    }
  }, [messages, open])

  // Core send function — uses refs to avoid stale closures
  const send = useCallback(async (text) => {
    const msg = (text || input).trim()
    if (!msg || loadingRef.current) return

    setInput('')
    setCharCount(0)
    setLoading(true)
    setShowSug(false)

    // Capture history from ref (always current, no stale closure)
    const history = messagesRef.current.filter(m => m.role && m.content && !m.streaming)
    const sid = Date.now()

    setMessages(prev => [
      ...prev,
      { role: 'user',      content: msg },
      { role: 'assistant', content: '', streaming: true, id: sid },
    ])

    try {
      const res = await fetch('http://localhost:8000/chat', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
          message:          msg,
          monument_context: monumentContext || null,
          history:          history.slice(-14),
        }),
      })

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.detail || `Server error ${res.status}`)
      }

      const reader  = res.body.getReader()
      const decoder = new TextDecoder()
      let buf = '', full = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buf += decoder.decode(value, { stream: true })
        const lines = buf.split('\n')
        buf = lines.pop() || ''
        for (const line of lines) {
          if (!line.startsWith('data: ')) continue
          const d = line.slice(6).trim()
          if (d === '[DONE]') break
          try {
            const p = JSON.parse(d)
            if (p.error) throw new Error(p.error)
            if (p.content) {
              full += p.content
              setMessages(prev => prev.map(m => m.id === sid ? { ...m, content: full } : m))
            }
          } catch (parseErr) {
            if (parseErr.message !== 'Unexpected end of JSON input') {
              throw parseErr
            }
          }
        }
      }
      setMessages(prev => prev.map(m =>
        m.id === sid ? { ...m, streaming: false, id: undefined } : m
      ))
    } catch (e) {
      const errMsg = e.message?.includes('fetch') || e.message?.includes('Failed')
        ? 'Cannot connect to server. Make sure the backend is running at http://localhost:8000'
        : `Error: ${e.message}`
      setMessages(prev => prev.map(m =>
        m.id === sid
          ? { ...m, content: errMsg, streaming: false, isError: true, id: undefined }
          : m
      ))
    } finally {
      setLoading(false)
    }
  }, [input, monumentContext]) // removed messages/loading — using refs instead

  const sendQuickAction = useCallback((template) => {
    const monument = monumentContext?.replace(/_/g, ' ') || 'this monument'
    send(template.replace('{monument}', monument))
  }, [monumentContext, send])

  const clearChat = () => {
    setMessages([{
      role: 'assistant',
      content: 'Chat cleared! 🙏 Ask me anything about Indian heritage monuments, temples, forts, palaces, or archaeological sites.',
    }])
    setShowSug(true)
    setUnread(0)
  }

  const handleInputChange = (e) => {
    setInput(e.target.value)
    setCharCount(e.target.value.length)
  }

  // Show quick actions when: monument context exists AND not in suggestion mode
  const showQuickActions = monumentContext && !showSug
  // Show suggestions when: showSug is true AND few messages
  const showSuggestions = showSug && messages.length <= 3

  return (
    <>
      {/* Floating button */}
      <motion.button
        onClick={() => { setOpen(true); setUnread(0); setTimeout(() => inputRef.current?.focus(), 200) }}
        whileHover={{ scale: 1.12 }}
        whileTap={{ scale: 0.92 }}
        className="fixed bottom-6 right-6 z-50 w-14 h-14 rounded-full flex items-center justify-center text-2xl animate-glow-gold"
        style={{
          background: 'linear-gradient(135deg, #D4AF37, #A08020)',
          border: '2px solid rgba(212,175,55,0.6)',
          boxShadow: '0 4px 24px rgba(212,175,55,0.45)',
          color: '#0D1020',
        }}
        title="Chat with Virasat AI"
      >
        💬
        {unread > 0 && (
          <motion.span
            initial={{ scale: 0 }} animate={{ scale: 1 }}
            className="absolute -top-1.5 -right-1.5 w-5 h-5 rounded-full flex items-center justify-center text-xs font-black border-2 border-[#0D1020]"
            style={{ background: '#B22222', color: 'white' }}>
            {unread > 9 ? '9+' : unread}
          </motion.span>
        )}
      </motion.button>

      {/* Chat window */}
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, scale: 0.85, y: 20, originX: 1, originY: 1 }}
            animate={{ opacity: 1, scale: 1,    y: 0  }}
            exit={{   opacity: 0, scale: 0.85, y: 20  }}
            transition={{ type: 'spring', stiffness: 340, damping: 30 }}
            className="fixed bottom-24 right-6 z-50 flex flex-col rounded-2xl overflow-hidden"
            style={{
              width: '420px',
              maxWidth: 'calc(100vw - 1.5rem)',
              height: '620px',
              background: 'linear-gradient(160deg, #1A1F3A 0%, #141830 60%, #0D1020 100%)',
              border: '1px solid rgba(212,175,55,0.3)',
              boxShadow: '0 20px 80px rgba(0,0,0,0.8), 0 0 0 1px rgba(212,175,55,0.08)',
            }}
          >
            {/* ── Header ── */}
            <div className="flex items-center justify-between px-4 py-3 flex-shrink-0"
              style={{
                background: 'linear-gradient(135deg, rgba(212,175,55,0.12), rgba(26,107,124,0.08))',
                borderBottom: '1px solid rgba(212,175,55,0.2)',
              }}>
              <div className="flex items-center gap-3">
                <div className="relative">
                  <div className="w-10 h-10 rounded-xl flex items-center justify-center text-xl"
                    style={{ background: 'linear-gradient(135deg, rgba(212,175,55,0.2), rgba(212,175,55,0.08))', border: '1px solid rgba(212,175,55,0.35)' }}>
                    🏛️
                  </div>
                  <span className="absolute -bottom-0.5 -right-0.5 w-3 h-3 rounded-full border-2 border-[#1A1F3A]"
                    style={{ background: '#74C69D' }} />
                </div>
                <div>
                  <p className="text-sm font-black" style={{ color: 'var(--gold)' }}>Virasat AI</p>
                  <div className="flex items-center gap-1.5">
                    <span className="w-1.5 h-1.5 rounded-full bg-[#74C69D] animate-pulse" />
                    <p className="text-[10px] font-semibold" style={{ color: 'var(--ivory-dim)' }}>
                      {loading ? 'Thinking…' : 'Indian Heritage Expert · Online'}
                    </p>
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-1.5">
                <button onClick={clearChat}
                  className="w-7 h-7 rounded-lg flex items-center justify-center text-sm transition-all hover:bg-[rgba(212,175,55,0.1)]"
                  style={{ color: 'var(--ivory-dim)' }} title="Clear chat">
                  🗑️
                </button>
                <button onClick={() => setOpen(false)}
                  className="w-7 h-7 rounded-lg flex items-center justify-center text-base font-bold transition-all hover:bg-[rgba(212,175,55,0.1)]"
                  style={{ color: 'var(--ivory-dim)' }}>
                  ✕
                </button>
              </div>
            </div>

            {/* ── Context banner ── */}
            {monumentContext && (
              <div className="px-4 py-2 flex-shrink-0 flex items-center gap-2 text-xs font-semibold"
                style={{ background: 'rgba(26,107,124,0.12)', borderBottom: '1px solid rgba(42,157,143,0.15)', color: 'var(--teal-lt)' }}>
                <span className="w-1.5 h-1.5 rounded-full bg-[var(--teal-lt)] animate-pulse flex-shrink-0" />
                Discussing: <strong className="ml-0.5">{monumentContext.replace(/_/g, ' ')}</strong>
              </div>
            )}

            {/* ── Messages ── */}
            <div className="flex-1 overflow-y-auto px-4 py-3 space-y-3"
              style={{ background: 'linear-gradient(180deg, rgba(13,16,32,0.5), rgba(13,16,32,0.7))' }}>
              {messages.map((m, i) => (
                <MessageBubble
                  key={i}
                  msg={m}
                  onRetry={m.isError ? () => {
                    // Find the last user message before this error and resend it
                    const lastUser = [...messages].slice(0, i).reverse().find(x => x.role === 'user')
                    if (lastUser) {
                      setMessages(prev => prev.filter((_, idx) => idx !== i))
                      send(lastUser.content)
                    }
                  } : null}
                />
              ))}
              {loading && !messages.some(m => m.streaming) && <TypingIndicator />}
              <div ref={bottomRef} />
            </div>

            {/* ── Suggestions ── */}
            <AnimatePresence>
              {showSuggestions && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="flex-shrink-0 overflow-hidden"
                  style={{ borderTop: '1px solid rgba(212,175,55,0.1)' }}
                >
                  {/* Group tabs */}
                  <div className="flex gap-1 px-3 pt-2 overflow-x-auto scrollbar-hide">
                    {SUGGESTION_GROUPS.map((g, i) => (
                      <button key={i} onClick={() => setActiveGroup(i)}
                        className="text-[10px] px-2.5 py-1 rounded-full font-bold whitespace-nowrap flex-shrink-0 transition-all"
                        style={{
                          background: activeGroup === i ? g.bg : 'transparent',
                          border: `1px solid ${activeGroup === i ? g.border : 'rgba(212,175,55,0.1)'}`,
                          color: activeGroup === i ? g.color : 'var(--ivory-dim)',
                        }}>
                        {g.label}
                      </button>
                    ))}
                  </div>
                  {/* Suggestion pills */}
                  <div className="px-3 pb-2 pt-1.5 flex flex-wrap gap-1.5">
                    {SUGGESTION_GROUPS[activeGroup].items.map((s, i) => (
                      <button key={i} onClick={() => send(s)}
                        className="text-[11px] px-2.5 py-1 rounded-full font-semibold transition-all hover:scale-105 active:scale-95"
                        style={{
                          background: SUGGESTION_GROUPS[activeGroup].bg,
                          border: `1px solid ${SUGGESTION_GROUPS[activeGroup].border}`,
                          color: SUGGESTION_GROUPS[activeGroup].color,
                        }}>
                        {s}
                      </button>
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            {/* ── Quick actions (when monument context exists) ── */}
            <AnimatePresence>
              {showQuickActions && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="flex-shrink-0 overflow-x-auto scrollbar-hide"
                  style={{ borderTop: '1px solid rgba(212,175,55,0.1)', padding: '6px 12px' }}>
                  <div className="flex gap-1.5">
                    {QUICK_ACTIONS.map((a, i) => (
                      <button key={i} onClick={() => sendQuickAction(a.template)}
                        disabled={loading}
                        className="flex-shrink-0 flex items-center gap-1 text-[10px] px-2.5 py-1.5 rounded-lg font-semibold transition-all hover:scale-105 disabled:opacity-40"
                        style={{
                          background: 'rgba(26,31,58,0.8)',
                          border: '1px solid rgba(212,175,55,0.2)',
                          color: 'var(--ivory-muted)',
                        }}>
                        <span>{a.icon}</span>
                        <span>{a.label}</span>
                      </button>
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            {/* ── Input ── */}
            <div className="flex gap-2 px-3 py-3 flex-shrink-0"
              style={{ borderTop: '1px solid rgba(212,175,55,0.15)', background: 'rgba(13,16,32,0.85)' }}>
              <div className="flex-1 relative">
                <textarea
                  ref={inputRef}
                  value={input}
                  onChange={handleInputChange}
                  onKeyDown={e => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault()
                      send()
                    }
                  }}
                  placeholder={monumentContext
                    ? `Ask about ${monumentContext.replace(/_/g, ' ')}…`
                    : 'Ask about any Indian monument… (Enter to send)'}
                  rows={1}
                  disabled={loading}
                  maxLength={600}
                  className="w-full resize-none rounded-xl px-3 py-2.5 text-sm outline-none disabled:opacity-50 max-h-32"
                  style={{
                    background: 'rgba(26,31,58,0.9)',
                    border: '1.5px solid rgba(212,175,55,0.2)',
                    color: 'var(--ivory)',
                    lineHeight: '1.5',
                    transition: 'border-color 0.2s',
                  }}
                  onFocus={e => e.target.style.borderColor = 'rgba(212,175,55,0.55)'}
                  onBlur={e  => e.target.style.borderColor = 'rgba(212,175,55,0.2)'}
                />
                {charCount > 0 && (
                  <span className="absolute bottom-1.5 right-2 text-[9px] font-semibold"
                    style={{ color: charCount > 550 ? '#F08080' : 'var(--ivory-dim)' }}>
                    {charCount}/600
                  </span>
                )}
              </div>
              <button
                onClick={() => send()}
                disabled={loading || !input.trim()}
                className="w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 disabled:opacity-35 transition-all hover:scale-105 active:scale-95 self-end"
                style={{
                  background: 'linear-gradient(135deg, #D4AF37, #A08020)',
                  color: '#0D1020',
                  fontSize: '16px',
                  fontWeight: 900,
                  boxShadow: '0 2px 12px rgba(212,175,55,0.3)',
                }}
              >
                {loading
                  ? <span className="w-4 h-4 border-2 border-[#0D1020] border-t-transparent rounded-full animate-spin" />
                  : '➤'}
              </button>
            </div>

            {/* ── Footer ── */}
            <div className="px-4 pb-2 flex-shrink-0 flex items-center justify-between">
              <p className="text-[9px] font-medium" style={{ color: 'var(--ivory-dim)' }}>
                Groq LLaMA 3.3 70B · Shift+Enter for new line
              </p>
              <button onClick={() => setShowSug(s => !s)}
                className="text-[9px] font-semibold px-2 py-0.5 rounded-full transition-all"
                style={{ color: 'var(--ivory-dim)', background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}>
                {showSug ? 'Hide suggestions' : 'Show suggestions'}
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  )
}
