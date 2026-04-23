/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'warm-beige': '#fff8e6',
        'warm-cream': '#fffaf0',
        'warm-light': '#f5deb3',
        'warm-lighter': '#ffe4b5',
        'warm-peach': '#ffdab9',
        'warm-light-blue': '#add8e6',
        'warm-blue': '#87ceeb',
        'warm-brown': '#5c3a21',
        'warm-brown-light': '#8b7355',
        'warm-brown-lighter': '#a0826d',
        'warm-red': '#ff6b6b',
      },
    },
  },
  plugins: [],
}
