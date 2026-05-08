import { useEffect, useRef, useState } from "react";

// Minimal shape needed by this hook — compatible with the Message type in App.tsx
export interface StreamMessage {
  role: string;
  text?: string;
  streaming?: boolean;
}

const STORAGE_KEY = "jarvis.ttsMuted";

function loadMuted(): boolean {
  if (typeof window === "undefined") return false;
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "1";
  } catch {
    return false;
  }
}

function stripMarkdown(text: string): string {
  return text
    .replace(/```[\s\S]*?```/g, "Code-Block.")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/^#{1,3}\s+/gm, "")
    .replace(/^[-*]\s+/gm, "")
    .replace(/^\d+\.\s+/gm, "")
    .replace(/\n{2,}/g, ". ")
    .replace(/\n/g, " ")
    .trim();
}

function pickVoice(): SpeechSynthesisVoice | null {
  if (typeof window === "undefined" || !window.speechSynthesis) return null;
  const voices = window.speechSynthesis.getVoices();
  if (voices.length === 0) return null;
  return (
    voices.find((v) => v.lang === "de-DE") ||
    voices.find((v) => v.lang.startsWith("de")) ||
    voices[0]
  );
}

export interface UseReplyTtsResult {
  muted: boolean;
  setMuted: (next: boolean) => void;
  toggle: () => void;
  supported: boolean;
  speaking: boolean;
}

export function useReplyTts(messages: StreamMessage[]): UseReplyTtsResult {
  const [muted, setMutedState] = useState<boolean>(loadMuted);
  const [speaking, setSpeaking] = useState(false);
  const [supported] = useState(() => typeof window !== "undefined" && !!window.speechSynthesis);
  const lastSpokenRef = useRef<string>("");

  // ensure voiceschanged fires at least once
  useEffect(() => {
    if (!supported) return;
    const handler = () => { /* getVoices warm-up */ };
    window.speechSynthesis.addEventListener("voiceschanged", handler);
    return () => window.speechSynthesis.removeEventListener("voiceschanged", handler);
  }, [supported]);

  useEffect(() => {
    if (!supported || muted) return;
    if (messages.length === 0) return;
    const last = messages[messages.length - 1];
    if (!last || last.role !== "jarvis") return;
    if (last.streaming) return;
    const clean = stripMarkdown(last.text || "").trim();
    if (!clean) return;
    // signature: combine text + role so the same answer doesn't fire twice
    const signature = `${last.role}:${clean}`;
    if (signature === lastSpokenRef.current) return;
    lastSpokenRef.current = signature;

    try {
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(clean);
      utter.lang = "de-DE";
      utter.rate = 1.05;
      utter.pitch = 0.95;
      utter.volume = 1.0;
      const voice = pickVoice();
      if (voice) utter.voice = voice;
      utter.onstart = () => setSpeaking(true);
      utter.onend = () => setSpeaking(false);
      utter.onerror = () => setSpeaking(false);
      window.speechSynthesis.speak(utter);
    } catch {
      setSpeaking(false);
    }
  }, [messages, supported, muted]);

  const setMuted = (next: boolean) => {
    setMutedState(next);
    try {
      window.localStorage.setItem(STORAGE_KEY, next ? "1" : "0");
    } catch { /* ignore */ }
    if (next && supported) {
      try { window.speechSynthesis.cancel(); } catch { /* ignore */ }
      setSpeaking(false);
    }
  };

  return {
    muted,
    setMuted,
    toggle: () => setMuted(!muted),
    supported,
    speaking,
  };
}
