# SAP Datasphere CLI – Project & Cursor Skill

This repository equips Cursor (and you) to operate **SAP Datasphere** through the official CLI (`@sap/datasphere-cli` / `datasphere`), without guessing commands or CSN shapes from memory.

## What the skill does

The Cursor skill at [`.cursor/skills/datasphere-cli/`](.cursor/skills/datasphere-cli/) is a full English handbook plus routing rules for the agent. When you ask for Datasphere work, the skill:

- Guides **OAuth login** and local CLI setup (`ds-options.json`, secrets, host)
- Creates and manages **spaces**, users, roles, DB users, and workload settings
- Builds and deploys **modeling objects** from CSN/JSON: local tables, views (relational / fact / dimension / cube), analytic models, flows, task chains, and more
- Handles **connections**, certificates, and UCL configuration
- Runs **tasks** (e.g. replication), checks **job-status**, and works with **marketplace** / **catalog**
- Points the agent at the right chapter, appendix, or copy-ready example so payloads match CLI **2026.14.0**

Entry points:

| Doc | Path |
|---|---|
| Skill entry | [`SKILL.md`](.cursor/skills/datasphere-cli/SKILL.md) |
| Handbook index | [`handbook-README.md`](.cursor/skills/datasphere-cli/handbook-README.md) |
| Workflows | [`workflows.md`](.cursor/skills/datasphere-cli/workflows.md) |
| CSN examples | [`.cursor/skills/datasphere-cli/examples/`](.cursor/skills/datasphere-cli/examples/) |

This README covers **project setup and authentication** so the skill can talk to your tenant.

## Relationship to the MCP server

The CLI and the `sap-datasphere-mcp` server are complementary halves, not
alternatives. They talk to **different API families**, and nearly every
difference follows from that:

| | Reaches | Therefore owns |
|---|---|---|
| **CLI** (this repo) | Design-time / repository + admin APIs | Creating and changing objects, tenant administration |
| **MCP server** | Consumption + Catalog APIs | Reading data and metadata, catalog search, profiling |

### What each side does

| Function | CLI | MCP |
|---|---|---|
| Create/change/delete modeling objects (18 types) | **yes** | local tables only (`create_table`) |
| Spaces, users, global & scoped roles, workload, certificates | **yes** | read-only or not at all |
| Connections: create/change | **yes** | read-only (`list_connections`, `test_connection`) |
| Read an object **definition** (CSN) | `objects <type> read` | — |
| List objects that are deployed but **not** consumption-exposed | `objects <type> list` | via CLI (`list_repository_objects`) |
| **Read data rows** | **no** — no command returns table contents | **yes** (`execute_query`, `smart_query`, …) |
| Catalog search, asset lookup | — | **yes** (`search_catalog`, `find_assets_by_column`, …) |
| Column profiling, distribution, outliers | — | **yes** (`analyze_column_distribution`) |
| PII masking, SQL sanitizing, consent gating, audit log | — | **yes** |
| Run task chains / read task logs | `tasks …` | `run_task_chain`, `get_task_log`, … |
| Database users | `dbusers` | `create_database_user`, … |

**Neither writes data rows.** Rows arrive through a flow, a database user with a
SQL client, or a CSV upload in the UI.

**Neither manages folders.** Folders are UI-only — `create`/`update` cannot
assign objects to them.

### How they combine in practice

A typical build-then-verify loop, as used for the `Test1` ETL in this workspace:

1. **CLI** creates the layers — staging/cleansing/integration views, target
   tables, transformation flows, task chain, analytic model.
2. **CLI** runs the chain (`tasks chains run`) and reports status
   (`tasks logs get`).
3. **MCP** verifies the *result*: row counts, value distributions, whether the
   DQ flags actually fire — everything the CLI structurally cannot see.
4. Findings flow back into step 1 as CSN changes.

The blind spot to keep in mind: Consumption and Catalog endpoints only show
objects that are deployed **and** exposed for consumption. A view that exists in
the repository but is not exposed is invisible to the MCP while the CLI still
sees it — that is what `list_repository_objects` (CLI-backed) exists for.

Routing details: [`mcp-interop.md`](.cursor/skills/datasphere-cli/mcp-interop.md)
in the skill, and `docs/MCP_VS_CLI.md` in the MCP repository (**authoritative** —
change it there first, then mirror).

## Prerequisites

- Node.js 20–24, npm 9–11
- CLI: `npm install -g @sap/datasphere-cli`
- OAuth client in Datasphere (see below)
- Browser: chrome / edge / firefox / brave

## App Integration in Datasphere (OAuth Client)

The CLI authenticates with OAuth. You need an **OAuth Client** in your tenant.

### 1. Create the client

1. Open Datasphere → **System** → **Administration** → **App Integration**
2. Under **OAuth Clients** → **Add a New OAuth Client**
3. Set the following values:

| Field | Value for CLI login |
|---|---|
| **Name** | e.g. `datasphere-cli` |
| **Purpose** | **Interactive Usage** |
| **Authorization Grant** | Authorization Code (preset for Interactive Usage) |
| **Redirect URI** | `http://localhost:8080` |
| **Token Lifetime** / Refresh | defaults are fine for the CLI |

> **Important:** Do **not** choose “Technical User” / `client_credentials` for normal CLI browser login. That flow only covers limited automation and often results in `401 invalid_client`.

Optional: change the redirect URI port via the `CLI_HTTP_PORT` environment variable (the same URI must be registered on the client).

### 2. Map App Integration values

Tenant-wide OAuth URLs are shown on the App Integration page (available before you create a client):

| UI field (App Integration) | Meaning | Example pattern |
|---|---|---|
| **Authorization URL** | OAuth authorize endpoint | `https://<tenant>.authentication.<region>.hana.ondemand.com/oauth/authorize` |
| **Token URL** | OAuth token endpoint | `https://<tenant>.authentication.<region>.hana.ondemand.com/oauth/token` |

After saving the client:

| Client field | In `ds-options.json` |
|---|---|
| **OAuth Client ID** | `client-id` |
| **Secret** (shown/copied once) | `client-secret` |

Also set:

| Value | In `ds-options.json` |
|---|---|
| Datasphere tenant URL | `host` → `https://<tenant>.<region>.hcs.cloud.sap` |
| Flow | `authorization-flow` → always `"authorization_code"` |
| Browser | `browser` → `chrome` / `edge` / `firefox` / `brave` |

### 3. Purpose overview

| Purpose in Datasphere | Flow | Use |
|---|---|---|
| **Interactive Usage** | `authorization_code` | Recommended for CLI (browser login) |
| **Technical User** | `client_credentials` | Limited only (e.g. some `marketplace` / `tasks` / connection APIs) |

### 4. User permissions

The user who signs in through the browser needs the appropriate Datasphere roles (e.g. **DW Administrator** / **DW Modeler**, depending on the action) and access to the spaces where objects will be created or changed.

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
