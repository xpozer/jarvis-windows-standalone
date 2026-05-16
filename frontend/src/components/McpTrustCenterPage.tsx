import { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000";

type TrustLevel = "trusted" | "sandboxed" | "blocked";

type McpTool = { name: string; description?: string; risk_level?: string };

type McpServer = {
  id: string;
  name: string;
  url: string;
  status: string;
  trust_level: TrustLevel;
  tool_count?: number;
  tools?: McpTool[];
};

const TRUST_COLORS: Record<TrustLevel, string> = {
  trusted: "#00ff88",
  sandboxed: "#ffb800",
  blocked: "#ff4444",
};

const TRUST_LABELS: Record<TrustLevel, string> = {
  trusted: "TRUSTED",
  sandboxed: "SANDBOXED",
  blocked: "BLOCKED",
};

export function McpTrustCenterPage() {
  const [servers, setServers] = useState<McpServer[]>([]);
  const [loading, setLoading] = useState(true);
  const [addUrl, setAddUrl] = useState("");
  const [addName, setAddName] = useState("");
  const [adding, setAdding] = useState(false);
  const [expanded, setExpanded] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    try {
      const res = await fetch(`${API}/api/mcp/servers`);
      const data = await res.json();
      setServers(Array.isArray(data.servers) ? data.servers : []);
    } catch { setServers([]); }
    setLoading(false);
  }

  useEffect(() => { load(); }, []);

  async function addServer() {
    if (!addUrl.trim()) return;
    setAdding(true);
    await fetch(`${API}/api/mcp/servers`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: addName.trim() || addUrl.trim(), url: addUrl.trim() }),
    });
    setAddUrl(""); setAddName(""); setAdding(false);
    load();
  }

  async function setTrust(id: string, level: TrustLevel) {
    await fetch(`${API}/api/mcp/servers/${id}/trust`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ trust_level: level, tool_overrides: {} }),
    });
    load();
  }

  async function refresh(id: string) {
    await fetch(`${API}/api/mcp/servers/${id}/refresh`, { method: "POST" });
    load();
  }

  async function remove(id: string) {
    await fetch(`${API}/api/mcp/servers/${id}`, { method: "DELETE" });
    load();
  }

  return (
    <div className="aufg-root">
      <div className="calc-title">MCP TRUST CENTER</div>
      <div className="set-hint" style={{ marginTop: -8 }}>
        MCP-Server hinzufügen, Vertrauensstufe setzen und Tools prüfen.
      </div>

      {/* Add server */}
      <div className="aufg-section">
        <div className="sap-label">SERVER HINZUFÜGEN</div>
        <div style={{ display: "flex", gap: 8, marginTop: 8, flexWrap: "wrap" }}>
          <input
            className="termin-parse-input"
            style={{ flex: 2, minWidth: 180 }}
            placeholder="URL (z.B. http://localhost:3000)"
            value={addUrl}
            onChange={e => setAddUrl(e.target.value)}
            onKeyDown={e => e.key === "Enter" && addServer()}
          />
          <input
            className="termin-parse-input"
            style={{ flex: 1, minWidth: 120 }}
            placeholder="Name (optional)"
            value={addName}
            onChange={e => setAddName(e.target.value)}
            onKeyDown={e => e.key === "Enter" && addServer()}
          />
          <button className="termin-parse-btn" onClick={addServer} disabled={adding || !addUrl.trim()}>
            {adding ? "..." : "HINZUFÜGEN"}
          </button>
        </div>
      </div>

      {/* Server list */}
      <div className="aufg-section">
        <div className="sap-label">
          SERVER ({servers.length})
          <button className="termin-parse-btn" style={{ marginLeft: 12, fontSize: 10 }} onClick={load}>
            AKTUALISIEREN
          </button>
        </div>

        {loading && <div className="set-hint">Lade...</div>}
        {!loading && servers.length === 0 && (
          <div className="set-hint">Keine MCP-Server konfiguriert.</div>
        )}

        {servers.map(server => {
          const trust = (server.trust_level as TrustLevel) || "sandboxed";
          const isExpanded = expanded === server.id;
          return (
            <div key={server.id} className="aufg-item" style={{ flexDirection: "column", alignItems: "stretch", gap: 8 }}>
              {/* Header row */}
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <span style={{ color: "#e6f1ff", fontWeight: 700 }}>{server.name}</span>
                  <span style={{ color: "#8aa1bd", fontSize: 11, marginLeft: 8 }}>{server.url}</span>
                </div>
                <div style={{ display: "flex", gap: 6, alignItems: "center", flexShrink: 0 }}>
                  <span style={{ color: server.status === "online" ? "#00ff88" : "#ff4444", fontSize: 10, fontWeight: 700 }}>
                    ● {server.status?.toUpperCase() ?? "UNKNOWN"}
                  </span>
                  <span style={{
                    background: TRUST_COLORS[trust] + "22",
                    color: TRUST_COLORS[trust],
                    border: `1px solid ${TRUST_COLORS[trust]}44`,
                    borderRadius: 8,
                    padding: "1px 7px",
                    fontSize: 10,
                    fontWeight: 700,
                  }}>
                    {TRUST_LABELS[trust]}
                  </span>
                  <button className="termin-parse-btn" style={{ fontSize: 10 }} onClick={() => refresh(server.id)}>PING</button>
                  <button className="termin-parse-btn" style={{ fontSize: 10 }} onClick={() => setExpanded(isExpanded ? null : server.id)}>
                    {isExpanded ? "▲" : "▼"}
                  </button>
                </div>
              </div>

              {/* Trust controls (expanded) */}
              {isExpanded && (
                <div style={{ paddingLeft: 8, borderLeft: "2px solid #00d4ff22" }}>
                  <div className="sap-label" style={{ marginBottom: 6 }}>VERTRAUENSSTUFE</div>
                  <div style={{ display: "flex", gap: 6, marginBottom: 10 }}>
                    {(["trusted", "sandboxed", "blocked"] as TrustLevel[]).map(level => (
                      <button
                        key={level}
                        className="termin-parse-btn"
                        style={{
                          fontSize: 10,
                          background: trust === level ? TRUST_COLORS[level] + "33" : undefined,
                          color: TRUST_COLORS[level],
                          border: `1px solid ${TRUST_COLORS[level]}66`,
                          fontWeight: trust === level ? 700 : 400,
                        }}
                        onClick={() => setTrust(server.id, level)}
                      >
                        {TRUST_LABELS[level]}
                      </button>
                    ))}
                  </div>

                  {server.tools && server.tools.length > 0 && (
                    <>
                      <div className="sap-label" style={{ marginBottom: 4 }}>
                        TOOLS ({server.tools.length})
                      </div>
                      <div style={{ display: "flex", flexWrap: "wrap", gap: 4, marginBottom: 8 }}>
                        {server.tools.map(tool => (
                          <span key={tool.name} style={{
                            background: "#0a1628",
                            border: "1px solid #00d4ff22",
                            color: "#8aa1bd",
                            borderRadius: 4,
                            padding: "2px 7px",
                            fontSize: 10,
                          }} title={tool.description}>
                            {tool.name}
                            {tool.risk_level && <span style={{ color: "#ffb800", marginLeft: 4 }}>{tool.risk_level}</span>}
                          </span>
                        ))}
                      </div>
                    </>
                  )}

                  <button
                    className="termin-parse-btn"
                    style={{ fontSize: 10, color: "#ff4444", borderColor: "#ff444444" }}
                    onClick={() => remove(server.id)}
                  >
                    ENTFERNEN
                  </button>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
