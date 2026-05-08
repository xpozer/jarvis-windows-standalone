import { useState } from "react";

/** Kept for backward-compat with TopBar.tsx; new code uses WakeWordView.status instead. */
export type WakeWordStatus = "inactive" | "listening" | "detected" | "unsupported";

export interface WakeWordView {
  /** future: real hotword engine like Picovoice Porcupine */
  enabled: boolean;
  setEnabled: (next: boolean) => void;
  suggestedHotword: string;
  status: "disabled" | "engine-not-loaded" | "armed";
  hint: string;
}

const STORAGE_KEY = "jarvis.wakeWordEnabled";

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

  const setEnabled = (next: boolean) => {
    setEnabledState(next);
    try {
      window.localStorage.setItem(STORAGE_KEY, next ? "1" : "0");
    } catch {
      // ignore quota errors
    }
  };

  // F5b ships the toggle and persistence only. The actual hotword engine
  // (e.g. Picovoice Porcupine running in a Web Worker) is intentionally
  // out of scope until a privacy-friendly licence path is decided.
  return {
    enabled,
    setEnabled,
    suggestedHotword: "JARVIS",
    status: enabled ? "engine-not-loaded" : "disabled",
    hint: enabled
      ? "Wake-Word ist aktiviert, aber die Engine ist noch nicht ausgerollt."
      : "Wake-Word ist deaktiviert (Default). Push-to-Talk via rechter Strg bleibt der Standardweg.",
  };
}
