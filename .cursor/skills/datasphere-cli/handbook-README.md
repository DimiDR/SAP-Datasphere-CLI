# SAP Datasphere CLI – Documentation (EN)

Complete handbook for `@sap/datasphere-cli` **2026.14.0**.  
Bundled in the Cursor skill: `.cursor/skills/datasphere-cli/`.

## Chapters

| # | Topic |
|---|---|
| [01](chapters/01-introduction-and-overview.md) | Introduction and command overview |
| [02](chapters/02-installation-and-authentication.md) | Installation and authentication |
| [03](chapters/03-local-cli-and-tenant-config.md) | Local CLI config and tenant configuration |
| [04](chapters/04-users-and-roles.md) | Users and roles |
| [05](chapters/05-spaces-dbusers-workload.md) | Spaces, DB users, workload |
| [06](chapters/06-connections-certificates-ucl.md) | Connections, certificates, UCL |
| [07](chapters/07-modeling-objects.md) | Modeling objects |
| [08](chapters/08-tasks-job-status.md) | Tasks, replication flows, job status |
| [09](chapters/09-data-marketplace.md) | Data Marketplace |
| [10](chapters/10-catalog.md) | SAP Catalog |
| [11](chapters/11-programmatic-usage.md) | Programmatic usage (Node.js) |
| [12](chapters/12-troubleshooting-and-best-practices.md) | Troubleshooting and best practices |

## Appendices

| Appendix | Contents |
|---|---|
| [A](appendices/A-command-reference.md) | Full command/option reference from `--help` |
| [B](appendices/B-space-definition-format.md) | Space & workload JSON |
| [C](appendices/C-connection-definition-formats.md) | Connection JSON (all types) |
| [D](appendices/D-marketplace-definition-formats.md) | Marketplace JSON |
| [E](appendices/E-object-definition-formats.md) | Modeling object CSN create templates |
| [validated-findings.md](validated-findings.md) | Measured pitfalls / root keys (Test1+Test2) |
| [scripts/](scripts/) | UTF-8 CLI helpers (read, redeploy, sweep, role checks) |
| [examples/](examples/) | Copy-ready JSON (tables, views, AM, flows, task chains) |

## Quick start

```bash
npm install -g @sap/datasphere-cli
datasphere login --options-file ds-options.json --force
datasphere spaces list
```

Tenant login: project [`README.md`](../../../README.md)
