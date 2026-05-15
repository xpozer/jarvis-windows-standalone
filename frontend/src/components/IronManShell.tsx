import { useCallback, useEffect, useRef, useState } from "react";
import { Orb, type OrbEventSignal, type OrbState } from "./Orb";
import { useCommandBus, type BusCommand } from "../hooks/useCommandBus";
import {
  CornerTopLeft,
  CornerTopRight,
  CornerBottomLeft,
  CornerBottomRight,
} from "./IronManCorners";
import { CommandPalette, useCommandPaletteMatches } from "./CommandPalette";
import { useCommandHistory } from "../hooks/useCommandHistory";
import { useWhisperRecorder } from "../hooks/useWhisperRecorder";
import { useWakeWord } from "../hooks/useWakeWord";
import { useWakeWordEngine } from "../hooks/useWakeWordEngine";
import { useOrbStateChannel } from "../hooks/useOrbStateChannel";
import { SLASH_COMMANDS, type SlashCommand } from "../hooks/useSlashCommands";
import { Modal } from "./Modal";
import { useModalStack } from "../hooks/useModalStack";
import { lookupPage } from "../data/pageRegistry";
import { ConversationStream, type OperatorFeedbackItem, type StreamMessage } from "./ConversationStream";
import { useReplyTts } from "../hooks/useReplyTts";
import { SettingsModalBody } from "./SettingsModal";
import { useWorkspaces } from "../hooks/useWorkspaces";
import { WorkspaceSwitcher } from "./WorkspaceSwitcher";
import { WizardModal } from "./WizardModal";
import "../styles/iron-man.css";

export interface IronManShellProps {
  orbState: OrbState;
  orbSignal: OrbEventSignal | null;
  typingActivity: number;
  thinking: boolean;
  onSubmit?: (command: BusCommand) => void | Promise<void>;
  conversation?: StreamMessage[];
  onSwitchToClassic?: () => void;
}

type TimelineEvent = {
  id: string;
  kind: string;
  title: string;
  detail?: string;
  status: string;
  source?: string;
  created_at?: string;
};

type TimelineRun = {
  id: string;
  status: string;
  workspace_id?: string;
};

type OperatorTemplate = {
  id: string;
  name: string;
  description?: string;
  risk?: string;
  enabled?: boolean;
  version?: number;
  workspace_id?: string;
};

export function IronManShell({
  orbState,
  orbSignal,
  typingActivity,
  thinking,
  onSwitchToClassic,
  onSubmit,
  conversation = [],
}: IronManShellProps) {
  const [input, setInput] = useState("");
  const [hotkeyRunnerState, setHotkeyRunnerState] = useState<"running" | "stopped" | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const [briefingSummary, setBriefingSummary] = useState<{
    taskCount: number;
    overdueCount: number;
    emailCount: number;
  } | null>(null);

  const modals = useModalStack();
  const workspaces = useWorkspaces();
  const [feedback, setFeedback] = useState<OperatorFeedbackItem[]>([]);

  const orbChannel = useOrbStateChannel();
  const tts = useReplyTts(conversation);
  const ambient = useWakeWord();
  const ambientAuditReady = useRef(false);

  async function openTimeline(runId?: string) {
    if (!runId) return;
    try {
      const response = await fetch(`/operator/runs/${encodeURIComponent(runId)}`);
      const data = await response.json();
      const events = Array.isArray(data.events) ? data.events as TimelineEvent[] : [];
      const run = data.run as TimelineRun | undefined;
      modals.open({
        id: `operator-run-${runId}`,
        title: `Operator Run ${runId}`,
        body: (
          <div className="iron-man-run-shell">
            <div className="iron-man-run-actions">
              <span>Status: {run?.status || "unbekannt"}</span>
              <button type="button" disabled={run?.status !== "error"} onClick={() => void recoverRun(runId, "retry")}>RETRY</button>
              <button type="button" disabled={run?.status !== "blocked"} onClick={() => void recoverRun(runId, "resume")}>RESUME</button>
              <button type="button" disabled={!["running", "blocked", "error"].includes(run?.status || "")} onClick={() => void recoverRun(runId, "abort")}>ABORT</button>
              <button type="button" onClick={() => void openRunReport(runId)}>BERICHT</button>
            </div>
            <div className="iron-man-run-timeline">
              {events.map((event) => (
                <article className={`iron-man-run-event status-${event.status || "ok"}`} key={event.id}>
                  <span>{event.kind}</span>
                  <div>
                    <b>{event.title}</b>
                    {event.detail && <p>{event.detail}</p>}
                    <small>{event.source || event.created_at || "lokal"}</small>
                  </div>
                </article>
              ))}
              {!events.length && <p className="iron-man-run-empty">Noch keine Timeline Events.</p>}
            </div>
          </div>
        ),
      });
    } catch {
      modals.open({
        id: `operator-run-${runId}`,
        title: "Operator Timeline",
        body: <p className="iron-man-run-empty">Timeline konnte nicht geladen werden.</p>,
      });
    }
  }

  async function recoverRun(runId: string, action: "retry" | "resume" | "abort") {
    try {
      await fetch(`/operator/runs/${encodeURIComponent(runId)}/${action}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reason: `UI ${action}` }),
      });
      await openTimeline(runId);
    } catch {
      // Modal bleibt offen; Fehler ist im naechsten Refresh sichtbar.
    }
  }

  async function openRunReport(runId: string) {
    try {
      const response = await fetch(`/operator/runs/${encodeURIComponent(runId)}/report`);
      const data = await response.json();
      modals.open({
        id: `operator-run-report-${runId}`,
        title: `Run Bericht ${runId}`,
        body: <pre className="iron-man-run-report">{data.report || "Kein Bericht verfuegbar."}</pre>,
      });
    } catch {
      modals.open({
        id: `operator-run-report-${runId}`,
        title: "Run Bericht",
        body: <p className="iron-man-run-empty">Bericht konnte nicht geladen werden.</p>,
      });
    }
  }

  async function openTemplates() {
    try {
      const response = await fetch(`/operator/templates?workspace_id=${encodeURIComponent(workspaces.active)}&limit=20`);
      const data = await response.json();
      const templates = Array.isArray(data.templates) ? data.templates as OperatorTemplate[] : [];
      modals.open({
        id: "operator-templates",
        title: "Run Templates",
        body: (
          <div className="iron-man-template-list">
            {templates.map((template) => (
              <article className={`iron-man-template-card risk-${template.risk || "low"}`} key={template.id}>
                <div>
                  <b>{template.name}</b>
                  <p>{template.description || "Lokale Operator Vorlage"}</p>
                  <small>v{template.version || 1} · {template.risk || "low"} · {template.enabled === false ? "deaktiviert" : "aktiv"}</small>
                </div>
                <button type="button" disabled={template.enabled === false} onClick={() => void runTemplate(template.id)}>
                  START
                </button>
              </article>
            ))}
            {!templates.length && <p className="iron-man-run-empty">Noch keine Templates im aktiven Workspace.</p>}
          </div>
        ),
      });
    } catch {
      modals.open({
        id: "operator-templates",
        title: "Run Templates",
        body: <p className="iron-man-run-empty">Templates konnten nicht geladen werden.</p>,
      });
    }
  }

  async function runTemplate(templateId: string) {
    try {
      const response = await fetch(`/operator/templates/${encodeURIComponent(templateId)}/run`, { method: "POST" });
      const data = await response.json();
      if (data.run_id) await openTimeline(String(data.run_id));
    } catch {
      // Fehler bleibt serverseitig im Status/Trace sichtbar.
    }
  }

  useEffect(() => {
    let cancelled = false;
    fetch("/api/briefing/today")
      .then((res) => {
        if (!res.ok) throw new Error();
        return res.json();
      })
      .then((data) => {
        if (cancelled) return;
        setBriefingSummary({
          taskCount: Array.isArray(data?.tasks?.due_today) ? data.tasks.due_today.length : 0,
          overdueCount: Array.isArray(data?.tasks?.overdue) ? data.tasks.overdue.length : 0,
          emailCount: typeof data?.email?.count === "number" ? data.email.count : 0,
        });
      })
      .catch(() => {});
    return () => { cancelled = true; };
  }, []);

  useEffect(() => {
    let cancelled = false;
    const load = () => {
      fetch(`/operator/feedback/latest?workspace_id=${encodeURIComponent(workspaces.active)}&limit=5`)
        .then((response) => response.json())
        .then((data) => {
          if (!cancelled) setFeedback(Array.isArray(data.items) ? data.items : []);
        })
        .catch(() => {
          if (!cancelled) setFeedback([]);
        });
    };
    load();
    const timer = window.setInterval(load, thinking ? 2200 : 6000);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [workspaces.active, thinking, conversation.length]);

  async function fetchHotkeyRunnerStatus() {
    try {
      const res = await fetch("/dictation/hotkey-runner/status");
      if (!res.ok) return;
      const data = await res.json() as { state?: string };
      setHotkeyRunnerState(data.state === "running" ? "running" : "stopped");
    } catch {
      // silent: don't show button
    }
  }

  useEffect(() => {
    void (async () => {
      try {
        const res = await fetch("/dictation/hotkey-runner/status");
        if (!res.ok) return;
        const data = await res.json() as { state?: string };
        setHotkeyRunnerState(data.state === "running" ? "running" : "stopped");
      } catch {
        // silent — button stays hidden
      }
    })();
  }, []);

  async function toggleHotkeyRunner() {
    if (hotkeyRunnerState === null) return;
    const endpoint = hotkeyRunnerState === "running"
      ? "/dictation/hotkey-runner/stop"
      : "/dictation/hotkey-runner/start";
    try {
      await fetch(endpoint, { method: "POST" });
      await fetchHotkeyRunnerStatus();
    } catch {
      // silent
    }
  }

  // First-run wizard: show on startup if setup is not complete
  useEffect(() => {
    fetch("/first-run/status")
      .then(r => r.json())
      .then((data: { setup_required: boolean; next_steps?: string[] }) => {
        if (data.setup_required) {
          modals.open({
            id: "first-run-wizard",
            title: "JARVIS Einrichtung",
            body: <WizardModal initialStep={data.next_steps?.[0]} onComplete={() => modals.close("first-run-wizard")} />,
          });
        }
      })
      .catch(() => {});
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  function openSlashTarget(cmd: SlashCommand) {
    // Special case: /settings opens the in-shell SettingsModal
    if (cmd.trigger === "/settings") {
      modals.open({
        id: "settings",
        title: "Einstellungen",
        body: <SettingsModalBody tts={tts} wakeWord={ambient} wake={wake} />,
      });
      return;
    }
    const target = cmd.target ?? "";
    const page = lookupPage(target);
    if (!page) {
      modals.open({
        id: `stub-${cmd.trigger}`,
        title: cmd.label,
        body: (
          <div style={{ padding: "12px 4px", color: "#8aa1bd", fontSize: 13, lineHeight: 1.5 }}>
            <p style={{ margin: 0 }}>
              Diese Page ist noch nicht im Iron-Man-Modal verfuegbar.
            </p>
            <p style={{ marginTop: 8, opacity: 0.7 }}>
              Wechsel mit <code>?classic=1</code> ins klassische Layout, um diese Page zu nutzen.
            </p>
          </div>
        ),
      });
      return;
    }
    modals.open({ id: page.id, title: page.title, body: page.render() });
  }

  const bus = useCommandBus(async (command) => {
    if (command.slash) {
      const cmd = SLASH_COMMANDS.find((c) => c.trigger === `/${command.slash}`);
      if (cmd?.action === "navigate") {
        openSlashTarget(cmd);
        return;
      }
    }
    if (onSubmit) await onSubmit(command);
  });

  const history = useCommandHistory();

  const recorder = useWhisperRecorder({
    onResult: (result) => {
      if (!result.text) return;
      void handleVoiceText(result.text);
    },
  });

  const wake = useWakeWordEngine((text: string) => {
    if (!text) return;
    void handleVoiceText(text);
  });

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
    history.add(clean);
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
    void bus.dispatch(clean, "voice");
  }

  useEffect(() => {
    if (!ambientAuditReady.current) {
      ambientAuditReady.current = true;
      return;
    }
    void fetch("/audit/log", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        action: ambient.enabled ? "ambient_listening_enabled" : "ambient_listening_disabled",
        agent: "ui",
        tool: "ambient-toggle",
        risk_level: "low",
        result: ambient.enabled ? "MIC LIVE sichtbar aktiviert" : "Ambient Listening abgeschaltet",
        ui_page: "iron-man-shell",
      }),
    }).catch(() => {});
  }, [ambient.enabled]);

  const [paletteIndex, setPaletteIndex] = useState(0);
  const matches = useCommandPaletteMatches(input);
  const paletteOpen = matches.length > 0 && input.startsWith("/");

  useEffect(() => {
    setPaletteIndex(0);
  }, [input]);

  function applyCommand(command: SlashCommand) {
    setInput("");
    history.add(command.trigger);
    void bus.dispatch(command.trigger, "text");
  }

  const submit = useCallback(async () => {
    const value = input.trim();
    if (!value) return;
    setInput("");
    history.add(value);
    await bus.dispatch(value, "text");
  }, [input, bus, history]);

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") {
        // F1 hat noch keine Modals — ESC blurrt nur den Input.
        inputRef.current?.blur();
        return;
      }
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        inputRef.current?.focus();
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const lastCommand = bus.history[bus.history.length - 1];

  return (
    <div className="iron-man-shell" role="application" aria-label="JARVIS Iron Man Shell">
      <WorkspaceSwitcher
        workspaces={workspaces.workspaces}
        active={workspaces.active}
        onChange={workspaces.setActive}
      />

      <button
        type="button"
        className="iron-man-mode-toggle"
        onClick={onSwitchToClassic}
        title="Zurueck zum klassischen Layout"
      >
        Classic
      </button>

      <button
        type="button"
        className="iron-man-template-toggle"
        onClick={() => void openTemplates()}
        title="Operator Run Templates"
      >
        Templates
      </button>

      {tts.supported && (
        <button
          type="button"
          className={`iron-man-tts-toggle ${tts.muted ? "muted" : "active"}`}
          onClick={() => tts.toggle()}
          title={tts.muted ? "Sprachausgabe aus — klicken zum Aktivieren" : "Sprachausgabe an — klicken zum Stummschalten"}
          aria-pressed={!tts.muted}
        >
          {tts.muted ? "TTS OFF" : tts.speaking ? "TTS LIVE" : "TTS ON"}
        </button>
      )}

      <div
        className={`iron-man-mic-pill state-${ambient.enabled && recorder.state === "idle" ? "ambient" : recorder.state}`}
        title={
          recorder.errorMessage ||
          (ambient.enabled
            ? "Ambient Listening abschalten: Settings oeffnen oder Kill-Switch nutzen"
            : "Rechte Strg halten zum Sprechen")
        }
      >
        <span className="iron-man-mic-dot" />
        <span className="iron-man-mic-label">
          {recorder.state === "recording" && "MIC LIVE"}
          {recorder.state === "processing" && "TRANSKRIBIERE"}
          {recorder.state === "permission-pending" && "MIC..."}
          {recorder.state === "permission-denied" && "MIC BLOCKED"}
          {recorder.state === "error" && "MIC FEHLER"}
          {recorder.state === "idle" && ambient.status === "armed" && "MIC LIVE"}
          {recorder.state === "idle" && ambient.status !== "armed" && (recorder.supported ? "MIC OFF" : "MIC N/A")}
        </span>
      </div>

      {wake.status.available && (
        <div className={`iron-man-wake-pill ${wake.status.running ? "active" : "off"}`} title={wake.status.running ? "Wake-Word aktiv — sag 'Hey JARVIS'" : "Wake-Word aus — in Settings einschalten"}>
          <span className="iron-man-wake-dot" />
          <span className="iron-man-wake-label">
            {wake.status.running ? "WAKE ON" : "WAKE OFF"}
          </span>
        </div>
      )}

      {hotkeyRunnerState !== null && (
        <button
          type="button"
          className={`iron-man-hotkey-toggle ${hotkeyRunnerState === "running" ? "active" : "off"}`}
          onClick={() => void toggleHotkeyRunner()}
          aria-pressed={hotkeyRunnerState === "running"}
          title={hotkeyRunnerState === "running" ? "Diktat-Hotkey aktiv — klicken zum Stoppen" : "Diktat-Hotkey aus — klicken zum Starten"}
        >
          {hotkeyRunnerState === "running" ? "HOTKEY ON" : "HOTKEY OFF"}
        </button>
      )}

      {ambient.enabled && (
        <button
          type="button"
          className="iron-man-ambient-kill"
          onClick={() => ambient.setEnabled(false)}
          title="Ambient Listening abschalten"
        >
          Kill-Switch
        </button>
      )}

      <CornerTopLeft />
      <CornerTopRight />
      {briefingSummary && (
        <div
          style={{
            position: "fixed",
            top: 52,
            right: 12,
            display: "flex",
            flexDirection: "column",
            alignItems: "flex-end",
            gap: 2,
            fontFamily: "'Share Tech Mono', 'Courier New', monospace",
            fontSize: 10,
            lineHeight: 1.4,
            pointerEvents: "none",
            zIndex: 10,
          }}
        >
          <span style={{ color: "#8aa1bd" }}>
            <span style={{ color: briefingSummary.taskCount > 0 ? "#00d4ff" : "#8aa1bd" }}>
              {briefingSummary.taskCount}
            </span>
            {" Aufgaben heute"}
            {briefingSummary.overdueCount > 0 && (
              <span style={{ color: "#ffb800" }}> · {briefingSummary.overdueCount} ueberfaellig</span>
            )}
          </span>
          <span style={{ color: briefingSummary.emailCount > 0 ? "#ffb800" : "#8aa1bd" }}>
            {briefingSummary.emailCount} E-Mails
          </span>
        </div>
      )}
      <CornerBottomLeft />
      <CornerBottomRight />

      <div className="iron-man-orb-area">
        <div className="iron-man-orb-frame">
          <Orb
            state={
              orbChannel.pulse
                ? orbChannel.pulse
                : recorder.state === "recording"
                  ? "listening"
                  : recorder.state === "processing"
                    ? "thinking"
                    : recorder.state === "error" || recorder.state === "permission-denied"
                      ? "error"
                      : ambient.status === "armed"
                        ? "listening"
                        : tts.speaking
                          ? "speaking"
                          : orbState
            }
            typingActivity={typingActivity}
            heatmapActive={thinking || orbState === "speaking" || recorder.isRecording || tts.speaking || ambient.enabled}
            eventSignal={orbSignal}
          />
        </div>
      </div>

      <div className="iron-man-conversation-area">
        <ConversationStream
          messages={conversation}
          thinking={thinking}
          feedback={feedback}
          onFeedbackSelect={(item) => void openTimeline(item.run_id)}
          onExpand={() => {
            modals.open({
              id: "conversation-full",
              title: "Gespraech",
              body: (
                <div style={{ display: "flex", flexDirection: "column", gap: 12, maxHeight: "70vh", overflowY: "auto", paddingRight: 4 }}>
                  {conversation.map((m, idx) => (
                    <div key={`full-${idx}`} style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
                      <span style={{ minWidth: 64, fontSize: 11, letterSpacing: "0.1em", color: m.role === "user" ? "#ffb800" : "#00d4ff" }}>
                        {m.role === "user" ? "DU" : m.role === "jarvis" ? "JARVIS" : "SYS"}
                      </span>
                      <span style={{ flex: 1, fontSize: 13, lineHeight: 1.55, color: "#e6f1ff", whiteSpace: "pre-wrap" }}>{m.text}</span>
                    </div>
                  ))}
                </div>
              ),
            });
          }}
        />
      </div>

      <div className="iron-man-input-area">
        <div className="iron-man-input-frame">
          <input
            ref={inputRef}
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={(event) => {
              if (paletteOpen) {
                if (event.key === "ArrowDown") {
                  event.preventDefault();
                  setPaletteIndex((idx) => Math.min(matches.length - 1, idx + 1));
                  return;
                }
                if (event.key === "ArrowUp") {
                  event.preventDefault();
                  setPaletteIndex((idx) => Math.max(0, idx - 1));
                  return;
                }
                if (event.key === "Tab" || (event.key === "Enter" && matches[paletteIndex])) {
                  event.preventDefault();
                  applyCommand(matches[paletteIndex]);
                  return;
                }
                if (event.key === "Escape") {
                  event.preventDefault();
                  setInput("");
                  return;
                }
              }
              if (!paletteOpen) {
                if (event.key === "ArrowUp" && (event.target as HTMLInputElement).selectionStart === 0) {
                  event.preventDefault();
                  const prev = history.navigate("older");
                  if (prev !== null) setInput(prev);
                  return;
                }
                if (event.key === "ArrowDown") {
                  const target = event.target as HTMLInputElement;
                  if (target.selectionStart === target.value.length) {
                    event.preventDefault();
                    const next = history.navigate("newer");
                    if (next !== null) setInput(next);
                    return;
                  }
                }
              }
              if (event.key === "Enter") {
                event.preventDefault();
                void submit();
              }
            }}
            placeholder="Befehl oder /slash eingeben..."
            spellCheck={false}
            autoFocus
          />
          <div className="iron-man-input-meta">
            <span>
              {orbChannel.pulse
                ? `Pulse: ${orbChannel.pulse} (${orbChannel.reason || "—"})`
                : lastCommand
                  ? `Letzter: ${lastCommand.raw}`
                  : `Strg+K fokussiert · ${history.history.length} Eintraege`}
            </span>
            <span>F6 — Modals aktiv</span>
          </div>
          <CommandPalette
            input={input}
            open={paletteOpen}
            selectedIndex={paletteIndex}
            onPick={applyCommand}
            onSelectIndex={setPaletteIndex}
          />
        </div>
      </div>

      {modals.stack.map((modal, idx) => (
        <Modal
          key={modal.id}
          title={modal.title}
          onClose={() => modals.close(modal.id)}
          index={idx}
        >
          {modal.body}
        </Modal>
      ))}
    </div>
  );
}
