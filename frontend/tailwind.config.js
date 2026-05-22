/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: { 500: "#10b981", 400: "#34d399", 600: "#059669" },
      },
    },
  },
  plugins: [],
};
