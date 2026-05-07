import { useEffect, useState } from "react";
import { useWebSocket } from "./useWebSocket";

export interface TelemetryFrame {
  ts: number;
  metrics: Record<string, unknown>;
}

export interface TelemetryView {
  raw: TelemetryFrame | null;
  state: "connecting" | "open" | "closed";
  cpuPercent: number;
  memoryPercent: number;
  networkLabel: string;
  latencyMs: number | null;
}

function pickPercent(value: unknown, fallback = 0): number {
  if (typeof value === "number" && Number.isFinite(value)) return value;
  if (value && typeof value === "object" && "percent" in (value as Record<string, unknown>)) {
    const p = (value as Record<string, unknown>).percent;
    if (typeof p === "number") return p;
  }
  return fallback;
}

function pickNetworkLabel(metrics: Record<string, unknown>): string {
  const net = metrics.network;
  if (net && typeof net === "object") {
    const label = (net as Record<string, unknown>).label;
    if (typeof label === "string" && label.length) return label;
  }
  if (typeof navigator !== "undefined") {
    return navigator.onLine ? "ONLINE" : "OFFLINE";
  }
  return "N/A";
}

export function useTelemetry(): TelemetryView {
  const ws = useWebSocket<TelemetryFrame>("/ws/telemetry");
  const [latencyMs, setLatencyMs] = useState<number | null>(null);

  useEffect(() => {
    if (ws.data) {
      const now = Date.now();
      setLatencyMs(Math.max(0, now - ws.data.ts * 1000));
    }
  }, [ws.data]);

  const metrics = (ws.data?.metrics ?? {}) as Record<string, unknown>;
  return {
    raw: ws.data,
    state: ws.state,
    cpuPercent: pickPercent((metrics as any).cpu),
    memoryPercent: pickPercent((metrics as any).memory),
    networkLabel: pickNetworkLabel(metrics),
    latencyMs,
  };
}
