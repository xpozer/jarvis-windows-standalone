import { useState, useEffect, useRef, useCallback } from "react";
import type { NodeInfo } from "./NeuralBrain";
import "../knowledge-panel.css";

interface ArticleData {
  label: string;
  cluster: string;
  content: string;
  linkedNodes: string[];
}

const CLUSTER_HEX: Record<string, string> = {
  "sap-fsm": "#00aaff",
  "vde-dguv": "#ffaa00",
  "im-lernen": "#00ffaa",
  "projekte": "#ff4466",
  "persoenlich": "#cc88ff",
};

function renderInline(text: string, key: string): React.ReactNode {
  const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[\[[^\]]+\]\])/g);
  return parts.map((part, i) => {
    const k = `${key}-${i}`;
    if (part.startsWith("**") && part.endsWith("**")) return <strong key={k}>{part.slice(2, -2)}</strong>;
    if (part.startsWith("*") && part.endsWith("*")) return <em key={k}>{part.slice(1, -1)}</em>;
    if (part.startsWith("`") && part.endsWith("`")) return <code key={k} className="kp-code">{part.slice(1, -1)}</code>;
    if (part.startsWith("[[") && part.endsWith("]]")) return <span key={k} className="kp-wikilink">{part.slice(2, -2)}</span>;
    return part;
  });
}

function renderMarkdown(md: string): React.ReactNode {
  const lines = md.split("\n");
  const nodes: React.ReactNode[] = [];
  let listItems: React.ReactNode[] = [];

  const flushList = () => {
    if (listItems.length > 0) {
      nodes.push(<ul key={`ul-${nodes.length}`} className="kp-list">{listItems}</ul>);
      listItems = [];
    }
  };

  lines.forEach((line, i) => {
    const k = `line-${i}`;
    if (line.startsWith("# ")) {
      flushList();
      nodes.push(<h1 key={k} className="kp-h1">{renderInline(line.slice(2), k)}</h1>);
    } else if (line.startsWith("## ")) {
      flushList();
      nodes.push(<h2 key={k} className="kp-h2">{renderInline(line.slice(3), k)}</h2>);
    } else if (line.startsWith("### ")) {
      flushList();
      nodes.push(<h3 key={k} className="kp-h3">{renderInline(line.slice(4), k)}</h3>);
    } else if (line.startsWith("- ") || line.startsWith("* ")) {
      listItems.push(<li key={k}>{renderInline(line.slice(2), k)}</li>);
    } else if (line.trim() === "") {
      flushList();
    } else {
      flushList();
      nodes.push(<p key={k} className="kp-p">{renderInline(line, k)}</p>);
    }
  });
  flushList();
  return <>{nodes}</>;
}

interface Props {
  node: NodeInfo;
  onClose: () => void;
  onFocusNode: (label: string) => void;
}

export function KnowledgePanel({ node, onClose, onFocusNode }: Props) {
  const [article, setArticle] = useState<ArticleData | null>(null);
  const [loading, setLoading] = useState(true);
  const [queryText, setQueryText] = useState("");
  const [queryResult, setQueryResult] = useState("");
  const [querying, setQuerying] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<"uploading" | "queued" | "error" | null>(null);
  const queryResultRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setLoading(true);
    setArticle(null);
    setQueryResult("");
    setQueryText("");
    fetch(`/api/knowledge/article/${encodeURIComponent(node.label)}`)
      .then(r => r.json())
      .then(d => setArticle(d as ArticleData))
      .catch(() => setArticle({ label: node.label, cluster: node.cluster, content: `# ${node.label}\n\nKonnektivitätsfehler.`, linkedNodes: [] }))
      .finally(() => setLoading(false));
  }, [node.label, node.cluster]);

  const clusterColor = CLUSTER_HEX[node.cluster] ?? "#6e8fa8";

  const allLinked = article
    ? [...new Set([...article.linkedNodes, ...node.linkedNodes])]
    : node.linkedNodes;

  const handleQuery = useCallback(async () => {
    if (!queryText.trim() || querying) return;
    setQuerying(true);
    setQueryResult("");
    try {
      const res = await fetch("/api/knowledge/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: `${queryText} (Kontext: ${node.label})` }),
      });
      if (!res.body) { setQueryResult("Keine Antwort."); return; }
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let result = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        result += decoder.decode(value, { stream: true });
        setQueryResult(result);
        queryResultRef.current?.scrollTo(0, queryResultRef.current.scrollHeight);
      }
    } catch {
      setQueryResult("Fehler bei der Abfrage.");
    } finally {
      setQuerying(false);
    }
  }, [queryText, querying, node.label]);

  const handleDrop = useCallback(async (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    setUploadStatus("uploading");
    try {
      const res = await fetch("/api/knowledge/upload", { method: "POST", body: formData });
      if (res.ok) {
        setUploadStatus("queued");
        setTimeout(() => setUploadStatus(null), 3500);
      } else {
        setUploadStatus("error");
      }
    } catch {
      setUploadStatus("error");
    }
  }, []);

  return (
    <aside className="kp-panel">
      <header className="kp-header">
        <div className="kp-header__left">
          <span className="kp-cluster-badge" style={{ background: clusterColor + "22", borderColor: clusterColor + "66", color: clusterColor }}>
            {node.cluster}
          </span>
          <span className="kp-title">{node.label}</span>
        </div>
        <button type="button" className="kp-close" onClick={onClose} aria-label="Schließen">✕</button>
      </header>

      <div className="kp-body">
        {loading && <div className="kp-loading">Lade Artikel…</div>}

        {!loading && article && (
          <div className="kp-article">{renderMarkdown(article.content)}</div>
        )}

        {allLinked.length > 0 && (
          <section className="kp-linked">
            <span className="kp-linked__label">Verknüpfte Knoten</span>
            <div className="kp-chips">
              {allLinked.map((label) => (
                <button
                  key={label}
                  type="button"
                  className="kp-chip"
                  onClick={() => onFocusNode(label)}
                >
                  {label}
                </button>
              ))}
            </div>
          </section>
        )}

        <section className="kp-query">
          <div className="kp-query__input-row">
            <input
              type="text"
              className="kp-query__input"
              placeholder="Frag zu diesem Thema…"
              value={queryText}
              onChange={e => setQueryText(e.target.value)}
              onKeyDown={e => e.key === "Enter" && handleQuery()}
              disabled={querying}
            />
            <button type="button" className="kp-query__btn" onClick={handleQuery} disabled={querying || !queryText.trim()}>
              {querying ? "…" : "→"}
            </button>
          </div>
          {queryResult && (
            <div className="kp-query__result" ref={queryResultRef}>
              <pre className="kp-query__pre">{queryResult}</pre>
            </div>
          )}
        </section>

        <section
          className={`kp-dropzone${dragOver ? " kp-dropzone--active" : ""}${uploadStatus ? ` kp-dropzone--${uploadStatus}` : ""}`}
          onDragOver={e => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
        >
          {uploadStatus === "uploading" && <span>Hochladen…</span>}
          {uploadStatus === "queued" && <span>In Warteschlange — Knoten wächst bald</span>}
          {uploadStatus === "error" && <span>Upload fehlgeschlagen</span>}
          {!uploadStatus && (
            <>
              <span className="kp-dropzone__icon">⬆</span>
              <span>Datei hierher ziehen</span>
              <span className="kp-dropzone__sub">PDF · Bild · Text — wird automatisch eingeordnet</span>
            </>
          )}
        </section>
      </div>
    </aside>
  );
}
