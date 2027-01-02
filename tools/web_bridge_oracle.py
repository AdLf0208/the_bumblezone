#!/usr/bin/env python3
"""Independent oracle for the carried `web_bridge` feature type.

The jar's `the_bumblezone:web_bridge` configured feature is `{}` and its two
placed features `web_bridge_lower` / `web_bridge_upper` are installed in step 5
of `crystal_canyon`, `hive_pillar`, `hive_wall` and `sugar_water_floor` after
`web_wall`. Both placement chains are the jar's:

  1. `minecraft:count` with a `weighted_list` IntProvider:
     `web_bridge_lower` distribution `0` weight 9 / `1` weight 1 (one bounded
     draw `nextInt(10)`: 0..8 -> 0 copies, 9 -> 1 copy);
     `web_bridge_upper` distribution `0` weight 7 / `1` weight 1 (one bounded
     draw `nextInt(8)`: 0..6 -> 0 copies, 7 -> 1 copy);
  2. `the_bumblezone:fixed_offset` with `offset` `[8, 0, 8]`: the chunk origin
     becomes the chunk middle column (origin + [8, 0, 8]);
  3. `minecraft:height_range` with a `trapezoid` provider, plateau 75:
     lower absolute 50..90 (range 40 <= plateau -> uniform `nextInt(41) + 50`),
     upper absolute 140..210 (range 70 <= plateau -> uniform `nextInt(71) + 140`);
  4. `minecraft:block_predicate_filter` `matching_blocks` `minecraft:air` at
     offset `[0, 0, 0]`: keeps the position only when that block is air;
  5. `the_bumblezone:web_bridge` (`WebBridge.place`): refuses unless the origin
     is exactly `minecraft:air`; draws the f32 slope
     `(nextFloat() - 0.5) * 2 * 30`; scans west up to 20 blocks for the first
     non-air block (air/cave_air skipped; it must be in the
     `the_bumblezone:web_bridge/valid_surfaces` tag or the bridge refuses; the
     port matches the tag's carried members - `honey_block`, `honeycomb_block`,
     `porous_honeycomb_block`, `filled_porous_honeycomb_block`, `carvable_wax`
     - by block key as well as the live tag, because the decoration feature's
     tag table does not bind a mod-authored block tag),
     then walks east from that anchor `origin.x - start.x + 20` steps with
     `yOffset += 0.36397022f * (slope / 30)` and the overflow move
     `yOffset -= 1 * signum(yOffset); pos.move(UP, (int)(1 * signum(yOffset)))`,
     looking for the far valid surface. A span shorter than 7 blocks refuses;
     otherwise `base = 3 + absDx / 10` and it writes `honey_web[eastwest=true]`
     with no block updates in the three end arch rings at each anchor
     (`4 - ring` horizontal, half-height `(base / 3) * (ring + 1)`, three
     half-heights tall) and in the main span column `i = 0..absDx` (half-width
     `(int)(base * min(max(pow(|half - i| / half, 0.75), 0.4f), 1.0))`, lowest
     y `start.y + (int)yAcc - halfWidth` with `yAcc += dy / absDx` in f32),
     running 25 sticky honey residue attempts with `nextInt(5) - 2` offsets on
     the two end columns and on every non-space cell (space = air, pile of
     pollen or sticky honey residue). The jar always returns false.

The pinned chunk is (-15, 0) `[-240, 0, 0]` at seed 20261105: its y=0 biome is
floral_meadow (the wax-roads chunk the e2e already force-loads), and the
decoration feature selection unions the 3x3 chunk columns' biomes, so the four
web_bridge biomes are present there and both placed features run (the lower
count draw is 0, the upper draws 1 at y 151). The bridge spans the open air
between the two solid terrain walls at x -241 and x -224: start (-241, 151, 8)
and end (-224, 147, 8), 17 blocks apart, writing 94 honey_web cells (93 inside
the chunk) and 9 sticky honey residue cells (in the neighbour chunk -14, 0).
The pinned in-chunk cells are (-240, 151, 8), (-232, 150, 8) and (-225, 148, 8)
`honey_web[eastwest=true]`; the origin (-232, 151, 8) and (-232, 147, 8) stay
air. No other carried feature writes in the bridge box: glistering checks the
zoomed y=100 biome (never bumbling_beepartments in this chunk), web_wall needs
cave_air at the chunk middle column, web_ceiling_middle's targets lie above
y 168, layered_surface checks the y=255 stored biome (hive_pillar), and the
pollinated_caves changes never touch x -256..-209, y 135..165.

This tool re-derives the placements in plain Python from the carried value
contracts and `tools/terrain_noise.py`'s terrain/biome/surface samplers - no
Rust and no packaged byte is used.

    python3 tools/web_bridge_oracle.py --selftest
    python3 tools/web_bridge_oracle.py --plan 20261105 -15 0
    python3 tools/web_bridge_oracle.py --check-e2e tools/e2e.sh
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
import wax_oracle as wo  # noqa: E402

SEED = 20261105
CHUNK = (-15, 0)
ORIGIN = (-240, 0)
CENTER = (-232, 8)
BIOME = "the_bumblezone:floral_meadow"
BIOME_INDEX = 6
PLACED_LOWER = "the_bumblezone:web_bridge_lower"
PLACED_UPPER = "the_bumblezone:web_bridge_upper"
STEP = 5
LOWER_INDEX = 1
UPPER_INDEX = 2
FEATURE_SEED = -2168131966583472479
UPPER_COUNT_DRAW = 7
UPPER_Y = 151
UPPER_ORIGIN = (-232, 151, 8)
UPPER_START = (-241, 151, 8)
UPPER_END = (-224, 147, 8)
UPPER_ABS_DX = 17
UPPER_DY = -4
UPPER_BASE = 4
UPPER_SLOPE_BITS = 0xC1AC175C
UPPER_STEP_BITS = 0xBE859FA8
WRITE_COUNT = 94
WRITE_IN_CHUNK = 93
STICKY_COUNT = 9
# The pinned in-chunk honey_web[eastwest=true] cells of the main span.
BRIDGE_CELL = (-240, 151, 8)
BRIDGE_MID_CELL = (-232, 150, 8)
BRIDGE_END_CELL = (-225, 148, 8)
BRIDGE_STATE = "the_bumblezone:honey_web[eastwest=true]"
# The origin and a cell below the span stay air.
ORIGIN_CELL = (-232, 151, 8)
DIFF_CELL = (-232, 147, 8)
# The four biomes whose step 5 names the two placed features (jar order:
# web_wall, web_bridge_lower, web_bridge_upper).
WEB_BRIDGE_BIOMES = (
    "crystal_canyon",
    "hive_pillar",
    "hive_wall",
    "sugar_water_floor",
)
EXPECTED_STEP_ORDER = [
    "the_bumblezone:web_wall",
    "the_bumblezone:web_bridge_lower",
    "the_bumblezone:web_bridge_upper",
    "the_bumblezone:web_ceiling_middle",
]
VALID_SURFACES = {
    "minecraft:honey_block",
    "minecraft:honeycomb_block",
    "the_bumblezone:porous_honeycomb_block",
    "the_bumblezone:filled_porous_honeycomb_block",
    "the_bumblezone:empty_honeycomb_brood_block",
    "the_bumblezone:honeycomb_brood_block",
    "the_bumblezone:carvable_wax",
}
READOUTS = {
    "crystal_canyon": (
        "the_bumblezone:crystal_canyon features: 22 entries in steps 0,3,4,5,6,7,8; "
        "carvers 0; 22 placed ids -> 14 types (8 carried); "
        "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
        "carried the_bumblezone:web_wall (step 5); "
        "carried the_bumblezone:web_bridge_lower (step 5); "
        "carried the_bumblezone:web_bridge_upper (step 5); "
        "carried the_bumblezone:honey_crystals_super_common (step 6); "
        "carried the_bumblezone:honey_crystals_common (step 6); "
        "carried the_bumblezone:sticky_honey_residue_feature (step 6); "
        "carried the_bumblezone:sticky_honey_residue_common (step 6)"
    ),
    "hive_pillar": (
        "the_bumblezone:hive_pillar features: 17 entries in steps 0,3,4,5,6,8; "
        "carvers 0; 17 placed ids -> 14 types (6 carried); "
        "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
        "carried the_bumblezone:web_wall (step 5); "
        "carried the_bumblezone:web_bridge_lower (step 5); "
        "carried the_bumblezone:web_bridge_upper (step 5); "
        "carried the_bumblezone:honey_crystals_uncommon (step 6); "
        "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
    ),
    "hive_wall": (
        "the_bumblezone:hive_wall features: 17 entries in steps 0,3,4,5,6,8; "
        "carvers 0; 17 placed ids -> 14 types (6 carried); "
        "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
        "carried the_bumblezone:web_wall (step 5); "
        "carried the_bumblezone:web_bridge_lower (step 5); "
        "carried the_bumblezone:web_bridge_upper (step 5); "
        "carried the_bumblezone:honey_crystals_common (step 6); "
        "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
    ),
    "sugar_water_floor": (
        "the_bumblezone:sugar_water_floor features: 22 entries in steps 0,3,4,5,6,7,8; "
        "carvers 0; 22 placed ids -> 14 types (6 carried); "
        "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
        "carried the_bumblezone:web_wall (step 5); "
        "carried the_bumblezone:web_bridge_lower (step 5); "
        "carried the_bumblezone:web_bridge_upper (step 5); "
        "carried the_bumblezone:honey_crystals_rare (step 6); "
        "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
    ),
}

_CONTRACT = json.loads((ROOT / "tools/feature_contract.json").read_text())
_TERRAIN = json.loads((ROOT / "tools/terrain_contract.json").read_text())
_SURFACE_CONTRACT = json.loads((ROOT / "tools/surface_contract.json").read_text())
_FLOOR_NOISE = tn.NormalNoise(_TERRAIN["deferred"]["the_bumblezone:floor noise"], SEED)
_CEILING_NOISE = tn.NormalNoise(_TERRAIN["deferred"]["the_bumblezone:ceiling noise"], SEED)
_BIOME_FN = tn.BiomeFunction(_TERRAIN["biome_function"])
_ZOOM = tn.BiomeZoom(SEED)
_SURFACE = tn.SurfaceSystem(SEED, _SURFACE_CONTRACT)
_CLAMP = _TERRAIN["final_density_clamp"]

_BIOME_TERM_CACHE: dict[tuple[int, int], float] = {}
_DENSITY_CACHE: dict[tuple[int, int, int], float] = {}


def f32(value: float) -> float:
    return struct.unpack("f", struct.pack("f", value))[0]


def f32bits(value: float) -> int:
    return struct.unpack("I", struct.pack("f", f32(value)))[0]


def biome_term(x: int, z: int) -> float:
    key = (x, z)
    cached = _BIOME_TERM_CACHE.get(key)
    if cached is None:
        cached = _BIOME_FN.sample(x, z, SEED)
        _BIOME_TERM_CACHE[key] = cached
    return cached


def density(x: int, y: int, z: int) -> float:
    key = (x, y, z)
    cached = _DENSITY_CACHE.get(key)
    if cached is not None:
        return cached
    biome = biome_term(x, z)
    floor = tn.gradient(_TERRAIN["floor_gradient"], y) + _FLOOR_NOISE.sample(x, y, z)
    ceiling = tn.gradient(_TERRAIN["ceiling_gradient"], y) + _CEILING_NOISE.sample(x, y, z)
    base = (
        tn.gradient(_TERRAIN["floor_final"], y)
        + tn.gradient(_TERRAIN["ceiling_final"], y)
        + tn.gradient(_TERRAIN["coast"], y)
        + max(floor, ceiling)
    )
    value = min(_CLAMP["max"], max(_CLAMP["min"], base + biome))
    _DENSITY_CACHE[key] = value
    return value


def solid(x: int, y: int, z: int) -> bool:
    return density(x, y, z) > 0.0


_COLUMN_CACHE: dict[tuple[int, int, int], str] = {}


def terrain_block(x: int, y: int, z: int) -> str:
    """The surface-stage block at one terrain cell (air or the material)."""
    key = (x, y, z)
    cached = _COLUMN_CACHE.get(key)
    if cached is not None:
        return cached
    if not solid(x, y, z):
        value = "minecraft:air"
    else:
        top = y
        while top + 1 <= 255 and solid(x, top + 1, z):
            top += 1
        bottom = y
        while bottom - 1 >= 0 and solid(x, bottom - 1, z):
            bottom -= 1
        material = _SURFACE.material(
            _SURFACE.rule,
            _SURFACE.context(
                x, y, z, stone_above=top - y + 1, stone_below=y - bottom + 1
            ),
        )
        value = material or "minecraft:honeycomb_block"
    _COLUMN_CACHE[key] = value
    return value


def is_air(name: str) -> bool:
    return name in ("minecraft:air", "minecraft:cave_air", "minecraft:void_air")


def is_scan_air(name: str) -> bool:
    return name in ("minecraft:air", "minecraft:cave_air")


def is_valid_surface(name: str) -> bool:
    return name in VALID_SURFACES or name.startswith("the_bumblezone:carvable_wax")


def is_valid_space(name: str) -> bool:
    return (
        is_air(name)
        or name == "the_bumblezone:pile_of_pollen"
        or name.startswith("the_bumblezone:sticky_honey_residue")
    )


def is_full_cube(name: str) -> bool:
    if is_air(name) or name.startswith("the_bumblezone:sticky_honey_residue"):
        return False
    if name.startswith("the_bumblezone:honey_web") or name.startswith(
        "the_bumblezone:redstone_honey_web"
    ):
        return False
    if name.startswith("the_bumblezone:pile_of_pollen"):
        return False
    return True


def next_float_f32(rng: wo.WorldgenRandom) -> float:
    return f32(f32(rng.next_bits(24)) * f32(1.0 / 16_777_216.0))


def java_signum(value: float) -> float:
    if value > 0.0:
        return 1.0
    if value < 0.0:
        return -1.0
    return 0.0


def slope_from_float(draw: float) -> float:
    return f32(f32(f32(draw - f32(0.5)) * f32(2.0)) * f32(30.0))


def slope_step(slope: float) -> float:
    return f32(f32(0.36397022) * f32(slope / f32(30.0)))


def placement_chain(placed: str) -> list[dict]:
    chain = _CONTRACT["placement"].get(placed)
    if not isinstance(chain, list):
        raise SystemExit(f"FAIL {placed}: placement is not a list")
    return chain


def sticky_place(state: dict, pos: tuple[int, int, int]) -> str | None:
    """The jar's StickyHoneyResidueFeature at one position; returns its state."""
    x, y, z = pos
    name = state.get(pos) or terrain_block(x, y, z)
    if not is_air(name):
        return None
    faces = (
        ("down", 0, -1, 0),
        ("up", 0, 1, 0),
        ("north", 0, 0, -1),
        ("south", 0, 0, 1),
        ("west", -1, 0, 0),
        ("east", 1, 0, 0),
    )
    attached = {}
    for face, dx, dy, dz in faces:
        neighbor = (x + dx, y + dy, z + dz)
        attached[face] = is_full_cube(state.get(neighbor) or terrain_block(*neighbor))
    if not any(attached.values()):
        return None
    chunk = (x >> 4, z >> 4)
    for face, dx, _, dz in faces:
        if face in ("north", "south", "west", "east"):
            neighbor = (x + dx, z + dz)
            if (neighbor[0] >> 4, neighbor[1] >> 4) != chunk:
                attached[face] = False
    if not any(attached.values()):
        return None
    props = ",".join(
        f"{face}={'true' if attached[face] else 'false'}"
        for face, _, _, _ in faces
    )
    return f"the_bumblezone:sticky_honey_residue[{props}]"


def web_bridge_place(
    rng: wo.WorldgenRandom,
    origin: tuple[int, int, int],
    state: dict,
) -> dict:
    """One `WebBridge.place` call at `origin`; records the outcome."""
    def block_at(pos: tuple[int, int, int]) -> str:
        return state.get(pos) or terrain_block(*pos)

    result: dict = {"origin": origin, "writes": [], "stickies": [], "placed": False}
    if block_at(origin) != "minecraft:air":
        result["refused"] = f"origin not air: {block_at(origin)}"
        return result
    draw = next_float_f32(rng)
    slope = slope_from_float(draw)
    result["next_float"] = draw
    result["slope"] = slope
    result["slope_bits"] = f32bits(slope)
    # West scan: up to 20 blocks, air/cave_air skipped, first solid must be a
    # valid surface.
    x, y, z = origin
    start = None
    for _ in range(20):
        x -= 1
        name = block_at((x, y, z))
        if is_scan_air(name):
            continue
        if not is_valid_surface(name):
            result["refused"] = f"west invalid surface at {(x, y, z)}: {name}"
            return result
        start = (x, y, z)
        break
    if start is None:
        result["refused"] = "no start"
        return result
    result["start"] = start
    # East scan from the anchor.
    distance = origin[0] - start[0] + 20
    step = slope_step(slope)
    result["step"] = step
    result["step_bits"] = f32bits(step)
    y_offset = f32(0.0)
    cx, cy, cz = start
    end = None
    for _ in range(distance):
        cx += 1
        y_offset = f32(y_offset + step)
        if abs(y_offset) >= 1.0:
            y_offset = f32(y_offset - f32(1.0 * java_signum(y_offset)))
            cy += int(f32(1.0 * java_signum(y_offset)))
        name = block_at((cx, cy, cz))
        if is_scan_air(name):
            continue
        if not is_valid_surface(name):
            result["refused"] = f"east invalid surface at {(cx, cy, cz)}: {name}"
            return result
        end = (cx, cy, cz)
        break
    if end is None:
        result["refused"] = "no end"
        return result
    result["end"] = end
    abs_dx = abs(end[0] - start[0])
    dy = end[1] - start[1]
    result["abs_dx"] = abs_dx
    result["dy"] = dy
    if abs_dx < 7:
        result["refused"] = f"absDx {abs_dx} < 7"
        return result
    base = 3 + abs_dx // 10
    result["base"] = base
    result["placed"] = True

    def write_web(pos: tuple[int, int, int]) -> None:
        name = block_at(pos)
        if is_valid_space(name):
            state[pos] = BRIDGE_STATE
            result["writes"].append(pos)

    def sticky_attempts(pos: tuple[int, int, int]) -> None:
        px, py, pz = pos
        for _ in range(25):
            dx = rng.next_int_bound(5) - 2
            dy_ = rng.next_int_bound(5) - 2
            dz = rng.next_int_bound(5) - 2
            target = (px + dx, py + dy_, pz + dz)
            placed = sticky_place(state, target)
            if placed is not None:
                state[target] = placed
                result["stickies"].append(target)

    # Start arches: rings 1..=3, west 4 - ring, down halfH.
    for ring in range(1, 4):
        half_h = (base // 3) * (ring + 1)
        px, py, pz = start[0] - (4 - ring), start[1] - half_h, start[2]
        for _ in range(-half_h, 2 * half_h):
            write_web((px, py, pz))
            py += 1
    # Main span.
    half = abs_dx // 2
    span_step = f32(f32(dy) / f32(abs_dx))
    result["span_step_bits"] = f32bits(span_step)
    y_acc = f32(0.0)
    for i in range(abs_dx + 1):
        ratio = f32(f32(abs(half - i)) / f32(half))
        factor = min(max(math.pow(ratio, 0.75), 0.4000000059604645), 1.0)
        width = int(f32(base) * factor)
        y_acc = f32(y_acc + span_step)
        px = start[0] + i
        py = start[1] + int(y_acc) - width
        pz = start[2]
        for _ in range(-width, 2 * width):
            name = block_at((px, py, pz))
            was_space = is_valid_space(name)
            write_web((px, py, pz))
            if i == 0 or i == abs_dx or not was_space:
                sticky_attempts((px, py, pz))
            py += 1
    # End arches: rings 3..=1, east 4 - ring, up -halfH.
    for ring in range(3, 0, -1):
        half_h = (base // 3) * (ring + 1)
        px, py, pz = end[0] + (4 - ring), end[1] - half_h, end[2]
        for _ in range(-half_h, 2 * half_h):
            write_web((px, py, pz))
            py += 1
    return result


def run_placed(
    placed: str,
    index: int,
    cx: int,
    cz: int,
    state: dict,
) -> dict:
    """Evaluate one placed feature's jar chain at chunk (cx, cz)."""
    ox, oz = cx * 16, cz * 16
    rng = wo.WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, ox, oz)
    rng.set_feature_seed(feature_seed, index, STEP)
    chain = placement_chain(placed)
    out: dict = {
        "placed": placed,
        "feature_seed": feature_seed,
        "index": index,
        "chain": chain,
        "copies": [],
        "placements": [],
    }
    # 1. count (weighted_list IntProvider).
    count_mod = chain[0]
    distribution = count_mod["count"]["distribution"]
    total = sum(int(entry["weight"]) for entry in distribution)
    draw = rng.next_int_bound(total)
    cumulative = 0
    count = 0
    for entry in distribution:
        cumulative += int(entry["weight"])
        if draw < cumulative:
            count = int(entry["data"])
            break
    out["count_draw"] = draw
    out["count_total"] = total
    out["count"] = count
    for copy in range(count):
        pos = [ox, 0, oz]
        # 2. fixed_offset: origin + offset.
        offset = chain[1]["offset"]
        pos = [pos[0] + int(offset[0]), pos[1] + int(offset[1]), pos[2] + int(offset[2])]
        # 3. height_range (trapezoid; plateau >= range is uniform).
        height = chain[2]["height"]
        lo = int(height["min_inclusive"]["absolute"])
        hi = int(height["max_inclusive"]["absolute"])
        plateau = int(height.get("plateau", 0))
        span = hi - lo
        if plateau >= span:
            y = lo + rng.next_int_bound(span + 1)
        else:
            slope = (span - plateau) // 2
            middle = span - slope
            left = rng.next_int_bound(middle + 1)
            right = rng.next_int_bound(slope + 1)
            y = lo + left + right
        pos = [pos[0], y, pos[2]]
        # 4. block_predicate_filter matching_blocks air at offset [0,0,0].
        predicate = chain[3]["predicate"]
        offset = predicate.get("offset", [0, 0, 0])
        probe = (pos[0] + offset[0], pos[1] + offset[1], pos[2] + offset[2])
        name = state.get(probe) or terrain_block(*probe)
        if name != predicate["blocks"]:
            out["copies"].append({"copy": copy, "pos": tuple(pos), "filtered": name})
            continue
        out["copies"].append({"copy": copy, "pos": tuple(pos)})
        result = web_bridge_place(rng, tuple(pos), state)
        out["placements"].append(result)
    return out


def simulate(cx: int = CHUNK[0], cz: int = CHUNK[1]) -> dict:
    """The pinned chunk after both web_bridge placed features."""
    state: dict[tuple[int, int, int], str] = {}
    lower = run_placed(PLACED_LOWER, LOWER_INDEX, cx, cz, state)
    upper = run_placed(PLACED_UPPER, UPPER_INDEX, cx, cz, state)
    writes = []
    stickies = []
    for run in (lower, upper):
        for placement in run["placements"]:
            writes.extend(placement["writes"])
            stickies.extend(placement["stickies"])
    in_chunk = sum(
        1 for x, _, z in writes if (x >> 4, z >> 4) == (cx, cz)
    )
    return {
        "feature_seed": lower["feature_seed"],
        "lower": lower,
        "upper": upper,
        "state": state,
        "writes": writes,
        "stickies": stickies,
        "in_chunk": in_chunk,
        "block_at": lambda x, y, z: state.get((x, y, z)) or terrain_block(x, y, z),
    }


def selftest() -> int:
    bad = 0
    # Contract values: configured feature {}, both placed features on the
    # web_bridge type, the four biomes' step 5 and the step-5 order/indices.
    if _CONTRACT["configs"].get("web_bridge") != {}:
        print("FAIL web_bridge config is not {}", file=sys.stderr)
        bad += 1
    for placed in (PLACED_LOWER, PLACED_UPPER):
        if _CONTRACT["types"].get(placed) != "the_bumblezone:web_bridge":
            print(f"FAIL {placed} type", file=sys.stderr)
            bad += 1
        if _CONTRACT["configured"].get(placed) != "the_bumblezone:web_bridge":
            print(f"FAIL {placed} configured id", file=sys.stderr)
            bad += 1
    for placed, weights, lo, hi in (
        (PLACED_LOWER, [(0, 9), (1, 1)], 50, 90),
        (PLACED_UPPER, [(0, 7), (1, 1)], 140, 210),
    ):
        chain = placement_chain(placed)
        if [m["type"] for m in chain] != [
            "minecraft:count",
            "the_bumblezone:fixed_offset",
            "minecraft:height_range",
            "minecraft:block_predicate_filter",
        ]:
            print(f"FAIL {placed} placement chain types {chain}", file=sys.stderr)
            bad += 1
            continue
        got_weights = [
            (int(e["data"]), int(e["weight"]))
            for e in chain[0]["count"]["distribution"]
        ]
        if chain[0]["count"].get("type") != "minecraft:weighted_list" or got_weights != weights:
            print(f"FAIL {placed} count {chain[0]}", file=sys.stderr)
            bad += 1
        if chain[1].get("offset") != [8, 0, 8]:
            print(f"FAIL {placed} fixed_offset {chain[1]}", file=sys.stderr)
            bad += 1
        height = chain[2].get("height", {})
        if (
            height.get("type") != "minecraft:trapezoid"
            or height.get("plateau") != 75
            or height.get("min_inclusive") != {"absolute": lo}
            or height.get("max_inclusive") != {"absolute": hi}
        ):
            print(f"FAIL {placed} height_range {chain[2]}", file=sys.stderr)
            bad += 1
        predicate = chain[3].get("predicate", {})
        if (
            predicate.get("type") != "minecraft:matching_blocks"
            or predicate.get("blocks") != "minecraft:air"
            or predicate.get("offset") != [0, 0, 0]
        ):
            print(f"FAIL {placed} block_predicate_filter {chain[3]}", file=sys.stderr)
            bad += 1
    biomes = sorted(
        name
        for name, row in _CONTRACT["biomes"].items()
        if len(row["steps"]) > STEP
        and PLACED_LOWER in row["steps"][STEP]
        and PLACED_UPPER in row["steps"][STEP]
    )
    if biomes != sorted(WEB_BRIDGE_BIOMES):
        print(f"FAIL step-5 biomes {biomes}", file=sys.stderr)
        bad += 1
    for biome in WEB_BRIDGE_BIOMES:
        step5 = _CONTRACT["biomes"][biome]["steps"][STEP]
        if step5 != [
            "the_bumblezone:web_wall",
            "the_bumblezone:web_bridge_lower",
            "the_bumblezone:web_bridge_upper",
        ]:
            print(f"FAIL {biome} step-5 jar order {step5}", file=sys.stderr)
            bad += 1
    order = wo.feature_step_order()
    if order.get(STEP) != EXPECTED_STEP_ORDER:
        print(f"FAIL step-5 order {order.get(STEP)}", file=sys.stderr)
        bad += 1
    if wo.feature_index("web_bridge_lower", STEP) != LOWER_INDEX:
        print("FAIL web_bridge_lower step-5 index", file=sys.stderr)
        bad += 1
    if wo.feature_index("web_bridge_upper", STEP) != UPPER_INDEX:
        print("FAIL web_bridge_upper step-5 index", file=sys.stderr)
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
        "the_bumblezone:honey_crystals_rare",
        "the_bumblezone:honey_crystals_uncommon",
        "the_bumblezone:honey_crystals_super_common",
        "the_bumblezone:honey_crystals_common",
        "the_bumblezone:sticky_honey_residue_feature",
        "the_bumblezone:sticky_honey_residue_common_ceiling",
        "the_bumblezone:sticky_honey_residue_common_floor",
        "the_bumblezone:sticky_honey_residue_common",
    ]:
        print(f"FAIL step-6 order drifted: {order.get(6)}", file=sys.stderr)
        bad += 1
    tag = _CONTRACT["block_tags"].get("the_bumblezone:web_bridge/valid_surfaces")
    if not isinstance(tag, list) or not all(
        (isinstance(v, str) and v in VALID_SURFACES)
        or (isinstance(v, dict) and isinstance(v.get("id"), str))
        for v in tag
    ):
        print(f"FAIL web_bridge valid_surfaces tag {tag}", file=sys.stderr)
        bad += 1
    else:
        for member in ("minecraft:honey_block", "minecraft:honeycomb_block",
                       "the_bumblezone:porous_honeycomb_block",
                       "the_bumblezone:filled_porous_honeycomb_block",
                       "the_bumblezone:carvable_wax"):
            if member not in tag:
                print(f"FAIL valid_surfaces lacks {member}", file=sys.stderr)
                bad += 1
    # The pinned chunk is the wax-roads floral_meadow chunk (the y=70 stored
    # biome at (-240, 10) the e2e probes is floral_meadow), and the four
    # web_bridge biomes occur somewhere in its 3x3 chunk columns (the game's
    # decoration feature selection unions chunk_biomes over the 3x3 chunks).
    witness = [ORIGIN[0] >> 2, 70 >> 2, (ORIGIN[1] + 10) >> 2]
    if tn.biome_index(witness, SEED) != BIOME_INDEX:
        print("FAIL the pinned chunk's y=70 witness biome is not floral_meadow (6)", file=sys.stderr)
        bad += 1
    found = set()
    for x in range(CHUNK[0] - 1, CHUNK[0] + 2):
        for z in range(CHUNK[1] - 1, CHUNK[1] + 2):
            for qx in range(x * 4, x * 4 + 4):
                for qz in range(z * 4, z * 4 + 4):
                    for qy in range(0, 64):
                        name = tn.BIOMES[tn.biome_index([qx, qy, qz], SEED)]
                        if name.startswith("the_bumblezone:"):
                            found.add(name.split(":", 1)[1])
                        if len(found) == 9:
                            break
                    if len(found) == 9:
                        break
                if len(found) == 9:
                    break
            if len(found) == 9:
                break
        if len(found) == 9:
            break
    for biome in WEB_BRIDGE_BIOMES:
        if biome not in found:
            print(f"FAIL the pinned chunk's 3x3 columns lack {biome}", file=sys.stderr)
            bad += 1
    # No other carried feature writes in the bridge box: glistering's zoomed
    # y=100 biome is never bumbling, layered_surface's y=255 stored biome is
    # never pollinated, and the bridge columns are air between floor and
    # ceiling.
    for x in range(CHUNK[0] * 16, CHUNK[0] * 16 + 16):
        for z in range(CHUNK[1] * 16, CHUNK[1] * 16 + 16):
            q100 = _ZOOM.quart_at_block([x, 100, z])
            if tn.BIOMES[tn.biome_index(q100, SEED)] == "the_bumblezone:bumbling_beepartments":
                print(f"FAIL column {(x, z)} zoomed y=100 biome is bumbling (glister)", file=sys.stderr)
                bad += 1
            if tn.BIOMES[tn.biome_index([x >> 2, 63, z >> 2], SEED)] in (
                "the_bumblezone:pollinated_fields",
                "the_bumblezone:pollinated_pillar",
            ):
                print(f"FAIL column {(x, z)} stored y=255 biome is pollinated (layered)", file=sys.stderr)
                bad += 1
    for x in range(-240, -224):
        for y in (143, 151, 156):
            if terrain_block(x, y, 8) != "minecraft:air":
                print(f"FAIL bridge column {(x, y, 8)} is not air", file=sys.stderr)
                bad += 1
    for cell, want in (
        (UPPER_START, "minecraft:honeycomb_block"),
        (UPPER_END, "minecraft:honeycomb_block"),
        (ORIGIN_CELL, "minecraft:air"),
        (DIFF_CELL, "minecraft:air"),
    ):
        got = terrain_block(*cell)
        if got != want:
            print(f"FAIL terrain cell {cell} = {got!r}, want {want!r}", file=sys.stderr)
            bad += 1
    # pollinated_caves (step 0) carves caves in the chunk but never touches the
    # bridge box or the chunk middle column.
    import pollinated_caves_oracle as pco
    caves = pco.simulate(CHUNK[0], CHUNK[1])
    for (x, y, z) in caves["changes"]:
        if -256 <= x <= -209 and 135 <= y <= 165:
            print(f"FAIL pollinated_caves changes the bridge box at {(x, y, z)}", file=sys.stderr)
            bad += 1
            break
    for (x, y, z) in caves["changes"]:
        if x == CENTER[0] and z == CENTER[1]:
            print(f"FAIL pollinated_caves changes the chunk middle column at {(x, y, z)}", file=sys.stderr)
            bad += 1
            break
    result = simulate()
    if result["feature_seed"] != FEATURE_SEED:
        print(f"FAIL feature seed {result['feature_seed']} != {FEATURE_SEED}", file=sys.stderr)
        bad += 1
    if result["lower"]["count_draw"] == 9:
        print("FAIL web_bridge_lower unexpectedly drew a placement", file=sys.stderr)
        bad += 1
    upper = result["upper"]
    if upper["count_draw"] != UPPER_COUNT_DRAW or upper["count"] != 1:
        print(f"FAIL web_bridge_upper count draw {upper['count_draw']}", file=sys.stderr)
        bad += 1
    if not upper["placements"]:
        print("FAIL web_bridge_upper placed nothing", file=sys.stderr)
        bad += 1
        result_placement = {}
    else:
        result_placement = upper["placements"][0]
    if result_placement:
        if result_placement.get("origin") != UPPER_ORIGIN:
            print(f"FAIL origin {result_placement.get('origin')}", file=sys.stderr)
            bad += 1
        if result_placement.get("slope_bits") != UPPER_SLOPE_BITS:
            print(f"FAIL slope bits {result_placement.get('slope_bits'):#x}", file=sys.stderr)
            bad += 1
        if result_placement.get("step_bits") != UPPER_STEP_BITS:
            print(f"FAIL step bits {result_placement.get('step_bits'):#x}", file=sys.stderr)
            bad += 1
        if result_placement.get("start") != UPPER_START:
            print(f"FAIL start {result_placement.get('start')}", file=sys.stderr)
            bad += 1
        if result_placement.get("end") != UPPER_END:
            print(f"FAIL end {result_placement.get('end')}", file=sys.stderr)
            bad += 1
        if (
            result_placement.get("abs_dx") != UPPER_ABS_DX
            or result_placement.get("dy") != UPPER_DY
            or result_placement.get("base") != UPPER_BASE
        ):
            print(f"FAIL span {result_placement.get('abs_dx')}/{result_placement.get('dy')}/{result_placement.get('base')}", file=sys.stderr)
            bad += 1
    if len(result["writes"]) != WRITE_COUNT or result["in_chunk"] != WRITE_IN_CHUNK:
        print(
            f"FAIL write counts total={len(result['writes'])} in_chunk={result['in_chunk']}",
            file=sys.stderr,
        )
        bad += 1
    if len(result["stickies"]) != STICKY_COUNT:
        print(f"FAIL sticky count {len(result['stickies'])} != {STICKY_COUNT}", file=sys.stderr)
        bad += 1
    for cell in (BRIDGE_CELL, BRIDGE_MID_CELL, BRIDGE_END_CELL):
        if result["state"].get(cell) != BRIDGE_STATE:
            print(f"FAIL bridge cell {cell} = {result['state'].get(cell)!r}", file=sys.stderr)
            bad += 1
    for cell in (ORIGIN_CELL, DIFF_CELL):
        if cell in result["state"] or result["block_at"](*cell) != "minecraft:air":
            print(f"FAIL differential cell {cell} is written or not air", file=sys.stderr)
            bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        "SELFTEST OK: the web_bridge placement chains match the jar values "
        "(weighted_list count, fixed_offset [8,0,8], trapezoid height_range "
        "50..90 / 140..210, matching_blocks air); step-5 order is web_wall 0, "
        "web_bridge_lower 1, web_bridge_upper 2, web_ceiling_middle 3; chunk "
        f"{CHUNK} feature seed {FEATURE_SEED} upper draws count 1 at y {UPPER_Y} "
        f"origin {UPPER_ORIGIN} slope {result_placement.get('slope_bits'):#x} "
        f"step {result_placement.get('step_bits'):#x}, start {UPPER_START} end "
        f"{UPPER_END} absDx {UPPER_ABS_DX} dy {UPPER_DY} base {UPPER_BASE}, writes "
        f"{WRITE_COUNT} honey_web[eastwest=true] cells ({WRITE_IN_CHUNK} in chunk) "
        f"and {STICKY_COUNT} sticky_honey_residue cells, pinned {BRIDGE_CELL}/"
        f"{BRIDGE_MID_CELL}/{BRIDGE_END_CELL} and untouched air {ORIGIN_CELL}/"
        f"{DIFF_CELL}"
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
        "WEB_BRIDGE_X": str(CHUNK[0] * 16),
        "WEB_BRIDGE_Z": str(CHUNK[1] * 16),
        "WEB_BRIDGE_CENTER_X": str(CENTER[0]),
        "WEB_BRIDGE_CENTER_Z": str(CENTER[1]),
        "WEB_BRIDGE_CELL": " ".join(map(str, BRIDGE_CELL)),
        "WEB_BRIDGE_MID_CELL": " ".join(map(str, BRIDGE_MID_CELL)),
        "WEB_BRIDGE_END_CELL": " ".join(map(str, BRIDGE_END_CELL)),
        "WEB_BRIDGE_ORIGIN_CELL": " ".join(map(str, ORIGIN_CELL)),
        "WEB_BRIDGE_DIFF_CELL": " ".join(map(str, DIFF_CELL)),
        "WEB_BRIDGE_BIOME": f"| biome {BIOME} ({BIOME_INDEX})",
        "WEB_BRIDGE_CRYSTAL_READOUT": READOUTS["crystal_canyon"],
        "WEB_BRIDGE_HIVE_PILLAR_READOUT": READOUTS["hive_pillar"],
        "WEB_BRIDGE_HIVE_WALL_READOUT": READOUTS["hive_wall"],
        "WEB_BRIDGE_SUGAR_READOUT": READOUTS["sugar_water_floor"],
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    if len(result["writes"]) != WRITE_COUNT or result["in_chunk"] != WRITE_IN_CHUNK:
        problems.append(
            f"simulated writes total={len(result['writes'])} in_chunk={result['in_chunk']}"
        )
    if len(result["stickies"]) != STICKY_COUNT:
        problems.append(f"simulated sticky count {len(result['stickies'])} != {STICKY_COUNT}")
    for cell in (BRIDGE_CELL, BRIDGE_MID_CELL, BRIDGE_END_CELL):
        if result["state"].get(cell) != BRIDGE_STATE:
            problems.append(f"bridge cell {cell} is {result['state'].get(cell)!r}")
    for cell in (ORIGIN_CELL, DIFF_CELL):
        if cell in result["state"] or result["block_at"](*cell) != "minecraft:air":
            problems.append(f"differential cell {cell} is written or not air")
    # The authored block tag lives in the mod's own data root (the live level's
    # tag tables); the worldgen feature matches its carried members by block
    # key because a tag copy inside the worldgen pack's nested data/ tree is
    # refused by the content overlay's tag scan.
    tag_path = ROOT / "data/the_bumblezone/tags/block/web_bridge/valid_surfaces.json"
    if not tag_path.is_file():
        problems.append(f"missing block tag file {tag_path.relative_to(ROOT)}")
    else:
        try:
            values = json.loads(tag_path.read_text()).get("values", [])
        except ValueError:
            values = None
            problems.append(f"block tag {tag_path.relative_to(ROOT)} is not JSON")
        if values is not None:
            for member in (
                "minecraft:honey_block",
                "minecraft:honeycomb_block",
                "the_bumblezone:porous_honeycomb_block",
                "the_bumblezone:filled_porous_honeycomb_block",
                "the_bumblezone:carvable_wax",
            ):
                if member not in values:
                    problems.append(f"{tag_path.relative_to(ROOT)} lacks {member}")
    for marker in (
        "web_bridge_oracle.py",
        "--check-e2e",
        "BZ_WEB_BRIDGE",
        "BZ_WEB_BRIDGE_MID",
        "BZ_WEB_BRIDGE_END",
        "BZ_WEB_BRIDGE_AXIS_NEG",
        "BZ_WEB_BRIDGE_ORIGIN_AIR",
        "BZ_WEB_BRIDGE_DIFF",
        "BZ_WEB_BRIDGE_DIFF_AIR",
        "BZ_WEB_BRIDGE_CONTROL",
        "BZ_WEB_BRIDGE_SUMMARY",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK WEB_BRIDGE_CELL = {' '.join(map(str, BRIDGE_CELL))} ({BRIDGE_STATE}); "
        f"WEB_BRIDGE_MID_CELL = {' '.join(map(str, BRIDGE_MID_CELL))}; "
        f"WEB_BRIDGE_END_CELL = {' '.join(map(str, BRIDGE_END_CELL))}; "
        f"WEB_BRIDGE_ORIGIN_CELL = {' '.join(map(str, ORIGIN_CELL))} (untouched air); "
        f"WEB_BRIDGE_DIFF_CELL = {' '.join(map(str, DIFF_CELL))} (untouched air)"
    )
    print(
        f"E2E ORACLE CHECK OK: {len(result['writes'])} web_bridge honey_web cells "
        f"({result['in_chunk']} in chunk) and {len(result['stickies'])} sticky_honey_residue "
        f"cells at chunk {CHUNK} seed {SEED} (step 5 indices 1/2) match the pinned e2e cells"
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
        for key in ("lower", "upper"):
            run = result[key]
            print(
                f"{run['placed']}: feature seed {run['feature_seed']} step-5 index "
                f"{run['index']} count draw {run['count_draw']}/{run['count_total']} "
                f"count {run['count']}"
            )
            for placement in run["placements"]:
                print(
                    f"  origin {placement.get('origin')} slope {placement.get('slope_bits'):#x} "
                    f"start {placement.get('start')} end {placement.get('end')} "
                    f"absDx {placement.get('abs_dx')} dy {placement.get('dy')} "
                    f"base {placement.get('base')} writes {len(placement.get('writes', []))} "
                    f"stickies {len(placement.get('stickies', []))}"
                    + (f" refused: {placement.get('refused')}" if placement.get("refused") else "")
                )
        for pos, state in sorted(result["state"].items()):
            print(f"  {pos} {state}")
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
