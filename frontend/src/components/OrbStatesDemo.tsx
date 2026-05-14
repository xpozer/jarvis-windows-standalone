import { useEffect, useState } from "react";
import { Orb, type OrbState } from "./Orb";

const STATES: OrbState[] = ["idle", "listening", "thinking", "speaking", "error"];

export function OrbStatesDemo() {
  const [active, setActive] = useState<OrbState>("idle");
  const [auto, setAuto] = useState(false);

  useEffect(() => {
    if (!auto) return;
    let i = 0;
    const id = window.setInterval(() => {
      i = (i + 1) % STATES.length;
      setActive(STATES[i]);
    }, 2000);
    return () => window.clearInterval(id);
  }, [auto]);

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        background: "radial-gradient(ellipse at center, #05080d 0%, #000 100%)",
        color: "#e6f1ff",
        fontFamily: "ui-monospace, monospace",
        display: "grid",
        gridTemplateRows: "auto 1fr auto",
        padding: "16px",
        gap: "12px",
      }}
    >
      <header style={{ display: "flex", gap: "8px", justifyContent: "center", flexWrap: "wrap" }}>
        {STATES.map((s) => (
          <button
            key={s}
            type="button"
            onClick={() => {
              setAuto(false);
              setActive(s);
            }}
            style={{
              padding: "6px 12px",
              border: `1px solid ${s === active ? "#00d4ff" : "rgba(0,212,255,0.25)"}`,
              background: s === active ? "rgba(0,212,255,0.12)" : "rgba(10,14,20,0.6)",
              color: "#00d4ff",
              fontFamily: "inherit",
              fontSize: "11px",
              letterSpacing: "0.1em",
              textTransform: "uppercase",
              borderRadius: "6px",
              cursor: "pointer",
            }}
          >
            {s}
          </button>
        ))}
        <button
          type="button"
          onClick={() => setAuto((v) => !v)}
          style={{
            padding: "6px 12px",
            border: "1px solid rgba(255,184,0,0.35)",
            background: auto ? "rgba(255,184,0,0.18)" : "transparent",
            color: "#ffb800",
            fontFamily: "inherit",
            fontSize: "11px",
            letterSpacing: "0.1em",
            textTransform: "uppercase",
            borderRadius: "6px",
            cursor: "pointer",
          }}
        >
          {auto ? "Auto on" : "Auto off"}
        </button>
      </header>
      <div style={{ display: "grid", placeItems: "center" }}>
        <div style={{ width: "min(45vmin, 50vh, 720px)", aspectRatio: "1 / 1" }}>
          <Orb state={active} typingActivity={0} heatmapActive={active === "speaking"} eventSignal={null} />
        </div>
      </div>
      <footer style={{ textAlign: "center", fontSize: "11px", color: "#5b6b82" }}>
        State: <b style={{ color: "#00d4ff" }}>{active}</b> &middot; F2 Demo &middot; aktivieren via `?orb-demo=1`
      </footer>
    </div>
  );
}
