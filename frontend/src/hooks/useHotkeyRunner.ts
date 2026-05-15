import { useState } from "react";

export function useHotkeyRunner() {
  const [hotkeyRunnerState, setHotkeyRunnerState] = useState<"running" | "stopped" | null>(null);

  async function fetchStatus() {
    try {
      const res = await fetch("/dictation/hotkey-runner/status");
      if (!res.ok) return;
      const data = await res.json() as { state?: string };
      setHotkeyRunnerState(data.state === "running" ? "running" : "stopped");
    } catch {
      // silent: don't show button
    }
  }

  // Fetch on mount — call this from a useEffect in the consumer
  async function init() {
    await fetchStatus();
  }

  async function toggle() {
    if (hotkeyRunnerState === null) return;
    const endpoint = hotkeyRunnerState === "running"
      ? "/dictation/hotkey-runner/stop"
      : "/dictation/hotkey-runner/start";
    try {
      await fetch(endpoint, { method: "POST" });
      await fetchStatus();
    } catch {
      // silent
    }
  }

  return { hotkeyRunnerState, init, toggle };
}
