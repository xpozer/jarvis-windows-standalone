type Dispatcher = (text: string, source: string) => Promise<unknown>;
type HistoryAdder = (text: string) => void;

export function useVoiceDispatch(dispatch: Dispatcher, addHistory: HistoryAdder) {
  async function speakVoicePlan(text: string) {
    const clean = text.trim();
    if (!clean) return;
    try {
      if (window.localStorage.getItem("jarvis.ttsMuted") === "1") return;
      const res = await fetch("/voice/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: clean,
          voice: window.localStorage.getItem("jarvis.ttsVoice") || "de-DE-KatjaNeural",
          rate: window.localStorage.getItem("jarvis.ttsRate") || "+0%",
          pitch: window.localStorage.getItem("jarvis.ttsPitch") || "+0Hz",
          engine: window.localStorage.getItem("jarvis.ttsEngine") || "edge",
        }),
      });
      if (!res.ok) return;
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.onended = () => URL.revokeObjectURL(url);
      audio.onerror = () => URL.revokeObjectURL(url);
      await audio.play();
    } catch {
      // Voice feedback is best-effort; the command itself already ran.
    }
  }

  async function handleVoiceText(text: string) {
    const clean = text.trim();
    if (!clean) return;
    addHistory(clean);
    try {
      const workspaceId = window.localStorage.getItem("jarvis.activeWorkspace") || "default";
      const res = await fetch("/voice/runbook/command", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: clean, workspace_id: workspaceId }),
      });
      const data = await res.json();
      if (res.ok && data?.handled) {
        if (data.spoken) void speakVoicePlan(String(data.spoken));
        return;
      }
    } catch {
      // Fallback: normaler Chat, wenn der Voice-Controller nicht erreichbar ist.
    }
    void dispatch(clean, "voice");
  }

  return { handleVoiceText };
}
