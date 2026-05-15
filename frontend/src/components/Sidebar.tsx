import { OrchestratorState } from "../hooks/useOrchestrator";
import { DesktopContext } from "../hooks/useAwareness";
import { RuntimePanel } from "./RuntimePanel";
import { AgentDelegationFlow } from "./AgentDelegationFlow";
import {
  MessageSquare, LayoutDashboard, Briefcase, Bot, Zap,
  CheckSquare, FileText, FolderOpen, BookOpen, Users,
  Brain, Lightbulb, Mail,
  Wrench, ShieldCheck, Calculator,
  Monitor, Cpu, SlidersHorizontal, Server, Mic, Headphones,
  FlaskConical, Palette, Activity, ClipboardCheck,
  Stethoscope, Database, Package, ScrollText, Settings,
} from "lucide-react";
import type { LucideProps } from "lucide-react";

interface SidebarProps {
  activeItem: string;
  onSelect: (item: string) => void;
  orchState?: OrchestratorState;
  awareness?: DesktopContext | null;
  awarenessOnline?: boolean;
  memoryCount?: number;
  messageCount?: number;
}

type NavItem = { label: string; Icon: React.FC<LucideProps> };

const SECTIONS: { title: string; items: NavItem[] }[] = [
  {
    title: "KERN",
    items: [
      { label: "Dialog",          Icon: MessageSquare },
      { label: "Dashboard",       Icon: LayoutDashboard },
      { label: "Arbeitsmodus",    Icon: Briefcase },
      { label: "Work Agent",      Icon: Bot },
      { label: "Automationen",    Icon: Zap },
      { label: "Aufgaben",        Icon: CheckSquare },
      { label: "Notizen",         Icon: FileText },
      { label: "Dateien",         Icon: FolderOpen },
      { label: "Local Knowledge", Icon: BookOpen },
      { label: "Agenten",         Icon: Users },
      { label: "Arbeitswissen",   Icon: Brain },
      { label: "Wissen",          Icon: Lightbulb },
      { label: "Email",           Icon: Mail },
    ],
  },
  {
    title: "FACHBEREICH",
    items: [
      { label: "SAP Werkzeuge", Icon: Wrench },
      { label: "VDE Normen",    Icon: ShieldCheck },
      { label: "Rechner",       Icon: Calculator },
    ],
  },
  {
    title: "SYSTEM",
    items: [
      { label: "Windows",         Icon: Monitor },
      { label: "Tech Core",       Icon: Cpu },
      { label: "Deep Control",    Icon: SlidersHorizontal },
      { label: "System Center",   Icon: Server },
      { label: "Voice Core",      Icon: Mic },
      { label: "Voice Interface", Icon: Headphones },
      { label: "Voice Lab",       Icon: FlaskConical },
      { label: "UI Optionen",     Icon: Palette },
      { label: "Systemstatus",    Icon: Activity },
      { label: "Self Check",      Icon: ClipboardCheck },
      { label: "Diag Center",     Icon: Stethoscope },
      { label: "Agent Registry",  Icon: Database },
      { label: "Tool Registry",   Icon: Package },
      { label: "Audit Log",       Icon: ScrollText },
      { label: "Einstellungen",   Icon: Settings },
    ],
  },
];

export function Sidebar({
  activeItem, onSelect, orchState, awareness, awarenessOnline,
  memoryCount = 0, messageCount = 0,
}: SidebarProps) {
  return (
    <aside className="jv-sidebar">
      {SECTIONS.map((section) => (
        <div key={section.title}>
          <div className="jv-section">{section.title}</div>
          {section.items.map(({ label, Icon }) => (
            <div
              key={label}
              className={`jv-nav ${activeItem === label ? "active" : ""}`}
              onClick={() => onSelect(label)}
              role="button"
              tabIndex={0}
              aria-label={label}
              aria-current={activeItem === label ? "page" : undefined}
              onKeyDown={(e) => e.key === "Enter" && onSelect(label)}
            >
              <Icon
                size={14}
                strokeWidth={1.6}
                aria-hidden="true"
                style={{ flexShrink: 0, opacity: activeItem === label ? 1 : 0.6 }}
              />
              <span>{label}</span>
            </div>
          ))}
        </div>
      ))}

      <div style={{
        margin: "12px 10px", height: 1,
        background: "rgba(76,168,232,0.08)",
      }} />

      {orchState && <AgentDelegationFlow state={orchState} />}

      {orchState && (
        <RuntimePanel
          orchState={orchState}
          awareness={awareness ?? null}
          awarenessOnline={awarenessOnline ?? false}
          memoryCount={memoryCount}
          messageCount={messageCount}
        />
      )}
    </aside>
  );
}
