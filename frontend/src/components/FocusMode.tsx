import { useEffect, useState } from "react";

interface FocusStatus {
  active: boolean;
  dnd: boolean;
  mode: string;
  goal: string;
  duration_minutes: number;
  elapsed_minutes: number | null;
  remaining_minutes: number | null;
  pomodoro_count: number;
}

export default function FocusMode() {
  const [status, setStatus] = useState<FocusStatus | null>(null);
  const [goal, setGoal] = useState("");
  const [accomplishment, setAccomplishment] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  const load = async () => {
    const r = await fetch("/focus/status");
    setStatus(await r.json());
  };

  useEffect(() => {
    load();
    const t = setInterval(load, 30_000);
    return () => clearInterval(t);
  }, []);

  const start = async (mode = "focus") => {
    await fetch("/focus/start", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ goal, mode }),
    });
    setMsg(null);
    load();
  };

  const end = async () => {
    await fetch("/focus/end", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ accomplishment }),
    });
    setAccomplishment("");
    setMsg("Session beendet.");
    load();
  };

  const s = {
    wrap: { background: "#12122a", border: "1px solid #1e1e3a", borderRadius: 8, padding: 16, color: "#e0e0e0", fontSize: 13 } as const,
    btn: { background: "#1a3a2a", border: "1px solid #00ff8833", color: "#00ff88", borderRadius: 4, padding: "6px 14px", cursor: "pointer", fontSize: 12, marginRight: 6 } as const,
    input: { background: "#0d0d1a", border: "1px solid #2a2a4a", borderRadius: 4, color: "#e0e0e0", padding: "6px 10px", fontSize: 12, width: "100%" } as const,
  };

  if (!status) return null;

  return (
    <div style={s.wrap}>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 12 }}>
        <span style={{ color: "#00ff88", fontWeight: 600 }}>Fokus-Modus</span>
        <span style={{ color: "#555", fontSize: 11 }}>🍅 {status.pomodoro_count} heute</span>
      </div>

      {status.active ? (
        <>
          <div style={{ marginBottom: 10 }}>
            <div style={{ color: "#ffaa00", fontWeight: 600, marginBottom: 4 }}>
              {status.mode === "focus" ? "Fokus-Session aktiv" : "Pause"}
            </div>
            {status.goal && <div style={{ color: "#888", marginBottom: 6 }}>{status.goal}</div>}
            <div style={{ fontSize: 28, fontWeight: 800, color: "#00ff88", marginBottom: 6 }}>
              {status.remaining_minutes ?? "—"} min
            </div>
            <div style={{ color: "#555", fontSize: 11 }}>verbleibend von {status.duration_minutes} min</div>
          </div>
          <input style={{ ...s.input, marginBottom: 8 }} value={accomplishment} onChange={e => setAccomplishment(e.target.value)} placeholder="Was hast du erledigt?" />
          <button style={s.btn} onClick={end}>Session beenden</button>
        </>
      ) : (
        <>
          <input style={{ ...s.input, marginBottom: 8 }} value={goal} onChange={e => setGoal(e.target.value)} placeholder="Ziel für diese Session..." />
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            <button style={s.btn} onClick={() => start("focus")}>25 min Fokus</button>
            <button style={{ ...s.btn, color: "#0088ff", borderColor: "#0088ff33" }} onClick={() => start("short_break")}>5 min Pause</button>
            <button style={{ ...s.btn, color: "#888", borderColor: "#33333a" }} onClick={() => start("long_break")}>15 min Pause</button>
          </div>
        </>
      )}
      {msg && <div style={{ marginTop: 8, color: "#888" }}>{msg}</div>}
    </div>
  );
}
