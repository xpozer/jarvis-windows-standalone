# Real Assist Roadmap

Diese Roadmap beschreibt JARVIS als realen Assistenten fuer viele Menschen, nicht als job-spezifisches Tool.

## Leitlinien

- Local first: sensible Daten bleiben lokal.
- Kein Cloud Call fuer private Inhalte ohne bewusste Freigabe.
- Pro Block ein eigener Branch.
- Pro Aufgabe erst weiterarbeiten, wenn der vorherige Schritt wirklich erledigt ist.
- Kritische Aktionen bleiben bestaetigungspflichtig.
- Jedes Feature muss bestehen: Nutzt das vielen Menschen oder nur einem spezifischen Job?

## Status

| Prioritaet | Block | Thema | Status |
|---|---|---|---|
| 1 | 1 | Quick Capture | erledigt |
| 2 | 2 | Capture Action Pipeline | geplant |
| 3 | 3 | Proaktiver Push-Modus | geplant |
| 4 | 4 | Wachsendes User-Modell | geplant |
| 5 | 5 | Onboarding und Setup-Wizard | geplant |
| 6 | 6 | Messaging Gateway | geplant |
| 7 | 7 | Email-Triage und Inbox Intelligence | geplant |
| 8 | 8 | Meeting Intelligence | geplant |
| 9 | 9 | Pre Meeting Briefing und Post Meeting Capture | geplant |
| 10 | 10 | Honest Reflection und Anti Pattern Watch | geplant |
| Low | - | Anlagen Akte und Personen Akte | geparkt |
| Low | - | Energy Calendar und Cognitive Load Tracking | geparkt |

## 1. Quick Capture

Ziel: Gedanken, Aufgaben und kurze Fundstellen schnell lokal erfassen.

Privacy Regeln:

- Standardziel ist lokale Speicherung.
- Erfasste Inhalte werden nicht automatisch an LLMs oder Cloud APIs gesendet.
- Voice Input bleibt bewusst aktiviert und ist nicht dauerhaft offen.

Testplan:

- [x] Quick Capture startet ohne Backend Crash
- [x] Hotkey ist optional und abschaltbar
- [x] Eintrag wird lokal gespeichert
- [x] Klassifikation kann ohne Cloud Provider laufen
- [x] Voice Capture ist opt-in und nutzt nur den lokalen Whisper Pfad
- [x] Reklassifikation speichert Korrekturen lokal
- [x] Status-Feedback zeigt lokale Capture-Zahlen, Korrekturen und letzten Eintrag
- [x] Review Queue zeigt offene Captures und kann Eintraege lokal als gesichtet markieren
- [x] Sichtbares Mikrofon-UI-Feedback ist vor echter Mikrofonaufnahme vorhanden
- [x] Smoke Check dokumentiert lokale Pruefung und manuelle Windows-Hotkey-Schritte
- [x] Tests decken Speichern, Klassifizieren, App Workflow, Reklassifikation, Status-Feedback, Review Queue, Voice Feedback, Smoke Check und Voice Opt-in ab
- [x] Windows Hotkey Loopback Smoke fuer globalen Hotkey ist ausgefuehrt (`HOTKEY_LOOPBACK_OK`, 2026-05-13)

## 2. Capture Action Pipeline

Ziel: Captures nicht nur speichern, sondern automatisch klassifizieren, priorisieren und bis zur Erledigung verfolgen. Quick Capture ohne Follow-Through ist ein Notizblock, mit Pipeline ist es ein echter Assistent.

Verhalten:

- Capture wird automatisch klassifiziert: Aufgabe, Idee, Frage, Erinnerung
- Klassifizierte Eintraege fliessen in das Daily Briefing
- Offene Captures werden sichtbar verfolgt bis erledigt
- Taeglich eine One-Thing-Empfehlung: die eine naechste Aktion

Testplan:

- Capture wird korrekt klassifiziert
- Offene Aufgaben erscheinen im Daily Briefing
- One Thing wird taeglich generiert
- Erledigte Captures werden sauber abgeschlossen

## 3. Proaktiver Push-Modus

Ziel: JARVIS meldet sich aktiv, nicht nur wenn gefragt. Das ist der fundamentale Unterschied zwischen Chatbot und Assistent.

Verhalten:

- Trigger-System auf Basis von Zeit, Kalender-Events und offenem Capture-Status
- Nutzer konfiguriert welche Push-Typen aktiv sind
- Kein Notification-Overload: maximal sinnvolle Meldungen pro Tag
- Alle Trigger-Regeln bleiben lokal

Testplan:

- Proaktive Meldung erscheint zum richtigen Zeitpunkt
- Nutzer kann Push-Typen einzeln deaktivieren
- Keine Meldungen wenn Nutzer im Focus Mode ist

## 4. Wachsendes User-Modell

Ziel: JARVIS baut ueber Zeit ein Profil und wird dadurch automatisch nuetzlicher ohne manuelle Konfiguration.

Compounding-Effekt: Wer 3 Monate JARVIS nutzt, bekommt einen Assistenten der ihn wirklich kennt.

Verhalten:

- Energie-Muster werden aus tatsaechlichem Nutzungsverhalten abgeleitet
- Haeufige Capture-Typen beeinflussen Priorisierung
- Bevorzugte Arbeitszeiten fliessen in Empfehlungen ein
- Modell bleibt vollstaendig lokal

Testplan:

- User-Modell wird nach 7 Tagen sichtbar aktiv
- Empfehlungen aendern sich messbar nach 30 Tagen
- Nutzer kann Modell einsehen und zuruecksetzen

## 5. Onboarding und Setup-Wizard

Ziel: Neuer Nutzer startet JARVIS und ist in 5 Minuten beim ersten Aha-Moment.

Schritte:

1. Name und bevorzugte Sprache
2. Ersten Capture eintragen (direkte Erfolgserfahrung)
3. Optionale Kalender-Verbindung einrichten
4. Ersten Daily Briefing ansehen
5. Push-Modus konfigurieren

Testplan:

- Onboarding laeuft ohne Fehler durch
- Erster Capture ist innerhalb von 2 Minuten moeglich
- Setup erklaert Privacy-Modell klar
- Nutzer kann jeden Schritt ueberspringen

## 6. Messaging Gateway

Ziel: JARVIS ist ueber Telegram oder andere Messenger erreichbar. Always in pocket macht aus einem Desktop-Tool ein taegliches Ritual.

Verhalten:

- Telegram Bot als erster Kanal
- Kurze Captures per Nachricht moeglich
- JARVIS antwortet auf Fragen mit Kontext aus lokalem Wissen
- Gateway laeuft lokal, kein Cloud-Proxy

Testplan:

- Telegram Bot empfaengt Captures und speichert lokal
- Antworten kommen in unter 3 Sekunden
- Bot funktioniert auch wenn JARVIS-Frontend geschlossen ist

## 7. Email-Triage und Inbox Intelligence

Ziel: JARVIS liest Posteingang, clustert nach Dringlichkeit, fasst zusammen und schlaegt Antworten vor.

Privacy Regeln:

- Nur lokal eingerichtete Mail-Quellen
- Keine automatische Cloud-Synchronisation
- Zusammenfassungen bleiben lokal
- Opt-in pro Mail-Konto

Testplan:

- Triage clustert nach Dringlichkeit korrekt
- Fehlende Mail-Quelle fuehrt zu klarer Meldung
- Antwort-Vorschlaege koennen abgelehnt werden

## 8. Meeting Intelligence

Ziel: JARVIS erkennt Meetings automatisch, erstellt Pre-Briefing und danach Auto-Summary mit Action Items.

Verhalten:

- Automatische Meeting-Erkennung via Kalender
- Pre-Briefing 15 Minuten vor Beginn
- Post-Meeting: Summary und Action Items lokal gespeichert
- Optionale lokale Transkription

Testplan:

- Meeting wird aus Kalender korrekt erkannt
- Pre-Briefing erscheint 15 Minuten vor Beginn
- Action Items werden in Capture Pipeline uebergeben
- Keine Aufnahme ohne explizite Aktivierung

## 9. Pre Meeting Briefing und Post Meeting Capture (Legacy)

Ziel: Manuelle Version fuer Nutzer ohne automatische Kalender-Integration.

Status: Wird durch Block 8 Meeting Intelligence ersetzt sobald dieser fertig ist.

## 10. Honest Reflection und Anti Pattern Watch

Ziel: JARVIS weist auf wiederkehrende Muster hin, ohne belehrend oder ueberwachend zu werden.

Privacy Regeln:

- Reflexion ist opt-in.
- Keine permanente Auswertung ohne sichtbaren Modus.
- Journal bleibt lokal.

Testplan:

- Reflexion kann deaktiviert werden
- Musterhinweise nennen ihre Grundlage
- Journal speichert lokal

## Geparkt / Low Priority

- Anlagen Akte und Personen Akte: Wiederaufnahme moeglich wenn allgemein formuliert
- Energy Calendar mit medizinischen Metriken: Komplex, wenig Differenzierung
- B8 IndustrialPlugin komplett (VDE, SAP, Leistungsnachweis, Cable Calc, IM Quizmaster): Low Low Low

## Wiederaufnahme

Neue Arbeit beginnt mit einem konkreten Branch:

- feature/capture-pipeline
- feature/push-mode
- feature/user-model
- feature/onboarding
- feature/telegram-gateway
- feature/email-triage
- feature/meeting-intelligence
