import { useCallback, useEffect, useState } from "react";
import type { ReactNode } from "react";

export interface ModalEntry {
  id: string;
  title?: string;
  body: ReactNode;
}

export interface ModalStackHook {
  stack: ModalEntry[];
  open: (entry: ModalEntry) => void;
  close: (id?: string) => void;
  closeTop: () => void;
  closeAll: () => void;
  has: (id: string) => boolean;
}

export function useModalStack(): ModalStackHook {
  const [stack, setStack] = useState<ModalEntry[]>([]);

  const open = useCallback((entry: ModalEntry) => {
    setStack((prev) => {
      const existing = prev.findIndex((m) => m.id === entry.id);
      if (existing >= 0) {
        // bring to top
        const next = prev.slice();
        const [item] = next.splice(existing, 1);
        next.push({ ...item, ...entry });
        return next;
      }
      return [...prev, entry];
    });
  }, []);

  const close = useCallback((id?: string) => {
    setStack((prev) => {
      if (!id) return prev.slice(0, -1);
      return prev.filter((m) => m.id !== id);
    });
  }, []);

  const closeTop = useCallback(() => {
    setStack((prev) => prev.slice(0, -1));
  }, []);

  const closeAll = useCallback(() => setStack([]), []);

  const has = useCallback(
    (id: string) => stack.some((m) => m.id === id),
    [stack],
  );

  useEffect(() => {
    if (stack.length === 0) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault();
        closeTop();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [stack.length, closeTop]);

  return { stack, open, close, closeTop, closeAll, has };
}
