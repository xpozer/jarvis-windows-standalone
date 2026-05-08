import { useEffect, useState } from "react";
import type { UseReplyTtsResult } from "../hooks/useReplyTts";

interface VoicesPayload {
  available: boolean;
  default: string;
  voices: string[];
  load_error?: string | null;
}

interface SettingsModalBodyProps {
  tts: UseReplyTtsResult;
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

export function SettingsModalBody({ tts }: SettingsModalBodyProps) {
  const [voices, setVoices] = useState<string[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [rateNum, setRateNum] = useState<number>(parseRatePercent(tts.rate));
  const [pitchNum, setPitchNum] = useState<number>(parsePitchHz(tts.pitch));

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
