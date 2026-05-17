import { Orb, type OrbState } from "./Orb";
import { InputBar } from "./InputBar";
import { useChatStream } from "../hooks/useChatStream";
import { useReplyTts } from "../hooks/useReplyTts";
import { useCallback, useEffect, useState } from "react";
import { PAGE_REGISTRY, PAGE_GROUPS, lookupPage, type PageEntry } from "../data/pageRegistry";
import { useNeuralBrain, type NodeInfo } from "./NeuralBrain";
import { KnowledgePanel } from "./KnowledgePanel";
import "../orb-stage.css";

function relativeTimeStats(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime();
  if (diff < 60000) return "gerade eben";
  if (diff < 3600000) return `vor ${Math.floor(diff / 60000)} Min`;
  if (diff < 86400000) return `vor ${Math.floor(diff / 3600000)} Std`;
  return `vor ${Math.floor(diff / 86400000)} Tagen`;
}

export function OrbStage() {
  const { orbState, thinking, conversation, sendMessage } = useChatStream();
  const tts = useReplyTts(conversation);
  const [listening, setListening] = useState(false);
  const [activePage, setActivePage] = useState<PageEntry | null>(null);
  const [launcherOpen, setLauncherOpen] = useState(false);
  const [stats, setStats] = useState<{ totalNodes: number; totalEdges: number; lastUpdated: string | null } | null>(null);
  const [activeNode, setActiveNode] = useState<NodeInfo | null>(null);

  const fetchStats = useCallback(() => {
    fetch("/api/knowledge/stats")
      .then(r => r.json())
      .then(d => setStats(d))
      .catch(() => {});
  }, []);

  useEffect(() => {
    fetchStats();
    const id = setInterval(fetchStats, 30000);
    return () => clearInterval(id);
  }, [fetchStats]);

  const { onSceneReady, focusNode } = useNeuralBrain(fetchStats, setActiveNode);

  const effectiveState: OrbState = tts.speaking
    ? "speaking"
    : listening
      ? "listening"
      : orbState;

  const statusLabel = effectiveState === "idle"
    ? "bereit"
    : effectiveState === "listening"
      ? "hoert zu"
      : effectiveState === "thinking"
        ? "denkt"
        : effectiveState === "speaking"
          ? "spricht"
          : "fehler";

  const visibleMessages = conversation.slice(-4);

  return (
    <main className="orb-stage">
      {stats && (
        <div className="orb-stage__stats-bar">
          <span>Neurons: {stats.totalNodes}</span>
          <span>Synapses: {stats.totalEdges}</span>
          <span>Last growth: {stats.lastUpdated ? relativeTimeStats(stats.lastUpdated) : "—"}</span>
        </div>
      )}
      <Orb state={effectiveState} onSceneReady={onSceneReady} />
      <div className={`orb-stage__status orb-stage__status--${effectiveState}`}>{statusLabel}</div>
      <div className="orb-stage__label">JARVIS</div>
      <button type="button" className="orb-stage__launcher-toggle" onClick={() => setLauncherOpen((open) => !open)}>
        module
      </button>
      {launcherOpen && (
        <nav className="orb-stage__launcher" aria-label="Module">
          {PAGE_GROUPS.map((group) => (
            <div key={group.label} className="orb-stage__launcher-group">
              <span className="orb-stage__launcher-group-label">{group.label}</span>
              {group.ids.map((id) => {
                const page = PAGE_REGISTRY[id];
                if (!page) return null;
                return (
                  <button
                    key={id}
                    type="button"
                    onClick={() => {
                      setActivePage(page);
                      setLauncherOpen(false);
                    }}
                  >
                    {page.title}
                  </button>
                );
              })}
            </div>
          ))}
        </nav>
      )}
      {visibleMessages.length > 0 && (
        <section className="orb-stage__conversation" aria-label="Gespräch">
          {visibleMessages.map((message, index) => (
            <div key={`${message.role}-${index}-${message.text.length}`} className={`orb-stage__message orb-stage__message--${message.role}`}>
              <span>{message.role === "user" ? "DU" : message.role === "jarvis" ? "JARVIS" : message.role.toUpperCase()}</span>
              <p>{message.text || (message.streaming ? "..." : "")}</p>
            </div>
          ))}
        </section>
      )}
      {activePage && !activeNode && (
        <aside className="orb-stage__module" aria-label={activePage.title}>
          <header>
            <span>{activePage.title}</span>
            <button type="button" onClick={() => setActivePage(null)}>schliessen</button>
          </header>
          <div>{activePage.render()}</div>
        </aside>
      )}
      {activeNode && (
        <KnowledgePanel
          node={activeNode}
          onClose={() => setActiveNode(null)}
          onFocusNode={focusNode}
        />
      )}
      <div className="orb-stage__dock">
        <InputBar
          onSend={sendMessage}
          onListening={setListening}
          onNavigate={(target) => setActivePage(lookupPage(target))}
          disabled={thinking}
        />
      </div>
    </main>
  );
}
