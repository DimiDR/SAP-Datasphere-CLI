> ## ⚠️ This repository is obsolete
>
> **[MCP-Datasphere-InteractiveUser](https://github.com/DimiDR/MCP-Datasphere-InteractiveUser)** replaces this project and [SAP-Datasphere-MCP](https://github.com/DimiDR/SAP-Datasphere-MCP). That MCP covers **both** former functions in one place:
>
> | Former repo | What it did |
> |---|---|
> | [SAP-Datasphere-MCP](https://github.com/DimiDR/SAP-Datasphere-MCP) | Consumption / catalog — read rows, search, query |
> | [SAP-Datasphere-CLI](https://github.com/DimiDR/SAP-Datasphere-CLI) (this repo) | Design-time / admin via the official `datasphere` CLI |
>
> Use **[github.com/DimiDR/MCP-Datasphere-InteractiveUser](https://github.com/DimiDR/MCP-Datasphere-InteractiveUser)** instead. This repository is no longer maintained.

# SAP Datasphere CLI – Project & Cursor Skill

> **CLI + MCP are a combo.** This repo owns **design-time / admin** (create and change objects). Its counterpart owns **consumption / catalog** (read rows, search, profile). Use them together — not as alternatives.
>
> | Half | Repository |
> |---|---|
> | **CLI** (this repo) | [DimiDR/SAP-Datasphere-CLI](https://github.com/DimiDR/SAP-Datasphere-CLI) |
> | **MCP** | [DimiDR/SAP-Datasphere-MCP](https://github.com/DimiDR/SAP-Datasphere-MCP) |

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
| Measured pitfalls | [`validated-findings.md`](.cursor/skills/datasphere-cli/validated-findings.md) |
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

### The 18 `objects` types

`datasphere objects <type> …` — CRUD for each type. CSN notes: [chapter 07](.cursor/skills/datasphere-cli/chapters/07-modeling-objects.md) and [Appendix E](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md).

| # | Type | CSN guide |
|---|---|---|
| 1 | `remote-tables` | [E.4](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e4-remote-tables) |
| 2 | `local-tables` | [E.1](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e1-local-tables) |
| 3 | `views` | [E.2](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e2-views) |
| 4 | `analytic-models` | [E.3](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e3-analytic-models) |
| 5 | `er-models` | [E.5](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e5-er-models) |
| 6 | `task-chains` | [E.7](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e7-task-chains) |
| 7 | `data-flows` | [E.6](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e6-flows-data-flows--replication-flows--transformation-flows) |
| 8 | `replication-flows` | [E.6](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e6-flows-data-flows--replication-flows--transformation-flows) |
| 9 | `transformation-flows` | [E.6](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e6-flows-data-flows--replication-flows--transformation-flows) |
| 10 | `data-access-controls` | [E.8](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e8-data-access-controls) |
| 11 | `business-entities` | [E.9](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e9-business-builder-business-entities--fact-models--consumption-models) |
| 12 | `fact-models` | [E.9](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e9-business-builder-business-entities--fact-models--consumption-models) |
| 13 | `consumption-models` | [E.9](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e9-business-builder-business-entities--fact-models--consumption-models) |
| 14 | `intelligent-lookups` | [E.10](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e10-intelligent-lookups) |
| 15 | `ontologies` | [E.11](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e11-contexts--types--ontologies--services) |
| 16 | `contexts` | [E.11](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e11-contexts--types--ontologies--services) |
| 17 | `types` | [E.11](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e11-contexts--types--ontologies--services) |
| 18 | `services` | [E.11](.cursor/skills/datasphere-cli/appendices/E-object-definition-formats.md#e11-contexts--types--ontologies--services) |

**Neither writes data rows.** Rows arrive through a flow, a database user with a
SQL client, or a CSV upload in the UI.

**Neither manages folders.** Folders are UI-only — `create`/`update` cannot
assign objects to them.

### How they combine in practice

A typical build-then-verify loop:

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

## What works / what does not (measured, CLI 2026.14.0)

Pitfall index (skill):
[`validated-findings.md`](.cursor/skills/datasphere-cli/validated-findings.md).

### Works (use these patterns)

| Area | Works | Notes |
|---|---|---|
| Views with CSN `query` | yes | Relational / fact / dimension / cube |
| Fact measures | yes | Need **both** `@Aggregation.default` **and** `@AnalyticsDetails.measureType: BASE` |
| Analytic Model | yes | Measures from fact only; dimensions via fact associations + `usedForDimensionSourceKey` |
| Restricted Measure / Filter Variable / leveled hierarchy | yes | UI-harvested shapes in Appendix E.3 |
| Input parameters on views | yes | `param:true` or bare `":P"`; call `/VIEW(P='x')/Set` |
| Transformation Flow | yes | Root `transformationflows` / `kind: sap.dis.transformationflow` |
| TF Join / Projection | yes | Inside `viewtransform` query (`from.join` / column subset) — not separate components |
| TF `loadType: INITIAL_ONLY` | yes | `truncate: true` = full reload; `false` = **upsert on key** (not append) |
| Data Flow | yes | Root `dataflows` / `kind: sap.dis.dataflow` |
| DF Python Script | yes | `com.sap.dataflow.sandboxPythonOperator` + `def transform(data): …` |
| Task chains | yes | Root `taskchains`; `TRANSFORMATION_FLOWS`×`EXECUTE`, `VIEWS`×`PERSIST`, `LOCAL_TABLE`×`DELETE_DATA` |
| Task chain `ignoreError` / `statusRequired: FAILED` | yes | See findings — follow-up link needs `ANY` after ignored error |
| Scoped roles for `tasks chains run` | yes | Needs **scoped Integrator** on the space (+ consent once) |

### Does not work / silent traps

| Area | Behaviour | Do instead |
|---|---|---|
| View with only `@DataWarehouse.sqlEditor.query` (no `query`) | Deploys, `$metadata` OK, **0 rows forever** | Always include CSN `query`; verify by reading rows (MCP) |
| Top-level column `cast` | Declares type only — **data unchanged** | `TO_INTEGER` / `TO_DECIMAL` / nest cast in an expression |
| Narrower TF target type | Run `COMPLETED`, value **silently truncated** | Match scales or convert in `viewtransform` |
| `truncate: false` as “append” | Upsert on key — row count stays the same | Historize with a time component in the key |
| AM `COUNT_DISTINCT` on numeric measure | Returns **row count** (= `COUNT`) | Do not trust for distinct counts |
| AM Calculated Measure invented in the AM | Guessed shapes fail deploy | Compute in the fact view first |
| Two AM measures → same fact column | Rejected | One view column per measure |
| `INITIAL_AND_DELTA` without Delta Capture | Save/create **HTTP 400** | Delta-enabled local tables as source (and usually target); else `INITIAL_ONLY` |
| Views as sole source for Initial and Delta | Not delta-capable | Delta local table only (KBA 3530222) |
| Python Script in Transformation Flow | No such operator | Use a **Data Flow** |
| Fan-in task-chain links | Saves, **fails deploy** | Sequential (or fan-out only) |
| Global Admin alone for `tasks chains run` | **HTTP 403** empty body | Scoped Integrator on the space |
| DAC Create with Modeler only | Create greyed out | Space Administrator (DAC privilege) |
| `folderAssignment` via CLI | **Silently discarded** | Folders are UI-only |
| Removing a fact column still used by an AM | **422 `NOT_MODIFY_IN_USE`** | Redeploy AM first, then the view |
| Wrong root key (`definitions` for flows/chains) | `FailedToObtainObjectName` | Use `transformationflows` / `dataflows` / `taskchains` |
| Technical name case mismatch | `read` fails though `list` shows the object | Names are **case-sensitive** |

### Still open / not validated via CLI alone

| Topic | Status |
|---|---|
| Data Access Control object CSN | Permissions entity known; full DAC CSN still clone-from-`read` when UI Create works |
| Parent-child hierarchy | Only `@Hierarchy.leveled` validated |
| `replication-flows` root key | Unvalidated — `read` an existing one first |
| TF Aggregation (Σ) CSN | Not harvested; use **projection** / `read` of a UI template |

Helpers (UTF-8-safe under Windows): [`.cursor/skills/datasphere-cli/scripts/`](.cursor/skills/datasphere-cli/scripts/).

## Prerequisites

- Node.js 20–24, npm 9–11
- CLI: `npm install -g @sap/datasphere-cli`
- OAuth client in Datasphere (see below)
- Browser: chrome / edge / firefox / brave

## App Integration in Datasphere (OAuth Client)

The CLI authenticates with OAuth. You need an **Interactive Usage** OAuth client in your tenant. The MCP server needs a separate **Technical User** client — see [`sap-datasphere-mcp/docs/TENANT_CONFIG.md`](../sap-datasphere-mcp/docs/TENANT_CONFIG.md).

### 1. Create the client

1. Open Datasphere → **System** → **Administration** → **App Integration**
2. Under **OAuth Clients** → **Add a New OAuth Client**
3. Set the following values (tenant example: `DS_IU_MCP`):

| Field | Value for CLI login |
|---|---|
| **Name** | e.g. `DS_IU_MCP` or `datasphere-cli` |
| **Purpose** | **Interactive Usage** |
| **Authorization Grant** | Authorization Code (preset for Interactive Usage) |
| **Redirect URI** | `http://localhost:8080/callback` |
| **Token Lifetime** | e.g. 1 hour |
| **Refresh Token Lifetime** | e.g. 30 days |

![Edit OAuth Client — Interactive Usage for CLI](docs/Datasphere%20Admin%20-%20Interactive%20Usage.png)

> **Important:** Do **not** choose **Technical User** / `client_credentials` for normal CLI browser login. That purpose is for the MCP technical client. Using it for CLI login often results in `401 invalid_client`.

Optional: change the redirect URI port via the `CLI_HTTP_PORT` environment variable (the URI registered on the client must match exactly, including `/callback` if you use that path).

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
2. Sign in → redirect to `http://localhost:8080/callback`.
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
