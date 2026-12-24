#!/usr/bin/env python3
"""The Bumblezone terrain contract: the density terms of `final_density`.

The jar's `bz_noise_settings.json` names `the_bumblezone:final_density`, which
sums five density functions. This tool reads them as *values* (never copies a
byte) and records the ones the port's terrain layers implement:

* `data/the_bumblezone/worldgen/noise_settings/bz_noise_settings.json` - the
  noise block (min_y, height), the default block and sea level;
* `data/the_bumblezone/worldgen/density_function/final_density.json` - the
  `clamp` bounds and the summed terms;
* `floor_final`, `ceiling_final`, `coast` - pure `y_clamped_gradient`s;
* `floor`, `ceiling` - a `y_clamped_gradient` plus a noise (the noise is
  recorded with its `data/the_bumblezone/worldgen/noise/<id>.json` octave
  config);
* `the_bumblezone:biome_function` - a Java density function type backed by
  `BiomeInfluencedNoiseSampler`. The jar carries no depth/scale data (its
  biome JSONs have no `depth`/`scale` fields, 1.21 removed them); the per-biome
  depths are the upstream Java `BzBiomeHeightRegistry` values, recorded here as
  a contract. The jar's `BzBiomeHeightRegistry.class` constant pool carries the
  same float constants, and `--check` verifies that (metadata only, no code is
  decompiled).

`--check` also reads `src/runtime.rs` and verifies the compiled `Gradient`
constants, the clamp bounds and the biome-function constants carry exactly
the snapshot's numbers.

    python3 tools/terrain_contract.py --write   # author the snapshot
    python3 tools/terrain_contract.py --check   # snapshot vs jar vs Rust

Exit 0 when they agree; 1 otherwise; 2 if the jar is missing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN = ROOT.parent.parent
JAR = CAMPAIGN / "ports/_shared/licence-cache/the_bumblezone-7.17.3+1.21.1-neoforge.jar"
SNAPSHOT = ROOT / "tools/terrain_contract.json"
RUNTIME = ROOT / "src/runtime.rs"
BASE = "data/the_bumblezone/"
NOISE_SETTINGS = BASE + "worldgen/noise_settings/bz_noise_settings.json"
DENSITY = BASE + "worldgen/density_function/"
NOISE = BASE + "worldgen/noise/"

# The gradient rows the Rust side compiles as `Gradient` constants, and the
# snapshot key each one carries.
GRADIENT_CONSTS = {
    "FLOOR_FINAL": "floor_final",
    "CEILING_FINAL": "ceiling_final",
    "COAST": "coast",
    "FLOOR": "floor_gradient",
    "CEILING": "ceiling_gradient",
}

# The Java `biome_function` term, recorded from the upstream source at commit
# 8460bbc (branch 1.21-Arch; the same values on 1.21-MDG at 7.20.3):
# `BiomeInfluencedNoiseSampler` averages a 5x5 window of biome depths with
# `10 / sqrt(x^2 + z^2 + 0.2) / 22` weights, blends each neighbour toward the
# centre biome by its weight modifier, and divides by 60.
BIOME_FUNCTION = {
    "divisor": 60.0,
    "radius": 2,
    "weight_scale": 10.0,
    "weight_bias": 0.2,
    "weight_divisor": 22.0,
}
BIOME_TERRAIN_DEFAULT = {"depth": 4.0, "weight_modifier": 1.0}
# `BzBiomeHeightRegistry`, in the port's `runtime::BIOMES` order.
BIOME_TERRAIN = [
    {"biome": "the_bumblezone:hive_pillar", "depth": 22.0, "weight_modifier": 0.35},
    {"biome": "the_bumblezone:hive_wall", "depth": 19.0, "weight_modifier": 0.25},
    {"biome": "the_bumblezone:pollinated_fields", "depth": 5.4, "weight_modifier": 0.9},
    {"biome": "the_bumblezone:pollinated_pillar", "depth": 22.5, "weight_modifier": 0.05},
    {"biome": "the_bumblezone:sugar_water_floor", "depth": -3.7, "weight_modifier": 0.75},
    {"biome": "the_bumblezone:crystal_canyon", "depth": 0.0, "weight_modifier": 0.75},
    {"biome": "the_bumblezone:floral_meadow", "depth": 0.2, "weight_modifier": 0.75},
    {"biome": "the_bumblezone:howling_constructs", "depth": 0.18, "weight_modifier": 0.78},
    {"biome": "the_bumblezone:bumbling_beepartments", "depth": 18.5, "weight_modifier": 0.225},
]
BIOME_HEIGHT_CLASS = "com/telepathicgrunt/the_bumblezone/modinit/BzBiomeHeightRegistry.class"
BIOME_SAMPLER_CLASS = (
    "com/telepathicgrunt/the_bumblezone/worldgen/dimension/BiomeInfluencedNoiseSampler.class"
)



def gradient(function: dict) -> dict:
    """The y_clamped_gradient fields of one density function (values only)."""
    return {
        "from_y": function["from_y"],
        "to_y": function["to_y"],
        "from_value": function["from_value"],
        "to_value": function["to_value"],
    }


def jar_facts() -> dict:
    with zipfile.ZipFile(JAR) as archive:
        settings = json.loads(archive.read(NOISE_SETTINGS))

        def read(name: str) -> dict:
            return json.loads(archive.read(DENSITY + name + ".json"))

        final = read("final_density")
        floor = read("floor")
        ceiling = read("ceiling")
        facts = {
            "jar_sha256": hashlib.sha256(JAR.read_bytes()).hexdigest(),
            "noise_settings": "the_bumblezone:bz_noise_settings",
            "noise": {
                "min_y": settings["noise"]["min_y"],
                "height": settings["noise"]["height"],
            },
            "default_block": settings["default_block"]["Name"],
            "default_fluid": settings["default_fluid"]["Name"],
            "sea_level": settings["sea_level"],
            "final_density_clamp": {"min": final["min"], "max": final["max"]},
            "floor_final": gradient(read("floor_final")),
            "ceiling_final": gradient(read("ceiling_final")),
            "coast": gradient(read("coast")),
            "floor_gradient": gradient(floor["argument1"]),
            "ceiling_gradient": gradient(ceiling["argument1"]),
            "deferred": {
                "the_bumblezone:floor noise": {
                    "noise": floor["argument2"]["noise"],
                    "xz_scale": floor["argument2"]["xz_scale"],
                    "y_scale": floor["argument2"]["y_scale"],
                    "octaves": json.loads(archive.read(NOISE + "floor.json")),
                },
                "the_bumblezone:ceiling noise": {
                    "noise": ceiling["argument2"]["noise"],
                    "xz_scale": ceiling["argument2"]["xz_scale"],
                    "y_scale": ceiling["argument2"]["y_scale"],
                    "octaves": json.loads(archive.read(NOISE + "ceiling.json")),
                },
            },
        }
    return facts


def biome_function_facts() -> dict:
    """The Java biome-function contract (upstream values, not jar JSON)."""
    return {
        **BIOME_FUNCTION,
        "default": BIOME_TERRAIN_DEFAULT,
        "terrain": BIOME_TERRAIN,
        "source": (
            "upstream Java BzBiomeHeightRegistry + BiomeInfluencedNoiseSampler at "
            "commit 8460bbc (the jar's biome JSONs carry no depth/scale; its "
            "BzBiomeHeightRegistry.class constant pool carries the same floats)"
        ),
    }


def class_numeric_constants(entry: str) -> set[float]:
    """Every numeric constant in one jar class file's constant pool.

    Metadata only: the class file's constant pool is parsed as data (the same
    way the dimension slice read id strings), no code is decompiled. Integer
    entries are included as floats because Java widens int literals in float
    contexts.
    """
    with zipfile.ZipFile(JAR) as archive:
        data = archive.read(entry)
    if data[:4] != b"\xca\xfe\xba\xbe":
        raise ValueError(f"not a class file: {entry}")
    count = int.from_bytes(data[8:10], "big")
    offset, index, numbers = 10, 1, set()
    while index < count:
        tag = data[offset]
        offset += 1
        if tag == 1:  # Utf8
            offset += 2 + int.from_bytes(data[offset:offset + 2], "big")
        elif tag == 3:  # Integer
            numbers.add(float(struct.unpack(">i", data[offset:offset + 4])[0]))
            offset += 4
        elif tag == 4:  # Float
            numbers.add(struct.unpack(">f", data[offset:offset + 4])[0])
            offset += 4
        elif tag in (5, 6):  # Long / Double
            offset += 8
            index += 1
        elif tag in (7, 8, 16, 19, 20):  # Class, String, MethodType, Module, Package
            offset += 2
        elif tag in (9, 10, 11, 12, 17, 18):  # refs, NameAndType, Dynamic, InvokeDynamic
            offset += 4
        elif tag == 15:  # MethodHandle
            offset += 3
        else:
            raise ValueError(f"unknown constant-pool tag {tag} in {entry}")
        index += 1
    return numbers


def f32(value: float) -> float:
    """The nearest IEEE single, as a Python float."""
    return struct.unpack(">f", struct.pack(">f", value))[0]


def biome_function_problems(snapshot: dict) -> list[str]:
    """The recorded biome-function values against the jar's class pools.

    The nine depth/modifier rows live in `BzBiomeHeightRegistry`; the sampler's
    divisor, radius and weight formula live in `BiomeInfluencedNoiseSampler`.
    The fallback depth/modifier (4, 1) is built there from int literals that
    leave no distinct constant-pool entry, so it is recorded from the source
    only.
    """
    heights = class_numeric_constants(BIOME_HEIGHT_CLASS)
    sampler = class_numeric_constants(BIOME_SAMPLER_CLASS)
    problems = []
    for row in snapshot["terrain"]:
        for field in ("depth", "weight_modifier"):
            value = f32(row[field])
            # 0.0 has no constant-pool entry (the JVM's fconst_0 instruction).
            if value != 0.0 and value not in heights:
                problems.append(
                    f"biome_function {row['biome']}.{field}: "
                    f"{row[field]} is not a constant of {BIOME_HEIGHT_CLASS}"
                )
    for field in ("divisor", "weight_scale", "weight_bias", "weight_divisor", "radius"):
        value = f32(snapshot[field])
        if value not in sampler:
            problems.append(
                f"biome_function {field}: {snapshot[field]} is not a constant of {BIOME_SAMPLER_CLASS}"
            )
    return problems


def write_snapshot() -> int:
    facts = jar_facts()
    facts["biome_function"] = biome_function_facts()
    facts["note"] = (
        "Authored from the cached jar's bz_noise_settings and density_function "
        "JSONs by tools/terrain_contract.py. Values only: no jar byte is copied. "
        "The Rust constants in src/runtime.rs carry these numbers. The "
        "biome_function block is the upstream Java BzBiomeHeightRegistry table "
        "(the jar carries no depth/scale data; its class constant pool carries "
        "the same float values)."
    )
    ordered = {"note": facts.pop("note"), **dict(sorted(facts.items()))}
    SNAPSHOT.write_text(json.dumps(ordered, indent=2, sort_keys=False) + "\n")
    print(f"wrote {SNAPSHOT.relative_to(ROOT)}")
    return 0


def rust_problems(snapshot: dict) -> list[str]:
    text = RUNTIME.read_text()
    problems = []
    for const, key in GRADIENT_CONSTS.items():
        row = snapshot[key]
        pattern = re.compile(
            rf"pub const {const}: Gradient = Gradient \{{[^}}]*\}};", re.S
        )
        match = pattern.search(text)
        if not match:
            problems.append(f"src/runtime.rs: no {const} Gradient constant")
            continue
        for key, want in row.items():
            found = re.search(rf"{key}: (-?[\d.]+)", match.group(0))
            if not found or float(found.group(1)) != float(want):
                problems.append(
                    f"src/runtime.rs {const}.{key}: {found.group(1) if found else 'missing'} != jar {want}"
                )
    for const, key in (
        ("FLOOR_NOISE", "the_bumblezone:floor noise"),
        ("CEILING_NOISE", "the_bumblezone:ceiling noise"),
    ):
        deferred = snapshot["deferred"][key]
        pattern = re.compile(rf"pub const {const}: NoiseSpec = NoiseSpec \{{[^}}]*\}};", re.S)
        match = pattern.search(text)
        if not match:
            problems.append(f"src/runtime.rs: no {const} NoiseSpec constant")
            continue
        body = match.group(0)
        if f'id: "{deferred["noise"]}"' not in body:
            problems.append(f"src/runtime.rs {const}.id != {deferred['noise']}")
        for field, want in (
            ("xz_scale", deferred["xz_scale"]),
            ("y_scale", deferred["y_scale"]),
            ("first_octave", deferred["octaves"]["firstOctave"]),
        ):
            found = re.search(rf"{field}: (-?[\d.]+)", body)
            if not found or float(found.group(1)) != float(want):
                problems.append(
                    f"src/runtime.rs {const}.{field}: "
                    f"{found.group(1) if found else 'missing'} != jar {want}"
                )
        amplitudes = re.search(r"amplitudes: &\[([^\]]*)\]", body)
        got = [float(value) for value in amplitudes.group(1).split(",")] if amplitudes else []
        want = [float(value) for value in deferred["octaves"]["amplitudes"]]
        if got != want:
            problems.append(f"src/runtime.rs {const}.amplitudes: {got} != jar {want}")
    for key in ("min", "max"):
        const = "FINAL_DENSITY_MIN" if key == "min" else "FINAL_DENSITY_MAX"
        found = re.search(rf"pub const {const}: f64 = (-?[\d.]+);", text)
        want = snapshot["final_density_clamp"][key]
        if not found or float(found.group(1)) != float(want):
            problems.append(f"src/runtime.rs {const}: {found.group(1) if found else 'missing'} != jar {want}")
    for const, want in (
        ("TERRAIN_MIN_Y", snapshot["noise"]["min_y"]),
        ("TERRAIN_HEIGHT", snapshot["noise"]["height"]),
    ):
        found = re.search(rf"pub const {const}: i32 = (-?\d+);", text)
        if not found or int(found.group(1)) != int(want):
            problems.append(f"src/runtime.rs {const}: {found.group(1) if found else 'missing'} != jar {want}")
    if f'pub const TERRAIN_DEFAULT_BLOCK: &str = "{snapshot["default_block"]}";' not in text:
        problems.append(f"src/runtime.rs: TERRAIN_DEFAULT_BLOCK != {snapshot['default_block']}")
    problems += biome_function_rust_problems(snapshot["biome_function"])
    return problems


def biome_function_rust_problems(contract: dict) -> list[str]:
    """The Rust biome-function constants against the recorded Java table."""
    text = RUNTIME.read_text()
    problems = []
    table = re.search(r"pub const BIOME_TERRAIN: \[BiomeTerrain; 9\] = \[(.*?)\];", text, re.S)
    if not table:
        problems.append("src/runtime.rs: no BIOME_TERRAIN table")
    else:
        entries = re.findall(
            r"BiomeTerrain \{\s*depth: (-?[\d.]+),\s*weight_modifier: (-?[\d.]+),?\s*\}",
            table.group(1),
        )
        want = [(row["depth"], row["weight_modifier"]) for row in contract["terrain"]]
        got = [(float(depth), float(modifier)) for depth, modifier in entries]
        if got != want:
            problems.append(f"src/runtime.rs BIOME_TERRAIN: {got} != java {want}")
    default = re.search(
        r"pub const BIOME_TERRAIN_DEFAULT: BiomeTerrain =\s*BiomeTerrain \{\s*depth: (-?[\d.]+),\s*weight_modifier: (-?[\d.]+),?\s*\};",
        text,
    )
    if not default:
        problems.append("src/runtime.rs: no BIOME_TERRAIN_DEFAULT constant")
    elif (float(default.group(1)), float(default.group(2))) != (
        contract["default"]["depth"],
        contract["default"]["weight_modifier"],
    ):
        problems.append(
            f"src/runtime.rs BIOME_TERRAIN_DEFAULT: "
            f"{(default.group(1), default.group(2))} != java "
            f"{(contract['default']['depth'], contract['default']['weight_modifier'])}"
        )
    for const, key in (("BIOME_INFLUENCE_RADIUS", "radius"), ("BIOME_INFLUENCE_DIVISOR", "divisor")):
        found = re.search(rf"const {const}: \w+ = (-?[\d.]+);", text)
        if not found or float(found.group(1)) != float(contract[key]):
            problems.append(
                f"src/runtime.rs {const}: {found.group(1) if found else 'missing'} != java {contract[key]}"
            )
    return problems


def check() -> int:
    snapshot = json.loads(SNAPSHOT.read_text())
    note = snapshot.pop("note", None)
    biome_function = snapshot.pop("biome_function", None)
    facts = jar_facts()
    problems = [
        f"{key}: snapshot {snapshot.get(key)!r} != jar {want!r}"
        for key, want in facts.items()
        if snapshot.get(key) != want
    ]
    if biome_function != biome_function_facts():
        problems.append("biome_function: snapshot != the recorded Java contract")
    else:
        problems += biome_function_problems(biome_function)
    problems += rust_problems({**snapshot, "biome_function": biome_function})
    if problems:
        for problem in problems:
            print(f"FAIL  {problem}")
        return 1
    print(
        f"OK    snapshot/jar agree on {len(facts)} terrain keys; "
        f"src/runtime.rs carries the same gradients, clamp and biome-function table "
        f"({'note kept' if note else 'no note'})"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true", help="author the snapshot from the jar")
    group.add_argument("--check", action="store_true", help="snapshot vs jar vs src/runtime.rs")
    args = parser.parse_args()
    if not JAR.is_file():
        print(f"missing jar: {JAR}", file=sys.stderr)
        return 2
    return write_snapshot() if args.write else check()


if __name__ == "__main__":
    sys.exit(main())
