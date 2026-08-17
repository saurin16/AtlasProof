import type { Config } from "tailwindcss";
export default { content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"], theme: { extend: { fontFamily: { sans: ["var(--font-inter)", "sans-serif"], display: ["var(--font-manrope)", "sans-serif"] }, boxShadow: { glow: "0 0 60px rgba(45,212,191,.14)" } } }, plugins: [] } satisfies Config;

