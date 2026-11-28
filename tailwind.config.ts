import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        paramo: {
          50: "#f0f9f4", 100: "#dcf0e2", 200: "#bce1c9",
          300: "#8ecaa6", 400: "#5aac7d", 500: "#38905f",
          600: "#27744b", 700: "#205c3e", 800: "#1c4a34",
          900: "#183d2c", 950: "#0b221a",
        },
        mist: {
          50: "#f6f8f9", 100: "#ebeef1", 200: "#d4dbe2",
          300: "#adbcc9", 400: "#8097aa", 500: "#607a90",
          600: "#4c6377", 700: "#3f5161", 800: "#374552",
          900: "#313c46", 950: "#20272e",
        },
      },
      animation: {
        "float-slow": "float 8s ease-in-out infinite",
        "float-slower": "float 12s ease-in-out infinite",
        "fade-up": "fadeUp 0.8s ease-out forwards",
        "pulse-soft": "pulseSoft 3s ease-in-out infinite",
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-20px)" },
        },
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(20px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        pulseSoft: {
          "0%, 100%": { opacity: "0.6" },
          "50%": { opacity: "1" },
        },
      },
    },
  },
  plugins: [require("@tailwindcss/typography")],
};
export default config;
