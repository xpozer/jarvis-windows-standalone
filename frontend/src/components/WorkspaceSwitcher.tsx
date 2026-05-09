import { useState } from "react";
import type { Workspace } from "../hooks/useWorkspaces";

interface WorkspaceSwitcherProps {
  workspaces: Workspace[];
  active: string;
  onChange: (id: string) => void;
}

export function WorkspaceSwitcher({ workspaces, active, onChange }: WorkspaceSwitcherProps) {
  const [open, setOpen] = useState(false);
  const current = workspaces.find((w) => w.id === active);

  if (workspaces.length === 0) return null;

  return (
    <div className="iron-man-workspace-switcher" data-open={open ? "true" : "false"}>
      <button
        type="button"
        className="iron-man-workspace-trigger"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        title="Workspace wechseln"
        style={{ borderColor: current?.color || undefined }}
      >
        <span className="iron-man-workspace-icon" style={{ color: current?.color || "#8aa1bd" }}>
          {current?.icon || "•"}
        </span>
        <span className="iron-man-workspace-name">{current?.name || "Allgemein"}</span>
        <span className="iron-man-workspace-caret">▾</span>
      </button>

      {open && (
        <>
          <div className="iron-man-workspace-overlay" onClick={() => setOpen(false)} />
          <div className="iron-man-workspace-menu" role="menu">
            {workspaces.map((w) => (
              <button
                key={w.id}
                type="button"
                role="menuitem"
                className={`iron-man-workspace-item ${w.id === active ? "active" : ""}`}
                onClick={() => {
                  onChange(w.id);
                  setOpen(false);
                }}
              >
                <span className="iron-man-workspace-icon" style={{ color: w.color || "#8aa1bd" }}>
                  {w.icon || "•"}
                </span>
                <span className="iron-man-workspace-name">{w.name}</span>
                {w.id === active && <span className="iron-man-workspace-check">✓</span>}
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
