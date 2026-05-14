import { useEffect, useRef, useState } from "react";
import type { StreamMessage } from "../components/ConversationStream";

const STORAGE_KEY = "jarvis.ttsMuted";
const VOICE_KEY = "jarvis.ttsVoice";
const RATE_KEY = "jarvis.ttsRate";
const PITCH_KEY = "jarvis.ttsPitch";
const ENGINE_KEY = "jarvis.ttsEngine";
const DEFAULT_VOICE = "de-DE-KatjaNeural";
const DEFAULT_RATE = "+0%";
const DEFAULT_PITCH = "+0Hz";
const DEFAULT_ENGINE = "edge";

const MIN_CHUNK_CHARS = 8; // Schnipsel kleiner als 8 Zeichen werden an nächsten Satz angehängt

function loadMuted(): boolean {
  if (typeof window === "undefined") return false;
  try { return window.localStorage.getItem(STORAGE_KEY) === "1"; } catch { return false; }
}
function loadVoice(): string {
  if (typeof window === "undefined") return DEFAULT_VOICE;
  try { return window.localStorage.getItem(VOICE_KEY) || DEFAULT_VOICE; } catch { return DEFAULT_VOICE; }
}
function loadRate(): string {
  if (typeof window === "undefined") return DEFAULT_RATE;
  try { return window.localStorage.getItem(RATE_KEY) || DEFAULT_RATE; } catch { return DEFAULT_RATE; }
}
function loadPitch(): string {
  if (typeof window === "undefined") return DEFAULT_PITCH;
  try { return window.localStorage.getItem(PITCH_KEY) || DEFAULT_PITCH; } catch { return DEFAULT_PITCH; }
}
function loadEngine(): string {
  if (typeof window === "undefined") return DEFAULT_ENGINE;
  try { return window.localStorage.getItem(ENGINE_KEY) || DEFAULT_ENGINE; } catch { return DEFAULT_ENGINE; }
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

/**
 * Findet das Ende des nächsten kompletten Satzes ab `from`.
 * Returnt den Index NACH dem Satz-Ende (exklusiv), oder -1 wenn kein vollständiger Satz gefunden.
 *
 * Ein "kompletter Satz" endet mit . ! ? oder einer Folge davon (z.B. "!!!"), gefolgt von:
 *   - Whitespace (mind. 1 Zeichen) → Satz fertig
 *   - String-Ende UND streamingDone === true → Satz fertig
 *
 * Wird ignoriert (kein Satzende):
 *   - Punkt zwischen zwei Buchstaben ohne Whitespace ("z.B.")
 *   - Punkt nach 1-2 Ziffern ("1. Erstens")  → behandelt wie regulärer Punkt nur, wenn Folge: Zahl + Punkt + Whitespace + Großbuchstabe (Listen-Marker)
 */
function findSentenceEnd(text: string, from: number, streamingDone: boolean): number {
  const PUNCT = ".!?";
  let i = from;
  while (i < text.length) {
    const ch = text[i];
    if (PUNCT.includes(ch)) {
      // Konsumiere alle direkt aufeinander folgenden Satz-End-Zeichen
      let endPunct = i;
      while (endPunct + 1 < text.length && PUNCT.includes(text[endPunct + 1])) {
        endPunct += 1;
      }
      const next = text[endPunct + 1];
      const prev = i > 0 ? text[i - 1] : "";

      // Abkürzungs-Filter: Buchstabe + . + Buchstabe (z.B., d.h., u.a.)
      if (ch === "." && /[a-zA-ZäöüÄÖÜß]/.test(prev) && next && /[a-zA-ZäöüÄÖÜß]/.test(next)) {
        i = endPunct + 1;
        continue;
      }

      // Listen-Marker: Ziffer + . + Whitespace
      if (ch === "." && /\d/.test(prev)) {
        if (next && /\s/.test(next)) {
          i = endPunct + 1;
          continue;
        }
      }

      // Satzende erkannt wenn Whitespace folgt
      if (next && /\s/.test(next)) {
        return endPunct + 1;
      }
      // Oder wenn Streaming fertig ist UND wir am Text-Ende sind
      if (!next && streamingDone) {
        return endPunct + 1;
      }
      i = endPunct + 1;
      continue;
    }
    i += 1;
  }
  return -1;
}

export interface UseReplyTtsResult {
  muted: boolean;
  setMuted: (next: boolean) => void;
  toggle: () => void;
  supported: boolean;
  speaking: boolean;
  voice: string;
  setVoice: (next: string) => void;
  rate: string;
  setRate: (next: string) => void;
  pitch: string;
  setPitch: (next: string) => void;
  engine: string;
  setEngine: (next: string) => void;
  testVoice: (voice?: string, rate?: string, pitch?: string) => Promise<void>;
}

export function useReplyTts(messages: StreamMessage[]): UseReplyTtsResult {
  const [muted, setMutedState] = useState<boolean>(loadMuted);
  const [voice, setVoiceState] = useState<string>(loadVoice);
  const [rate, setRateState] = useState<string>(loadRate);
  const [pitch, setPitchState] = useState<string>(loadPitch);
  const [engine, setEngineState] = useState<string>(loadEngine);
  const [speaking, setSpeaking] = useState(false);
  const [supported] = useState(() => typeof window !== "undefined" && typeof Audio !== "undefined");

  // Per-message tracking
  const messageKeyRef = useRef<string>("");
  const spokenOffsetRef = useRef<number>(0);

  // Audio queue + playback
  const queueRef = useRef<string[]>([]); // object URLs
  const playingRef = useRef<boolean>(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  // In-flight fetches — tracked so we can abort on stop()
  const inFlightRef = useRef<Set<AbortController>>(new Set());

  // Sequential fetch chain (so chunks ordered)
  const chainRef = useRef<Promise<unknown>>(Promise.resolve());

  // Snapshot of TTS settings at message start (so settings change mid-message uses the new value for following sentences but doesn't break already-queued ones)
  const settingsRef = useRef({ voice, rate, pitch, engine });
  useEffect(() => {
    settingsRef.current = { voice, rate, pitch, engine };
  }, [voice, rate, pitch, engine]);

  function stopAndClear() {
    // Abort any in-flight fetches
    for (const ctrl of inFlightRef.current) {
      try { ctrl.abort(); } catch { /* ignore */ }
    }
    inFlightRef.current.clear();
    // Stop current audio
    if (audioRef.current) {
      try { audioRef.current.pause(); audioRef.current.src = ""; } catch { /* ignore */ }
      audioRef.current = null;
    }
    // Revoke + drop queued URLs
    for (const url of queueRef.current) {
      try { URL.revokeObjectURL(url); } catch { /* ignore */ }
    }
    queueRef.current = [];
    playingRef.current = false;
    setSpeaking(false);
    chainRef.current = Promise.resolve();
  }

  function playNextFromQueue() {
    if (playingRef.current) return;
    const url = queueRef.current.shift();
    if (!url) {
      // Queue empty → maybe still fetching; keep speaking flag if anything is in-flight
      if (inFlightRef.current.size === 0) {
        setSpeaking(false);
      }
      return;
    }
    playingRef.current = true;
    setSpeaking(true);
    const audio = new Audio(url);
    audioRef.current = audio;
    const cleanup = () => {
      try { URL.revokeObjectURL(url); } catch { /* ignore */ }
      playingRef.current = false;
      audioRef.current = null;
      // Schedule next on microtask to avoid recursion
      Promise.resolve().then(() => playNextFromQueue());
    };
    audio.onended = cleanup;
    audio.onerror = cleanup;
    void audio.play().catch(cleanup);
  }

  function enqueueChunk(text: string) {
    const clean = text.trim();
    if (!clean) return;
    const settings = settingsRef.current;
    const controller = new AbortController();
    inFlightRef.current.add(controller);

    chainRef.current = chainRef.current.then(async () => {
      if (controller.signal.aborted) {
        inFlightRef.current.delete(controller);
        return;
      }
      try {
        const res = await fetch("/voice/tts", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: clean, voice: settings.voice, rate: settings.rate, pitch: settings.pitch, engine: settings.engine }),
          signal: controller.signal,
        });
        if (!res.ok) return;
        const blob = await res.blob();
        if (controller.signal.aborted) return;
        const url = URL.createObjectURL(blob);
        queueRef.current.push(url);
        playNextFromQueue();
      } catch {
        // ignore — abort or network failure
      } finally {
        inFlightRef.current.delete(controller);
      }
    });
  }

  // Cleanup on unmount
  useEffect(() => {
    return () => stopAndClear();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Mute switch → stop everything
  useEffect(() => {
    if (muted) stopAndClear();
  }, [muted]);

  // Main scanner — react to messages changes
  useEffect(() => {
    if (!supported || muted) return;
    if (messages.length === 0) return;
    const lastIdx = messages.length - 1;
    const last = messages[lastIdx];
    if (!last || last.role !== "jarvis") return;

    const newKey = `${lastIdx}:${last.role}:${last.time || ""}`;
    if (newKey !== messageKeyRef.current) {
      // New message → reset everything
      stopAndClear();
      messageKeyRef.current = newKey;
      spokenOffsetRef.current = 0;
    }

    const cleanFull = stripMarkdown(last.text || "");
    if (!cleanFull) return;

    const streamingDone = !last.streaming;

    // Scan for completed sentences after spokenOffsetRef.current
    let offset = spokenOffsetRef.current;
    let buffered = "";

    while (offset < cleanFull.length) {
      const end = findSentenceEnd(cleanFull, offset, streamingDone);
      if (end === -1) break; // no more complete sentences
      const piece = cleanFull.slice(offset, end);
      buffered += piece;
      offset = end;
      // skip leading whitespace for next sentence
      while (offset < cleanFull.length && /\s/.test(cleanFull[offset])) offset += 1;

      // Flush buffered if it has reached MIN_CHUNK_CHARS or there's whitespace gap
      if (buffered.trim().length >= MIN_CHUNK_CHARS) {
        enqueueChunk(buffered);
        buffered = "";
      }
    }

    // If streaming is done and buffered still has content (e.g., trailing fragment without sentence end), flush it
    if (streamingDone) {
      // Whatever is left in cleanFull after offset (should be empty if findSentenceEnd worked, but just in case)
      const tail = (buffered + cleanFull.slice(offset)).trim();
      if (tail) {
        enqueueChunk(tail);
        offset = cleanFull.length;
      } else if (buffered) {
        enqueueChunk(buffered);
        buffered = "";
      }
    } else if (buffered) {
      // Streaming, but we have a too-short buffered chunk — keep it for next iteration by NOT advancing the offset past its start
      // Re-find the offset where buffered started
      offset -= buffered.length;
      buffered = "";
    }

    spokenOffsetRef.current = offset;
  }, [messages, supported, muted]);

  const setMuted = (next: boolean) => {
    setMutedState(next);
    try { window.localStorage.setItem(STORAGE_KEY, next ? "1" : "0"); } catch { /* ignore */ }
  };

  const setVoice = (next: string) => {
    setVoiceState(next);
    try { window.localStorage.setItem(VOICE_KEY, next); } catch { /* ignore */ }
  };

  const setRate = (next: string) => {
    setRateState(next);
    try { window.localStorage.setItem(RATE_KEY, next); } catch { /* ignore */ }
  };

  const setPitch = (next: string) => {
    setPitchState(next);
    try { window.localStorage.setItem(PITCH_KEY, next); } catch { /* ignore */ }
  };

  const setEngine = (next: string) => {
    setEngineState(next);
    try { window.localStorage.setItem(ENGINE_KEY, next); } catch { /* ignore */ }
  };

  const testVoice = async (testVoiceParam?: string, testRate?: string, testPitch?: string): Promise<void> => {
    if (!supported) return;
    stopAndClear();
    const useVoice = testVoiceParam || voice;
    const useRate = testRate || rate;
    const usePitch = testPitch || pitch;
    const sampleText = "Hallo, ich bin Jarvis. So klinge ich jetzt.";
    const controller = new AbortController();
    inFlightRef.current.add(controller);
    try {
      setSpeaking(true);
      const res = await fetch("/voice/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: sampleText, voice: useVoice, rate: useRate, pitch: usePitch, engine }),
        signal: controller.signal,
      });
      if (!res.ok) {
        setSpeaking(false);
        return;
      }
      const blob = await res.blob();
      if (controller.signal.aborted) return;
      const url = URL.createObjectURL(blob);
      queueRef.current.push(url);
      playNextFromQueue();
    } catch (err) {
      if ((err as Error).name !== "AbortError") setSpeaking(false);
    } finally {
      inFlightRef.current.delete(controller);
    }
  };

  return {
    muted,
    setMuted,
    toggle: () => setMuted(!muted),
    supported,
    speaking,
    voice,
    setVoice,
    rate,
    setRate,
    pitch,
    setPitch,
    engine,
    setEngine,
    testVoice,
  };
}
