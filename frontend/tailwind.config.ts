import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#07111f",
        panel: "rgba(255,255,255,0.08)",
        mint: "#6ee7b7",
        cyan: "#67e8f9",
        gold: "#f8d477"
      },
      boxShadow: {
        glow: "0 0 60px rgba(103, 232, 249, 0.16)",
        card: "0 24px 70px rgba(0, 0, 0, 0.28)"
      },
      fontFamily: {
        sans: ["var(--font-geist-sans)", "Inter", "system-ui", "sans-serif"]
      }
    }
  },
  plugins: []
};

export default config;
