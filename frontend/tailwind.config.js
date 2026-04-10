/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Brand colors via CSS variables - no direct Tailwind colors used in components
        bg: 'var(--color-bg)',
        surface: 'var(--color-surface)',
        primary: 'var(--color-primary)',
        secondary: 'var(--color-secondary)',
        accent: 'var(--color-accent)',
        'surface-raised': 'var(--color-surface-raised)',
        'surface-border': 'var(--color-surface-border)',
        'text-primary': 'var(--text-primary)',
        'text-secondary': 'var(--text-secondary)',
        'text-muted': 'var(--text-muted)',
        'on-primary': 'var(--text-on-primary)',
        'on-accent': 'var(--text-on-accent)',
        // Status semantic colors
        'status-neutral': '#6B7280',
        'status-warning': '#D97706',
        'status-accent': '#7C3AED',
        'status-success': '#059669',
        'status-danger': '#DC2626',
      },
      fontFamily: {
        display: ['Inter', 'system-ui', 'sans-serif'],
        body: ['Inter', 'system-ui', 'sans-serif'],
        script: ['"Courier Prime"', 'Courier New', 'monospace'],
      },
      fontSize: {
        'script': ['12pt', { lineHeight: '1.8' }],
      },
      animation: {
        'flow-line': 'flowLine 12s ease-in-out infinite',
        'shimmer': 'shimmer 2s linear infinite',
        'pulse-accent': 'pulseAccent 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'spin-slow': 'spin 3s linear infinite',
        'fade-in': 'fadeIn 0.3s ease-out',
        'slide-up': 'slideUp 0.4s ease-out',
        'float': 'float 6s ease-in-out infinite',
      },
      keyframes: {
        flowLine: {
          '0%, 100%': { strokeDashoffset: '0', opacity: '0.04' },
          '50%': { strokeDashoffset: '-200', opacity: '0.07' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        pulseAccent: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.5' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { opacity: '0', transform: 'translateY(10px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-8px)' },
        },
      },
      backdropBlur: {
        xs: '2px',
      },
      boxShadow: {
        'glass': '0 4px 24px rgba(26,31,50,0.4), 0 1px 0 rgba(234,225,229,0.05) inset',
        'card': '0 2px 12px rgba(26,31,50,0.5), 0 1px 0 rgba(62,78,113,0.3) inset',
        'card-hover': '0 8px 32px rgba(26,31,50,0.6), 0 1px 0 rgba(62,78,113,0.4) inset',
        'accent-glow': '0 0 20px rgba(193,89,134,0.25)',
        'primary-glow': '0 0 15px rgba(234,225,229,0.1)',
      },
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
        '128': '32rem',
      },
      maxWidth: {
        'script': '52ch', // Screenplay column width
      },
      borderRadius: {
        'xl': '0.875rem',
        '2xl': '1.25rem',
      },
      transitionTimingFunction: {
        'snappy': 'cubic-bezier(0.16, 1, 0.3, 1)',
      },
    },
  },
  plugins: [
    require('@tailwindcss/typography'),
  ],
}
