# Credential & Permission Vault

Der Credential & Permission Vault macht Provider Status, Tool Rechte und Workspace Zugriff sichtbar, ohne Secret Werte im Repository oder in API Antworten offenzulegen.

## Ziel

JARVIS soll lokale und externe Provider kontrolliert nutzen koennen. Der Vault beantwortet drei Fragen:

1. Welche Provider sind verfuegbar?
2. Welche Tools duerfen in welchem Risiko Modus laufen?
3. Welche Workspaces duerfen welche Provider und Tool Kategorien nutzen?

## Sicherheitsprinzipien

- Secret Werte werden nicht im Vault gespeichert.
- API Antworten geben keine API Keys aus.
- Externe Provider gelten nicht als local first.
- Schreibende und steuernde Tools bleiben approval-gated.
- Workspace Zugriff wird als eigene Policy sichtbar.

## Lokale Datei

Beim ersten Zugriff legt der Backend Service eine lokale Datei an:

```text
data/credential_vault.json
```

Diese Datei enthaelt nur Metadaten und Policies, keine echten Secrets.

## Endpoints

```text
GET   /credential-vault/status
GET   /credential-vault
GET   /credential-vault/providers
GET   /credential-vault/tools
GET   /credential-vault/workspaces
GET   /credential-vault/environment
PATCH /credential-vault/tools/{tool_id}
```

## Provider Status

Provider werden aus der bestehenden Backend Konfiguration gelesen. Der Vault zeigt nur, ob der jeweilige API Key gesetzt ist.

Unterstuetzte Umgebungsvariablen:

```text
ANTHROPIC_API_KEY
OPENAI_API_KEY
GROQ_API_KEY
GEMINI_API_KEY
OPENROUTER_API_KEY
JARVIS_PROVIDER
JARVIS_MODEL
```

Ollama gilt als lokaler Standard Provider und benoetigt keinen API Key.

## Tool Policies

Der MVP enthaelt sichtbare Policies fuer die wichtigsten Operator Tools:

```text
filesystem.read_text      low    ohne Approval
filesystem.write_text     high   mit Approval
email.create_draft        high   mit Approval
calendar.create_draft     high   mit Approval
desktop.click             high   mit Approval
desktop.type_text         high   mit Approval
```

## Tool Policy aendern

Beispiel:

```powershell
Invoke-RestMethod `
  -Method Patch `
  -Uri http://127.0.0.1:8000/credential-vault/tools/filesystem.write_text `
  -ContentType "application/json" `
  -Body '{"enabled":true,"requires_approval":true,"risk_level":"high"}'
```

## Status pruefen

```powershell
Invoke-RestMethod http://127.0.0.1:8000/credential-vault/status
```

## Naechste Ausbaustufe

- UI Karte in der Sicherheitszentrale
- Audit Eintraege bei Policy Aenderungen
- Workspace spezifische Provider Freigabe im Chat Kontext
- Tool Engine Enforcement gegen Vault Policies
- Import und Export fuer lokale Policy Backups
