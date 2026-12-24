#!/usr/bin/env python3
"""The Bumblezone 0.1.4 climate/effects contract: the nine biome files' values.

The upstream biome JSON is ARR (`LICENSE_ASSETS.txt`), so no jar byte is
carried. This tool reads only *values* from the nine
`data/the_bumblezone/worldgen/biome/*.json` files in the cached jar - the
climate fields (`temperature`, `downfall`, `has_precipitation`), every effect
colour the 26.3 decoder reads (`sky_color`, `fog_color`, `water_color`,
`water_fog_color`, `foliage_color`, `grass_color`) and the `spawn_costs`
overlay - and writes `tools/attribute_contract.json`. The 26.3 decoder is
`horizon-client-render/src/biome.rs::BiomeInfo::from_json`: it reads
`temperature`/`downfall` at the top level, `effects.{water,foliage,grass}_color`,
the `minecraft:visual/{sky,fog,water_fog}_color` attributes and the
`spawn_costs` object inside the `natural_mob_spawns` argument.

`tools/gen_attribute_data.py` turns the snapshot into `src/attribute_data.rs`
(the readout's compiled table) and `tools/gen_biomes.py` emits the same values
into our own 26.3-shape biome JSON.

    python3 tools/attribute_contract.py --write   # author the snapshot
    python3 tools/attribute_contract.py --check   # snapshot vs jar (exit 1 on drift)

Exit 0 when the snapshot and the jar agree; 1 otherwise, 2 if the jar is missing.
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
SNAPSHOT = ROOT / "tools/attribute_contract.json"
BIOME_DIR = "data/the_bumblezone/worldgen/biome/"
# The effect colours, keyed by the snapshot's short name.
EFFECT_COLOURS = {
    "sky": "sky_color",
    "fog": "fog_color",
    "water": "water_color",
    "water_fog": "water_fog_color",
    "foliage": "foliage_color",
    "grass": "grass_color",
}
COST_FIELDS = ("energy_budget", "charge")


def jar_facts() -> dict:
    with zipfile.ZipFile(JAR) as archive:
        names = sorted(
            n for n in archive.namelist()
            if n.startswith(BIOME_DIR) and n.endswith(".json")
        )
        biomes = {}
        for name in names:
            stem = name[len(BIOME_DIR):-5]
            root = json.loads(archive.read(name))
            effects = root.get("effects", {})
            costs = root.get("spawn_costs", {})
            biomes[stem] = {
                "temperature": root["temperature"],
                "downfall": root["downfall"],
                "has_precipitation": root["has_precipitation"],
                **{short: effects.get(key) for short, key in EFFECT_COLOURS.items()},
                "spawn_costs": {
                    entity: {field: costs[entity][field] for field in COST_FIELDS}
                    for entity in sorted(costs)
                },
            }
    if len(biomes) != 9:
        raise RuntimeError(f"expected nine biome files, found {len(biomes)}")
    return {
        "jar_sha256": hashlib.sha256(JAR.read_bytes()).hexdigest(),
        "biome_count": len(biomes),
        "biomes": biomes,
    }


def write_snapshot() -> int:
    facts = jar_facts()
    facts["note"] = (
        "Authored from the cached jar's nine data/the_bumblezone/worldgen/biome/"
        "*.json files by tools/attribute_contract.py. VALUES ONLY (climate, "
        "effect colours, spawn costs): no jar byte is copied. "
        "tools/gen_attribute_data.py emits typed Rust; tools/gen_biomes.py emits "
        "the 26.3 codec shape; tools/check_provenance.py proves zero bytes."
    )
    SNAPSHOT.write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n")
    total = sum(len(b["spawn_costs"]) for b in facts["biomes"].values())
    print(
        f"wrote {SNAPSHOT.relative_to(ROOT)}: {len(facts['biomes'])} biomes, "
        f"{total} spawn-cost entries"
    )
    return 0


def check_tree() -> int:
    if not SNAPSHOT.is_file():
        print(f"FAIL {SNAPSHOT.relative_to(ROOT)}: missing", file=sys.stderr)
        return 1
    snapshot = json.loads(SNAPSHOT.read_text())
    try:
        facts = jar_facts()
    except Exception as exc:
        print(f"FAIL jar: {exc}", file=sys.stderr)
        return 1
    problems = []
    for key, want in sorted(facts.items()):
        if snapshot.get(key) != want:
            problems.append(f"{key}: snapshot != jar ({want!r})")
    for key in sorted(snapshot):
        if key not in facts and key != "note":
            problems.append(f"{key}: snapshot key has no jar evidence")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}")
        print(f"attribute contract FAILED: {len(problems)} problem(s)")
        return 1
    total = sum(len(b["spawn_costs"]) for b in facts["biomes"].values())
    print(
        f"OK    jar/snapshot agree on {facts['biome_count']} biomes, "
        f"{len(EFFECT_COLOURS)} effect colours, {total} spawn-cost entries; "
        f"values only, no bytes"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not JAR.is_file():
        print(f"missing jar: {JAR}", file=sys.stderr)
        return 2
    if args.write:
        return write_snapshot()
    return check_tree()


if __name__ == "__main__":
    raise SystemExit(main())
