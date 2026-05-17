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
import { TerminePage } from "../components/TerminePage";
import { RechnerPage } from "../components/RechnerPage";
import { EmailPage } from "../components/EmailPage";
import { EinstellungenPage } from "../components/EinstellungenPage";
import { useSettings } from "../hooks/useSettings";
import { AufgabenPage } from "../components/AufgabenPage";
import { GedaechtnisPage } from "../components/GedaechtnisPage";
import { AgentSystemPage } from "../components/AgentSystemPage";
import { NotizenPage } from "../components/NotizenPage";
import { WindowsPage } from "../components/WindowsPage";
import { SystemPage } from "../components/SystemPage";
import { WorkModePage } from "../components/WorkModePage";
import { FilesPage } from "../components/FilesPage";
import { WorkMemoryPage } from "../components/WorkMemoryPage";
import { SelfCheckPage } from "../components/SelfCheckPage";
import { TechCorePage } from "../components/TechCorePage";
import { AutomationPage } from "../components/AutomationPage";
import { VoiceCorePage } from "../components/VoiceCorePage";
import { VoiceInterfacePage } from "../components/VoiceInterfacePage";
import { MobilePairPanel } from "../components/MobilePairPanel";
import { SystemCenterPage } from "../components/SystemCenterPage";
import { DeepControlPage } from "../components/DeepControlPage";
import { McpTrustCenterPage } from "../components/McpTrustCenterPage";
import { SkillCompatPage } from "../components/SkillCompatPage";
import { WorkspacePermissionsPanel } from "../components/WorkspacePermissionsPanel";
import { useMemory } from "../hooks/useMemory";

export interface PageEntry {
  id: string;
  title: string;
  render: () => ReactNode;
}

function SettingsRegistryPage() {
  const { settings, update, reset } = useSettings();
  return <EinstellungenPage settings={settings} onUpdate={update} onReset={reset} />;
}

function MemoryRegistryPage() {
  const { settings } = useSettings();
  const memory = useMemory(settings.apiUrl, settings.model);
  return <GedaechtnisPage facts={memory.facts} onAdd={memory.addFact} onRemove={memory.removeFact} onClear={memory.clearFacts} />;
}

export const PAGE_REGISTRY: Record<string, PageEntry> = {
  Termine: {
    id: "Termine",
    title: "Termine",
    render: () => <TerminePage />,
  },
  Rechner: {
    id: "Rechner",
    title: "Rechner",
    render: () => <RechnerPage />,
  },
  Email: {
    id: "Email",
    title: "Email",
    render: () => <EmailPage />,
  },
  "Optionen / Updates": {
    id: "Optionen / Updates",
    title: "Optionen / Updates",
    render: () => <SettingsRegistryPage />,
  },
  Aufgaben: { id: "Aufgaben", title: "Aufgaben", render: () => <AufgabenPage /> },
  Wissen: { id: "Wissen", title: "Langzeitgedächtnis", render: () => <MemoryRegistryPage /> },
  Agenten: { id: "Agenten", title: "Agentensystem", render: () => <AgentSystemPage /> },
  Notizen: { id: "Notizen", title: "Notizen", render: () => <NotizenPage /> },
  Windows: { id: "Windows", title: "Windows", render: () => <WindowsPage /> },
  Systemstatus: { id: "Systemstatus", title: "Systemstatus", render: () => <SystemPage /> },
  Arbeitsmodus: { id: "Arbeitsmodus", title: "Arbeitsmodus", render: () => <WorkModePage /> },
  Dateien: { id: "Dateien", title: "Dateien", render: () => <FilesPage /> },
  Arbeitswissen: { id: "Arbeitswissen", title: "Arbeitswissen", render: () => <WorkMemoryPage /> },
  "Self Check": { id: "Self Check", title: "Self Check", render: () => <SelfCheckPage /> },
  "Tech Core": { id: "Tech Core", title: "Tech Core", render: () => <TechCorePage /> },
  Automationen: { id: "Automationen", title: "Automationen", render: () => <AutomationPage /> },
  "Voice Core": { id: "Voice Core", title: "Voice Core", render: () => <VoiceCorePage /> },
  "Voice Interface": { id: "Voice Interface", title: "Voice Interface", render: () => <VoiceInterfacePage /> },
  Mobile: { id: "Mobile", title: "Mobile", render: () => <MobilePairPanel /> },
  "System Center": { id: "System Center", title: "System Center", render: () => <SystemCenterPage /> },
  "Deep Control": { id: "Deep Control", title: "Deep Control", render: () => <DeepControlPage /> },
  "MCP Trust Center": { id: "MCP Trust Center", title: "MCP Trust Center", render: () => <McpTrustCenterPage /> },
  "Skill Catalog": { id: "Skill Catalog", title: "Skill Catalog", render: () => <SkillCompatPage /> },
  "Workspace Permissions": { id: "Workspace Permissions", title: "Workspace Permissions", render: () => <WorkspacePermissionsPanel /> },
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

export const PAGE_GROUPS: Array<{ label: string; ids: string[] }> = [
  { label: "Core", ids: ["heute", "Aufgaben", "Notizen", "Email", "Termine", "Rechner"] },
  { label: "Gedächtnis", ids: ["Wissen", "Arbeitswissen", "Wissensbasis", "Dateien"] },
  { label: "Agenten", ids: ["Agenten", "Agentennetz", "Aufgaben & Automationen", "Automationen", "Arbeitsmodus"] },
  { label: "System", ids: ["Systemstatus", "System Center", "Tech Core", "Self Check", "Diagnose", "AuditLog", "Code-Werkzeuge", "Windows"] },
  { label: "Einstellungen", ids: ["Optionen / Updates", "Voice Core", "Voice Interface", "Deep Control", "MCP Trust Center", "Skill Catalog", "Workspace Permissions", "Mobile"] },
  { label: "Fachmodule", ids: ["SAP Werkzeuge", "VDE"] },
];
