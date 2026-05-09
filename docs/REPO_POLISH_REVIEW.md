# Repository Polish Review

Stand: 2026-05-09

Diese Notiz bewertet die aktuelle Aussenwirkung des Repositories und sammelt konkrete Verbesserungen, die JARVIS als Produkt verstaendlicher machen.

## Kurzurteil

JARVIS hat eine starke fachliche Positionierung: Windows Standalone Operator fuer Elektro Arbeitsplanung in der Chemieindustrie. Die technische Breite ist hoch und der lokale Sicherheitsansatz ist klar erkennbar.

Die groesste Schwaeche liegt nicht im Konzept, sondern in der Vermittlung nach aussen. Neue Besucher sehen sehr viel Roadmap und Status, aber noch keinen sofort nachvollziehbaren Kernflow.

## Staerken

- klare Nische statt generischer AI Assistant
- Local first, Mic off by default und RiskLevel als erkennbare Sicherheitslinie
- Windows Installer und Batch Einstiegspunkte sind fuer echte Nutzer gedacht
- Operator Roadmap mit Memory, Tools, Approval, Runbooks und Open Loops ist fachlich passend
- README enthaelt bereits Badges, Dashboard Link, Quick Install und Architektur
- PROJECT_STATUS dokumentiert Projektfortschritt sehr genau

## Schwaechen

- README wirkt stellenweise eher wie internes Roadmap Dokument
- Produktversprechen kommt spaeter als die technische Breite
- Demo Flow fehlt als schnelle Orientierung
- PROJECT_STATUS ist sehr lang und fuer Aussenstehende schwer zu scannen
- GitHub Repo Metadaten sollten Beschreibung, Website und Topics bekommen
- viele erledigte Features sind sichtbar, aber nicht als Nutzerreise gebuendelt

## Empfohlene GitHub Beschreibung

```text
Local-first Windows operator for electrical work planning, diagnostics, memory, voice and approval-gated automation.
```

## Empfohlene Topics

```text
windows
local-first
ai-assistant
operator
fastapi
react
typescript
powershell
voice-assistant
workflow-automation
diagnostics
privacy
```

## README Struktur Vorschlag

Die README sollte zuerst den Nutzen erklaeren und technische Tiefe weiter unten sammeln.

Empfohlene Reihenfolge:

1. Hero, Badges, ein Satz Produktpositionierung
2. Was JARVIS ist
3. Was JARVIS heute kann
4. Demo Flow
5. Quick Install
6. Sicherheit und Datenschutz
7. Architektur kurz
8. Entwicklung
9. Roadmap und Projektstatus als Links

## Besserer Einstiegstext

```text
JARVIS ist ein lokaler Windows Operator fuer technische Arbeitsplanung. Das Projekt verbindet Chat, Memory, Diagnose, Tool Execution, Voice und Approval Gates zu einem Assistenten, der Arbeitsablaeufe vorbereiten kann, ohne private Daten ungefragt in externe Dienste zu senden.

Der Fokus liegt auf Elektro Arbeitsplanung in industriellen Umgebungen: Meldungen strukturieren, Normbezug herstellen, Kostenrahmen klaeren, offene Punkte verfolgen und technische Nachweise vorbereiten.
```

## Kern Demo Flow

Der wichtigste Demo Flow sollte sichtbar dokumentiert und spaeter im Produkt direkt ausloesbar sein:

```text
Eingabe:
Kunde meldet Steckdosenpruefung nach Umbau im Labor. Bitte Arbeitsplan, Normbezug, Aufwand, offene Fragen und LNW Hinweis vorbereiten.

JARVIS erzeugt:
- strukturierter Arbeitsplan
- VDE und DGUV Bezug
- Schaetzkosten Rahmen
- offene Rueckfragen
- Risiko Einschaetzung
- LNW Hinweis
- optionales Runbook oder Markdown Protokoll
```

## Naechste sinnvolle PRs

### PR 1: README Product Front Door

Ziel: Besucher verstehen in 30 Sekunden, was JARVIS ist.

Umfang:

- README Einstieg kuerzen
- Demo Flow einfuegen
- Roadmap Details weiter nach unten schieben
- Link auf `docs/AI_IMPROVEMENT_PROMPT.md`

### PR 2: Credential und Permission Vault

Ziel: Provider Keys, Tool Rechte und Workspace Zugriffe sichtbar kontrollieren.

Umfang:

- Backend Modell fuer Provider Permissions
- lokale Config Vorlage ohne echte Secrets
- UI Karte in Sicherheitszentrale
- Audit Eintraege fuer Aenderungen

### PR 3: Endnutzer Diagnose Texte

Ziel: Fehler sollen fuer normale Windows Nutzer verstaendlich sein.

Umfang:

- Health Check Antworten mit Ursache und naechstem Schritt
- Installer Readiness Ergebnis als klare Checkliste
- Diagnose Export fuer Support

### PR 4: Demo Runbook Technical Work Plan

Ziel: erster perfekter Operator Ablauf.

Umfang:

- Beispiel Runbook fuer technische Anfrage
- Normen und Kosten Platzhalter
- Open Loop Erstellung
- Markdown Report Export

## Entscheidung

Der naechste Qualitaetssprung kommt nicht durch noch mehr einzelne Features. Er kommt durch bessere Produktfuehrung:

- ein klarer Kernflow
- sichtbare Sicherheitskontrolle
- bessere README Aussenwirkung
- weniger Roadmap Rauschen im ersten Kontakt
- stabile Installations und Diagnosewege

Dieses Dokument dient als Startpunkt fuer die naechsten kleinen PRs.