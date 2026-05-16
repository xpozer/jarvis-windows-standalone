import { useEffect, useRef, useState } from "react";
import type { OrbEventSignal, OrbState } from "../components/Orb";
import type { StreamMessage } from "../components/ConversationStream";
import type { BusCommand } from "./useCommandBus";
import { jarvisSound } from "../sound-engine";

type Role = "operator" | "jarvis";

type PlanStep = {
  id?: string;
  index?: number;
  title?: string;
  status?: "pending" | "running" | "done" | "error" | "blocked" | string;
  detail?: string;
};

type ChatMessageMeta = {
  agent?: string;
  model?: string;
  provider?: string;
  duration_ms?: number;
  memory?: { facts_used?: number; facts_extracted?: number };
};

type Message = {
  role: Role;
  time: string;
  text: string;
  link?: string;
  file?: boolean;
  meta?: ChatMessageMeta;
  streaming?: boolean;
  streamId?: string;
  phase?: string;
  phaseDetail?: string;
  planSteps?: PlanStep[];
  pulse?: number;
};

type ChatApiResponse = {
  ok?: boolean;
  session_id?: string;
  response?: string;
  answer?: string;
  content?: string;
  message?: string | { content?: string };
  agent?: string;
  reason?: string;
  model?: string;
  provider?: string;
  duration_ms?: number;
  meta?: ChatMessageMeta;
  memory?: { facts_used?: number; facts_extracted?: number };
};

type ChatStreamPayload = ChatApiResponse & {
  text?: string;
  delta?: string;
  detail?: string;
  step?: string;
  label?: string;
  kind?: string;
  intensity?: number;
  facts_used?: number;
  id?: string;
  index?: number;
  title?: string;
  status?: string;
};

type ChatStreamEvent = {
  event: string;
  data: ChatStreamPayload;
};

const WORKSPACE_STORAGE_KEY = "jarvis.activeWorkspace";

const initialMessages: Message[] = [
  { role: "operator", time: "11:42", text: "Fasse mir die heutige Systemleistung\nund wichtige Hinweise kurz zusammen." },
  { role: "jarvis", time: "11:42", text: "Alle Systeme arbeiten im normalen Bereich.\nCPU-Auslastung liegt bei 18%, Arbeitsspeicher bei 52%.\nKeine kritischen Hinweise. 2 reine Informationsmeldungen.", link: "DETAILS ANZEIGEN" },
  { role: "operator", time: "11:43", text: "Zeig mir die letzten Daten aus dem Agentennetz\nund moegliche Auffaelligkeiten." },
  { role: "jarvis", time: "11:43", text: "Das Agentennetz arbeitet stabil. Letzte Modellgenauigkeit: 97,3%.\nKeine Auffaelligkeiten erkannt. Alle Werte liegen im erwarteten Bereich.", link: "AGENTEN-DASHBOARD OEFFNEN" },
  { role: "operator", time: "11:44", text: "Erstelle einen Bericht zu Optimierungsmoeglichkeiten\nauf Basis der aktuellen Diagnose." },
  { role: "jarvis", time: "11:44", text: "Bericht erstellt. Es wurden 3 Optimierungsmoeglichkeiten erkannt,\ndie die Effizienz um bis zu 12% verbessern koennten.", file: true },
];

function parseSseBlock(block: string): ChatStreamEvent | null {
  const lines = block.split(/\r?\n/);
  let event = "message";
  const dataLines: string[] = [];
  for (const line of lines) {
    if (line.startsWith("event:")) event = line.slice(6).trim();
    if (line.startsWith("data:")) dataLines.push(line.slice(5).trimStart());
  }
  if (!dataLines.length) return null;
  try {
    return { event, data: JSON.parse(dataLines.join("\n")) as ChatStreamPayload };
  } catch {
    return null;
  }
}

function buildHistory(messages: Message[]) {
  return messages.slice(-10).map((message) => ({
    role: message.role === "operator" ? "user" : "assistant",
    content: message.text,
  }));
}

function readChatResponse(data: ChatApiResponse) {
  if (typeof data.response === "string" && data.response.trim()) return data.response;
  if (typeof data.answer === "string" && data.answer.trim()) return data.answer;
  if (typeof data.content === "string" && data.content.trim()) return data.content;
  if (typeof data.message === "string" && data.message.trim()) return data.message;
  if (data.message && typeof data.message === "object" && typeof data.message.content === "string") return data.message.content;
  return "Ich habe keine Antwort vom lokalen Modell bekommen.";
}

function chatMetaFromResponse(result: ChatApiResponse): ChatMessageMeta {
  return result.meta || {
    agent: result.agent,
    model: result.model,
    provider: result.provider,
    duration_ms: result.duration_ms,
    memory: result.memory,
  };
}

export function useChatStream() {
  const [messages, setMessages] = useState<Message[]>(initialMessages);
  const [input, setInput] = useState("");
  const [thinking, setThinking] = useState(false);
  const [interactionState, setInteractionState] = useState<OrbState>("idle");
  const [orbSignal, setOrbSignal] = useState<OrbEventSignal | null>(null);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const thinkingRef = useRef(thinking);
  thinkingRef.current = thinking;

  const orbState: OrbState = interactionState !== "idle" ? interactionState : thinking ? "thinking" : "idle";
  const typingActivity = Math.min(1, input.length / 80);

  useEffect(() => {
    jarvisSound.setMode(orbState);
  }, [orbState]);

  const conversation: StreamMessage[] = messages
    .filter((m) => m.role === "operator" || m.role === "jarvis" || m.role === "tool")
    .map((m) => ({
      role: (m.role === "operator" ? "user" : m.role === "tool" ? "tool" : "jarvis") as StreamMessage["role"],
      text: m.text || (m.streaming ? "..." : ""),
      time: m.time,
      streaming: !!m.streaming,
      meta: m.meta ? { agent: m.meta.agent, model: m.meta.model } : undefined,
      tool_name: (m as any).tool_name,
    }))
    .slice(-20);

  async function sendMessage(text: string) {
    const cleanText = text.trim();
    if (!cleanText || thinkingRef.current) return;
    const sentAt = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    const history = buildHistory(messages);
    const streamId = `stream_${Date.now()}_${Math.random().toString(36).slice(2)}`;
    setMessages((prev) => [
      ...prev,
      { role: "operator", time: sentAt, text: cleanText },
      { role: "jarvis", time: sentAt, text: "", streaming: true, streamId, phase: "JARVIS initialisiert Kontext...", pulse: 0 },
    ]);
    setInput("");
    setThinking(true);
    setInteractionState("thinking");
    jarvisSound.play("agent_route");
    let errorSoundPlayed = false;
    const workspaceId = (() => {
      try { return window.localStorage.getItem(WORKSPACE_STORAGE_KEY) || "default"; }
      catch { return "default"; }
    })();
    try {
      const response = await fetch("/api/chat/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: cleanText, history, session_id: activeSessionId, workspace_id: workspaceId }),
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      if (!response.body) throw new Error("Streaming wird von diesem Browser nicht unterstuetzt.");

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let receivedDone = false;
      let streamedAnswer = "";

      function appendDelta(delta: string) {
        streamedAnswer += delta;
        setInteractionState("speaking");
        setMessages((prev) => prev.map((message) =>
          message.streamId === streamId ? { ...message, text: message.text + delta, pulse: (message.pulse || 0) + 1 } : message
        ));
      }

      function finishStream(result: ChatApiResponse) {
        receivedDone = true;
        setInteractionState("idle");
        if (result.session_id) setActiveSessionId(result.session_id);
        const finalAnswer = streamedAnswer.trim() || readChatResponse(result);
        setMessages((prev) => prev.map((message) => {
          if (message.streamId !== streamId) return message;
          return { ...message, text: finalAnswer, meta: chatMetaFromResponse(result), streaming: false, phase: "Antwort abgeschlossen", phaseDetail: "" };
        }));
      }

      function updatePhase(label: string, detail = "", step = "") {
        if (step === "answer") setInteractionState("speaking");
        else if (step && step !== "done") setInteractionState("thinking");
        setMessages((prev) => prev.map((message) =>
          message.streamId === streamId ? { ...message, phase: label, phaseDetail: detail, pulse: (message.pulse || 0) + 1 } : message
        ));
      }

      function updatePlanStep(step: PlanStep) {
        const stepId = step.id || step.title || `step_${step.index || 0}`;
        setInteractionState("thinking");
        setMessages((prev) => prev.map((message) => {
          if (message.streamId !== streamId) return message;
          const current = message.planSteps || [];
          const existing = current.findIndex((item) => (item.id || item.title) === stepId);
          const nextStep = { ...step, id: stepId };
          const next = existing >= 0
            ? current.map((item, idx) => (idx === existing ? { ...item, ...nextStep } : item))
            : [...current, nextStep];
          return { ...message, phase: step.title || message.phase, phaseDetail: step.detail || message.phaseDetail, planSteps: next, pulse: (message.pulse || 0) + 1 };
        }));
      }

      function handleEvent(item: ChatStreamEvent) {
        if (item.event === "meta") return;
        if (item.event === "orb") {
          const label = item.data.label || "Orb Signal";
          jarvisSound.play(item.data.kind || "ui_toggle");
          setOrbSignal({ kind: item.data.kind || "pulse", label, detail: item.data.detail || "", intensity: item.data.intensity, nonce: Date.now() + Math.random() });
          return;
        }
        if (item.event === "phase") { updatePhase(item.data.label || "JARVIS arbeitet...", item.data.detail || "", item.data.step || ""); return; }
        if (item.event === "plan_step") {
          updatePlanStep({ id: item.data.id, index: item.data.index, title: item.data.title || item.data.label, status: item.data.status, detail: item.data.detail });
          return;
        }
        if (item.event === "memory") { updatePhase("Gedaechtnis geprueft", `${item.data.facts_used || 0} relevante Memory-Bloecke`, "memory"); return; }
        if (item.event === "delta") {
          const delta = typeof item.data.text === "string" ? item.data.text : item.data.delta;
          if (delta) appendDelta(delta);
          return;
        }
        if (item.event === "done") { jarvisSound.play("done"); finishStream(item.data); return; }
        if (item.event === "error") {
          if (!errorSoundPlayed) { jarvisSound.play("error_pulse"); errorSoundPlayed = true; }
          throw new Error(item.data.detail || "Chat Stream fehlgeschlagen.");
        }
      }

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const blocks = buffer.split(/\n\n/);
        buffer = blocks.pop() || "";
        for (const block of blocks) {
          const item = parseSseBlock(block);
          if (item) handleEvent(item);
        }
      }
      const tail = parseSseBlock(buffer);
      if (tail) handleEvent(tail);
      if (!receivedDone) throw new Error("Chat Stream wurde ohne Abschluss beendet.");
    } catch (error) {
      setInteractionState("idle");
      if (!errorSoundPlayed) jarvisSound.play("error_pulse");
      setMessages((prev) => prev.map((message) =>
        message.streamId === streamId
          ? { ...message, text: `Fehler beim lokalen Chat: ${error instanceof Error ? error.message : String(error)}\n\nPruefe bitte, ob Ollama laeuft und das Modell qwen3:8b vorhanden ist.`, streaming: false, phase: "Fehler im Dialog" }
          : message
      ));
    } finally {
      setThinking(false);
      setInteractionState("idle");
    }
  }

  async function onSubmit(command: BusCommand) {
    await sendMessage(command.raw);
  }

  useEffect(() => {
    function onToolResult(event: Event) {
      const detail = (event as CustomEvent).detail ?? {};
      const sentAt = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      setMessages((prev) => [
        ...prev,
        {
          role: "tool",
          time: sentAt,
          text: typeof detail.result === "string" ? detail.result : JSON.stringify(detail.result, null, 2),
          tool_name: detail.tool_name,
        } as any,
      ]);
    }
    window.addEventListener("jarvis:tool-result", onToolResult);
    return () => window.removeEventListener("jarvis:tool-result", onToolResult);
  }, []);

  return { orbState, orbSignal, typingActivity, thinking, conversation, input, setInput, onSubmit, sendMessage };
}
