import { useEffect, useState } from "react";
import { useWebSocket } from "./useWebSocket";

export interface AuditEntry {
  id?: string;
  ts?: string;
  action?: string;
  agent?: string;
  tool?: string | null;
  risk_level?: string;
  result?: string | null;
  error?: string | null;
}

type AuditMessage =
  | { type: "snapshot"; entries: AuditEntry[] }
  | { type: "entry"; entry: AuditEntry };

export interface AuditStreamView {
  entries: AuditEntry[];
  state: "connecting" | "open" | "closed";
}

const MAX_ENTRIES = 5;

export function useAuditStream(): AuditStreamView {
  const ws = useWebSocket<AuditMessage>("/ws/audit");
  const [entries, setEntries] = useState<AuditEntry[]>([]);

  useEffect(() => {
    const msg = ws.data;
    if (!msg) return;
    if (msg.type === "snapshot") {
      setEntries(msg.entries.slice(-MAX_ENTRIES).reverse());
    } else if (msg.type === "entry" && msg.entry) {
      setEntries((prev) => [msg.entry, ...prev].slice(0, MAX_ENTRIES));
    }
  }, [ws.data]);

  return { entries, state: ws.state };
}
