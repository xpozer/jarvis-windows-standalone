import React, { useState } from "react";

const API = "http://127.0.0.1:8000";

interface McpServer {
  id: string;
  name: string;
  url: string;
  status: string;
  tool_count?: number;
  tools?: { name: string; description: string; risk_level: string }[];
}

interface Props {
  server: McpServer;
  onRefresh: () => void;
}

export const McpServerCard: React.FC<Props> = ({ server, onRefresh }) => {
  const [loading, setLoading] = useState(false);

  const refresh = async () => {
    setLoading(true);
    await fetch(`${API}/api/mcp/servers/${server.id}/refresh`, { method: "POST" });
    setLoading(false);
    onRefresh();
  };

  const statusColor = server.status === "online" ? "#4caf50" : server.status === "offline" ? "#f44336" : "#ff9800";

  return (
    <div style={{
      border: "1px solid #1e3a2e",
      borderRadius: 6,
      padding: "12px 16px",
      marginBottom: 10,
      background: "#0d1f18",
      fontFamily: "monospace",
    }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <span style={{ color: "#4caf50", fontWeight: 700 }}>{server.name}</span>
          <span style={{ color: "#555", marginLeft: 10, fontSize: "0.8rem" }}>{server.url}</span>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <span style={{ color: statusColor, fontSize: "0.75rem", fontWeight: 700 }}>
            ● {server.status.toUpperCase()}
          </span>
          {server.tool_count !== undefined && (
            <span style={{ color: "#888", fontSize: "0.75rem" }}>{server.tool_count} tools</span>
          )}
          <button
            onClick={refresh}
            disabled={loading}
            style={{
              background: "transparent",
              border: "1px solid #1e3a2e",
              color: "#4caf50",
              borderRadius: 3,
              padding: "2px 8px",
              cursor: "pointer",
              fontSize: "0.75rem",
              fontFamily: "monospace",
            }}
          >
            {loading ? "..." : "REFRESH"}
          </button>
        </div>
      </div>

      {server.tools && server.tools.length > 0 && (
        <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 4 }}>
          {server.tools.map(t => (
            <span key={t.name} style={{
              background: "#071209",
              border: "1px solid #1e3a2e",
              color: "#888",
              borderRadius: 3,
              padding: "1px 6px",
              fontSize: "0.7rem",
            }}>
              {t.name}
            </span>
          ))}
        </div>
      )}
    </div>
  );
};

export default McpServerCard;
