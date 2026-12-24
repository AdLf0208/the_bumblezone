#!/usr/bin/env python3
"""The Bumblezone surface contract: the jar's `surface_rule` over the terrain.

The jar's `bz_noise_settings.json` carries an inline `surface_rule`: a vanilla
material-rule tree (sequence / condition / block) whose conditions are
`biome`, `y_above`, `stone_depth` and `not`. This tool reads it as *values*
(never copies a byte), converts it to the 26.3 shape, and records it:

* `data/the_bumblezone/worldgen/noise_settings/bz_noise_settings.json` - the
  noise block, sea level, default block/fluid and legacy flag;
* the `surface_rule` tree itself - every condition's parameters and every
  `result_state`.

Two 1.21.1 -> 26.3 differences are carried by the conversion, not hidden:

* a block result is `{"Name", "Properties"}` in 1.21.1 and
  `{"id", "properties"}` in 26.3;
* 1.21.1's `stone_depth` has an `add_surface_secondary_depth` flag; the 26.3
  codec has no such field and always adds the secondary depth when
  `secondary_depth_range` is non-zero. A node with the flag false is therefore
  carried with `secondary_depth_range` 0, which is what the flag meant.

`--check` re-reads the jar and verifies the snapshot, the authored 26.3
material-rule file and noise-settings file against it:

    python3 tools/surface_contract.py --write   # author the snapshot from the jar
    python3 tools/surface_contract.py --check   # snapshot vs jar vs the authored data

Exit 0 when they agree; 1 otherwise; 2 if the jar is missing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN = ROOT.parent.parent
JAR = CAMPAIGN / "ports/_shared/licence-cache/the_bumblezone-7.17.3+1.21.1-neoforge.jar"
SNAPSHOT = ROOT / "tools/surface_contract.json"
BASE = "data/the_bumblezone/"
NOISE_SETTINGS = BASE + "worldgen/noise_settings/bz_noise_settings.json"

RULE_ID = "the_bumblezone:bz_surface_rule"
PACK = ROOT / "data/the_bumblezone/worldgen_pack/data/the_bumblezone/worldgen"
AUTHORED_RULE = PACK / f"material_rule/{RULE_ID.split(':')[1]}.json"
AUTHORED_SETTINGS = PACK / "noise_settings/bz_noise_settings.json"
BLOCK_DECLARATIONS = ROOT / "data/the_bumblezone/horizon/block"
RUST = ROOT / "src/surface_data.rs"

# The 26.3 router's eight fields (the jar's 1.21.1 router has fifteen, and its
# final_density names a carried density function). The surface stage samples no
# router field, so the authored router carries the jar's own zeros for the
# fields it has and zero for final_density too: the port's Rust terrain already
# implements final_density and the noise fill never runs for a mod terrain.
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


def state(state: dict) -> dict:
    """One declared block state in 26.3's shape (the codec's full form)."""
    out = {"id": state["Name"]}
    properties = state.get("Properties") or {}
    if properties:
        out["properties"] = dict(sorted(properties.items()))
    return out


def state_text(value: dict) -> str:
    """`id` or `id[k=v,...]`: the material as the rule declares it."""
    properties = value.get("properties") or {}
    if not properties:
        return value["id"]
    inner = ",".join(f"{key}={properties[key]}" for key in sorted(properties))
    return f"{value['id']}[{inner}]"


def convert_condition(condition: dict) -> dict:
    kind = condition["type"]
    if kind == "minecraft:stone_depth":
        # The 26.3 codec has no add_surface_secondary_depth: the secondary
        # depth is always added when its range is non-zero. A false flag is
        # carried as range 0, which is exactly what it meant.
        return {
            "type": kind,
            "offset": condition["offset"],
            "add_surface_depth": condition["add_surface_depth"],
            "secondary_depth_range": (
                condition["secondary_depth_range"]
                if condition.get("add_surface_secondary_depth")
                else 0
            ),
            "surface_type": condition["surface_type"],
        }
    if kind == "minecraft:y_above":
        return {
            "type": kind,
            "anchor": condition["anchor"],
            "surface_depth_multiplier": condition["surface_depth_multiplier"],
            "add_stone_depth": condition["add_stone_depth"],
        }
    if kind == "minecraft:biome":
        return {"type": kind, "biome_is": list(condition["biome_is"])}
    if kind == "minecraft:not":
        return {"type": kind, "invert": convert_condition(condition["invert"])}
    raise ValueError(f"unsupported surface condition type {kind}")


def convert(node: dict) -> dict:
    kind = node["type"]
    if kind == "minecraft:block":
        return {"type": kind, "result_state": state(node["result_state"])}
    if kind == "minecraft:sequence":
        return {"type": kind, "sequence": [convert(child) for child in node["sequence"]]}
    if kind == "minecraft:condition":
        return {
            "type": kind,
            "if_true": convert_condition(node["if_true"]),
            "then_run": convert(node["then_run"]),
        }
    raise ValueError(f"unsupported surface rule type {kind}")


def materials(node: dict) -> list[str]:
    """Every declared material state in the tree, unique and sorted."""
    found: set[str] = set()

    def walk(value: dict) -> None:
        if value.get("type") == "minecraft:block":
            found.add(state_text(value["result_state"]))
        for key in ("sequence",):
            for child in value.get(key, []):
                walk(child)
        for key in ("then_run",):
            if key in value:
                walk(value[key])

    walk(node)
    return sorted(found)


def condition_counts(node: dict) -> dict[str, int]:
    counts: dict[str, int] = {}

    def bump(kind: str) -> None:
        counts[kind] = counts.get(kind, 0) + 1

    def condition(value: dict) -> None:
        bump(value["type"])
        if value["type"] == "minecraft:not":
            condition(value["invert"])

    def walk(value: dict) -> None:
        if value["type"] == "minecraft:condition":
            condition(value["if_true"])
            walk(value["then_run"])
        elif value["type"] == "minecraft:sequence":
            for child in value["sequence"]:
                walk(child)

    walk(node)
    return dict(sorted(counts.items()))


def jar_facts() -> dict:
    with zipfile.ZipFile(JAR) as archive:
        settings = json.loads(archive.read(NOISE_SETTINGS))
    rule = convert(settings["surface_rule"])
    return {
        "jar_sha256": hashlib.sha256(JAR.read_bytes()).hexdigest(),
        "noise_settings": "the_bumblezone:bz_noise_settings",
        "material_rule": RULE_ID,
        "noise": {
            "min_y": settings["noise"]["min_y"],
            "height": settings["noise"]["height"],
        },
        "default_block": settings["default_block"]["Name"],
        "default_fluid": settings["default_fluid"]["Name"],
        "sea_level": settings["sea_level"],
        "legacy_random_source": settings["legacy_random_source"],
        "surface_rule": rule,
        "materials": materials(rule),
        "condition_types": condition_counts(rule),
    }


def write_snapshot() -> int:
    facts = jar_facts()
    facts["note"] = (
        "Authored from the cached jar's bz_noise_settings surface_rule by "
        "tools/surface_contract.py (values only: no jar byte is copied). The tree is "
        "the jar's rule in 26.3 shape: a block result is {\"id\",\"properties\"} "
        "and a stone_depth node whose 1.21.1 add_surface_secondary_depth is "
        "false carries secondary_depth_range 0, the 26.3 codec having no such "
        "flag."
    )
    ordered = {"note": facts.pop("note"), **dict(sorted(facts.items()))}
    SNAPSHOT.write_text(json.dumps(ordered, indent=2, sort_keys=False) + "\n")
    print(f"wrote {SNAPSHOT.relative_to(ROOT)}")
    return 0


def authored_rule_problems(snapshot: dict) -> list[str]:
    if not AUTHORED_RULE.is_file():
        return [f"missing {AUTHORED_RULE.relative_to(ROOT)}"]
    tree = json.loads(AUTHORED_RULE.read_text())
    if tree != snapshot["surface_rule"]:
        return [f"{AUTHORED_RULE.relative_to(ROOT)}: tree != the jar's converted surface_rule"]
    return []


def authored_settings_problems(snapshot: dict) -> list[str]:
    if not AUTHORED_SETTINGS.is_file():
        return [f"missing {AUTHORED_SETTINGS.relative_to(ROOT)}"]
    settings = json.loads(AUTHORED_SETTINGS.read_text())
    problems = []
    if settings.get("material_rule") != snapshot["material_rule"]:
        problems.append(
            f"noise settings material_rule {settings.get('material_rule')!r} != {snapshot['material_rule']!r}"
        )
    if settings.get("noise") is None or {
        field: settings["noise"].get(field) for field in ("min_y", "height")
    } != snapshot["noise"]:
        problems.append(f"noise settings noise {settings.get('noise')!r} != jar {snapshot['noise']!r}")
    if settings.get("sea_level") != snapshot["sea_level"]:
        problems.append(
            f"noise settings sea_level {settings.get('sea_level')!r} != jar {snapshot['sea_level']!r}"
        )
    if settings.get("default_block") != snapshot["default_block"]:
        problems.append(
            f"noise settings default_block {settings.get('default_block')!r} != jar {snapshot['default_block']!r}"
        )
    if settings.get("legacy_random_source") != snapshot["legacy_random_source"]:
        problems.append(
            f"noise settings legacy_random_source {settings.get('legacy_random_source')!r} != jar {snapshot['legacy_random_source']!r}"
        )
    router = settings.get("noise_router") or {}
    missing = [field for field in ROUTER_FIELDS if field not in router]
    if missing:
        problems.append(f"noise router is missing {missing}")
    non_zero = [field for field, value in router.items() if value != 0]
    if non_zero:
        problems.append(f"noise router fields are not the carried zeros: {non_zero}")
    return problems


def rust_problems(snapshot: dict) -> list[str]:
    """The generated mirror names every material and condition of the jar's tree."""
    if not RUST.is_file():
        return [f"missing {RUST.relative_to(ROOT)}"]
    text = RUST.read_text()
    problems = []
    for material in snapshot["materials"]:
        if f'"{material}"' not in text:
            problems.append(f"{RUST.relative_to(ROOT)}: material {material} missing")
    for kind, count in snapshot["condition_types"].items():
        variant = {
            "minecraft:biome": "Biome",
            "minecraft:y_above": "YAbove",
            "minecraft:stone_depth": "StoneDepth",
            "minecraft:not": "Not",
        }[kind]
        if text.count(f"Condition::{variant}") < count:
            problems.append(
                f"{RUST.relative_to(ROOT)}: fewer than {count} Condition::{variant} nodes"
            )
    return problems


def block_declaration_problems(snapshot: dict) -> list[str]:
    """Every mod material is a content block, and its states cover the jar's.

    The rule can only decode and paint a block the package registers. A
    declaration's own state properties must also hold every value the jar's
    blockstate file names (read as values only; no asset byte is carried).
    """
    problems = []
    blocks = sorted(
        {material.split("[")[0] for material in snapshot["materials"] if material.startswith("the_bumblezone:")}
    )
    with zipfile.ZipFile(JAR) as archive:
        for block in blocks:
            path = block.split(":")[1]
            declaration = BLOCK_DECLARATIONS / f"{path}.json"
            if not declaration.is_file():
                problems.append(f"missing block declaration {declaration.relative_to(ROOT)}")
                continue
            declared = json.loads(declaration.read_text()).get("state_properties", {})
            entry = f"assets/the_bumblezone/blockstates/{path}.json"
            try:
                blockstate = json.loads(archive.read(entry))
            except KeyError:
                continue
            properties: dict[str, set[str]] = {}
            for key in blockstate.get("variants", {}):
                for part in key.split(","):
                    if not part:
                        continue
                    name, _, value = part.partition("=")
                    properties.setdefault(name, set()).add(value)
            for name, values in sorted(properties.items()):
                declared_values = declared.get(name, {}).get("values", [])
                missing = sorted(value for value in values if value not in declared_values)
                if missing:
                    problems.append(
                        f"{block} declaration lacks {name} values {missing} the jar's blockstate names"
                    )
    return problems


def check() -> int:
    snapshot = json.loads(SNAPSHOT.read_text())
    note = snapshot.pop("note", None)
    facts = jar_facts()
    problems = [
        f"{key}: snapshot {snapshot.get(key)!r} != jar {want!r}"
        for key, want in facts.items()
        if snapshot.get(key) != want
    ]
    problems += authored_rule_problems({**snapshot, "material_rule": facts["material_rule"]})
    problems += authored_settings_problems({**snapshot, "material_rule": facts["material_rule"]})
    problems += block_declaration_problems(snapshot)
    problems += rust_problems(snapshot)
    if problems:
        for problem in problems:
            print(f"FAIL  {problem}")
        return 1
    print(
        f"OK    snapshot/jar agree on {len(facts)} surface keys "
        f"({len(snapshot['materials'])} materials, {sum(snapshot['condition_types'].values())} "
        f"conditions); the authored rule, noise settings and Rust mirror carry them "
        f"({'note kept' if note else 'no note'})"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true", help="author the snapshot from the jar")
    group.add_argument("--check", action="store_true", help="snapshot vs jar vs the authored data")
    args = parser.parse_args()
    if not JAR.is_file():
        print(f"missing jar: {JAR}", file=sys.stderr)
        return 2
    return write_snapshot() if args.write else check()


if __name__ == "__main__":
    sys.exit(main())
