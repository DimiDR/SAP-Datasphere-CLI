# SAP Datasphere – CLI login

Tenant: `https://adesso-sap-dna-dsp-demo.eu20.hcs.cloud.sap`

**CLI documentation (English, complete):** [`.cursor/skills/datasphere-cli/`](.cursor/skills/datasphere-cli/)  
Start at [`handbook-README.md`](.cursor/skills/datasphere-cli/handbook-README.md) or [`SKILL.md`](.cursor/skills/datasphere-cli/SKILL.md).

## Prerequisites

- Node.js 20–24, npm 9–11
- CLI: `npm install -g @sap/datasphere-cli`
- OAuth client in Datasphere (see below)
- Browser: chrome / edge / firefox / brave

## App Integration in Datasphere (OAuth Client)

Die CLI meldet sich per OAuth an. Dafür brauchst du einen **OAuth Client** im Tenant.

### 1. Client anlegen

1. Datasphere öffnen → **System** → **Administration** → **App Integration**
2. Unter **OAuth Clients** → **Add a New OAuth Client**
3. Folgende Werte setzen:

| Feld | Wert für CLI-Login |
|---|---|
| **Name** | z. B. `datasphere-cli` |
| **Purpose** | **Interactive Usage** |
| **Authorization Grant** | Authorization Code (wird bei Interactive Usage vorgegeben) |
| **Redirect URI** | `http://localhost:8080` |
| **Token Lifetime** / Refresh | nach Vorgabe / Default reicht fürs CLI |

> **Wichtig:** Für den normalen Browser-Login der CLI **nicht** „Technical User“ / `client_credentials` wählen. Das reicht nur für eingeschränkte Automatisierung und führt oft zu `401 invalid_client`.

Optional: Port der Redirect-URI ändern über die Umgebungsvariable `CLI_HTTP_PORT` (dann muss die gleiche URI im Client hinterlegt sein).

### 2. Werte aus App Integration übernehmen

Auf der App-Integration-Seite stehen die Tenant-weiten OAuth-URLs (nicht erst nach Client-Anlage):

| UI-Feld (App Integration) | Bedeutung | Beispielmuster |
|---|---|---|
| **Authorization URL** | OAuth Authorize-Endpoint | `https://<tenant>.authentication.<region>.hana.ondemand.com/oauth/authorize` |
| **Token URL** | OAuth Token-Endpoint | `https://<tenant>.authentication.<region>.hana.ondemand.com/oauth/token` |

Nach dem Speichern des Clients:

| Client-Feld | In `ds-options.json` |
|---|---|
| **OAuth Client ID** | `client-id` |
| **Secret** (einmalig anzeigen/kopieren) | `client-secret` |

Zusätzlich:

| Wert | In `ds-options.json` |
|---|---|
| Datasphere Tenant-URL | `host` → z. B. `https://adesso-sap-dna-dsp-demo.eu20.hcs.cloud.sap` |
| Flow | `authorization-flow` → immer `"authorization_code"` |
| Browser | `browser` → `chrome` / `edge` / `firefox` / `brave` |

### 3. Purpose im Überblick

| Purpose in Datasphere | Flow | Einsatz |
|---|---|---|
| **Interactive Usage** | `authorization_code` | Empfohlen für CLI (Browser-Login) |
| **Technical User** | `client_credentials` | Nur eingeschränkt (z. B. einzelne `marketplace` / `tasks` / Connection-APIs) |

### 4. Berechtigungen des Users

Der User, der sich im Browser anmeldet, braucht die passenden Datasphere-Rollen (z. B. **DW Administrator** / **DW Modeler** je nach Aktion) und Space-Zugriff (hier z. B. Space `DIMITRITEST`).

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
