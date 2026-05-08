import { useEffect, useRef } from "react";

export interface StreamMessage {
  role: "user" | "jarvis" | "system";
  text: string;
  time?: string;
  streaming?: boolean;
  meta?: { agent?: string; model?: string };
}

export interface ConversationStreamProps {
  messages: StreamMessage[];
  thinking?: boolean;
  onExpand?: () => void;
  maxVisible?: number;
}

export function ConversationStream({
  messages,
  thinking = false,
  onExpand,
  maxVisible = 3,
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
      <div ref={containerRef} className="iron-man-conversation-list">
        {tail.map((m, idx) => (
          <div
            key={`${m.role}-${idx}-${m.text.length}`}
            className={`iron-man-conversation-row role-${m.role} ${m.streaming ? "streaming" : ""}`}
          >
            <span className="iron-man-conversation-role">{m.role === "user" ? "DU" : m.role === "jarvis" ? "JARVIS" : "SYS"}</span>
            <span className="iron-man-conversation-text">
              {m.text}
              {m.streaming && <span className="iron-man-conversation-cursor">_</span>}
            </span>
          </div>
        ))}
      </div>
    </button>
  );
}
