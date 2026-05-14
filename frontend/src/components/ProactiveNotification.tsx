import { useEffect, useState } from "react";

interface Notification {
  id: string;
  title: string;
  body: string;
  action: string;
  risk: string;
  created_at: string;
}

export default function ProactiveNotification() {
  const [notifications, setNotifications] = useState<Notification[]>([]);

  const load = async () => {
    try {
      const r = await fetch("/api/proactive/notifications?limit=5");
      const data = await r.json();
      setNotifications(data.notifications ?? []);
    } catch {
      // silent
    }
  };

  const dismiss = async (id: string) => {
    await fetch(`/api/proactive/notifications/${id}/dismiss`, { method: "POST" });
    setNotifications((prev) => prev.filter((n) => n.id !== id));
  };

  useEffect(() => {
    load();
    const interval = setInterval(load, 60_000);
    return () => clearInterval(interval);
  }, []);

  if (notifications.length === 0) return null;

  const riskColor: Record<string, string> = {
    low: "#00ff88",
    medium: "#ffaa00",
    high: "#ff4444",
  };

  return (
    <div style={{ position: "fixed", bottom: 24, right: 24, zIndex: 9000, display: "flex", flexDirection: "column", gap: 8, maxWidth: 340 }}>
      {notifications.map((n) => (
        <div
          key={n.id}
          style={{
            background: "#1a1a2e",
            border: `1px solid ${riskColor[n.risk] ?? "#444"}`,
            borderRadius: 6,
            padding: "10px 14px",
            color: "#e0e0e0",
            fontSize: 13,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 4 }}>
            <span style={{ fontWeight: 600, color: riskColor[n.risk] ?? "#aaa" }}>{n.title}</span>
            <button
              onClick={() => dismiss(n.id)}
              style={{ background: "none", border: "none", color: "#888", cursor: "pointer", fontSize: 16, lineHeight: 1 }}
            >
              ×
            </button>
          </div>
          <p style={{ margin: 0, color: "#b0b0b0", lineHeight: 1.4 }}>{n.body}</p>
        </div>
      ))}
    </div>
  );
}
