#!/usr/bin/env python3
"""Independent oracle for the carried `honey_crystals_feature` feature type.

The jar's `the_bumblezone:honey_crystals_feature` has two configured features:
`honey_crystals_feature` (`{"exposed": false}`) and
`honey_crystals_exposed_feature` (`{"exposed": true}`). Its four placed
features sit in step 6 of seven biomes:

  * `honey_crystals_common` (count 4), `honey_crystals_uncommon` (count 2) and
    `honey_crystals_rare` (count 1): the third custom `PlacementModifierType`
    `the_bumblezone:random_3d_underground_chunk_placement` then
    `minecraft:biome`. The modifier runs `count + 1` clusters
    (`chunkNum <= count`), each with 8 centre attempts of `nextInt(4) + 8` on
    x/z and `nextInt(253) + 1` on y at a `minecraft:cave_air` or water cell,
    then emits 181 positions (`0..=180`) from three `nextInt(16)` draws in the
    jar's swapped `(x, z, y)` `pos.offset(first, third, second)` order;
  * `honey_crystals_super_common`: the jar's vanilla `minecraft:count` 25,
    `minecraft:count` 200 (5000 copies), `minecraft:in_square`,
    `minecraft:height_range` uniform `above_bottom 20 .. below_top 10`
    (20..=245 in the 0..255 Bumblezone level) and `minecraft:biome`, naming
    `honey_crystals_exposed_feature`.

`HoneyCrystalFeature.place` admits an origin that is `minecraft:cave_air`,
or (when exposed) air, or water with an empty collision shape. A non-exposed
origin must also have all six cells seven blocks away (DOWN, UP, NORTH, SOUTH,
WEST, EAST) different from the exact `minecraft:air` block. It then tries the
six directions in `Direction.values()` order: the first whose support block
(one step opposite the facing) offers a full sturdy face inside the origin's
chunk writes `honey_crystal[facing=<direction>,waterlogged=<origin is
water>]` with `NEIGHBORS | CLIENTS`; a sturdy support outside the chunk
refuses the whole placement. The jar's `AIR_LIKE` tag holds only the uncarried
`windy_air` and `heavy_air`; the carried terrain places no fluids, so the
water branch is not exercised.

This tool re-derives the pinned chunk (-63, 6): its 3x3 chunk neighbourhood is
pollinated_fields alone, so the step-6 selected features are
`honey_crystals_rare` (index 0) and `sticky_honey_residue_feature` (index 4,
whose rarity roll 0.897 fails, placing nothing). After step 0's
`pollinated_caves`, step 4's `pollinated_surface_thin` and step 5's `web_wall`
(`web_wall_oracle.simulate`), the rare feature emits 362 positions (centres
43, 43), all passing the biome filter, and places one crystal at
(-1004, 43, 109) `facing=down,waterlogged=false` on the honeycomb block above;
the emitted cell (-1008, 44, 107) has a sturdy west support but the exact
`minecraft:air` cell seven blocks above refuses it, so it stays `cave_air`.
The selftest also re-derives chunk (-15, 0) where the exposed super_common
chain emits 5000 positions, filters 209 to crystal_canyon and places two
crystals at (-226, 222, 0) `facing=down` and (-227, 31, 5) `facing=north`,
leaving the web_bridge and wax-roads pinned cells untouched.

    python3 tools/honey_crystals_oracle.py --selftest
    python3 tools/honey_crystals_oracle.py --plan 20261105 -63 6
    python3 tools/honey_crystals_oracle.py --check-e2e tools/e2e.sh
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import layered_surface_oracle as lso  # noqa: E402
import pollinated_caves_oracle as pco  # noqa: E402
import sticky_residue_oracle as sro  # noqa: E402
import terrain_noise as tn  # noqa: E402
import wax_oracle as wo  # noqa: E402
import web_bridge_oracle as wbo  # noqa: E402
import web_wall_oracle as ww  # noqa: E402

SEED = 20261105
CHUNK = (-63, 6)
ORIGIN = (-1008, 96)
CENTER = (-1000, 104)
BIOME = "the_bumblezone:pollinated_fields"
BIOME_INDEX = 2
FEATURE_SEED = 4690791428644435649
CENTERS = (43, 43)
EMITTED = 362
CRYSTAL_CELL = (-1004, 43, 109)
CRYSTAL_STATE = "honey_crystal:facing=down,waterlogged=false"
CRYSTAL_SUPPORT = "minecraft:honeycomb_block"
DIFF_CELL = (-1008, 44, 107)
DIFF_STATE = "cave_air"
STICKY_RARITY = 0.8968343138694763
SUPER_CHUNK = (-15, 0)
SUPER_EMITTED = 5000
SUPER_FILTERED = 209
SUPER_CELLS = (
    (-226, 222, 0, "down"),
    (-227, 31, 5, "north"),
)
SUPER_CRYSTAL_STATE = "the_bumblezone:honey_crystal[facing=down,waterlogged=false]"
SUPER_CRYSTAL_NORTH = "the_bumblezone:honey_crystal[facing=north,waterlogged=false]"
FACES = (
    ("down", (0, -1, 0)),
    ("up", (0, 1, 0)),
    ("north", (0, 0, -1)),
    ("south", (0, 0, 1)),
    ("west", (-1, 0, 0)),
    ("east", (1, 0, 0)),
)
PLACED_BIOMES = {
    "the_bumblezone:honey_crystals_super_common": ("crystal_canyon",),
    "the_bumblezone:honey_crystals_common": ("crystal_canyon", "hive_wall"),
    "the_bumblezone:honey_crystals_uncommon": ("hive_pillar",),
    "the_bumblezone:honey_crystals_rare": (
        "howling_constructs",
        "pollinated_fields",
        "pollinated_pillar",
        "sugar_water_floor",
    ),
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
    "howling_constructs": (
        "the_bumblezone:howling_constructs features: 27 entries in steps 0,3,4,5,6,7,8; "
        "carvers 0; 27 placed ids -> 14 types (7 carried); "
        "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
        "carried the_bumblezone:wax_and_stone_surface_bands (step 0); "
        "carried the_bumblezone:web_wall (step 5); "
        "carried the_bumblezone:honey_crystals_rare (step 6); "
        "carried the_bumblezone:sticky_honey_residue_feature (step 6); "
        "carried the_bumblezone:sticky_honey_residue_common_ceiling (step 6); "
        "carried the_bumblezone:sticky_honey_residue_common_floor (step 6)"
    ),
    "pollinated_fields": (
        "the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; "
        "carvers 0; 19 placed ids -> 13 types (6 carried); "
        "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
        "carried the_bumblezone:pollinated_caves (step 0); "
        "carried the_bumblezone:pollinated_surface_thin (step 4); "
        "carried the_bumblezone:web_wall (step 5); "
        "carried the_bumblezone:honey_crystals_rare (step 6); "
        "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
    ),
    "pollinated_pillar": (
        "the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8; "
        "carvers 0; 14 placed ids -> 13 types (6 carried); "
        "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
        "carried the_bumblezone:pollinated_caves (step 0); "
        "carried the_bumblezone:pollinated_surface_thick (step 4); "
        "carried the_bumblezone:web_wall (step 5); "
        "carried the_bumblezone:honey_crystals_rare (step 6); "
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
BLOCK_PROPERTIES = {
    "hardness": 0.3,
    "explosion_resistance": 0.3,
    "light": 1,
    "map_color": 40,
    "instrument": "HAT",
    "occludes": False,
    "redstone_conductor": False,
    "requires_tool": False,
    "push_reaction": "POPPED",
}
BLOCK_SHAPES = {
    "down": [[0, 0.0625, 0, 1, 1, 1]],
    "east": [[0, 0, 0, 0.9375, 1, 1]],
    "north": [[0, 0, 0.0625, 1, 1, 1]],
    "south": [[0, 0, 0, 1, 1, 0.9375]],
    "up": [[0, 0, 0, 1, 0.9375, 1]],
    "west": [[0.0625, 0, 0, 1, 1, 1]],
}
EXPECTED_PLACEMENT = {
    "honey_crystals_common": [
        {"type": "the_bumblezone:random_3d_underground_chunk_placement", "count": 4},
        {"type": "minecraft:biome"},
    ],
    "honey_crystals_uncommon": [
        {"type": "the_bumblezone:random_3d_underground_chunk_placement", "count": 2},
        {"type": "minecraft:biome"},
    ],
    "honey_crystals_rare": [
        {"type": "the_bumblezone:random_3d_underground_chunk_placement", "count": 1},
        {"type": "minecraft:biome"},
    ],
    "honey_crystals_super_common": [
        {"type": "minecraft:count", "count": 25},
        {"type": "minecraft:count", "count": 200},
        {"type": "minecraft:in_square"},
        {
            "type": "minecraft:height_range",
            "height": {
                "type": "minecraft:uniform",
                "min_inclusive": {"above_bottom": 20},
                "max_inclusive": {"below_top": 10},
            },
        },
        {"type": "minecraft:biome"},
    ],
}
EXPECTED_CONFIGURED = {
    "honey_crystals_feature": {"exposed": False},
    "honey_crystals_exposed_feature": {"exposed": True},
}
EXPECTED_CONFIGURED_IDS = {
    "honey_crystals_common": "the_bumblezone:honey_crystals_feature",
    "honey_crystals_uncommon": "the_bumblezone:honey_crystals_feature",
    "honey_crystals_rare": "the_bumblezone:honey_crystals_feature",
    "honey_crystals_super_common": "the_bumblezone:honey_crystals_exposed_feature",
}

_CONTRACT = json.loads((ROOT / "tools/feature_contract.json").read_text())
_ZOOM = tn.BiomeZoom(SEED)


def biome_at(x: int, y: int, z: int) -> str:
    quart = _ZOOM.quart_at_block([x, min(max(y, 0), 255), z])
    return tn.BIOMES[tn.biome_index(quart, SEED)]


def allows(placed: str, pos: tuple[int, int, int]) -> bool:
    short = biome_at(*pos).split(":", 1)[1]
    steps = _CONTRACT["biomes"].get(short, {}).get("steps", [])
    return len(steps) > 6 and placed in steps[6]


class State(dict):
    """The decorated chunk's string state; reads outside see neighbour terrain."""

    def __init__(self, cx: int, cz: int, base: dict) -> None:
        super().__init__(base)
        self.cx = cx
        self.cz = cz

    def get(self, key, default=None):
        if dict.__contains__(self, key):
            return dict.__getitem__(self, key)
        x, _y, z = key
        if (x >> 4) == self.cx and (z >> 4) == self.cz:
            return default
        return sro.neighbour_state(*key)


def honey_place_string(
    state: State, origin: tuple[int, int, int], exposed: bool, cx: int, cz: int
) -> str | None:
    """`HoneyCrystalFeature.place` over the pco/ww string state vocabulary."""
    x, y, z = origin
    current = state.get(origin, "air")
    if exposed:
        ok = current in ("air", "cave_air")
    else:
        ok = current == "cave_air"
    if not ok:
        return None
    if not exposed:
        for _name, (dx, dy, dz) in FACES:
            probe = (x + dx * 7, y + dy * 7, z + dz * 7)
            if state.get(probe, "air") == "air":
                return None
    for name, (dx, dy, dz) in FACES:
        behind = (x - dx, y - dy, z - dz)
        if not ww.is_face_full(state.get(behind, "air")):
            continue
        if (behind[0] >> 4) != cx or (behind[2] >> 4) != cz:
            return None
        state[origin] = f"honey_crystal:facing={name},waterlogged=false"
        return name
    return None


def underground_positions(
    state: State,
    rng: wo.WorldgenRandom,
    origin: tuple[int, int, int],
    count: int,
) -> tuple[list[tuple[int, int, int]], list[int]]:
    positions: list[tuple[int, int, int]] = []
    centers: list[int] = []
    ox, _oy, oz = origin
    for _ in range(count + 1):
        found = None
        for _attempt in range(8):
            dx = rng.next_int_bound(4) + 8
            y = rng.next_int_bound(253) + 1
            dz = rng.next_int_bound(4) + 8
            if state.get((ox + dx, y, oz + dz), "air") == "cave_air":
                found = y
                break
        if found is None:
            continue
        centers.append(found)
        for _ in range(181):
            first = rng.next_int_bound(16)
            second = rng.next_int_bound(16)
            third = rng.next_int_bound(16)
            # The jar's `pos.offset(first, third, second)`.
            positions.append((ox + first, found + third, oz + second))
    return positions, centers


def simulate_rare(cx: int = CHUNK[0], cz: int = CHUNK[1]) -> dict:
    """The pinned chunk after step 0/4/5 and the step-6 features."""
    base = dict(ww.simulate(cx, cz)["state"])
    state = State(cx, cz, base)
    ox, oz = cx * 16, cz * 16
    rng = wo.WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, ox, oz)
    index = wo.feature_index("honey_crystals_rare", 6)
    rng.set_feature_seed(feature_seed, index, 6)
    positions, centers = underground_positions(state, rng, (ox, 0, oz), 1)
    filtered = [pos for pos in positions if allows("the_bumblezone:honey_crystals_rare", pos)]
    cells: list[tuple[tuple[int, int, int], str]] = []
    for pos in filtered:
        facing = honey_place_string(state, pos, False, cx, cz)
        if facing is not None:
            cells.append((pos, facing))
    # The next selected step-6 feature is sticky_honey_residue_feature at
    # index 4; its rarity roll fails in this chunk, so it writes nothing.
    sticky_rng = wo.WorldgenRandom()
    sticky_seed = sticky_rng.set_decoration_seed(SEED, ox, oz)
    sticky_index = wo.feature_index("sticky_honey_residue_feature", 6)
    sticky_rng.set_feature_seed(sticky_seed, sticky_index, 6)
    sticky_rarity = sticky_rng.next_float()
    return {
        "feature_seed": feature_seed,
        "index": index,
        "centers": centers,
        "positions": positions,
        "filtered": filtered,
        "cells": cells,
        "sticky_index": sticky_index,
        "sticky_rarity": sticky_rarity,
        "state": state,
        "base": base,
    }


def neighbour_name(x: int, y: int, z: int) -> str:
    """A neighbour chunk's terrain-stage block as a canonical block name."""
    if y < 0 or y > 255:
        return "minecraft:air"
    if sro.neighbour_state(x, y, z) == "solid":
        return "minecraft:honeycomb_block"
    return "minecraft:air"


class NameState(dict):
    """The decorated chunk's block-name state; neighbour reads see terrain."""

    def __init__(self, cx: int, cz: int, base: dict) -> None:
        super().__init__(base)
        self.cx = cx
        self.cz = cz

    def get(self, key, default=None):
        if dict.__contains__(self, key):
            return dict.__getitem__(self, key)
        x, _y, z = key
        if (x >> 4) == self.cx and (z >> 4) == self.cz:
            return default
        return neighbour_name(*key)


def to_block_names(cx: int, cz: int, sstate: dict) -> dict:
    """Convert the pco/ww string state to canonical block names."""
    out = {}
    for (x, y, z), value in sstate.items():
        if value == "solid":
            out[(x, y, z)] = wbo.terrain_block(x, y, z)
        elif value == "air":
            out[(x, y, z)] = "minecraft:air"
        elif value == "cave_air":
            out[(x, y, z)] = "minecraft:cave_air"
        elif value == "filled_porous":
            out[(x, y, z)] = "the_bumblezone:filled_porous_honeycomb_block"
        elif value.startswith("pile:"):
            out[(x, y, z)] = f"the_bumblezone:pile_of_pollen[layers={value.split(':')[1]}]"
        elif value == "suspicious":
            out[(x, y, z)] = "the_bumblezone:pile_of_pollen_suspicious[dusted=0]"
        elif value.startswith("honey_web:"):
            out[(x, y, z)] = f"the_bumblezone:honey_web[{value.split(':', 1)[1]}]"
        elif value.startswith("sticky:"):
            out[(x, y, z)] = f"the_bumblezone:sticky_honey_residue[{value.split(':', 1)[1]}]"
        else:
            raise SystemExit(f"FAIL unknown state string {value!r} at {(x, y, z)}")
    return out


def is_air_name(name: str) -> bool:
    return name in ("minecraft:air", "minecraft:cave_air", "minecraft:void_air")


def is_sturdy(name: str) -> bool:
    if is_air_name(name):
        return False
    for prefix in (
        "the_bumblezone:sticky_honey_residue",
        "the_bumblezone:honey_web",
        "the_bumblezone:redstone_honey_web",
        "the_bumblezone:pile_of_pollen",
        "the_bumblezone:honey_crystal",
        "the_bumblezone:glistering_honey_crystal",
    ):
        if name.startswith(prefix):
            return False
    return True


def honey_place_names(
    state: dict, origin: tuple[int, int, int], exposed: bool, cx: int, cz: int
) -> str | None:
    x, y, z = origin
    current = state.get(origin, "minecraft:air")
    if exposed:
        ok = is_air_name(current)
    else:
        ok = current == "minecraft:cave_air"
    if not ok:
        return None
    if not exposed:
        for _name, (dx, dy, dz) in FACES:
            probe = (x + dx * 7, y + dy * 7, z + dz * 7)
            if state.get(probe, "minecraft:air") == "minecraft:air":
                return None
    for name, (dx, dy, dz) in FACES:
        behind = (x - dx, y - dy, z - dz)
        if not is_sturdy(state.get(behind, "minecraft:air")):
            continue
        if (behind[0] >> 4) != cx or (behind[2] >> 4) != cz:
            return None
        state[origin] = f"the_bumblezone:honey_crystal[facing={name},waterlogged=false]"
        return name
    return None


def cluster_positions_names(
    state: dict,
    rng: wo.WorldgenRandom,
    origin: tuple[int, int, int],
    count: int,
    height_range: tuple[int, int] | None,
) -> list[tuple[int, int, int]]:
    positions: list[tuple[int, int, int]] = []
    ox, _oy, oz = origin
    for _ in range(count + 1):
        found = False
        base_y = 0
        for _attempt in range(8):
            dx = rng.next_int_bound(4) + 8
            if height_range is None:
                y = rng.next_int_bound(253) + 1
            else:
                low, high = height_range
                y = low + rng.next_int_bound(high - low + 1)
            dz = rng.next_int_bound(4) + 8
            if is_air_name(state.get((ox + dx, y, oz + dz), "minecraft:air")):
                base_y = y
                found = True
                break
        if not found:
            continue
        for x in range(9):
            for z in range(9):
                for y_off in range(9):
                    limit = sro.chance(abs(x) + abs(y_off) + abs(z))
                    if limit is None:
                        continue
                    roll = rng.next_float()
                    if roll <= limit:
                        positions.append((ox + x + 8, base_y + y_off + 8, oz + z + 8))
    return positions


def sticky_place_names(state: dict, pos: tuple[int, int, int]) -> bool:
    x, y, z = pos
    if not is_air_name(state.get(pos, "minecraft:air")):
        return False
    attached = {}
    for name, (dx, dy, dz) in FACES:
        attached[name] = is_sturdy(state.get((x + dx, y + dy, z + dz), "minecraft:air"))
    if not any(attached.values()):
        return False
    chunk = (x >> 4, z >> 4)
    for name, (dx, dy, dz) in FACES:
        if name in ("north", "south", "west", "east"):
            neighbor = (x + dx, z + dz)
            if (neighbor[0] >> 4, neighbor[1] >> 4) != chunk:
                attached[name] = False
    if not any(attached.values()):
        return False
    props = ",".join(f"{name}={'true' if attached[name] else 'false'}" for name, _ in FACES)
    state[pos] = f"the_bumblezone:sticky_honey_residue[{props}]"
    return True


def simulate_exposed(cx: int = SUPER_CHUNK[0], cz: int = SUPER_CHUNK[1]) -> dict:
    """Chunk (-15, 0): step 0/4/5 and the full step-6 order."""
    pstate = dict(pco.simulate(cx, cz)["state"])
    for placed, height, rare, target in (
        ("pollinated_surface_thick", 3, 0.01, "the_bumblezone:pollinated_pillar"),
        ("pollinated_surface_thin", 1, 0.1, "the_bumblezone:pollinated_fields"),
    ):
        entries = lso.plan(
            cx,
            cz,
            placed=placed,
            step=4,
            height=height,
            rare_chance=rare,
            target=target,
            state=pstate,
        )
        for entry in entries:
            for cell in entry["cells"]:
                pstate[(entry["bx"], cell["y"], entry["bz"])] = (
                    "suspicious" if cell["rare"] else f"pile:{cell['layer']}"
                )
    rng = wo.WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, cx * 16, cz * 16)
    rng.set_feature_seed(feature_seed, wo.feature_index("web_wall", 5), 5)
    for _ in range(5):
        y = rng.next_int_bound(239 - 48 + 1) + 48
        ww.web_wall_place(pstate, rng, (cx * 16, y, cz * 16), cx, cz)
    state = NameState(cx, cz, to_block_names(cx, cz, pstate))
    for placed, index in (
        ("the_bumblezone:web_bridge_lower", 1),
        ("the_bumblezone:web_bridge_upper", 2),
    ):
        wbo.run_placed(placed, index, cx, cz, state)
    # Step 6 in the carried order: honey crystals 0..3, sticky residue 4..7.
    ox, oz = cx * 16, cz * 16
    honey: dict[str, dict] = {}
    for placed, exposed, count, index in (
        ("the_bumblezone:honey_crystals_rare", False, 1, 0),
        ("the_bumblezone:honey_crystals_uncommon", False, 2, 1),
        ("the_bumblezone:honey_crystals_super_common", True, 0, 2),
        ("the_bumblezone:honey_crystals_common", False, 4, 3),
    ):
        rng = wo.WorldgenRandom()
        seed = rng.set_decoration_seed(SEED, ox, oz)
        rng.set_feature_seed(seed, index, 6)
        if placed == "the_bumblezone:honey_crystals_super_common":
            positions = []
            for _ in range(25 * 200):
                dx = rng.next_int_bound(16)
                dz = rng.next_int_bound(16)
                y = 20 + rng.next_int_bound(245 - 20 + 1)
                positions.append((ox + dx, y, oz + dz))
            centers: list[int] = []
        else:
            positions, centers = underground_positions(state, rng, (ox, 0, oz), count)
        filtered = [pos for pos in positions if allows(placed, pos)]
        cells = []
        for pos in filtered:
            facing = honey_place_names(state, pos, exposed, cx, cz)
            if facing is not None:
                cells.append((pos, facing))
        honey[placed] = {
            "seed": seed,
            "index": index,
            "centers": centers,
            "emitted": len(positions),
            "filtered": len(filtered),
            "cells": cells,
        }
    sticky: dict[str, dict] = {}
    for placed, index in (
        ("the_bumblezone:sticky_honey_residue_feature", 4),
        ("the_bumblezone:sticky_honey_residue_common_ceiling", 5),
        ("the_bumblezone:sticky_honey_residue_common_floor", 6),
        ("the_bumblezone:sticky_honey_residue_common", 7),
    ):
        chain = _CONTRACT["placement"][placed]
        rng = wo.WorldgenRandom()
        seed = rng.set_decoration_seed(SEED, ox, oz)
        rng.set_feature_seed(seed, index, 6)
        origins = [(ox, 0, oz)]
        rarity = None
        positions = []
        for modifier in chain:
            kind = modifier["type"]
            if kind == "minecraft:rarity_filter":
                rarity = rng.next_float()
                threshold = sro._f32(1.0 / sro._f32(float(modifier["chance"])))
                if not rarity < threshold:
                    origins = []
            elif kind == "minecraft:count":
                origins = [origin for origin in origins for _ in range(int(modifier["count"]))]
            elif kind == "the_bumblezone:random_3d_cluster_placement":
                height_range = None
                if "height_range" in modifier:
                    height_range = (
                        int(modifier["height_range"]["min_inclusive"]),
                        int(modifier["height_range"]["max_inclusive"]),
                    )
                expanded = []
                for origin in origins:
                    expanded.extend(
                        cluster_positions_names(
                            state, rng, origin, int(modifier["count"]), height_range
                        )
                    )
                positions = expanded
            elif kind == "minecraft:biome":
                positions = [pos for pos in positions if allows(placed, pos)]
            else:
                raise SystemExit(f"FAIL unexpected modifier {kind}")
        cells = []
        for pos in positions:
            if sticky_place_names(state, pos):
                cells.append((pos, state[pos]))
        sticky[placed] = {
            "seed": seed,
            "index": index,
            "rarity": rarity,
            "positions": len(positions),
            "cells": cells,
        }
    return {"state": state, "honey": honey, "sticky": sticky}


def shell_var(text: str, name: str) -> str | None:
    match = re.search(rf'^{re.escape(name)}="?([^"\n]*)"?$', text, re.M)
    return match.group(1) if match else None


def selftest() -> int:
    bad = 0
    # Contract values: configured features, placed chains, biome steps.
    for name, config in EXPECTED_CONFIGURED.items():
        if _CONTRACT["configs"].get(name) != config:
            print(f"FAIL config {name} = {_CONTRACT['configs'].get(name)!r}", file=sys.stderr)
            bad += 1
    for short, chain in EXPECTED_PLACEMENT.items():
        placed = f"the_bumblezone:{short}"
        if _CONTRACT["placement"].get(placed) != chain:
            print(f"FAIL placement {placed} = {_CONTRACT['placement'].get(placed)!r}", file=sys.stderr)
            bad += 1
        if _CONTRACT["types"].get(placed) != "the_bumblezone:honey_crystals_feature":
            print(f"FAIL placed type {placed}", file=sys.stderr)
            bad += 1
        if _CONTRACT["configured"].get(placed) != EXPECTED_CONFIGURED_IDS[short]:
            print(f"FAIL placed configured id {placed}", file=sys.stderr)
            bad += 1
    for placed, biomes in PLACED_BIOMES.items():
        short = placed.split(":", 1)[1]
        found = {
            name
            for name, row in _CONTRACT["biomes"].items()
            if len(row["steps"]) > 6 and placed in row["steps"][6]
        }
        if found != set(biomes):
            print(f"FAIL step-6 biomes of {short}: {sorted(found)}", file=sys.stderr)
            bad += 1
    order = wo.feature_step_order()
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
    # Authored data files: both roots carry the contract's values.
    for root in (
        ROOT / "data/the_bumblezone/worldgen",
        ROOT / "data/the_bumblezone/worldgen_pack/data/the_bumblezone/worldgen",
    ):
        for name, config in EXPECTED_CONFIGURED.items():
            path = root / "feature" / f"{name}.json"
            if not path.is_file():
                print(f"FAIL missing {path.relative_to(ROOT)}", file=sys.stderr)
                bad += 1
                continue
            data = json.loads(path.read_text())
            if data != {"type": "the_bumblezone:honey_crystals_feature", **config}:
                print(f"FAIL {path.relative_to(ROOT)} = {data!r}", file=sys.stderr)
                bad += 1
        for short, chain in EXPECTED_PLACEMENT.items():
            path = root / "placed_feature" / f"{short}.json"
            if not path.is_file():
                print(f"FAIL missing {path.relative_to(ROOT)}", file=sys.stderr)
                bad += 1
                continue
            data = json.loads(path.read_text())
            if data != {"feature": EXPECTED_CONFIGURED_IDS[short], "placement": chain}:
                print(f"FAIL {path.relative_to(ROOT)} = {data!r}", file=sys.stderr)
                bad += 1
    # The data-only honey_crystal block declaration (jar values).
    block_path = ROOT / "data/the_bumblezone/horizon/block/honey_crystal.json"
    if not block_path.is_file():
        print("FAIL missing honey_crystal block declaration", file=sys.stderr)
        bad += 1
    else:
        block = json.loads(block_path.read_text())
        if block.get("template") != "minecraft:honeycomb_block":
            print(f"FAIL honey_crystal template {block.get('template')!r}", file=sys.stderr)
            bad += 1
        if block.get("properties") != BLOCK_PROPERTIES:
            print(f"FAIL honey_crystal properties {block.get('properties')!r}", file=sys.stderr)
            bad += 1
        state_props = block.get("state_properties", {})
        if state_props.get("facing") != {
            "type": "enum",
            "values": ["down", "east", "north", "south", "up", "west"],
        }:
            print(f"FAIL honey_crystal facing {state_props.get('facing')!r}", file=sys.stderr)
            bad += 1
        if state_props.get("waterlogged") != {"type": "boolean"}:
            print(f"FAIL honey_crystal waterlogged {state_props.get('waterlogged')!r}", file=sys.stderr)
            bad += 1
        if block.get("default_state") != {"facing": "up", "waterlogged": "false"}:
            print(f"FAIL honey_crystal default state {block.get('default_state')!r}", file=sys.stderr)
            bad += 1
        if block.get("shapes", {}).get("values") != BLOCK_SHAPES:
            print(f"FAIL honey_crystal shapes {block.get('shapes')!r}", file=sys.stderr)
            bad += 1
    # Pinned chunk (-63, 6): honey_crystals_rare places one crystal.
    result = simulate_rare()
    if result["feature_seed"] != FEATURE_SEED:
        print(f"FAIL feature seed {result['feature_seed']} != {FEATURE_SEED}", file=sys.stderr)
        bad += 1
    if result["index"] != 0:
        print(f"FAIL rare index {result['index']} != 0", file=sys.stderr)
        bad += 1
    if tuple(result["centers"]) != CENTERS:
        print(f"FAIL centers {result['centers']} != {list(CENTERS)}", file=sys.stderr)
        bad += 1
    if len(result["positions"]) != EMITTED or len(result["filtered"]) != EMITTED:
        print(
            f"FAIL emitted/filtered {len(result['positions'])}/{len(result['filtered'])}",
            file=sys.stderr,
        )
        bad += 1
    got_cells = tuple((p[0], p[1], p[2], f) for p, f in result["cells"])
    if got_cells != ((CRYSTAL_CELL[0], CRYSTAL_CELL[1], CRYSTAL_CELL[2], "down"),):
        print(f"FAIL rare cells {got_cells}", file=sys.stderr)
        bad += 1
    final = result["state"]
    if final.get(CRYSTAL_CELL) != CRYSTAL_STATE:
        print(f"FAIL crystal cell {final.get(CRYSTAL_CELL)!r}", file=sys.stderr)
        bad += 1
    support_pos = (CRYSTAL_CELL[0], CRYSTAL_CELL[1] + 1, CRYSTAL_CELL[2])
    support = final.get(support_pos)
    if support != "solid" or wbo.terrain_block(*support_pos) != CRYSTAL_SUPPORT:
        print(f"FAIL crystal support {support!r}", file=sys.stderr)
        bad += 1
    if DIFF_CELL not in result["positions"]:
        print(f"FAIL differential cell {DIFF_CELL} was not emitted", file=sys.stderr)
        bad += 1
    if final.get(DIFF_CELL) != DIFF_STATE:
        print(f"FAIL differential cell {final.get(DIFF_CELL)!r}", file=sys.stderr)
        bad += 1
    west = final.get((DIFF_CELL[0] - 1, DIFF_CELL[1], DIFF_CELL[2]))
    above7 = final.get((DIFF_CELL[0], DIFF_CELL[1] + 7, DIFF_CELL[2]))
    if not ww.is_face_full(west) or above7 != "air":
        print(
            f"FAIL differential gate west={west!r} above7={above7!r}",
            file=sys.stderr,
        )
        bad += 1
    if result["sticky_index"] != 4 or result["sticky_rarity"] != STICKY_RARITY:
        print(
            f"FAIL sticky pre-step index={result['sticky_index']} "
            f"rarity={result['sticky_rarity']!r}",
            file=sys.stderr,
        )
        bad += 1
    if not result["sticky_rarity"] >= 1.0 / 3.0:
        print("FAIL sticky rarity did not fail in the pinned chunk", file=sys.stderr)
        bad += 1
    # Chunk (-15, 0): the exposed super_common chain and no interference.
    exposed = simulate_exposed()
    super_common = exposed["honey"]["the_bumblezone:honey_crystals_super_common"]
    if (
        super_common["emitted"] != SUPER_EMITTED
        or super_common["filtered"] != SUPER_FILTERED
    ):
        print(
            f"FAIL super_common emitted/filtered "
            f"{super_common['emitted']}/{super_common['filtered']}",
            file=sys.stderr,
        )
        bad += 1
    got_super = tuple((p[0], p[1], p[2], f) for p, f in super_common["cells"])
    if got_super != SUPER_CELLS:
        print(f"FAIL super_common cells {got_super}", file=sys.stderr)
        bad += 1
    state = exposed["state"]
    if state.get(SUPER_CELLS[0][:3]) != SUPER_CRYSTAL_STATE:
        print(f"FAIL super crystal 0 {state.get(SUPER_CELLS[0][:3])!r}", file=sys.stderr)
        bad += 1
    if state.get(SUPER_CELLS[1][:3]) != SUPER_CRYSTAL_NORTH:
        print(f"FAIL super crystal 1 {state.get(SUPER_CELLS[1][:3])!r}", file=sys.stderr)
        bad += 1
    for cell in ((-240, 151, 8), (-232, 150, 8), (-225, 148, 8)):
        if state.get(cell) != "the_bumblezone:honey_web[eastwest=true]":
            print(f"FAIL web_bridge cell {cell} is {state.get(cell)!r}", file=sys.stderr)
            bad += 1
    for cell in ((-232, 151, 8), (-232, 147, 8)):
        if state.get(cell) != "minecraft:air":
            print(f"FAIL web_bridge air cell {cell} is {state.get(cell)!r}", file=sys.stderr)
            bad += 1
    for cell in ((-239, 42, 10), (-238, 42, 9)):
        if not is_sturdy(state.get(cell, "minecraft:air")):
            print(f"FAIL waxroads cell {cell} is {state.get(cell)!r}", file=sys.stderr)
            bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        "SELFTEST OK: honey_crystals_feature carries the exposed false/true "
        "configs, the random_3d_underground count 4/2/1 + biome chains and the "
        "super_common count 25 + count 200 + in_square + height_range "
        "above_bottom 20..below_top 10 chain in seven biomes' step 6; "
        "the honey_crystal block declaration has the jar's facing/waterlogged "
        "states, shapes and properties; "
        f"chunk {CHUNK} feature seed {FEATURE_SEED} centres {list(CENTERS)} emits "
        f"{EMITTED} positions and places 1 honey_crystal at {CRYSTAL_CELL} "
        f"{CRYSTAL_STATE} on {CRYSTAL_SUPPORT}, the emitted cell {DIFF_CELL} "
        f"stays {DIFF_STATE} (sturdy west support, air seven above), and the "
        f"step-6 sticky residue index {result['sticky_index']} rarity "
        f"{STICKY_RARITY} fails; chunk {SUPER_CHUNK} super_common emits "
        f"{SUPER_EMITTED} positions, filters {SUPER_FILTERED} to crystal_canyon "
        f"and places {len(SUPER_CELLS)} crystals without touching the "
        "web_bridge or wax-roads pinned cells"
    )
    return 0


def check_e2e(path: Path) -> int:
    if not path.is_file():
        print(f"FAIL e2e harness not found: {path}", file=sys.stderr)
        return 1
    text = path.read_text()
    problems = []
    result = simulate_rare()
    final = result["state"]
    want_vars = {
        "HONEY_CRYSTAL_CELL": " ".join(map(str, CRYSTAL_CELL)),
        "HONEY_CRYSTAL_DIFF_CELL": " ".join(map(str, DIFF_CELL)),
        "HONEY_CRYSTAL_BIOME": f"| biome {BIOME} ({BIOME_INDEX})",
        "POLLEN_FIELDS_READOUT": READOUTS["pollinated_fields"],
        "WEB_BRIDGE_CRYSTAL_READOUT": READOUTS["crystal_canyon"],
        "WEB_BRIDGE_HIVE_PILLAR_READOUT": READOUTS["hive_pillar"],
        "WEB_BRIDGE_HIVE_WALL_READOUT": READOUTS["hive_wall"],
        "WEB_BRIDGE_SUGAR_READOUT": READOUTS["sugar_water_floor"],
        "WAXSTONE_HOWLING_READOUT": READOUTS["howling_constructs"],
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    if final.get(CRYSTAL_CELL) != CRYSTAL_STATE:
        problems.append(f"pinned crystal cell {CRYSTAL_CELL} is {final.get(CRYSTAL_CELL)!r}")
    if final.get(DIFF_CELL) != DIFF_STATE:
        problems.append(f"differential cell {DIFF_CELL} is {final.get(DIFF_CELL)!r}")
    if len(result["cells"]) != 1:
        problems.append(f"rare cell count {len(result['cells'])} != 1")
    for marker in (
        "honey_crystals_oracle.py",
        "--check-e2e",
        "BZ_HONEY_CRYSTAL",
        "BZ_HONEY_CRYSTAL_FACE",
        "BZ_HONEY_CRYSTAL_FACE_NEG",
        "BZ_HONEY_CRYSTAL_DIFF",
        "BZ_HONEY_CRYSTAL_DIFF_AIR",
        "BZ_HONEY_CRYSTAL_CONTROL",
        "BZ_HONEY_CRYSTAL_SUMMARY",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK HONEY_CRYSTAL_CELL = {' '.join(map(str, CRYSTAL_CELL))} "
        "(honey_crystal[facing=down,waterlogged=false]); "
        f"HONEY_CRYSTAL_DIFF_CELL = {' '.join(map(str, DIFF_CELL))} "
        "(cave_air, emitted but the +7 air gate refuses it)"
    )
    print(
        f"E2E ORACLE CHECK OK: 1 honey_crystal cell at chunk {CHUNK} seed {SEED} "
        f"(step 6 index 0, centres {list(CENTERS)}, {EMITTED} emitted positions) "
        "matches the pinned e2e cells"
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
        result = simulate_rare(cx, cz)
        print(
            f"chunk ({cx},{cz}) origin [{cx * 16},0,{cz * 16}] seed {SEED} "
            f"feature seed {result['feature_seed']} step-6 index {result['index']} "
            f"centres {result['centers']} positions {len(result['positions'])} "
            f"filtered {len(result['filtered'])} cells {result['cells']}"
        )
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
