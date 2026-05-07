import { useEffect, useState } from "react";
import { useTelemetry } from "../hooks/useTelemetry";
import { useAuditStream, type AuditEntry } from "../hooks/useAuditStream";

function formatPercent(value: number): string {
  return `${Math.round(value)}%`;
}

function formatTime(): string {
  const d = new Date();
  return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}:${String(d.getSeconds()).padStart(2, "0")}`;
}

function shortAction(entry: AuditEntry): string {
  const a = entry.action || "—";
  return a.length > 28 ? `${a.slice(0, 25)}...` : a;
}

function shortAgent(entry: AuditEntry): string {
  return (entry.agent || "system").slice(0, 12);
}

function riskTone(level?: string): string {
  switch ((level || "").toLowerCase()) {
    case "high":
    case "critical":
      return "#ff3b5c";
    case "medium":
    case "med":
      return "#ffb800";
    default:
      return "#00ff88";
  }
}

export function CornerTopLeft() {
  const t = useTelemetry();
  return (
    <div className="iron-man-corner tl">
      <span className="iron-man-corner-label">SYSTEM</span>
      <span>CPU {formatPercent(t.cpuPercent)}</span>
      <span>RAM {formatPercent(t.memoryPercent)}</span>
      <span>Latenz {t.latencyMs == null ? "—" : `${Math.round(t.latencyMs)}ms`}</span>
      <span>Agent JARVIS</span>
      <span style={{ color: t.state === "open" ? "#00ff88" : "#ffb800" }}>
        WS {t.state}
      </span>
    </div>
  );
}

export function CornerTopRight() {
  const t = useTelemetry();
  const [now, setNow] = useState(formatTime());
  useEffect(() => {
    const id = window.setInterval(() => setNow(formatTime()), 1000);
    return () => window.clearInterval(id);
  }, []);
  return (
    <div className="iron-man-corner tr">
      <span className="iron-man-corner-label">NETZ &middot; ZEIT</span>
      <span>{t.networkLabel}</span>
      <span>{now}</span>
    </div>
  );
}

export function CornerBottomLeft() {
  const stream = useAuditStream();
  return (
    <div className="iron-man-corner bl">
      <span className="iron-man-corner-label">AUDIT</span>
      {stream.entries.length === 0 ? (
        <span style={{ opacity: 0.6 }}>kein Eintrag</span>
      ) : (
        stream.entries.map((entry, idx) => (
          <span key={(entry.id || "") + idx} title={entry.action || ""}>
            <span style={{ color: riskTone(entry.risk_level) }}>•</span> {shortAgent(entry)} · {shortAction(entry)}
          </span>
        ))
      )}
    </div>
  );
}

export function CornerBottomRight() {
  const stream = useAuditStream();
  const totalRisk = stream.entries.reduce((acc, e) => {
    const lvl = (e.risk_level || "").toLowerCase();
    if (lvl === "high" || lvl === "critical") return Math.max(acc, 2);
    if (lvl === "medium" || lvl === "med") return Math.max(acc, 1);
    return acc;
  }, 0);
  const riskLabel = totalRisk === 2 ? "HIGH" : totalRisk === 1 ? "MED" : "LOW";
  const riskColor = totalRisk === 2 ? "#ff3b5c" : totalRisk === 1 ? "#ffb800" : "#00ff88";
  return (
    <div className="iron-man-corner br">
      <span className="iron-man-corner-label">TOOLS &middot; RISK</span>
      <span>Tools aktiv: {stream.entries.filter((e) => !!e.tool).length}/{stream.entries.length}</span>
      <span style={{ color: riskColor }}>Risk {riskLabel}</span>
    </div>
  );
}
