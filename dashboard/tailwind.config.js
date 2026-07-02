/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Cool "console" chrome — everything structural lives here.
        void:     "#080B11",
        abyss:    "#0B111A",
        panel:    "#111A26",
        raised:   "#16212F",
        hairline: "#1F2E40",
        ink:      "#E6EDF5",
        muted:    "#94A6BD",
        faint:    "#5D6F86",
        // The one accent for interactive/system chrome.
        signal:      "#22D3EE",
        "signal-2":  "#0E7490",
        // Severity scale — warmth is reserved strictly for threat level.
        crit:   "#FF3B5C",
        high:   "#FF8442",
        med:    "#FFB627",
        low:    "#3B9EFF",
        info:   "#6E7E93",
        safe:   "#22C55E",
      },
      fontFamily: {
        display: ['"Space Grotesk"', "system-ui", "sans-serif"],
        sans:    ['"Inter"', "system-ui", "sans-serif"],
        mono:    ['"JetBrains Mono"', "ui-monospace", "monospace"],
      },
      boxShadow: {
        glow:      "0 0 0 1px rgba(34,211,238,.15), 0 8px 30px -12px rgba(34,211,238,.25)",
        "glow-crit":"0 0 0 1px rgba(255,59,92,.25), 0 10px 40px -12px rgba(255,59,92,.35)",
        panel:     "0 1px 0 0 rgba(255,255,255,.03) inset, 0 20px 40px -24px rgba(0,0,0,.9)",
      },
      backgroundImage: {
        "grid": "linear-gradient(rgba(255,255,255,.025) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.025) 1px, transparent 1px)",
      },
      backgroundSize: { "grid": "44px 44px" },
      keyframes: {
        "fade-up": {
          "0%":   { opacity: "0", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "pulse-ring": {
          "0%":   { transform: "scale(.85)", opacity: ".7" },
          "70%":  { transform: "scale(1.35)", opacity: "0" },
          "100%": { transform: "scale(1.35)", opacity: "0" },
        },
        "sweep": {
          "0%":   { transform: "translateY(-100%)" },
          "100%": { transform: "translateY(400%)" },
        },
        "count": {
          "0%":   { opacity: "0", transform: "translateY(6px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "fade-up":    "fade-up .5s cubic-bezier(.22,1,.36,1) both",
        "pulse-ring": "pulse-ring 2.4s cubic-bezier(.4,0,.2,1) infinite",
        "sweep":      "sweep 4s linear infinite",
        "count":      "count .4s ease-out both",
      },
    },
  },
  plugins: [],
};
