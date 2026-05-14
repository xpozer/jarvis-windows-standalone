import { useEffect, useState, useRef } from "react";

interface Skill {
  id: string;
  name: string;
  version: string;
  description: string;
  risk: string;
  has_manifest: boolean;
  has_skill_md: boolean;
}

export default function SkillMarketplace() {
  const [skills, setSkills] = useState<Skill[]>([]);
  const [loading, setLoading] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const load = async () => {
    const r = await fetch("/api/marketplace/skills");
    const data = await r.json();
    setSkills(data.skills ?? []);
  };

  useEffect(() => { load(); }, []);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setMsg(null);
    const form = new FormData();
    form.append("file", file);
    const r = await fetch("/api/marketplace/install/zip", { method: "POST", body: form });
    const data = await r.json();
    setMsg(r.ok ? `Installiert: ${data.name} v${data.version}` : data.detail);
    setLoading(false);
    if (r.ok) load();
  };

  const remove = async (id: string) => {
    if (!confirm(`Skill "${id}" deinstallieren?`)) return;
    const r = await fetch(`/api/marketplace/skills/${id}`, { method: "DELETE" });
    if (r.ok) { setMsg(`Entfernt: ${id}`); load(); }
  };

  const riskColor: Record<string, string> = { low: "#00ff88", medium: "#ffaa00", high: "#ff4444" };

  const s = {
    wrap: { color: "#e0e0e0", fontSize: 13 } as const,
    btn: { background: "#1a3a2a", border: "1px solid #00ff8833", color: "#00ff88", borderRadius: 4, padding: "6px 14px", cursor: "pointer", fontSize: 12 } as const,
    card: { background: "#12122a", border: "1px solid #1e1e3a", borderRadius: 6, padding: "10px 14px", marginBottom: 8, display: "flex", justifyContent: "space-between", alignItems: "center" } as const,
  };

  return (
    <div style={s.wrap}>
      <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 12 }}>
        <button style={s.btn} onClick={() => fileRef.current?.click()} disabled={loading}>
          {loading ? "Installiere..." : "ZIP installieren"}
        </button>
        <input ref={fileRef} type="file" accept=".zip" style={{ display: "none" }} onChange={handleUpload} />
      </div>
      {msg && <div style={{ marginBottom: 10, color: msg.startsWith("Entfernt") || msg.startsWith("Installiert") ? "#00ff88" : "#ff4444" }}>{msg}</div>}
      {skills.length === 0 && <div style={{ color: "#555" }}>Keine Skills installiert.</div>}
      {skills.map(skill => (
        <div key={skill.id} style={s.card}>
          <div>
            <span style={{ fontWeight: 600, marginRight: 8 }}>{skill.name}</span>
            <span style={{ color: "#555", fontSize: 11 }}>v{skill.version}</span>
            {skill.risk && (
              <span style={{ marginLeft: 8, fontSize: 10, color: riskColor[skill.risk] ?? "#888", border: `1px solid ${riskColor[skill.risk] ?? "#888"}`, borderRadius: 3, padding: "1px 5px" }}>
                {skill.risk}
              </span>
            )}
            {skill.description && <div style={{ color: "#888", marginTop: 3 }}>{skill.description}</div>}
          </div>
          <button onClick={() => remove(skill.id)} style={{ background: "none", border: "1px solid #ff444444", color: "#ff4444", borderRadius: 4, padding: "4px 10px", cursor: "pointer", fontSize: 11 }}>
            Entfernen
          </button>
        </div>
      ))}
    </div>
  );
}
