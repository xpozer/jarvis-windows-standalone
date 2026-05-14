import { useCallback, useEffect, useRef, useState } from "react";

export type RecorderState =
  | "idle"
  | "permission-pending"
  | "permission-denied"
  | "recording"
  | "processing"
  | "error";

export interface WhisperResult {
  ok: boolean;
  text: string;
  language?: string;
  language_probability?: number;
  duration?: number;
}

export interface UseWhisperRecorderOptions {
  hotkeyCode?: string;
  language?: string;
  onResult?: (result: WhisperResult) => void;
  onError?: (message: string) => void;
}

const DEFAULT_HOTKEY = "ControlRight";

function pickMimeType(): string | undefined {
  if (typeof MediaRecorder === "undefined") return undefined;
  const candidates = [
    "audio/webm;codecs=opus",
    "audio/webm",
    "audio/ogg;codecs=opus",
    "audio/ogg",
  ];
  for (const mime of candidates) {
    if (MediaRecorder.isTypeSupported(mime)) return mime;
  }
  return undefined;
}

export function useWhisperRecorder({
  hotkeyCode = DEFAULT_HOTKEY,
  language = "de",
  onResult,
  onError,
}: UseWhisperRecorderOptions = {}) {
  const [state, setState] = useState<RecorderState>("idle");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [supported] = useState(() =>
    typeof window !== "undefined" &&
    typeof navigator !== "undefined" &&
    !!navigator.mediaDevices?.getUserMedia &&
    typeof MediaRecorder !== "undefined",
  );

  const recorderRef = useRef<MediaRecorder | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const activeRef = useRef(false);

  const stopMedia = useCallback(() => {
    if (recorderRef.current) {
      try { recorderRef.current.stop(); } catch { /* noop */ }
    }
    recorderRef.current = null;
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
  }, []);

  const failWith = useCallback(
    (message: string) => {
      setErrorMessage(message);
      setState("error");
      onError?.(message);
      stopMedia();
    },
    [onError, stopMedia],
  );

  const sendBlob = useCallback(
    async (blob: Blob) => {
      setState("processing");
      try {
        const form = new FormData();
        form.append("audio", blob, blob.type.includes("ogg") ? "audio.ogg" : "audio.webm");
        form.append("language", language);
        const response = await fetch("/voice/whisper", {
          method: "POST",
          body: form,
        });
        if (!response.ok) {
          const text = await response.text().catch(() => "");
          throw new Error(`HTTP ${response.status} ${text.slice(0, 120)}`);
        }
        const json: WhisperResult = await response.json();
        if (json.ok && json.text) onResult?.(json);
        setState("idle");
      } catch (err) {
        failWith(err instanceof Error ? err.message : String(err));
      }
    },
    [language, onResult, failWith],
  );

  const startRecording = useCallback(async () => {
    if (!supported || activeRef.current) return;
    activeRef.current = true;
    setState("permission-pending");
    setErrorMessage(null);

    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch (err) {
      activeRef.current = false;
      const denied = err instanceof DOMException && err.name === "NotAllowedError";
      if (denied) {
        setState("permission-denied");
        setErrorMessage("Mikrofon-Berechtigung verweigert.");
        onError?.("Mikrofon-Berechtigung verweigert.");
      } else {
        failWith(err instanceof Error ? err.message : "getUserMedia failed");
      }
      return;
    }

    streamRef.current = stream;
    const mime = pickMimeType();
    let recorder: MediaRecorder;
    try {
      recorder = mime ? new MediaRecorder(stream, { mimeType: mime }) : new MediaRecorder(stream);
    } catch (err) {
      activeRef.current = false;
      failWith(err instanceof Error ? err.message : "MediaRecorder unavailable");
      return;
    }
    recorderRef.current = recorder;
    chunksRef.current = [];

    recorder.ondataavailable = (event) => {
      if (event.data && event.data.size > 0) chunksRef.current.push(event.data);
    };
    recorder.onerror = () => failWith("MediaRecorder error");
    recorder.onstop = () => {
      const finalBlob = new Blob(chunksRef.current, { type: recorder.mimeType || "audio/webm" });
      streamRef.current?.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
      recorderRef.current = null;
      activeRef.current = false;
      if (finalBlob.size === 0) {
        setState("idle");
        return;
      }
      void sendBlob(finalBlob);
    };

    recorder.start(250);
    setState("recording");
  }, [supported, sendBlob, failWith, onError]);

  const stopRecording = useCallback(() => {
    if (!activeRef.current || !recorderRef.current) return;
    try { recorderRef.current.stop(); } catch { /* noop */ }
  }, []);

  useEffect(() => {
    if (!supported) return;

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.code !== hotkeyCode) return;
      // ignore if user is typing in a text input/area
      const target = event.target as HTMLElement | null;
      const tag = target?.tagName?.toLowerCase();
      if (tag === "input" || tag === "textarea" || target?.isContentEditable) return;
      if (event.repeat || activeRef.current) return;
      event.preventDefault();
      void startRecording();
    };
    const onKeyUp = (event: KeyboardEvent) => {
      if (event.code !== hotkeyCode) return;
      if (!activeRef.current) return;
      event.preventDefault();
      stopRecording();
    };

    window.addEventListener("keydown", onKeyDown);
    window.addEventListener("keyup", onKeyUp);
    return () => {
      window.removeEventListener("keydown", onKeyDown);
      window.removeEventListener("keyup", onKeyUp);
    };
  }, [supported, hotkeyCode, startRecording, stopRecording]);

  useEffect(() => {
    return () => {
      stopMedia();
      activeRef.current = false;
    };
  }, [stopMedia]);

  return {
    state,
    errorMessage,
    supported,
    startRecording,
    stopRecording,
    isRecording: state === "recording",
    isProcessing: state === "processing",
  };
}
