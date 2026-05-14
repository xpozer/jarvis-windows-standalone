import React, { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000";

interface Check {
  id: string;
  label: string;
  ok: boolean;
  detail: string;
  fix: string | null;
}

interface DoctorResult {
  total: number;
  passed: number;
  failed_count: number;
  status: string;
  checks: Check[];
}

export const DoctorPanel: React.FC = () => {
  const [result, setResult] = useState<DoctorResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [repairing, setRepairing] = useState(false);

  const runCheck = async () => {
    setLoading(true);
    try {
      const r = await fetch(`${API}/api/doctor/check`);
      setResult(await r.json());
    } finally {
      setLoading(false);
    }
  };

  const repairAll = async () => {
    setRepairing(true);
    try {
      await fetch(`${API}/api/doctor/repair/all`, { method: "POST" });
      await runCheck();
    } finally {
      setRepairing(false);
    }
  };

  useEffect(() => { runCheck(); }, []);

  const statusColor = result?.status === "ok" ? "#4caf50" : "#f44336";

  return (
    <div style={{ fontFamily: "monospace", maxWidth: 640 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
        <span style={{ color: "#4caf50", fontWeight: 700, fontSize: "1rem" }}>DOCTOR</span>
        <div style={{ display: "flex", gap: 8 }}>
          <button onClick={runCheck} disabled={loading} style={btnStyle("#1e3a2e", "#4caf50")}>
            {loading ? "..." : "CHECK"}
          </button>
          {result && result.failed_count > 0 && (
            <button onClick={repairAll} disabled={repairing} style={btnStyle("#3a1a0a", "#ff9800")}>
              {repairing ? "..." : "AUTO-REPAIR"}
            </button>
          )}
        </div>
      </div>

      {result && (
        <>
          <div style={{ color: statusColor, marginBottom: 10, fontSize: "0.85rem" }}>
            {result.passed}/{result.total} Checks OK
            {result.failed_count > 0 && ` — ${result.failed_count} Problem${result.failed_count > 1 ? "e" : ""}`}
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
            {result.checks.map(c => (
              <div key={c.id} style={{
                display: "flex", justifyContent: "space-between", alignItems: "flex-start",
                padding: "6px 10px", borderRadius: 4,
                background: c.ok ? "#071209" : "#1a0a05",
                border: `1px solid ${c.ok ? "#1e3a2e" : "#5a2a0a"}`,
              }}>
                <div>
                  <span style={{ color: c.ok ? "#4caf50" : "#f44336", marginRight: 8, fontSize: "0.8rem" }}>
                    {c.ok ? "✓" : "✗"}
                  </span>
                  <span style={{ color: c.ok ? "#ccc" : "#fff", fontSize: "0.8rem" }}>{c.label}</span>
                  {!c.ok && c.fix && (
                    <div style={{ color: "#888", fontSize: "0.7rem", marginTop: 2, paddingLeft: 18 }}>
                      Fix: {c.fix}
                    </div>
                  )}
                </div>
                <span style={{ color: "#555", fontSize: "0.7rem", textAlign: "right", maxWidth: 180 }}>
                  {c.detail}
                </span>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
};

const btnStyle = (bg: string, color: string): React.CSSProperties => ({
  background: bg,
  color,
  border: `1px solid ${color}`,
  borderRadius: 3,
  padding: "3px 10px",
  cursor: "pointer",
  fontFamily: "monospace",
  fontWeight: 700,
  fontSize: "0.75rem",
});

export default DoctorPanel;
