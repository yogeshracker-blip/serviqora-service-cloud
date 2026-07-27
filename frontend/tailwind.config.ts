/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eef7ff', 100: '#d9edff', 200: '#bce0ff', 300: '#8eceff',
          400: '#59b2ff', 500: '#338fff', 600: '#176ee8', 700: '#1458bc',
          800: '#174b93', 900: '#183f73', 950: '#10284b',
        },
      },
      fontFamily: { sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'] },
    },
  },
  plugins: [],
}
