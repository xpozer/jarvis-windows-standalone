import { useEffect, useRef, useState } from "react";
import QRCode from "qrcode";

const API = "http://127.0.0.1:8000";

const S = {
  root: { background: "#0a1628", color: "#e6f1ff", fontFamily: "'Share Tech Mono', 'Courier New', monospace", padding: "20px 24px", display: "flex" as const, flexDirection: "column" as const, gap: 16, minHeight: 0 },
  title: { color: "#00d4ff", fontSize: 11, letterSpacing: "0.15em", textTransform: "uppercase" as const },
  hint: { color: "#8aa1bd", fontSize: 12, lineHeight: 1.55 },
  btn: { background: "#00d4ff22", border: "1px solid #00d4ff44", color: "#00d4ff", fontFamily: "inherit", fontSize: 11, letterSpacing: "0.12em", padding: "8px 16px", cursor: "pointer" },
  url: { background: "#0d1f35", border: "1px solid #00d4ff22", color: "#8aa1bd", fontFamily: "inherit", fontSize: 11, padding: "8px 12px", wordBreak: "break-all" as const },
  canvas: { border: "2px solid #00d4ff33", display: "block" as const },
  label: { color: "#00d4ff", fontSize: 10, letterSpacing: "0.15em", textTransform: "uppercase" as const, marginBottom: 4 },
};

export function MobilePairPanel() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [pairing, setPairing] = useState<{ pairing_url: string; token_id: string; local_ip: string; expires_at: string } | null>(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState("");

  async function generate() {
    setLoading(true);
    setError("");
    setPairing(null);
    try {
      const res = await fetch(`${API}/api/mobile/pair`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ label: "mobile-pair" }),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.detail || "Fehler");
      setPairing(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (!pairing || !canvasRef.current) return;
    QRCode.toCanvas(canvasRef.current, pairing.pairing_url, {
      width: 200,
      color: { dark: "#00d4ff", light: "#0a1628" },
    });
  }, [pairing]);

  async function copy() {
    if (!pairing) return;
    await navigator.clipboard.writeText(pairing.pairing_url);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  return (
    <div style={S.root}>
      <div>
        <div style={S.title}>Mobile Companion</div>
        <div style={{ ...S.hint, marginTop: 6 }}>
          Verbinde dein Smartphone mit JARVIS über dasselbe WLAN.
        </div>
      </div>

      <button style={S.btn} onClick={generate} disabled={loading}>
        {loading ? "GENERIERE..." : "QR-CODE GENERIEREN"}
      </button>

      {error && <div style={{ color: "#ff6b6b", fontSize: 12 }}>{error}</div>}

      {pairing && (
        <>
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 12 }}>
            <canvas ref={canvasRef} style={S.canvas} />
            <div style={S.hint}>
              Scanne mit dem Smartphone-Browser.
            </div>
          </div>

          <div>
            <div style={S.label}>Pairing URL</div>
            <div style={S.url}>{pairing.pairing_url}</div>
            <button style={{ ...S.btn, marginTop: 8 }} onClick={copy}>
              {copied ? "KOPIERT ✓" : "URL KOPIEREN"}
            </button>
          </div>

          <div>
            <div style={S.label}>Details</div>
            <div style={{ ...S.hint, display: "flex", flexDirection: "column", gap: 4 }}>
              <span>IP: {pairing.local_ip}</span>
              <span>Token-ID: {pairing.token_id}</span>
              <span>Läuft ab: {new Date(pairing.expires_at).toLocaleString("de-DE")}</span>
            </div>
          </div>

          <div style={{ ...S.hint, borderTop: "1px solid #00d4ff22", paddingTop: 12 }}>
            Nach dem Scan erhält das Gerät einen Bearer Token. Nutze ihn für{" "}
            <code style={{ color: "#00d4ff" }}>Authorization: Bearer &lt;token&gt;</code>{" "}
            gegen <code style={{ color: "#00d4ff" }}>/api/mobile/*</code>.
          </div>
        </>
      )}
    </div>
  );
}
