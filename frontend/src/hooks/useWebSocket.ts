import { useEffect, useRef, useState } from "react";

export type WsState = "connecting" | "open" | "closed";

export interface UseWebSocketResult<T> {
  data: T | null;
  state: WsState;
  attempts: number;
}

const BACKOFFS = [1000, 2000, 4000, 8000];

function buildUrl(path: string): string {
  if (path.startsWith("ws://") || path.startsWith("wss://")) return path;
  if (typeof window === "undefined") return path;
  const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
  const host = window.location.host || "127.0.0.1:8000";
  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  return `${proto}//${host}${cleanPath}`;
}

export function useWebSocket<T = unknown>(path: string | null): UseWebSocketResult<T> {
  const [data, setData] = useState<T | null>(null);
  const [state, setState] = useState<WsState>("connecting");
  const [attempts, setAttempts] = useState(0);
  const sockRef = useRef<WebSocket | null>(null);
  const closedRef = useRef(false);

  useEffect(() => {
    if (!path) {
      setState("closed");
      return;
    }
    closedRef.current = false;
    let attempt = 0;
    let timer: number | null = null;

    const connect = () => {
      if (closedRef.current) return;
      setState("connecting");
      const url = buildUrl(path);
      let ws: WebSocket;
      try {
        ws = new WebSocket(url);
      } catch {
        scheduleReconnect();
        return;
      }
      sockRef.current = ws;
      ws.onopen = () => {
        if (closedRef.current) {
          ws.close();
          return;
        }
        attempt = 0;
        setAttempts(0);
        setState("open");
      };
      ws.onmessage = (event) => {
        try {
          const parsed = JSON.parse(event.data) as T;
          setData(parsed);
        } catch {
          // ignore non-JSON frames
        }
      };
      ws.onerror = () => {
        // swallow; onclose will fire next
      };
      ws.onclose = () => {
        if (closedRef.current) return;
        setState("closed");
        scheduleReconnect();
      };
    };

    const scheduleReconnect = () => {
      const delay = BACKOFFS[Math.min(attempt, BACKOFFS.length - 1)];
      attempt += 1;
      setAttempts(attempt);
      timer = window.setTimeout(connect, delay);
    };

    connect();
    return () => {
      closedRef.current = true;
      if (timer != null) window.clearTimeout(timer);
      if (sockRef.current) {
        try { sockRef.current.close(); } catch { /* noop */ }
      }
    };
  }, [path]);

  return { data, state, attempts };
}
