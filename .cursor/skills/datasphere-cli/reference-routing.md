# Datasphere CLI – documentation map

All handbook files are inside this skill (English only).

```
.cursor/skills/datasphere-cli/
  SKILL.md
  handbook-README.md
  validated-findings.md    # measured pitfalls (Test1+Test2)
  scripts/                 # UTF-8 CLI helpers
  chapters/01–12
  appendices/A–E
  examples/
  reference-routing.md
  workflows.md
  mcp-interop.md
```

## Chapters

| # | File | Topic |
|---|---|---|
| 01 | [chapters/01-introduction-and-overview.md](chapters/01-introduction-and-overview.md) | Introduction and command overview |
| 02 | [chapters/02-installation-and-authentication.md](chapters/02-installation-and-authentication.md) | Installation and authentication |
| 03 | [chapters/03-local-cli-and-tenant-config.md](chapters/03-local-cli-and-tenant-config.md) | Local CLI and tenant configuration |
| 04 | [chapters/04-users-and-roles.md](chapters/04-users-and-roles.md) | Users and roles (+ DAC privileges) |
| 05 | [chapters/05-spaces-dbusers-workload.md](chapters/05-spaces-dbusers-workload.md) | Spaces, DB users, workload |
| 06 | [chapters/06-connections-certificates-ucl.md](chapters/06-connections-certificates-ucl.md) | Connections, certificates, UCL |
| 07 | [chapters/07-modeling-objects.md](chapters/07-modeling-objects.md) | Modeling objects |
| 08 | [chapters/08-tasks-job-status.md](chapters/08-tasks-job-status.md) | Tasks, replication flows, job status |
| 09 | [chapters/09-data-marketplace.md](chapters/09-data-marketplace.md) | Data Marketplace |
| 10 | [chapters/10-catalog.md](chapters/10-catalog.md) | SAP Catalog |
| 11 | [chapters/11-programmatic-usage.md](chapters/11-programmatic-usage.md) | Programmatic usage (Node.js) |
| 12 | [chapters/12-troubleshooting-and-best-practices.md](chapters/12-troubleshooting-and-best-practices.md) | Troubleshooting |

## Appendices

| | File | Contents |
|---|---|---|
| A | [appendices/A-command-reference.md](appendices/A-command-reference.md) | Full `--help` command/option reference |
| B | [appendices/B-space-definition-format.md](appendices/B-space-definition-format.md) | Space and workload JSON |
| C | [appendices/C-connection-definition-formats.md](appendices/C-connection-definition-formats.md) | Connection JSON (all types) |
| D | [appendices/D-marketplace-definition-formats.md](appendices/D-marketplace-definition-formats.md) | Marketplace JSON |
| E | [appendices/E-object-definition-formats.md](appendices/E-object-definition-formats.md) | Modeling object CSN create templates |
| — | [validated-findings.md](validated-findings.md) | Measured pitfalls / root keys (Test1+Test2) |
| — | [scripts/](scripts/) | `objects_read`, `objects_redeploy`, `sweep_analytics`, role checks |
| — | [examples/](examples/) | Copy-ready object JSON (incl. `data-flow.json`); DAC still clone-from-`read` |

### Reading large appendices

- **A:** Grep command path (`### spaces create`, `catalog`, …) or use live `--help`
- **C:** Grep type id (`S3`, `ABAP`, `HANA`, …)
- **D:** Grep provider / product / license / release / context
- **E:** Grep object type (`local-tables`, `analytic-models`, …) or open matching file under `examples/`

## Project root (not duplicated here)

| Asset | Path |
|---|---|
| Tenant login guide | `README.md` |
| Options file | `ds-options.json` |
| Help-dump tooling | `tools/cli-help/` |
| Original SAP PDF | `sources/` |
