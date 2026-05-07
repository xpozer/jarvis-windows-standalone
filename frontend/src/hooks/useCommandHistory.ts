import { useCallback, useEffect, useState } from "react";

const STORAGE_KEY = "jarvis.commandHistory";
const MAX_ENTRIES = 50;

function load(): string[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (Array.isArray(parsed)) {
      return parsed.filter((x): x is string => typeof x === "string").slice(-MAX_ENTRIES);
    }
  } catch {
    // ignore corrupt data
  }
  return [];
}

function save(items: string[]) {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(items.slice(-MAX_ENTRIES)));
  } catch {
    // ignore quota errors
  }
}

export interface CommandHistoryHook {
  history: string[];
  add: (entry: string) => void;
  clear: () => void;
  /** Navigate by offset (-1 older, +1 newer). Returns the entry at the resulting cursor, or null when the cursor leaves the bounds. */
  navigate: (direction: "older" | "newer") => string | null;
  /** Reset cursor to "after the newest entry". Call when the user starts typing. */
  resetCursor: () => void;
}

export function useCommandHistory(): CommandHistoryHook {
  const [history, setHistory] = useState<string[]>(load);
  const [cursor, setCursor] = useState<number>(-1);

  useEffect(() => {
    save(history);
  }, [history]);

  const add = useCallback((entry: string) => {
    const trimmed = entry.trim();
    if (!trimmed) return;
    setHistory((prev) => {
      // dedupe consecutive duplicates
      if (prev.length && prev[prev.length - 1] === trimmed) return prev;
      const next = [...prev, trimmed];
      return next.length > MAX_ENTRIES ? next.slice(next.length - MAX_ENTRIES) : next;
    });
    setCursor(-1);
  }, []);

  const clear = useCallback(() => {
    setHistory([]);
    setCursor(-1);
  }, []);

  const navigate = useCallback(
    (direction: "older" | "newer"): string | null => {
      if (history.length === 0) return null;
      let nextCursor: number;
      if (direction === "older") {
        nextCursor = cursor === -1 ? history.length - 1 : Math.max(0, cursor - 1);
      } else {
        if (cursor === -1) return null;
        nextCursor = cursor + 1;
        if (nextCursor >= history.length) {
          setCursor(-1);
          return "";
        }
      }
      setCursor(nextCursor);
      return history[nextCursor] ?? null;
    },
    [history, cursor],
  );

  const resetCursor = useCallback(() => setCursor(-1), []);

  return { history, add, clear, navigate, resetCursor };
}
