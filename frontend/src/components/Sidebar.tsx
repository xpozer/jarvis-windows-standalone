import { useState } from "react";
import { OrchestratorState } from "../hooks/useOrchestrator";
import { DesktopContext } from "../hooks/useAwareness";
import { RuntimePanel } from "./RuntimePanel";
import { AgentDelegationFlow } from "./AgentDelegationFlow";

interface SidebarProps {
  activeItem: string;
  onSelect: (item: string) => void;
  orchState?: OrchestratorState;
  awareness?: DesktopContext | null;
  awarenessOnline?: boolean;
  memoryCount?: number;
  messageCount?: number;
}

const NAV_ICONS: Record<string, React.ReactNode> = {
  Dialog: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14 2H2a1 1 0 00-1 1v8a1 1 0 001 1h3l3 2 3-2h3a1 1 0 001-1V3a1 1 0 00-1-1z"/>
    </svg>
  ),
  Dashboard: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <rect x="1" y="1" width="6" height="6" rx="1"/>
      <rect x="9" y="1" width="6" height="6" rx="1"/>
      <rect x="1" y="9" width="6" height="6" rx="1"/>
      <rect x="9" y="9" width="6" height="6" rx="1"/>
    </svg>
  ),
  Aufgaben: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <path d="M2 4h12M2 8h8M2 12h10"/>
    </svg>
  ),
  Notizen: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <rect x="2" y="1" width="12" height="14" rx="1"/>
      <path d="M5 5h6M5 8h6M5 11h3"/>
    </svg>
  ),
  Email: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <rect x="1" y="3" width="14" height="10" rx="1"/>
      <path d="M1 4l7 5 7-5"/>
    </svg>
  ),
  Dateien: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M9 1H3a1 1 0 00-1 1v12a1 1 0 001 1h10a1 1 0 001-1V6L9 1z"/>
      <path d="M9 1v5h5"/>
    </svg>
  ),
  Arbeitsmodus: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <circle cx="8" cy="8" r="6"/>
      <path d="M8 5v3l2 2"/>
    </svg>
  ),
  "Work Agent": (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <circle cx="8" cy="5" r="3"/>
      <path d="M2 14c0-3.3 2.7-6 6-6s6 2.7 6 6"/>
    </svg>
  ),
  Automationen: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M13 2L8 8l5 6M3 2l5 6-5 6"/>
    </svg>
  ),
  Wissen: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <path d="M8 1C4.7 1 2 3.7 2 7c0 2.2 1.2 4.1 3 5.2V14h6v-1.8C12.8 11.1 14 9.2 14 7c0-3.3-2.7-6-6-6z"/>
      <path d="M6 14h4"/>
    </svg>
  ),
  "Local Knowledge": (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <ellipse cx="8" cy="4" rx="6" ry="2"/>
      <path d="M2 4v4c0 1.1 2.7 2 6 2s6-.9 6-2V4"/>
      <path d="M2 8v4c0 1.1 2.7 2 6 2s6-.9 6-2V8"/>
    </svg>
  ),
  Arbeitswissen: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M2 12L8 2l6 10H2z"/>
      <path d="M8 7v2.5"/>
      <circle cx="8" cy="11" r="0.5" fill="currentColor"/>
    </svg>
  ),
  Agenten: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="1" width="10" height="9" rx="2"/>
      <path d="M6 6h4M8 4v4"/>
      <path d="M5 10v4M8 10v4M11 10v4"/>
    </svg>
  ),
  "SAP Werkzeuge": (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <rect x="1" y="3" width="14" height="10" rx="1"/>
      <path d="M4 7h3M9 7h3M4 10h8"/>
    </svg>
  ),
  "VDE Normen": (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M8 1L1.5 14h13L8 1z"/>
      <path d="M8 6v4"/>
      <circle cx="8" cy="11.5" r="0.5" fill="currentColor"/>
    </svg>
  ),
  Rechner: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <rect x="2" y="1" width="12" height="14" rx="1"/>
      <rect x="4" y="3.5" width="8" height="3" rx="0.5"/>
      <circle cx="5" cy="10" r="0.6" fill="currentColor"/>
      <circle cx="8" cy="10" r="0.6" fill="currentColor"/>
      <circle cx="11" cy="10" r="0.6" fill="currentColor"/>
      <circle cx="5" cy="13" r="0.6" fill="currentColor"/>
      <circle cx="8" cy="13" r="0.6" fill="currentColor"/>
      <circle cx="11" cy="13" r="0.6" fill="currentColor"/>
    </svg>
  ),
  Einstellungen: (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <circle cx="8" cy="8" r="2.5"/>
      <path d="M8 1.5v2M8 12.5v2M1.5 8h2M12.5 8h2M3.6 3.6l1.4 1.4M11 11l1.4 1.4M12.4 3.6L11 5M5 11l-1.4 1.4"/>
    </svg>
  ),
  "Tech Core": (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
      <circle cx="8" cy="8" r="2"/>
      <path d="M8 1v3M8 12v3M1 8h3M12 8h3M3.2 3.2l2.1 2.1M10.7 10.7l2.1 2.1M12.8 3.2l-2.1 2.1M5.3 10.7l-2.1 2.1"/>
    </svg>
  ),
};

const KERN_PRIMARY = ["Dialog", "Dashboard", "Aufgaben", "Notizen", "Email", "Dateien"];
const KERN_SECONDARY = ["Arbeitsmodus", "Work Agent", "Automationen", "Wissen", "Local Knowledge", "Arbeitswissen", "Agenten"];
const FACHBEREICH = ["SAP Werkzeuge", "VDE Normen", "Rechner"];
const SYSTEM_ITEMS = [
  "Windows", "Tech Core", "Deep Control", "System Center", "Voice Core",
  "Voice Interface", "Voice Lab", "UI Optionen", "Systemstatus", "Self Check",
  "Diag Center", "Agent Registry", "Tool Registry", "Audit Log", "Einstellungen",
];

interface NavItemProps {
  label: string;
  active: boolean;
  onClick: () => void;
}

function NavItem({ label, active, onClick }: NavItemProps) {
  const icon = NAV_ICONS[label];
  return (
    <button
      className={`jv-nav${active ? " active" : ""}`}
      onClick={onClick}
      aria-current={active ? "true" : undefined}
      title={label}
    >
      {icon && <span className="jv-nav-icon" aria-hidden="true">{icon}</span>}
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
  const [kernExpanded, setKernExpanded] = useState(() => KERN_SECONDARY.includes(activeItem));
  const [fachExpanded, setFachExpanded] = useState(() => FACHBEREICH.includes(activeItem));
  const [systemExpanded, setSystemExpanded] = useState(() => SYSTEM_ITEMS.includes(activeItem));

  const showKernSecondary = kernExpanded || KERN_SECONDARY.includes(activeItem);
  const showFach = fachExpanded || FACHBEREICH.includes(activeItem);
  const showSystem = systemExpanded || SYSTEM_ITEMS.includes(activeItem);

  return (
    <aside className="jv-sidebar" role="navigation" aria-label="Hauptnavigation">
      {/* KERN — always visible primary items */}
      <div className="jv-section">KERN</div>
      {KERN_PRIMARY.map((item) => (
        <NavItem key={item} label={item} active={activeItem === item} onClick={() => onSelect(item)} />
      ))}

      {/* KERN secondary — collapsible */}
      <SectionToggle
        label="Mehr"
        expanded={showKernSecondary}
        count={KERN_SECONDARY.length}
        onClick={() => setKernExpanded(v => !v)}
      />
      {showKernSecondary && KERN_SECONDARY.map((item) => (
        <NavItem key={item} label={item} active={activeItem === item} onClick={() => onSelect(item)} />
      ))}

      {/* FACHBEREICH — collapsible */}
      <SectionToggle
        label="Fachbereich"
        expanded={showFach}
        count={FACHBEREICH.length}
        onClick={() => setFachExpanded(v => !v)}
      />
      {showFach && FACHBEREICH.map((item) => (
        <NavItem key={item} label={item} active={activeItem === item} onClick={() => onSelect(item)} />
      ))}

      {/* SYSTEM — collapsible */}
      <SectionToggle
        label="System"
        expanded={showSystem}
        count={SYSTEM_ITEMS.length}
        onClick={() => setSystemExpanded(v => !v)}
      />
      {showSystem && SYSTEM_ITEMS.map((item) => (
        <NavItem key={item} label={item} active={activeItem === item} onClick={() => onSelect(item)} />
      ))}

      {/* Separator */}
      <div className="jv-sidebar-sep" aria-hidden="true" />

      {/* Agent Delegation Flow */}
      {orchState && <AgentDelegationFlow state={orchState} />}

      {/* Runtime Status Panel */}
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
