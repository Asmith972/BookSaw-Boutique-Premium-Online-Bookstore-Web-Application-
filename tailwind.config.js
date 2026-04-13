/** 
 * Booksaw Boutique Tailwind Configuration
 * Defines custom color palettes (Gold/Dark/Light) and typography (Playfair/Inter)
 * used to maintain the "Elite Luxury" brand aesthetic.
 */
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./templates/**/*.html",
    "./static/**/*.js",
  ],
  theme: {
    extend: {
      colors: {
        'boutique-gold': '#C5A059',
        'boutique-dark': '#1A1A1A',
        'boutique-light': '#F8F8F8',
      },
      fontFamily: {
        'playfair': ['"Playfair Display"', 'serif'],
        'inter': ['Inter', 'sans-serif'],
      },
      backdropBlur: {
        'xs': '2px',
      }
    },
  },
  plugins: [],
}
