#!/usr/bin/env python3
"""Regenerate the nine Bumblezone biome definitions in the 26.3 codec shape.

The upstream biome JSON is ARR (`LICENSE_ASSETS.txt`), so no jar byte is carried.
This tool reads only *values* from `tools/biome_contract.json` (climate, colours,
sound), `tools/spawner_contract.json` (the nine `spawners` objects) and
`tools/attribute_contract.json` (the same climate/colours re-read independently,
plus the `spawn_costs` overlay), and writes our own 26.3-shape
`data/the_bumblezone/worldgen/biome/*.json` files: the shape the game's
`BiomeInfo::from_json` decoder reads (measured in the pin provider, see
`evidence/the_bumblezone/spawner-decoder-gate.log`). The spawner translation
keeps the jar's weight and both count bounds via the 26.3 range count shape;
the spawn-cost overlay keeps each entity's energy budget and charge inside the
`natural_mob_spawns` argument where 26.3 reads it. The carvers stay empty (the
jar declares none); the feature steps hold only the placed features the port
actually installs (`CARRIED_BIOME_PLACED`, from `tools/feature_contract.json`):
`hive_pillar` step 0's `beehive_beeswax_boundaries`, `floral_meadow` step 0's
`carvable_wax_roads`, `bumbling_beepartments` step 0's
`glistering_honey_crystal_ceiling_bands`, `howling_constructs` step 0's
`wax_and_stone_surface_bands`, `pollinated_fields` / `pollinated_pillar` step
0's `pollinated_caves`, `pollinated_fields` step 4's `pollinated_surface_thin`,
`pollinated_pillar` step 4's `pollinated_surface_thick`, `web_wall` in
step 5 of all nine biomes, `web_ceiling_middle` in bumbling_beepartments step
5, and the sticky honey residue placed features in step 6 of the eight biomes
whose jar step 6 names them (`sticky_honey_residue_feature`, plus
`sticky_honey_residue_common` in crystal_canyon and
`sticky_honey_residue_common_ceiling` / `_floor` in howling_constructs). Both
data roots the port keeps mirrored (`data/` and the bundled `worldgen_pack`)
are written and checked.

    python3 tools/gen_biomes.py           # write the files
    python3 tools/gen_biomes.py --check   # assert the tree matches this generator
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "tools/biome_contract.json"
SPAWNERS = ROOT / "tools/spawner_contract.json"
ATTRIBUTES = ROOT / "tools/attribute_contract.json"
FEATURES = ROOT / "tools/feature_contract.json"
OUT = ROOT / "data/the_bumblezone/worldgen/biome"
PACK_OUT = ROOT / "data/the_bumblezone/worldgen_pack/data/the_bumblezone/worldgen/biome"
STEPS = 7  # vanilla biome.features has 7 decoration steps
# The jar's step entries this port actually installs, per biome: only the
# placed features whose configured type the port registers (see
# tools/gen_feature_data.py CARRIED). Every other step entry stays out.
CARRIED_BIOME_PLACED = {
    "hive_pillar": (
        "the_bumblezone:beehive_beeswax_boundaries",
        "the_bumblezone:web_wall",
        "the_bumblezone:web_bridge_lower",
        "the_bumblezone:web_bridge_upper",
        "the_bumblezone:honey_crystals_uncommon",
        "the_bumblezone:sticky_honey_residue_feature",
    ),
    "hive_wall": (
        "the_bumblezone:web_wall",
        "the_bumblezone:web_bridge_lower",
        "the_bumblezone:web_bridge_upper",
        "the_bumblezone:honey_crystals_common",
        "the_bumblezone:sticky_honey_residue_feature",
    ),
    "floral_meadow": (
        "the_bumblezone:carvable_wax_roads",
        "the_bumblezone:web_wall",
    ),
    "bumbling_beepartments": (
        "the_bumblezone:glistering_honey_crystal_ceiling_bands",
        "the_bumblezone:web_wall",
        "the_bumblezone:web_ceiling_middle",
        "the_bumblezone:sticky_honey_residue_feature",
    ),
    "howling_constructs": (
        "the_bumblezone:wax_and_stone_surface_bands",
        "the_bumblezone:web_wall",
        "the_bumblezone:honey_crystals_rare",
        "the_bumblezone:sticky_honey_residue_feature",
        "the_bumblezone:sticky_honey_residue_common_ceiling",
        "the_bumblezone:sticky_honey_residue_common_floor",
    ),
    "pollinated_fields": (
        "the_bumblezone:pollinated_caves",
        "the_bumblezone:pollinated_surface_thin",
        "the_bumblezone:web_wall",
        "the_bumblezone:honey_crystals_rare",
        "the_bumblezone:sticky_honey_residue_feature",
    ),
    "pollinated_pillar": (
        "the_bumblezone:pollinated_caves",
        "the_bumblezone:pollinated_surface_thick",
        "the_bumblezone:web_wall",
        "the_bumblezone:honey_crystals_rare",
        "the_bumblezone:sticky_honey_residue_feature",
    ),
    "sugar_water_floor": (
        "the_bumblezone:web_wall",
        "the_bumblezone:web_bridge_lower",
        "the_bumblezone:web_bridge_upper",
        "the_bumblezone:honey_crystals_rare",
        "the_bumblezone:sticky_honey_residue_feature",
    ),
    "crystal_canyon": (
        "the_bumblezone:web_wall",
        "the_bumblezone:web_bridge_lower",
        "the_bumblezone:web_bridge_upper",
        "the_bumblezone:honey_crystals_super_common",
        "the_bumblezone:honey_crystals_common",
        "the_bumblezone:sticky_honey_residue_feature",
        "the_bumblezone:sticky_honey_residue_common",
    ),
}


def colour(value: int) -> str:
    return f"#{value & 0xFFFFFF:06x}"


def spawns_by_category(entries: dict) -> dict:
    """Translate one biome's jar `spawners` object into the 26.3 attribute value.

    The jar's `minCount`/`maxCount` become `count: {min_inclusive, max_inclusive}`
    so neither bound is lost; `weight` and `type` are carried verbatim as values.
    All eight categories are declared, mirroring the vanilla/twilightforest shape.
    """
    return {
        category: [
            {
                "type": entry["type"],
                "weight": entry["weight"],
                "count": {
                    "min_inclusive": entry["minCount"],
                    "max_inclusive": entry["maxCount"],
                },
            }
            for entry in entries[category]
        ]
        for category in (
            "ambient", "axolotls", "creature", "misc", "monster",
            "underground_water_creature", "water_ambient", "water_creature",
        )
    }


def spawn_costs(attributes: dict) -> dict:
    """The jar's `spawn_costs` overlay in the 26.3 `natural_mob_spawns` shape."""
    return {
        entity: {
            "energy_budget": cost["energy_budget"],
            "charge": cost["charge"],
        }
        for entity, cost in sorted(attributes["spawn_costs"].items())
    }


def definition(values: dict, spawners: dict, attributes: dict, features: list) -> dict:
    return {
        "attributes": {
            "minecraft:gameplay/natural_mob_spawns": {
                "argument": {
                    "spawns_by_category": spawns_by_category(spawners),
                    "spawn_costs": spawn_costs(attributes),
                },
                "modifier": "overlay",
            },
            "minecraft:gameplay/creature_world_gen_spawn_probability": values["creature_spawn_probability"],
            "minecraft:visual/sky_color": colour(values["sky"]),
            "minecraft:visual/fog_color": colour(values["fog"]),
            "minecraft:visual/water_fog_color": colour(values["water_fog"]),
        },
        # A list, not an object: the generator's carver decoder treats a single
        # object as one carver definition and demands its `type` field.
        "carvers": [],
        "downfall": values["downfall"],
        "effects": {
            "ambient_sound": values["ambient_sound"],
            "foliage_color": colour(values["foliage"]),
            "grass_color": colour(values["grass"]),
            "water_color": colour(values["water"]),
        },
        "features": features,
        "has_precipitation": values["has_precipitation"],
        "temperature": values["temperature"],
    }


def render(values: dict, spawners: dict, attributes: dict, features: list) -> bytes:
    return (
        json.dumps(
            definition(values, spawners, attributes, features), indent=2, sort_keys=True
        )
        + "\n"
    ).encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    contract = json.loads(CONTRACT.read_text())
    spawn_contract = json.loads(SPAWNERS.read_text())
    attribute_contract = json.loads(ATTRIBUTES.read_text())
    feature_contract = json.loads(FEATURES.read_text())
    biomes = spawn_contract["biomes"]
    if set(biomes) != set(contract["biomes"]):
        print("FAIL spawner snapshot biomes != biome contract biomes", file=sys.stderr)
        return 1
    attributes = attribute_contract["biomes"]
    if set(attributes) != set(contract["biomes"]):
        print("FAIL attribute snapshot biomes != biome contract biomes", file=sys.stderr)
        return 1
    # Two independent readings of the same jar files must agree on every value
    # both snapshots carry; a drift means one tool read a stale or wrong jar.
    shared = (
        "temperature", "downfall", "has_precipitation",
        "sky", "fog", "water", "water_fog", "foliage", "grass",
    )
    problems = []
    for name, values in contract["biomes"].items():
        for key in shared:
            if values[key] != attributes[name][key]:
                problems.append(
                    f"{name}.{key}: biome contract {values[key]!r} != "
                    f"attribute contract {attributes[name][key]!r}"
                )
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        return 1
    # The carried feature steps: a placed id goes into the jar step that names
    # it, and only there.
    steps = {}
    for name, placed in CARRIED_BIOME_PLACED.items():
        rows = [[] for _ in range(STEPS)]
        jar_steps = feature_contract["biomes"][name]["steps"]
        for feature in placed:
            found = [step for step, list_ in enumerate(jar_steps) if feature in list_]
            if not found:
                print(
                    f"FAIL {feature} is not in the jar's {name} feature steps",
                    file=sys.stderr,
                )
                return 1
            for step in found:
                if step >= STEPS:
                    print(
                        f"FAIL {feature} sits in jar step {step}, past the {STEPS} authored steps",
                        file=sys.stderr,
                    )
                    return 1
                rows[step].append(feature)
        steps[name] = rows
    empty = [[] for _ in range(STEPS)]
    want = {
        f"{name}.json": render(
            values, biomes[name], attributes[name], steps.get(name, empty)
        )
        for name, values in contract["biomes"].items()
    }
    if args.check:
        problems = []
        for root in (OUT, PACK_OUT):
            actual = {p.name: p.read_bytes() for p in root.glob("*.json")} if root.is_dir() else {}
            if set(actual) != set(want):
                problems.append(f"files: tree {root.relative_to(ROOT)} {sorted(actual)} != contract {sorted(want)}")
            for name, data in want.items():
                if actual.get(name) != data:
                    problems.append(f"{root.relative_to(ROOT)}/{name}: tree bytes differ from generator output")
        if problems:
            for p in problems:
                print(f"FAIL {p}", file=sys.stderr)
            return 1
        print(f"OK    {len(want)} biome files match the generator in both data roots ({sum(map(len, want.values()))} bytes)")
        return 0
    for root in (OUT, PACK_OUT):
        root.mkdir(parents=True, exist_ok=True)
        for name, data in sorted(want.items()):
            (root / name).write_bytes(data)
    print(f"wrote {len(want)} biome files to {OUT.relative_to(ROOT)} and {PACK_OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
