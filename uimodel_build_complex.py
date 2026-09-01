"""Build a complete sap.cdw.querybuilder uiModel for T1_GV_SALES_COMPLEX (4-join chain)."""

from __future__ import annotations

import copy
import json
import uuid
from pathlib import Path
from typing import Any

HARVEST = (
    Path(__file__).resolve().parent.parent / "Test2" / "C_flows" / "_harvest_tf_c1_join.json"
)
OUTPUT_NAME = "T1_GV_SALES_COMPLEX"
OUTPUT_LABEL = "Complex Sales Graphical View (CLI Test)"

# Columns projected by the inner nested SELECT in build_T1_GV_SALES_COMPLEX.py
INNER_COLUMNS = [
    "VBELN",
    "POSNR",
    "KUNNR",
    "NAME1",
    "LAND1",
    "ORT01",
    "BRANCHE",
    "VKORG",
    "VTEXT",
    "MATNR",
    "MAKTX",
    "MATKL",
    "AUDAT",
    "MENGE",
    "NETWR",
    "WAERK",
    "SRC_SYSTEM",
]

# Final view elements (formulas live in query outer SELECT, not uiModel canvas)
OUTPUT_COLUMNS = [
    "VBELN",
    "POSNR",
    "KUNNR",
    "CUSTOMER_NAME",
    "CUSTOMER_COUNTRY",
    "CUSTOMER_CITY",
    "VKORG",
    "SALES_ORG_NAME",
    "MATNR",
    "MATERIAL_TEXT",
    "MATERIAL_SEGMENT",
    "AUDAT",
    "MENGE",
    "NETWR",
    "WAERK",
    "UNIT_PRICE",
    "NET_AMOUNT_EUR",
    "DOC_NET_TOTAL",
    "ITEM_SHARE_PCT",
    "ABC_CLASS",
    "DQ_MISSING_COUNTRY",
    "DQ_MISSING_NAME",
    "DQ_SCORE",
    "SRC_SYSTEM",
]

# (entity_name, label, columns, join_key_col, left_mapping_source_entity, left_mapping_source_col)
JOIN_CHAIN = [
    (
        "T1_STG_CUSTOMER",
        "T1 Staging Customer",
        ["KUNNR", "NAME1", "LAND1", "ORT01", "BRANCHE"],
        "KUNNR",
        "T1_STG_ORDER_HDR",
        "KUNNR",
    ),
    (
        "T1_STG_MATERIAL",
        "T1 Staging Material",
        ["MATNR", "MAKTX", "MATKL"],
        "MATNR",
        "T1_STG_ORDER_ITM",
        "MATNR",
    ),
    (
        "T1_STG_SALES_ORG",
        "T1 Staging Sales Org",
        ["VKORG", "VTEXT"],
        "VKORG",
        "T1_STG_ORDER_HDR",
        "VKORG",
    ),
]


def _id() -> str:
    return str(uuid.uuid4())


def _load_harvest_uimodel(harvest_path: Path = HARVEST) -> dict[str, Any]:
    data = json.loads(harvest_path.read_text(encoding="utf-8"))
    cfg = data["transformationflows"]["T2_TF_C1_JOIN"]["contents"]["processes"]["viewtransform1"][
        "metadata"
    ]["config"]
    return json.loads(cfg["editorSettings"]["uiModel"])


def _find_key(contents: dict[str, Any], class_def: str, name: str | None = None) -> str:
    for key, value in contents.items():
        if value.get("classDefinition") != class_def:
            continue
        if name is None or value.get("name") == name:
            return key
    raise KeyError(f"{class_def} {name!r} not found")


def _entity_element_key(contents: dict[str, Any], entity_key: str, column: str) -> str:
    for key, stub in contents[entity_key]["elements"].items():
        if stub.get("name") == column:
            return key
    raise KeyError(f"column {column!r} not on entity {entity_key}")


def _clone_element_object(
    contents: dict[str, Any],
    old_key: str,
    id_map: dict[str, str],
    *,
    keep_successor: bool = False,
    successor_overrides: dict[str, str] | None = None,
) -> str:
    if old_key in id_map:
        return id_map[old_key]

    template = contents[old_key]
    new_key = _id()
    id_map[old_key] = new_key
    cloned = copy.deepcopy(template)

    if keep_successor and "successorElement" in cloned:
        old_succ = cloned["successorElement"]
        if successor_overrides and old_succ in successor_overrides:
            cloned["successorElement"] = successor_overrides[old_succ]
        else:
            cloned["successorElement"] = _clone_element_object(
                contents,
                old_succ,
                id_map,
                keep_successor=True,
                successor_overrides=successor_overrides,
            )
    else:
        cloned.pop("successorElement", None)

    contents[new_key] = cloned
    return new_key


def _clone_join_graph(
    contents: dict[str, Any],
    template_join_key: str,
    *,
    name: str,
    left_input: str,
    right_input: str,
    successor_node: str | None,
    mapping_source_key: str,
    mapping_target_key: str,
    link_projection: bool,
) -> str:
    """Clone Join 1 element/mapping/successorElement graph with fresh UUIDs."""
    template = contents[template_join_key]
    join_key = _id()
    id_map: dict[str, str] = {}

    successor_overrides: dict[str, str] | None = None
    if link_projection:
        proj_key = template["successorNode"]
        proj_elements = contents[proj_key]["elements"]
        proj_by_name = {stub["name"]: ek for ek, stub in proj_elements.items()}
        successor_overrides = {}
        for old_ek, stub in template["elements"].items():
            proj_ek = proj_by_name.get(stub["name"])
            if proj_ek is not None:
                successor_overrides[contents[old_ek].get("successorElement", "")] = proj_ek

    new_elements: dict[str, dict[str, str]] = {}
    for old_ek, stub in template["elements"].items():
        new_ek = _clone_element_object(
            contents,
            old_ek,
            id_map,
            keep_successor=link_projection,
            successor_overrides=successor_overrides,
        )
        new_elements[new_ek] = copy.deepcopy(stub)

    mapping_key = _id()
    contents[mapping_key] = {
        "classDefinition": "sap.cdw.commonmodel.ElementMapping",
        "source": mapping_source_key,
        "target": mapping_target_key,
    }

    join_node = copy.deepcopy(template)
    join_node.update(
        {
            "name": name,
            "leftInput": left_input,
            "rightInput": right_input,
            "elements": new_elements,
            "mappings": {mapping_key: {}},
        }
    )
    if successor_node:
        join_node["successorNode"] = successor_node
    else:
        join_node.pop("successorNode", None)

    contents[join_key] = join_node
    return join_key


def _element_template(contents: dict[str, Any]) -> dict[str, Any]:
    hdr_key = _find_key(contents, "sap.cdw.querybuilder.Entity", "T1_STG_ORDER_HDR")
    sample_key = next(iter(contents[hdr_key]["elements"]))
    return copy.deepcopy(contents[sample_key])


def _add_element(
    contents: dict[str, Any],
    name: str,
    *,
    template: dict[str, Any] | None = None,
    successor_element: str | None = None,
    **overrides: Any,
) -> str:
    key = _id()
    elem = copy.deepcopy(template or {"classDefinition": "sap.cdw.querybuilder.Element", "name": name})
    elem["name"] = name
    elem["newName"] = name
    elem.update(overrides)
    if successor_element:
        elem["successorElement"] = successor_element
    else:
        elem.pop("successorElement", None)
    contents[key] = elem
    return key


def _create_entity(
    contents: dict[str, Any],
    *,
    name: str,
    label: str,
    columns: list[str],
    successor_node: str,
    join_key_column: str,
    join_right_element_keys: list[str],
    element_template: dict[str, Any],
) -> str:
    entity_key = _id()
    elements: dict[str, dict[str, str]] = {}
    right_iter = iter(join_right_element_keys)

    for column in columns:
        successor = None
        if column == join_key_column:
            try:
                successor = next(right_iter)
            except StopIteration:
                successor = join_right_element_keys[-1] if join_right_element_keys else None

        elem_key = _add_element(
            contents,
            column,
            template=element_template,
            successor_element=successor,
            label=column,
            indexOrder=len(elements),
        )
        elements[elem_key] = {"name": column}

    hdr_entity = _find_key(contents, "sap.cdw.querybuilder.Entity", "T1_STG_ORDER_HDR")
    template_entity = contents[hdr_entity]
    entity_node = copy.deepcopy(template_entity)
    entity_node.update(
        {
            "name": name,
            "label": label,
            "elements": elements,
            "successorNode": successor_node,
            "deploymentDate": 0,
            "#objectStatus": "1",
        }
    )
    contents[entity_key] = entity_node
    return entity_key


def _add_diagram_symbols(
    contents: dict[str, Any],
    diagram_key: str,
    *,
    entity_key: str,
    entity_name: str,
    join_key: str,
    index: int,
) -> None:
    ent_sym_key = _id()
    join_sym_key = _id()
    assoc_left_key = _id()
    assoc_right_key = _id()
    y = 25 - index * 105
    x_offset = index * 98

    contents[ent_sym_key] = {
        "classDefinition": "sap.cdw.querybuilder.ui.EntitySymbol",
        "_height": 55,
        "name": f"Entity Symbol {index + 3}",
        "x": -270.99999940395355,
        "y": y,
        "width": 160,
        "displayName": f"Entity Symbol {index + 3}",
        "object": entity_key,
    }
    contents[join_sym_key] = {
        "classDefinition": "sap.cdw.querybuilder.ui.JoinSymbol",
        "font": 'bold 11px "72","72full",Arial,Helvetica,sans-serif',
        "x": -41.00000059604645 + x_offset,
        "y": -32.39446450088687,
        "object": join_key,
    }
    contents[assoc_left_key] = {
        "classDefinition": "sap.cdw.querybuilder.ui.AssociationSymbol",
        "points": f"{-110 + x_offset},-11 -76,-11 -76,-11 {-41 + x_offset},-11",
        "contentOffsetX": 5,
        "contentOffsetY": 5,
        "object": join_key,
    }
    contents[assoc_right_key] = {
        "classDefinition": "sap.cdw.querybuilder.ui.AssociationSymbol",
        "isLeftInput": False,
        "points": (
            f"-110.99999940395355,{y + 27.5} -76,{y + 27.5} -76,-21 {-41 + x_offset},-21"
        ),
        "contentOffsetX": 5,
        "contentOffsetY": 5,
        "object": join_key,
    }

    diagram = contents[diagram_key]
    diagram.setdefault("symbols", {})
    diagram["symbols"][ent_sym_key] = {"name": f"Entity Symbol {index + 3}"}
    diagram["symbols"][join_sym_key] = {}
    diagram["symbols"][assoc_left_key] = {}
    diagram["symbols"][assoc_right_key] = {}


def _sync_projection_elements(contents: dict[str, Any], proj_key: str) -> None:
    """Ensure projection carries all inner-query pass-through columns."""
    proj = contents[proj_key]
    existing = {stub["name"] for stub in proj["elements"].values()}
    element_template = _element_template(contents)
    proj_element_by_name = {
        contents[ek]["name"]: ek for ek in proj["elements"] if ek in contents
    }

    for column in INNER_COLUMNS:
        if column in existing:
            continue
        pred_key = None
        for candidate in ("VBELN", "KUNNR", "VKORG", "MATNR", "NETWR", "SRC_SYSTEM"):
            if candidate in proj_element_by_name:
                pred_key = proj_element_by_name[candidate]
                break
        elem_key = _add_element(
            contents,
            column,
            template=element_template,
            label=column,
            indexOrder=len(proj["elements"]),
        )
        if pred_key and "successorElement" in contents[pred_key]:
            contents[pred_key]["successorElement"] = elem_key
        proj["elements"][elem_key] = {"name": column}
        proj_element_by_name[column] = elem_key
        existing.add(column)


def _sync_output_elements(contents: dict[str, Any], out_key: str, proj_key: str) -> None:
    """Output stubs mirror final view elements; formulas remain query-only."""
    out = contents[out_key]
    proj_by_name = {stub["name"]: ek for ek, stub in contents[proj_key]["elements"].items()}
    element_template = _element_template(contents)
    out_element_by_name = {stub["name"]: ek for ek, stub in out["elements"].items()}

    # Map inner names to output names where the outer SELECT renames them.
    inner_to_output = {
        "NAME1": "CUSTOMER_NAME",
        "LAND1": "CUSTOMER_COUNTRY",
        "ORT01": "CUSTOMER_CITY",
        "VTEXT": "SALES_ORG_NAME",
        "MAKTX": "MATERIAL_TEXT",
    }

    for column in OUTPUT_COLUMNS:
        if column in out_element_by_name:
            continue
        source_name = next(
            (inner for inner, outer in inner_to_output.items() if outer == column),
            column,
        )
        pred_proj_key = proj_by_name.get(source_name)
        elem_key = _add_element(
            contents,
            column,
            template=element_template,
            label=column,
            indexOrder=len(out["elements"]),
        )
        if pred_proj_key and pred_proj_key in contents and "successorElement" in contents[pred_proj_key]:
            contents[pred_proj_key]["successorElement"] = elem_key
        out["elements"][elem_key] = {"name": column}
        out_element_by_name[column] = elem_key


def _rename_model(ui: dict[str, Any], *, output_name: str, output_label: str) -> None:
    contents = ui["contents"]
    model_key = _find_key(contents, "sap.cdw.querybuilder.Model")
    model = contents[model_key]
    out_key = model["output"]
    contents[out_key]["name"] = output_name
    model["name"] = output_name
    model["label"] = output_label
    model["nodes"][out_key]["name"] = output_name


def build_complex_uimodel_dict(harvest_path: Path = HARVEST) -> dict[str, Any]:
    ui = _load_harvest_uimodel(harvest_path)
    ui = copy.deepcopy(ui)
    contents: dict[str, Any] = ui["contents"]

    _rename_model(ui, output_name=OUTPUT_NAME, output_label=OUTPUT_LABEL)

    model_key = _find_key(contents, "sap.cdw.querybuilder.Model")
    model = contents[model_key]
    diagram_key = next(iter(model["diagrams"]))

    join1_key = _find_key(contents, "sap.cdw.querybuilder.Join", "Join 1")
    proj_key = contents[join1_key]["successorNode"]
    out_key = contents[proj_key]["successorNode"]

    join_keys = [join1_key]
    prev_join_key = join1_key
    element_template = _element_template(contents)

    for idx, (entity_name, entity_label, columns, join_col, left_entity, left_col) in enumerate(
        JOIN_CHAIN, start=2
    ):
        is_last = idx == len(JOIN_CHAIN) + 1
        left_entity_key = _find_key(contents, "sap.cdw.querybuilder.Entity", left_entity)
        mapping_source = _entity_element_key(contents, left_entity_key, left_col)

        join_key = _clone_join_graph(
            contents,
            join1_key,
            name=f"Join {idx}",
            left_input=prev_join_key,
            right_input="",
            successor_node=proj_key if is_last else None,
            mapping_source_key=mapping_source,
            mapping_target_key="",
            link_projection=is_last,
        )

        right_element_keys = list(contents[join_key]["elements"].keys())[8:]
        entity_key = _create_entity(
            contents,
            name=entity_name,
            label=entity_label,
            columns=columns,
            successor_node=join_key,
            join_key_column=join_col,
            join_right_element_keys=right_element_keys,
            element_template=element_template,
        )
        contents[join_key]["rightInput"] = entity_key
        mapping_target = _entity_element_key(contents, entity_key, join_col)
        mapping_key = next(iter(contents[join_key]["mappings"]))
        contents[mapping_key]["target"] = mapping_target

        model["nodes"][entity_key] = {"name": entity_name}
        model["nodes"][join_key] = {"name": f"Join {idx}"}
        _add_diagram_symbols(
            contents,
            diagram_key,
            entity_key=entity_key,
            entity_name=entity_name,
            join_key=join_key,
            index=idx - 1,
        )

        contents[prev_join_key]["successorNode"] = join_key
        join_keys.append(join_key)
        prev_join_key = join_key

    contents[join_keys[-1]]["successorNode"] = proj_key
    _sync_projection_elements(contents, proj_key)
    _sync_output_elements(contents, out_key, proj_key)

    for value in contents.values():
        if value.get("classDefinition") == "sap.cdw.querybuilder.ui.RenameSymbol":
            value["x"] = value.get("x", 57) + len(JOIN_CHAIN) * 98
        if value.get("classDefinition") == "sap.cdw.querybuilder.ui.OutputSymbol":
            value["x"] = value.get("x", 155) + len(JOIN_CHAIN) * 98

    return ui


def build_complex_uimodel(harvest_path: Path = HARVEST) -> str:
    return json.dumps(build_complex_uimodel_dict(harvest_path), ensure_ascii=False)


def _validate_joins(ui: dict[str, Any]) -> dict[str, tuple[int, int]]:
    contents = ui["contents"]
    stats: dict[str, tuple[int, int]] = {}
    for value in contents.values():
        if value.get("classDefinition") != "sap.cdw.querybuilder.Join":
            continue
        name = value.get("name", "")
        if name in {"Join 2", "Join 3", "Join 4"}:
            stats[name] = (len(value.get("elements", {})), len(value.get("mappings", {})))
    return stats


if __name__ == "__main__":
    ui = build_complex_uimodel_dict()
    stats = _validate_joins(ui)
    for join_name, (elem_count, map_count) in sorted(stats.items()):
        assert elem_count > 0, f"{join_name} has no elements"
        assert map_count > 0, f"{join_name} has no mappings"
        print(f"{join_name}: elements={elem_count}, mappings={map_count}")
    print(f"OK — built uiModel for {OUTPUT_NAME} ({len(ui['contents'])} objects)")
