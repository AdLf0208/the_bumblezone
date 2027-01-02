#!/usr/bin/env python3
"""Independent oracle for the carried `pollinated_caves` feature type.

The jar's `the_bumblezone:pollinated_caves` feature (configured feature `{}` in
`the_bumblezone:pollinated_fields` and `the_bumblezone:pollinated_pillar` step
0, placed feature with the jar's empty placement list) runs once per decorated
chunk at the chunk origin. It draws two `OpenSimplex2F` noises -- the level
seed and seed + 3451 -- at `(x * 0.01, z * 0.01, y * 0.0325)` and:

  1. walks y offsets 15 .. genDepth - 15 (15..241 in a 256-high level), with
     the jar's `LevelChunkSection.hasOnlyAir` skip (`y += 16 - (y % 16)`, then
     the loop's own `y++`, which also skips the first block of the following
     section when the previous one was all air);
  2. for each 16x16 column, draws `noise1 = |noise3_Classic(x*0.01, z*0.01,
     y*0.0325)|`; `noise1 >= 0.037` skips the z column by 6/4/2 cells at
     `>= 0.6/0.4/0.2`; otherwise draws `noise2` from the seed + 3451 generator
     and computes `final = noise1^2 + noise2^2 + max((30f - yOffset)/90f, 0)`;
  3. `final < (double) 0.015f` calls `carve`: a non-air, non-pile block whose
     below block blocks motion becomes `pile_of_pollen[layers = (int) max(min(
     (noise1 + 1) * 3, 8), 1)]` and the `carveHeight = abs((int)((noise1 *
     1000) % 0.8)) * 4 + 2` (always 2: the remainder is below 1) blocks above
     become `minecraft:cave_air`; otherwise the cell becomes cave_air;
  4. `final > (double) 0.0105f` writes `filled_porous_honeycomb_block` when
     `(noise1 * 3) % 2 < 0.35`;
  5. the rest of the z loop skips 6/4/2 cells on `final >= 0.6/0.4/0.2`.

The jar's `NO_CAVES` structure-start Y range is not expressible in
`FeatureContext` (no structure query; the port places no structures in
worldgen), so this oracle models no structures. Fluid checks are assumed
empty (no fluid query; the carried terrain places no fluids). The base terrain
is the carried two-run column shape (floor 0..floor_top, ceiling
ceiling_bottom..255) of `tools/terrain_noise.py`; every solid block is a full
cube, not pile_of_pollen, and not in the jar's `force_cave_to_not_carve` tag
in these two pollinated biomes.

    python3 tools/pollinated_caves_oracle.py --selftest
    python3 tools/pollinated_caves_oracle.py --plan 20261105 -3 1
    python3 tools/pollinated_caves_oracle.py --check-e2e tools/e2e.sh
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import terrain_noise as tn  # noqa: E402
import wax_stone_oracle as wso  # noqa: E402

SEED = 20261105
# The pinned e2e chunk: a pollinated_fields chunk whose base surface is
# filled_porous_honeycomb_block (the untouched differential cell) and which the
# feature carves into cave_air / pile_of_pollen[layers=3] / shell cells.
CAVE_CHUNK = (-18, -15)
CAVE_ORIGIN = (-288, -240)
CAVE_CENTER = (-280, -232)
CAVE_BIOME_INDEX = 2
# A chunk with the layered_block_surface (step 4) oracle's terrain state too.
CHUNK = (-3, 1)
THICK_CHUNK = (-8, -4)
GEN_DEPTH = 256
MIN_Y = 0
MAX_Y = 255
BIOME = "the_bumblezone:pollinated_fields"
THICK_BIOME = "the_bumblezone:pollinated_pillar"
FILLED_POROUS = "the_bumblezone:filled_porous_honeycomb_block"
CAVE_CELL = (-288, 31, -234)
CAVE_PILE_CELL = (-288, 30, -234)
CAVE_SHELL_CELL = (-288, 29, -232)
CAVE_DIFF_CELL = (-288, 36, -240)
CAVE_BIOME = "| biome the_bumblezone:pollinated_fields (2)"
POLLEN_FIELDS_READOUT = (
    "the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; "
    "carvers 0; 19 placed ids -> 13 types (6 carried); "
    "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
    "carried the_bumblezone:pollinated_caves (step 0); "
    "carried the_bumblezone:pollinated_surface_thin (step 4); "
    "carried the_bumblezone:web_wall (step 5); "
    "carried the_bumblezone:honey_crystals_rare (step 6); "
    "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
)
POLLEN_PILLAR_READOUT = (
    "the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8; "
    "carvers 0; 14 placed ids -> 13 types (6 carried); "
    "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
    "carried the_bumblezone:pollinated_caves (step 0); "
    "carried the_bumblezone:pollinated_surface_thick (step 4); "
    "carried the_bumblezone:web_wall (step 5); "
    "carried the_bumblezone:honey_crystals_rare (step 6); "
    "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
)


def stored_biome_index(x: int, y: int, z: int) -> int:
    return tn.biome_index([x >> 2, y >> 2, z >> 2], SEED)


def _f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


# The jar's float literals widened to double: `finalNoise < 0.015f` and
# `finalNoise > 0.0105f` compare the double against these.
CAVE_LIMIT = _f32(0.015)
SHELL_LIMIT = _f32(0.0105)
NOISE_GATE = 0.037
SHELL_PHASE = 0.35
SEED_OFFSET = 3451


def _bits(value: float) -> int:
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def height_pressure(y_offset: int) -> float:
    """Java `Math.max((30f - y) / 90f, 0)` widened to double."""
    value = _f32(_f32(30.0 - y_offset) / _f32(90.0))
    return float(max(value, 0.0))


def dz_skip(value: float) -> int:
    """The jar's `z += 6/4/2` skip bands on noise1 or finalNoise."""
    if value >= 0.6:
        return 6
    if value >= 0.4:
        return 4
    if value >= 0.2:
        return 2
    return 0


def pile_layers(noise: float) -> int:
    """Java `(int) Math.max(Math.min((noise + 1D) * 3D, 8), 1)`."""
    return int(max(min((noise + 1.0) * 3.0, 8.0), 1.0))


def carve_height(noise: float) -> int:
    """Java `Math.abs((int)((noise * 1000) % 0.8D)) * 4 + 2`."""
    return abs(int(math.fmod(noise * 1000.0, 0.8))) * 4 + 2


def shell_phase(noise: float) -> bool:
    """Java `(noise * 3) % 2 < 0.35D`."""
    return math.fmod(noise * 3.0, 2.0) < SHELL_PHASE


def is_air(state: str) -> bool:
    return state in ("air", "cave_air")


def is_plain_air(state: str) -> bool:
    return state == "air"


def is_pile(state: str) -> bool:
    return state.startswith("pile:")


def is_solid(state: str) -> bool:
    """Non-air, motion-blocking: the carried terrain blocks and the shell."""
    return state in ("solid", "filled_porous")


def ceiling_bottom(x: int, z: int) -> int:
    """The first solid y of the ceiling run (256 when the run is empty)."""
    biome = wso._BIOME_FN.sample(x, z, SEED)
    bottom = GEN_DEPTH
    y = MAX_Y
    while y >= MIN_Y and wso._density(x, y, z, biome) > 0.0:
        bottom = y
        y -= 1
    return bottom


def base_state(cx: int, cz: int) -> tuple[dict[tuple[int, int, int], str], list[int]]:
    """The chunk's terrain after the surface stage, before decoration."""
    ox, oz = cx * 16, cz * 16
    state: dict[tuple[int, int, int], str] = {}
    counts = [0] * (GEN_DEPTH // 16)
    for x in range(16):
        bx = ox + x
        for z in range(16):
            bz = oz + z
            top = wso.floor_top(bx, bz)
            bottom = ceiling_bottom(bx, bz)
            for y in range(MIN_Y, GEN_DEPTH):
                solid = y <= top or y >= bottom
                state[(bx, y, bz)] = "solid" if solid else "air"
                if solid:
                    counts[y >> 4] += 1
    return state, counts


def simulate(
    cx: int,
    cz: int,
    seed: int = SEED,
) -> dict:
    """Run the jar's pollinated_caves feature over the chunk's base terrain.

    Returns `{"state": {(x,y,z): state}, "changes": {(x,y,z): state}, "counts":
    [non-air blocks per section]}`. States are `air`, `solid`, `cave_air`,
    `filled_porous`, and `pile:<layers>`.
    """
    state, counts = base_state(cx, cz)
    initial = dict(state)
    noise1_gen = wso.OpenSimplex2F(seed)
    noise2_gen = wso.OpenSimplex2F(seed + SEED_OFFSET)
    ox, oz = cx * 16, cz * 16

    def set_state(x: int, y: int, z: int, new: str) -> None:
        if y < MIN_Y or y > MAX_Y:
            return
        old = state[(x, y, z)]
        if old == new:
            return
        if is_air(old) and not is_air(new):
            counts[y >> 4] += 1
        elif not is_air(old) and is_air(new):
            counts[y >> 4] -= 1
        state[(x, y, z)] = new

    def section_only_air(y: int) -> bool:
        return counts[y >> 4] == 0

    def carve(x: int, y: int, z: int, final: float, noise: float) -> None:
        current = state[(x, y, z)]
        if is_air(current) or is_pile(current):
            return
        # The jar's fluid checks are assumed empty (no fluid query in the
        # port) and the force_cave_to_not_carve tag holds no pollinated-biome
        # surface block (checked in the selftest).
        if final > SHELL_LIMIT:
            if shell_phase(noise):
                set_state(x, y, z, "filled_porous")
            return
        below = state[(x, y - 1, z)] if y - 1 >= MIN_Y else "air"
        if is_solid(below):
            set_state(x, y, z, f"pile:{pile_layers(noise)}")
            for i in range(carve_height(noise)):
                set_state(x, y + 1 + i, z, "cave_air")
        else:
            set_state(x, y, z, "cave_air")

    y = 15
    while y < GEN_DEPTH - 14:
        if section_only_air(y):
            y += 16 - (y % 16)
            y += 1
            continue
        x = 0
        while x < 16:
            z = 0
            while z < 16:
                if section_only_air(y):
                    x = 16
                    y += 16 - (y % 16)
                    break
                bx, bz = ox + x, oz + z
                nx = bx * 0.01
                nz = bz * 0.01
                ny = y * 0.0325
                noise1 = abs(noise1_gen.noise3_classic(nx, nz, ny))
                if noise1 >= NOISE_GATE:
                    z += dz_skip(noise1)
                else:
                    noise2 = noise2_gen.noise3_classic(nx, nz, ny)
                    final = noise1 * noise1 + noise2 * noise2 + height_pressure(y)
                    if final < CAVE_LIMIT:
                        carve(bx, y, bz, final, noise1)
                    else:
                        z += dz_skip(final)
                z += 1
            x += 1
        y += 1
    changes = {key: value for key, value in state.items() if initial[key] != value}
    return {"state": state, "changes": changes, "counts": counts}


def summarize(cx: int, cz: int, result: dict | None = None) -> dict:
    result = result or simulate(cx, cz)
    changes = result["changes"]
    caves = sorted(k for k, v in changes.items() if v == "cave_air")
    piles = sorted(
        (k, int(v.split(":", 1)[1])) for k, v in changes.items() if is_pile(v)
    )
    shells = sorted(k for k, v in changes.items() if v == "filled_porous")
    layers = sorted({layer for _, layer in piles})
    return {"caves": caves, "piles": piles, "shells": shells, "layers": layers}


def selftest() -> int:
    bad = 0
    # JVM reference vectors: the jar's own OpenSimplex2F class run on the JVM
    # (double bit patterns, big-endian hex), at the coordinates the feature
    # draws: (x * 0.01, z * 0.01, y * 0.0325).
    vectors = [
        (SEED, 0.3, -0.7, 1.1, 0x3FC8981FFD696686),
        (SEED, 0.0, 0.0, 0.0, 0x0000000000000000),
        (SEED, -2.39, 0.10, 0.0, 0x3FCF4C7933A00F89),
        (SEED + 3451, 0.3, -0.7, 1.1, 0xBF95B8F62FF24F05),
        (SEED + 3451, -2.39, 0.10, 0.0, 0x3FE20C90C0EA45C4),
    ]
    for seed, x, y, z, want in vectors:
        got = _bits(wso.OpenSimplex2F(seed).noise3_classic(x, y, z))
        if got != want:
            print(
                f"FAIL OpenSimplex2F({seed}).noise3_Classic({x},{y},{z}): "
                f"{got:016x} != {want:016x}",
                file=sys.stderr,
            )
            bad += 1
    cell_vectors = [
        ((-48, 16, 40), 0x3FCD3034A05E303E, 0x3F42C265120EDC76),
        ((-42, 59, 17), 0x3FD1E6599DE28022, 0x3FE7BCF582CC1939),
        ((-40, 24, 100), 0xBF9879546482F3C7, 0xBFCC7A82DFA498B1),
        ((-1, 0, 0), 0xBF5924AC778712E9, 0xBF9D8A453FE8318B),
    ]
    for (bx, bz, by), want1, want2 in cell_vectors:
        nx, nz, ny = bx * 0.01, bz * 0.01, by * 0.0325
        got1 = _bits(wso.OpenSimplex2F(SEED).noise3_classic(nx, nz, ny))
        got2 = _bits(wso.OpenSimplex2F(SEED + 3451).noise3_classic(nx, nz, ny))
        if (got1, got2) != (want1, want2):
            print(
                f"FAIL cell noise ({bx},{by},{bz}): {got1:016x}/{got2:016x} != "
                f"{want1:016x}/{want2:016x}",
                file=sys.stderr,
            )
            bad += 1
    pressures = [
        (15, _bits(_f32(_f32(15.0) / _f32(90.0)))),
        (29, _bits(_f32(_f32(1.0) / _f32(90.0)))),
        (30, 0),
        (31, 0),
        (241, 0),
    ]
    for y, want in pressures:
        got = _bits(height_pressure(y))
        if got != want:
            print(f"FAIL height_pressure({y}): {got:016x} != {want:016x}", file=sys.stderr)
            bad += 1
    if height_pressure(15) <= CAVE_LIMIT or height_pressure(29) >= CAVE_LIMIT:
        print("FAIL the height pressure does not cross the cave limit near y 30", file=sys.stderr)
        bad += 1
    for noise, want in ((0.0, 3), (0.037, 3), (0.5, 4), (1.0, 6)):
        if pile_layers(noise) != want:
            print(f"FAIL pile_layers({noise}): {pile_layers(noise)} != {want}", file=sys.stderr)
            bad += 1
    for noise in (0.0, 0.001, 0.017, 0.036999, 0.1, 0.5):
        if carve_height(noise) != 2:
            print(f"FAIL carve_height({noise}): {carve_height(noise)} != 2", file=sys.stderr)
            bad += 1
    if shell_phase(0.0) is not True or shell_phase(0.12) is not False:
        print("FAIL shell_phase cases", file=sys.stderr)
        bad += 1
    for value, want in ((0.0, 0), (0.19, 0), (0.2, 2), (0.4, 4), (0.6, 6), (0.99, 6)):
        if dz_skip(value) != want:
            print(f"FAIL dz_skip({value}): {dz_skip(value)} != {want}", file=sys.stderr)
            bad += 1
    # The two pollinated biomes' surfaces are porous/filled/honeycomb blocks,
    # never one of the jar's force_cave_to_not_carve entries.
    force = {"minecraft:grass_block[snowy=false]", "minecraft:grass_block"}
    for cx, cz in (CHUNK, THICK_CHUNK):
        for x in range(0, 16, 4):
            for z in range(0, 16, 4):
                bx, bz = cx * 16 + x, cz * 16 + z
                top = wso.floor_top(bx, bz)
                material = wso.top_material(bx, bz, top)
                if material in force:
                    print(
                        f"FAIL the surface at ({bx},{bz}) is a force-cave block: {material}",
                        file=sys.stderr,
                    )
                    bad += 1
    result = simulate(*CHUNK)
    summary = summarize(*CHUNK, result)
    if not summary["caves"]:
        print("FAIL chunk (-3,1) has no cave_air cell", file=sys.stderr)
        bad += 1
    if not summary["piles"]:
        print("FAIL chunk (-3,1) has no pile_of_pollen cell", file=sys.stderr)
        bad += 1
    if not summary["shells"]:
        print("FAIL chunk (-3,1) has no filled_porous shell cell", file=sys.stderr)
        bad += 1
    if summary["layers"] != [3]:
        # The carve branch only runs under noise1 < 0.037, so (noise1 + 1) * 3
        # is always 3.x and the pile layers are always 3.
        print(
            f"FAIL pile layers are {summary['layers']}, oracle wants [3]", file=sys.stderr
        )
        bad += 1
    cave_result = simulate(*CAVE_CHUNK)
    cave_summary = summarize(*CAVE_CHUNK, cave_result)
    cave_base, _ = base_state(*CAVE_CHUNK)
    for cell, want_state in (
        (CAVE_CELL, "cave_air"),
        (CAVE_PILE_CELL, "pile:3"),
        (CAVE_SHELL_CELL, "filled_porous"),
        (CAVE_DIFF_CELL, "solid"),
    ):
        got = cave_result["state"].get(cell)
        if got != want_state:
            print(
                f"FAIL pinned cave cell {cell}: {got!r} != {want_state!r}",
                file=sys.stderr,
            )
            bad += 1
    if cave_base[CAVE_DIFF_CELL] != "solid" or CAVE_DIFF_CELL in cave_result["changes"]:
        print(
            f"FAIL differential cell {CAVE_DIFF_CELL} was not an untouched base solid",
            file=sys.stderr,
        )
        bad += 1
    if (
        wso.top_material(CAVE_DIFF_CELL[0], CAVE_DIFF_CELL[2], CAVE_DIFF_CELL[1])
        != FILLED_POROUS
    ):
        print(
            f"FAIL differential cell {CAVE_DIFF_CELL} base material is not "
            f"{FILLED_POROUS}",
            file=sys.stderr,
        )
        bad += 1
    if cave_summary["layers"] != [3]:
        print(
            f"FAIL cave-chunk pile layers {cave_summary['layers']} != [3]",
            file=sys.stderr,
        )
        bad += 1
    if (
        stored_biome_index(CAVE_CENTER[0], 0, CAVE_CENTER[1]) != CAVE_BIOME_INDEX
    ):
        print("FAIL the pinned cave chunk centre is not pollinated_fields (2)", file=sys.stderr)
        bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        "SELFTEST OK: 5 JVM OpenSimplex2F reference vectors and 4 pinned cell "
        "draws match bit-for-bit; the height pressure crosses 0.015f between y 29 "
        "and 30; carveHeight is 2 across the noise range; "
        f"chunk {CAVE_CHUNK} has {len(cave_summary['caves'])} cave_air, "
        f"{len(cave_summary['piles'])} pile_of_pollen (layers {cave_summary['layers']}) and "
        f"{len(cave_summary['shells'])} filled_porous shell cells, with the "
        f"untouched {FILLED_POROUS} differential cell"
    )
    return 0


def shell_var(text: str, name: str) -> str | None:
    match = re.search(rf'^{re.escape(name)}="?([^"\n]*)"?$', text, re.M)
    return match.group(1) if match else None


def check_e2e(path: Path) -> int:
    if not path.is_file():
        print(f"FAIL e2e harness not found: {path}", file=sys.stderr)
        return 1
    text = path.read_text()
    problems = []
    result = simulate(*CAVE_CHUNK)
    summary = summarize(*CAVE_CHUNK, result)
    base, _ = base_state(*CAVE_CHUNK)
    want_vars = {
        "POLLEN_CAVE_X": str(CAVE_ORIGIN[0]),
        "POLLEN_CAVE_Z": str(CAVE_ORIGIN[1]),
        "POLLEN_CAVE_CENTER_X": str(CAVE_CENTER[0]),
        "POLLEN_CAVE_CENTER_Z": str(CAVE_CENTER[1]),
        "POLLEN_CAVE_CELL": " ".join(map(str, CAVE_CELL)),
        "POLLEN_CAVE_PILE_CELL": " ".join(map(str, CAVE_PILE_CELL)),
        "POLLEN_CAVE_SHELL_CELL": " ".join(map(str, CAVE_SHELL_CELL)),
        "POLLEN_CAVE_DIFF_CELL": " ".join(map(str, CAVE_DIFF_CELL)),
        "POLLEN_CAVE_BIOME": CAVE_BIOME,
        "POLLEN_FIELDS_READOUT": POLLEN_FIELDS_READOUT,
        "POLLEN_PILLAR_READOUT": POLLEN_PILLAR_READOUT,
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    for cell, want_state in (
        (CAVE_CELL, "cave_air"),
        (CAVE_PILE_CELL, "pile:3"),
        (CAVE_SHELL_CELL, "filled_porous"),
    ):
        got = result["state"].get(cell)
        if got != want_state:
            problems.append(f"pinned cave cell {cell}: {got!r} != {want_state!r}")
    if (
        base.get(CAVE_DIFF_CELL) != "solid"
        or result["state"].get(CAVE_DIFF_CELL) != "solid"
        or CAVE_DIFF_CELL in result["changes"]
        or wso.top_material(CAVE_DIFF_CELL[0], CAVE_DIFF_CELL[2], CAVE_DIFF_CELL[1])
        != FILLED_POROUS
    ):
        problems.append(
            f"differential cell {CAVE_DIFF_CELL} is not an untouched base {FILLED_POROUS}"
        )
    if stored_biome_index(CAVE_CENTER[0], 0, CAVE_CENTER[1]) != CAVE_BIOME_INDEX:
        problems.append("the pinned cave chunk centre is not pollinated_fields (2)")
    for marker in (
        "pollinated_caves_oracle.py",
        "--check-e2e",
        "BZ_POLLEN_CAVE",
        "BZ_POLLEN_CAVE_PILE",
        "BZ_POLLEN_CAVE_SHELL",
        "BZ_POLLEN_CAVE_DIFF",
        "BZ_POLLEN_CAVE_CONTROL",
        "BZ_POLLEN_CAVE_SUMMARY",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK POLLEN_CAVE_CELL = {' '.join(map(str, CAVE_CELL))} (cave_air); "
        f"POLLEN_CAVE_PILE_CELL = {' '.join(map(str, CAVE_PILE_CELL))} "
        f"({result['state'][CAVE_PILE_CELL]}); "
        f"POLLEN_CAVE_SHELL_CELL = {' '.join(map(str, CAVE_SHELL_CELL))} "
        f"({result['state'][CAVE_SHELL_CELL]}); "
        f"POLLEN_CAVE_DIFF_CELL = {' '.join(map(str, CAVE_DIFF_CELL))} "
        f"(untouched {FILLED_POROUS})"
    )
    print(
        f"E2E ORACLE CHECK OK: {len(summary['caves'])} cave_air, "
        f"{len(summary['piles'])} pile_of_pollen (layers {summary['layers']}) and "
        f"{len(summary['shells'])} filled_porous shell cells at chunk {CAVE_CHUNK} "
        f"seed {SEED} match the pinned e2e cells"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--plan", nargs=3, type=int, metavar=("SEED", "CX", "CZ"))
    parser.add_argument("--check-e2e", type=Path)
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    if args.plan:
        seed, cx, cz = args.plan
        if seed != SEED:
            print(f"FAIL plan only derives seed {SEED} (got {seed})", file=sys.stderr)
            return 1
        result = simulate(cx, cz, seed)
        summary = summarize(cx, cz, result)
        print(
            f"chunk ({cx},{cz}) origin [{cx * 16},0,{cz * 16}] seed {SEED}: "
            f"{len(summary['caves'])} cave_air, {len(summary['piles'])} piles "
            f"(layers {summary['layers']}), {len(summary['shells'])} shell cells"
        )
        for cell in summary["caves"][:20]:
            print(f"  cave_air {cell}")
        for cell, layer in summary["piles"][:20]:
            print(f"  pile_of_pollen[layers={layer}] {cell}")
        for cell in summary["shells"][:20]:
            print(f"  filled_porous {cell}")
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.error("--selftest, --plan SEED CX CZ or --check-e2e PATH is required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
