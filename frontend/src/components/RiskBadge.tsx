import React from "react";

type RiskLevel = "low" | "medium" | "high" | "critical";

interface RiskBadgeProps {
  level: RiskLevel;
  label?: string;
}

const RISK_STYLES: Record<RiskLevel, { bg: string; text: string; border: string }> = {
  low:      { bg: "#0a1a0a", text: "#4caf50", border: "#4caf50" },
  medium:   { bg: "#1a150a", text: "#ff9800", border: "#ff9800" },
  high:     { bg: "#1a0a0a", text: "#f44336", border: "#f44336" },
  critical: { bg: "#2a0000", text: "#ff1744", border: "#ff1744" },
};

const RISK_LABEL: Record<RiskLevel, string> = {
  low:      "LOW",
  medium:   "MEDIUM",
  high:     "HIGH",
  critical: "CRITICAL",
};

export const RiskBadge: React.FC<RiskBadgeProps> = ({ level, label }) => {
  const s = RISK_STYLES[level] ?? RISK_STYLES.medium;
  return (
    <span
      style={{
        display: "inline-block",
        padding: "2px 8px",
        borderRadius: 3,
        border: `1px solid ${s.border}`,
        background: s.bg,
        color: s.text,
        fontSize: "0.7rem",
        fontWeight: 700,
        letterSpacing: "0.08em",
        fontFamily: "monospace",
      }}
    >
      {label ?? RISK_LABEL[level]}
    </span>
  );
};

export default RiskBadge;
