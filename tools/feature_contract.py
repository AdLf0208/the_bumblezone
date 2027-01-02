#!/usr/bin/env python3
"""Read the jar's biome carvers and feature steps into a value contract.

The upstream biome JSON is ARR (`LICENSE_ASSETS.txt`), so no jar byte is
carried. This tool reads only *values* from
`data/the_bumblezone/worldgen/biome/*.json` (the `carvers` object and the
`features` step lists), resolves every placed feature id through its
`placed_feature` file to the `configured_feature` type it names, and writes
`tools/feature_contract.json`:

    {"jar_sha256": ..., "biomes": {name: {"carvers": [...], "steps": [[...], ...]}},
     "configured": {placed id: configured feature id},
     "types": {placed id: configured type},
     "configs": {configured feature: config values},
     "block_tags": {tag id: [values]}}

The block tags are the jar's `force_cave_to_not_carve` list the carried
`pollinated_caves` feature tests and the `web_bridge/valid_surfaces` list the
carried `web_bridge` feature tests (values only; `gen_feature_data.py` writes
our own tag files from them, keeping the jar's optional `{id, required}` entries
verbatim).

`gen_feature_data.py` turns the contract into `src/feature_data.rs`.

    python3 tools/feature_contract.py            # write the contract
    python3 tools/feature_contract.py --check    # assert the tree matches the jar
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "tools/feature_contract.json"
DEFAULT_JAR = (
    ROOT.parent / "_shared/licence-cache/the_bumblezone-7.17.3+1.21.1-neoforge.jar"
)
BIOME_ROOT = "data/the_bumblezone/worldgen/biome/"
PLACED_ROOT = "data/the_bumblezone/worldgen/placed_feature/"
CONFIGURED_ROOT = "data/the_bumblezone/worldgen/configured_feature/"
BLOCK_TAG_ROOT = "data/the_bumblezone/tags/block/"
# The block tags the carried feature types test by id: the jar's
# `force_cave_to_not_carve` and `web_bridge/valid_surfaces` lists (nested
# vanilla tags and optional `{id, required}` entries kept verbatim).
BLOCK_TAGS = {
    "the_bumblezone:worldgen_checks/force_cave_to_not_carve":
        "worldgen_checks/force_cave_to_not_carve.json",
    "the_bumblezone:web_bridge/valid_surfaces":
        "web_bridge/valid_surfaces.json",
}


def load(z: zipfile.ZipFile, name: str) -> dict | None:
    """Parse one data file, tolerating the legacy `//` comment lines."""
    raw = z.read(name)
    if not raw.strip():
        return None
    text = "\n".join(
        line for line in raw.decode("utf-8", "replace").splitlines()
        if not line.strip().startswith("//")
    )
    return json.loads(text)


def entries(z: zipfile.ZipFile, prefix: str) -> dict[str, str]:
    """`{short name: entry name}` for the JSON files under `prefix`."""
    return {
        name[len(prefix):-len(".json")]: name
        for name in z.namelist()
        if name.startswith(prefix) and name.endswith(".json")
    }


def read(jar: Path) -> dict:
    with zipfile.ZipFile(jar) as z:
        placed_names = entries(z, PLACED_ROOT)
        configured_names = entries(z, CONFIGURED_ROOT)
        placed = {}
        placement = {}
        for short, name in sorted(placed_names.items()):
            value = load(z, name)
            feature = value.get("feature") if isinstance(value, dict) else None
            placed[short] = (
                feature if isinstance(feature, str) else (feature or {}).get("feature")
            )
            placement[f"the_bumblezone:{short}"] = (
                value.get("placement") if isinstance(value, dict) else None
            )
        configured = {}
        configs = {}
        for short, name in sorted(configured_names.items()):
            value = load(z, name)
            configured[short] = value.get("type") if isinstance(value, dict) else None
            configs[short] = value.get("config") if isinstance(value, dict) else None
        types = {}
        for short, configured_id in sorted(placed.items()):
            if configured_id is None:
                raise SystemExit(f"FAIL placed feature {short} names no configured feature")
            kind = configured.get(configured_id.split(":")[-1])
            if kind is None and configured_id.startswith("minecraft:"):
                # A vanilla configured feature (the mod's placed feature points
                # into the base game's data); its type is vanilla's own.
                kind = "minecraft:vanilla"
            if kind is None:
                raise SystemExit(f"FAIL placed feature {short} names no configured feature")
            types[f"the_bumblezone:{short}"] = kind
        biomes = {}
        placed_ids = {f"the_bumblezone:{short}" for short in placed_names}
        for short, name in sorted(entries(z, BIOME_ROOT).items()):
            value = load(z, name)
            carvers = value.get("carvers") or {}
            flat = [c for group in carvers.values() for c in group]
            steps = [[str(f) for f in step] for step in value.get("features") or []]
            for step in steps:
                for feature in step:
                    if feature not in placed_ids:
                        raise SystemExit(f"FAIL biome {short} names unknown placed feature {feature}")
            biomes[short] = {"carvers": flat, "steps": steps}
        block_tags = {}
        for tag_id, rel in sorted(BLOCK_TAGS.items()):
            value = load(z, BLOCK_TAG_ROOT + rel)
            values = value.get("values") if isinstance(value, dict) else None
            if not isinstance(values, list) or not all(
                isinstance(v, str)
                or (isinstance(v, dict) and isinstance(v.get("id"), str))
                for v in values
            ):
                raise SystemExit(f"FAIL block tag {tag_id} has no values list")
            block_tags[tag_id] = values
    return {
        "jar_sha256": hashlib.sha256(jar.read_bytes()).hexdigest(),
        "biomes": biomes,
        "block_tags": block_tags,
        "configs": dict(sorted(configs.items())),
        "configured": dict(
            sorted(
                (f"the_bumblezone:{short}", configured_id)
                for short, configured_id in placed.items()
            )
        ),
        "placement": dict(sorted(placement.items())),
        "types": dict(sorted(types.items())),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, default=DEFAULT_JAR)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.jar.is_file():
        print(f"FAIL jar not found: {args.jar}", file=sys.stderr)
        return 1
    want = read(args.jar)
    text = json.dumps(want, indent=2, sort_keys=True) + "\n"
    if args.check:
        if not CONTRACT.is_file() or CONTRACT.read_text() != text:
            print(f"FAIL {CONTRACT.relative_to(ROOT)} differs from the jar", file=sys.stderr)
            return 1
        total = sum(len([f for s in b["steps"] for f in s]) for b in want["biomes"].values())
        tags = sum(len(values) for values in want["block_tags"].values())
        print(
            f"OK    {len(want['biomes'])} biomes / {len(want['types'])} feature types / "
            f"{total} entries / carvers "
            f"{sum(len(b['carvers']) for b in want['biomes'].values())} / "
            f"block tags {len(want['block_tags'])} ({tags} values)"
        )
        return 0
    CONTRACT.write_text(text)
    print(f"wrote {CONTRACT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
