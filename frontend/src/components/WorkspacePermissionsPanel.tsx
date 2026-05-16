import { useEffect, useState } from "react";
import { useWorkspaces } from "../hooks/useWorkspaces";

const API = "";

const MODE_LABELS: Record<string, { label: string; desc: string; color: string }> = {
  read: { label: "Nur Lesen", desc: "Nur read-only Tools (low risk)", color: "#00d4ff" },
  write: { label: "Lesen + Schreiben", desc: "Low + medium risk Tools, Bestätigung bei medium", color: "#ffb800" },
  full: { label: "Vollzugriff", desc: "Alle Tools (Standard)", color: "#00ff88" },
};

export function WorkspacePermissionsPanel() {
  const { active } = useWorkspaces();
  const [mode, setMode] = useState("full");
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (!active) return;
    fetch(`${API}/workspaces/${encodeURIComponent(active)}/permissions`)
      .then(r => r.json())
      .then(d => { if (d.mode) setMode(d.mode); })
      .catch(() => {});
  }, [active]);

  async function saveMode(newMode: string) {
    setSaving(true);
    setSaved(false);
    try {
      await fetch(`${API}/workspaces/${encodeURIComponent(active)}/permissions`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode: newMode }),
      });
      setMode(newMode);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch (_) {}
    finally { setSaving(false); }
  }

  const info = MODE_LABELS[mode] ?? MODE_LABELS.full;

  return (
    <div style={{ padding: "16px 20px", fontFamily: "'Share Tech Mono', monospace", color: "#c8d8e8", background: "#0a0e1a" }}>
      <div style={{ fontSize: 11, color: "#00d4ff", textTransform: "uppercase", letterSpacing: 1, borderBottom: "1px solid #1e3a5f", paddingBottom: 6, marginBottom: 14 }}>
        Tool-Berechtigungen — Workspace: {active}
      </div>

      <div style={{ display: "flex", gap: 10, marginBottom: 14, flexWrap: "wrap" }}>
        {Object.entries(MODE_LABELS).map(([m, meta]) => (
          <button
            key={m}
            onClick={() => saveMode(m)}
            disabled={saving}
            style={{
              padding: "8px 16px",
              borderRadius: 6,
              border: `1px solid ${mode === m ? meta.color : "#1e3a5f"}`,
              background: mode === m ? `${meta.color}22` : "#0d2035",
              color: mode === m ? meta.color : "#8aa1bd",
              fontFamily: "'Share Tech Mono', monospace",
              fontSize: 12,
              cursor: "pointer",
              fontWeight: mode === m ? 700 : 400,
            }}
          >
            {meta.label}
          </button>
        ))}
      </div>

      <div style={{ fontSize: 12, color: "#8aa1bd", marginBottom: 8 }}>
        Aktuell: <span style={{ color: info.color, fontWeight: 700 }}>{info.label}</span>
        {" — "}{info.desc}
      </div>

      {saved && (
        <div style={{ color: "#00ff88", fontSize: 11 }}>✓ Gespeichert</div>
      )}

      <div style={{ marginTop: 16, fontSize: 11, color: "#5a8a9f", lineHeight: 1.6 }}>
        <div><span style={{ color: "#00d4ff" }}>Nur Lesen:</span> Dateien lesen, suchen, Infos abrufen. Keine Änderungen.</div>
        <div><span style={{ color: "#ffb800" }}>Lesen + Schreiben:</span> Zusätzlich Dateien schreiben, Drafts erstellen.</div>
        <div><span style={{ color: "#00ff88" }}>Vollzugriff:</span> Alle Tools inkl. System-Aktionen (mit Bestätigung).</div>
      </div>
    </div>
  );
}
