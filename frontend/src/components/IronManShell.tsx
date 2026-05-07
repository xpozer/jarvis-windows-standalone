import { useCallback, useEffect, useRef, useState } from "react";
import { Orb, type OrbEventSignal, type OrbState } from "./Orb";
import { useCommandBus, type BusCommand } from "../hooks/useCommandBus";
import {
  CornerTopLeft,
  CornerTopRight,
  CornerBottomLeft,
  CornerBottomRight,
} from "./IronManCorners";
import { CommandPalette, useCommandPaletteMatches } from "./CommandPalette";
import { useCommandHistory } from "../hooks/useCommandHistory";
import type { SlashCommand } from "../hooks/useSlashCommands";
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

  const history = useCommandHistory();
  const [paletteIndex, setPaletteIndex] = useState(0);
  const matches = useCommandPaletteMatches(input);
  const paletteOpen = matches.length > 0 && input.startsWith("/");

  useEffect(() => {
    setPaletteIndex(0);
  }, [input]);

  function applyCommand(command: SlashCommand) {
    setInput("");
    history.add(command.trigger);
    void bus.dispatch(command.trigger, "text");
  }

  const submit = useCallback(async () => {
    const value = input.trim();
    if (!value) return;
    setInput("");
    history.add(value);
    await bus.dispatch(value, "text");
  }, [input, bus, history]);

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
              if (paletteOpen) {
                if (event.key === "ArrowDown") {
                  event.preventDefault();
                  setPaletteIndex((idx) => Math.min(matches.length - 1, idx + 1));
                  return;
                }
                if (event.key === "ArrowUp") {
                  event.preventDefault();
                  setPaletteIndex((idx) => Math.max(0, idx - 1));
                  return;
                }
                if (event.key === "Tab" || (event.key === "Enter" && matches[paletteIndex])) {
                  event.preventDefault();
                  applyCommand(matches[paletteIndex]);
                  return;
                }
                if (event.key === "Escape") {
                  event.preventDefault();
                  setInput("");
                  return;
                }
              }
              if (!paletteOpen) {
                if (event.key === "ArrowUp" && (event.target as HTMLInputElement).selectionStart === 0) {
                  event.preventDefault();
                  const prev = history.navigate("older");
                  if (prev !== null) setInput(prev);
                  return;
                }
                if (event.key === "ArrowDown") {
                  const target = event.target as HTMLInputElement;
                  if (target.selectionStart === target.value.length) {
                    event.preventDefault();
                    const next = history.navigate("newer");
                    if (next !== null) setInput(next);
                    return;
                  }
                }
              }
              if (event.key === "Enter") {
                event.preventDefault();
                void submit();
              }
            }}
            placeholder="Befehl oder /slash eingeben..."
            spellCheck={false}
            autoFocus
          />
          <div className="iron-man-input-meta">
            <span>{lastCommand ? `Letzter: ${lastCommand.raw}` : `Strg+K fokussiert · ${history.history.length} Eintraege`}</span>
            <span>F6 — Modal-Anzeige folgt</span>
          </div>
          <CommandPalette
            input={input}
            open={paletteOpen}
            selectedIndex={paletteIndex}
            onPick={applyCommand}
            onSelectIndex={setPaletteIndex}
          />
        </div>
      </div>
    </div>
  );
}
