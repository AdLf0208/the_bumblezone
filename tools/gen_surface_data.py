#!/usr/bin/env python3
"""Generate the Bumblezone's surface data from the jar values.

`tools/surface_contract.json` carries the jar's `surface_rule` as values (read
by `tools/surface_contract.py`). This tool writes our own 26.3-shape files from
those values - no jar byte - and the flat Rust mirror the unit tests read:

    data/the_bumblezone/worldgen/material_rule/bz_surface_rule.json
    data/the_bumblezone/worldgen/noise_settings/bz_noise_settings.json
    src/surface_data.rs

The noise settings are our own minimal 26.3 settings: the jar's noise block,
sea level, default block and legacy flag, the carried surface rule, and the
router's eight fields as the carried zeros (the surface stage samples no router
field; the port's Rust terrain already implements `final_density`). The jar's
`default_fluid` is `the_bumblezone:sugar_water_block`, which this port does not
carry; `minecraft:water` stands in because no fluid is placed - the aquifer is
disabled and the noise fill never runs for a mod terrain.

The Rust mirror is a flat post-order list: every node holds indices into
`NODES` (`Sequence`) or `CONDITIONS` (`Condition`), so the generated file is
plain data and the test's evaluator is a short walk. `--check` re-renders every
file and also re-evaluates the flat form against the tree over a context grid,
which proves the flattening kept the rule's semantics.

    python3 tools/gen_surface_data.py           # write everything
    python3 tools/gen_surface_data.py --check   # assert the tree matches
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "tools/surface_contract.json"
PACK = ROOT / "data/the_bumblezone/worldgen_pack"
RULE_OUT = PACK / "data/the_bumblezone/worldgen/material_rule/bz_surface_rule.json"
SETTINGS_OUT = PACK / "data/the_bumblezone/worldgen/noise_settings/bz_noise_settings.json"
# The biomes the registered source names, as the content root already carries
# them: the staged generator resolves its biome source and the material rule's
# biome conditions against this pack's own biome set, so the pack repeats them.
BIOME_SRC = ROOT / "data/the_bumblezone/worldgen/biome"
BIOME_OUT = PACK / "data/the_bumblezone/worldgen/biome"
RUST = ROOT / "src/surface_data.rs"

BIOMES = [
    "the_bumblezone:hive_pillar",
    "the_bumblezone:hive_wall",
    "the_bumblezone:pollinated_fields",
    "the_bumblezone:pollinated_pillar",
    "the_bumblezone:sugar_water_floor",
    "the_bumblezone:crystal_canyon",
    "the_bumblezone:floral_meadow",
    "the_bumblezone:howling_constructs",
    "the_bumblezone:bumbling_beepartments",
]
ROUTER_FIELDS = [
    "temperature",
    "vegetation",
    "continents",
    "erosion",
    "depth",
    "ridges",
    "chunk_surface_level",
    "final_density",
]


# ----- the flat mirror -----


def compile_rule(rule: dict) -> tuple[list[dict], list[dict], int]:
    """One post-order node list, one condition list, and the root index."""
    conditions: list[dict] = []
    nodes: list[dict] = []

    def condition(value: dict) -> int:
        kind = value["type"]
        if kind == "minecraft:not":
            child = condition(value["invert"])
            row = {"kind": "Not", "child": child}
        elif kind == "minecraft:biome":
            row = {"kind": "Biome", "names": list(value["biome_is"])}
        elif kind == "minecraft:y_above":
            row = {
                "kind": "YAbove",
                "anchor": value["anchor"],
                "surface_depth_multiplier": value["surface_depth_multiplier"],
                "add_stone_depth": value["add_stone_depth"],
            }
        elif kind == "minecraft:stone_depth":
            row = {
                "kind": "StoneDepth",
                "offset": value["offset"],
                "add_surface_depth": value["add_surface_depth"],
                "secondary_depth_range": value["secondary_depth_range"],
                "ceiling": value["surface_type"] == "ceiling",
            }
        else:
            raise ValueError(f"unsupported condition {kind}")
        conditions.append(row)
        return len(conditions) - 1

    def node(value: dict) -> int:
        kind = value["type"]
        if kind == "minecraft:block":
            row = {"kind": "Block", "material": state_text(value["result_state"])}
        elif kind == "minecraft:condition":
            condition_index = condition(value["if_true"])
            child = node(value["then_run"])
            row = {"kind": "Condition", "condition": condition_index, "then_run": child}
        elif kind == "minecraft:sequence":
            children = [node(child) for child in value["sequence"]]
            row = {"kind": "Sequence", "children": children}
        else:
            raise ValueError(f"unsupported rule {kind}")
        nodes.append(row)
        return len(nodes) - 1

    root = node(rule)
    return nodes, conditions, root


def state_text(value: dict) -> str:
    properties = value.get("properties") or {}
    if not properties:
        return value["id"]
    inner = ",".join(f"{key}={properties[key]}" for key in sorted(properties))
    return f"{value['id']}[{inner}]"


def anchor_value(anchor: dict, min_y: int) -> int:
    if "above_bottom" in anchor:
        return min_y + anchor["above_bottom"]
    if "absolute" in anchor:
        return anchor["absolute"]
    raise ValueError(f"unsupported anchor {anchor}")


# ----- the two evaluators: the tree, and the flat mirror -----


def evaluate_tree(rule: dict, context: dict) -> str | None:
    kind = rule["type"]
    if kind == "minecraft:block":
        return state_text(rule["result_state"])
    if kind == "minecraft:sequence":
        for child in rule["sequence"]:
            answer = evaluate_tree(child, context)
            if answer is not None:
                return answer
        return None
    if kind == "minecraft:condition":
        if test_condition(rule["if_true"], context):
            return evaluate_tree(rule["then_run"], context)
        return None
    raise ValueError(kind)


def test_condition(condition: dict, context: dict) -> bool:
    kind = condition["type"]
    if kind == "minecraft:biome":
        return context["biome"] in condition["biome_is"]
    if kind == "minecraft:y_above":
        y = context["y"] + (context["stone_above"] if condition["add_stone_depth"] else 0)
        return y >= anchor_value(condition["anchor"], context["min_y"]) + (
            context["depth"] * condition["surface_depth_multiplier"]
        )
    if kind == "minecraft:stone_depth":
        stone = context["stone_below"] if condition["surface_type"] == "ceiling" else context["stone_above"]
        surface = context["depth"] if condition["add_surface_depth"] else 0
        span = condition["secondary_depth_range"]
        secondary = 0 if span == 0 else int(((context["secondary"] + 1.0) / 2.0) * span)
        return stone <= 1 + condition["offset"] + surface + secondary
    if kind == "minecraft:not":
        return not test_condition(condition["invert"], context)
    raise ValueError(kind)


def evaluate_flat(nodes: list[dict], conditions: list[dict], index: int, context: dict) -> str | None:
    node = nodes[index]
    if node["kind"] == "Block":
        return node["material"]
    if node["kind"] == "Sequence":
        for child in node["children"]:
            answer = evaluate_flat(nodes, conditions, child, context)
            if answer is not None:
                return answer
        return None
    if node["kind"] == "Condition":
        if test_flat_condition(conditions[node["condition"]], conditions, context):
            return evaluate_flat(nodes, conditions, node["then_run"], context)
        return None
    raise ValueError(node["kind"])


def test_flat_condition(condition: dict, conditions: list[dict], context: dict) -> bool:
    kind = condition["kind"]
    if kind == "Biome":
        return context["biome"] in condition["names"]
    if kind == "YAbove":
        y = context["y"] + (context["stone_above"] if condition["add_stone_depth"] else 0)
        return y >= anchor_value(condition["anchor"], context["min_y"]) + (
            context["depth"] * condition["surface_depth_multiplier"]
        )
    if kind == "StoneDepth":
        stone = context["stone_below"] if condition["ceiling"] else context["stone_above"]
        surface = context["depth"] if condition["add_surface_depth"] else 0
        span = condition["secondary_depth_range"]
        secondary = 0 if span == 0 else int(((context["secondary"] + 1.0) / 2.0) * span)
        return stone <= 1 + condition["offset"] + surface + secondary
    if kind == "Not":
        return not test_flat_condition(conditions[condition["child"]], conditions, context)
    raise ValueError(kind)


def flattening_problems(rule: dict) -> list[str]:
    """The flat form must answer exactly what the tree answers, over a grid."""
    nodes, conditions, root = compile_rule(rule)
    problems = []
    checked = 0
    for biome in [*BIOMES, "minecraft:plains"]:
        for y in [0, 10, 30, 41, 42, 60, 99, 100, 101, 120, 126, 149, 150, 200, 231, 250, 255]:
            for depth in range(0, 7):
                for stone_above in range(0, 13):
                    for stone_below in [0, 1, 25]:
                        for secondary in [-1.0, -0.5, 0.0, 0.5, 1.0]:
                            context = {
                                "biome": biome,
                                "y": y,
                                "depth": depth,
                                "stone_above": stone_above,
                                "stone_below": stone_below,
                                "secondary": secondary,
                                "min_y": 0,
                            }
                            want = evaluate_tree(rule, context)
                            got = evaluate_flat(nodes, conditions, root, context)
                            checked += 1
                            if got != want:
                                problems.append(
                                    f"flat {got!r} != tree {want!r} at {context}"
                                )
                                return problems
    print(f"OK    the flat mirror answers the tree in {checked} contexts")
    return problems


# ----- the authored files -----


def rule_file(contract: dict) -> bytes:
    return (json.dumps(contract["surface_rule"], indent=2) + "\n").encode()


def settings_file(contract: dict) -> bytes:
    settings = {
        "sea_level": contract["sea_level"],
        "disable_mob_generation": False,
        "legacy_random_source": contract["legacy_random_source"],
        "default_block": contract["default_block"],
        "default_fluid": "minecraft:water",
        "noise": {
            "min_y": contract["noise"]["min_y"],
            "height": contract["noise"]["height"],
            "size_horizontal": 1,
            "size_vertical": 1,
        },
        "noise_router": {field: 0 for field in ROUTER_FIELDS},
        "material_rule": contract["material_rule"],
    }
    return (json.dumps(settings, indent=2) + "\n").encode()


def rust_file(contract: dict) -> bytes:
    nodes, conditions, root = compile_rule(contract["surface_rule"])
    lines = [
        "//! The jar's surface rule, compiled to a flat node list by",
        "//! `tools/gen_surface_data.py` from `tools/surface_contract.json` (values only;",
        "//! no jar byte). Test-only: the game applies the authored 26.3 material rule;",
        "//! this mirror pins its semantics in the unit tests.",
        "//! Do not edit by hand: `python3 tools/gen_surface_data.py --check` is the gate.",
        "",
        "/// One material condition, in the 26.3 shape.",
        "#[rustfmt::skip]",
        "pub enum Condition {",
        "    /// `minecraft:biome`: the position is one of these biomes.",
        "    Biome(&'static [&'static str]),",
        "    /// `minecraft:y_above`.",
        "    YAbove {",
        "        /// The anchor resolved against the level's min_y 0 (the jar uses",
        "        /// `above_bottom` only).",
        "        anchor: i32,",
        "        surface_depth_multiplier: i32,",
        "        add_stone_depth: bool,",
        "    },",
        "    /// `minecraft:stone_depth`.",
        "    StoneDepth {",
        "        offset: i32,",
        "        add_surface_depth: bool,",
        "        secondary_depth_range: i32,",
        "        ceiling: bool,",
        "    },",
        "    /// `minecraft:not`: the index of the inverted condition in `CONDITIONS`.",
        "    Not(usize),",
        "}",
        "",
        "/// One material rule node; children are indices into `NODES`.",
        "#[rustfmt::skip]",
        "pub enum Node {",
        "    Block(&'static str),",
        "    Sequence(&'static [usize]),",
        "    Condition { condition: usize, then_run: usize },",
        "}",
        "",
        "/// Every condition in the rule, in post-order.",
        "#[rustfmt::skip]",
        "pub const CONDITIONS: &[Condition] = &[",
    ]
    for row in conditions:
        kind = row["kind"]
        if kind == "Biome":
            names = ", ".join(f'"{name}"' for name in row["names"])
            lines.append(f"    Condition::Biome(&[{names}]),")
        elif kind == "YAbove":
            lines.append(
                "    Condition::YAbove { "
                f"anchor: {anchor_value(row['anchor'], 0)}, "
                f"surface_depth_multiplier: {row['surface_depth_multiplier']}, "
                f"add_stone_depth: {str(row['add_stone_depth']).lower()} }},"
            )
        elif kind == "StoneDepth":
            lines.append(
                "    Condition::StoneDepth { "
                f"offset: {row['offset']}, "
                f"add_surface_depth: {str(row['add_surface_depth']).lower()}, "
                f"secondary_depth_range: {row['secondary_depth_range']}, "
                f"ceiling: {str(row['ceiling']).lower()} }},"
            )
        elif kind == "Not":
            lines.append(f"    Condition::Not({row['child']}),")
    lines += ["];", "", "/// Every rule node, in post-order.", "#[rustfmt::skip]", "pub const NODES: &[Node] = &["]
    for row in nodes:
        kind = row["kind"]
        if kind == "Block":
            lines.append(f'    Node::Block("{row["material"]}"),')
        elif kind == "Sequence":
            children = ", ".join(str(child) for child in row["children"])
            lines.append(f"    Node::Sequence(&[{children}]),")
        elif kind == "Condition":
            lines.append(
                "    Node::Condition { "
                f"condition: {row['condition']}, then_run: {row['then_run']} }},"
            )
    lines += ["];", "", f"/// The rule's root node index.\npub const ROOT: usize = {root};", ""]
    return "\n".join(lines).encode()


def render(contract: dict) -> dict[Path, bytes]:
    files = {
        RULE_OUT: rule_file(contract),
        SETTINGS_OUT: settings_file(contract),
        RUST: rust_file(contract),
    }
    for source in sorted(BIOME_SRC.glob("*.json")):
        files[BIOME_OUT / source.name] = source.read_bytes()
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    contract = json.loads(CONTRACT.read_text())
    problems = flattening_problems(contract["surface_rule"])
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        return 1
    want = render(contract)
    if args.check:
        for path, data in want.items():
            if not path.is_file() or path.read_bytes() != data:
                problems.append(f"{path.relative_to(ROOT)}: tree bytes differ from generator output")
        if problems:
            for problem in problems:
                print(f"FAIL {problem}", file=sys.stderr)
            return 1
        print(
            f"OK    {len(want)} surface files match the generator "
            f"({sum(len(data) for data in want.values())} bytes)"
        )
        return 0
    for path, data in want.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        print(f"wrote {path.relative_to(ROOT)} ({len(data)} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
