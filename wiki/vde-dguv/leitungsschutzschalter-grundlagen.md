# Leitungsschutzschalter Grundlagen

[[vde-dguv]] [[din-vde-0641]] [[kurzschlussschutz]] [[selektivitaet]]

## Funktion und Auslösemechanismen

Leitungsschutzschalter (LSS) schützen Stromkreise vor Überlastung und Kurzschluss durch zwei physikalische Mechanismen:

- **Thermischer Auslöser** (Bimetallstreifen): Reagiert verzögert auf Überlaststrom — Schutz bei dauerhaft erhöhtem Strom
- **Elektromagnetischer Auslöser** (Magnetspule): Reagiert unverzögert auf Kurzschlussstrom — Schutz bei schlagartigem Stromanstieg

Normgrundlage: DIN VDE 0641 / IEC 60898

## Charakteristiken (Auslöseklassen)

| Charakteristik | Auslösebereich | Typische Anwendung |
|---|---|---|
| B | 3–5× In | Ohmsche Lasten, Leitungsschutz Wohnbau |
| C | 5–10× In | Induktive Lasten, Motoren |
| D | 10–20× In | Schwerer Anlauf, Transformatoren |

Nennstromstärken normiert: 6A · 10A · 16A · 20A · 25A · 32A · 40A · 50A · 63A · 80A · 100A · 125A

## Selektivität

Selektivität gewährleistet, dass beim Fehler nur der dem Fehlerort nächste Schutzschalter auslöst.

**Mindestanforderung:** Stromverhältnis vorgelagerter zu nachgelagertem LSS ≥ 1,6

Ohne Selektivität löst ggf. der übergeordnete Verteiler aus → gesamter Bereich stromlos.

## Installationsnormen

- **VDE 0100-430**: Schutz gegen Überstrom (Überlaststrom + Kurzschlussstrom)
- **VDE 0100-710**: Medizinische Bereiche (erhöhte Anforderungen)
- **Abschaltvermögen**: Muss größer als maximaler Kurzschlussstrom am Einbauort sein (6kA / 10kA / 15kA)

## Verwandte Themen

[[fehlerstromschutzschalter]] [[sicherungslasttrennschalter]] [[leitungsberechnung]]
