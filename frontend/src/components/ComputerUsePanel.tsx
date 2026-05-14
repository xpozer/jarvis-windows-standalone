import { useState, useEffect } from "react";

interface Status {
  available: boolean;
  hint?: string;
}

export default function ComputerUsePanel() {
  const [status, setStatus] = useState<Status | null>(null);
  const [screenshot, setScreenshot] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [typeText, setTypeText] = useState("");
  const [hotkeyInput, setHotkeyInput] = useState("ctrl,c");
  const [result, setResult] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/computer/status").then(r => r.json()).then(setStatus).catch(() => null);
  }, []);

  const doScreenshot = async () => {
    setLoading(true);
    try {
      const r = await fetch("/api/computer/screenshot");
      const data = await r.json();
      if (data.data) setScreenshot(`data:image/png;base64,${data.data}`);
    } finally {
      setLoading(false);
    }
  };

  const doType = async () => {
    if (!typeText) return;
    const r = await fetch("/api/computer/type", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: typeText }),
    });
    const data = await r.json();
    setResult(r.ok ? `Typed ${data.length} chars` : data.detail);
  };

  const doHotkey = async () => {
    const keys = hotkeyInput.split(",").map(k => k.trim()).filter(Boolean);
    const r = await fetch("/api/computer/hotkey", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ keys }),
    });
    const data = await r.json();
    setResult(r.ok ? `Hotkey: ${keys.join("+")}` : data.detail);
  };

  const style = {
    panel: { background: "#12122a", border: "1px solid #1e1e3a", borderRadius: 8, padding: 16, color: "#e0e0e0", fontSize: 13 } as const,
    btn: { background: "#1a3a2a", border: "1px solid #00ff8833", color: "#00ff88", borderRadius: 4, padding: "6px 14px", cursor: "pointer", fontSize: 12 } as const,
    input: { background: "#0d0d1a", border: "1px solid #2a2a4a", borderRadius: 4, color: "#e0e0e0", padding: "6px 10px", fontSize: 12, width: "100%" } as const,
  };

  if (!status) return null;

  return (
    <div style={style.panel}>
      <div style={{ marginBottom: 12, color: "#00ff88", fontWeight: 600 }}>Computer Use</div>
      {!status.available && (
        <p style={{ color: "#ffaa00", marginBottom: 12 }}>{status.hint}</p>
      )}
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}>
        <button style={style.btn} onClick={doScreenshot} disabled={!status.available || loading}>
          {loading ? "..." : "Screenshot"}
        </button>
      </div>
      {screenshot && (
        <img src={screenshot} alt="screen" style={{ width: "100%", borderRadius: 4, marginBottom: 12, border: "1px solid #2a2a4a" }} />
      )}
      <div style={{ marginBottom: 8 }}>
        <input style={style.input} value={typeText} onChange={e => setTypeText(e.target.value)} placeholder="Text eingeben..." />
        <button style={{ ...style.btn, marginTop: 4 }} onClick={doType} disabled={!status.available}>Tippen</button>
      </div>
      <div style={{ marginBottom: 8 }}>
        <input style={style.input} value={hotkeyInput} onChange={e => setHotkeyInput(e.target.value)} placeholder="ctrl,c" />
        <button style={{ ...style.btn, marginTop: 4 }} onClick={doHotkey} disabled={!status.available}>Hotkey</button>
      </div>
      {result && <div style={{ color: "#888", marginTop: 8 }}>{result}</div>}
    </div>
  );
}
