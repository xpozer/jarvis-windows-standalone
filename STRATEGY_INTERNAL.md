# STRATEGY_INTERNAL.md

# Internes Strategie Memo

Diese Datei ist als Ankerdokument gedacht. Sie kann spaeter gitignored oder in eine private Notiz verschoben werden.

## Wo wir stehen

JARVIS hat bereits eine starke technische Basis:

- lokaler Windows Fokus
- AgentRegistry
- ToolRegistry mit RiskLevels
- ConfirmationFlow
- AuditLog
- DiagCenter 2.0
- WindowsAllowlist
- Voice und Installer Grundlagen
- Industrie Workflows als glaubwuerdige Nische

Das Problem ist nicht der technische Anspruch. Das Problem ist die erste Wahrnehmung.

Wenn neue Leute das Projekt sehen und sofort SAP, VDE, DGUV oder Industriemeister lesen, denken viele: Das ist nicht fuer mich.

Wenn sie dagegen lesen: Diktieren, Dokumente verstehen, Recherche mit Quellen, sichere Aktionen, lokale Daten, dann verstehen sie den Nutzen sofort.

## Wo OpenJarvis steht

OpenJarvis hat mehr Community Reichweite und wirkt wie ein groesseres Oekosystem. Das sollten wir nicht frontal kopieren oder als Gegner behandeln.

OpenJarvis ist stark als Plattform und Forschungsumfeld. JARVIS kann staerker werden, wenn es fuer Windows Nutzer direkter, sicherer und praktischer wirkt.

## Warum wir keinen Code uebernehmen

Kein Code Copy.

Nicht aus OpenJarvis.
Nicht aus Hermes.
Nicht aus OpenClaw.
Nicht aus anderen Skill Packs.

Der saubere Weg ist Interface Kompatibilitaet:

- Manifest verstehen
- Rechte sauber mappen
- sicher ausfuehren
- auditieren
- eigene Runtime behalten

Damit bleibt das Projekt rechtlich sauber und technisch eigenstaendig.

## Neue Prioritaet

Platz 1 ist nicht IndustrialPlugin.
Platz 1 ist nicht SkillCompat.

Platz 1 ist B7 Everyday Operator.

Warum?

Weil die breite Masse keine Frameworks will. Sie will Dinge erledigen:

- Text diktieren
- Dokumente verstehen
- Dateien finden
- recherchieren
- E Mails und Nachrichten schreiben
- kleine Aufgaben planen
- keine Angst haben, dass der Agent Mist baut

## Top 3 Risiken

### 1. Setup bleibt zu technisch

Wenn Nutzer Python, Node, Ollama, Ports oder Terminal verstehen muessen, verlieren wir sie.

Gegenmittel:
One Click Setup, First Run Wizard, klare Diagnose.

### 2. Produkt bleibt zu nischig

Wenn README und Dashboard zu stark nach Elektro, SAP und VDE aussehen, bleiben normale Nutzer weg.

Gegenmittel:
Everyday Operator zuerst, Industrie als Plugin spaeter.

### 3. Vertrauen fehlt

Normale Nutzer wollen keinen Agenten, der einfach herumklickt oder Dateien veraendert.

Gegenmittel:
Read, Draft, Execute als einfache Sprache fuer RiskLevels. Approval Center sichtbar machen. AuditLog erklaeren.

## Top 3 Wins in 90 Tagen

### 1. Eine Demo, die jeder versteht

Hotkey druecken, sprechen, Text erscheint in Word, Browser oder Mail.

Das ist sofort greifbar.

### 2. Lokale Dokumente mit Quellen

PDF oder Ordner reinziehen, Frage stellen, Antwort mit Quelle bekommen.

Das ist fuer Schule, Arbeit, Verwaltung, private Dokumente und Selbstorganisation nuetzlich.

### 3. Sichere Aktionen als Unterschied

Viele Agenten wirken maechtig, aber riskant. JARVIS kann anders wirken:

Er bereitet vor.
Er fragt.
Er protokolliert.
Er bleibt lokal.

## Wo wir scheitern koennten

Wir scheitern, wenn wir zu frueh zu viele Module bauen und keinen perfekten Alltagspfad haben.

Wir scheitern, wenn der erste Nutzerkontakt weiterhin wie ein Entwicklerprojekt wirkt.

Wir scheitern, wenn Voice, Dokumente und Setup nicht stabil genug sind.

Wir scheitern, wenn wir in der README zu viel versprechen und der Download nicht liefert.

## No Gos

- kein Code Copy aus OpenJarvis oder anderen Projekten
- keine VDE Norminhalte im Repo
- keine Cloud Pflicht
- kein Always On Mikrofon als Default
- keine Aktionen ohne sichtbare Freigabe
- keine versteckte Telemetrie
- keine echten Kundendaten in Beispielen
- keine SAP Write Funktion als Standard
- keine grossen Architektur Rewrites ohne lauffaehigen Kernflow

## Klarer Fokus

Die naechste starke Version muss nicht alles koennen.

Sie muss nur diesen Flow richtig gut koennen:

1. Installieren.
2. First Run abschliessen.
3. Diktieren.
4. Dokument fragen.
5. Recherche mit Quellen.
6. Draft erstellen.
7. Aktion bewusst freigeben oder ablehnen.
8. Memory ansehen und loeschen.

Wenn das sitzt, hat JARVIS eine echte Chance, mehr als ein persoenliches Projekt zu werden.
