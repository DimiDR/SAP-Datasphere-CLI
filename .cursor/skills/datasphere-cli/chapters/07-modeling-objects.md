# 7 Modeling Objects

Command: `datasphere objects <type> <action>`.  
Roles: typically **DW Modeler** (space files, Data/Business Builder, …).  
CSN/sharing/i18n rules: see sections below and [Appendix A](../appendices/A-command-reference.md) for flags.  
Flags: [Appendix A](../appendices/A-command-reference.md).

---

## 7.1 Object Types

| Type | Note |
|---|---|
| `remote-tables` | Depends on connection |
| `local-tables` | Structure; delta may use internal `_Delta` table |
| `views` | graphical + SQL via the same command |
| `analytic-models` | |
| `er-models` | visualized dependencies |
| `data-flows` / `replication-flows` / `transformation-flows` | sources + target |
| `task-chains` | **definition**; execution → `tasks` |
| `data-access-controls` | incl. authorization entity |
| `business-entities` / `fact-models` / `consumption-models` | Business Builder |
| `intelligent-lookups` | |
| `contexts` / `types` | usually not manual; import with remotes/content |
| `ontologies` / `services` | available in CLI 2026.14; often missing in PDF type table |

> `create`/`update` do **not** manage connections, folders, or packages and do not assign objects to folders/packages.

---

## 7.2 CRUD Pattern

All types follow the same pattern:

```bash
datasphere objects <type> list   --space <ID> [Filter…]
datasphere objects <type> read   --space <ID> --technical-name <NAME>
datasphere objects <type> create --space <ID> --file-path ./obj.json
datasphere objects <type> update --space <ID> --file-path ./obj.json
datasphere objects <type> delete --space <ID> --technical-name <NAME> [--force]
```

### list (example local-tables)

| Option | Default / Meaning |
|---|---|
| `--space` | Space ID |
| `--technical-names` | Comma-separated |
| `--filter` | OData filter, e.g. `status eq Deployed` |
| `--select` | Default `technicalName` |
| `--top` / `--skip` | Default 25 / 0 |

### create / update

| Option | Meaning |
|---|---|
| `--file-path` / `--input` | JSON/CSN |
| `--save-anyway` | save despite validation messages |
| `--allow-missing-dependencies` | allow missing dependencies |
| `--no-deploy` | save only, do not deploy |
| `--custom-validation-options` | `option:value,…` |

---

## 7.3 CSN Rules (Brief)

- **One** definition file per object; do not use unchecked "everything including dependencies" exports as create input.  
- Create dependencies first (observe order).  
- Sections: `definitions`, optional `editorSettings`, `sharing`, `i18n`.  
- Sharing: share local/remote tables and views with other spaces.  
- Generated objects (time dimensions, TCUR*): only limited editing.

Dependency table: PDF Ch. 5.1.

---

## 7.4 Workflow

1. Template via `read` or new minimal JSON  
2. Ensure dependencies (`connections`, sources)  
3. `create` → deploy if needed without `--no-deploy`  
4. Verify with `list`/`read`  
5. Runs via [Chapter 8](08-tasks-job-status.md)
