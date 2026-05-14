import React, { useState } from "react";

const API = "http://127.0.0.1:8000";

export const EmergencyStop: React.FC = () => {
  const [fired, setFired] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleStop = async () => {
    if (!window.confirm("Alle aktiven Agenten stoppen?")) return;
    setLoading(true);
    try {
      await fetch(`${API}/api/agents/emergency-stop`, { method: "POST" });
      setFired(true);
    } catch {
      alert("Emergency Stop fehlgeschlagen.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <button
      onClick={handleStop}
      disabled={loading || fired}
      style={{
        background: fired ? "#1a0a0a" : "#8b0000",
        color: fired ? "#f44336" : "#fff",
        border: "1px solid #f44336",
        borderRadius: 4,
        padding: "6px 14px",
        fontFamily: "monospace",
        fontWeight: 700,
        fontSize: "0.8rem",
        letterSpacing: "0.06em",
        cursor: fired ? "default" : "pointer",
        opacity: loading ? 0.6 : 1,
      }}
    >
      {fired ? "STOPPED" : loading ? "..." : "EMERGENCY STOP"}
    </button>
  );
};

export default EmergencyStop;
