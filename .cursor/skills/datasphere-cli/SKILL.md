---
name: datasphere-cli
description: >-
  Operates the SAP Datasphere CLI (@sap/datasphere-cli / datasphere). Full English
  handbook is bundled in this skill (chapters/ + appendices/). Use for OAuth login,
  spaces, users, roles, modeling objects, connections, marketplace, catalog, tasks,
  job-status, or Datasphere CLI automation.
---

# SAP Datasphere CLI

Complete **English** CLI handbook for **@sap/datasphere-cli 2026.14.0** — all content lives in this skill folder.

| Content | Path |
|---|---|
| Handbook index | [handbook-README.md](handbook-README.md) |
| Chapters 01–12 | [chapters/](chapters/) |
| Appendices A–E | [appendices/](appendices/) |
| Measured pitfalls (Test1+Test2) | [validated-findings.md](validated-findings.md) |
| Helper scripts | [scripts/](scripts/) |
| Object CSN examples | [examples/](examples/) |
| Routing map | [reference-routing.md](reference-routing.md) |
| Workflows | [workflows.md](workflows.md) |
| MCP interop (when *not* to use the CLI) | [mcp-interop.md](mcp-interop.md) |

Tenant login for this workspace: project root `README.md` + `ds-options.json` (do not echo secrets).

## Context budget

Handbook is large. Load only what the task needs:

1. Match intent → **one chapter** (table below). For silent-wrong-data or “is this validated?”, open [validated-findings.md](validated-findings.md) first. Prefer [scripts/](scripts/) for harvest / redeploy / sweeps / role checks.
2. Flags: prefer `datasphere <cmd…> --help`; else Grep [appendices/A-command-reference.md](appendices/A-command-reference.md).
3. JSON schemas: open **one** of B/C/D/E and Grep/Read the relevant section (modeling object CSN → **E** or `examples/`).
4. Do not open every chapter/appendix in one turn.
5. Answer from these files (or live `--help`), not from memory alone. Do not search the web for CSN shapes covered by E/examples.

## Hard rules

- **The CLI cannot read data rows.** No command returns table contents; `objects <type> read` returns the definition. Reading data, catalog search and column profiling belong to the `sap-datasphere-mcp` server if it is connected → [mcp-interop.md](mcp-interop.md). Creating and changing objects stays here.
- **`definitions` is not the root key for every type.** Tables/views/analytic models use `definitions`; **transformation flows use `transformationflows`** (`kind: sap.dis.transformationflow`), **data flows use `dataflows`** (`kind: sap.dis.dataflow`), and **task chains use `taskchains`** (`kind: sap.dwc.taskChain`). Wrong root key → `FailedToObtainObjectName`, and `--technical-name` does not fix it. Templates: [E.6](appendices/E-object-definition-formats.md#e6-flows-data-flows--replication-flows--transformation-flows) / [E.7](appendices/E-object-definition-formats.md#e7-task-chains).
- **Every view needs a `query` block; `@DataWarehouse.sqlEditor.query` alone is not a definition.** A view with only that annotation deploys clean, reports `Deployed`, serves correct `$metadata` — and returns **0 rows forever, with no error anywhere**; downstream TRUNCATE flows then wipe their targets and log "0 records written" as success. Verify a new view by **querying rows**, never by `list`/`read` status. Detection, the delete+create repair (it cannot be fixed with `update`), and a verified CSN cookbook for expressions, `CASE`, joins, window functions and derived tables: [E.2.4](appendices/E-object-definition-formats.md#e24-silently-empty-views-the-query-block-is-mandatory).
- **A `cast` on a column does not convert — it only declares the type.** `{"ref":["F","POSNR"],"cast":{"type":"cds.Integer"}}` deploys, `$metadata` says `Edm.Int32`, and OData returns `"000010"`. A cast to a *narrower* type is ignored outright (no error, no truncation). Convert with `TO_INTEGER` / `TO_DECIMAL` / `LEFT`, or embed the cast as an operand inside an expression; numeric conversion truncates rather than rounds. Same for aggregates: expressions compute in the operands' scale, so cast **before** aggregating → [E.2.5](appendices/E-object-definition-formats.md#e25-cast-declares-a-type--it-does-not-convert).
- **In a transformation flow, a narrower target column truncates silently** (`Decimal(15,2)` → `Decimal(9,1)` turns `3203.75` into `3203.7`) and the run still reports `COMPLETED`. `truncate: false` is an **upsert on the key**, not an append. Full mapping behaviour table: [E.6](appendices/E-object-definition-formats.md#e6-flows-data-flows--replication-flows--transformation-flows).
- **An analytic model cannot create a measure**, and two measures may not map to the same source column. Every measure must already be a measure in the fact view, and each needs its own view column (MIN + MAX over one amount = two copies). `COUNT_DISTINCT` deploys on a numeric measure and then **silently returns the row count** — it behaves as `COUNT` → [E.3.0](appendices/E-object-definition-formats.md#e30-an-analytic-model-cannot-create-a-measure--validated).
- **Analytic-model dimensions need `usedForDimensionSourceKey` on the FK FactSourceAttribute.** Set `attributes[<fk>].usedForDimensionSourceKey` to the `dimensionSources` key (`"0"`, …). Also: AM `@ObjectModel.foreignKey.association` → `_CUSTOMER∞0` (fact view keeps the bare `_CUSTOMER`), and both `dimensionSources[<k>].text` and `attributes[<fk>].text` equal the FK column name. Without `usedForDimensionSourceKey` the model still deploys and queries, but the Data Builder reports `Invalid Analytic Model - no mapping attribute found for dimension "<k>"`. **No CLI `validate`** → [E.3.2](appendices/E-object-definition-formats.md#e32-no-mapping-attribute-found-for-dimension).
- **When a CSN shape cannot be derived, read a real UI-generated model instead of guessing.** Two public exports parse as AM CSN (`SAP-samples/cloud-dqm-sample-payloads`, `datahub-project/datahub` test fixtures); check any rule against both, since they disagree on conventions that look mandatory in either one alone. This is the same route that settled flows and task chains. Measured pitfalls index: [validated-findings.md](validated-findings.md).
- **DAC create needs Space Administrator, not Modeler.** Privilege *Data Warehouse Data Access Control* (CRUD) comes with DW Space Administrator (scoped or global). Greyed-out Create despite that role is a UI/session issue, not missing Modeler rights → [Chapter 4 §4.4](chapters/04-users-and-roles.md#44-data-access-control-privileges) / [E.8](appendices/E-object-definition-formats.md#e8-data-access-controls).
- **`delete` prompts `(y/N)` and defaults to no while exiting `0`.** Always pass `--force` non-interactively.
- **`update` needs `--technical-name`, is a merge, and its exit code says nothing about the runtime.** Without the option the CLI prompts interactively and exits `0` having done nothing (`create` reads the name from the payload, `update` does not). It **merges**: adding elements works, removing them does not — only `delete` + `create` restores a state. And a `204` with `deploy=true` does not mean the runtime changed: verify by reading the consumption `$metadata` or querying the new column, not by the exit code.
- `config` = local CLI; `configuration` = tenant (certs, UCL).
- `objects` = define; `tasks` = run/control; `job-status` = async jobs.
- `marketplace` ≠ `catalog`.
- Login: `"authorization-flow": "authorization_code"` in options file; `--options-file` for first login; `--secrets-file` only with existing tokens; `--force` to overwrite secrets non-interactively.
- Never print or commit secrets, tokens, or `client_secret`.
- Prefer exact long-option command lines.
- If installed CLI ≠ 2026.14.0, verify with `--help`.

## Intent → chapter / appendix

| Intent | Open |
|---|---|
| Silent wrong data / “is X validated?” / root-key traps | [validated-findings.md](validated-findings.md) |
| Harvest / redeploy / analytics sweep / role checks | [scripts/README.md](scripts/README.md) |
| Read data, search catalog, profile columns | [mcp-interop.md](mcp-interop.md) — not a CLI task |
| Overview / command map | [chapters/01-introduction-and-overview.md](chapters/01-introduction-and-overview.md) |
| Install, OAuth, options/secrets, TLS | [chapters/02-installation-and-authentication.md](chapters/02-installation-and-authentication.md) |
| Host, cache, secrets, certs, UCL | [chapters/03-local-cli-and-tenant-config.md](chapters/03-local-cli-and-tenant-config.md) |
| Users, global-roles, scoped-roles, DAC privileges | [chapters/04-users-and-roles.md](chapters/04-users-and-roles.md) |
| Spaces, dbusers, workload | [chapters/05-spaces-dbusers-workload.md](chapters/05-spaces-dbusers-workload.md) |
| Space JSON | [appendices/B-space-definition-format.md](appendices/B-space-definition-format.md) |
| Connections CRUD | [chapters/06-connections-certificates-ucl.md](chapters/06-connections-certificates-ucl.md) |
| Connection type JSON | [appendices/C-connection-definition-formats.md](appendices/C-connection-definition-formats.md) |
| Modeling objects / CSN | [chapters/07-modeling-objects.md](chapters/07-modeling-objects.md) |
| Object CSN create templates | [appendices/E-object-definition-formats.md](appendices/E-object-definition-formats.md) + [examples/](examples/) |
| Tasks, replication, consent, logs, job-status | [chapters/08-tasks-job-status.md](chapters/08-tasks-job-status.md) |
| Marketplace | [chapters/09-data-marketplace.md](chapters/09-data-marketplace.md) |
| Marketplace JSON | [appendices/D-marketplace-definition-formats.md](appendices/D-marketplace-definition-formats.md) |
| Catalog (ORD/UCL) | [chapters/10-catalog.md](chapters/10-catalog.md) |
| Node.js API | [chapters/11-programmatic-usage.md](chapters/11-programmatic-usage.md) |
| Troubleshooting | [chapters/12-troubleshooting-and-best-practices.md](chapters/12-troubleshooting-and-best-practices.md) |
| Full flag reference | [appendices/A-command-reference.md](appendices/A-command-reference.md) |

## Top-level commands

`login` `logout` `config` `configuration` `users` `global-roles` `scoped-roles` `spaces` `dbusers` `workload` `objects` `tasks` `job-status` `marketplace` `catalog`
