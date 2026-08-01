# MCP interop — when *not* to use the CLI

If the `sap-datasphere-mcp` server is connected, some tasks are better served by
an MCP tool than by a CLI command. Load this page when a request involves reading
data, searching the catalog, or profiling a column.

Authoritative version of this split: `docs/MCP_VS_CLI.md` in the
`sap-datasphere-mcp` repository. Keep the two in sync.

## The rule

| | Owns | Because |
|---|---|---|
| **CLI** (this skill) | Creating and changing objects, tenant administration | Design-time and admin APIs |
| **MCP** | Reading data and metadata, search, profiling | Consumption and Catalog APIs |

**The CLI cannot read data rows.** None of its 15 commands returns table
contents — `objects <type> read` returns the JSON *definition*, not the data.
If the request is "show me the rows", it is an MCP task, or it needs a database
user plus a SQL client.

**The MCP cannot create objects**, except local tables. If the request is
"create a view / analytic model / flow / task chain / space / user / role",
it is a CLI task — stay in this skill.

## Intent → MCP tool

| Intent | MCP tool | CLI equivalent |
|---|---|---|
| Read rows, run SELECT | `smart_query`, `execute_query` | none |
| Query a relational entity | `query_relational_entity` | none |
| Analytical query with measures/dimensions | `query_analytical_data` | none |
| Search assets by name/label | `search_catalog`, `search_tables` | none |
| List assets of a space | `get_space_assets`, `list_catalog_assets` | none |
| Asset metadata, columns, types | `get_asset_details`, `get_relational_entity_metadata` | `objects <type> read` (definition, not consumption view) |
| Which tables contain column X | `find_assets_by_column` | none |
| Column profiling, null rate, outliers | `analyze_column_distribution` | none |
| Input parameters of a view/model | `get_asset_variables` | none |
| Objects in a space incl. non-exposed ones | `list_repository_objects` | `objects <type> list` (the tool wraps it) |
| Is the CLI installed and logged in? | `datasphere_cli_status` | `config host show`, `config secrets check` |

## Stay in the CLI for

`spaces` · `users` · `global-roles` · `scoped-roles` · `workload` ·
`configuration` (certificates, UCL) · `objects <type> create|update|delete` ·
`tasks` · `job-status` · `marketplace` · `catalog` · `dbusers` (the MCP wraps
these, but the CLI is equivalent and more direct)

## Two traps

**Invisible ≠ non-existent.** MCP catalog and consumption tools only see objects
that are deployed *and* exposed for consumption. A view created in the modeler
with `@DataWarehouse.consumption.external: false` exists in the repository but is
invisible to `search_catalog` and `get_space_assets`. Reach for
`list_repository_objects` or `objects <type> list` before concluding it is
missing. See `docs/CLI_LINEAGE_LOOKUP.md` in the MCP repo.

**Two identities.** The MCP server authenticates as a technical user
(`client_credentials`). The CLI has its own interactive session. A working MCP
connection says nothing about whether CLI commands will succeed, and vice versa.
`datasphere_cli_status` reports the CLI side.

## Known MCP defects (Test2)

Do not treat these as ground truth until fixed in the MCP server:

| Tool | Issue |
|---|---|
| `get_task_log` | Fails with `unexpected keyword argument 'headers'` |
| `analyze_column_distribution` | Returns wrong numbers vs known CSV |

Prefer `smart_query` / `execute_query` / `query_relational_entity` for verification.

## Nobody can do this

Writing data rows. Neither the CLI nor the MCP has an insert path — the CLI has
no data commands at all, and the MCP's SQL layer is fail-closed on `SELECT`. Rows
get in through a data/replication flow, through a database user with a SQL
client (`dbusers create`), or through a CSV upload in the Data Builder UI.

Folders and packages are UI-only, as are file uploads.
