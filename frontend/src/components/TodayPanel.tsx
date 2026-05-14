import { useEffect, useState } from "react";

type BriefingData = {
  greeting: string;
  date: string;
  summary: string;
  tasks: { due_today: string[]; overdue: string[]; open_total: number };
  reminders: string[];
  email: { count: number };
  follow_ups: Array<{ name: string }>;
  focus_today: Record<string, unknown>;
};

const PANEL_STYLE: React.CSSProperties = {
  background: "#0a1628",
  color: "#e6f1ff",
  fontFamily: "'Share Tech Mono', 'Courier New', monospace",
  padding: "20px 24px",
  minWidth: 340,
  display: "flex",
  flexDirection: "column",
  gap: 16,
};

const LABEL_STYLE: React.CSSProperties = {
  color: "#00d4ff",
  fontSize: 10,
  letterSpacing: "0.15em",
  textTransform: "uppercase",
  marginBottom: 4,
};

const SECTION_STYLE: React.CSSProperties = {
  borderLeft: "2px solid #00d4ff22",
  paddingLeft: 12,
};

export function TodayPanel() {
  const [data, setData] = useState<BriefingData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    let cancelled = false;
    fetch("/api/briefing/today")
      .then((res) => {
        if (!res.ok) throw new Error("not ok");
        return res.json() as Promise<BriefingData>;
      })
      .then((json) => {
        if (!cancelled) {
          setData(json);
          setLoading(false);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError(true);
          setLoading(false);
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) {
    return (
      <div style={PANEL_STYLE}>
        <span style={{ color: "#00d4ff", letterSpacing: "0.12em", fontSize: 13 }}>
          LADE BRIEFING...
        </span>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div style={PANEL_STYLE}>
        <span style={{ color: "#8aa1bd", fontSize: 13 }}>Briefing nicht verfuegbar</span>
      </div>
    );
  }

  const dueTodayCount = data.tasks.due_today.length;
  const overdueCount = data.tasks.overdue.length;
  const visibleReminders = data.reminders.slice(0, 3);

  return (
    <div style={PANEL_STYLE}>
      {/* Greeting */}
      <div>
        <div style={{ fontSize: 18, fontWeight: 700, color: "#e6f1ff", letterSpacing: "0.05em" }}>
          {data.greeting}
        </div>
        <div style={{ fontSize: 11, color: "#8aa1bd", marginTop: 2 }}>{data.date}</div>
      </div>

      {/* Tasks */}
      <div style={SECTION_STYLE}>
        <div style={LABEL_STYLE}>Aufgaben</div>
        <div style={{ display: "flex", gap: 20, fontSize: 13 }}>
          <span>
            <span style={{ color: "#00d4ff", fontWeight: 700 }}>{dueTodayCount}</span>
            <span style={{ color: "#8aa1bd", marginLeft: 4 }}>heute faellig</span>
          </span>
          <span>
            <span
              style={{ color: overdueCount > 0 ? "#ffb800" : "#00ff88", fontWeight: 700 }}
            >
              {overdueCount}
            </span>
            <span style={{ color: "#8aa1bd", marginLeft: 4 }}>ueberfaellig</span>
          </span>
          <span>
            <span style={{ color: "#e6f1ff", fontWeight: 700 }}>{data.tasks.open_total}</span>
            <span style={{ color: "#8aa1bd", marginLeft: 4 }}>offen gesamt</span>
          </span>
        </div>
      </div>

      {/* Reminders */}
      <div style={SECTION_STYLE}>
        <div style={LABEL_STYLE}>Erinnerungen</div>
        {visibleReminders.length === 0 ? (
          <span style={{ color: "#8aa1bd", fontSize: 12 }}>Keine Erinnerungen</span>
        ) : (
          <ul style={{ margin: 0, padding: 0, listStyle: "none", display: "flex", flexDirection: "column", gap: 4 }}>
            {visibleReminders.map((reminder, idx) => (
              <li key={idx} style={{ fontSize: 13, display: "flex", gap: 8, alignItems: "flex-start" }}>
                <span style={{ color: "#00d4ff", flexShrink: 0 }}>›</span>
                <span>{reminder}</span>
              </li>
            ))}
          </ul>
        )}
      </div>

      {/* Email */}
      <div style={SECTION_STYLE}>
        <div style={LABEL_STYLE}>E-Mails</div>
        <div style={{ fontSize: 13 }}>
          <span style={{ color: data.email.count > 0 ? "#ffb800" : "#00ff88", fontWeight: 700 }}>
            {data.email.count}
          </span>
          <span style={{ color: "#8aa1bd", marginLeft: 6 }}>neue Nachrichten</span>
        </div>
      </div>

      {/* Summary */}
      <div style={{ borderTop: "1px solid #00d4ff22", paddingTop: 12 }}>
        <div style={{ fontSize: 12, color: "#8aa1bd", lineHeight: 1.55 }}>{data.summary}</div>
      </div>
    </div>
  );
}
