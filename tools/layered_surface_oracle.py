#!/usr/bin/env python3
"""Independent oracle for the carried `layered_block_surface` feature type.

The jar's `the_bumblezone:layered_block_surface` feature (the configured
features `pollinated_surface_thin` in `the_bumblezone:pollinated_fields` step 4
with height 1 and `pollinated_surface_thick` in `the_bumblezone:pollinated_pillar`
step 4 with height 3; both placed features have the jar's empty placement list)
runs once per decorated chunk at the chunk origin. For each of the 16x16
columns, in x-outer/z-inner order, it:

  1. reads the chunk section's stored noise biome at the column's y 255 quart
     (`UnsafeBulkSectionAccess.getBiome`, before the block-position zoom);
  2. if that biome is not the configured biome: skips the column when it is in
     `biome_tag_to_not_fuzz_into` (`the_bumblezone:pollinated`), else probes
     the four horizontal directions (north, east, south, west) two blocks away
     and, when a target biome is found there, draws `nextBoolean()`: the first
     true keeps the column with `lowerPile = true`, and no true skips it;
  3. scans y from 255 down to sea level - 1 (39) for a non-air block with an
     empty fluid state, the exact `minecraft:air` block above it, not a
     `pile_of_pollen` / `pile_of_pollen_suspicious` block, and a sturdy upward
     face (`isFaceSturdy(..., UP)`);
  4. writes upward for `height` blocks (`y + height < 255`), checking that
     each block above the first is air, with the top block (`height ==
     configHeight`) drawing `OpenSimplex2F(seed).noise3_Classic(x * 0.035f,
     y * 0.015f + height, z * 0.035f)` and mapping `|noise|` to
     `clamp(1, (int)((|noise| * 0.63 + 0.4) * 8), 8)`, halving that layer for
     a `lowerPile` column (`max(1, layer / 2)`);
  5. draws `nextFloat() < rareStateChance` when `height < configHeight ||
     layerHeight == 8` and writes `pile_of_pollen_suspicious[dusted=0]` on a
     hit, otherwise `pile_of_pollen[layers=layerHeight]`.

The game seeds a placed feature with `set_feature_seed(decoration_seed,
step_local_index, step)`; this tool replays the pin's `build_features_per_step`
over the authored biome JSONs to derive the step-local indices (thin 1, thick 0
in step 4; the step-0 order is unchanged).

This tool re-derives the placements in plain Python from the carried value
contracts (`tools/terrain_contract.json`, `tools/surface_contract.json`) and
`tools/terrain_noise.py`'s terrain/biome/surface samplers - no Rust and no
packaged byte. It is the independent expected value for the e2e's pinned cells
and the Rust unit tests' noise vectors:

    python3 tools/layered_surface_oracle.py --selftest
    python3 tools/layered_surface_oracle.py --plan 20261105 -3 1
    python3 tools/layered_surface_oracle.py --check-e2e tools/e2e.sh
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import terrain_noise as tn  # noqa: E402
import wax_oracle as wo  # noqa: E402
import wax_stone_oracle as wso  # noqa: E402

SEED = 20261105
CHUNK = (-3, 1)
ORIGIN = (-48, 16)
CENTER = (-40, 24)
RARE_CELL = (-40, 61, 18)
LAYER8_CELL = (-42, 59, 17)
LAYER5_CELL = (-48, 56, 16)
LAYER3_CELL = (-48, 65, 25)
LAYER7_CELL = (-45, 55, 16)
DIFF_CELL = (-239, 43, 10)
DIFF_CHUNK = (-15, 0)
THICK_CHUNK = (-8, -4)
BIOME = "the_bumblezone:pollinated_fields"
BIOME_INDEX = 2
THICK_BIOME = "the_bumblezone:pollinated_pillar"
THICK_BIOME_INDEX = 3
TAG = ("the_bumblezone:pollinated_pillar", "the_bumblezone:pollinated_fields")
FUZZ_DIRECTIONS = ((0, -2), (2, 0), (0, 2), (-2, 0))
MAX_Y = 255
SEA_LEVEL = 40
POLLEN_FIELDS_READOUT = (
    "the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; "
    "carvers 0; 19 placed ids -> 13 types (2 carried); "
    "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
    "carried the_bumblezone:pollinated_surface_thin (step 4)"
)
POLLEN_PILLAR_READOUT = (
    "the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8; "
    "carvers 0; 14 placed ids -> 13 types (2 carried); "
    "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
    "carried the_bumblezone:pollinated_surface_thick (step 4)"
)

_NOISE = wso.OpenSimplex2F(SEED)
_CEILING_CACHE: dict[tuple[int, int], int | None] = {}


def stored_biome_at_quart(quart: list[int]) -> str:
    return tn.BIOMES[tn.biome_index(quart, SEED)]


def stored_biome_at(x: int, y: int, z: int) -> str:
    return stored_biome_at_quart([x >> 2, y >> 2, z >> 2])


def layer_height(noise: float) -> int:
    """Java `max(1, (int)(((|noise| * 0.63D) + 0.4D) * 8D))` clamped to 8."""
    value = int((abs(float(noise)) * 0.63 + 0.4) * 8.0)
    return min(8, max(1, value))


def lower_pile(layer: int) -> int:
    """Java `max(1, layerHeight / 2)`."""
    return max(1, layer // 2)


def noise_draw(x: int, y: int, z: int, height: int) -> float:
    """Java `noise3_Classic(x * 0.035f, y * 0.015f + height, z * 0.035f)`."""
    fx = wso._f32(x * wso._f32(0.035))
    fy = wso._f32(wso._f32(y * wso._f32(0.015)) + height)
    fz = wso._f32(z * wso._f32(0.035))
    return _NOISE.noise3_classic(fx, fy, fz)


def _bits(value: float) -> int:
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def feature_step_order() -> dict[int, list[str]]:
    """Replay the pin's `build_features_per_step` over the authored biomes.

    The game's `ResolvedBiomeSource::possible_biomes()` is a `BTreeSet`, so the
    registered biome source's biomes arrive sorted by id; the graph walk is the
    pin's post-order reversed into each step's feature list.
    """
    files = sorted((ROOT / "data/the_bumblezone/worldgen/biome").glob("*.json"))
    biome_lists = []
    for path in files:
        data = json.loads(path.read_text())
        steps = [[str(f) for f in step] for step in data.get("features") or []]
        biome_lists.append(("the_bumblezone:" + path.stem, steps))
    encountered: list[str] = []
    ident: dict[str, int] = {}
    graph: dict[tuple[int, int], set[tuple[int, int]]] = {}
    for _name, steps in biome_lists:
        previous = None
        for step, features in enumerate(steps):
            for feature in features:
                if feature not in ident:
                    ident[feature] = len(encountered)
                    encountered.append(feature)
                node = (step, ident[feature])
                graph.setdefault(node, set())
                if previous is not None:
                    graph[previous].add(node)
                previous = node
    colors: dict[tuple[int, int], int] = {}
    ordered: list[tuple[int, int]] = []
    stack: list[tuple[tuple[int, int], bool]] = []
    for root in sorted(graph):
        if colors.get(root) == 2:
            continue
        stack.append((root, False))
        while stack:
            node, finish = stack.pop()
            if finish:
                colors[node] = 2
                ordered.append(node)
                continue
            if colors.get(node) == 2:
                continue
            if colors.get(node) == 1:
                raise SystemExit("FAIL feature order cycle")
            colors[node] = 1
            stack.append((node, True))
            for nxt in reversed(sorted(graph[node])):
                stack.append((nxt, False))
    result: dict[int, list[str]] = {}
    for step, index in reversed(ordered):
        result.setdefault(step, []).append(encountered[index])
    return result


def seed_index(placed: str, step: int) -> int:
    order = feature_step_order().get(step, [])
    return order.index(f"the_bumblezone:{placed}")


def ceiling_bottom(x: int, z: int) -> int | None:
    key = (x, z)
    if key in _CEILING_CACHE:
        return _CEILING_CACHE[key]
    biome = wso._BIOME_FN.sample(x, z, SEED)
    bottom = None
    for y in range(255, 99, -1):
        if wso._density(x, y, z, biome) > 0.0:
            bottom = y
        elif bottom is not None:
            break
    _CEILING_CACHE[key] = bottom
    return bottom


def air_at(x: int, y: int, z: int, top: int) -> bool:
    if y <= top:
        return False
    if y < 100:
        return True
    bottom = ceiling_bottom(x, z)
    return bottom is None or y < bottom


def plan(
    cx: int,
    cz: int,
    placed: str = "pollinated_surface_thin",
    step: int = 4,
    height: int = 1,
    rare_chance: float = 0.1,
    target: str = BIOME,
) -> list[dict]:
    """Every column the feature writes in chunk (cx, cz), with its cells."""
    index = seed_index(placed, step)
    rng = wo.WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, cx * 16, cz * 16)
    rng.set_feature_seed(feature_seed, index, step)
    ox, oz = cx * 16, cz * 16
    entries = []
    for x in range(16):
        for z in range(16):
            bx, bz = ox + x, oz + z
            lower = False
            cur = stored_biome_at(bx, MAX_Y, bz)
            if cur != target:
                if cur in TAG:
                    continue
                skip = True
                for dx, dz in FUZZ_DIRECTIONS:
                    nearby = stored_biome_at(bx + dx, MAX_Y, bz + dz)
                    if nearby == target and rng.next_bits(1) != 0:
                        skip = False
                        lower = True
                        break
                if skip:
                    continue
            top = wso.floor_top(bx, bz)
            # The scan starts at y 255 (no previous block) and ends at
            # seaLevel - 1 = 39; the floor top is the only sturdy surface
            # with air above it, and it must lie inside the scan.
            if top < SEA_LEVEL - 1 or top >= MAX_Y:
                continue
            material = wso.top_material(bx, bz, top)
            cells = []
            for h in range(1, height + 1):
                if top + h >= MAX_Y:
                    break
                if h > 1 and not air_at(bx, top + h, bz, top):
                    break
                layer = 8
                noise = None
                if h == height:
                    noise = noise_draw(bx, top, bz, h)
                    layer = layer_height(noise)
                if lower:
                    layer = lower_pile(layer)
                rare = False
                if (h < height or layer == 8) and rng.next_float() < wso._f32(rare_chance):
                    rare = True
                cells.append(
                    {
                        "y": top + h,
                        "layer": layer,
                        "rare": rare,
                        "noise": noise,
                        "noise_bits": _bits(noise) if noise is not None else None,
                    }
                )
            entries.append(
                {
                    "bx": bx,
                    "bz": bz,
                    "top": top,
                    "lower": lower,
                    "cur": cur,
                    "material": material,
                    "cells": cells,
                }
            )
    return entries


def thick_plan(cx: int = THICK_CHUNK[0], cz: int = THICK_CHUNK[1]) -> list[dict]:
    return plan(
        cx,
        cz,
        placed="pollinated_surface_thick",
        step=4,
        height=3,
        rare_chance=0.01,
        target=THICK_BIOME,
    )


def selftest() -> int:
    bad = 0
    vectors = [
        (20261105, -2.39, 0.10, 0.0, 0x3FCF4C7933A00F89),
        (20261105, -2.56, -2.28, 0.0, 0xBFDC41EB6AAD6111),
        (0, 0.3, -0.7, 1.1, 0x3FC556FD06035578),
        (1, 0.3, -0.7, 1.1, 0xBFDC2421A5062119),
        (-1, 0.3, -0.7, 1.1, 0xBFD35C939A9EB5CB),
    ]
    for seed, x, y, z, want in vectors:
        got = _bits(wso.OpenSimplex2F(seed).noise3_classic(x, y, z))
        if got != want:
            print(
                f"FAIL OpenSimplex2F({seed}).noise3_Classic({x},{y},{z}): {got:016x} != {want:016x}",
                file=sys.stderr,
            )
            bad += 1
    cell_vectors = [
        (RARE_CELL, 0xBFEEEA1BBEAF6CC9),
        (LAYER8_CELL, 0xBFEEE18F8D0F50EC),
        (LAYER5_CELL, 0xBFE04680751A346D),
    ]
    for cell, want in cell_vectors:
        bx, place_y, bz = cell
        got = _bits(noise_draw(bx, place_y - 1, bz, 1))
        if got != want:
            print(f"FAIL noise cell {cell}: {got:016x} != {want:016x}", file=sys.stderr)
            bad += 1
    cases = [
        (0.0, 3),
        (0.95, 7),
        (0.96, 8),
        (-1.0, 8),
        (-0.1244022277999445, 3),
        (-0.5086061751513974, 5),
    ]
    for value, want in cases:
        got = layer_height(value)
        if got != want:
            print(f"FAIL layer_height({value}): {got} != {want}", file=sys.stderr)
            bad += 1
    for layer, want in ((8, 4), (5, 2), (3, 1), (1, 1)):
        if lower_pile(layer) != want:
            print(f"FAIL lower_pile({layer}): {lower_pile(layer)} != {want}", file=sys.stderr)
            bad += 1
    order = feature_step_order()
    step0 = order.get(0, [])
    step4 = order.get(4, [])
    want_step0 = [
        "the_bumblezone:wax_and_stone_surface_bands",
        "the_bumblezone:beehive_beeswax_boundaries",
        "the_bumblezone:carvable_wax_roads",
        "the_bumblezone:glistering_honey_crystal_ceiling_bands",
    ]
    want_step4 = [
        "the_bumblezone:pollinated_surface_thick",
        "the_bumblezone:pollinated_surface_thin",
    ]
    if step0 != want_step0:
        print(f"FAIL step-0 order {step0} != {want_step0}", file=sys.stderr)
        bad += 1
    if step4 != want_step4:
        print(f"FAIL step-4 order {step4} != {want_step4}", file=sys.stderr)
        bad += 1
    entries = plan(*CHUNK)
    if len(entries) != 256:
        print(f"FAIL thin plan count {len(entries)} != 256", file=sys.stderr)
        bad += 1
    by_cell = {(e["bx"], c["y"], e["bz"]): (e, c) for e in entries for c in e["cells"]}
    want_cells = [
        (RARE_CELL, 8, True),
        (LAYER8_CELL, 8, False),
        (LAYER5_CELL, 5, False),
        (LAYER3_CELL, 3, False),
        (LAYER7_CELL, 7, False),
    ]
    for cell, layer, rare in want_cells:
        got = by_cell.get(cell)
        if got is None:
            print(f"FAIL thin plan has no cell {cell}", file=sys.stderr)
            bad += 1
        elif got[1]["layer"] != layer or got[1]["rare"] != rare:
            print(f"FAIL thin plan cell {cell}: {got[1]} != layer {layer} rare {rare}", file=sys.stderr)
            bad += 1
    rares = [(e["bx"], c["y"], e["bz"]) for e in entries for c in e["cells"] if c["rare"]]
    if rares != [RARE_CELL]:
        print(f"FAIL thin rare cells {rares} != [{RARE_CELL}]", file=sys.stderr)
        bad += 1
    layers = sorted({c["layer"] for e in entries for c in e["cells"]})
    if layers != [3, 4, 5, 6, 7, 8]:
        print(f"FAIL thin layers {layers}", file=sys.stderr)
        bad += 1
    if stored_biome_at(CENTER[0], 0, CENTER[1]) != BIOME:
        print("FAIL the chunk centre is not pollinated_fields at y 0", file=sys.stderr)
        bad += 1
    if tn.biome_index([CENTER[0] >> 2, 0, CENTER[1] >> 2], SEED) != BIOME_INDEX:
        print("FAIL the chunk centre index is not 2", file=sys.stderr)
        bad += 1
    if stored_biome_at(RARE_CELL[0], MAX_Y, RARE_CELL[2]) != BIOME:
        print("FAIL the rare cell's y-255 stored biome is not pollinated_fields", file=sys.stderr)
        bad += 1
    if by_cell[RARE_CELL][0]["material"] != "the_bumblezone:porous_honeycomb_block":
        print("FAIL the rare cell's floor material is not porous honeycomb", file=sys.stderr)
        bad += 1
    thick = thick_plan()
    if len(thick) != 22 or not all(e["lower"] for e in thick):
        print(f"FAIL thick plan count/lower: {len(thick)}", file=sys.stderr)
        bad += 1
    thick_layers = sorted({c["layer"] for e in thick for c in e["cells"]})
    if thick_layers != [1, 2, 3, 4]:
        print(f"FAIL thick layers {thick_layers}", file=sys.stderr)
        bad += 1
    if any(c["rare"] for e in thick for c in e["cells"]):
        print("FAIL thick plan drew a rare state unexpectedly", file=sys.stderr)
        bad += 1
    if stored_biome_at(THICK_CHUNK[0] * 16 + 8, 0, THICK_CHUNK[1] * 16 + 8) != THICK_BIOME:
        print("FAIL the thick chunk centre is not pollinated_pillar", file=sys.stderr)
        bad += 1
    if tn.biome_index(
        [THICK_CHUNK[0] * 16 + 8 >> 2, 0, THICK_CHUNK[1] * 16 + 8 >> 2], SEED
    ) != THICK_BIOME_INDEX:
        print("FAIL the thick chunk centre index is not 3", file=sys.stderr)
        bad += 1
    diff_biome = stored_biome_at(DIFF_CELL[0], MAX_Y, DIFF_CELL[2])
    if diff_biome != "the_bumblezone:hive_pillar":
        print(f"FAIL the differential column's y-255 biome is {diff_biome}", file=sys.stderr)
        bad += 1
    if wso.floor_top(DIFF_CELL[0], DIFF_CELL[2]) != DIFF_CELL[1] - 1:
        print("FAIL the differential floor top drifted", file=sys.stderr)
        bad += 1
    if wso.top_material(DIFF_CELL[0], DIFF_CELL[2], DIFF_CELL[1] - 1) != "minecraft:grass_block[snowy=false]":
        print("FAIL the differential surface material drifted", file=sys.stderr)
        bad += 1
    if plan(*DIFF_CHUNK):
        print("FAIL the thin feature's biome gate passed a column in the floral chunk", file=sys.stderr)
        bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        "SELFTEST OK: 5 OpenSimplex2F reference vectors and 3 pinned cell draws match bit-for-bit; "
        f"step-4 order is thick 0 / thin 1 and step 0 is unchanged; plan {CHUNK} has "
        f"{len(entries)} pollen columns with layers {layers} and 1 rare cell; "
        f"thick plan {THICK_CHUNK} has {len(thick)} lowered columns"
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
        "POLLEN_X": str(ORIGIN[0]),
        "POLLEN_Z": str(ORIGIN[1]),
        "POLLEN_CENTER_X": str(CENTER[0]),
        "POLLEN_CENTER_Z": str(CENTER[1]),
        "POLLEN_RARE_CELL": " ".join(map(str, RARE_CELL)),
        "POLLEN_LAYER8_CELL": " ".join(map(str, LAYER8_CELL)),
        "POLLEN_LAYER5_CELL": " ".join(map(str, LAYER5_CELL)),
        "POLLEN_LAYER3_CELL": " ".join(map(str, LAYER3_CELL)),
        "POLLEN_LAYER7_CELL": " ".join(map(str, LAYER7_CELL)),
        "POLLEN_DIFF_CELL": " ".join(map(str, DIFF_CELL)),
        "POLLEN_BIOME": f"| biome {BIOME} ({BIOME_INDEX})",
        "POLLEN_FIELDS_READOUT": POLLEN_FIELDS_READOUT,
        "POLLEN_PILLAR_READOUT": POLLEN_PILLAR_READOUT,
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    for marker in (
        "layered_surface_oracle.py",
        "--check-e2e",
        "BZ_POLLEN_SURFACE",
        "BZ_POLLEN_RARE",
        "BZ_POLLEN_LAYER5",
        "BZ_POLLEN_LAYER3",
        "BZ_POLLEN_LAYER7",
        "BZ_POLLEN_DIFF_AIR",
        "BZ_POLLEN_DIFF_PILE",
        "BZ_POLLEN_CONTROL",
        "BZ_POLLEN_SUMMARY",
        "BZ_POLLEN_CELL_AIR",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    entries = plan(*CHUNK)
    by_cell = {(e["bx"], c["y"], e["bz"]): c for e in entries for c in e["cells"]}
    for cell, layer, rare in (
        (RARE_CELL, 8, True),
        (LAYER8_CELL, 8, False),
        (LAYER5_CELL, 5, False),
        (LAYER3_CELL, 3, False),
        (LAYER7_CELL, 7, False),
    ):
        got = by_cell.get(cell)
        if got is None:
            problems.append(f"oracle plan has no cell {cell}")
        elif got["layer"] != layer or got["rare"] != rare:
            problems.append(f"oracle cell {cell} is {got}, expected layer {layer} rare {rare}")
    if stored_biome_at(CENTER[0], 0, CENTER[1]) != BIOME:
        problems.append("the chunk centre readout is not pollinated_fields at y 0")
    if stored_biome_at(RARE_CELL[0], MAX_Y, RARE_CELL[2]) != BIOME:
        problems.append("the rare cell's y-255 stored biome is not pollinated_fields")
    if stored_biome_at(DIFF_CELL[0], MAX_Y, DIFF_CELL[2]) != "the_bumblezone:hive_pillar":
        problems.append("the differential column's y-255 biome is not hive_pillar")
    if wso.floor_top(DIFF_CELL[0], DIFF_CELL[2]) != DIFF_CELL[1] - 1:
        problems.append("the differential column's floor top disagrees with the pinned cell")
    if plan(*DIFF_CHUNK):
        problems.append("the thin feature's biome gate passed a column in the floral chunk")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK POLLEN_SURFACE_CELL = {' '.join(map(str, LAYER8_CELL))} "
        f"(pile_of_pollen[layers=8], noise {by_cell[LAYER8_CELL]['noise']:+.6f} "
        f"bits={by_cell[LAYER8_CELL]['noise_bits']:016x})"
    )
    print(
        f"OK POLLEN_RARE_CELL = {' '.join(map(str, RARE_CELL))} "
        f"(pile_of_pollen_suspicious[dusted=0], noise {by_cell[RARE_CELL]['noise']:+.6f} "
        f"bits={by_cell[RARE_CELL]['noise_bits']:016x}, layer 8)"
    )
    print(
        f"OK POLLEN_LAYER5_CELL = {' '.join(map(str, LAYER5_CELL))} "
        f"(pile_of_pollen[layers=5], noise {by_cell[LAYER5_CELL]['noise']:+.6f})"
    )
    print(
        f"OK POLLEN_DIFF_CELL = {' '.join(map(str, DIFF_CELL))} "
        f"(hive_pillar at y 255, floor top {DIFF_CELL[1] - 1}, air, no pile)"
    )
    print(
        f"E2E ORACLE CHECK OK: {len(entries)} layered_block_surface surface columns at "
        f"chunk {CHUNK} seed {SEED} match the pinned e2e cells"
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
        entries = plan(cx, cz)
        print(f"chunk ({cx},{cz}) origin [{cx * 16},0,{cz * 16}] seed {SEED}: {len(entries)} columns")
        for e in entries:
            cell = e["cells"][0]
            print(
                f"  ({e['bx']},{cell['y']},{e['bz']}) top={e['top']} layer={cell['layer']} "
                f"rare={cell['rare']} lower={e['lower']} material={e['material']} "
                f"noise={cell['noise']:+.6f} bits={cell['noise_bits']:016x}"
            )
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.error("--selftest, --plan SEED CX CZ or --check-e2e PATH is required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
