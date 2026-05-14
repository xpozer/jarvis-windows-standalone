import { useEffect, useMemo, useRef } from "react";
import { getMatchingCommands, type SlashCommand } from "../hooks/useSlashCommands";

export interface CommandPaletteProps {
  input: string;
  open: boolean;
  selectedIndex: number;
  onPick: (command: SlashCommand) => void;
  onSelectIndex: (index: number) => void;
}

export function useCommandPaletteMatches(input: string): SlashCommand[] {
  return useMemo(() => {
    if (!input.startsWith("/")) return [];
    const matches = getMatchingCommands(input);
    return matches.slice(0, 8);
  }, [input]);
}

export function CommandPalette({
  input,
  open,
  selectedIndex,
  onPick,
  onSelectIndex,
}: CommandPaletteProps) {
  const matches = useCommandPaletteMatches(input);
  const listRef = useRef<HTMLUListElement | null>(null);

  useEffect(() => {
    if (!open || !listRef.current) return;
    const item = listRef.current.querySelector<HTMLElement>(`[data-idx="${selectedIndex}"]`);
    item?.scrollIntoView({ block: "nearest" });
  }, [open, selectedIndex]);

  if (!open || matches.length === 0) return null;

  return (
    <ul ref={listRef} className="command-palette" role="listbox" aria-label="Slash-Commands">
      {matches.map((cmd, idx) => (
        <li
          key={cmd.trigger}
          data-idx={idx}
          className={`command-palette-item ${idx === selectedIndex ? "active" : ""}`}
          role="option"
          aria-selected={idx === selectedIndex}
          onMouseEnter={() => onSelectIndex(idx)}
          onMouseDown={(event) => {
            event.preventDefault();
            onPick(cmd);
          }}
        >
          <span className="command-palette-trigger">{cmd.label}</span>
          <span className="command-palette-description">{cmd.description}</span>
        </li>
      ))}
      <li className="command-palette-hint">↑↓ blaettern · Enter ausfuehren · ESC schliessen</li>
    </ul>
  );
}
