import { useEffect, useState } from "react";
import type { UseReplyTtsResult } from "../hooks/useReplyTts";
import type { WakeWordView } from "../hooks/useWakeWord";
import type { UseWakeWordEngineResult } from "../hooks/useWakeWordEngine";

interface VoicesPayload {
  available: boolean;
  default: string;
  voices: string[];
  load_error?: string | null;
}

interface EnginesPayload {
  edge: { available: boolean; needs_internet: boolean; default_voice: string };
  piper: {
    pip_installed: boolean;
    load_error?: string | null;
    default_voice: string;
    voice_files_present: boolean;
    runtime_dir: string;
    needs_internet: boolean;
  };
}

interface SettingsModalBodyProps {
  tts: UseReplyTtsResult;
  wakeWord: WakeWordView;
  wake?: UseWakeWordEngineResult;
}

// Rate slider goes from -50 to +50 (percent), Pitch from -50 to +50 (Hz)
function parseRatePercent(rate: string): number {
  const m = /([+-]?\d+)\s*%/.exec(rate);
  return m ? parseInt(m[1], 10) : 0;
}

function parsePitchHz(pitch: string): number {
  const m = /([+-]?\d+)\s*Hz/i.exec(pitch);
  return m ? parseInt(m[1], 10) : 0;
}

function formatRate(v: number): string {
  const sign = v >= 0 ? "+" : "";
  return `${sign}${v}%`;
}

function formatPitch(v: number): string {
  const sign = v >= 0 ? "+" : "";
  return `${sign}${v}Hz`;
}

const FRIENDLY_NAMES: Record<string, string> = {
  "de-DE-KatjaNeural": "Katja — warm, weiblich (Default)",
  "de-DE-ConradNeural": "Conrad — tief, männlich (JARVIS-Style)",
  "de-DE-AmalaNeural": "Amala — jünger, weiblich",
  "de-DE-BerndNeural": "Bernd — reif, männlich",
  "de-DE-ChristophNeural": "Christoph — warm, männlich",
  "de-DE-ElkeNeural": "Elke — reif, weiblich",
  "de-DE-FlorianMultilingualNeural": "Florian — multilingual, männlich",
  "de-DE-GiselaNeural": "Gisela — Kinderstimme, weiblich",
  "de-DE-KasperNeural": "Kasper — Kinderstimme, männlich",
  "de-DE-KillianNeural": "Killian — männlich",
  "de-DE-KlarissaNeural": "Klarissa — weiblich",
  "de-DE-KlausNeural": "Klaus — männlich",
  "de-DE-LouisaNeural": "Louisa — weiblich",
  "de-DE-MajaNeural": "Maja — weiblich",
  "de-DE-RalfNeural": "Ralf — reif, männlich",
  "de-DE-SeraphinaMultilingualNeural": "Seraphina — multilingual, weiblich",
  "de-DE-TanjaNeural": "Tanja — weiblich",
};

export function SettingsModalBody({ tts, wakeWord, wake }: SettingsModalBodyProps) {
  const [voices, setVoices] = useState<string[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [rateNum, setRateNum] = useState<number>(parseRatePercent(tts.rate));
  const [pitchNum, setPitchNum] = useState<number>(parsePitchHz(tts.pitch));
  const [engines, setEngines] = useState<EnginesPayload | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [downloadResult, setDownloadResult] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetch("/voice/tts/voices")
      .then((r) => r.json() as Promise<VoicesPayload>)
      .then((data) => {
        if (cancelled) return;
        setVoices(data.voices || []);
        if (!data.available) {
          setLoadError(data.load_error || "edge-tts nicht verfügbar — `pip install edge-tts` im Backend-venv");
        }
      })
      .catch((err) => {
        if (cancelled) return;
        setLoadError(`Stimm-Liste nicht ladbar: ${err instanceof Error ? err.message : String(err)}`);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    let cancelled = false;
    fetch("/voice/tts/engines")
      .then((r) => r.json() as Promise<EnginesPayload>)
      .then((data) => { if (!cancelled) setEngines(data); })
      .catch(() => { /* ignore */ });
    return () => { cancelled = true; };
  }, []);

  const handleDownloadPiper = async () => {
    setDownloading(true);
    setDownloadResult(null);
    try {
      const res = await fetch("/voice/piper/download", { method: "POST" });
      const data = await res.json();
      if (data.ok) {
        setDownloadResult("Modell heruntergeladen — du kannst Piper jetzt nutzen.");
        // refresh engines status
        fetch("/voice/tts/engines").then((r) => r.json()).then(setEngines).catch(() => {});
      } else {
        setDownloadResult(`Download fehlgeschlagen: ${data.detail?.error || data.error || "unbekannt"}`);
      }
    } catch (err) {
      setDownloadResult(`Fehler: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setDownloading(false);
    }
  };

  const handleRateChange = (next: number) => {
    setRateNum(next);
    tts.setRate(formatRate(next));
  };

  const handlePitchChange = (next: number) => {
    setPitchNum(next);
    tts.setPitch(formatPitch(next));
  };

  const handleVoiceChange = (next: string) => {
    tts.setVoice(next);
  };

  const handleTest = () => {
    void tts.testVoice();
  };

  const handleReset = () => {
    tts.setVoice("de-DE-KatjaNeural");
    handleRateChange(0);
    handlePitchChange(0);
  };

  return (
    <div className="iron-man-settings">
      <section className="iron-man-settings-section">
        <h3>Sprachausgabe</h3>

        <label className="iron-man-settings-row">
          <span className="iron-man-settings-label">Aktiv</span>
          <span className="iron-man-settings-control">
            <button
              type="button"
              className={`iron-man-toggle-btn ${tts.muted ? "off" : "on"}`}
              onClick={() => tts.toggle()}
              aria-pressed={!tts.muted}
            >
              {tts.muted ? "AUS" : "AN"}
            </button>
          </span>
        </label>

        <label className="iron-man-settings-row">
          <span className="iron-man-settings-label">Engine</span>
          <span className="iron-man-settings-control">
            <select
              value={tts.engine}
              onChange={(e) => tts.setEngine(e.target.value)}
              className="iron-man-select"
            >
              <option value="edge">
                Edge (Online, Neural) {engines?.edge?.available ? "✓" : "—"}
              </option>
              <option value="piper" disabled={!engines?.piper?.pip_installed}>
                Piper (Offline, lokal) {engines?.piper?.pip_installed
                  ? engines?.piper?.voice_files_present ? "✓" : "(Modell nötig)"
                  : "(nicht installiert)"}
              </option>
            </select>
          </span>
        </label>

        {tts.engine === "piper" && engines?.piper && !engines.piper.pip_installed && (
          <div className="iron-man-settings-error" style={{ marginBottom: 14 }}>
            Piper ist nicht installiert. Im Backend-venv ausführen:
            <pre style={{ margin: "6px 0 0", fontSize: 11, color: "#00d4ff" }}>pip install piper-tts</pre>
            {engines.piper.load_error && <div style={{ marginTop: 6, fontSize: 11, opacity: 0.8 }}>Letzter Fehler: {engines.piper.load_error}</div>}
          </div>
        )}

        {tts.engine === "piper" && engines?.piper?.pip_installed && !engines.piper.voice_files_present && (
          <div className="iron-man-settings-row" style={{ marginBottom: 14 }}>
            <span className="iron-man-settings-label">Modell</span>
            <span className="iron-man-settings-control">
              <button
                type="button"
                className="iron-man-action-btn primary"
                onClick={handleDownloadPiper}
                disabled={downloading}
              >
                {downloading ? "Lade…" : "Thorsten-Modell laden (~60 MB)"}
              </button>
            </span>
          </div>
        )}

        {downloadResult && (
          <div className="iron-man-settings-hint" style={{ marginBottom: 14, color: downloadResult.includes("fehl") ? "#ff7a8e" : "#00ff88" }}>
            {downloadResult}
          </div>
        )}

        <label className="iron-man-settings-row">
          <span className="iron-man-settings-label">Stimme</span>
          <span className="iron-man-settings-control">
            {loading ? (
              <span style={{ color: "#8aa1bd", fontSize: 12 }}>lade…</span>
            ) : (
              <select
                value={tts.voice}
                onChange={(e) => handleVoiceChange(e.target.value)}
                disabled={voices.length === 0}
                className="iron-man-select"
              >
                {voices.length === 0 ? (
                  <option value={tts.voice}>{tts.voice}</option>
                ) : (
                  voices.map((v) => (
                    <option key={v} value={v}>
                      {FRIENDLY_NAMES[v] || v}
                    </option>
                  ))
                )}
              </select>
            )}
          </span>
        </label>

        <label className="iron-man-settings-row">
          <span className="iron-man-settings-label">
            Tempo <code>{formatRate(rateNum)}</code>
          </span>
          <span className="iron-man-settings-control">
            <input
              type="range"
              min={-50}
              max={50}
              step={5}
              value={rateNum}
              onChange={(e) => handleRateChange(parseInt(e.target.value, 10))}
              className="iron-man-range"
            />
          </span>
        </label>

        <label className="iron-man-settings-row">
          <span className="iron-man-settings-label">
            Tonhöhe <code>{formatPitch(pitchNum)}</code>
          </span>
          <span className="iron-man-settings-control">
            <input
              type="range"
              min={-50}
              max={50}
              step={5}
              value={pitchNum}
              onChange={(e) => handlePitchChange(parseInt(e.target.value, 10))}
              className="iron-man-range"
            />
          </span>
        </label>

        <div className="iron-man-settings-actions">
          <button type="button" className="iron-man-action-btn primary" onClick={handleTest} disabled={tts.muted}>
            ▶ Stimme testen
          </button>
          <button type="button" className="iron-man-action-btn" onClick={handleReset}>
            Zurücksetzen
          </button>
        </div>

        {loadError && (
          <div className="iron-man-settings-error">{loadError}</div>
        )}
      </section>

      {wake && (
        <section className="iron-man-settings-section">
          <h3>Wake-Word</h3>

          {!wake.status.available && (
            <div className="iron-man-settings-error" style={{ marginBottom: 14 }}>
              Wake-Word-Engine nicht installiert. Im Backend-venv ausführen:
              <pre style={{ margin: "6px 0 0", fontSize: 11, color: "#00d4ff" }}>pip install openwakeword sounddevice</pre>
              {wake.status.load_error && (
                <div style={{ marginTop: 6, fontSize: 11, opacity: 0.8 }}>Fehler: {wake.status.load_error}</div>
              )}
            </div>
          )}

          {wake.status.available && (
            <>
              <label className="iron-man-settings-row">
                <span className="iron-man-settings-label">Aktiv</span>
                <span className="iron-man-settings-control">
                  <button
                    type="button"
                    className={`iron-man-toggle-btn ${wake.status.running ? "on" : "off"}`}
                    onClick={() => (wake.status.running ? wake.stop() : wake.start())}
                    aria-pressed={wake.status.running}
                  >
                    {wake.status.running ? "AN" : "AUS"}
                  </button>
                </span>
              </label>

              <label className="iron-man-settings-row">
                <span className="iron-man-settings-label">Modell</span>
                <span className="iron-man-settings-control" style={{ color: "#8aa1bd", fontSize: 12 }}>
                  {wake.status.model || "hey_jarvis_v0.1"}
                </span>
              </label>

              <label className="iron-man-settings-row">
                <span className="iron-man-settings-label">
                  Sensitivität <code>{wake.status.threshold ?? 0.5}</code>
                </span>
                <span className="iron-man-settings-control">
                  <input
                    type="range"
                    min={0.2}
                    max={0.9}
                    step={0.05}
                    value={wake.status.threshold ?? 0.5}
                    onChange={(e) => wake.start(parseFloat(e.target.value))}
                    className="iron-man-range"
                    disabled={!wake.status.running}
                  />
                </span>
              </label>

              {wake.lastTrigger && (
                <div className="iron-man-settings-hint" style={{ marginTop: 8 }}>
                  Letzter Trigger: Score {wake.lastTrigger.score?.toFixed(3) ?? "?"}
                </div>
              )}
            </>
          )}
        </section>
      )}

      <section className="iron-man-settings-section">
        <h3>Ambient Mode</h3>
        <label className="iron-man-settings-row">
          <span className="iron-man-settings-label">Ambient Listening</span>
          <span className="iron-man-settings-control">
            <button
              type="button"
              className={`iron-man-toggle-btn ${wakeWord.enabled ? "on" : "off"}`}
              onClick={() => wakeWord.setEnabled(!wakeWord.enabled)}
              aria-pressed={wakeWord.enabled}
            >
              {wakeWord.enabled ? "MIC LIVE" : "AUS"}
            </button>
            {wakeWord.enabled && (
              <button
                type="button"
                className="iron-man-action-btn danger"
                onClick={() => wakeWord.setEnabled(false)}
              >
                Kill-Switch
              </button>
            )}
          </span>
        </label>
        <p className="iron-man-settings-hint">
          {wakeWord.hint} Hotword: <code>{wakeWord.suggestedHotword}</code>.
        </p>
      </section>

      <section className="iron-man-settings-section">
        <h3>Allgemein</h3>
        <p className="iron-man-settings-hint">
          Weitere Einstellungen folgen. Klassisches Layout für Optionen-&-Updates ist über <code>?classic=1</code>{" "}
          weiterhin erreichbar.
        </p>
      </section>
    </div>
  );
}
