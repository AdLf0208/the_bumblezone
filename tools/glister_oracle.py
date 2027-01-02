#!/usr/bin/env python3
"""Independent oracle for the carried `glistering_honey_crystal_ceiling_bands` feature type.

The jar's `the_bumblezone:glistering_honey_crystal_ceiling_bands` feature (the
configured feature `{"biome": "the_bumblezone:bumbling_beepartments"}`, placed
in `bumbling_beepartments` step 0 with an empty placement list) runs once per
decorated chunk at the chunk origin. For each of the 16x16 columns, in
x-outer/z-inner order, it:

  1. checks `getBiome(x, 100, z)` is the configured biome (the game's jittered
     block-to-quart biome zoom, `horizon-core`'s `BiomeZoom::quart_at_block`);
  2. scans y from 100 up to 220 for a `filled_porous_honeycomb_block` directly
     above air (the ceiling bottom);
  3. draws OpenSimplex2 `noise3_ImproveXZ(seed, x * 0.015, 0, z * 0.015)`:
     `noise - 0.21f > 0` jumps z ahead (`zSkipping`, then the for-loop z++),
     otherwise `noise^2 < 0.0175f` writes
     `glistering_honey_crystal[facing=down]` upward from the ceiling bottom for
     at most seven `filled_porous_honeycomb_block`s (`fillUpward`).

This tool re-derives the placements in plain Python from the carried value
contracts (`tools/terrain_contract.json`, `tools/surface_contract.json`) and
`tools/terrain_noise.py`'s terrain/biome/surface samplers - no Rust and no
packaged byte. It is the independent expected value for the e2e's pinned cells
and the Rust unit tests' noise/zoom vectors:

    python3 tools/glister_oracle.py --selftest
    python3 tools/glister_oracle.py --plan 20261105 -16 -15
    python3 tools/glister_oracle.py --check-e2e tools/e2e.sh
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import terrain_noise as tn  # noqa: E402
import wax_roads_oracle as wro  # noqa: E402

SEED = 20261105
CHUNK = (-16, -15)
ORIGIN = (-256, -240)
CENTER = (-248, -232)
PLACED_COLUMN = (-256, -228)
CELL = (-256, 125, -228)
TOP_CELL = (-256, 126, -228)
ABOVE_CELL = (-256, 127, -228)
BELOW_CELL = (-256, 124, -228)
DIFF_CELL = (-256, 115, -229)
BAND = (125, 126)
BIOME = "the_bumblezone:bumbling_beepartments"
BIOME_INDEX = 8
FILL_THRESHOLD = float(wro._f32(0.0175))  # Java `double threshold = 0.0175f;`
SKIP_BASE = float(wro._f32(0.21))  # Java `noise1 - 0.21f`
BUMBLING_READOUT = (
    "the_bumblezone:bumbling_beepartments features: 12 entries in steps 0,3,4,5,6,8; "
    "carvers 0; 12 placed ids -> 10 types (5 carried); "
    "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
    "carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0); "
    "carried the_bumblezone:web_wall (step 5); "
    "carried the_bumblezone:web_ceiling_middle (step 5); "
    "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
)

_CONTRACT = json.loads((ROOT / "tools/terrain_contract.json").read_text())
_SURFACE_CONTRACT = json.loads((ROOT / "tools/surface_contract.json").read_text())
_FLOOR_NOISE = tn.NormalNoise(_CONTRACT["deferred"]["the_bumblezone:floor noise"], SEED)
_CEILING_NOISE = tn.NormalNoise(_CONTRACT["deferred"]["the_bumblezone:ceiling noise"], SEED)
_BIOME_FN = tn.BiomeFunction(_CONTRACT["biome_function"])
_ZOOM = tn.BiomeZoom(SEED)
_SURFACE = tn.SurfaceSystem(SEED, _SURFACE_CONTRACT)
_CLAMP = _CONTRACT["final_density_clamp"]
_COLUMN_CACHE: dict[tuple[int, int], int | None] = {}


def _density(x: int, y: int, z: int, biome: float) -> float:
    floor = tn.gradient(_CONTRACT["floor_gradient"], y) + _FLOOR_NOISE.sample(x, y, z)
    ceiling = tn.gradient(_CONTRACT["ceiling_gradient"], y) + _CEILING_NOISE.sample(x, y, z)
    base = (
        tn.gradient(_CONTRACT["floor_final"], y)
        + tn.gradient(_CONTRACT["ceiling_final"], y)
        + tn.gradient(_CONTRACT["coast"], y)
        + max(floor, ceiling)
    )
    return min(_CLAMP["max"], max(_CLAMP["min"], base + biome))


def ceiling_bottom(x: int, z: int) -> int | None:
    """The lowest solid y of the ceiling run at (x, z), or None below y 100."""
    key = (x, z)
    if key in _COLUMN_CACHE:
        return _COLUMN_CACHE[key]
    biome = _BIOME_FN.sample(x, z, SEED)
    bottom = None
    for y in range(255, 99, -1):
        if _density(x, y, z, biome) > 0.0:
            bottom = y
        elif bottom is not None:
            break
    _COLUMN_CACHE[key] = bottom
    return bottom


def material(x: int, y: int, z: int, stone_below: int) -> str:
    """The surface rule's material at a solid ceiling block (stone_below = depth).

    The material worker walks the column top-down: at a ceiling run block y,
    `stone_above` is the whole contiguous solid run above it (255 - y + 1),
    which is why floor-type `stone_depth` conditions fail on a ceiling face.
    """
    return _SURFACE.material(
        _SURFACE.rule,
        _SURFACE.context(x, y, z, stone_above=256 - y, stone_below=stone_below),
    )


def zoomed_biome_at_y100(x: int, z: int) -> str:
    quart = _ZOOM.quart_at_block([x, 100, z])
    return tn.BIOMES[tn.biome_index(quart, SEED)]


def classify(noise: float) -> tuple[str, int | None]:
    """The jar's band decision for one float noise draw."""
    n = float(noise)
    distance = n - SKIP_BASE
    if distance > 0:
        if distance >= 0.8:
            step = 5
        elif distance >= 0.7:
            step = 4
        elif distance >= 0.6:
            step = 3
        elif distance >= 0.5:
            step = 2
        elif distance >= 0.4:
            step = 1
        else:
            step = 0
        return "skip", step
    if n * n < FILL_THRESHOLD:
        return "fill", None
    return "none", None


def plan(cx: int, cz: int) -> list[dict]:
    ox, oz = cx * 16, cz * 16
    placements = []
    for x in range(16):
        z = 0
        while z <= 15:
            bx, bz = ox + x, oz + z
            if zoomed_biome_at_y100(bx, bz) != BIOME:
                z += 1
                continue
            bottom = ceiling_bottom(bx, bz)
            # The jar starts its scan at y 100 with no previous block, so a
            # ceiling bottom at y 100 (previous == null) cannot match; the loop
            # ends at y 220.
            if bottom is None or bottom <= 100 or bottom > 220:
                z += 1
                continue
            if material(bx, bottom, bz, 1) != "the_bumblezone:filled_porous_honeycomb_block":
                z += 1
                continue
            noise = wro.noise3_improve_xz(SEED, bx * 0.015, 0.0, bz * 0.015)
            kind, step = classify(noise)
            if kind == "skip":
                # The jar's zSkipping adds to z, then the for-loop's z++.
                z = z + step + 1
                continue
            if kind == "fill":
                band = []
                y = bottom
                for depth in range(1, 8):
                    if y > 255:
                        break
                    if material(bx, y, bz, depth) != "the_bumblezone:filled_porous_honeycomb_block":
                        break
                    band.append(y)
                    y += 1
                placements.append(
                    {
                        "x": x,
                        "z": z,
                        "bx": bx,
                        "bz": bz,
                        "ceiling": bottom,
                        "band": band,
                        "noise": noise,
                        "noise_bits": wro._f32bits(noise),
                    }
                )
            z += 1
    return placements


def selftest() -> int:
    bad = 0
    # The OpenSimplex2 implementation's reference vectors (shared with the
    # wax-roads oracle) and the two pinned 0.015-scale cell draws.
    for seed, x, y, z, want in [
        (20261105, 0.0, 0.0, 0.02225, 0x3D444CAA),
        (20261105, 0.02225, 0.0, 0.02225, 0xBC7C4419),
        (20261105, 0.5, 0.0, 3.5, 0x3E444FDC),
        (20261105, 5 * 0.02225, 0.0, 7 * 0.02225, 0x3C62A3F1),
        (0, 0.3, -0.7, 1.1, 0xBF338911),
        (1, 0.3, -0.7, 1.1, 0x3F58BEBB),
        (-1, 0.3, -0.7, 1.1, 0xBF26C6DF),
        (1234567890123, 0.3, -0.7, 1.1, 0x3F084733),
    ]:
        got = wro._f32bits(wro.noise3_improve_xz(seed, x, y, z))
        if got != want:
            print(f"FAIL noise seed={seed} x={x} y={y} z={z}: {got:08x} != {want:08x}", file=sys.stderr)
            bad += 1
    for (bx, bz), want in [
        ((-256, -228), 0x3DA81613),
        ((-256, -229), 0x3DB28091),
        ((-256, -236), 0x3E1B7880),
    ]:
        got = wro._f32bits(wro.noise3_improve_xz(SEED, bx * 0.015, 0.0, bz * 0.015))
        if got != want:
            print(f"FAIL cell noise ({bx},{bz}): {got:08x} != {want:08x}", file=sys.stderr)
            bad += 1
    cases = [
        (0.0, ("fill", None)),
        (0.13, ("fill", None)),
        (0.1323, ("none", None)),
        (0.21, ("none", None)),
        (0.22, ("skip", 0)),
        (0.61, ("skip", 1)),
        (0.71, ("skip", 1)),
        (0.72, ("skip", 2)),
        (0.81, ("skip", 3)),
        (0.91, ("skip", 4)),
        (1.02, ("skip", 5)),
    ]
    for value, want in cases:
        got = classify(wro._f32(value))
        if got != want:
            print(f"FAIL classify({value}): {got} != {want}", file=sys.stderr)
            bad += 1
    placements = plan(*CHUNK)
    want_cells = [(p["bx"], p["bz"], tuple(p["band"])) for p in placements]
    if want_cells != [(PLACED_COLUMN[0], PLACED_COLUMN[1], BAND)]:
        print(f"FAIL plan({CHUNK}) = {want_cells}", file=sys.stderr)
        bad += 1
    if ceiling_bottom(PLACED_COLUMN[0], PLACED_COLUMN[1]) != CELL[1]:
        print("FAIL placed column ceiling bottom drifted", file=sys.stderr)
        bad += 1
    if material(CELL[0], CELL[1], CELL[2], 1) != "the_bumblezone:filled_porous_honeycomb_block":
        print("FAIL placed column ceiling bottom is not filled porous", file=sys.stderr)
        bad += 1
    if material(DIFF_CELL[0], DIFF_CELL[1], DIFF_CELL[2], 1) != "minecraft:honeycomb_block":
        print("FAIL differential cell is not plain honeycomb", file=sys.stderr)
        bad += 1
    if material(ABOVE_CELL[0], ABOVE_CELL[1], ABOVE_CELL[2], 3) != "minecraft:honeycomb_block":
        print("FAIL the fillUpward stop cell is not plain honeycomb", file=sys.stderr)
        bad += 1
    diff_noise = wro.noise3_improve_xz(SEED, DIFF_CELL[0] * 0.015, 0.0, DIFF_CELL[2] * 0.015)
    if classify(diff_noise)[0] != "fill":
        print("FAIL differential cell noise is not in the fill band", file=sys.stderr)
        bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        f"SELFTEST OK: 8 OpenSimplex2 reference vectors and 3 cell draws match bit-for-bit; "
        f"{len(cases)} band/skip thresholds match; plan {CHUNK} writes the pinned 2-block band"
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
    want_vars = {
        "GLISTER_X": str(ORIGIN[0]),
        "GLISTER_Z": str(ORIGIN[1]),
        "GLISTER_CENTER_X": str(CENTER[0]),
        "GLISTER_CENTER_Z": str(CENTER[1]),
        "GLISTER_CELL": " ".join(map(str, CELL)),
        "GLISTER_TOP_CELL": " ".join(map(str, TOP_CELL)),
        "GLISTER_ABOVE_CELL": " ".join(map(str, ABOVE_CELL)),
        "GLISTER_BELOW_CELL": " ".join(map(str, BELOW_CELL)),
        "GLISTER_DIFF_CELL": " ".join(map(str, DIFF_CELL)),
        "GLISTER_BIOME": f"| biome {BIOME} ({BIOME_INDEX})",
        "GLISTER_BUMBLING_READOUT": BUMBLING_READOUT,
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    for marker in (
        "glister_oracle.py",
        "--check-e2e",
        "BZ_GLISTER_CEILING",
        "BZ_GLISTER_FACING",
        "BZ_GLISTER_TOP",
        "BZ_GLISTER_BELOW_X",
        "BZ_GLISTER_ABOVE",
        "BZ_GLISTER_DIFF_HONEY",
        "BZ_GLISTER_DIFF_X",
        "BZ_GLISTER_BANDS",
        "BZ_GLISTER_CONTROL",
        "BZ_GLISTER_CELL_AIR",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    placements = plan(*CHUNK)
    by_column = {(p["bx"], p["bz"]): p for p in placements}
    placed = by_column.get(PLACED_COLUMN)
    if placed is None:
        problems.append(f"oracle plan has no placement at {PLACED_COLUMN}")
    elif tuple(placed["band"]) != BAND:
        problems.append(f"oracle plan band at {PLACED_COLUMN} is {placed['band']}, expected {BAND}")
    if CELL[1] != BAND[0] or TOP_CELL[1] != BAND[-1]:
        problems.append("pinned e2e cell y values disagree with the oracle band")
    if ABOVE_CELL[1] != BAND[-1] + 1 or BELOW_CELL[1] != BAND[0] - 1:
        problems.append("pinned e2e neighbour cells disagree with the oracle band")
    if material(ABOVE_CELL[0], ABOVE_CELL[1], ABOVE_CELL[2], 3) != "minecraft:honeycomb_block":
        problems.append("the block above the band is not plain honeycomb (the fillUpward stop)")
    if (DIFF_CELL[0], DIFF_CELL[2]) == PLACED_COLUMN and DIFF_CELL[1] in BAND:
        problems.append("the differential cell lies inside the written band")
    if material(DIFF_CELL[0], DIFF_CELL[1], DIFF_CELL[2], 1) != "minecraft:honeycomb_block":
        problems.append("the differential cell is not plain honeycomb")
    diff_noise = wro.noise3_improve_xz(SEED, DIFF_CELL[0] * 0.015, 0.0, DIFF_CELL[2] * 0.015)
    if classify(diff_noise)[0] != "fill":
        problems.append("the differential cell's noise is not in the fill band")
    if tn.biome_index([CENTER[0] >> 2, 0, CENTER[1] >> 2], SEED) != BIOME_INDEX:
        problems.append("the chunk readout cell is not bumbling_beepartments at y 0")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK GLISTER_CELL = {want_vars['GLISTER_CELL']} "
        f"(glistering_honey_crystal[facing=down], noise {placed['noise']:+.6f} "
        f"bits={placed['noise_bits']:08x}, band y {BAND[0]}..{BAND[1]})"
    )
    print(
        f"OK GLISTER_TOP_CELL = {want_vars['GLISTER_TOP_CELL']} (the band's top block)"
    )
    print(
        f"OK GLISTER_ABOVE_CELL = {want_vars['GLISTER_ABOVE_CELL']} "
        f"(minecraft:honeycomb_block, the fillUpward stop)"
    )
    print(
        f"OK GLISTER_DIFF_CELL = {want_vars['GLISTER_DIFF_CELL']} "
        f"(minecraft:honeycomb_block, noise {diff_noise:+.6f} in the fill band)"
    )
    print(
        f"E2E ORACLE CHECK OK: {len(placements)} glistering_honey_crystal_ceiling_bands "
        f"placement at chunk {CHUNK} seed {SEED} matches the pinned e2e cells"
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
        placements = plan(cx, cz)
        print(f"chunk ({cx},{cz}) origin [{cx * 16},0,{cz * 16}] seed {SEED}: {len(placements)} placements")
        for p in placements:
            print(
                f"  ({p['bx']},{p['bz']}) ceiling={p['ceiling']} "
                f"band={p['band'][0]}..{p['band'][-1]} ({len(p['band'])} blocks) "
                f"noise={p['noise']:+.6f} bits={p['noise_bits']:08x}"
            )
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.error("--selftest, --plan SEED CX CZ or --check-e2e PATH is required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
