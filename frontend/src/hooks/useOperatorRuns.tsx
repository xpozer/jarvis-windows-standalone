import type { useModalStack } from "./useModalStack";

export type TimelineEvent = {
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

type Modals = ReturnType<typeof useModalStack>;

export function useOperatorRuns(modals: Modals, workspaceId: string) {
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

  async function runTemplate(templateId: string) {
    try {
      const response = await fetch(`/operator/templates/${encodeURIComponent(templateId)}/run`, { method: "POST" });
      const data = await response.json();
      if (data.run_id) await openTimeline(String(data.run_id));
    } catch {
      // Fehler bleibt serverseitig im Status/Trace sichtbar.
    }
  }

  async function openTemplates() {
    try {
      const response = await fetch(`/operator/templates?workspace_id=${encodeURIComponent(workspaceId)}&limit=20`);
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

  return { openTimeline, openTemplates };
}
