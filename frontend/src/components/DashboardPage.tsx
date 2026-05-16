import { useState, useEffect } from "react";
import { TodayPanel } from "./TodayPanel";

const API = "http://127.0.0.1:8000";

type OpenLoopsData = {
  totalOpen: number;
  criticalCount: number;
  highCount: number;
  topItem: string | null;
};

export function DashboardPage() {
  const [captureInput, setCaptureInput] = useState<string | null>(null);
  const [captureText, setCaptureText] = useState("");
  const [capturing, setCapturing] = useState(false);
  const [openLoops, setOpenLoops] = useState<OpenLoopsData | null>(null);

  useEffect(() => {
    async function fetchOpenLoops() {
      try {
        let res = await fetch(`${API}/api/open-loops?status=open&limit=5`);
        if (!res.ok) {
          res = await fetch(`${API}/open-loops?status=open&limit=5`);
        }
        if (res.ok) {
          const loopData = await res.json();
          setOpenLoops({
            totalOpen: loopData.summary?.open ?? loopData.count ?? 0,
            criticalCount: loopData.summary?.by_priority?.critical ?? 0,
            highCount: loopData.summary?.by_priority?.high ?? 0,
            topItem: loopData.items?.[0]?.title ?? loopData.items?.[0]?.text ?? null,
          });
        }
      } catch {
        // Best-effort — backend may not have this endpoint
      }
    }
    void fetchOpenLoops();
  }, []);

  async function startFocus() {
    await fetch(`${API}/api/focus/start`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ goal: "", mode: "focus" }) });
  }

  async function submitCapture() {
    if (!captureText.trim()) return;
    setCapturing(true);
    try {
      await fetch(`${API}/api/capture`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: captureText }) });
      setCaptureInput(null);
      setCaptureText("");
    } finally {
      setCapturing(false);
    }
  }

  async function emergencyStop() {
    await fetch(`${API}/api/emergency/stop`, { method: "POST" });
  }

  return (
    <div className="aufg-root">
      <div className="calc-title">HEUTE</div>

      <TodayPanel />

      <div className="aufg-section" style={{ marginTop: 16 }}>
        <div className="sap-label">SCHNELLAKTIONEN</div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginTop: 8 }}>
          <button className="termin-parse-btn" onClick={startFocus}>Focus starten</button>
          <button className="termin-parse-btn" onClick={() => setCaptureInput("open")}>Capture</button>
          <button className="termin-parse-btn" style={{ color: "#ff4444" }} onClick={emergencyStop}>Notfall-Stop</button>
        </div>
        {captureInput === "open" && (
          <div style={{ marginTop: 8, display: "flex", gap: 8 }}>
            <input
              className="termin-parse-input"
              style={{ flex: 1 }}
              placeholder="Gedanke, Aufgabe oder Link..."
              value={captureText}
              onChange={(e) => setCaptureText(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && submitCapture()}
              autoFocus
            />
            <button className="termin-parse-btn" onClick={submitCapture} disabled={capturing}>
              {capturing ? "..." : "Speichern"}
            </button>
            <button className="termin-parse-btn" onClick={() => { setCaptureInput(null); setCaptureText(""); }}>X</button>
          </div>
        )}
      </div>

      {openLoops !== null && (
        <div className="aufg-section" style={{ marginTop: 8 }}>
          <div className="sap-label">OPEN LOOP RADAR</div>
          <div style={{ display: "flex", gap: 16, marginTop: 6, fontSize: 12 }}>
            <span>
              <span style={{ color: openLoops.criticalCount > 0 ? "#ff4444" : "#8aa1bd", fontWeight: 700 }}>
                {openLoops.criticalCount}
              </span>
              <span style={{ color: "#8aa1bd", marginLeft: 4 }}>kritisch</span>
            </span>
            <span>
              <span style={{ color: openLoops.highCount > 0 ? "#ffb800" : "#8aa1bd", fontWeight: 700 }}>
                {openLoops.highCount}
              </span>
              <span style={{ color: "#8aa1bd", marginLeft: 4 }}>hoch</span>
            </span>
            <span>
              <span style={{ color: "#e6f1ff", fontWeight: 700 }}>{openLoops.totalOpen}</span>
              <span style={{ color: "#8aa1bd", marginLeft: 4 }}>offen gesamt</span>
            </span>
          </div>
          {openLoops.topItem && (
            <div style={{ marginTop: 6, fontSize: 11, color: "#8aa1bd", borderLeft: "2px solid #00d4ff22", paddingLeft: 8 }}>
              Nächste: {openLoops.topItem}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
