// Single source of truth for severity styling and threat-posture logic.
// Warmth (amber -> red) is reserved strictly for severity; never decorative.

export const SEV = {
  CRITICAL: { label: "CRITICAL", hex: "#FF3B5C", text: "text-crit", ring: "ring-crit/40",
              chip: "bg-crit/15 text-crit border-crit/30", dot: "bg-crit", rank: 5 },
  HIGH:     { label: "HIGH",     hex: "#FF8442", text: "text-high", ring: "ring-high/40",
              chip: "bg-high/15 text-high border-high/30", dot: "bg-high", rank: 4 },
  MEDIUM:   { label: "MEDIUM",   hex: "#FFB627", text: "text-med",  ring: "ring-med/40",
              chip: "bg-med/15 text-med border-med/30",  dot: "bg-med",  rank: 3 },
  LOW:      { label: "LOW",      hex: "#3B9EFF", text: "text-low",  ring: "ring-low/40",
              chip: "bg-low/15 text-low border-low/30",  dot: "bg-low",  rank: 2 },
  INFO:     { label: "INFO",     hex: "#6E7E93", text: "text-info", ring: "ring-info/40",
              chip: "bg-info/15 text-info border-info/30", dot: "bg-info", rank: 1 },
  PENDING:  { label: "TRIAGE",   hex: "#5D6F86", text: "text-faint", ring: "ring-hairline",
              chip: "bg-hairline/40 text-faint border-hairline", dot: "bg-faint animate-pulse", rank: 0 },
};

export const SEV_ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"];

export function sevOf(alert) {
  return SEV[alert?.severity] ? alert.severity : "PENDING";
}

// Derive an overall posture from the last-24h severity counts.
export function computePosture(s24) {
  if (!s24) return POSTURE.NOMINAL;
  if (s24.CRITICAL > 0) return POSTURE.CRITICAL;
  if (s24.HIGH > 0)     return POSTURE.ELEVATED;
  if (s24.MEDIUM > 0)   return POSTURE.GUARDED;
  return POSTURE.NOMINAL;
}

export const POSTURE = {
  CRITICAL: { key: "CRITICAL", title: "CRITICAL",  hex: "#FF3B5C",
              blurb: "Active critical threat — immediate response required." },
  ELEVATED: { key: "ELEVATED", title: "ELEVATED",  hex: "#FF8442",
              blurb: "High-severity activity detected in the last 24 hours." },
  GUARDED:  { key: "GUARDED",  title: "GUARDED",   hex: "#FFB627",
              blurb: "Moderate activity. Review flagged alerts." },
  NOMINAL:  { key: "NOMINAL",  title: "NOMINAL",   hex: "#22C55E",
              blurb: "No high-severity activity. Systems monitored." },
};
