# Appendix E – Modeling Object CSN / JSON Formats

Minimal **create** payloads for `datasphere objects <type> create --space <ID> --file-path …`.  
Validated against CLI **2026.14.0** where noted. Prefer `objects <type> read` of an existing object as the richest template.

Also see ready-to-copy files under [examples/](../examples/).

---

## E.0 Rules (all types)

1. **One object per file** — do not paste a full CSN export that includes dependencies. Create sources first.
2. **Type detection** — the API picks the entity by annotations (`modelingPattern`, `editorType`, `businessLayerDefinitions`, …). Wrong markers → `FailedToObtainObjectName`.
3. **Write UTF-8 without BOM** (PowerShell `Set-Content -Encoding utf8` adds BOM and breaks JSON parse).
4. **Space ID** is case-sensitive (e.g. `DIMITRITEST`).
5. Optional top-level sections (when present on `read`): `editorSettings`, `sharing`, `i18n`, `businessLayerDefinitions`.
6. After create: verify with `list` / `read`. Deploy is default unless `--no-deploy`.

### Modeling patterns → typical CLI type / semanticUsage

| `@ObjectModel.modelingPattern` | Usual CLI command | Notes |
|---|---|---|
| `DATA_STRUCTURE` | `local-tables` or `views` | Table: no `query`. View: has `query`. |
| `ANALYTICAL_FACT` | `views` | Fact view (exposes measures). |
| `ANALYTICAL_DIMENSION` | `views` | Dimension view. |
| `ANALYTICAL_CUBE` alone | `views` | Cube **view** — not an Analytic Model. |
| `ANALYTICAL_CUBE` + `DWCQueryModelEditor` + `businessLayerDefinitions` | `analytic-models` | Required trio for AM create. |

---

## E.1 `local-tables`

**Dependencies:** none (unless delta capture — use design-time `read`/`accept`).  
**Validated:** yes.

```json
{
  "definitions": {
    "T1": {
      "kind": "entity",
      "@EndUserText.label": "T1",
      "@ObjectModel.modelingPattern": { "#": "DATA_STRUCTURE" },
      "@ObjectModel.supportedCapabilities": [{ "#": "DATA_STRUCTURE" }],
      "elements": {
        "ID": {
          "@EndUserText.label": "ID",
          "type": "cds.String",
          "length": 100,
          "key": true,
          "notNull": true
        },
        "Name": {
          "@EndUserText.label": "Name",
          "type": "cds.String",
          "length": 100
        }
      }
    }
  }
}
```

```bash
datasphere objects local-tables create --space <ID> --file-path ./local-table.json
```

Delta tables: `read` with  
`--accept application/vnd.sap.datasphere.object.content.design-time+json`.

---

## E.2 `views`

**Dependencies:** all sources (tables/views) and any DACs.  
Same command for graphical and SQL; graphical extras live in `editorSettings` (omit for SQL).

### E.2.1 Relational dataset (SQL) — validated

```json
{
  "definitions": {
    "V_REL": {
      "kind": "entity",
      "@EndUserText.label": "Relational View",
      "@ObjectModel.modelingPattern": { "#": "DATA_STRUCTURE" },
      "@ObjectModel.supportedCapabilities": [{ "#": "DATA_STRUCTURE" }],
      "@DataWarehouse.consumption.external": false,
      "elements": {
        "ID": {
          "@EndUserText.label": "ID",
          "type": "cds.String",
          "length": 100,
          "key": true,
          "notNull": true
        },
        "Name": {
          "@EndUserText.label": "Name",
          "type": "cds.String",
          "length": 100
        }
      },
      "query": {
        "SELECT": {
          "from": { "ref": ["T1"], "as": "T" },
          "columns": [
            { "ref": ["T", "ID"] },
            { "ref": ["T", "Name"] }
          ]
        }
      },
      "@DataWarehouse.sqlEditor.query": "SELECT \"T\".\"ID\", \"T\".\"Name\" FROM \"T1\" AS \"T\""
    }
  }
}
```

### E.2.2 Fact view (analytical) — validated

```json
{
  "definitions": {
    "AV_ORDERS_FACT": {
      "kind": "entity",
      "@EndUserText.label": "Orders Analytical View",
      "@ObjectModel.modelingPattern": { "#": "ANALYTICAL_FACT" },
      "@ObjectModel.supportedCapabilities": [
        { "#": "ANALYTICAL_PROVIDER" },
        { "#": "DATA_STRUCTURE" }
      ],
      "@DataWarehouse.consumption.external": true,
      "elements": {
        "ORDER_ID": {
          "key": true,
          "notNull": true,
          "type": "cds.String",
          "length": 36,
          "@EndUserText.label": "Order ID"
        },
        "CUSTOMER_NAME": {
          "type": "cds.String",
          "length": 100,
          "@EndUserText.label": "Customer Name"
        },
        "ORDER_DATE": {
          "type": "cds.Date",
          "@EndUserText.label": "Order Date"
        },
        "AMOUNT": {
          "type": "cds.Decimal",
          "precision": 15,
          "scale": 2,
          "@EndUserText.label": "Amount",
          "@Aggregation.default": { "#": "SUM" }
        }
      },
      "query": {
        "SELECT": {
          "from": { "ref": ["ZTEST_CLI_ORDERS"], "as": "O" },
          "columns": [
            { "ref": ["O", "ORDER_ID"] },
            { "ref": ["O", "CUSTOMER_NAME"] },
            { "ref": ["O", "ORDER_DATE"] },
            { "ref": ["O", "AMOUNT"] }
          ]
        }
      }
    }
  }
}
```

### E.2.3 Dimension / Cube views — validated

Still `objects views create`. Copy-ready files: [view-dimension.json](../examples/view-dimension.json), [view-cube.json](../examples/view-cube.json).

| Semantic | modelingPattern | supportedCapabilities (typical) | Example |
|---|---|---|---|
| Dimension | `ANALYTICAL_DIMENSION` | `ANALYTICAL_DIMENSION`, `DATA_STRUCTURE` | `AV_CUSTOMERS_DIM` on `T1` |
| Cube view | `ANALYTICAL_CUBE` | `ANALYTICAL_PROVIDER` (± `DATA_STRUCTURE`) | `AV_ORDERS_CUBE` on orders |

Cube **view** ≠ Analytic Model (see E.3). Cube views omit `DWCQueryModelEditor` and `businessLayerDefinitions`.

```bash
datasphere objects views create --space <ID> --file-path ./view-dimension.json
datasphere objects views create --space <ID> --file-path ./view-cube.json
```

---

## E.3 `analytic-models`

**Dependencies:** Fact (and optional dimension) sources must exist and be deployed.  
**Validated:** yes.  
**Type markers (all required for create):**

- `modelingPattern`: `ANALYTICAL_CUBE`
- `supportedCapabilities`: includes `ANALYTICAL_PROVIDER` and `_DWC_AM_EDITABLE_DIMENSION_NAMES`
- `@DataWarehouse.editorType`: `DWCQueryModelEditor`
- `@DataWarehouse.hanaCatalog.viewType`: `CALCULATION_VIEW`
- Top-level **`businessLayerDefinitions`** with `factSources`, `attributes`, `measures`

Without these → `FailedToObtainObjectName` (payload is treated as a normal view/cube, not an AM).

```json
{
  "definitions": {
    "AM_ORDERS": {
      "kind": "entity",
      "@EndUserText.label": "Orders Analytic Model",
      "elements": {
        "ORDER_ID": { "@EndUserText.label": "Order ID" },
        "CUSTOMER_NAME": { "@EndUserText.label": "Customer Name" },
        "ORDER_DATE": { "@EndUserText.label": "Order Date" },
        "AMOUNT": {
          "@EndUserText.label": "Amount",
          "@AnalyticsDetails.measureType": { "#": "BASE" }
        }
      },
      "@ObjectModel.modelingPattern": { "#": "ANALYTICAL_CUBE" },
      "@ObjectModel.supportedCapabilities": [
        { "#": "ANALYTICAL_PROVIDER" },
        { "#": "_DWC_AM_EDITABLE_DIMENSION_NAMES" }
      ],
      "@DataWarehouse.editorType": { "#": "DWCQueryModelEditor" },
      "@DataWarehouse.hanaCatalog.viewType": { "#": "CALCULATION_VIEW" },
      "query": {
        "SELECT": {
          "from": { "ref": ["AV_ORDERS_FACT"], "as": "AV_ORDERS_FACT" },
          "columns": [
            { "ref": ["AV_ORDERS_FACT", "ORDER_ID"], "as": "ORDER_ID" },
            { "ref": ["AV_ORDERS_FACT", "CUSTOMER_NAME"], "as": "CUSTOMER_NAME" },
            { "ref": ["AV_ORDERS_FACT", "ORDER_DATE"], "as": "ORDER_DATE" },
            { "ref": ["AV_ORDERS_FACT", "AMOUNT"], "as": "AMOUNT" }
          ]
        }
      }
    }
  },
  "businessLayerDefinitions": {
    "AM_ORDERS": {
      "identifier": { "key": "AM_ORDERS" },
      "text": "Orders Analytic Model",
      "sourceModel": {
        "factSources": {
          "AV_ORDERS_FACT": {
            "text": "AV_ORDERS_FACT",
            "dataEntity": { "key": "AV_ORDERS_FACT" }
          }
        },
        "dimensionSources": {}
      },
      "exposedAssociations": {},
      "attributes": {
        "ORDER_ID": {
          "attributeType": "AnalyticModelAttributeType.FactSourceAttribute",
          "attributeMapping": { "AV_ORDERS_FACT": { "key": "ORDER_ID" } },
          "text": "Order ID",
          "duplicated": false
        },
        "CUSTOMER_NAME": {
          "attributeType": "AnalyticModelAttributeType.FactSourceAttribute",
          "attributeMapping": { "AV_ORDERS_FACT": { "key": "CUSTOMER_NAME" } },
          "text": "Customer Name",
          "duplicated": false
        },
        "ORDER_DATE": {
          "attributeType": "AnalyticModelAttributeType.FactSourceAttribute",
          "attributeMapping": { "AV_ORDERS_FACT": { "key": "ORDER_DATE" } },
          "text": "Order Date",
          "duplicated": false
        }
      },
      "measures": {
        "AMOUNT": {
          "measureType": "AnalyticModelMeasureType.FactSourceMeasure",
          "measureMapping": { "AV_ORDERS_FACT": { "key": "AMOUNT" } },
          "text": "Amount",
          "isAuxiliary": false
        }
      },
      "version": "1.7.0",
      "supportedCapabilities": {},
      "crossCalculations": {},
      "variables": {}
    }
  }
}
```

```bash
datasphere objects analytic-models create --space <ID> --file-path ./analytic-model.json
```

Dimension associations: extend `query.SELECT.mixin`, `elements` (associations + `@Analytics.navigationAttributeRef`), and `businessLayerDefinitions.sourceModel.dimensionSources` / attribute types `AnalyticModelAttributeType.DimensionSourceAttribute`. Always `read` an AM that already has dimensions before inventing this.

---

## E.4 `remote-tables`

**Dependencies:** connection must exist (`spaces connections …`).  
**Template:** always `objects remote-tables read` — payloads are connection-specific and often include `@cds.persistence.exists` / remote catalog metadata.

Do not invent remote-table CSN from scratch. Typical create flow: import via connection UI or clone a `read` result, then `create`/`update` in the target space with `--allow-missing-dependencies` only if intentional.

```bash
datasphere objects remote-tables create --space <ID> --file-path ./remote-table.json
```

---

## E.5 `er-models`

**Dependencies:** visualized tables/views must exist.  
**Template:** `objects er-models read`. Structure is dominated by `editorSettings` (diagram). Minimal hand-authored CSN is impractical — clone via `read`.

---

## E.6 Flows: `data-flows` / `replication-flows` / `transformation-flows`

**Dependencies:** all sources + target tables.  
**Template:** `objects <flow-type> read` of a working flow. Definitions are large (`editorSettings` / pipeline graphs).

```bash
datasphere objects data-flows create --space <ID> --file-path ./data-flow.json
datasphere objects replication-flows create --space <ID> --file-path ./replication-flow.json
datasphere objects transformation-flows create --space <ID> --file-path ./transformation-flow.json
```

Runtime control (run/pause/resume/logs) → [Chapter 8](../chapters/08-tasks-job-status.md), not `objects`.

---

## E.7 `task-chains`

**Dependencies:** objects the chain automates.  
**Definition** via `objects task-chains`; **execution** via `tasks`.  
**Template:** `objects task-chains read`.

```bash
datasphere objects task-chains create --space <ID> --file-path ./task-chain.json
```

---

## E.8 `data-access-controls`

**Dependencies:** permissions / criteria entity is part of the definition (export includes it).  
**Template:** `objects data-access-controls read`.  
When creating from a `read` file, keep the permissions entity definition or create it first.

```bash
datasphere objects data-access-controls create --space <ID> --file-path ./dac.json
```

---

## E.9 Business Builder: `business-entities` / `fact-models` / `consumption-models`

**Dependencies:** source data entities / nested models as documented for each type.  
These also rely on **`businessLayerDefinitions`** (and often specific editor markers).  
`FailedToObtainObjectName` means the payload lacks Business-Builder markers — **always start from `read`**.

```bash
datasphere objects business-entities create --space <ID> --file-path ./be.json
datasphere objects fact-models create --space <ID> --file-path ./fm.json
datasphere objects consumption-models create --space <ID> --file-path ./cm.json
```

> Prefer **Analytic Models** (E.3) for new SAC consumption; Fact/Consumption Models are legacy successors.

---

## E.10 `intelligent-lookups`

**Dependencies:** input + lookup entities.  
**Template:** `objects intelligent-lookups read`.

```bash
datasphere objects intelligent-lookups create --space <ID> --file-path ./il.json
```

---

## E.11 `contexts` / `types` / `ontologies` / `services`

Usually **not** created manually. Appear when importing remotes or content packages.  
If needed: `read` an existing object and reuse that shape. CLI 2026.14 exposes these types even when older PDF tables omit them.

---

## E.12 Troubleshooting create

| Error | Cause | Fix |
|---|---|---|
| `FailedToObtainObjectName` | Wrong/missing type markers for the CLI endpoint | Match E.0–E.3 markers; for AM include `businessLayerDefinitions` + `DWCQueryModelEditor` |
| BOM / `Unexpected token` | UTF-8 BOM in file | Write without BOM |
| Missing dependency | Source not in space / not deployed | Create & deploy sources first; or `--allow-missing-dependencies` |
| Validation messages | Incomplete semantics | Fix CSN or `--save-anyway` (still fix before prod) |

```bash
# Raise HTTP detail (scrub tokens before sharing)
$Env:LOG_LEVEL=4
datasphere objects <type> create --space <ID> --file-path ./obj.json
```
