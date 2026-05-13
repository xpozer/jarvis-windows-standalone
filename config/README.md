# Config

The `config/` directory is for safe configuration examples and non-secret defaults.

It must not contain private runtime configuration, tokens, API keys, customer data or local machine-specific paths.

## Allowed

Safe examples:

```text
*.example.json
*.example.yml
*.template.json
README.md
```

Non-secret defaults:

```text
public feature flags
safe schema examples
local-only default policy examples
```

## Not allowed

Do not commit:

```text
.env
*.local.json
*.token
*.key
*.pem
*.pfx
customer data
private paths
real provider keys
real SAP or mail configuration
```

## Provider configuration

Provider keys should be supplied through environment variables or local ignored files.

Examples:

```text
OPENAI_API_KEY
ANTHROPIC_API_KEY
GROQ_API_KEY
GEMINI_API_KEY
OPENROUTER_API_KEY
JARVIS_PROVIDER
JARVIS_MODEL
```

## B7 Everyday Operator rule

Configuration should be understandable for non-developers wherever possible.

Prefer:

```text
Local model
Cloud model
Hybrid mode
```

Avoid exposing internal provider details in first-run UI unless the user opens advanced settings.