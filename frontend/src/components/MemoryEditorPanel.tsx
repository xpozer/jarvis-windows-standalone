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

export function MemoryEditorPanel({ onSend }: Props) {
  const [sessions, setSessions] = useState<MemorySession[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [query, setQuery] = useState("");
  const [titleDraft, setTitleDraft] = useState("");
  const [totalMessages, setTotalMessages] = useState(0);
  const [status, setStatus] = useState("Bereit");
  const [loading, setLoading] = useState(false);

  const selected = useMemo(
    () => sessions.find((session) => session.id === selectedId) || sessions[0],
    [sessions, selectedId],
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
      const response = await fetch("/memory/editor?limit=40");
      const data = (await response.json()) as MemoryEditorResponse;
      if (!response.ok || !data.ok) throw new Error("Memory Editor konnte nicht geladen werden");
      const nextSessions = data.sessions || [];
      setSessions(nextSessions);
      setTotalMessages(data.total_messages || 0);
      const nextSelected = nextSessions.find((session) => session.id === nextSelectedId) || nextSessions[0];
      setSelectedId(nextSelected?.id || "");
      setTitleDraft(nextSelected?.title || "");
      setStatus(`${nextSessions.length} Sitzungen, ${data.total_messages || 0} Nachrichten`);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : String(error));
    } finally {
      setLoading(false);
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
        <div><span>Modus</span><b>local-first</b></div>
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
