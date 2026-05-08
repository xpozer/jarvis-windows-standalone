import { useEffect, useRef, useState } from "react";
import type { StreamMessage } from "../components/ConversationStream";

const STORAGE_KEY = "jarvis.ttsMuted";
const VOICE_KEY = "jarvis.ttsVoice";
const DEFAULT_VOICE = "de-DE-KatjaNeural";

function loadMuted(): boolean {
  if (typeof window === "undefined") return false;
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "1";
  } catch {
    return false;
  }
}

function loadVoice(): string {
  if (typeof window === "undefined") return DEFAULT_VOICE;
  try {
    return window.localStorage.getItem(VOICE_KEY) || DEFAULT_VOICE;
  } catch {
    return DEFAULT_VOICE;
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

export interface UseReplyTtsResult {
  muted: boolean;
  setMuted: (next: boolean) => void;
  toggle: () => void;
  supported: boolean;
  speaking: boolean;
  voice: string;
  setVoice: (next: string) => void;
}

export function useReplyTts(messages: StreamMessage[]): UseReplyTtsResult {
  const [muted, setMutedState] = useState<boolean>(loadMuted);
  const [voice, setVoiceState] = useState<string>(loadVoice);
  const [speaking, setSpeaking] = useState(false);
  const [supported] = useState(() => typeof window !== "undefined" && typeof Audio !== "undefined");
  const lastSpokenRef = useRef<string>("");
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const objectUrlRef = useRef<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  function stop() {
    try {
      abortRef.current?.abort();
    } catch { /* ignore */ }
    abortRef.current = null;
    if (audioRef.current) {
      try {
        audioRef.current.pause();
        audioRef.current.src = "";
      } catch { /* ignore */ }
    }
    if (objectUrlRef.current) {
      try { URL.revokeObjectURL(objectUrlRef.current); } catch { /* ignore */ }
      objectUrlRef.current = null;
    }
    setSpeaking(false);
  }

  useEffect(() => {
    return () => {
      stop();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!supported || muted) return;
    if (messages.length === 0) return;
    const last = messages[messages.length - 1];
    if (!last || last.role !== "jarvis") return;
    if (last.streaming) return;
    const clean = stripMarkdown(last.text || "").trim();
    if (!clean) return;
    const signature = `${last.role}:${clean}`;
    if (signature === lastSpokenRef.current) return;
    lastSpokenRef.current = signature;

    // Stop any running playback before starting a new one
    stop();

    const controller = new AbortController();
    abortRef.current = controller;

    (async () => {
      try {
        setSpeaking(true);
        const res = await fetch("/voice/tts", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: clean, voice }),
          signal: controller.signal,
        });
        if (!res.ok) {
          setSpeaking(false);
          return;
        }
        const blob = await res.blob();
        if (controller.signal.aborted) return;
        const url = URL.createObjectURL(blob);
        objectUrlRef.current = url;
        const audio = new Audio(url);
        audioRef.current = audio;
        audio.onended = () => {
          if (objectUrlRef.current) {
            try { URL.revokeObjectURL(objectUrlRef.current); } catch { /* ignore */ }
            objectUrlRef.current = null;
          }
          setSpeaking(false);
        };
        audio.onerror = () => {
          setSpeaking(false);
        };
        await audio.play().catch(() => setSpeaking(false));
      } catch (err) {
        if ((err as Error).name !== "AbortError") {
          setSpeaking(false);
        }
      }
    })();
  }, [messages, supported, muted, voice]);

  const setMuted = (next: boolean) => {
    setMutedState(next);
    try {
      window.localStorage.setItem(STORAGE_KEY, next ? "1" : "0");
    } catch { /* ignore */ }
    if (next) stop();
  };

  const setVoice = (next: string) => {
    setVoiceState(next);
    try {
      window.localStorage.setItem(VOICE_KEY, next);
    } catch { /* ignore */ }
  };

  return {
    muted,
    setMuted,
    toggle: () => setMuted(!muted),
    supported,
    speaking,
    voice,
    setVoice,
  };
}
