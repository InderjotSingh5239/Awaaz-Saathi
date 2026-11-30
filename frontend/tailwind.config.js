/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ivory: "#FFF9F0",
        turmeric: "#F3C969",
        terracotta: "#C96F4A",
        "terracotta-dark": "#B25B38",
        sage: "#8FA58A",
        forest: "#315B49",
        charcoal: "#383B35",
        peach: "#F7E4D5",
      },
      fontFamily: {
        sans: ["'Plus Jakarta Sans'", "system-ui", "-apple-system", "sans-serif"],
        display: ["'Fraunces'", "Georgia", "serif"],
      },
      boxShadow: {
        soft: "0 8px 30px rgba(56, 59, 53, 0.06)",
        card: "0 4px 16px rgba(56, 59, 53, 0.05)",
      },
    },
  },
  plugins: [],
};
