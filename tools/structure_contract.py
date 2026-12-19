#!/usr/bin/env python3
"""The Bumblezone structure contract: hive_temple's declaration, template census
and pillar-processor values.

The upstream structure JSON, its `.nbt` template and its processor list are
read for *values* only. The template itself is ARR art (the port's provenance
gate forbids any jar byte), so this tool records its measured census - size,
block instances, entity and block-entity counts, palette names - and the port
regenerates its own temple layout from those values in `src/runtime.rs`.

Read from the cached jar:

* `data/the_bumblezone/worldgen/structure/hive_temple.json` - the declaration
  (`type`, `start_pool`, `size`, `start_height`, `biomes`, `step`, ...);
* `data/the_bumblezone/structure/hive_temple.nbt` - the template census;
* `data/the_bumblezone/worldgen/processor_list/hive_temple_processors.json` -
  the three `pillar_processor` rows (direction, length range, trigger);
* `data/the_bumblezone/tags/worldgen/biome/has_structure/hive_temple.json` -
  the biome tag values the structure names.

`--check` also verifies the authored 26.3 files this port ships
(`data/the_bumblezone/worldgen/structure/hive_temple.json` and the carried
`has_structure/hive_temple` tag) against the snapshot.

    python3 tools/structure_contract.py --write   # author the snapshot
    python3 tools/structure_contract.py --check   # snapshot vs jar vs tree

Exit 0 when they agree; 1 otherwise, 2 if the jar is missing.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN = ROOT.parent.parent
JAR = CAMPAIGN / "ports/_shared/licence-cache/the_bumblezone-7.17.3+1.21.1-neoforge.jar"
SNAPSHOT = ROOT / "tools/structure_contract.json"
STRUCTURE_ID = "the_bumblezone:hive_temple"
STRUCTURE_JSON = "data/the_bumblezone/worldgen/structure/hive_temple.json"
TEMPLATE_NBT = "data/the_bumblezone/structure/hive_temple.nbt"
PROCESSORS = "data/the_bumblezone/worldgen/processor_list/hive_temple_processors.json"
BIOME_TAG = "data/the_bumblezone/tags/worldgen/biome/has_structure/hive_temple.json"
AUTHORED_STRUCTURE = ROOT / STRUCTURE_JSON
AUTHORED_TAG = ROOT / BIOME_TAG


def read_nbt(raw: bytes) -> dict:
    """A minimal big-endian NBT reader for the template census (no dependency)."""
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    stream = io.BytesIO(raw)

    def take(fmt: str):
        size = struct.calcsize(fmt)
        return struct.unpack(fmt, stream.read(size))[0]

    def string() -> str:
        return stream.read(take(">H")).decode("utf-8")

    def payload(tag: int):
        if tag == 1:
            return take(">b")
        if tag == 2:
            return take(">h")
        if tag == 3:
            return take(">i")
        if tag == 4:
            return take(">q")
        if tag == 5:
            return take(">f")
        if tag == 6:
            return take(">d")
        if tag == 7:
            return list(stream.read(take(">i")))
        if tag == 8:
            return string()
        if tag == 9:
            item, count = take(">B"), take(">i")
            return [payload(item) for _ in range(count)]
        if tag == 10:
            out = {}
            while True:
                item = take(">B")
                if item == 0:
                    return out
                name = string()
                out[name] = payload(item)
        if tag == 11:
            return [take(">i") for _ in range(take(">i"))]
        if tag == 12:
            return [take(">q") for _ in range(take(">i"))]
        raise ValueError(f"unknown NBT tag {tag}")

    if take(">B") == 0:
        return {}
    string()
    return payload(10)


def jar_facts() -> dict:
    with zipfile.ZipFile(JAR) as archive:
        structure = json.loads(archive.read(STRUCTURE_JSON))
        tag = json.loads(archive.read(BIOME_TAG))
        processors = json.loads(archive.read(PROCESSORS))
        template = read_nbt(archive.read(TEMPLATE_NBT))
    palette = template["palette"]
    counts = Counter(block["state"] for block in template["blocks"])
    names: Counter = Counter()
    for index, count in counts.items():
        names[palette[index]["Name"]] += count
    pillars = [
        {
            "direction": row["direction"],
            "min": row["pillar_length"].get("min_inclusive"),
            "max": row["pillar_length"].get("max_inclusive"),
            "trigger": row["pillar_trigger_and_replacements"][0]["trigger"]["Name"],
        }
        for row in processors["processors"]
        if row.get("processor_type") == "the_bumblezone:pillar_processor"
    ]
    return {
        "jar_sha256": hashlib.sha256(JAR.read_bytes()).hexdigest(),
        "structure": {
            "id": STRUCTURE_ID,
            "type": structure["type"],
            "start_pool": structure["start_pool"],
            "size": structure["size"],
            "max_distance_from_center": structure["max_distance_from_center"],
            "biomes": structure["biomes"].lstrip("#"),
            "step": structure["step"],
            "project_start_to_heightmap": structure["project_start_to_heightmap"],
            "terrain_adaptation": structure["terrain_adaptation"],
            "liquid_settings": structure["liquid_settings"],
            "start_height_absolute": structure["start_height"]["absolute"],
            "use_expansion_hack": structure["use_expansion_hack"],
            "spawn_overrides": sorted(
                spawn["type"]
                for category in structure.get("spawn_overrides", {}).values()
                for spawn in category.get("spawns", [])
            ),
        },
        "template": {
            "id": STRUCTURE_ID,
            "size": template["size"],
            "blocks": len(template["blocks"]),
            "air": names.get("minecraft:air", 0),
            "block_entities": sum(1 for block in template["blocks"] if "nbt" in block),
            "entities": len(template.get("entities", [])),
            "palette": {name: count for name, count in sorted(names.items())},
        },
        "pillar_processors": pillars,
        "biome_tag": {
            "id": structure["biomes"].lstrip("#"),
            "values": tag["values"],
        },
    }


def authored_structure() -> dict:
    root = json.loads(AUTHORED_STRUCTURE.read_text())
    return {key: root.get(key) for key in (
        "type",
        "start_pool",
        "size",
        "max_distance_from_center",
        "biomes",
        "step",
        "project_start_to_heightmap",
        "terrain_adaptation",
        "liquid_settings",
        "start_height",
        "use_expansion_hack",
    )}


def authored_tag() -> dict:
    return json.loads(AUTHORED_TAG.read_text())


def write_snapshot() -> int:
    facts = jar_facts()
    facts["note"] = (
        "Authored from the cached jar by tools/structure_contract.py. VALUES "
        "ONLY: the structure declaration, the template's measured census, the "
        "pillar-processor rows and the biome tag values. The .nbt template is "
        "ARR art and is NOT carried; the port regenerates its own temple layout "
        "in src/runtime.rs. tools/gen_structure_data.py emits src/structure_data.rs."
    )
    SNAPSHOT.write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n")
    print(
        f"wrote {SNAPSHOT.relative_to(ROOT)}: {facts['structure']['id']} "
        f"{facts['structure']['type']}, template {facts['template']['size']} "
        f"{facts['template']['blocks']} blocks, {len(facts['pillar_processors'])} "
        f"pillar processors"
    )
    return 0


def check_tree() -> int:
    if not SNAPSHOT.is_file():
        print(f"FAIL {SNAPSHOT.relative_to(ROOT)}: missing", file=sys.stderr)
        return 1
    snapshot = json.loads(SNAPSHOT.read_text())
    try:
        facts = jar_facts()
    except Exception as exc:  # noqa: BLE001 - the message is the report
        print(f"FAIL jar: {exc}", file=sys.stderr)
        return 1
    problems = []
    for key, want in sorted(facts.items()):
        if snapshot.get(key) != want:
            problems.append(f"{key}: snapshot != jar")
    for key in sorted(snapshot):
        if key not in facts and key != "note":
            problems.append(f"{key}: snapshot key has no jar evidence")
    if AUTHORED_STRUCTURE.is_file():
        authored = authored_structure()
        declared = facts["structure"]
        pairs = {
            "type": (authored["type"], declared["type"]),
            "start_pool": (authored["start_pool"], declared["start_pool"]),
            "size": (authored["size"], declared["size"]),
            "max_distance_from_center": (
                authored["max_distance_from_center"],
                declared["max_distance_from_center"],
            ),
            "biomes": (authored["biomes"], "#" + declared["biomes"]),
            "step": (authored["step"], declared["step"]),
            "project_start_to_heightmap": (
                authored["project_start_to_heightmap"],
                declared["project_start_to_heightmap"],
            ),
            "terrain_adaptation": (
                authored["terrain_adaptation"],
                declared["terrain_adaptation"],
            ),
            "liquid_settings": (
                authored["liquid_settings"],
                declared["liquid_settings"],
            ),
            "start_height_absolute": (
                authored["start_height"]["absolute"],
                declared["start_height_absolute"],
            ),
            "use_expansion_hack": (
                authored["use_expansion_hack"],
                declared["use_expansion_hack"],
            ),
        }
        for field, (got, want) in pairs.items():
            if got != want:
                problems.append(f"authored structure {field}: {got!r} != jar {want!r}")
    else:
        problems.append(f"authored structure missing: {AUTHORED_STRUCTURE}")
    if AUTHORED_TAG.is_file():
        if authored_tag().get("values") != facts["biome_tag"]["values"]:
            problems.append("authored has_structure tag values != jar")
    else:
        problems.append(f"authored tag missing: {AUTHORED_TAG}")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}")
        print(f"structure contract FAILED: {len(problems)} problem(s)")
        return 1
    print(
        f"OK    jar/snapshot/tree agree on {facts['structure']['id']}: type "
        f"{facts['structure']['type']}, template {facts['template']['size']} "
        f"({facts['template']['blocks']} blocks, {facts['template']['air']} air), "
        f"{len(facts['pillar_processors'])} pillar processors, biome tag "
        f"{facts['biome_tag']['id']}; values only, no bytes"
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
