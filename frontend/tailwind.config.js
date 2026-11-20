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
        yt: {
          bg: '#0F0F0F',           // YouTube primary dark background
          card: '#1F1F1F',         // YouTube card surface
          elevated: '#282828',     // YouTube elevated modals & hover
          hover: '#272727',        // YouTube hover state
          border: '#3F3F3F',       // YouTube subtle border
          red: '#FF0000',          // YouTube brand red
          'red-hover': '#CC0000',  // YouTube red button active/hover
          text: '#F1F1F1',         // Primary text
          muted: '#AAAAAA',        // Secondary metadata text
          subtext: '#717171',      // De-emphasized timestamps & icons
          chip: '#272727',         // Inactive chip background
          'chip-active': '#FFFFFF',// Active chip text background
          blue: '#3EA6FF',         // YouTube verified / link blue
          green: '#2BA640',        // YouTube success/monetization green
        }
      },
      fontFamily: {
        sans: ['Roboto', 'Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'sans-serif'],
      },
      boxShadow: {
        'yt-card': '0 4px 12px rgba(0, 0, 0, 0.4)',
        'yt-dropdown': '0 8px 24px rgba(0, 0, 0, 0.6)',
      }
    },
  },
  plugins: [],
}
