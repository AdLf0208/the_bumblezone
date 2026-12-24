#!/usr/bin/env python3
"""The Bumblezone structure contract: every carried structure's declaration,
template census and biome tag.

The upstream structure JSONs, their `.nbt` templates, pools and processor lists
are read for *values* only. The templates themselves are ARR art (the port's
provenance gate forbids any jar byte), so this tool records each primary
template's measured census - size, block instances, entity and block-entity
counts, palette names - and the port regenerates its own layout from those
values in `src/runtime.rs`.

Read from the cached jar, for every structure the jar declares:

* `data/the_bumblezone/worldgen/structure/<id>.json` - the declaration;
* `data/the_bumblezone/worldgen/template_pool/<start pool>.json` - the
  element locations, i.e. every template the start can name;
* `data/the_bumblezone/structure/<primary>.nbt` - the template census;
* `data/the_bumblezone/tags/worldgen/biome/<tag>.json` - the biome tag the
  declaration names (several declarations may share one tag, e.g. the six
  `sempiternal_sanctum_*` rows on `has_structure/sempiternal_sanctums`);
* `data/the_bumblezone/worldgen/processor_list/hive_temple_processors.json` -
  the three `pillar_processor` rows (hive_temple's temple layout).

`--check` also verifies the authored 26.3 files this port ships for every
structure (`data/the_bumblezone/worldgen/structure/<id>.json` and the carried
`has_structure` tag) against the snapshot and that no authored structure
file is stale.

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
PILLAR_PROCESSORS = "data/the_bumblezone/worldgen/processor_list/hive_temple_processors.json"

# Every structure declaration the jar ships is carried: the list is read from
# the jar itself (never from a mod name), so a new declaration cannot be missed.
def structure_ids(archive: zipfile.ZipFile) -> list[str]:
    prefix = "data/the_bumblezone/worldgen/structure/"
    return [
        name.rsplit("/", 1)[1][:-5]
        for name in sorted(archive.namelist())
        if name.startswith(prefix) and name.endswith(".json")
    ]

# The declaration fields the authored 26.3 JSON mirrors. `spawn_overrides` and
# the jar's custom keys are recorded in the snapshot but not authored: their
# entities (the_bumblezone:honey_slime) are not ported and the game has no
# decoder for the custom keys. `start_height` is authored too, from its own
# snapshot field (absolute, or a uniform min/max range).
AUTHORED_FIELDS = [
    "type",
    "start_pool",
    "size",
    "max_distance_from_center",
    "biomes",
    "step",
    "project_start_to_heightmap",
    "terrain_adaptation",
    "liquid_settings",
    "use_expansion_hack",
]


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


def census(raw: bytes, template_id: str) -> dict:
    """The measured census of one `.nbt` template: size and block mix."""
    template = read_nbt(raw)
    palette = template["palette"]
    counts = Counter(block["state"] for block in template["blocks"])
    names: Counter = Counter()
    for index, count in counts.items():
        names[palette[index]["Name"]] += count
    return {
        "id": template_id,
        "size": template["size"],
        "blocks": len(template["blocks"]),
        "air": names.get("minecraft:air", 0),
        "block_entities": sum(1 for block in template["blocks"] if "nbt" in block),
        "entities": len(template.get("entities", [])),
        "palette": {name: count for name, count in sorted(names.items())},
    }


def template_path(location: str) -> str:
    """A template location as its jar path: `ns:path` -> `data/ns/structure/path.nbt`."""
    namespace, path = location.split(":", 1)
    return f"data/{namespace}/structure/{path}.nbt"


def pool_elements(archive: zipfile.ZipFile, pool: str) -> list[dict]:
    """One start pool's elements: weight and the template it names."""
    path = f"data/the_bumblezone/worldgen/template_pool/{pool}.json"
    data = json.loads(archive.read(path))
    rows = []
    for element in data.get("elements", []):
        inner = element.get("element", {})
        rows.append(
            {
                "weight": element.get("weight", 1),
                "location": inner.get("location"),
                "processors": inner.get("processors"),
                "projection": inner.get("projection"),
                "element_type": inner.get("element_type"),
            }
        )
    return rows


def jar_facts() -> dict:
    with zipfile.ZipFile(JAR) as archive:
        structures = []
        for short in structure_ids(archive):
            declaration = json.loads(
                archive.read(f"data/the_bumblezone/worldgen/structure/{short}.json")
            )
            tag_id = declaration["biomes"].lstrip("#").split(":", 1)[1]
            tag = json.loads(
                archive.read(f"data/the_bumblezone/tags/worldgen/biome/{tag_id}.json")
            )
            pool = declaration["start_pool"].split(":", 1)[1]
            elements = pool_elements(archive, pool)
            # The primary template is the start pool's heaviest element.
            primary = max(elements, key=lambda row: row["weight"])["location"]
            locations = sorted({row["location"] for row in elements})
            record = {
                "id": f"the_bumblezone:{short}",
                "start_pool": declaration["start_pool"],
                "declaration": {
                    key: value
                    for key, value in sorted(declaration.items())
                    if key not in ("spawn_overrides", "start_height")
                },
                "start_height": declaration["start_height"],
                "spawn_overrides": sorted(
                    spawn["type"]
                    for category in declaration.get("spawn_overrides", {}).values()
                    for spawn in category.get("spawns", [])
                ),
                "templates": [f"{location}.nbt" for location in locations],
                "template": census(
                    archive.read(template_path(primary)),
                    primary,
                ),
                "biome_tag": {
                    "id": declaration["biomes"].lstrip("#"),
                    "values": tag["values"],
                },
            }
            structures.append(record)
        pillars = [
            {
                "direction": row["direction"],
                "min": row["pillar_length"].get("min_inclusive"),
                "max": row["pillar_length"].get("max_inclusive"),
                "trigger": row["pillar_trigger_and_replacements"][0]["trigger"]["Name"],
            }
            for row in json.loads(archive.read(PILLAR_PROCESSORS))["processors"]
            if row.get("processor_type") == "the_bumblezone:pillar_processor"
        ]
    return {
        "jar_sha256": hashlib.sha256(JAR.read_bytes()).hexdigest(),
        "pillar_processors": pillars,
        "structures": structures,
    }


def authored_structure(short: str) -> dict:
    path = ROOT / f"data/the_bumblezone/worldgen/structure/{short}.json"
    return json.loads(path.read_text())


def authored_tag(rel: str) -> dict:
    path = ROOT / "data/the_bumblezone/tags/worldgen/biome" / rel
    return json.loads(path.read_text())


def write_snapshot() -> int:
    facts = jar_facts()
    facts["note"] = (
        "Authored from the cached jar by tools/structure_contract.py. VALUES "
        "ONLY: each carried structure's declaration, its start pool's template "
        "list, the primary template's measured census and its biome tag "
        "values, plus hive_temple's pillar-processor rows. The .nbt templates "
        "are ARR art and are NOT carried; the port regenerates its own layouts "
        "in src/runtime.rs. tools/gen_structure_data.py emits "
        "src/structure_data.rs and the authored data files."
    )
    SNAPSHOT.write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n")
    print(
        f"wrote {SNAPSHOT.relative_to(ROOT)}: {len(facts['structures'])} structures, "
        f"{len(facts['pillar_processors'])} pillar processors"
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
    by_id = {row["id"]: row for row in facts["structures"]}
    for structure_id, declared in sorted(by_id.items()):
        short = structure_id.split(":", 1)[1]
        try:
            authored = authored_structure(short)
        except FileNotFoundError:
            problems.append(f"authored structure missing: {short}.json")
            continue
        for field in AUTHORED_FIELDS:
            want = declared["declaration"].get(field)
            if field not in declared["declaration"] and field not in authored:
                continue
            got = authored.get(field)
            if got != want:
                problems.append(f"authored {short}.json {field}: {got!r} != jar {want!r}")
        if authored.get("start_height") != declared["start_height"]:
            problems.append(
                f"authored {short}.json start_height != jar {declared['start_height']!r}"
            )
        tag_rel = declared["biome_tag"]["id"].split(":", 1)[1] + ".json"
        try:
            tag = authored_tag(tag_rel)
        except FileNotFoundError:
            problems.append(f"authored tag missing: {tag_rel}")
            continue
        if tag.get("values") != declared["biome_tag"]["values"]:
            problems.append(f"authored {tag_rel} values != jar")
    carried = {f"{row['id'].split(':', 1)[1]}.json" for row in facts["structures"]}
    tree = ROOT / "data/the_bumblezone/worldgen/structure"
    for path in sorted(tree.glob("*.json")):
        if path.name not in carried:
            problems.append(f"stale authored structure file: {path.name}")
    carried_tags = {
        row["biome_tag"]["id"].rsplit("/", 1)[-1] + ".json" for row in facts["structures"]
    }
    tree = ROOT / "data/the_bumblezone/tags/worldgen/biome/has_structure"
    for path in sorted(tree.glob("*.json")):
        if path.name not in carried_tags:
            problems.append(f"stale authored has_structure tag: {path.name}")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}")
        print(f"structure contract FAILED: {len(problems)} problem(s)")
        return 1
    print(
        f"OK    jar/snapshot/tree agree on {len(facts['structures'])} structures: "
        + ", ".join(
            f"{row['id'].split(':', 1)[1]} {row['template']['size']} "
            f"({row['template']['blocks']} blocks)"
            for row in facts["structures"]
        )
        + f"; {len(facts['pillar_processors'])} pillar processors; values only, no bytes"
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
