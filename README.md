# SAP Datasphere – CLI login

Tenant: `https://adesso-sap-dna-dsp-demo.eu20.hcs.cloud.sap`

**CLI documentation (English, complete):** [`.cursor/skills/datasphere-cli/`](.cursor/skills/datasphere-cli/)  
Start at [`handbook-README.md`](.cursor/skills/datasphere-cli/handbook-README.md) or [`SKILL.md`](.cursor/skills/datasphere-cli/SKILL.md).

## Prerequisites

- Node.js 20–24, npm 9–11
- CLI: `npm install -g @sap/datasphere-cli`
- OAuth client (Purpose **Interactive Usage**), redirect `http://localhost:8080`
- Browser: chrome / edge / firefox / brave

## Files in this project

| File | Purpose |
|---|---|
| `config.example.json` | Template for raw OAuth client data |
| `ds-options.example.json` | Template for CLI options file (kebab-case field names) |
| `config.json` / `ds-options.json` | Local credentials (**gitignored** — copy from examples) |
| `sample-table.json` | Example object payload |
| `.cursor/skills/datasphere-cli/` | Full English CLI handbook + Cursor skill |
| `tools/cli-help/` | Raw `--help` dumps + Appendix A generator |
| `sources/` | Original SAP PDF |

Copy the examples and fill in real values:

```
copy ds-options.example.json ds-options.json
copy config.example.json config.json
```

`ds-options.json` schema:

```json
{
  "client-id": "<client_id>",
  "client-secret": "<client_secret>",
  "authorization-url": "<auth_url>",
  "token-url": "<token_url>",
  "host": "<datasphere_url>",
  "browser": "chrome",
  "authorization-flow": "authorization_code"
}
```

**Important:** always set `authorization-flow` explicitly.

## Login

```
datasphere login --options-file "ds-options.json" --force
```

1. Browser opens Datasphere login.
2. Sign in → redirect to `http://localhost:8080`.
3. ~30 second time limit.
4. Success: exit 0; tokens under `%USERPROFILE%\.@sap\datasphere-cli\.cache\`.

## Verify

```
datasphere spaces list
datasphere config secrets show
```

Logout: `datasphere logout`

## Troubleshooting

| Problem | Fix |
|---|---|
| `401 invalid_client` with client_credentials | Interactive client → browser login / `authorization_code` |
| `400` with no browser | Set `authorization-flow` in the options file |
| Used `--secrets-file` instead of `--options-file` | Secrets only with existing tokens; first login needs options |
| No browser window | Try `--browser edge` / `firefox` |
| Debug | `$Env:LOG_LEVEL=6; datasphere login --options-file ds-options.json --force` |

Full guide: [chapter 12](.cursor/skills/datasphere-cli/chapters/12-troubleshooting-and-best-practices.md)
