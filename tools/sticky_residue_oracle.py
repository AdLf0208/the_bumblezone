#!/usr/bin/env python3
"""Independent oracle for the carried `sticky_honey_residue_feature` feature type.

The jar's `the_bumblezone:sticky_honey_residue_feature` configured feature is
`{}` and is placed in step 6 of eight biomes as
`the_bumblezone:sticky_honey_residue_feature` (the other three placed ids,
`_common`, `_common_ceiling` and `_common_floor`, plus the unreferenced
`structure_spawned/sticky_honey_residue`, name the same configured feature).
Its placement chain is:

  1. `minecraft:rarity_filter` with `chance: 3`: one `nextFloat()` draw, kept
     when `draw < 1 / 3` (f32);
  2. the jar's `the_bumblezone:random_3d_cluster_placement` repeating
     modifier (`RepeatingPlacement`): `count` is the constant `1`, so the
     jar's `chunkNum = 0; chunkNum <= count` loop runs two clusters. Each
     cluster tries 8 times to find an air block at
     `(chunk_min_x + nextInt(4) + 8, y, chunk_min_z + nextInt(4) + 8)` with
     `y = nextInt(253) + 1` when no `height_range` is configured (or
     `min_inclusive + nextInt(max - min + 1)` for a uniform height range;
     the carried `_common_ceiling` uses 205..240 and `_common_floor` 40..60).
     With `allow_underwater` false (every carried config) the centre must be
     air. It then resets the base to `(chunk_min_x, centre_y, chunk_min_z)`
     and walks `x, z, y` over `0..=8`; when `|x| + |y| + |z| <= 12` it draws
     `nextFloat()` and emits `(base_x + x + 8, centre_y + y + 8,
     base_z + z + 8)` when `draw <= (8 - dist / 1.5f) / 8` (f32). The brief's
     "24-attempt cave_air/sugar-water centre scan, 180 offsets" was a
     paraphrase; the 7.17.3 jar's class and source are 8 attempts and the
     Manhattan-filtered 9x9x9 cube above, and the artefact wins.
  3. `minecraft:biome`: keeps the positions whose block biome lists the
     placed id in step 6;
  4. the feature places `the_bumblezone:sticky_honey_residue` through the
     jar's `StickyHoneyResidueFeature.place` rule (shared with `web_wall`):
     an air cell with at least one full sturdy neighbour face keeps the faces
     whose neighbour has a full face, clears horizontal faces that leave the
     sticky block's chunk, needs at least one face left, and writes the block
     with `NEIGHBORS | CLIENTS`.

Since 0.1.29 the step-6 order carries the honey_crystals placed features
before the sticky residue features (the jar's own order): step-6 indices are
honey_crystals_rare 0, honey_crystals_uncommon 1,
honey_crystals_super_common 2, honey_crystals_common 3,
sticky_honey_residue_feature 4, sticky_honey_residue_common_ceiling 5,
sticky_honey_residue_common_floor 6 and sticky_honey_residue_common 7. The
pinned chunk is (-63, 9): a pollinated_fields chunk whose 3x3 neighbourhood is
pollinated_fields alone, so the step-6 selected features are
honey_crystals_rare (index 0, which emits no positions here: the eight centre
attempts find no cave_air) and sticky_honey_residue_feature (index 4, whose
rarity roll 0.096 passes, clusters at y 187 and 179 emit 207 positions and
place 22 sticky_honey_residue cells).

This tool re-derives the pinned chunk (-63, 9) over the carried terrain and
feature oracles (`web_wall_oracle.simulate` supplies the state after step 0's
`pollinated_caves`, step 4's `pollinated_surface_thin` and step 5's
`web_wall`; reads outside the decorated chunk see the neighbour chunks'
terrain, which is the terrain stage during decoration). No Rust and no
packaged byte is used.

    python3 tools/sticky_residue_oracle.py --selftest
    python3 tools/sticky_residue_oracle.py --plan 20261105 -63 9
    python3 tools/sticky_residue_oracle.py --check-e2e tools/e2e.sh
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
import pollinated_caves_oracle as pco  # noqa: E402
import terrain_noise as tn  # noqa: E402
import wax_oracle as wo  # noqa: E402
import wax_stone_oracle as wso  # noqa: E402
import web_wall_oracle as ww  # noqa: E402

SEED = 20261105
CHUNK = (-63, 9)
ORIGIN = (-1008, 144)
CENTER = (-1000, 152)
PLACED = "the_bumblezone:sticky_honey_residue_feature"
BIOME = "the_bumblezone:pollinated_fields"
BIOME_INDEX = 2
FEATURE_SEED = -6857479800888698543
RARITY_ROLL = 0.09601634740829468
CLUSTER_Y = (187, 179)
POSITION_COUNT = 207
STICKY_CELL = (-1000, 197, 154)
STICKY_CELL_STATE = "sticky:up=true,north=true,east=false,south=false,west=true,down=false"
DIFF_CELL = (-1000, 195, 156)
STICKY_CELLS = (
    (-1000, 195, 154, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-1000, 196, 154, "sticky:up=false,north=true,east=false,south=false,west=true,down=false"),
    (-1000, 197, 154, "sticky:up=true,north=true,east=false,south=false,west=true,down=false"),
    (-999, 197, 154, "sticky:up=true,north=true,east=false,south=false,west=false,down=false"),
    (-999, 198, 155, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-998, 195, 154, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-998, 196, 154, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-998, 197, 154, "sticky:up=true,north=true,east=true,south=false,west=false,down=false"),
    (-998, 198, 155, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-997, 195, 154, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-997, 198, 155, "sticky:up=true,north=true,east=true,south=false,west=false,down=false"),
    (-996, 195, 154, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-996, 196, 154, "sticky:up=true,north=true,east=true,south=false,west=false,down=false"),
    (-996, 197, 155, "sticky:up=true,north=true,east=true,south=false,west=false,down=false"),
    (-995, 195, 154, "sticky:up=true,north=true,east=false,south=false,west=false,down=false"),
    (-994, 195, 154, "sticky:up=true,north=true,east=false,south=false,west=false,down=false"),
    (-994, 196, 155, "sticky:up=true,north=true,east=false,south=false,west=false,down=false"),
    (-1000, 191, 152, "sticky:up=true,north=true,east=false,south=false,west=true,down=false"),
    (-1000, 194, 154, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-997, 191, 152, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-997, 193, 153, "sticky:up=false,north=true,east=false,south=false,west=false,down=false"),
    (-995, 192, 152, "sticky:up=true,north=true,east=true,south=false,west=false,down=false"),
)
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

_CONTRACT = json.loads((ROOT / "tools/feature_contract.json").read_text())
_ZOOM = tn.BiomeZoom(SEED)


def _f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


def _f32bits(value: float) -> int:
    return struct.unpack("<I", struct.pack("<f", value))[0]


def chance(manhattan: int) -> float | None:
    """Java `(8 - (dist / 1.5f)) / 8` for `dist <= 12`, else `None`."""
    if manhattan > 12:
        return None
    return _f32(_f32(_f32(8.0) - _f32(_f32(manhattan) / _f32(1.5))) / _f32(8.0))


def biome_at(x: int, y: int, z: int) -> str:
    """The block-resolution biome (vanilla's jittered block-to-quart zoom)."""
    quart = _ZOOM.quart_at_block([x, min(max(y, 0), 255), z])
    return tn.BIOMES[tn.biome_index(quart, SEED)]


def neighbour_state(x: int, y: int, z: int) -> str:
    """A neighbour chunk's terrain-stage block: the two-run column shape."""
    if y < 0 or y > 255:
        return "air"
    top = wso.floor_top(x, z)
    bottom = pco.ceiling_bottom(x, z)
    return "solid" if (y <= top or y >= bottom) else "air"


class State(dict):
    """The decorated chunk's state; reads outside it see the neighbour terrain."""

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
        return neighbour_state(*key)

    def __getitem__(self, key):
        if dict.__contains__(self, key):
            return dict.__getitem__(self, key)
        x, _y, z = key
        if (x >> 4) == self.cx and (z >> 4) == self.cz:
            raise KeyError(key)
        return neighbour_state(*key)


def sticky_place(state: State, pos: tuple[int, int, int]) -> bool:
    """The jar's `StickyHoneyResidueFeature.place` at `pos`."""
    if not ww.is_air(state.get(pos, "air")):
        return False
    survives = False
    for direction in ww.DIR_ORDER:
        dx, dy, dz = ww.DIRS[direction]
        if ww.is_face_full(state.get((pos[0] + dx, pos[1] + dy, pos[2] + dz), "air")):
            survives = True
            break
    if not survives:
        return False
    attached: dict[str, bool] = {}
    for direction in ww.DIR_ORDER:
        dx, dy, dz = ww.DIRS[direction]
        attached[direction.lower()] = ww.is_face_full(
            state.get((pos[0] + dx, pos[1] + dy, pos[2] + dz), "air")
        )
    chunk = (pos[0] >> 4, pos[2] >> 4)
    for direction in ("NORTH", "EAST", "SOUTH", "WEST"):
        dx, dy, dz = ww.DIRS[direction]
        neighbor = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
        if (neighbor[0] >> 4, neighbor[2] >> 4) != chunk:
            attached[direction.lower()] = False
    if not any(attached.values()):
        return False
    state[pos] = ww.sticky_state(attached)
    return True


def cluster_positions(
    state: State,
    rng: wo.WorldgenRandom,
    origin: tuple[int, int, int],
    count: int,
    height_range: tuple[int, int] | None,
) -> tuple[list[tuple[int, int, int]], list[int]]:
    """The jar's `Random3DClusterPlacement.getPositions` for one origin."""
    positions: list[tuple[int, int, int]] = []
    base_ys: list[int] = []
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
            if ww.is_air(state.get((ox + dx, y, oz + dz), "air")):
                base_y = y
                found = True
                break
        if not found:
            continue
        base_ys.append(base_y)
        for x in range(9):
            for z in range(9):
                for y_off in range(9):
                    distance = abs(x) + abs(y_off) + abs(z)
                    limit = chance(distance)
                    if limit is None:
                        continue
                    roll = rng.next_float()
                    if roll <= limit:
                        positions.append((ox + x + 8, base_y + y_off + 8, oz + z + 8))
    return positions, base_ys


def allows(placed_id: str, pos: tuple[int, int, int]) -> bool:
    short = biome_at(*pos).split(":", 1)[1]
    steps = _CONTRACT["biomes"].get(short, {}).get("steps", [])
    return len(steps) > 6 and placed_id in steps[6]


def placement_chain() -> dict:
    """The jar's placement chain of the pinned placed feature, from the contract."""
    chain = _CONTRACT["placement"][PLACED]
    if not isinstance(chain, list):
        raise SystemExit(f"FAIL {PLACED}: placement is not a list")
    return chain


def honey_crystals_rare_run(cx: int, cz: int, state: State) -> dict:
    """The step-6 index-0 `honey_crystals_rare` run in this chunk."""
    ox, oz = cx * 16, cz * 16
    rng = wo.WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, ox, oz)
    index = wo.feature_index("honey_crystals_rare", 6)
    rng.set_feature_seed(feature_seed, index, 6)
    positions: list[tuple[int, int, int]] = []
    centers: list[int] = []
    for _ in range(2):  # the jar's count 1 runs chunkNum 0..=1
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
            positions.append((ox + first, found + third, oz + second))
    cells: list[tuple[tuple[int, int, int], str]] = []
    faces = (
        ("down", (0, -1, 0)),
        ("up", (0, 1, 0)),
        ("north", (0, 0, -1)),
        ("south", (0, 0, 1)),
        ("west", (-1, 0, 0)),
        ("east", (1, 0, 0)),
    )
    for pos in positions:
        if not allows("the_bumblezone:honey_crystals_rare", pos):
            continue
        if state.get(pos, "air") != "cave_air":
            continue
        blocked = False
        for dx, dy, dz in ((0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0)):
            probe = (pos[0] + dx * 7, pos[1] + dy * 7, pos[2] + dz * 7)
            if state.get(probe, "air") == "air":
                blocked = True
                break
        if blocked:
            continue
        for name, (dx, dy, dz) in faces:
            behind = (pos[0] - dx, pos[1] - dy, pos[2] - dz)
            if not ww.is_face_full(state.get(behind, "air")):
                continue
            if (behind[0] >> 4) != cx or (behind[2] >> 4) != cz:
                break
            cells.append((pos, name))
            break
    return {
        "feature_seed": feature_seed,
        "index": index,
        "centers": centers,
        "positions": len(positions),
        "cells": cells,
    }


def simulate(cx: int = CHUNK[0], cz: int = CHUNK[1]) -> dict:
    """The pinned chunk after step 6's `sticky_honey_residue_feature`."""
    base = dict(ww.simulate(cx, cz)["state"])
    state = State(cx, cz, base)
    ox, oz = cx * 16, cz * 16
    rng = wo.WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, ox, oz)
    index = wo.feature_index("sticky_honey_residue_feature", 6)
    rng.set_feature_seed(feature_seed, index, 6)
    origins = [(ox, 0, oz)]
    rarity_roll = None
    base_ys: list[int] = []
    positions: list[tuple[int, int, int]] = []
    chain = placement_chain()
    for modifier in chain:
        kind = modifier["type"]
        if kind == "minecraft:rarity_filter":
            rarity_roll = rng.next_float()
            threshold = _f32(1.0 / _f32(float(modifier["chance"])))
            if not rarity_roll < threshold:
                origins = []
        elif kind == "minecraft:count":
            origins = [origin for origin in origins for _ in range(int(modifier["count"]))]
        elif kind == "the_bumblezone:random_3d_cluster_placement":
            if modifier.get("allow_underwater"):
                raise SystemExit("FAIL carried sticky placement sets allow_underwater")
            height_range = None
            if "height_range" in modifier:
                rng_range = modifier["height_range"]
                if rng_range.get("type") != "minecraft:uniform":
                    raise SystemExit("FAIL unsupported carried height_range type")
                height_range = (
                    int(rng_range["min_inclusive"]),
                    int(rng_range["max_inclusive"]),
                )
            expanded = []
            for origin in origins:
                emitted, ys = cluster_positions(
                    state,
                    rng,
                    origin,
                    int(modifier["count"]),
                    height_range,
                )
                expanded.extend(emitted)
                base_ys.extend(ys)
            positions = expanded
        elif kind == "minecraft:biome":
            positions = [pos for pos in positions if allows(PLACED, pos)]
        else:
            raise SystemExit(f"FAIL unexpected modifier {kind}")
    sticky: list[tuple[tuple[int, int, int], str]] = []
    for pos in positions:
        if sticky_place(state, pos):
            sticky.append((pos, state[pos]))
    return {
        "feature_seed": feature_seed,
        "index": index,
        "rarity_roll": rarity_roll,
        "base_ys": base_ys,
        "positions": positions,
        "sticky": sticky,
        "state": state,
        "base": base,
    }


def selftest() -> int:
    bad = 0
    for distance, want_bits in (
        (0, 0x3F800000),
        (1, 0x3F6AAAAB),
        (2, 0x3F555555),
        (5, 0x3F155556),
        (8, 0x3EAAAAAA),
        (11, 0x3DAAAAA8),
        (12, 0x00000000),
    ):
        got = chance(distance)
        if got is None or _f32bits(got) != want_bits:
            print(
                f"FAIL chance({distance}) = {got!r}, want bits {want_bits:08x}",
                file=sys.stderr,
            )
            bad += 1
    if chance(13) is not None:
        print("FAIL chance(13) is not None", file=sys.stderr)
        bad += 1
    # The carried placement chain and biome steps (values from the jar contract).
    chain = placement_chain()
    if [m["type"] for m in chain] != [
        "minecraft:rarity_filter",
        "the_bumblezone:random_3d_cluster_placement",
        "minecraft:biome",
    ]:
        print(f"FAIL placement chain types {chain}", file=sys.stderr)
        bad += 1
    if chain[0].get("chance") != 3 or chain[1].get("count") != 1:
        print(f"FAIL placement chain values {chain}", file=sys.stderr)
        bad += 1
    if chain[1].get("allow_underwater") is not False or "height_range" in chain[1]:
        print(f"FAIL placement chain cluster config {chain[1]}", file=sys.stderr)
        bad += 1
    feature_biomes = {
        name
        for name, row in _CONTRACT["biomes"].items()
        if len(row["steps"]) > 6 and PLACED in row["steps"][6]
    }
    if len(feature_biomes) != 8 or "floral_meadow" in feature_biomes:
        print(f"FAIL sticky_honey_residue_feature step-6 biomes {sorted(feature_biomes)}", file=sys.stderr)
        bad += 1
    if "the_bumblezone:sticky_honey_residue_common" not in _CONTRACT["biomes"]["crystal_canyon"]["steps"][6]:
        print("FAIL crystal_canyon step 6 lacks sticky_honey_residue_common", file=sys.stderr)
        bad += 1
    for placed in (
        "the_bumblezone:sticky_honey_residue_common_ceiling",
        "the_bumblezone:sticky_honey_residue_common_floor",
    ):
        if placed not in _CONTRACT["biomes"]["howling_constructs"]["steps"][6]:
            print(f"FAIL howling_constructs step 6 lacks {placed}", file=sys.stderr)
            bad += 1
    if wo.feature_index("sticky_honey_residue_feature", 6) != 4:
        print("FAIL sticky_honey_residue_feature step-6 index is not 4", file=sys.stderr)
        bad += 1
    order = wo.feature_step_order()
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
    if order.get(5) != [
        "the_bumblezone:web_wall",
        "the_bumblezone:web_bridge_lower",
        "the_bumblezone:web_bridge_upper",
        "the_bumblezone:web_ceiling_middle",
    ]:
        print(f"FAIL step-5 order drifted: {order.get(5)}", file=sys.stderr)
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
    # The pinned chunk and its 3x3 neighbourhood are pollinated_fields alone.
    for qx in (-256, -245, -255, -246):
        for qz in (32, 43, 33, 42):
            for qy in (0, 63):
                if tn.BIOMES[tn.biome_index([qx, qy, qz], SEED)] != BIOME:
                    print(f"FAIL 3x3 neighbourhood quart [{qx},{qy},{qz}] is not pollinated_fields", file=sys.stderr)
                    bad += 1
    result = simulate()
    if result["feature_seed"] != FEATURE_SEED:
        print(f"FAIL feature seed {result['feature_seed']} != {FEATURE_SEED}", file=sys.stderr)
        bad += 1
    if result["index"] != 4:
        print(f"FAIL step-6 index {result['index']} != 4", file=sys.stderr)
        bad += 1
    rare = honey_crystals_rare_run(
        CHUNK[0], CHUNK[1], State(CHUNK[0], CHUNK[1], result["base"])
    )
    if rare["index"] != 0 or rare["positions"] != 0 or rare["cells"]:
        print(f"FAIL honey_crystals_rare pre-step {rare}", file=sys.stderr)
        bad += 1
    if result["rarity_roll"] != RARITY_ROLL:
        print(f"FAIL rarity roll {result['rarity_roll']!r} != {RARITY_ROLL!r}", file=sys.stderr)
        bad += 1
    if tuple(result["base_ys"]) != CLUSTER_Y:
        print(f"FAIL cluster base ys {result['base_ys']} != {list(CLUSTER_Y)}", file=sys.stderr)
        bad += 1
    if len(result["positions"]) != POSITION_COUNT:
        print(f"FAIL emitted positions {len(result['positions'])} != {POSITION_COUNT}", file=sys.stderr)
        bad += 1
    got_sticky = tuple((p[0], p[1], p[2], s) for p, s in result["sticky"])
    if got_sticky != STICKY_CELLS:
        print(f"FAIL sticky cells {got_sticky}", file=sys.stderr)
        bad += 1
    final = result["state"]
    if final.get(STICKY_CELL) != STICKY_CELL_STATE:
        print(f"FAIL pinned sticky cell {final.get(STICKY_CELL)!r}", file=sys.stderr)
        bad += 1
    if DIFF_CELL not in result["positions"]:
        print(f"FAIL differential cell {DIFF_CELL} is not an emitted position", file=sys.stderr)
        bad += 1
    if final.get(DIFF_CELL) != "air" or any(p == DIFF_CELL for p, _ in result["sticky"]):
        print(f"FAIL differential cell {DIFF_CELL} is {final.get(DIFF_CELL)!r}", file=sys.stderr)
        bad += 1
    if biome_at(*STICKY_CELL) != BIOME or biome_at(*DIFF_CELL) != BIOME:
        print("FAIL pinned cells are not in pollinated_fields", file=sys.stderr)
        bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        "SELFTEST OK: the f32 offset chances match the JVM values; step-6 order is "
        "honey_crystals_rare 0, honey_crystals_uncommon 1, "
        "honey_crystals_super_common 2, honey_crystals_common 3, "
        "sticky_honey_residue_feature 4, sticky_honey_residue_common_ceiling 5, "
        "sticky_honey_residue_common_floor 6, sticky_honey_residue_common 7 "
        "(step 0/4/5 orders unchanged) and honey_crystals_rare emits no positions "
        "in the pinned chunk; "
        f"chunk {CHUNK} feature seed {FEATURE_SEED} rarity roll {RARITY_ROLL} clusters "
        f"at y {list(CLUSTER_Y)} emit {POSITION_COUNT} positions and place "
        f"{len(STICKY_CELLS)} sticky_honey_residue cells (pinned {STICKY_CELL} "
        f"{STICKY_CELL_STATE}), with the emitted air differential cell {DIFF_CELL}"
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
    final = result["state"]
    want_vars = {
        "STICKY_RESIDUE_X": str(ORIGIN[0]),
        "STICKY_RESIDUE_Z": str(ORIGIN[1]),
        "STICKY_RESIDUE_CENTER_X": str(CENTER[0]),
        "STICKY_RESIDUE_CENTER_Z": str(CENTER[1]),
        "STICKY_RESIDUE_CELL": " ".join(map(str, STICKY_CELL)),
        "STICKY_RESIDUE_DIFF_CELL": " ".join(map(str, DIFF_CELL)),
        "STICKY_RESIDUE_BIOME": f"| biome {BIOME} ({BIOME_INDEX})",
        "POLLEN_FIELDS_READOUT": POLLEN_FIELDS_READOUT,
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    if final.get(STICKY_CELL) != STICKY_CELL_STATE:
        problems.append(f"pinned sticky cell {STICKY_CELL} is {final.get(STICKY_CELL)!r}")
    if final.get(DIFF_CELL) != "air":
        problems.append(f"differential cell {DIFF_CELL} is {final.get(DIFF_CELL)!r}")
    if len(result["sticky"]) != len(STICKY_CELLS):
        problems.append(f"sticky cell count {len(result['sticky'])} != {len(STICKY_CELLS)}")
    for marker in (
        "sticky_residue_oracle.py",
        "--check-e2e",
        "BZ_STICKY_RESIDUE",
        "BZ_STICKY_RESIDUE_FACE",
        "BZ_STICKY_RESIDUE_FACE_NEG",
        "BZ_STICKY_RESIDUE_DIFF",
        "BZ_STICKY_RESIDUE_DIFF_AIR",
        "BZ_STICKY_RESIDUE_CONTROL",
        "BZ_STICKY_RESIDUE_SUMMARY",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK STICKY_RESIDUE_CELL = {' '.join(map(str, STICKY_CELL))} "
        "(sticky_honey_residue[up=true,north=true,west=true]); "
        f"STICKY_RESIDUE_DIFF_CELL = {' '.join(map(str, DIFF_CELL))} "
        "(air, emitted but no full face)"
    )
    print(
        f"E2E ORACLE CHECK OK: {len(STICKY_CELLS)} sticky_honey_residue cells at chunk "
        f"{CHUNK} seed {SEED} (step 6, clusters y {list(CLUSTER_Y)}) match the pinned "
        "e2e cells"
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
            f"feature seed {result['feature_seed']} step-6 index {result['index']} "
            f"rarity roll {result['rarity_roll']!r} cluster ys {result['base_ys']} "
            f"positions {len(result['positions'])} sticky {len(result['sticky'])}"
        )
        for pos, state in result["sticky"]:
            print(f"    sticky {pos} {state}")
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
