import { useCallback, useEffect, useRef, useState } from "react";
import { Orb, type OrbEventSignal, type OrbState } from "./Orb";
import { useCommandBus, type BusCommand } from "../hooks/useCommandBus";
import {
  CornerTopLeft,
  CornerTopRight,
  CornerBottomLeft,
  CornerBottomRight,
} from "./IronManCorners";
import "../styles/iron-man.css";

export interface IronManShellProps {
  orbState: OrbState;
  orbSignal: OrbEventSignal | null;
  typingActivity: number;
  thinking: boolean;
  onSwitchToClassic: () => void;
  onSubmit?: (command: BusCommand) => void | Promise<void>;
}

export function IronManShell({
  orbState,
  orbSignal,
  typingActivity,
  thinking,
  onSwitchToClassic,
  onSubmit,
}: IronManShellProps) {
  const [input, setInput] = useState("");
  const inputRef = useRef<HTMLInputElement | null>(null);
  const bus = useCommandBus(async (command) => {
    if (onSubmit) await onSubmit(command);
  });

  const submit = useCallback(async () => {
    const value = input.trim();
    if (!value) return;
    setInput("");
    await bus.dispatch(value, "text");
  }, [input, bus]);

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") {
        // F1 hat noch keine Modals — ESC blurrt nur den Input.
        inputRef.current?.blur();
        return;
      }
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        inputRef.current?.focus();
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const lastCommand = bus.history[bus.history.length - 1];

  return (
    <div className="iron-man-shell" role="application" aria-label="JARVIS Iron Man Shell">
      <button
        type="button"
        className="iron-man-mode-toggle"
        onClick={onSwitchToClassic}
        title="Zurueck zum klassischen Layout"
      >
        Classic
      </button>

      <CornerTopLeft />
      <CornerTopRight />
      <CornerBottomLeft />
      <CornerBottomRight />

      <div className="iron-man-orb-area">
        <div className="iron-man-orb-frame">
          <Orb
            state={orbState}
            typingActivity={typingActivity}
            heatmapActive={thinking || orbState === "speaking"}
            eventSignal={orbSignal}
          />
        </div>
      </div>

      <div className="iron-man-input-area">
        <div className="iron-man-input-frame">
          <input
            ref={inputRef}
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter") void submit();
            }}
            placeholder="Befehl oder /slash eingeben..."
            spellCheck={false}
            autoFocus
          />
          <div className="iron-man-input-meta">
            <span>{lastCommand ? `Letzter: ${lastCommand.raw}` : "Strg+K fokussiert"}</span>
            <span>F4 — Slash-Autocomplete folgt</span>
          </div>
        </div>
      </div>
    </div>
  );
}
