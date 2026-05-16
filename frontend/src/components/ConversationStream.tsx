import { useEffect, useRef } from "react";

export interface OperatorFeedbackItem {
  id?: string;
  kind: "context" | "entity" | "tool" | "approval" | "open_loop" | "error" | string;
  title: string;
  detail?: string;
  status: "ok" | "pending" | "warn" | "error" | string;
  source?: string;
  run_id?: string;
}

export interface StreamMessage {
  role: "user" | "jarvis" | "system" | "tool";
  text: string;
  time?: string;
  streaming?: boolean;
  meta?: { agent?: string; model?: string };
  tool_name?: string;
}

export interface ConversationStreamProps {
  messages: StreamMessage[];
  thinking?: boolean;
  onExpand?: () => void;
  maxVisible?: number;
  feedback?: OperatorFeedbackItem[];
  onFeedbackSelect?: (item: OperatorFeedbackItem) => void;
}

export function ConversationStream({
  messages,
  thinking = false,
  onExpand,
  maxVisible = 3,
  feedback = [],
  onFeedbackSelect,
}: ConversationStreamProps) {
  const tail = messages.slice(-maxVisible);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [tail.length, tail[tail.length - 1]?.text]);

  if (tail.length === 0 && !thinking) return null;

  return (
    <button
      type="button"
      className="iron-man-conversation"
      onClick={onExpand}
      title={onExpand ? "Klicken fuer ganze History" : undefined}
    >
      <div className="iron-man-conversation-header">
        <span>GESPRAECH</span>
        {thinking && <em>denkt nach...</em>}
      </div>
      {feedback.length > 0 && (
        <div className="iron-man-feedback-strip" aria-label="Operator Trace">
          {feedback.slice(0, 5).map((item) => (
            <span
              className={`iron-man-feedback-item status-${item.status || "ok"} ${item.run_id ? "clickable" : ""}`}
              key={item.id || `${item.kind}-${item.title}`}
              onClick={(event) => {
                if (!item.run_id || !onFeedbackSelect) return;
                event.stopPropagation();
                onFeedbackSelect(item);
              }}
            >
              <b>{labelFor(item.kind)}</b>
              <em>{item.title}</em>
            </span>
          ))}
        </div>
      )}
      <div ref={containerRef} className="iron-man-conversation-list">
        {tail.map((m, idx) => (
          <div
            key={`${m.role}-${idx}-${m.text.length}`}
            className={`iron-man-conversation-row role-${m.role} ${m.streaming ? "streaming" : ""}`}
          >
            <span className="iron-man-conversation-role">
              {m.role === "user" ? "DU" : m.role === "jarvis" ? "JARVIS" : m.role === "tool" ? "TOOL" : "SYS"}
            </span>
            {m.role === "tool" ? (
              <span className="iron-man-conversation-text" style={{ fontFamily: "monospace", fontSize: "10px", color: "#88ffbb", whiteSpace: "pre-wrap", wordBreak: "break-all" }}>
                {m.tool_name && <strong style={{ color: "#00d4ff", display: "block" }}>{m.tool_name}</strong>}
                {m.text}
              </span>
            ) : (
              <span className="iron-man-conversation-text">
                {m.text}
                {m.streaming && <span className="iron-man-conversation-cursor">_</span>}
              </span>
            )}
          </div>
        ))}
      </div>
    </button>
  );
}

function labelFor(kind: string) {
  if (kind === "entity") return "ENTITY";
  if (kind === "approval") return "FREIGABE";
  if (kind === "open_loop") return "OFFEN";
  if (kind === "error") return "FEHLER";
  if (kind === "tool") return "TOOL";
  return "KONTEXT";
}
