import { useEffect, useMemo, useState } from "react";
import "./memory-editor-panel.css";

type MemoryMessage = {
  id: string;
  role: "operator" | "jarvis" | string;
  time?: string;
  text: string;
  meta?: Record<string, unknown>;
};

type MemorySession = {
  id: string;
  title: string;
  updated_at?: string;
  message_count?: number;
  agent?: string;
  model?: string;
  provider?: string;
  messages?: MemoryMessage[];
};

type MemoryEditorResponse = {
  ok?: boolean;
  total_sessions?: number;
  total_messages?: number;
  sessions?: MemorySession[];
};

type MemoryFact = {
  id: string;
  fact_text: string;
  workspace_id?: string;
  scope?: string;
  why?: string;
  source_type?: string;
  source_ref?: string;
  confidence?: number;
  importance?: number;
  tags?: string[];
  created_at?: string;
};

type MemoryEntity = {
  id: string;
  entity_type: string;
  canonical_name: string;
  aliases?: string[];
  tags?: string[];
  workspace_id?: string;
  source_type?: string;
  source_ref?: string;
  metadata?: { sources?: Array<{ type?: string; ref?: string }> };
  updated_at?: string;
};

type ExplainItem = {
  kind: "memory_fact" | "memory_message" | string;
  id: string;
  text?: string;
  fact_text?: string;
  source_type?: string;
  source_ref?: string;
  confidence?: number | null;
  reason?: string;
  created_at?: string;
};

type Props = {
  onSend: (message: string) => void;
};

function formatTime(value?: string) {
  if (!value) return "";
  try {
    return new Date(value).toLocaleString("de-DE", {
      day: "2-digit",
      month: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return value;
  }
}

function roleLabel(role: string) {
  if (role === "operator") return "Bediener";
  if (role === "jarvis") return "JARVIS";
  return role;
}

function activeWorkspaceId() {
  try {
    return window.localStorage.getItem("jarvis.activeWorkspace") || "default";
  } catch {
    return "default";
  }
}

export function MemoryEditorPanel({ onSend }: Props) {
  const [sessions, setSessions] = useState<MemorySession[]>([]);
  const [facts, setFacts] = useState<MemoryFact[]>([]);
  const [entities, setEntities] = useState<MemoryEntity[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [selectedEntityId, setSelectedEntityId] = useState("");
  const [query, setQuery] = useState("");
  const [explainQuery, setExplainQuery] = useState("");
  const [explainItems, setExplainItems] = useState<ExplainItem[]>([]);
  const [forgetItems, setForgetItems] = useState<ExplainItem[]>([]);
  const [titleDraft, setTitleDraft] = useState("");
  const [totalMessages, setTotalMessages] = useState(0);
  const [status, setStatus] = useState("Bereit");
  const [loading, setLoading] = useState(false);
  const [memoryOff, setMemoryOff] = useState(false);
  const workspaceId = activeWorkspaceId();

  const selected = useMemo(
    () => sessions.find((session) => session.id === selectedId) || sessions[0],
    [sessions, selectedId],
  );

  const selectedEntity = useMemo(
    () => entities.find((entity) => entity.id === selectedEntityId) || entities[0],
    [entities, selectedEntityId],
  );

  const filteredSessions = useMemo(() => {
    const needle = query.trim().toLowerCase();
    if (!needle) return sessions;
    return sessions.filter((session) => {
      const haystack = [
        session.title,
        session.agent,
        session.model,
        session.provider,
        ...(session.messages || []).map((message) => message.text),
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();
      return haystack.includes(needle);
    });
  }, [query, sessions]);

  async function loadEditor(nextSelectedId = selectedId) {
    setLoading(true);
    setStatus("Speicher wird gelesen...");
    try {
      const response = await fetch(`/memory/editor?limit=40&workspace_id=${encodeURIComponent(workspaceId)}`);
      const factsResponse = await fetch(`/memory/facts?limit=24&workspace_id=${encodeURIComponent(workspaceId)}`);
      const entityResponse = await fetch(`/entities/search?workspace_id=${encodeURIComponent(workspaceId)}&limit=24`);
      const data = (await response.json()) as MemoryEditorResponse;
      const factsData = await factsResponse.json();
      const entityData = await entityResponse.json();
      if (!response.ok || !data.ok) throw new Error("Memory Editor konnte nicht geladen werden");
      const nextSessions = data.sessions || [];
      const nextEntities = Array.isArray(entityData.entities) ? entityData.entities : [];
      setSessions(nextSessions);
      setFacts(Array.isArray(factsData.facts) ? factsData.facts : []);
      setEntities(nextEntities);
      setTotalMessages(data.total_messages || 0);
      const nextSelected = nextSessions.find((session) => session.id === nextSelectedId) || nextSessions[0];
      setSelectedId(nextSelected?.id || "");
      setSelectedEntityId((current) => nextEntities.find((entity: MemoryEntity) => entity.id === current)?.id || nextEntities[0]?.id || "");
      setTitleDraft(nextSelected?.title || "");
      setStatus(`${nextSessions.length} Sitzungen, ${data.total_messages || 0} Nachrichten`);
      fetch(`/memory/toggle-workspace-memory/status?workspace_id=${encodeURIComponent(workspaceId)}`)
        .then(r => r.ok ? r.json() : null)
        .then(d => { if (d?.memory_off !== undefined) setMemoryOff(d.memory_off); })
        .catch(() => {});
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    } finally {
      setLoading(false);
    }
  }

  async function toggleMemory() {
    const res = await fetch("/memory/toggle-workspace-memory", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ workspace_id: workspaceId }),
    });
    if (res.ok) {
      const d = await res.json();
      setMemoryOff(d.memory_off ?? !memoryOff);
    }
  }

  async function explainMemory() {
    const needle = explainQuery.trim() || query.trim();
    if (!needle) {
      setStatus("Suchbegriff fehlt.");
      return;
    }
    setStatus("Memory wird erklaert...");
    try {
      const response = await fetch(`/memory/explain?q=${encodeURIComponent(needle)}&workspace_id=${encodeURIComponent(workspaceId)}&limit=12`);
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Memory-Erklaerung fehlgeschlagen");
      setExplainItems(Array.isArray(data.items) ? data.items : []);
      setForgetItems([]);
      setStatus(data.answer || `${data.count || 0} Quellen gefunden`);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  async function previewForget() {
    const needle = explainQuery.trim() || query.trim();
    if (!needle) {
      setStatus("Suchbegriff fehlt.");
      return;
    }
    setStatus("Vergessen wird vorbereitet...");
    try {
      const response = await fetch("/memory/forget/preview", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: needle, workspace_id: workspaceId, limit: 20 }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Vergessen-Vorschau fehlgeschlagen");
      const entityResponse = await fetch(`/entities/forget-preview?q=${encodeURIComponent(needle)}&workspace_id=${encodeURIComponent(workspaceId)}&limit=20`);
      const entityData = await entityResponse.json();
      const memoryItems = Array.isArray(data.items) ? data.items : [];
      const entityItems = Array.isArray(entityData.items) ? entityData.items : [];
      setForgetItems([...entityItems, ...memoryItems]);
      setExplainItems([]);
      setStatus(`${(data.count || 0) + (entityData.count || 0)} Treffer zur Bestaetigung gefunden`);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  async function confirmForget() {
    if (!forgetItems.length) return;
    const needle = explainQuery.trim() || query.trim();
    setStatus("Vergessen wird bestaetigt...");
    try {
      const response = await fetch("/memory/forget/confirm", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: needle, workspace_id: workspaceId, item_ids: forgetItems.map((item) => item.id) }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Vergessen fehlgeschlagen");
      setForgetItems([]);
      setExplainItems([]);
      await loadEditor(selected?.id || "");
      setStatus(`Vergessen: ${data.deleted?.facts || 0} Fakten, ${data.deleted?.messages || 0} Nachrichten`);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  async function renameSelected() {
    if (!selected || !titleDraft.trim()) return;
    setStatus("Titel wird gespeichert...");
    try {
      const response = await fetch(`/memory/session/${encodeURIComponent(selected.id)}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: titleDraft.trim() }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Titel konnte nicht gespeichert werden");
      await loadEditor(selected.id);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  async function forgetMessage(messageId: string) {
    setStatus("Nachricht wird vergessen...");
    try {
      const response = await fetch(`/memory/message/${encodeURIComponent(messageId)}`, { method: "DELETE" });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Nachricht konnte nicht geloescht werden");
      await loadEditor(selected?.id || "");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  async function forgetSession(sessionId: string) {
    setStatus("Sitzung wird vergessen...");
    try {
      const response = await fetch(`/memory/session/${encodeURIComponent(sessionId)}`, { method: "DELETE" });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Sitzung konnte nicht geloescht werden");
      await loadEditor("");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  async function deleteFact(factId: string) {
    setStatus("Fakt wird geloescht...");
    try {
      const response = await fetch(`/memory/facts/${encodeURIComponent(factId)}`, { method: "DELETE" });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Fakt konnte nicht geloescht werden");
      await loadEditor(selected?.id || "");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  async function rebuildEntities() {
    setStatus("Entity Graph wird neu aufgebaut...");
    try {
      const response = await fetch("/entities/rebuild", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ workspace_id: workspaceId }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Entity Rebuild fehlgeschlagen");
      await loadEditor(selected?.id || "");
      setStatus(`${data.count || 0} Entitaeten aktualisiert`);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  async function updateEntity(entity: MemoryEntity, patch: Partial<MemoryEntity>) {
    setStatus("Entity wird korrigiert...");
    try {
      const response = await fetch(`/entities/${encodeURIComponent(entity.id)}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          entity_type: patch.entity_type ?? entity.entity_type,
          name: patch.canonical_name ?? entity.canonical_name,
          aliases: patch.aliases ?? entity.aliases ?? [],
          tags: patch.tags ?? entity.tags ?? [],
        }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || "Entity konnte nicht gespeichert werden");
      await loadEditor(selected?.id || "");
      setSelectedEntityId(entity.id);
      setStatus("Entity korrigiert");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    }
  }

  useEffect(() => {
    void loadEditor("");
  }, []);

  useEffect(() => {
    if (selected) setTitleDraft(selected.title || "");
  }, [selected?.id]);

  return (
    <section className="memory-editor-shell">
      <div className="memory-editor-header">
        <div>
          <small>Speicher</small>
          <h1>Memory Editor</h1>
          <p>Gespeicherte Gespraeche pruefen, umbenennen und gezielt vergessen lassen.</p>
        </div>
        <div className="memory-editor-actions">
          <span>{status}</span>
          <button type="button" onClick={() => void loadEditor(selected?.id || "")}>
            {loading ? "LAEDT" : "AKTUALISIEREN"}
          </button>
        </div>
      </div>

      <div className="memory-editor-stats">
        <div><span>Sitzungen</span><b>{sessions.length}</b></div>
        <div><span>Nachrichten</span><b>{totalMessages}</b></div>
        <div><span>Fakten</span><b>{facts.length}</b></div>
        <div><span>Entitaeten</span><b>{entities.length}</b></div>
        <div><span>Workspace</span><b>{workspaceId}</b></div>
      </div>

      {facts.length > 0 && (
        <div className="memory-fact-list">
          <div style={{ display: "flex", justifyContent: "flex-end", marginBottom: 6 }}>
            <button
              className="termin-parse-btn"
              style={{ fontSize: 11, opacity: 0.85, background: memoryOff ? "#3a1a1a" : undefined }}
              onClick={() => void toggleMemory()}
            >
              {memoryOff ? "Gedächtnis: AUS" : "Gedächtnis: AN"}
            </button>
          </div>
          {facts.map((fact) => {
            const confidence = fact.confidence ?? 0;
            const importance = fact.importance ?? 0;
            const hue = Math.round(confidence * 120);
            return (
              <div key={fact.id} className="memory-fact-card">
                <div className="memory-fact-card-header">
                  <span className="memory-fact-text">{fact.fact_text}</span>
                  {fact.workspace_id && (
                    <span className="memory-fact-scope-badge">{fact.workspace_id}</span>
                  )}
                  {fact.scope && fact.scope !== "general" && (
                    <span className="memory-fact-scope-badge" style={{ background: "#1a2a3a", color: "#7ecfff" }}>
                      {fact.scope}
                    </span>
                  )}
                  <button
                    type="button"
                    className="memory-fact-delete"
                    onClick={() => void deleteFact(fact.id)}
                    title="Fakt loeschen"
                    aria-label="Fakt loeschen"
                  >×</button>
                </div>
                {(fact.source_type || fact.source_ref) && (
                  <div className="memory-fact-source">
                    {fact.source_type}{fact.source_ref ? ` · ${fact.source_ref}` : ""}
                  </div>
                )}
                {fact.why && (
                  <div style={{ fontSize: 11, color: "#8aa1bd", fontStyle: "italic", marginTop: 2 }}>
                    Grund: {fact.why}
                  </div>
                )}
                <div className="memory-fact-meta">
                  <div className="memory-fact-confidence-bar">
                    <div
                      className="memory-fact-confidence-fill"
                      style={{ width: `${Math.round(confidence * 100)}%`, background: `hsl(${hue}, 80%, 45%)` }}
                    />
                  </div>
                  <span className="memory-fact-confidence-label">{Math.round(confidence * 100)}%</span>
                  <span className="memory-fact-importance">
                    {(() => { const imp = Math.round(fact.importance ?? 0); return "●".repeat(imp) + "○".repeat(Math.max(0, 5 - imp)); })()}
                  </span>
                  {(fact.tags || []).map((tag) => (
                    <span key={tag} className="memory-fact-tag">{tag}</span>
                  ))}
                  {fact.created_at && (
                    <span className="memory-fact-date">{formatTime(fact.created_at)}</span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      <div className="memory-explain-panel">
        <div className="memory-explain-controls">
          <input value={explainQuery} onChange={(event) => setExplainQuery(event.target.value)} placeholder="Warum weiss JARVIS etwas zu..." />
          <button type="button" onClick={() => void explainMemory()}>ERKLAEREN</button>
          <button type="button" className="danger" onClick={() => void previewForget()}>VERGESSEN VORSCHAU</button>
        </div>
        {explainItems.length > 0 && (
          <div className="memory-source-list">
            {explainItems.map((item) => (
              <article key={`${item.kind}-${item.id}`}>
                <b>{item.kind === "memory_fact" ? "Fakt" : "Gespraech"}</b>
                <p>{item.fact_text || item.text}</p>
                <small>{item.reason} Quelle: {item.source_ref || item.source_type || item.id}</small>
              </article>
            ))}
          </div>
        )}
        {forgetItems.length > 0 && (
          <div className="memory-source-list confirm">
            {forgetItems.map((item) => (
              <article key={`${item.kind}-${item.id}`}>
                <b>{item.kind === "entity" ? "Entity betroffen" : item.kind === "memory_fact" ? "Fakt wird geloescht" : "Nachricht wird geloescht"}</b>
                <p>{item.fact_text || item.text}</p>
                <small>{item.reason}</small>
              </article>
            ))}
            <button type="button" className="danger memory-confirm-forget" onClick={() => void confirmForget()}>AUSGEWAEHLTE TREFFER VERGESSEN</button>
          </div>
        )}
      </div>

      <div className="memory-entity-panel">
        <header>
          <div>
            <small>Entity Graph</small>
            <b>Projekte, Dateien, Kunden und Systeme</b>
          </div>
          <button type="button" onClick={() => void rebuildEntities()}>GRAPH NEU AUFBAUEN</button>
        </header>
        <div className="memory-entity-grid">
          <div className="memory-entity-list">
            {entities.map((entity) => (
              <button className={entity.id === selectedEntity?.id ? "active" : ""} key={entity.id} type="button" onClick={() => setSelectedEntityId(entity.id)}>
                <b>{entity.canonical_name}</b>
                <span>{entity.entity_type} · {(entity.tags || []).join(", ") || "ohne Tags"}</span>
              </button>
            ))}
            {!entities.length && <p>Noch keine Entitaeten. Rebuild liest Verlauf, Dateien und offene Schleifen ein.</p>}
          </div>
          {selectedEntity && (
            <form
              key={selectedEntity.id}
              className="memory-entity-editor"
              onSubmit={(event) => {
                event.preventDefault();
                const form = new FormData(event.currentTarget);
                void updateEntity(selectedEntity, {
                  canonical_name: String(form.get("name") || selectedEntity.canonical_name),
                  entity_type: String(form.get("type") || selectedEntity.entity_type),
                  aliases: String(form.get("aliases") || "").split(",").map((item) => item.trim()).filter(Boolean),
                  tags: String(form.get("tags") || "").split(",").map((item) => item.trim()).filter(Boolean),
                });
              }}
            >
              <input name="name" defaultValue={selectedEntity.canonical_name} placeholder="Name" />
              <input name="type" defaultValue={selectedEntity.entity_type} placeholder="Typ" />
              <input name="aliases" defaultValue={(selectedEntity.aliases || []).join(", ")} placeholder="Aliases" />
              <input name="tags" defaultValue={(selectedEntity.tags || []).join(", ")} placeholder="Tags" />
              <small>Quellen: {(selectedEntity.metadata?.sources || []).map((source) => source.type).filter(Boolean).join(", ") || selectedEntity.source_type || "manual"}</small>
              <button type="submit">KORRIGIEREN</button>
            </form>
          )}
        </div>
      </div>

      <div className="memory-editor-grid">
        <aside className="memory-session-list">
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Memory durchsuchen..." />
          <div className="memory-session-scroll">
            {filteredSessions.map((session) => (
              <button className={session.id === selected?.id ? "active" : ""} key={session.id} type="button" onClick={() => setSelectedId(session.id)}>
                <b>{session.title || "Neuer Chat"}</b>
                <span>{formatTime(session.updated_at)} · {session.message_count || 0} Nachrichten</span>
                <em>{session.agent || "general"} · {session.provider || "lokal"}</em>
              </button>
            ))}
            {!filteredSessions.length && <p>Keine gespeicherten Sitzungen gefunden.</p>}
          </div>
        </aside>

        <main className="memory-session-detail">
          {selected ? (
            <>
              <div className="memory-title-editor">
                <input value={titleDraft} onChange={(event) => setTitleDraft(event.target.value)} />
                <button type="button" onClick={() => void renameSelected()}>SPEICHERN</button>
                <button type="button" className="danger" onClick={() => void forgetSession(selected.id)}>SITZUNG VERGESSEN</button>
              </div>

              <div className="memory-message-list">
                {(selected.messages || []).map((message) => (
                  <article key={message.id} className={`memory-message ${message.role}`}>
                    <header>
                      <b>{roleLabel(message.role)}</b>
                      <span>{formatTime(message.time)}</span>
                      <button type="button" onClick={() => void forgetMessage(message.id)}>Vergessen</button>
                    </header>
                    <p>{message.text}</p>
                  </article>
                ))}
              </div>

              <div className="memory-editor-footer">
                <button type="button" onClick={() => onSend(`Fasse die gespeicherte Sitzung "${selected.title}" kurz zusammen.`)}>Im Chat zusammenfassen</button>
                <button type="button" onClick={() => onSend("Welche gespeicherten Informationen sollte ich pruefen oder vergessen?")}>Speicher pruefen lassen</button>
              </div>
            </>
          ) : (
            <div className="memory-empty-state">
              <b>Noch kein Verlauf gespeichert</b>
              <span>Starte einen Dialog, dann erscheint er hier als editierbarer lokaler Speicher.</span>
            </div>
          )}
        </main>
      </div>
    </section>
  );
}
