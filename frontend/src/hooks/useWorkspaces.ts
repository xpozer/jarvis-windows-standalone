import { useEffect, useState } from "react";

export interface Workspace {
  id: string;
  name: string;
  color?: string;
  icon?: string;
  ord: number;
  built_in: boolean;
}

const STORAGE_KEY = "jarvis.activeWorkspace";
const DEFAULT_WORKSPACE = "default";

function loadActive(): string {
  if (typeof window === "undefined") return DEFAULT_WORKSPACE;
  try {
    return window.localStorage.getItem(STORAGE_KEY) || DEFAULT_WORKSPACE;
  } catch {
    return DEFAULT_WORKSPACE;
  }
}

export interface UseWorkspacesResult {
  workspaces: Workspace[];
  active: string;
  activeWorkspace: Workspace | null;
  setActive: (id: string) => void;
  loading: boolean;
}

export function useWorkspaces(): UseWorkspacesResult {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [active, setActiveState] = useState<string>(loadActive);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    fetch("/workspaces")
      .then((r) => r.json())
      .then((data) => {
        if (cancelled) return;
        setWorkspaces(data.workspaces || []);
      })
      .catch(() => { /* ignore */ })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, []);

  const setActive = (id: string) => {
    setActiveState(id);
    try { window.localStorage.setItem(STORAGE_KEY, id); } catch { /* ignore */ }
    // Notify other tabs/components via custom event
    try { window.dispatchEvent(new CustomEvent("jarvis-workspace-change", { detail: id })); } catch { /* ignore */ }
  };

  // Listen for workspace changes from other components (e.g. settings)
  useEffect(() => {
    const handler = (event: Event) => {
      const detail = (event as CustomEvent).detail;
      if (typeof detail === "string" && detail !== active) {
        setActiveState(detail);
      }
    };
    window.addEventListener("jarvis-workspace-change", handler);
    return () => window.removeEventListener("jarvis-workspace-change", handler);
  }, [active]);

  const activeWorkspace = workspaces.find((w) => w.id === active) || null;

  return { workspaces, active, activeWorkspace, setActive, loading };
}
