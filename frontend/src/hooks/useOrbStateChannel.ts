import { useEffect, useState } from "react";
import { useWebSocket } from "./useWebSocket";

export type OrbServerState = "idle" | "listening" | "thinking" | "speaking" | "error";

export interface OrbPulse {
  state: OrbServerState;
  duration_ms: number;
  reason?: string;
}

export interface OrbStateChannelView {
  pulse: OrbServerState | null;
  reason: string | null;
  /** ms remaining until the current pulse expires; 0 when idle */
  remainingMs: number;
  state: "connecting" | "open" | "closed";
}

export function useOrbStateChannel(): OrbStateChannelView {
  const ws = useWebSocket<OrbPulse>("/ws/orb-state");
  const [activePulse, setActivePulse] = useState<OrbPulse | null>(null);
  const [pulseStartedAt, setPulseStartedAt] = useState<number>(0);
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    const data = ws.data;
    if (!data) return;
    if (!data.state || data.state === "idle" || !data.duration_ms || data.duration_ms <= 0) {
      setActivePulse(null);
      setPulseStartedAt(0);
      return;
    }
    setActivePulse(data);
    setPulseStartedAt(Date.now());
  }, [ws.data]);

  useEffect(() => {
    if (!activePulse) return;
    const id = window.setInterval(() => setNow(Date.now()), 100);
    return () => window.clearInterval(id);
  }, [activePulse]);

  let remainingMs = 0;
  let pulse: OrbServerState | null = null;
  let reason: string | null = null;
  if (activePulse) {
    const elapsed = now - pulseStartedAt;
    const remaining = activePulse.duration_ms - elapsed;
    if (remaining > 0) {
      remainingMs = remaining;
      pulse = activePulse.state;
      reason = activePulse.reason ?? null;
    }
  }

  return { pulse, reason, remainingMs, state: ws.state };
}
