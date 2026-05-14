import { useCallback, useState } from "react";

/** Kept for backward-compat with TopBar.tsx; new code uses WakeWordView.status instead. */
export type WakeWordStatus = "inactive" | "listening" | "detected" | "unsupported";

export interface WakeWordView {
  /** O3 Frontend-Ambient-Stub; echte Engine folgt spaeter in O6. */
  enabled: boolean;
  setEnabled: (next: boolean) => void;
  suggestedHotword: string;
  status: "disabled" | "armed";
  hint: string;
}

const STORAGE_KEY = "jarvis.ambientListening";

function loadEnabled(): boolean {
  if (typeof window === "undefined") return false;
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "1";
  } catch {
    return false;
  }
}

export function useWakeWord(): WakeWordView {
  const [enabled, setEnabledState] = useState<boolean>(loadEnabled);

  const setEnabled = useCallback((next: boolean) => {
    setEnabledState(next);
    try {
      window.localStorage.setItem(STORAGE_KEY, next ? "1" : "0");
    } catch {
      // ignore quota errors
    }
  }, []);

  return {
    enabled,
    setEnabled,
    suggestedHotword: "JARVIS",
    status: enabled ? "armed" : "disabled",
    hint: enabled
      ? "Ambient Listening ist sichtbar aktiv. Die Wake-Word-Engine ist ein Stub; es wird noch kein Always-on-Audio gestreamt."
      : "Ambient Listening ist deaktiviert (Default). Push-to-Talk via rechter Strg bleibt der Standardweg.",
  };
}
