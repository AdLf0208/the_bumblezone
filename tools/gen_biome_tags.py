#!/usr/bin/env python3
"""Generate the Bumblezone's biome tag data from the jar values.

The jar's `data/the_bumblezone/tags/worldgen/biome/*.json` files are upstream
data; `tools/biome_contract.json` carries their VALUES (read by
`tools/biome_contract.py`, the `has_structure/` folder excluded). This tool
writes our own JSON from those values - no jar byte - and the compiled mirror
`src/tag_data.rs` the unit tests read:

    data/the_bumblezone/tags/worldgen/biome/<tag>.json   {"values": [...]}
    src/tag_data.rs                                      BIOME_TAGS

    python3 tools/gen_biome_tags.py           # write both
    python3 tools/gen_biome_tags.py --check   # assert the tree matches
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "tools/biome_contract.json"
OUT = ROOT / "data/the_bumblezone/tags/worldgen/biome"
RUST = ROOT / "src/tag_data.rs"


def values() -> dict[str, list[str]]:
    """The eight tags, cross-checked against the contract's carried biomes."""
    contract = json.loads(CONTRACT.read_text())
    tags: dict[str, list[str]] = contract["tags"]
    biomes: list[str] = contract["registry_order"]
    for tag, members in tags.items():
        unknown = [member for member in members if member not in biomes]
        if unknown:
            raise SystemExit(f"FAIL tag {tag}: members not carried: {unknown}")
        if len(set(members)) != len(members):
            raise SystemExit(f"FAIL tag {tag}: duplicate member")
    if tags.get("the_bumblezone") != biomes:
        raise SystemExit("FAIL the_bumblezone tag != the jar's biome registry order")
    return tags


def render_tag(members: list[str]) -> bytes:
    """One tag file, our own one-line layout (never the jar's bytes)."""
    return (
        json.dumps({"values": [f"the_bumblezone:{member}" for member in members]}) + "\n"
    ).encode()


def render_rust(tags: dict[str, list[str]]) -> bytes:
    """The compiled mirror: one row per tag, sorted by tag id."""
    lines = [
        "//! The jar's biome tag membership, compiled by `tools/gen_biome_tags.py` from",
        "//! `tools/biome_contract.json` (values only; no jar byte).",
        "//! Do not edit by hand: `python3 tools/gen_biome_tags.py --check` is the gate.",
        "",
        "pub struct BiomeTag {",
        "    pub tag: &'static str,",
        "    pub members: &'static [&'static str],",
        "}",
        "",
        "/// Each carried tag's members in the jar's order, sorted by tag id. Generated,",
        "/// so rustfmt skips the table instead of re-flowing it on every regeneration.",
        "#[rustfmt::skip]",
        "pub const BIOME_TAGS: &[BiomeTag] = &[",
    ]
    for tag in sorted(tags):
        members = ", ".join(f'"the_bumblezone:{member}"' for member in tags[tag])
        lines.append(f'    BiomeTag {{ tag: "the_bumblezone:{tag}", members: &[{members}] }},')
    lines += ["];", ""]
    return "\n".join(lines).encode()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    tags = values()
    want_tags = {f"{tag}.json": render_tag(members) for tag, members in tags.items()}
    want_rust = render_rust(tags)
    if args.check:
        problems: list[str] = []
        actual = {p.name: p.read_bytes() for p in OUT.glob("*.json")} if OUT.is_dir() else {}
        if set(actual) != set(want_tags):
            problems.append(f"tag files: tree {sorted(actual)} != contract {sorted(want_tags)}")
        for name, data in want_tags.items():
            if actual.get(name) != data:
                problems.append(f"{name}: tree bytes differ from generator output")
        if not RUST.is_file() or RUST.read_bytes() != want_rust:
            problems.append(f"{RUST.name}: tree bytes differ from generator output")
        if problems:
            for problem in problems:
                print(f"FAIL {problem}", file=sys.stderr)
            return 1
        print(
            f"OK    {len(want_tags)} tag files and src/tag_data.rs match the generator "
            f"({sum(map(len, want_tags.values()))} + {len(want_rust)} bytes)"
        )
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in sorted(want_tags.items()):
        (OUT / name).write_bytes(data)
    RUST.write_bytes(want_rust)
    print(f"wrote {len(want_tags)} tag files to {OUT.relative_to(ROOT)} and src/tag_data.rs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
