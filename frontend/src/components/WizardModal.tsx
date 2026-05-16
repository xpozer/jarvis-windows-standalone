import { useState } from "react";

export interface WizardModalProps {
  initialStep?: string;
  onComplete: () => void;
}

type StepId = "provider_choice" | "microphone_test" | "workspace_folder" | "workspace_choice" | "privacy_summary";

const STEP_ORDER: StepId[] = [
  "provider_choice",
  "microphone_test",
  "workspace_folder",
  "workspace_choice",
  "privacy_summary",
];

const STEP_LABELS: Record<StepId, string> = {
  provider_choice: "01 — KI-Anbieter",
  microphone_test: "02 — Lautsprecher",
  workspace_folder: "03 — Workspace",
  workspace_choice: "04 — Workspace",
  privacy_summary: "05 — Datenschutz",
};

const PROVIDERS = [
  { id: "ollama", label: "Ollama", description: "Lokal · kein API-Key" },
  { id: "openai", label: "OpenAI", description: "GPT-4o · API-Key nötig" },
  { id: "anthropic", label: "Anthropic", description: "Claude · API-Key nötig" },
  { id: "groq", label: "Groq", description: "Fast inference · API-Key nötig" },
  { id: "gemini", label: "Gemini", description: "Google · API-Key nötig" },
  { id: "openrouter", label: "OpenRouter", description: "Multi-Provider" },
];

type PrivacySettings = {
  telemetry: boolean;
  mic_default_off: boolean;
  local_first: boolean;
  requires_approval_for_side_effects: boolean;
};

const DEFAULT_PRIVACY: PrivacySettings = {
  telemetry: false,
  mic_default_off: true,
  local_first: true,
  requires_approval_for_side_effects: true,
};

async function advanceWizardStep(
  step_id: StepId,
  extra?: Record<string, unknown>,
): Promise<void> {
  await fetch("/api/wizard/advance", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ step_id, ...extra }),
  });
}

// ─── Step 1: Provider Choice ─────────────────────────────────────────────────
function StepProviderChoice({ onNext }: { onNext: () => void }) {
  const [selected, setSelected] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  async function handleConfirm() {
    if (!selected) return;
    setSaving(true);
    try {
      await advanceWizardStep("provider_choice", { provider: selected });
      onNext();
    } finally {
      setSaving(false);
    }
  }

  return (
    <div style={styles.stepBody}>
      <p style={styles.stepDescription}>
        Welcher KI-Anbieter soll JARVIS antreiben? Die Wahl kann später in den Einstellungen geändert werden.
      </p>
      <div style={styles.providerGrid}>
        {PROVIDERS.map((p) => (
          <button
            key={p.id}
            type="button"
            style={{
              ...styles.providerBtn,
              ...(selected === p.id ? styles.providerBtnSelected : {}),
            }}
            onClick={() => setSelected(p.id)}
          >
            <span style={styles.providerName}>{p.label}</span>
            <span style={styles.providerDesc}>{p.description}</span>
          </button>
        ))}
      </div>
      <div style={styles.footer}>
        <button
          type="button"
          style={{
            ...styles.actionBtn,
            ...styles.actionBtnPrimary,
            ...(!selected || saving ? styles.actionBtnDisabled : {}),
          }}
          disabled={!selected || saving}
          onClick={() => void handleConfirm()}
        >
          {saving ? "Speichern..." : "Weiter →"}
        </button>
      </div>
    </div>
  );
}

// ─── Step 2: Microphone Test ──────────────────────────────────────────────────
function StepMicrophoneTest({ onNext }: { onNext: () => void }) {
  const [testing, setTesting] = useState(false);
  const [advancing, setAdvancing] = useState(false);

  async function handleTestMic() {
    setTesting(true);
    try {
      const res = await fetch("/voice/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: "JARVIS bereit",
          voice: "de-DE-KatjaNeural",
          engine: "edge",
        }),
      });
      if (res.ok) {
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        audio.onended = () => URL.revokeObjectURL(url);
        audio.onerror = () => URL.revokeObjectURL(url);
        await audio.play();
      }
    } catch {
      // Best-effort — user may not have audio device
    } finally {
      setTesting(false);
    }
  }

  async function handleNext() {
    setAdvancing(true);
    try {
      await advanceWizardStep("microphone_test");
      onNext();
    } finally {
      setAdvancing(false);
    }
  }

  return (
    <div style={styles.stepBody}>
      <p style={styles.stepDescription}>
        Sprachsteuerung ist optional. JARVIS funktioniert vollständig per Texteingabe.
        Du kannst jetzt einen Audiotest starten — oder direkt überspringen.
      </p>
      <div style={styles.micTestBox}>
        <span style={styles.micIcon}>🔊</span>
        <div>
          <div style={styles.micTitle}>Lautsprecher-Test</div>
          <div style={styles.micHint}>Spielt "JARVIS bereit" über die Lautsprecher ab.</div>
        </div>
        <button
          type="button"
          style={{
            ...styles.actionBtn,
            ...(testing ? styles.actionBtnDisabled : {}),
          }}
          disabled={testing}
          onClick={() => void handleTestMic()}
        >
          {testing ? "Spielt..." : "Ton abspielen"}
        </button>
      </div>
      <div style={styles.footer}>
        <button
          type="button"
          style={{
            ...styles.actionBtn,
            ...styles.actionBtnPrimary,
            ...(advancing ? styles.actionBtnDisabled : {}),
          }}
          disabled={advancing}
          onClick={() => void handleNext()}
        >
          {advancing ? "..." : "Weiter →"}
        </button>
      </div>
    </div>
  );
}

// ─── Step 3: Workspace Folder ─────────────────────────────────────────────────
function StepWorkspaceFolder({ onNext }: { onNext: () => void }) {
  const [path, setPath] = useState("./data/workspace");
  const [saving, setSaving] = useState(false);

  async function handleSave() {
    setSaving(true);
    try {
      await advanceWizardStep("workspace_folder", { workspace_path: path });
      onNext();
    } finally {
      setSaving(false);
    }
  }

  return (
    <div style={styles.stepBody}>
      <p style={styles.stepDescription}>
        Wo soll JARVIS Dateien, Skripte und Workspace-Daten speichern? Relativer oder absoluter Pfad.
      </p>
      <div style={styles.inputGroup}>
        <label style={styles.inputLabel} htmlFor="workspace-path">
          Workspace-Pfad
        </label>
        <input
          id="workspace-path"
          type="text"
          value={path}
          onChange={(e) => setPath(e.target.value)}
          style={styles.textInput}
          spellCheck={false}
          placeholder="./data/workspace"
        />
        <span style={styles.inputHint}>
          Standard: <code style={styles.code}>./data/workspace</code> (relativ zum JARVIS-Verzeichnis)
        </span>
      </div>
      <div style={styles.footer}>
        <button
          type="button"
          style={{
            ...styles.actionBtn,
            ...styles.actionBtnPrimary,
            ...(!path.trim() || saving ? styles.actionBtnDisabled : {}),
          }}
          disabled={!path.trim() || saving}
          onClick={() => void handleSave()}
        >
          {saving ? "Speichern..." : "Speichern & Weiter →"}
        </button>
      </div>
    </div>
  );
}

// ─── Step 4: Privacy Summary ──────────────────────────────────────────────────
const PRIVACY_LABELS: Record<keyof PrivacySettings, { label: string; hint: string }> = {
  telemetry: {
    label: "Telemetrie",
    hint: "Anonyme Nutzungsdaten senden (deaktiviert = kein Tracking)",
  },
  mic_default_off: {
    label: "Mikrofon standardmäßig aus",
    hint: "Mikrofon muss explizit aktiviert werden",
  },
  local_first: {
    label: "Local-First",
    hint: "Daten werden bevorzugt lokal verarbeitet",
  },
  requires_approval_for_side_effects: {
    label: "Aktionen bestätigen",
    hint: "Systemaktionen erfordern deine Zustimmung",
  },
};

function StepPrivacySummary({ onComplete }: { onComplete: () => void }) {
  const [privacy, setPrivacy] = useState<PrivacySettings>({ ...DEFAULT_PRIVACY });
  const [saving, setSaving] = useState(false);

  function toggle(key: keyof PrivacySettings) {
    setPrivacy((prev) => ({ ...prev, [key]: !prev[key] }));
  }

  async function handleDone() {
    setSaving(true);
    try {
      await fetch("/first-run/complete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ privacy, completed: true }),
      });
      onComplete();
    } finally {
      setSaving(false);
    }
  }

  return (
    <div style={styles.stepBody}>
      <p style={styles.stepDescription}>
        Überprüfe deine Datenschutz-Einstellungen. Alles kann später in den Einstellungen geändert werden.
      </p>
      <div style={styles.privacyList}>
        {(Object.keys(privacy) as (keyof PrivacySettings)[]).map((key) => {
          const { label, hint } = PRIVACY_LABELS[key];
          const value = privacy[key];
          return (
            <label key={key} style={styles.privacyRow} htmlFor={`privacy-${key}`}>
              <div style={styles.privacyText}>
                <span style={styles.privacyLabel}>{label}</span>
                <span style={styles.privacyHint}>{hint}</span>
              </div>
              <div
                style={{
                  ...styles.toggleTrack,
                  ...(value ? styles.toggleTrackOn : styles.toggleTrackOff),
                }}
                onClick={() => toggle(key)}
                role="checkbox"
                aria-checked={value}
                aria-label={label}
                tabIndex={0}
                onKeyDown={(e) => { if (e.key === " " || e.key === "Enter") toggle(key); }}
              >
                <div
                  style={{
                    ...styles.toggleThumb,
                    ...(value ? styles.toggleThumbOn : styles.toggleThumbOff),
                  }}
                />
              </div>
            </label>
          );
        })}
      </div>
      <div style={styles.footer}>
        <button
          type="button"
          style={{
            ...styles.actionBtn,
            ...styles.actionBtnPrimary,
            ...(saving ? styles.actionBtnDisabled : {}),
          }}
          disabled={saving}
          onClick={() => void handleDone()}
        >
          {saving ? "Speichern..." : "Fertig — JARVIS starten"}
        </button>
      </div>
    </div>
  );
}

// ─── Main Wizard Modal ────────────────────────────────────────────────────────
export function WizardModal({ initialStep, onComplete }: WizardModalProps) {
  const startIndex = initialStep
    ? Math.max(0, STEP_ORDER.indexOf(initialStep as StepId))
    : 0;
  const [stepIndex, setStepIndex] = useState(startIndex);

  const currentStep = STEP_ORDER[stepIndex];
  const totalSteps = STEP_ORDER.length;

  function next() {
    setStepIndex((i) => Math.min(totalSteps - 1, i + 1));
  }

  return (
    <div style={styles.wizard}>
      {/* Step progress bar */}
      <div style={styles.progressBar}>
        {STEP_ORDER.map((step, idx) => (
          <div
            key={step}
            style={{
              ...styles.progressStep,
              ...(idx < stepIndex
                ? styles.progressStepDone
                : idx === stepIndex
                  ? styles.progressStepActive
                  : styles.progressStepFuture),
            }}
          >
            <span style={styles.progressLabel}>{STEP_LABELS[step]}</span>
          </div>
        ))}
      </div>

      {/* Step content */}
      <div style={styles.stepContainer}>
        {currentStep === "provider_choice" && (
          <StepProviderChoice onNext={next} />
        )}
        {currentStep === "microphone_test" && (
          <StepMicrophoneTest onNext={next} />
        )}
        {currentStep === "workspace_folder" && (
          <StepWorkspaceFolder onNext={next} />
        )}
        {currentStep === "workspace_choice" && (() => {
          const workspaceOptions = ["Arbeit", "Privat", "Lernen", "Projekte"];
          return (
            <div>
              <div className="set-hint">Wähle deinen Standard-Workspace für den Start.</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 12 }}>
                {workspaceOptions.map(ws => (
                  <button
                    key={ws}
                    className="termin-parse-btn"
                    style={{ textAlign: "left", padding: "8px 14px" }}
                    onClick={async () => {
                      await advanceWizardStep("workspace_choice", { default_workspace: ws });
                      next();
                    }}
                  >
                    {ws}
                  </button>
                ))}
              </div>
              <button className="termin-parse-btn" style={{ marginTop: 12, opacity: 0.6 }} onClick={next}>
                Überspringen
              </button>
            </div>
          );
        })()}
        {currentStep === "privacy_summary" && (
          <StepPrivacySummary onComplete={onComplete} />
        )}
      </div>

      {/* Step counter */}
      <div style={styles.stepCounter}>
        SCHRITT {stepIndex + 1} / {totalSteps}
      </div>
    </div>
  );
}

// ─── Inline styles ─────────────────────────────────────────────────────────────
// IronMan HUD aesthetic: dark bg #0a1628, cyan #00d4ff, yellow #ffb800, monospace
const styles: Record<string, React.CSSProperties> = {
  wizard: {
    fontFamily: '"JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, monospace',
    color: "#e6f1ff",
    minWidth: 420,
    maxWidth: 680,
  },

  // Progress bar
  progressBar: {
    display: "flex",
    gap: 4,
    marginBottom: 24,
  },
  progressStep: {
    flex: 1,
    padding: "6px 8px",
    borderRadius: 4,
    borderTop: "2px solid transparent",
    fontSize: 9,
    letterSpacing: "0.1em",
    textTransform: "uppercase" as const,
    textAlign: "center" as const,
    transition: "all 0.2s ease",
  },
  progressStepDone: {
    borderTopColor: "rgba(0, 212, 255, 0.6)",
    background: "rgba(0, 212, 255, 0.06)",
    color: "rgba(0, 212, 255, 0.55)",
  },
  progressStepActive: {
    borderTopColor: "#00d4ff",
    background: "rgba(0, 212, 255, 0.12)",
    color: "#00d4ff",
  },
  progressStepFuture: {
    borderTopColor: "rgba(91, 107, 130, 0.3)",
    background: "rgba(10, 22, 40, 0.4)",
    color: "rgba(91, 107, 130, 0.6)",
  },
  progressLabel: {
    display: "block",
  },

  // Step container
  stepContainer: {
    minHeight: 240,
  },
  stepBody: {
    display: "flex",
    flexDirection: "column" as const,
    gap: 20,
  },
  stepDescription: {
    margin: 0,
    fontSize: 13,
    lineHeight: 1.65,
    color: "#8aa1bd",
  },

  // Provider grid
  providerGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(3, 1fr)",
    gap: 10,
  },
  providerBtn: {
    display: "flex",
    flexDirection: "column" as const,
    gap: 4,
    padding: "12px 14px",
    background: "rgba(10, 22, 40, 0.6)",
    border: "1px solid rgba(0, 212, 255, 0.18)",
    borderRadius: 8,
    cursor: "pointer",
    textAlign: "left" as const,
    transition: "all 0.15s ease",
    color: "#e6f1ff",
    fontFamily: "inherit",
  },
  providerBtnSelected: {
    background: "rgba(0, 212, 255, 0.14)",
    borderColor: "#00d4ff",
    boxShadow: "0 0 14px rgba(0, 212, 255, 0.2)",
  },
  providerName: {
    fontSize: 13,
    fontWeight: 600,
    letterSpacing: "0.04em",
    color: "#e6f1ff",
  },
  providerDesc: {
    fontSize: 10,
    color: "#5b6b82",
    letterSpacing: "0.06em",
  },

  // Mic test box
  micTestBox: {
    display: "flex",
    alignItems: "center",
    gap: 16,
    padding: "16px 18px",
    background: "rgba(10, 22, 40, 0.55)",
    border: "1px solid rgba(0, 212, 255, 0.16)",
    borderRadius: 10,
  },
  micIcon: {
    fontSize: 28,
    lineHeight: 1,
    flexShrink: 0,
  },
  micTitle: {
    fontSize: 13,
    fontWeight: 600,
    color: "#e6f1ff",
    marginBottom: 4,
  },
  micHint: {
    fontSize: 11,
    color: "#5b6b82",
    letterSpacing: "0.05em",
  },

  // Workspace input
  inputGroup: {
    display: "flex",
    flexDirection: "column" as const,
    gap: 8,
  },
  inputLabel: {
    fontSize: 10,
    letterSpacing: "0.14em",
    textTransform: "uppercase" as const,
    color: "#00d4ff",
  },
  textInput: {
    background: "rgba(10, 22, 40, 0.7)",
    border: "1px solid rgba(0, 212, 255, 0.28)",
    borderRadius: 6,
    color: "#e6f1ff",
    fontFamily: "inherit",
    fontSize: 13,
    padding: "10px 14px",
    outline: "none",
    width: "100%",
    boxSizing: "border-box" as const,
  },
  inputHint: {
    fontSize: 11,
    color: "#5b6b82",
    lineHeight: 1.5,
  },
  code: {
    background: "rgba(0, 212, 255, 0.1)",
    color: "#00d4ff",
    padding: "1px 5px",
    borderRadius: 3,
    fontSize: 11,
  },

  // Privacy toggles
  privacyList: {
    display: "flex",
    flexDirection: "column" as const,
    gap: 2,
  },
  privacyRow: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 16,
    padding: "12px 14px",
    background: "rgba(10, 22, 40, 0.45)",
    borderRadius: 8,
    cursor: "pointer",
    userSelect: "none" as const,
  },
  privacyText: {
    display: "flex",
    flexDirection: "column" as const,
    gap: 3,
  },
  privacyLabel: {
    fontSize: 13,
    color: "#e6f1ff",
  },
  privacyHint: {
    fontSize: 10,
    color: "#5b6b82",
    letterSpacing: "0.05em",
  },

  // Toggle switch
  toggleTrack: {
    position: "relative" as const,
    width: 40,
    height: 22,
    borderRadius: 999,
    cursor: "pointer",
    flexShrink: 0,
    transition: "all 0.2s ease",
    border: "1px solid transparent",
  },
  toggleTrackOn: {
    background: "rgba(0, 212, 255, 0.22)",
    borderColor: "#00d4ff",
    boxShadow: "0 0 10px rgba(0, 212, 255, 0.25)",
  },
  toggleTrackOff: {
    background: "rgba(30, 40, 55, 0.8)",
    borderColor: "rgba(91, 107, 130, 0.4)",
  },
  toggleThumb: {
    position: "absolute" as const,
    top: 2,
    width: 16,
    height: 16,
    borderRadius: "50%",
    transition: "all 0.2s ease",
  },
  toggleThumbOn: {
    left: 20,
    background: "#00d4ff",
    boxShadow: "0 0 8px rgba(0, 212, 255, 0.6)",
  },
  toggleThumbOff: {
    left: 2,
    background: "#5b6b82",
  },

  // Footer
  footer: {
    display: "flex",
    justifyContent: "flex-end",
    paddingTop: 8,
    borderTop: "1px solid rgba(0, 212, 255, 0.1)",
  },

  // Buttons
  actionBtn: {
    fontFamily: "inherit",
    fontSize: 11,
    letterSpacing: "0.12em",
    textTransform: "uppercase" as const,
    padding: "9px 20px",
    borderRadius: 6,
    border: "1px solid rgba(138, 161, 189, 0.35)",
    background: "rgba(15, 22, 34, 0.8)",
    color: "#e6f1ff",
    cursor: "pointer",
    transition: "all 0.18s ease",
  },
  actionBtnPrimary: {
    borderColor: "rgba(0, 212, 255, 0.5)",
    color: "#00d4ff",
    background: "rgba(0, 212, 255, 0.08)",
  },
  actionBtnDisabled: {
    opacity: 0.38,
    cursor: "not-allowed",
  },

  // Step counter
  stepCounter: {
    marginTop: 16,
    textAlign: "center" as const,
    fontSize: 9,
    letterSpacing: "0.18em",
    textTransform: "uppercase" as const,
    color: "rgba(91, 107, 130, 0.55)",
  },
};
