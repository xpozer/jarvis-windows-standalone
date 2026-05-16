import { useState } from "react";
import { OrchestratorState } from "../hooks/useOrchestrator";
import { DesktopContext } from "../hooks/useAwareness";
import { RuntimePanel } from "./RuntimePanel";
import { AgentDelegationFlow } from "./AgentDelegationFlow";
import {
  MessageSquare, Sun, LayoutDashboard, Briefcase, Bot, Zap,
  CheckSquare, FileText, FolderOpen, BookOpen, Users,
  Brain, Lightbulb, Mail, Smartphone,
  Wrench, ShieldCheck, Calculator,
  Monitor, Cpu, SlidersHorizontal, Server, Mic, Headphones,
  FlaskConical, Palette, Activity, ClipboardCheck,
  Stethoscope, Database, Package, ScrollText, Settings, Shield, Puzzle, Lock,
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

const KERN_PRIMARY: NavItem[] = [
  { label: "Heute",           Icon: Sun },
  { label: "Dialog",          Icon: MessageSquare },
  { label: "Dashboard",       Icon: LayoutDashboard },
  { label: "Aufgaben",        Icon: CheckSquare },
  { label: "Notizen",         Icon: FileText },
  { label: "Email",           Icon: Mail },
  { label: "Dateien",         Icon: FolderOpen },
];

const KERN_SECONDARY: NavItem[] = [
  { label: "Arbeitsmodus",    Icon: Briefcase },
  { label: "Work Agent",      Icon: Bot },
  { label: "Automationen",    Icon: Zap },
  { label: "Wissen",          Icon: Lightbulb },
  { label: "Local Knowledge", Icon: BookOpen },
  { label: "Arbeitswissen",   Icon: Brain },
  { label: "Agenten",         Icon: Users },
  { label: "Mobile",          Icon: Smartphone },
];

const FACHBEREICH: NavItem[] = [
  { label: "SAP Werkzeuge",   Icon: Wrench },
  { label: "VDE Normen",      Icon: ShieldCheck },
  { label: "Rechner",         Icon: Calculator },
];

const SYSTEM_ITEMS: NavItem[] = [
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
  { label: "Skill Catalog",    Icon: Puzzle },
  { label: "Workspace Permissions", Icon: Lock },
  { label: "MCP Trust Center", Icon: Shield },
  { label: "Einstellungen",   Icon: Settings },
];

function NavItemButton({ label, Icon, active, onClick }: NavItem & { active: boolean; onClick: () => void }) {
  return (
    <button
      className={`jv-nav${active ? " active" : ""}`}
      onClick={onClick}
      aria-current={active ? "page" : undefined}
      title={label}
    >
      <Icon size={14} strokeWidth={1.6} aria-hidden="true" className="jv-nav-icon" />
      <span className="jv-nav-label">{label}</span>
    </button>
  );
}

interface SectionToggleProps {
  label: string;
  expanded: boolean;
  count: number;
  onClick: () => void;
}

function SectionToggle({ label, expanded, count, onClick }: SectionToggleProps) {
  return (
    <button
      className={`jv-section-toggle${expanded ? " expanded" : ""}`}
      onClick={onClick}
      aria-expanded={expanded}
    >
      <span className="jv-section-toggle-label">{label}</span>
      <span className="jv-section-badge" aria-label={`${count} Einträge`}>{count}</span>
      <span className="jv-section-chevron" aria-hidden="true">
        <svg viewBox="0 0 10 10" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
          {expanded
            ? <path d="M2 7l3-3 3 3"/>
            : <path d="M2 3l3 3 3-3"/>
          }
        </svg>
      </span>
    </button>
  );
}

export function Sidebar({
  activeItem, onSelect, orchState, awareness, awarenessOnline,
  memoryCount = 0, messageCount = 0,
}: SidebarProps) {
  const kernSecondaryLabels = KERN_SECONDARY.map((i) => i.label);
  const fachLabels = FACHBEREICH.map((i) => i.label);
  const systemLabels = SYSTEM_ITEMS.map((i) => i.label);

  const [kernExpanded, setKernExpanded] = useState(() => kernSecondaryLabels.includes(activeItem));
  const [fachExpanded, setFachExpanded] = useState(() => fachLabels.includes(activeItem));
  const [systemExpanded, setSystemExpanded] = useState(() => systemLabels.includes(activeItem));

  const showKernSecondary = kernExpanded || kernSecondaryLabels.includes(activeItem);
  const showFach = fachExpanded || fachLabels.includes(activeItem);
  const showSystem = systemExpanded || systemLabels.includes(activeItem);

  return (
    <aside className="jv-sidebar" role="navigation" aria-label="Hauptnavigation">
      <div className="jv-section">KERN</div>
      {KERN_PRIMARY.map(({ label, Icon }) => (
        <NavItemButton key={label} label={label} Icon={Icon} active={activeItem === label} onClick={() => onSelect(label)} />
      ))}

      <SectionToggle
        label="Mehr"
        expanded={showKernSecondary}
        count={KERN_SECONDARY.length}
        onClick={() => setKernExpanded((v) => !v)}
      />
      {showKernSecondary && KERN_SECONDARY.map(({ label, Icon }) => (
        <NavItemButton key={label} label={label} Icon={Icon} active={activeItem === label} onClick={() => onSelect(label)} />
      ))}

      <SectionToggle
        label="Fachbereich"
        expanded={showFach}
        count={FACHBEREICH.length}
        onClick={() => setFachExpanded((v) => !v)}
      />
      {showFach && FACHBEREICH.map(({ label, Icon }) => (
        <NavItemButton key={label} label={label} Icon={Icon} active={activeItem === label} onClick={() => onSelect(label)} />
      ))}

      <SectionToggle
        label="System"
        expanded={showSystem}
        count={SYSTEM_ITEMS.length}
        onClick={() => setSystemExpanded((v) => !v)}
      />
      {showSystem && SYSTEM_ITEMS.map(({ label, Icon }) => (
        <NavItemButton key={label} label={label} Icon={Icon} active={activeItem === label} onClick={() => onSelect(label)} />
      ))}

      <div className="jv-sidebar-sep" aria-hidden="true" />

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
