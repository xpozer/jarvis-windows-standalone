import { useEffect, useState } from "react";

type SkillEntry = {
  id: string;
  name: string;
  version: string;
  status: string;
  catalog?: string;
  url?: string;
  checksum?: string;
  installed_at?: string;
  revoked_at?: string;
};

type SkillHealth = {
  health: "ok" | "revoked" | "degraded";
  checks: Record<string, boolean>;
};

const API = "http://localhost:8000";

const containerStyle: React.CSSProperties = {
  padding: "16px 20px",
  color: "#c8d8e8",
  fontFamily: "Share Tech Mono, monospace",
  background: "#0a0e1a",
  minHeight: "100%",
};

const sectionHeaderStyle: React.CSSProperties = {
  fontSize: "11px",
  textTransform: "uppercase",
  letterSpacing: "0.1em",
  color: "#00d4ff",
  borderBottom: "1px solid #1e3a5f",
  paddingBottom: "6px",
  marginBottom: "12px",
  marginTop: "20px",
};

const inputStyle: React.CSSProperties = {
  background: "#0d2035",
  border: "1px solid #1e3a5f",
  color: "#c8d8e8",
  borderRadius: 4,
  padding: "6px 10px",
  fontFamily: "Share Tech Mono, monospace",
  fontSize: "13px",
  width: "100%",
  boxSizing: "border-box",
};

const btnStyle: React.CSSProperties = {
  background: "#0d2035",
  border: "1px solid #1e3a5f",
  color: "#c8d8e8",
  borderRadius: 4,
  padding: "4px 12px",
  cursor: "pointer",
  fontFamily: "Share Tech Mono, monospace",
  fontSize: "12px",
};

const dangerBtnStyle: React.CSSProperties = {
  background: "#2a0d0d",
  border: "1px solid #5f1e1e",
  color: "#ff8888",
  borderRadius: 4,
  padding: "4px 12px",
  cursor: "pointer",
  fontFamily: "Share Tech Mono, monospace",
  fontSize: "12px",
};

function statusBadge(status: string): React.CSSProperties {
  if (status === "installed") return { color: "#00ff88", fontWeight: "bold", fontSize: "11px" };
  if (status === "revoked") return { color: "#ff4444", fontWeight: "bold", fontSize: "11px" };
  return { color: "#ffaa33", fontWeight: "bold", fontSize: "11px" };
}

function healthIndicator(health?: SkillHealth): React.ReactElement {
  if (!health) return <span style={{ color: "#666", fontSize: "12px" }}>—</span>;
  if (health.health === "ok") return <span style={{ color: "#00ff88", fontSize: "13px" }} title="Healthy">✓</span>;
  return <span style={{ color: "#ff4444", fontSize: "13px" }} title={health.health}>✗</span>;
}

export function SkillCompatPage() {
  const [skills, setSkills] = useState<SkillEntry[]>([]);
  const [healthMap, setHealthMap] = useState<Record<string, SkillHealth>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [urlInput, setUrlInput] = useState("");
  const [checksumInput, setChecksumInput] = useState("");
  const [catalogInput, setCatalogInput] = useState("");
  const [installing, setInstalling] = useState(false);
  const [installError, setInstallError] = useState<string | null>(null);
  const [installSuccess, setInstallSuccess] = useState<string | null>(null);

  const [actionLoading, setActionLoading] = useState<Record<string, boolean>>({});
  const [executeResults, setExecuteResults] = useState<Record<string, { ok: boolean; result?: unknown; error?: string }>>({});
  const [execInput, setExecInput] = useState<Record<string, string>>({}); // JSON input per skill

  async function fetchSkillsAndHealth() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API}/skills/compat/installed`);
      const data = await res.json();
      if (!data.ok) throw new Error(data.error ?? "Failed to load skills");
      const list: SkillEntry[] = data.skills ?? [];
      setSkills(list);

      const healthResults = await Promise.allSettled(
        list.map((s) =>
          fetch(`${API}/skills/compat/${s.id}/health`).then((r) => r.json())
        )
      );
      const hmap: Record<string, SkillHealth> = {};
      list.forEach((s, i) => {
        const result = healthResults[i];
        if (result.status === "fulfilled" && result.value.ok) {
          hmap[s.id] = { health: result.value.health, checks: result.value.checks };
        }
      });
      setHealthMap(hmap);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchSkillsAndHealth();
  }, []);

  async function handleInstall() {
    if (!urlInput.trim()) return;
    setInstalling(true);
    setInstallError(null);
    setInstallSuccess(null);
    try {
      const body: Record<string, string> = { url: urlInput.trim() };
      if (checksumInput.trim()) body.checksum = checksumInput.trim();
      if (catalogInput.trim()) body.catalog = catalogInput.trim();
      const res = await fetch(`${API}/skills/compat/install-from-url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error ?? "Install failed");
      setInstallSuccess(`Skill installiert: ${data.skill?.name ?? urlInput}`);
      setUrlInput("");
      setChecksumInput("");
      setCatalogInput("");
      await fetchSkillsAndHealth();
    } catch (e: unknown) {
      setInstallError(e instanceof Error ? e.message : "Install failed");
    } finally {
      setInstalling(false);
    }
  }

  async function handleRevoke(id: string) {
    setActionLoading((prev) => ({ ...prev, [id]: true }));
    try {
      const res = await fetch(`${API}/skills/compat/${id}/revoke`, { method: "POST" });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error ?? "Revoke failed");
      await fetchSkillsAndHealth();
    } catch (e: unknown) {
      console.error("Revoke error:", e);
    } finally {
      setActionLoading((prev) => ({ ...prev, [id]: false }));
    }
  }

  async function handleRollback(id: string) {
    setActionLoading((prev) => ({ ...prev, [id]: true }));
    try {
      const res = await fetch(`${API}/skills/compat/${id}/rollback`, { method: "POST" });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error ?? "Rollback failed");
      await fetchSkillsAndHealth();
    } catch (e: unknown) {
      console.error("Rollback error:", e);
    } finally {
      setActionLoading((prev) => ({ ...prev, [id]: false }));
    }
  }

  async function handleExecute(id: string) {
    setActionLoading(prev => ({ ...prev, [id]: true }));
    try {
      let input: Record<string, unknown> = {};
      try { input = JSON.parse(execInput[id] || "{}"); } catch { input = {}; }
      const res = await fetch(`${API}/skills/compat/${id}/execute`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ input }),
      });
      const data = await res.json();
      setExecuteResults(prev => ({ ...prev, [id]: { ok: data.ok ?? !data.error, result: data.output ?? data.result, error: data.error?.message ?? (data.error ? JSON.stringify(data.error) : undefined) } }));
    } catch (e) {
      setExecuteResults(prev => ({ ...prev, [id]: { ok: false, error: String(e) } }));
    } finally {
      setActionLoading(prev => ({ ...prev, [id]: false }));
    }
  }

  function truncate(s: string | undefined, n: number): string {
    if (!s) return "—";
    return s.length > n ? s.slice(0, n) + "…" : s;
  }

  function formatDate(iso?: string): string {
    if (!iso) return "—";
    try {
      return new Date(iso).toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric" });
    } catch {
      return iso;
    }
  }

  return (
    <div style={containerStyle}>
      <h2 style={{ margin: "0 0 4px 0", fontSize: "16px", color: "#c8d8e8", display: "flex", alignItems: "center", gap: "10px" }}>
        Skill Catalog
        <span style={{
          background: "#0d2035",
          border: "1px solid #1e3a5f",
          color: "#00d4ff",
          borderRadius: "10px",
          padding: "1px 8px",
          fontSize: "11px",
          fontWeight: "normal",
        }}>
          {skills.length}
        </span>
      </h2>

      {/* Install from URL */}
      <div style={sectionHeaderStyle}>Install from URL</div>
      <div style={{ display: "flex", flexDirection: "column", gap: "8px", marginBottom: "8px" }}>
        <input
          style={inputStyle}
          type="text"
          placeholder="https://github.com/.../skill.yml"
          value={urlInput}
          onChange={(e) => setUrlInput(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter") handleInstall(); }}
        />
        <input
          style={{ ...inputStyle, width: "60%" }}
          type="text"
          placeholder="SHA256 Checksum (optional)"
          value={checksumInput}
          onChange={(e) => setChecksumInput(e.target.value)}
        />
        <input
          style={{ ...inputStyle, width: "60%" }}
          type="text"
          placeholder="Catalog (optional)"
          value={catalogInput}
          onChange={(e) => setCatalogInput(e.target.value)}
        />
        <div>
          <button
            style={{ ...btnStyle, opacity: installing || !urlInput.trim() ? 0.5 : 1 }}
            onClick={handleInstall}
            disabled={installing || !urlInput.trim()}
          >
            {installing ? "Installiere…" : "Installieren"}
          </button>
        </div>
        {installError && (
          <div style={{ color: "#ff8888", fontSize: "12px", marginTop: "4px" }}>
            Fehler: {installError}
          </div>
        )}
        {installSuccess && (
          <div style={{ color: "#00ff88", fontSize: "12px", marginTop: "4px" }}>
            {installSuccess}
          </div>
        )}
      </div>

      {/* Skills list */}
      <div style={sectionHeaderStyle}>Installierte Skills</div>

      {loading && (
        <div style={{ color: "#5a8a9f", fontSize: "13px" }}>Lade Skills…</div>
      )}
      {error && !loading && (
        <div style={{ color: "#ff8888", fontSize: "13px" }}>Fehler: {error}</div>
      )}

      {!loading && !error && skills.length === 0 && (
        <div style={{ color: "#5a8a9f", fontSize: "13px", padding: "12px 0" }}>
          Keine Skills installiert. Skills über die URL-Form oben hinzufügen.
        </div>
      )}

      {!loading && skills.map((skill) => {
        const health = healthMap[skill.id];
        const isActioning = actionLoading[skill.id] ?? false;
        return (
          <div
            key={skill.id}
            style={{
              background: "#0d1a2e",
              border: "1px solid #1e3a5f",
              borderRadius: "6px",
              padding: "10px 14px",
              marginBottom: "8px",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "4px" }}>
              <span style={{ fontWeight: "bold", fontSize: "14px", color: "#c8d8e8" }}>{skill.name}</span>
              <span style={{ color: "#5a8a9f", fontSize: "11px" }}>v{skill.version}</span>
              <span style={statusBadge(skill.status)}>[{skill.status}]</span>
              <span style={{ marginLeft: "auto" }} title={`Health: ${health?.health ?? "unknown"}`}>
                {healthIndicator(health)}
              </span>
            </div>

            {health?.checks && (
              <div style={{ display: "flex", gap: "8px", marginBottom: "4px", flexWrap: "wrap" }}>
                {Object.entries(health.checks).map(([k, v]) => (
                  <span key={k} style={{ fontSize: "10px", color: v ? "#00cc88" : "#ff6666" }}>
                    {k}: {v ? "✓" : "✗"}
                  </span>
                ))}
              </div>
            )}

            <div style={{ color: "#5a8a9f", fontSize: "11px", marginBottom: "2px" }}>
              {skill.catalog ? `Catalog: ${truncate(skill.catalog, 40)}` : skill.url ? `URL: ${truncate(skill.url, 40)}` : ""}
            </div>
            <div style={{ color: "#5a8a9f", fontSize: "11px", marginBottom: "6px" }}>
              Installiert: {formatDate(skill.installed_at)}
              {skill.revoked_at ? `  ·  Widerrufen: ${formatDate(skill.revoked_at)}` : ""}
            </div>

            <div style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
              <button
                style={{ ...dangerBtnStyle, opacity: isActioning || skill.status === "revoked" ? 0.5 : 1 }}
                onClick={() => handleRevoke(skill.id)}
                disabled={isActioning || skill.status === "revoked"}
              >
                {isActioning ? "…" : "Widerrufen"}
              </button>
              {skill.status === "revoked" && (
                <button
                  style={{ ...btnStyle, opacity: isActioning ? 0.5 : 1 }}
                  onClick={() => handleRollback(skill.id)}
                  disabled={isActioning}
                >
                  {isActioning ? "…" : "Rollback"}
                </button>
              )}
            </div>
            {skill.status !== "revoked" && (
              <input
                type="text"
                placeholder='Input JSON (z.B. {"query":"test"})'
                value={execInput[skill.id] ?? ""}
                onChange={e => setExecInput(prev => ({ ...prev, [skill.id]: e.target.value }))}
                style={{ marginTop: 4, width: "100%", background: "#0d2035", border: "1px solid #1e3a5f", color: "#c8d8e8", borderRadius: 4, padding: "4px 8px", fontSize: 11, fontFamily: "Share Tech Mono, monospace" }}
              />
            )}
            {skill.status !== "revoked" && (
              <button
                style={{ marginTop: 4, background: "#0d2a1a", border: "1px solid #1e5f3a", color: "#88ffbb", borderRadius: 4, padding: "3px 10px", fontSize: 11, cursor: "pointer", opacity: actionLoading[skill.id] ? 0.5 : 1 }}
                onClick={() => handleExecute(skill.id)}
                disabled={!!actionLoading[skill.id]}
              >
                {actionLoading[skill.id] ? "…" : "Ausführen"}
              </button>
            )}
            {executeResults[skill.id] && (
              <pre style={{ marginTop: 6, background: "#060d18", border: "1px solid #1e3a5f", borderRadius: 4, padding: "6px 8px", fontSize: 10, color: executeResults[skill.id].ok ? "#88ffbb" : "#ff8888", overflow: "auto", maxHeight: 120 }}>
                {executeResults[skill.id].error ? `Fehler: ${executeResults[skill.id].error}` : JSON.stringify(executeResults[skill.id].result, null, 2)}
              </pre>
            )}
          </div>
        );
      })}
    </div>
  );
}
