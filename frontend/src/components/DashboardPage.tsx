import { useState } from "react";
import { TodayPanel } from "./TodayPanel";

const API = "http://127.0.0.1:8000";

export function DashboardPage() {
  const [captureInput, setCaptureInput] = useState<string | null>(null);
  const [captureText, setCaptureText] = useState("");
  const [capturing, setCapturing] = useState(false);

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
    </div>
  );
}
