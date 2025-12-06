/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          50: "hsl(0, 0%, 98%)",
          850: "hsl(235, 24%, 19%)",
          900: "hsl(235, 21%, 11%)",
          950: "hsl(237, 14%, 11%)",
        },
        gray: {
          50: "hsl(0, 0%, 98%)",
          500: "hsl(236, 9%, 61%)",
          600: "hsl(235, 19%, 35%)",
        },
        purple: {
          300: "hsl(280, 87%, 65%)",
          700: "hsl(192, 100%, 67%)",
        },
        blue: {
          500: "hsl(220, 98%, 61%)",
        },
      },
      maxWidth: {
        175: "43.75rem",
      },
      fontFamily: {
        sans: ["Josefin Sans", "sans-serif"],
      },
    },
  },
  plugins: [],
}
