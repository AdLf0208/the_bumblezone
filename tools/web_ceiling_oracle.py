#!/usr/bin/env python3
"""Independent oracle for the carried `web_ceiling` feature type.

The jar's `the_bumblezone:web_ceiling` configured feature is `{}` and is
placed in `bumbling_beepartments` step 5 as
`the_bumblezone:web_ceiling_middle` with the vanilla placement chain:

  1. `minecraft:count` with the constant `90`: 90 copies of the chunk origin
     (no random draw);
  2. `minecraft:in_square`: `nextInt(16)` on x and z per copy;
  3. `minecraft:height_range` uniform absolute 100..136:
     `100 + nextInt(37)` per copy;
  4. `minecraft:environment_scan` up, `max_steps` 32, allowed
     `minecraft:air` at offset `[0, 0, 0]`, target
     `the_bumblezone:glistering_honey_crystal` or
     `the_bumblezone:filled_porous_honeycomb_block` at offset `[0, 1, 0]`:
     from the drawn air position it scans upward while the current block is
     air, emitting the first position whose block above is a target block
     (the engine also checks the position after the 32nd step);
  5. `the_bumblezone:web_ceiling` (`WebCeiling.place`): at the emitted
     origin, when the block above is non-air and the origin is exactly
     `minecraft:air`, draw `nextBoolean()` (true -> X, false -> Z) and
     `5 + nextInt(4)` (5..8), then write downward from the origin while the
     cell is air: `redstone_honey_web` for `i <= length / 2` and `honey_web`
     after (`i > length / 2`), with the chosen axis property set
     (`X` northsouth, `Z` eastwest), default `power=0` on the redstone web,
     and no block updates. Earlier copies' web writes are visible to later
     copies' environment_scan and origin air checks: in the pinned chunk copy
     0 writes its X strip first, so copy 40's upward scan hits that honey_web
     and emits nothing (the origin-air check would refuse it as well).

The engine's modifier chain runs each `count` copy through the remaining
modifiers and the feature body before the next copy, so the feature random
stream interleaves the per-copy in_square/height draws with the feature's
`nextBoolean`/`nextInt(4)` draws exactly as replayed here. The step-5 index
comes from the authored biome feature graph (`wax_oracle.feature_step_order`):
`web_wall` is index 0 and `web_ceiling_middle` is index 1 after 0.1.27.
`bumbling_beepartments` has no `cave_air` (no carried caves feature), so
step 5's `web_wall` does nothing in this chunk; step 0's
`glistering_honey_crystal_ceiling_bands` only replaces the filled-porous
ceiling bottom with glistering crystal, which is also an environment_scan
target. The pinned chunk is (-16, -15) at seed 20261105, the same force-loaded
bumbling chunk the glister oracle uses; its ceiling bottom is filled porous
at 7 of 256 columns (the target columns) and plain honeycomb elsewhere.

This tool re-derives the placements in plain Python from the carried value
contracts and `tools/terrain_noise.py`'s terrain/biome/surface samplers - no
Rust and no packaged byte is used.

    python3 tools/web_ceiling_oracle.py --selftest
    python3 tools/web_ceiling_oracle.py --plan 20261105 -16 -15
    python3 tools/web_ceiling_oracle.py --check-e2e tools/e2e.sh
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glister_oracle as go  # noqa: E402
import terrain_noise as tn  # noqa: E402
import wax_oracle as wo  # noqa: E402
import wax_stone_oracle as wso  # noqa: E402

SEED = 20261105
CHUNK = (-16, -15)
ORIGIN = (-256, -240)
CENTER = (-248, -232)
BIOME = "the_bumblezone:bumbling_beepartments"
BIOME_INDEX = 8
PLACED = "the_bumblezone:web_ceiling_middle"
PLACED_SHORT = "web_ceiling_middle"
FEATURE_SEED = 6237364520061845793
STEP = 5
INDEX = 1
COUNT = 90
LENGTH_BASE = 5
LENGTH_SPREAD = 4
HEIGHT_MIN = 100
HEIGHT_MAX = 136
SCAN_STEPS = 32
PLACEMENT_COUNT = 3
WRITE_COUNT = 17
REDSTONE_COUNT = 10
HONEY_COUNT = 7
# The 90 count copies that emit an environment_scan origin: copy index, the
# in_square offsets, the height draw, the emitted origin, the axis draw
# (nextBoolean: true -> X, false -> Z) and the 5 + nextInt(4) length. Copy 40
# draws the same in_square/height as copy 0, but its scan upward hits the
# honey_web copy 0 wrote, so it emits nothing; the feature's own origin air
# check would refuse the occupied origin too.
DRAWS = (
    (0, 0, 9, 111, (-256, 115, -231), True, "X", 5),
    (18, 1, 8, 110, (-255, 116, -232), True, "X", 5),
    (20, 1, 9, 103, (-255, 116, -231), False, "Z", 7),
)
# The 3 strips: copy 0's 5-cell X strip at (-256, -231), copy 18's 5-cell X
# strip at (-255, -232) and copy 20's 7-cell Z strip at (-255, -231).
REDSTONE_Z_CELL = (-255, 116, -231)
REDSTONE_Z_STATE = "redstone_honey_web:eastwest=true,power=0"
HONEY_Z_CELL = (-255, 111, -231)
HONEY_Z_STATE = "honey_web:eastwest=true"
REDSTONE_X_CELL = (-255, 116, -232)
REDSTONE_X_STATE = "redstone_honey_web:northsouth=true,power=0"
HONEY_X_CELL = (-255, 113, -232)
HONEY_X_STATE = "honey_web:northsouth=true"
# Copy 0's strip at the origin copy 40 would have reused: it stays the X
# (northsouth) strip because the later scan/air check refuses the web.
KEPT_REDSTONE_CELL = (-256, 115, -231)
KEPT_REDSTONE_STATE = "redstone_honey_web:northsouth=true,power=0"
KEPT_HONEY_CELL = (-256, 111, -231)
KEPT_HONEY_STATE = "honey_web:northsouth=true"
# (-256, 100, -231): an air cell below the strips with all six neighbours air,
# so neither web_ceiling nor step 6's sticky_honey_residue_feature writes it.
DIFF_CELL = (-256, 100, -231)
FINAL_CELLS = {
    KEPT_REDSTONE_CELL: KEPT_REDSTONE_STATE,
    (-256, 114, -231): "redstone_honey_web:northsouth=true,power=0",
    (-256, 113, -231): "redstone_honey_web:northsouth=true,power=0",
    (-256, 112, -231): "honey_web:northsouth=true",
    KEPT_HONEY_CELL: KEPT_HONEY_STATE,
    REDSTONE_X_CELL: REDSTONE_X_STATE,
    (-255, 115, -232): "redstone_honey_web:northsouth=true,power=0",
    (-255, 114, -232): "redstone_honey_web:northsouth=true,power=0",
    HONEY_X_CELL: HONEY_X_STATE,
    (-255, 112, -232): "honey_web:northsouth=true",
    REDSTONE_Z_CELL: REDSTONE_Z_STATE,
    (-255, 115, -231): "redstone_honey_web:eastwest=true,power=0",
    (-255, 114, -231): "redstone_honey_web:eastwest=true,power=0",
    (-255, 113, -231): "redstone_honey_web:eastwest=true,power=0",
    (-255, 112, -231): "honey_web:eastwest=true",
    HONEY_Z_CELL: HONEY_Z_STATE,
    (-255, 110, -231): "honey_web:eastwest=true",
}
BUMBLING_READOUT = (
    "the_bumblezone:bumbling_beepartments features: 12 entries in steps 0,3,4,5,6,8; "
    "carvers 0; 12 placed ids -> 10 types (5 carried); "
    "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
    "carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0); "
    "carried the_bumblezone:web_wall (step 5); "
    "carried the_bumblezone:web_ceiling_middle (step 5); "
    "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
)

_CONTRACT = json.loads((ROOT / "tools/feature_contract.json").read_text())


class WorldgenRandom(wo.WorldgenRandom):
    """The wrapped WorldgenRandom adapter plus `next_boolean`."""

    def next_boolean(self) -> bool:
        return self.next_bits(1) != 0


def column_info(cx: int, cz: int) -> dict[tuple[int, int], tuple[int, int | None, str | None]]:
    """(floor_top, ceiling_bottom, ceiling-bottom material) per column."""
    ox, oz = cx * 16, cz * 16
    info = {}
    for x in range(16):
        for z in range(16):
            bx, bz = ox + x, oz + z
            bottom = go.ceiling_bottom(bx, bz)
            top = wso.floor_top(bx, bz)
            material = go.material(bx, bottom, bz, 1) if bottom is not None else None
            info[(bx, bz)] = (top, bottom, material)
    return info


def placement_chain() -> list[dict]:
    chain = _CONTRACT["placement"][PLACED]
    if not isinstance(chain, list):
        raise SystemExit(f"FAIL {PLACED}: placement is not a list")
    return chain


def simulate(cx: int = CHUNK[0], cz: int = CHUNK[1]) -> dict:
    """The pinned chunk after step 5's `web_ceiling_middle`."""
    ox, oz = cx * 16, cz * 16
    info = column_info(cx, cz)
    state: dict[tuple[int, int, int], str] = {}

    def block_at(x: int, y: int, z: int) -> str:
        if (x, y, z) in state:
            return "web"
        if (x >> 4) != cx or (z >> 4) != cz:
            bottom = go.ceiling_bottom(x, z)
            top = wso.floor_top(x, z)
            if y <= top:
                return "solid"
            if bottom is not None and y >= bottom:
                if y == bottom and go.material(x, bottom, z, 1) == (
                    "the_bumblezone:filled_porous_honeycomb_block"
                ):
                    return "filled_porous"
                return "ceiling"
            return "air"
        top, bottom, material = info[(x, z)]
        if y <= top:
            return "solid"
        if bottom is not None and y >= bottom:
            if y == bottom and material == "the_bumblezone:filled_porous_honeycomb_block":
                return "filled_porous"
            return "ceiling"
        return "air"

    def is_air(state: str) -> bool:
        return state in ("air", "cave_air")

    def is_target(x: int, y: int, z: int) -> bool:
        # Both glistering_honey_crystal (written by step 0 over filled porous)
        # and filled_porous_honeycomb_block are target blocks.
        return block_at(x, y, z) == "filled_porous"

    rng = WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, ox, oz)
    index = wo.feature_index(PLACED_SHORT, STEP)
    rng.set_feature_seed(feature_seed, index, STEP)
    chain = placement_chain()
    count = int(chain[0]["count"])
    draws = []
    placed = []
    for copy in range(count):
        dx = rng.next_int_bound(16)
        dz = rng.next_int_bound(16)
        y0 = HEIGHT_MIN + rng.next_int_bound(HEIGHT_MAX - HEIGHT_MIN + 1)
        pos = [ox + dx, y0, oz + dz]
        emitted = None
        if is_air(block_at(*pos)):
            for _ in range(SCAN_STEPS):
                if is_target(pos[0], pos[1] + 1, pos[2]):
                    emitted = tuple(pos)
                    break
                pos[1] += 1
                if pos[1] > 255:
                    break
                if not is_air(block_at(*pos)):
                    break
            if emitted is None and pos[1] <= 255 and is_target(pos[0], pos[1] + 1, pos[2]):
                emitted = tuple(pos)
        if emitted is None:
            continue
        ex, ey, ez = emitted
        # WebCeiling.place: above non-air, origin exactly minecraft:air.
        if is_air(block_at(ex, ey + 1, ez)) or block_at(ex, ey, ez) != "air":
            continue
        flag = rng.next_boolean()
        axis = "X" if flag else "Z"
        length = LENGTH_BASE + rng.next_int_bound(LENGTH_SPREAD)
        prop = "northsouth" if axis == "X" else "eastwest"
        cells = []
        cy = ey
        for i in range(length):
            if not is_air(block_at(ex, cy, ez)):
                break
            if i > length // 2:
                cell_state = f"honey_web:{prop}=true"
            else:
                cell_state = f"redstone_honey_web:{prop}=true,power=0"
            state[(ex, cy, ez)] = cell_state
            cells.append(((ex, cy, ez), cell_state))
            cy -= 1
        placed.append(
            {
                "copy": copy,
                "dx": dx,
                "dz": dz,
                "y0": y0,
                "origin": emitted,
                "axis": axis,
                "length": length,
                "cells": cells,
            }
        )
        draws.append((copy, dx, dz, y0, emitted, flag, axis, length))
    return {
        "feature_seed": feature_seed,
        "index": index,
        "draws": draws,
        "placed": placed,
        "state": state,
        "block_at": block_at,
    }


def selftest() -> int:
    bad = 0
    chain = placement_chain()
    if [m["type"] for m in chain] != [
        "minecraft:count",
        "minecraft:in_square",
        "minecraft:height_range",
        "minecraft:environment_scan",
    ]:
        print(f"FAIL placement chain types {chain}", file=sys.stderr)
        bad += 1
    else:
        if chain[0].get("count") != COUNT:
            print(f"FAIL count {chain[0]}", file=sys.stderr)
            bad += 1
        height = chain[2].get("height", {})
        if (
            height.get("type") != "minecraft:uniform"
            or height.get("min_inclusive") != {"absolute": HEIGHT_MIN}
            or height.get("max_inclusive") != {"absolute": HEIGHT_MAX}
        ):
            print(f"FAIL height_range {chain[2]}", file=sys.stderr)
            bad += 1
        scan = chain[3]
        if (
            scan.get("direction_of_search") != "up"
            or scan.get("max_steps") != SCAN_STEPS
            or scan.get("allowed_search_condition", {}).get("blocks") != "minecraft:air"
            or scan.get("allowed_search_condition", {}).get("offset") != [0, 0, 0]
            or scan.get("target_condition", {}).get("offset") != [0, 1, 0]
            or scan.get("target_condition", {}).get("blocks")
            != [
                "the_bumblezone:glistering_honey_crystal",
                "the_bumblezone:filled_porous_honeycomb_block",
            ]
        ):
            print(f"FAIL environment_scan {scan}", file=sys.stderr)
            bad += 1
    if _CONTRACT["configs"].get("web_ceiling") != {}:
        print("FAIL web_ceiling config is not {}", file=sys.stderr)
        bad += 1
    if _CONTRACT["types"].get("the_bumblezone:web_ceiling_middle") != "the_bumblezone:web_ceiling":
        print("FAIL web_ceiling_middle type", file=sys.stderr)
        bad += 1
    biomes = [
        name
        for name, row in _CONTRACT["biomes"].items()
        if len(row["steps"]) > STEP and PLACED in row["steps"][STEP]
    ]
    if biomes != ["bumbling_beepartments"]:
        print(f"FAIL step-5 biomes {biomes}", file=sys.stderr)
        bad += 1
    order = wo.feature_step_order()
    if order.get(STEP) != [
        "the_bumblezone:web_wall",
        "the_bumblezone:web_ceiling_middle",
    ]:
        print(f"FAIL step-5 order {order.get(STEP)}", file=sys.stderr)
        bad += 1
    if wo.feature_index(PLACED_SHORT, STEP) != INDEX:
        print(f"FAIL step-5 index {wo.feature_index(PLACED_SHORT, STEP)} != {INDEX}", file=sys.stderr)
        bad += 1
    if order.get(0) != [
        "the_bumblezone:pollinated_caves",
        "the_bumblezone:wax_and_stone_surface_bands",
        "the_bumblezone:beehive_beeswax_boundaries",
        "the_bumblezone:carvable_wax_roads",
        "the_bumblezone:glistering_honey_crystal_ceiling_bands",
    ]:
        print(f"FAIL step-0 order drifted: {order.get(0)}", file=sys.stderr)
        bad += 1
    if order.get(4) != [
        "the_bumblezone:pollinated_surface_thick",
        "the_bumblezone:pollinated_surface_thin",
    ]:
        print(f"FAIL step-4 order drifted: {order.get(4)}", file=sys.stderr)
        bad += 1
    if order.get(6) != [
        "the_bumblezone:sticky_honey_residue_feature",
        "the_bumblezone:sticky_honey_residue_common_ceiling",
        "the_bumblezone:sticky_honey_residue_common_floor",
        "the_bumblezone:sticky_honey_residue_common",
    ]:
        print(f"FAIL step-6 order drifted: {order.get(6)}", file=sys.stderr)
        bad += 1
    if tn.biome_index([CENTER[0] >> 2, 0, CENTER[1] >> 2], SEED) != BIOME_INDEX:
        print("FAIL the pinned chunk centre is not bumbling_beepartments (8)", file=sys.stderr)
        bad += 1
    result = simulate()
    if result["feature_seed"] != FEATURE_SEED:
        print(f"FAIL feature seed {result['feature_seed']} != {FEATURE_SEED}", file=sys.stderr)
        bad += 1
    if result["index"] != INDEX:
        print(f"FAIL step-5 index {result['index']} != {INDEX}", file=sys.stderr)
        bad += 1
    if result["draws"] != list(DRAWS):
        print(f"FAIL draws {result['draws']}", file=sys.stderr)
        bad += 1
    if len(result["placed"]) != PLACEMENT_COUNT:
        print(f"FAIL placement count {len(result['placed'])} != {PLACEMENT_COUNT}", file=sys.stderr)
        bad += 1
    if result["state"] != FINAL_CELLS:
        print(f"FAIL final cells {result['state']}", file=sys.stderr)
        bad += 1
    redstone = sum(1 for s in result["state"].values() if s.startswith("redstone_honey_web"))
    honey = sum(1 for s in result["state"].values() if s.startswith("honey_web"))
    if len(result["state"]) != WRITE_COUNT or redstone != REDSTONE_COUNT or honey != HONEY_COUNT:
        print(
            f"FAIL write counts total={len(result['state'])} redstone={redstone} honey={honey}",
            file=sys.stderr,
        )
        bad += 1
    block_at = result["block_at"]
    if result["state"].get(REDSTONE_Z_CELL) != REDSTONE_Z_STATE:
        print(f"FAIL pinned redstone cell {result['state'].get(REDSTONE_Z_CELL)!r}", file=sys.stderr)
        bad += 1
    if result["state"].get(HONEY_Z_CELL) != HONEY_Z_STATE:
        print(f"FAIL pinned honey cell {result['state'].get(HONEY_Z_CELL)!r}", file=sys.stderr)
        bad += 1
    if result["state"].get(REDSTONE_X_CELL) != REDSTONE_X_STATE:
        print(f"FAIL pinned X redstone cell {result['state'].get(REDSTONE_X_CELL)!r}", file=sys.stderr)
        bad += 1
    if result["state"].get(HONEY_X_CELL) != HONEY_X_STATE:
        print(f"FAIL pinned X honey cell {result['state'].get(HONEY_X_CELL)!r}", file=sys.stderr)
        bad += 1
    if result["state"].get(KEPT_REDSTONE_CELL) != KEPT_REDSTONE_STATE:
        print(
            f"FAIL kept first-strip cell {result['state'].get(KEPT_REDSTONE_CELL)!r}",
            file=sys.stderr,
        )
        bad += 1
    if result["state"].get(KEPT_HONEY_CELL) != KEPT_HONEY_STATE:
        print(
            f"FAIL kept first-strip honey cell {result['state'].get(KEPT_HONEY_CELL)!r}",
            file=sys.stderr,
        )
        bad += 1
    if DIFF_CELL in result["state"] or block_at(*DIFF_CELL) != "air":
        print(f"FAIL differential cell {DIFF_CELL} is written or not air", file=sys.stderr)
        bad += 1
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        neighbour = (DIFF_CELL[0] + dx, DIFF_CELL[1] + dy, DIFF_CELL[2] + dz)
        if block_at(*neighbour) != "air":
            print(f"FAIL differential cell neighbour {neighbour} is not air", file=sys.stderr)
            bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        "SELFTEST OK: the web_ceiling placement chain matches the jar values; step-5 "
        "order has web_wall at 0 and web_ceiling_middle at 1 and step 0/4/6 orders are "
        f"unchanged; chunk {CHUNK} feature seed {FEATURE_SEED} places {PLACEMENT_COUNT} "
        f"strips ({WRITE_COUNT} cells: {REDSTONE_COUNT} redstone_honey_web, {HONEY_COUNT} "
        f"honey_web) with pinned redstone {REDSTONE_Z_CELL} ({REDSTONE_Z_STATE}) and "
        f"honey {HONEY_Z_CELL} ({HONEY_Z_STATE}), the X strip {REDSTONE_X_CELL}/"
        f"{HONEY_X_CELL}, the kept first strip {KEPT_REDSTONE_CELL}/"
        f"{KEPT_HONEY_CELL}, and the untouched air differential cell {DIFF_CELL}"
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
    result = simulate()
    want_vars = {
        "WEB_CEILING_X": str(ORIGIN[0]),
        "WEB_CEILING_Z": str(ORIGIN[1]),
        "WEB_CEILING_CENTER_X": str(CENTER[0]),
        "WEB_CEILING_CENTER_Z": str(CENTER[1]),
        "WEB_CEILING_REDSTONE_CELL": " ".join(map(str, REDSTONE_Z_CELL)),
        "WEB_CEILING_HONEY_CELL": " ".join(map(str, HONEY_Z_CELL)),
        "WEB_CEILING_REDSTONE_X_CELL": " ".join(map(str, REDSTONE_X_CELL)),
        "WEB_CEILING_HONEY_X_CELL": " ".join(map(str, HONEY_X_CELL)),
        "WEB_CEILING_KEPT_CELL": " ".join(map(str, KEPT_REDSTONE_CELL)),
        "WEB_CEILING_KEPT_HONEY_CELL": " ".join(map(str, KEPT_HONEY_CELL)),
        "WEB_CEILING_DIFF_CELL": " ".join(map(str, DIFF_CELL)),
        "WEB_CEILING_BIOME": f"| biome {BIOME} ({BIOME_INDEX})",
        "GLISTER_BUMBLING_READOUT": BUMBLING_READOUT,
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    if result["state"] != FINAL_CELLS:
        problems.append("simulated final cells differ from FINAL_CELLS")
    if result["state"].get(REDSTONE_Z_CELL) != REDSTONE_Z_STATE:
        problems.append(f"pinned redstone cell {REDSTONE_Z_CELL} is {result['state'].get(REDSTONE_Z_CELL)!r}")
    if result["state"].get(HONEY_Z_CELL) != HONEY_Z_STATE:
        problems.append(f"pinned honey cell {HONEY_Z_CELL} is {result['state'].get(HONEY_Z_CELL)!r}")
    if result["state"].get(REDSTONE_X_CELL) != REDSTONE_X_STATE:
        problems.append(f"pinned X redstone cell {REDSTONE_X_CELL} is {result['state'].get(REDSTONE_X_CELL)!r}")
    if result["state"].get(HONEY_X_CELL) != HONEY_X_STATE:
        problems.append(f"pinned X honey cell {HONEY_X_CELL} is {result['state'].get(HONEY_X_CELL)!r}")
    if result["state"].get(KEPT_REDSTONE_CELL) != KEPT_REDSTONE_STATE:
        problems.append(f"kept first-strip cell {KEPT_REDSTONE_CELL} is {result['state'].get(KEPT_REDSTONE_CELL)!r}")
    if result["state"].get(KEPT_HONEY_CELL) != KEPT_HONEY_STATE:
        problems.append(f"kept first-strip honey cell {KEPT_HONEY_CELL} is {result['state'].get(KEPT_HONEY_CELL)!r}")
    if DIFF_CELL in result["state"] or result["block_at"](*DIFF_CELL) != "air":
        problems.append(f"differential cell {DIFF_CELL} is written or not air")
    for marker in (
        "web_ceiling_oracle.py",
        "--check-e2e",
        "BZ_WEB_CEILING",
        "BZ_WEB_CEILING_POWER",
        "BZ_WEB_CEILING_X",
        "BZ_WEB_CEILING_HONEY",
        "BZ_WEB_CEILING_HONEY_X",
        "BZ_WEB_CEILING_KEPT",
        "BZ_WEB_CEILING_KEPT_HONEY",
        "BZ_WEB_CEILING_KEPT_NEG",
        "BZ_WEB_CEILING_DIFF",
        "BZ_WEB_CEILING_DIFF_AIR",
        "BZ_WEB_CEILING_CONTROL",
        "BZ_WEB_CEILING_SUMMARY",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK WEB_CEILING_REDSTONE_CELL = {' '.join(map(str, REDSTONE_Z_CELL))} "
        f"({REDSTONE_Z_STATE}); WEB_CEILING_HONEY_CELL = {' '.join(map(str, HONEY_Z_CELL))} "
        f"({HONEY_Z_STATE}); WEB_CEILING_REDSTONE_X_CELL = "
        f"{' '.join(map(str, REDSTONE_X_CELL))} ({REDSTONE_X_STATE}); "
        f"WEB_CEILING_HONEY_X_CELL = {' '.join(map(str, HONEY_X_CELL))} ({HONEY_X_STATE}); "
        f"WEB_CEILING_KEPT_CELL = {' '.join(map(str, KEPT_REDSTONE_CELL))} ({KEPT_REDSTONE_STATE}); "
        f"WEB_CEILING_KEPT_HONEY_CELL = {' '.join(map(str, KEPT_HONEY_CELL))} ({KEPT_HONEY_STATE}); "
        f"WEB_CEILING_DIFF_CELL = {' '.join(map(str, DIFF_CELL))} (untouched air)"
    )
    print(
        f"E2E ORACLE CHECK OK: {PLACEMENT_COUNT} web_ceiling strips ({WRITE_COUNT} cells: "
        f"{REDSTONE_COUNT} redstone_honey_web, {HONEY_COUNT} honey_web) at chunk {CHUNK} "
        f"seed {SEED} (step 5 index {INDEX}) match the pinned e2e cells"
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
        result = simulate(cx, cz)
        print(
            f"chunk ({cx},{cz}) origin [{cx * 16},0,{cz * 16}] seed {SEED} "
            f"feature seed {result['feature_seed']} step-5 index {result['index']} "
            f"placements {len(result['placed'])} cells {len(result['state'])}"
        )
        for entry in result["placed"]:
            print(
                f"  copy {entry['copy']} dx {entry['dx']} dz {entry['dz']} y0 {entry['y0']} "
                f"origin {entry['origin']} axis {entry['axis']} length {entry['length']}"
            )
        for pos, cell_state in sorted(result["state"].items()):
            print(f"    {pos} {cell_state}")
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
