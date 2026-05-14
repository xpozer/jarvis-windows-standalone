import { useEffect, useMemo, useState } from "react";
import "./security-panel.css";

type Action = {
  id: string;
  type: string;
  risk?: string;
  status?: string;
  message?: string;
  created_at?: string;
  payload?: Record<string, unknown>;
};

type WindowsInfo = {
  apps?: string[];
  folders?: string[];
};

type RemoteStatus = {
  ok?: boolean;
  enabled?: boolean;
  label?: string;
  token_configured?: boolean;
  created_at?: string;
  expires_at?: string;
  last_seen_at?: string;
  auth_header?: string;
  scope?: string;
  token?: string;
};

type VaultCredential = {
  id: string;
  label?: string;
  status?: string;
  source?: string;
  masked?: string;
  expires_at?: string;
};

type VaultStatus = {
  ok?: boolean;
  credentials?: VaultCredential[];
  count?: number;
};

type Props = {
  onSend: (message: string) => void;
};

type LoadState = "idle" | "loading" | "ok" | "error";

function pretty(value: unknown) {
  if (value === undefined) return "";
  if (typeof value === "string") return value;
  try { return JSON.stringify(value, null, 2); } catch { return String(value); }
}

async function requestJson(url: string, options?: RequestInit) {
  const response = await fetch(url, { cache: "no-store", ...options });
  const text = await response.text();
  let data: unknown = text;
  try { data = text ? JSON.parse(text) : {}; } catch {}
  if (!response.ok) {
    const detail = data && typeof data === "object" && "detail" in data ? String((data as { detail: unknown }).detail) : text || `HTTP ${response.status}`;
    throw new Error(detail);
  }
  return data;
}

function actionText(action: Action) {
  const payload = action.payload || {};
  if (action.type === "tool_run") return `Werkzeug ${payload.tool_id || "unbekannt"}`;
  if (action.type === "write_text_file") return `Datei schreiben: ${payload.path || "unbekannt"}`;
  if (action.type === "copy_file") return `Datei kopieren: ${payload.src || "Quelle"} -> ${payload.dst || "Ziel"}`;
  return action.type || "Aktion";
}

export function SecurityPanel({ onSend }: Props) {
  const [actions, setActions] = useState<Action[]>([]);
  const [windowsInfo, setWindowsInfo] = useState<WindowsInfo>({});
  const [remoteStatus, setRemoteStatus] = useState<RemoteStatus>({});
  const [remoteToken, setRemoteToken] = useState("");
  const [vaultStatus, setVaultStatus] = useState<VaultStatus>({});
  const [ports, setPorts] = useState<unknown>(null);
  const [status, setStatus] = useState<LoadState>("idle");
  const [error, setError] = useState("");
  const [selectedId, setSelectedId] = useState("");
  const [targetType, setTargetType] = useState<"open_app" | "open_folder">("open_app");
  const [targetName, setTargetName] = useState("notepad");
  const [desktopMode, setDesktopMode] = useState<"click" | "type">("click");
  const [desktopX, setDesktopX] = useState(200);
  const [desktopY, setDesktopY] = useState(200);
  const [desktopText, setDesktopText] = useState("");
  const [result, setResult] = useState<unknown>(null);

  const selected = useMemo(() => actions.find((item) => item.id === selectedId) || actions[0], [actions, selectedId]);
  const safeTargets = targetType === "open_app" ? windowsInfo.apps || [] : windowsInfo.folders || [];

  async function loadAll() {
    setStatus("loading");
    setError("");
    try {
      const [pendingData, windowsData, portsData, remoteData, vaultData] = await Promise.all([
        requestJson("/actions/pending"),
        requestJson("/windows/apps"),
        requestJson("/diagnostic/ports"),
        requestJson("/remote/status"),
        requestJson("/vault/status"),
      ]);
      const nextActions = Array.isArray((pendingData as { actions?: unknown[] }).actions) ? (pendingData as { actions: Action[] }).actions : [];
      setActions(nextActions);
      setWindowsInfo(windowsData as WindowsInfo);
      setPorts(portsData);
      setRemoteStatus(remoteData as RemoteStatus);
      setVaultStatus(vaultData as VaultStatus);
      if (!selectedId && nextActions[0]) setSelectedId(nextActions[0].id);
      setStatus("ok");
    } catch (err) {
      setStatus("error");
      setError(err instanceof Error ? err.message : String(err));
    }
  }

  useEffect(() => {
    void loadAll();
  }, []);

  useEffect(() => {
    const fallback = targetType === "open_app" ? "notepad" : "downloads";
    setTargetName(safeTargets[0] || fallback);
  }, [targetType, windowsInfo.apps, windowsInfo.folders]);

  async function confirmAction(action: Action) {
    setResult({ status: "Bestaetige", action_id: action.id });
    const data = await requestJson("/actions/confirm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action_id: action.id }),
    });
    setResult(data);
    await loadAll();
  }

  async function cancelAction(action: Action) {
    setResult({ status: "Verwerfe", action_id: action.id });
    const data = await requestJson("/actions/cancel", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action_id: action.id }),
    });
    setResult(data);
    await loadAll();
  }

  async function prepareWindowsAction() {
    const tool_id = targetType;
    const key = targetType === "open_app" ? "name" : "folder";
    setResult({ status: "Bereite vor", tool_id, target: targetName });
    const data = await requestJson("/tools/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tool_id, args: { [key]: targetName } }),
    });
    setResult(data);
    await loadAll();
  }

  async function prepareDesktopControl() {
    const tool = desktopMode === "click" ? "desktop.click" : "desktop.type_text";
    const args = desktopMode === "click" ? { x: desktopX, y: desktopY, button: "left" } : { text: desktopText };
    setResult({ status: "Desktop Control wartet auf Freigabe", tool, args });
    const data = await requestJson("/tools/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tool, args, reason: "Desktop Control aus der Sicherheitszentrale" }),
    });
    setResult(data);
    await loadAll();
  }

  async function enableRemote() {
    setRemoteToken("");
    const data = await requestJson("/remote/enable", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ label: "Operator LAN", ttl_minutes: 60 }),
    }) as RemoteStatus;
    setRemoteStatus(data);
    setRemoteToken(data.token || "");
    setResult({ status: "Remote/LAN aktiviert", scope: data.scope, expires_at: data.expires_at });
  }

  async function disableRemote() {
    setRemoteToken("");
    const data = await requestJson("/remote/disable", { method: "POST" }) as RemoteStatus;
    setRemoteStatus(data);
    setResult({ status: "Remote/LAN deaktiviert" });
  }

  return (
    <section className="jv-security-shell">
      <div className="jv-security-header">
        <div>
          <small>Sicherheit</small>
          <h1>Sicherheitszentrale</h1>
          <p>Offene Bestätigungen, Windows-Allowlist und riskante Werkzeugausführung an einem ruhigen Ort.</p>
        </div>
        <div className="jv-security-actions">
          <button onClick={loadAll}>{status === "loading" ? "LAEDT" : "AKTUALISIEREN"}</button>
          <button onClick={() => onSend("Pruefe offene Aktionen und Windows Freigaben")}>CHAT PRUEFUNG</button>
        </div>
      </div>

      {error && <div className="jv-sec-error">{error}</div>}

      <div className="jv-sec-summary">
        <div><b>{actions.length}</b><span>offen</span></div>
        <div><b>{(windowsInfo.apps || []).length}</b><span>Apps</span></div>
        <div><b>{(windowsInfo.folders || []).length}</b><span>Ordner</span></div>
        <div><b>{remoteStatus.enabled ? "AN" : "AUS"}</b><span>Remote/LAN</span></div>
        <div><b>{(vaultStatus.credentials || []).filter((item) => item.status === "present" || item.status === "local").length}</b><span>Vault</span></div>
        <div><b>{status}</b><span>Status</span></div>
      </div>

      <div className="jv-sec-grid">
        <section className="jv-sec-card">
          <div className="jv-sec-title"><h2>Offene Aktionen</h2><span>{actions.length}</span></div>
          <div className="jv-sec-list">
            {actions.length ? actions.map((action) => (
              <button key={action.id} className={`jv-sec-action ${selected?.id === action.id ? "active" : ""}`} onClick={() => setSelectedId(action.id)}>
                <div><b>{actionText(action)}</b><em>{action.risk || "confirm"}</em></div>
                <p>{action.message || "Wartet auf sichtbare Bestaetigung."}</p>
                <span>{action.created_at || action.id}</span>
              </button>
            )) : <div className="jv-sec-empty">Keine offenen Aktionen.</div>}
          </div>
        </section>

        <section className="jv-sec-card">
          <div className="jv-sec-title"><h2>Windows Freigaben</h2><span>Allowlist</span></div>
          <div className="jv-sec-targets">
            <label>
              <span>Aktion</span>
              <select value={targetType} onChange={(event) => setTargetType(event.target.value as "open_app" | "open_folder")}>
                <option value="open_app">App vorbereiten</option>
                <option value="open_folder">Ordner vorbereiten</option>
              </select>
            </label>
            <label>
              <span>Ziel</span>
              <select value={targetName} onChange={(event) => setTargetName(event.target.value)}>
                {safeTargets.map((item) => <option key={item} value={item}>{item}</option>)}
              </select>
            </label>
            <button onClick={prepareWindowsAction}>SICHER VORBEREITEN</button>
          </div>
          <div className="jv-sec-chips">
            {safeTargets.slice(0, 16).map((item) => <span key={item}>{item}</span>)}
          </div>
          <div className="jv-sec-desktop-control">
            <div className="jv-sec-title"><h2>Desktop Control</h2><span>Approval</span></div>
            <div className="jv-sec-targets">
              <label>
                <span>Modus</span>
                <select value={desktopMode} onChange={(event) => setDesktopMode(event.target.value as "click" | "type")}>
                  <option value="click">Klick vorbereiten</option>
                  <option value="type">Text vorbereiten</option>
                </select>
              </label>
              {desktopMode === "click" ? (
                <>
                  <label><span>X</span><input type="number" min={0} value={desktopX} onChange={(event) => setDesktopX(Number(event.target.value))} /></label>
                  <label><span>Y</span><input type="number" min={0} value={desktopY} onChange={(event) => setDesktopY(Number(event.target.value))} /></label>
                </>
              ) : (
                <label className="wide"><span>Text</span><input value={desktopText} maxLength={500} onChange={(event) => setDesktopText(event.target.value)} /></label>
              )}
              <button onClick={prepareDesktopControl}>MIT FREIGABE VORBEREITEN</button>
            </div>
          </div>
        </section>

        <section className="jv-sec-card jv-sec-detail">
          <div className="jv-sec-title"><h2>Bestätigung</h2><span>{selected ? selected.status || "pending" : "leer"}</span></div>
          {selected ? (
            <>
              <div className="jv-sec-selected">
                <b>{actionText(selected)}</b>
                <p>{selected.message || "Diese Aktion wird erst nach deiner Bestaetigung ausgefuehrt."}</p>
                <pre>{pretty(selected.payload || {})}</pre>
              </div>
              <div className="jv-sec-buttons">
                <button onClick={() => void confirmAction(selected)}>BESTAETIGEN</button>
                <button className="danger" onClick={() => void cancelAction(selected)}>VERWERFEN</button>
              </div>
            </>
          ) : <div className="jv-sec-empty">Keine Aktion ausgewählt.</div>}
        </section>

        <section className="jv-sec-card jv-sec-remote">
          <div className="jv-sec-title"><h2>Remote / LAN</h2><span>{remoteStatus.enabled ? "aktiv" : "aus"}</span></div>
          <div className="jv-sec-remote-state">
            <b>{remoteStatus.enabled ? remoteStatus.label || "Operator LAN" : "Nicht freigegeben"}</b>
            <p>Nur Status-Ping. Keine Steuerung, keine Dateiaktion, kein Shell-Zugriff.</p>
            <span>Scope: {remoteStatus.scope || "status-only"}</span>
            {remoteStatus.expires_at ? <span>Bis: {remoteStatus.expires_at}</span> : null}
            {remoteStatus.last_seen_at ? <span>Zuletzt: {remoteStatus.last_seen_at}</span> : null}
          </div>
          {remoteToken ? (
            <pre className="jv-sec-token">{remoteToken}</pre>
          ) : (
            <div className="jv-sec-token-muted">Token wird nur direkt nach dem Aktivieren angezeigt.</div>
          )}
          <div className="jv-sec-buttons">
            <button onClick={() => void enableRemote()}>60 MIN FREIGEBEN</button>
            <button className="danger" onClick={() => void disableRemote()}>DEAKTIVIEREN</button>
          </div>
          <div className="jv-sec-vault">
            <div className="jv-sec-title"><h2>Credential Vault</h2><span>{vaultStatus.count || 0} Einträge</span></div>
            <div className="jv-sec-vault-list">
              {(vaultStatus.credentials || []).slice(0, 8).map((credential) => (
                <div className={`jv-sec-vault-item ${credential.status || "missing"}`} key={credential.id}>
                  <b>{credential.label || credential.id}</b>
                  <span>{credential.status || "unknown"} · {credential.source || "local"}{credential.masked ? ` · ${credential.masked}` : ""}</span>
                </div>
              ))}
            </div>
            <p>Secrets werden nicht im Klartext angezeigt. Workspace-Rechte greifen pro Tool, sobald eine Policy gesetzt ist.</p>
          </div>
        </section>

        <section className="jv-sec-card jv-sec-debug">
          <div className="jv-sec-title"><h2>Prüfbereich</h2><span>Ports / Ergebnis</span></div>
          <pre>{pretty(result || ports || { status })}</pre>
        </section>
      </div>
    </section>
  );
}
