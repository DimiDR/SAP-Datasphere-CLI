# 8 Tasks, Replication Flows, and Job Status

Separation:

| Command | Purpose |
|---|---|
| `objects task-chains` / `objects replication-flows` | **Definition** CRUD |
| `tasks …` | **Execution**/control, logs, consent |
| `job-status` | Status of generic/asynchronous jobs (e.g. space deploy) |

Roles: typically integrator/modeler with data integration permissions.  
Flags: [Appendix A](../appendices/A-command-reference.md).

---

## 8.1 Consent

```bash
datasphere tasks consent get      # GIVEN | EXPIRED (+ data)
datasphere tasks consent give
datasphere tasks consent revoke
```

Verbose response codes per guide: give `201`/`400`/`500`, revoke `200`/`404`/`500`.

---

## 8.2 Task Chains

```bash
datasphere tasks chains run …       # see --help for space/object/parameters
datasphere tasks chains cancel …
datasphere tasks chains retry …
```

Input parameters typically as JSON string, e.g. `'{"CATEGORY":"A","FISCAL_YEAR":"2025"}'`.

---

## 8.3 Logs

```bash
datasphere tasks logs list --space <ID> …
datasphere tasks logs get --space <ID> --log-id <ID> …
datasphere tasks logs get-extended --space <ID> --log-id <ID> …
```

`get-extended` controls format via Accept/info level (status vs. details vs. extended) – see `--help` and PDF Ch. 5.2.

---

## 8.4 Controlling Replication Flows

```bash
datasphere tasks replication-flows run …
datasphere tasks replication-flows status …
datasphere tasks replication-flows stop …
datasphere tasks replication-flows pause | resume …
datasphere tasks replication-flows pause-object | resume-object …
datasphere tasks replication-flows restart-object …
```

These control commands are only partially documented in PDF 2026.02 – live CLI 2026.14 is authoritative.

---

## 8.5 Job Status *(new vs. PDF)*

After asynchronous operations (e.g. `spaces create` without `--no-async`):

```bash
datasphere job-status get --job-id <ID>
```

---

## 8.6 Workflow

1. `tasks consent get` – `give` if needed  
2. Deploy chain/flow (`objects …`)  
3. `tasks chains run` or `tasks replication-flows run`  
4. Monitor with `tasks logs list/get`  
5. For space deploy jobs: `job-status get`
