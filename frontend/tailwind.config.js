/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef7ff", 100: "#d9ecff", 200: "#bcdfff", 300: "#8ecbff",
          400: "#59afff", 500: "#3391fb", 600: "#1d73f0", 700: "#165cdc",
          800: "#184bb2", 900: "#1a418c", 950: "#142957",
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
