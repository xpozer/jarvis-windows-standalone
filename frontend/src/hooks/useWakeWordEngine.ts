import { useEffect, useRef, useState } from "react";

export interface WakeStatus {
  available: boolean;
  running: boolean;
  model?: string;
  threshold?: number;
  load_error?: string | null;
}

export interface WakeEvent {
  type: "status" | "started" | "stopped" | "trigger" | "transcript";
  text?: string;
  score?: number;
  available?: boolean;
  running?: boolean;
  model?: string;
  threshold?: number;
}

export interface UseWakeWordEngineResult {
  status: WakeStatus;
  lastTrigger: WakeEvent | null;
  start: (threshold?: number) => Promise<void>;
  stop: () => Promise<void>;
}

export function useWakeWordEngine(
  onTranscript: (text: string) => void,
): UseWakeWordEngineResult {
  const [status, setStatus] = useState<WakeStatus>({ available: false, running: false });
  const [lastTrigger, setLastTrigger] = useState<WakeEvent | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const callbackRef = useRef(onTranscript);

  useEffect(() => {
    callbackRef.current = onTranscript;
  }, [onTranscript]);

  // Initial status fetch
  useEffect(() => {
    fetch("/voice/wake/status")
      .then((r) => r.json())
      .then((data) => setStatus({
        available: !!data.available,
        running: !!data.running,
        model: data.model,
        threshold: data.threshold,
        load_error: data.load_error,
      }))
      .catch(() => { /* ignore */ });
  }, []);

  // WebSocket subscription
  useEffect(() => {
    let cancelled = false;
    let retryDelay = 1000;
    let retryTimer: ReturnType<typeof setTimeout> | null = null;

    function connect() {
      if (cancelled) return;
      const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
      const url = `${proto}//${window.location.host}/ws/wake`;
      const ws = new WebSocket(url);
      wsRef.current = ws;
      ws.onmessage = (msg) => {
        try {
          const evt: WakeEvent = JSON.parse(msg.data);
          if (evt.type === "status") {
            setStatus({
              available: !!evt.available,
              running: !!evt.running,
              model: evt.model,
              threshold: evt.threshold,
            });
          } else if (evt.type === "started") {
            setStatus((s) => ({ ...s, running: true, threshold: evt.threshold ?? s.threshold }));
          } else if (evt.type === "stopped") {
            setStatus((s) => ({ ...s, running: false }));
          } else if (evt.type === "trigger") {
            setLastTrigger(evt);
          } else if (evt.type === "transcript") {
            const text = (evt.text || "").trim();
            if (text) callbackRef.current(text);
          }
        } catch { /* ignore parse */ }
      };
      ws.onclose = () => {
        if (cancelled) return;
        if (retryTimer) clearTimeout(retryTimer);
        retryTimer = setTimeout(connect, retryDelay);
        retryDelay = Math.min(retryDelay * 2, 8000);
      };
      ws.onopen = () => { retryDelay = 1000; };
    }

    connect();
    return () => {
      cancelled = true;
      if (retryTimer) clearTimeout(retryTimer);
      try { wsRef.current?.close(); } catch { /* ignore */ }
    };
  }, []);

  const start = async (threshold?: number) => {
    try {
      const res = await fetch("/voice/wake/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(threshold !== undefined ? { threshold } : {}),
      });
      const data = await res.json();
      if (data.ok) {
        setStatus((s) => ({ ...s, running: true, threshold: data.threshold ?? s.threshold }));
      } else if (data.error) {
        console.warn("[wake] start failed:", data.error, data.load_error);
      }
    } catch (err) {
      console.warn("[wake] start error:", err);
    }
  };

  const stop = async () => {
    try {
      await fetch("/voice/wake/stop", { method: "POST" });
      setStatus((s) => ({ ...s, running: false }));
    } catch { /* ignore */ }
  };

  return { status, lastTrigger, start, stop };
}
