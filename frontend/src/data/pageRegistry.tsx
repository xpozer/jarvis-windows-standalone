import type { ReactNode } from "react";
import { AgentRegistryPage } from "../components/AgentRegistryPage";
import { ToolRegistryPage } from "../components/ToolRegistryPage";
import { AuditLogPage } from "../components/AuditLogPage";
import { DiagCenterPage } from "../components/DiagCenterPage";
import { SAPPage } from "../components/SAPPage";
import { VDEPage } from "../components/VDEPage";
import { KnowledgePage } from "../components/KnowledgePage";
import { WorkAgentPage } from "../components/WorkAgentPage";
import { TodayPanel } from "../components/TodayPanel";

export interface PageEntry {
  id: string;
  title: string;
  render: () => ReactNode;
}

export const PAGE_REGISTRY: Record<string, PageEntry> = {
  Agentennetz: {
    id: "Agentennetz",
    title: "Agenten-Registry",
    render: () => <AgentRegistryPage />,
  },
  "Code-Werkzeuge": {
    id: "Code-Werkzeuge",
    title: "Werkzeug-Registry",
    render: () => <ToolRegistryPage />,
  },
  AuditLog: {
    id: "AuditLog",
    title: "Audit-Log",
    render: () => <AuditLogPage />,
  },
  Diagnose: {
    id: "Diagnose",
    title: "DiagCenter",
    render: () => <DiagCenterPage />,
  },
  "SAP Werkzeuge": {
    id: "SAP Werkzeuge",
    title: "SAP-Werkzeuge",
    render: () => <SAPPage />,
  },
  VDE: {
    id: "VDE",
    title: "VDE-Bausteine",
    render: () => <VDEPage />,
  },
  Wissensbasis: {
    id: "Wissensbasis",
    title: "Wissensbasis",
    render: () => <KnowledgePage />,
  },
  "Aufgaben & Automationen": {
    id: "Aufgaben & Automationen",
    title: "Work-Agent",
    render: () => <WorkAgentPage />,
  },
  heute: {
    id: "heute",
    title: "Heutiges Briefing",
    render: () => <TodayPanel />,
  },
};

export function lookupPage(target: string | undefined | null): PageEntry | null {
  if (!target) return null;
  return PAGE_REGISTRY[target] ?? null;
}
