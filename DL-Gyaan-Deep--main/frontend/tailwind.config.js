/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // ── Virasat Heritage Palette ──────────────────────────────────────
        gold:    { DEFAULT: '#D4AF37', light: '#F0D060', dark: '#A08020', faint: '#D4AF3715' },
        crimson: { DEFAULT: '#8B1A1A', light: '#B22222', dark: '#5C0F0F', faint: '#8B1A1A15' },
        jade:    { DEFAULT: '#2D6A4F', light: '#40916C', dark: '#1B4332', faint: '#2D6A4F15' },
        teal:    { DEFAULT: '#1A6B7C', light: '#2A9D8F', dark: '#0D4A57', faint: '#1A6B7C15' },
        ivory:   { DEFAULT: '#F5F0E8', muted: '#C8BFA8', dim: '#8A7F6E' },
        royal:   { DEFAULT: '#1A1F3A', mid: '#141830', deep: '#0D1020' },
        // ── Accent shades ─────────────────────────────────────────────────
        amber:   { DEFAULT: '#E8A020', light: '#F5C842', dark: '#B07010' },
        saffron: { DEFAULT: '#FF6B00', light: '#FF8C33', dark: '#CC5500' },
      },
      fontFamily: {
        hindi:   ['"Noto Sans Devanagari"', 'serif'],
        english: ['Inter', 'system-ui', 'sans-serif'],
        serif:   ['"Playfair Display"', 'Georgia', 'serif'],
      },
      backgroundImage: {
        'heritage-radial': 'radial-gradient(ellipse at top, #1A1F3A 0%, #0D1020 60%)',
        'gold-shimmer':    'linear-gradient(90deg, transparent, #D4AF3740, transparent)',
        'royal-card':      'linear-gradient(135deg, #1A1F3A 0%, #141830 100%)',
      },
      boxShadow: {
        'gold':    '0 0 20px rgba(212,175,55,0.25)',
        'gold-lg': '0 0 40px rgba(212,175,55,0.4)',
        'crimson': '0 0 20px rgba(139,26,26,0.3)',
        'teal':    '0 0 20px rgba(26,107,124,0.3)',
      },
      animation: {
        'float':       'float 4s ease-in-out infinite',
        'shimmer':     'shimmer 2.5s infinite',
        'glow-gold':   'glowGold 2.5s ease-in-out infinite',
        'glow-teal':   'glowTeal 2.5s ease-in-out infinite',
        'pulse-slow':  'pulse 3s ease-in-out infinite',
        'spin-slow':   'spin 25s linear infinite',
        'slide-up':    'slideUp 0.5s ease-out',
      },
      keyframes: {
        float:    { '0%,100%': { transform: 'translateY(0)' }, '50%': { transform: 'translateY(-12px)' } },
        shimmer:  { '0%': { backgroundPosition: '-1000px 0' }, '100%': { backgroundPosition: '1000px 0' } },
        glowGold: { '0%,100%': { boxShadow: '0 0 15px rgba(212,175,55,0.2)' }, '50%': { boxShadow: '0 0 35px rgba(212,175,55,0.5)' } },
        glowTeal: { '0%,100%': { boxShadow: '0 0 15px rgba(26,107,124,0.2)' }, '50%': { boxShadow: '0 0 35px rgba(26,107,124,0.5)' } },
        slideUp:  { '0%': { opacity: 0, transform: 'translateY(20px)' }, '100%': { opacity: 1, transform: 'translateY(0)' } },
      },
    },
  },
  plugins: [],
}
