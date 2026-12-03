/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      // 语义色板：颜色通道由 src/styles/index.css 按日/夜模式提供，
      // 这样所有 bg-*/text-*/border-* 与 /透明度修饰符都能跟着主题切换。
      colors: {
        void: 'rgb(var(--c-void) / <alpha-value>)',
        ink: {
          950: 'rgb(var(--c-ink-950) / <alpha-value>)',
          900: 'rgb(var(--c-ink-900) / <alpha-value>)',
          850: 'rgb(var(--c-ink-850) / <alpha-value>)',
          800: 'rgb(var(--c-ink-800) / <alpha-value>)',
          700: 'rgb(var(--c-ink-700) / <alpha-value>)',
          600: 'rgb(var(--c-ink-600) / <alpha-value>)',
        },
        neon: {
          DEFAULT: 'rgb(var(--c-neon) / <alpha-value>)',
          dim: 'rgb(var(--c-neon-dim) / <alpha-value>)',
          soft: 'rgb(var(--c-neon-soft) / <alpha-value>)',
        },
        learn: {
          DEFAULT: 'rgb(var(--c-learn) / <alpha-value>)',
          dim: 'rgb(var(--c-learn-dim) / <alpha-value>)',
          soft: 'rgb(var(--c-learn-soft) / <alpha-value>)',
        },
        ai: {
          DEFAULT: 'rgb(var(--c-ai) / <alpha-value>)',
          dim: 'rgb(var(--c-ai-dim) / <alpha-value>)',
          soft: 'rgb(var(--c-ai-soft) / <alpha-value>)',
        },
        challenge: {
          DEFAULT: 'rgb(var(--c-challenge) / <alpha-value>)',
          dim: 'rgb(var(--c-challenge-dim) / <alpha-value>)',
          soft: 'rgb(var(--c-challenge-soft) / <alpha-value>)',
        },
        danger: {
          DEFAULT: 'rgb(var(--c-danger) / <alpha-value>)',
          dim: 'rgb(var(--c-danger-dim) / <alpha-value>)',
          soft: 'rgb(var(--c-danger-soft) / <alpha-value>)',
        },
        progress: {
          DEFAULT: 'rgb(var(--c-progress) / <alpha-value>)',
          dim: 'rgb(var(--c-progress-dim) / <alpha-value>)',
          soft: 'rgb(var(--c-progress-soft) / <alpha-value>)',
        },
        text: {
          primary: 'rgb(var(--c-text-primary) / <alpha-value>)',
          secondary: 'rgb(var(--c-text-secondary) / <alpha-value>)',
        },
        steel: {
          300: 'rgb(var(--c-steel-300) / <alpha-value>)',
          400: 'rgb(var(--c-steel-400) / <alpha-value>)',
          500: 'rgb(var(--c-steel-500) / <alpha-value>)',
          600: 'rgb(var(--c-steel-600) / <alpha-value>)',
        },
      },
      fontFamily: {
        // 瑞士国际主义排印：无衬线优先，中文回退到本机字形；
        // 数字用等宽 + tabular-nums，保证榜单和统计对齐。
        sans: ['Inter', 'Helvetica Neue', 'Arial', 'PingFang SC', 'Microsoft YaHei UI', 'Noto Sans SC', 'sans-serif'],
        mono: ['JetBrains Mono', 'SFMono-Regular', 'Consolas', 'monospace'],
      },
      // 字号统一走 Astryx 主题的语义 token，避免页面里散落的硬编码小字号
      fontSize: {
        '2xs': ['var(--text-supporting-size)', { lineHeight: '1.5' }],
        xs: ['var(--text-supporting-size)', { lineHeight: '1.5' }],
        sm: ['var(--text-label-size)', { lineHeight: '1.45' }],
        base: ['var(--text-body-size)', { lineHeight: '1.5' }],
        lg: ['var(--text-large-size)', { lineHeight: '1.4' }],
        xl: ['var(--text-heading-2-size)', { lineHeight: '1.35' }],
        '2xl': ['var(--text-heading-1-size)', { lineHeight: '1.3' }],
        '3xl': ['var(--text-display-1-size)', { lineHeight: '1.25' }],
      },
      boxShadow: {
        panel: '0 0 0 1px rgba(88,235,4,0.05), 0 18px 44px rgba(0,0,0,0.45)',
        'glow-green': '0 0 16px rgba(88,235,4,0.28)',
        'glow-blue': '0 0 16px rgba(56,189,248,0.28)',
        'glow-purple': '0 0 16px rgba(167,139,250,0.30)',
        'glow-orange': '0 0 16px rgba(255,170,54,0.28)',
        glow: '0 0 18px rgba(88,235,4,0.22)',
      },
      backgroundImage: {
        'grid-cyber': 'linear-gradient(rgba(88,235,4,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(88,235,4,0.06) 1px, transparent 1px)',
      },
      keyframes: {
        'pulse-soft': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.45' },
        },
        'scan': {
          '0%': { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100%)' },
        },
        'fade-up': {
          '0%': { opacity: '0', transform: 'translateY(8px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
      },
      animation: {
        'pulse-soft': 'pulse-soft 2.4s ease-in-out infinite',
        'scan': 'scan 6s linear infinite',
        'fade-up': 'fade-up 0.4s ease-out both',
      },
    },
  },
  plugins: [],
}
