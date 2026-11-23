/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        canvas: '#F6F2EA',
        surface: '#FFFDF8',
        ink: {
          DEFAULT: '#1B2A2F',
          muted: '#5C6A6F',
        },
        primary: {
          DEFAULT: '#0F5C5C',
          hover: '#0A4343',
        },
        accent: {
          deadline: '#D98A1F',
        },
        danger: '#B3261E',
        success: '#2E7D4F',
      },
      fontFamily: {
        serif: ['Fraunces', 'Georgia', 'serif'],
        sans: ['Instrument Sans', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      borderRadius: {
        DEFAULT: '6px',
      }
    },
  },
  plugins: [],
}
