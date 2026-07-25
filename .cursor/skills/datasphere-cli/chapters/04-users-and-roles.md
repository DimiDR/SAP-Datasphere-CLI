# 4 Users and Roles

Prerequisite: installation + login ([Chapter 2](02-installation-and-authentication.md)).  
Flags: [Appendix A](../appendices/A-command-reference.md).  
Further details and examples in this chapter as well as [Appendix A](../appendices/A-command-reference.md).

---

## 4.1 Global Roles — `datasphere global-roles`

**Can:** list, assign/remove users.  
**Cannot:** create or delete global roles (UI/other processes only).

Typical permissions: *DW Administrator* (`Role` CRUD, `User` M, …).

```bash
datasphere global-roles list

datasphere global-roles users list --role <ROLE_ID>
datasphere global-roles users add …      # see --help / Appendix A
datasphere global-roles users remove …
```

---

## 4.2 Application Scope Roles — `datasphere scoped-roles`

Full CRUD including scopes (space assignment) and user assignment.

```bash
datasphere scoped-roles list
datasphere scoped-roles create --file-path ./role.json
datasphere scoped-roles read …
datasphere scoped-roles update …
datasphere scoped-roles delete …

datasphere scoped-roles scopes …
datasphere scoped-roles users …
```

Role definitions as JSON (fields/permissions): PDF chapter 3.2 in the file above.

---

## 4.3 Users — `datasphere users`

```bash
datasphere users list [--accept <media-type>]
datasphere users create --file-path ./user.json
datasphere users update --file-path ./user.json
datasphere users delete …
```

`list --accept` controls list vs. detail JSON (media types per `--help`).

User definition format and required fields: PDF ch. 3.3.

---

## 4.4 Typical Workflow

1. `users create` with JSON  
2. `scoped-roles create` + scopes on spaces  
3. `scoped-roles users add` or `spaces users add`  
4. Optionally `global-roles users add` for tenant-wide admin rights
