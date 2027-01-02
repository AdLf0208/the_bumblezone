#!/usr/bin/env python3
"""Independent oracle for the carried `web_wall` feature type.

The jar's `the_bumblezone:web_wall` feature (configured feature `{}`, placed
feature `the_bumblezone:web_wall` with the vanilla placement chain
`[minecraft:count 5, minecraft:height_range (above_bottom 48 .. below_top 16),
minecraft:biome]`, installed in step 5 of all nine biomes) runs up to five
times per decorated chunk. Each placement draws a y in 48..239 and, when the
chunk middle block `(chunk_x*16+8, y, chunk_z*16+8)` is `minecraft:cave_air`:

  1. tries the three `Direction.Axis` values in order X, Y, Z; for each it
     collects the connected space in that axis plane (facings X: N,S,U,D; Z:
     E,W,U,D; Y: E,W,N,S) through air, `pile_of_pollen` and `honey_web`, failing
     the plane when any visited cell is more than 14 blocks from the middle;
  2. for the first valid plane, visits its cells in the jar's Java
     `HashSet<BlockPos>` iteration order (initial capacity 16, load factor
     0.75, `Vec3i.hashCode` = `(y + z*31)*31 + x`, spread `h ^ (h >>> 16)`);
  3. per cell draws 12 attempts of `nextInt(9) - 4` on x, y, z and places
     `sticky_honey_residue` at that offset when the cell is air, has at least
     one full neighbour face, keeps the faces whose neighbour has a full face
     (`isFaceFullFast`, the full sturdy face here; piles and webs have no
     collision), clears horizontal faces that leave the sticky block's chunk,
     and has at least one face left;
  4. writes `honey_web` on every plane cell with the axis property set
     (`X` northsouth, `Y` updown, `Z` eastwest), preserving an existing honey
     web's other properties, with no block updates.

The placed feature's random is the chunk's decoration random re-seeded per
feature (`set_feature_seed(feature_seed, step_local_index, step)`); the height
draws and the feature's own draws share that stream, so a placement that fires
advances the y draws after it. The step-0 `pollinated_caves` feature and the
step-4 `pollinated_surface_thin` feature run before step 5 and their writes are
part of the world state the pinned chunk (-63, 6) is simulated over.

    python3 tools/web_wall_oracle.py --selftest
    python3 tools/web_wall_oracle.py --plan 20261105 -63 6
    python3 tools/web_wall_oracle.py --check-e2e tools/e2e.sh
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import layered_surface_oracle as lso  # noqa: E402
import pollinated_caves_oracle as pco  # noqa: E402
import terrain_noise as tn  # noqa: E402
import wax_oracle as wo  # noqa: E402

SEED = 20261105
# The pinned e2e chunk: a pollinated_fields chunk whose 3x3 neighbourhood is
# pollinated_fields alone, whose step-0 caves and step-4 surface piles exist,
# and whose 4th web_wall height draw (y 223) lands in a carved cave_air pocket
# at the chunk middle, growing an X-axis (northsouth) web plane of 3 cells.
CHUNK = (-63, 6)
ORIGIN = (-1008, 96)
CENTER = (-1000, 104)
PLACED_Y = 223
HONEY_CELL = (-1000, 223, 104)
HONEY_LOW_CELL = (-1000, 221, 104)
HONEY_MID_CELL = (-1000, 222, 104)
STICKY_CELL = (-1004, 226, 100)
STICKY_CELLS = (
    (-1000, 221, 107),
    (-1004, 226, 100),
    (-996, 223, 100),
    (-998, 224, 100),
    (-1003, 225, 103),
)
DIFF_CELL = (-1000, 224, 104)
BIOME = "the_bumblezone:pollinated_fields"
BIOME_INDEX = 2
DRAWS = (109, 213, 224, 223, 180)
FEATURE_SEED = 4690791428644435649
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

DIRS = {
    "DOWN": (0, -1, 0),
    "UP": (0, 1, 0),
    "NORTH": (0, 0, -1),
    "SOUTH": (0, 0, 1),
    "WEST": (-1, 0, 0),
    "EAST": (1, 0, 0),
}
DIR_ORDER = ("DOWN", "UP", "NORTH", "SOUTH", "WEST", "EAST")
OPPOSITE = {
    "DOWN": "UP",
    "UP": "DOWN",
    "NORTH": "SOUTH",
    "SOUTH": "NORTH",
    "WEST": "EAST",
    "EAST": "WEST",
}
AXIS_FACINGS = {
    "X": ("NORTH", "SOUTH", "UP", "DOWN"),
    "Z": ("EAST", "WEST", "UP", "DOWN"),
    "Y": ("EAST", "WEST", "NORTH", "SOUTH"),
}
AXIS_PROPERTY = {"X": "northsouth", "Z": "eastwest", "Y": "updown"}
HONEY_PROPS = ("northsouth", "eastwest", "updown")
STICKY_PROPS = ("up", "north", "east", "south", "west", "down")
MAX_DISTANCE = 14
STICKY_ATTEMPTS = 12
STICKY_SPREAD = 9
STICKY_OFFSET = 4
MIN_Y = 48
MAX_Y = 239


def _i32(value: int) -> int:
    value &= 0xFFFFFFFF
    return value - (1 << 32) if value >= (1 << 31) else value


def block_pos_hash(pos: tuple[int, int, int]) -> int:
    """Java `Vec3i.hashCode()`: `(y + z * 31) * 31 + x`, wrapping i32."""
    x, y, z = pos
    return _i32((y + z * 31) * 31 + x)


class JavaHashSet:
    """Java 21 `HashSet<BlockPos>` iteration order for an insertion sequence."""

    def __init__(self) -> None:
        self.table: list[list[tuple[int, int, int]]] | None = None
        self.size = 0
        self.threshold = 0
        self.keys: set[tuple[int, int, int]] = set()

    def _hash(self, pos: tuple[int, int, int]) -> int:
        h = block_pos_hash(pos)
        return _i32(h ^ ((h & 0xFFFFFFFF) >> 16))

    def _resize(self) -> None:
        old = self.table
        old_capacity = 0 if old is None else len(old)
        new_capacity = 16 if old_capacity == 0 else old_capacity * 2
        new: list[list[tuple[int, int, int]]] = [[] for _ in range(new_capacity)]
        if old is not None:
            for index, bucket in enumerate(old):
                for pos in bucket:
                    h = self._hash(pos)
                    if h & old_capacity == 0:
                        new[index].append(pos)
                    else:
                        new[index + old_capacity].append(pos)
        self.table = new
        self.threshold = int(new_capacity * 0.75)

    def add(self, pos: tuple[int, int, int]) -> bool:
        if pos in self.keys:
            return False
        if self.table is None:
            self._resize()
        h = self._hash(pos)
        self.table[h & (len(self.table) - 1)].append(pos)
        self.keys.add(pos)
        self.size += 1
        if self.size > self.threshold:
            self._resize()
        return True

    def __contains__(self, pos: tuple[int, int, int]) -> bool:
        return pos in self.keys

    def order(self) -> list[tuple[int, int, int]]:
        if self.table is None:
            return []
        out: list[tuple[int, int, int]] = []
        for bucket in self.table:
            out.extend(bucket)
        return out


def is_air(state: str) -> bool:
    return state in ("air", "cave_air")


def is_pile(state: str) -> bool:
    return state.startswith("pile:")


def is_traversable(state: str) -> bool:
    return is_air(state) or is_pile(state) or state.startswith("honey_web")


def is_face_full(state: str) -> bool:
    """`isFaceFullFast` on the carried full-cube terrain blocks; the piles,
    the suspicious pile, webs and residues have no collision shape."""
    return state in ("solid", "filled_porous")


def honey_state(props: dict[str, bool]) -> str:
    return "honey_web:" + ",".join(
        f"{name}={'true' if props[name] else 'false'}" for name in HONEY_PROPS
    )


def sticky_state(props: dict[str, bool]) -> str:
    return "sticky:" + ",".join(
        f"{name}={'true' if props[name] else 'false'}" for name in STICKY_PROPS
    )


def parse_honey(state: str) -> dict[str, bool]:
    out: dict[str, bool] = {}
    for pair in state.split(":", 1)[1].split(","):
        name, value = pair.split("=")
        out[name] = value == "true"
    return out


def sticky_place(
    state: dict[tuple[int, int, int], str],
    rng: wo.WorldgenRandom,
    pos: tuple[int, int, int],
    in_chunk,
) -> bool | None:
    """The jar's `StickyHoneyResidueFeature.place` at `pos`."""
    if not is_air(state.get(pos, "air")):
        return False
    survives = False
    for direction in DIR_ORDER:
        dx, dy, dz = DIRS[direction]
        neighbor = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
        if not in_chunk(neighbor):
            return None
        if is_face_full(state.get(neighbor, "air")):
            survives = True
            break
    if not survives:
        return False
    attached: dict[str, bool] = {}
    for direction in DIR_ORDER:
        dx, dy, dz = DIRS[direction]
        neighbor = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
        attached[direction.lower()] = is_face_full(state.get(neighbor, "air"))
    chunk = (pos[0] >> 4, pos[2] >> 4)
    for direction in ("NORTH", "EAST", "SOUTH", "WEST"):
        dx, dy, dz = DIRS[direction]
        neighbor = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
        if (neighbor[0] >> 4, neighbor[2] >> 4) != chunk:
            attached[direction.lower()] = False
    if not any(attached.values()):
        return False
    state[pos] = sticky_state(attached)
    return True


def web_wall_place(
    state: dict[tuple[int, int, int], str],
    rng: wo.WorldgenRandom,
    origin: tuple[int, int, int],
    cx: int,
    cz: int,
) -> dict:
    """One `WebWall.place` call at `origin`; the pinned chunk stays inside."""
    ox, oz = cx * 16, cz * 16

    def in_chunk(pos: tuple[int, int, int]) -> bool:
        return ox <= pos[0] < ox + 16 and oz <= pos[2] < oz + 16 and 0 <= pos[1] <= 255

    center = ((origin[0] >> 4) * 16 + 8, origin[1], (origin[2] >> 4) * 16 + 8)
    if state.get(center) != "cave_air":
        return {"placed": False, "reason": "center-not-cave-air", "center": center}
    for axis in ("X", "Y", "Z"):
        spaces = JavaHashSet()
        spaces.add(center)

        def set_if_valid(current: tuple[int, int, int]) -> bool:
            for direction in AXIS_FACINGS[axis]:
                dx, dy, dz = DIRS[direction]
                nxt = (current[0] + dx, current[1] + dy, current[2] + dz)
                if any(abs(nxt[i] - center[i]) > MAX_DISTANCE for i in range(3)):
                    return False
                if nxt not in spaces:
                    if not in_chunk(nxt):
                        raise RuntimeError(
                            f"read outside chunk at {nxt} axis {axis} center {center}"
                        )
                    if is_traversable(state.get(nxt, "air")):
                        spaces.add(nxt)
                        if not set_if_valid(nxt):
                            return False
            return True

        if not set_if_valid(center):
            continue
        honey = []
        sticky = []
        for pos in spaces.order():
            for _ in range(STICKY_ATTEMPTS):
                dx = rng.next_int_bound(STICKY_SPREAD) - STICKY_OFFSET
                dy = rng.next_int_bound(STICKY_SPREAD) - STICKY_OFFSET
                dz = rng.next_int_bound(STICKY_SPREAD) - STICKY_OFFSET
                target = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
                if not in_chunk(target):
                    raise RuntimeError(f"sticky write outside chunk at {target} from {pos}")
                placed = sticky_place(state, rng, target, in_chunk)
                if placed is None:
                    raise RuntimeError(f"sticky read outside chunk at {target}")
                if placed:
                    sticky.append(target)
            current = state.get(pos, "air")
            if current.startswith("honey_web"):
                props = parse_honey(current)
                props[AXIS_PROPERTY[axis]] = True
            else:
                props = {name: False for name in HONEY_PROPS}
                props[AXIS_PROPERTY[axis]] = True
            state[pos] = honey_state(props)
            honey.append((pos, state[pos]))
        return {
            "placed": True,
            "axis": axis,
            "center": center,
            "honey": honey,
            "sticky": sticky,
        }
    return {"placed": False, "reason": "no-valid-space", "center": center}


def simulate(cx: int = CHUNK[0], cz: int = CHUNK[1]) -> dict:
    """The pinned chunk after step 0, step 4 and the step-5 web_wall feature."""
    state = dict(pco.simulate(cx, cz)["state"])
    entries = lso.plan(cx, cz, state=state)
    for entry in entries:
        for cell in entry["cells"]:
            state[(entry["bx"], cell["y"], entry["bz"])] = (
                "suspicious" if cell["rare"] else f"pile:{cell['layer']}"
            )
    pre_web = dict(state)
    rng = wo.WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, cx * 16, cz * 16)
    index = wo.feature_index("web_wall", 5)
    rng.set_feature_seed(feature_seed, index, 5)
    results = []
    for _ in range(5):
        y = MIN_Y + rng.next_int_bound(MAX_Y - MIN_Y + 1)
        result = web_wall_place(state, rng, (cx * 16, y, cz * 16), cx, cz)
        result["y"] = y
        results.append(result)
    return {
        "results": results,
        "state": state,
        "pre_web": pre_web,
        "entries": entries,
        "feature_seed": feature_seed,
        "index": index,
        "ys": [result["y"] for result in results],
    }


# OpenJDK's `HashSet<BlockPos>` iteration order for this insertion sequence
# (pinned from `java` over a `(y + z * 31) * 31 + x` hash key).
JAVA_ORDER_SEQUENCE = (
    (-300, 48, -240),
    (-299, 48, -240),
    (-300, 49, -240),
    (-300, 48, -241),
    (-299, 49, -241),
    (-298, 48, -240),
    (-297, 47, -239),
    (-296, 46, -238),
    (-295, 45, -237),
    (-294, 44, -236),
    (-293, 43, -235),
    (-292, 42, -234),
    (-291, 41, -233),
    (-290, 40, -232),
    (-289, 39, -231),
    (-288, 38, -230),
    (-287, 37, -229),
    (-286, 36, -228),
    (-285, 35, -227),
    (-284, 34, -226),
    (-283, 33, -225),
    (-282, 32, -224),
    (-281, 31, -223),
    (-280, 30, -222),
    (-279, 29, -221),
)
JAVA_ORDER_EXPECTED = (
    (-296, 46, -238),
    (-285, 35, -227),
    (-300, 48, -240),
    (-299, 48, -240),
    (-298, 48, -240),
    (-287, 37, -229),
    (-289, 39, -231),
    (-300, 48, -241),
    (-280, 30, -222),
    (-291, 41, -233),
    (-293, 43, -235),
    (-282, 32, -224),
    (-284, 34, -226),
    (-295, 45, -237),
    (-297, 47, -239),
    (-286, 36, -228),
    (-288, 38, -230),
    (-300, 49, -240),
    (-299, 49, -241),
    (-290, 40, -232),
    (-279, 29, -221),
    (-292, 42, -234),
    (-281, 31, -223),
    (-294, 44, -236),
    (-283, 33, -225),
)


def selftest() -> int:
    bad = 0
    for pos, want in (
        ((8, 100, 8), 10796),
        ((-300, 48, -240), -229452),
        ((2_000_000_000, 1_000_000, 1_000_000), -1_302_967_296),
    ):
        if block_pos_hash(pos) != want:
            print(f"FAIL hash {pos}: {block_pos_hash(pos)} != {want}", file=sys.stderr)
            bad += 1
    set_ = JavaHashSet()
    for pos in JAVA_ORDER_SEQUENCE:
        set_.add(pos)
    if tuple(set_.order()) != JAVA_ORDER_EXPECTED:
        print("FAIL Java HashSet order vector", file=sys.stderr)
        bad += 1
    # The wrapped WorldgenRandom stream (horizon-core/src/random/worldgen.rs).
    wrapped = wo.WorldgenRandom()
    wrapped.set_seed(0)
    got = (
        wrapped.next_int_bound(1),
        wrapped.next_int_bound(16),
        wrapped.next_int_bound(16),
        wrapped.next_long(),
    )
    if got != (0, 12, 4, 2160572956399813066):
        print(f"FAIL WorldgenRandom(0) stream: {got!r}", file=sys.stderr)
        bad += 1
    if tn.biome_index([(CENTER[0]) >> 2, 0, (CENTER[1]) >> 2], SEED) != BIOME_INDEX:
        print("FAIL the pinned chunk centre is not pollinated_fields (2)", file=sys.stderr)
        bad += 1
    result = simulate()
    if result["feature_seed"] != FEATURE_SEED:
        print(
            f"FAIL feature seed {result['feature_seed']} != {FEATURE_SEED}",
            file=sys.stderr,
        )
        bad += 1
    if result["index"] != 0:
        print(f"FAIL web_wall step-5 index {result['index']} != 0", file=sys.stderr)
        bad += 1
    if tuple(result["ys"]) != DRAWS:
        print(f"FAIL height draws {result['ys']!r} != {DRAWS!r}", file=sys.stderr)
        bad += 1
    placed = [entry for entry in result["results"] if entry["placed"]]
    if len(placed) != 1:
        print(f"FAIL placed count {len(placed)} != 1", file=sys.stderr)
        bad += 1
    else:
        entry = placed[0]
        if (
            entry["y"] != PLACED_Y
            or entry["axis"] != "X"
            or entry["center"] != (*CENTER[:1], PLACED_Y, CENTER[1])
        ):
            print(f"FAIL placement {entry}", file=sys.stderr)
            bad += 1
        honey_cells = [pos for pos, _ in entry["honey"]]
        if honey_cells != [HONEY_CELL, HONEY_LOW_CELL, HONEY_MID_CELL]:
            print(f"FAIL honey cells {honey_cells}", file=sys.stderr)
            bad += 1
        for pos, state in entry["honey"]:
            if state != "honey_web:northsouth=true,eastwest=false,updown=false":
                print(f"FAIL honey state at {pos}: {state}", file=sys.stderr)
                bad += 1
        if tuple(entry["sticky"]) != STICKY_CELLS:
            print(f"FAIL sticky cells {entry['sticky']}", file=sys.stderr)
            bad += 1
    if result["pre_web"].get((*CENTER[:1], PLACED_Y, CENTER[1])) != "cave_air":
        print("FAIL the pre-web centre cell is not cave_air", file=sys.stderr)
        bad += 1
    if len(result["entries"]) != 202:
        print(f"FAIL step-4 pile columns {len(result['entries'])} != 202", file=sys.stderr)
        bad += 1
    final = result["state"]
    if final.get(HONEY_CELL) != "honey_web:northsouth=true,eastwest=false,updown=false":
        print(f"FAIL pinned honey cell {final.get(HONEY_CELL)!r}", file=sys.stderr)
        bad += 1
    if final.get(HONEY_LOW_CELL) != "honey_web:northsouth=true,eastwest=false,updown=false":
        print(f"FAIL pinned low honey cell {final.get(HONEY_LOW_CELL)!r}", file=sys.stderr)
        bad += 1
    if final.get(STICKY_CELL) != "sticky:up=true,north=false,east=false,south=false,west=false,down=false":
        print(f"FAIL pinned sticky cell {final.get(STICKY_CELL)!r}", file=sys.stderr)
        bad += 1
    if final.get(DIFF_CELL) != "solid" or result["pre_web"].get(DIFF_CELL) != "solid":
        print(f"FAIL differential cell {final.get(DIFF_CELL)!r}", file=sys.stderr)
        bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        "SELFTEST OK: Java HashSet<BlockPos> order matches the OpenJDK vector, "
        "the wrapped WorldgenRandom stream matches the jar oracle, "
        f"chunk {CHUNK} feature seed {FEATURE_SEED} draws {list(DRAWS)} and "
        f"places 3 honey_web[northsouth=true] cells and {len(STICKY_CELLS)} "
        "sticky_honey_residue cells at y 223 axis X, with the untouched solid "
        "differential cell"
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
        "WEB_WALL_X": str(ORIGIN[0]),
        "WEB_WALL_Z": str(ORIGIN[1]),
        "WEB_WALL_CENTER_X": str(CENTER[0]),
        "WEB_WALL_CENTER_Z": str(CENTER[1]),
        "WEB_WALL_CELL": " ".join(map(str, HONEY_CELL)),
        "WEB_WALL_LOW_CELL": " ".join(map(str, HONEY_LOW_CELL)),
        "WEB_WALL_STICKY_CELL": " ".join(map(str, STICKY_CELL)),
        "WEB_WALL_DIFF_CELL": " ".join(map(str, DIFF_CELL)),
        "WEB_WALL_BIOME": f"| biome {BIOME} ({BIOME_INDEX})",
        "POLLEN_FIELDS_READOUT": POLLEN_FIELDS_READOUT,
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    if final.get(HONEY_CELL) != "honey_web:northsouth=true,eastwest=false,updown=false":
        problems.append(f"pinned honey cell {HONEY_CELL} is {final.get(HONEY_CELL)!r}")
    if final.get(HONEY_LOW_CELL) != "honey_web:northsouth=true,eastwest=false,updown=false":
        problems.append(f"pinned low honey cell {HONEY_LOW_CELL} is {final.get(HONEY_LOW_CELL)!r}")
    if final.get(STICKY_CELL) != "sticky:up=true,north=false,east=false,south=false,west=false,down=false":
        problems.append(f"pinned sticky cell {STICKY_CELL} is {final.get(STICKY_CELL)!r}")
    if final.get(DIFF_CELL) != "solid":
        problems.append(f"differential cell {DIFF_CELL} is {final.get(DIFF_CELL)!r}")
    if tuple(result["ys"]) != DRAWS:
        problems.append(f"height draws {result['ys']!r} != {DRAWS!r}")
    if tn.biome_index([CENTER[0] >> 2, 0, CENTER[1] >> 2], SEED) != BIOME_INDEX:
        problems.append("the pinned chunk centre is not pollinated_fields (2)")
    for marker in (
        "web_wall_oracle.py",
        "--check-e2e",
        "BZ_WEB_WALL",
        "BZ_WEB_WALL_LOW",
        "BZ_WEB_WALL_AXIS",
        "BZ_WEB_WALL_AXIS_NEG",
        "BZ_WEB_WALL_STICKY",
        "BZ_WEB_WALL_STICKY_UP",
        "BZ_WEB_WALL_DIFF",
        "BZ_WEB_WALL_CONTROL",
        "BZ_WEB_WALL_SUMMARY",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK WEB_WALL_CELL = {' '.join(map(str, HONEY_CELL))} "
        "(honey_web[northsouth=true]); "
        f"WEB_WALL_LOW_CELL = {' '.join(map(str, HONEY_LOW_CELL))} "
        "(honey_web[northsouth=true], was pile_of_pollen[layers=3]); "
        f"WEB_WALL_STICKY_CELL = {' '.join(map(str, STICKY_CELL))} "
        "(sticky_honey_residue[up=true]); "
        f"WEB_WALL_DIFF_CELL = {' '.join(map(str, DIFF_CELL))} "
        "(untouched solid)"
    )
    print(
        f"E2E ORACLE CHECK OK: 3 honey_web[northsouth=true] cells and "
        f"{len(STICKY_CELLS)} sticky_honey_residue cells at chunk {CHUNK} "
        f"seed {SEED} (y 223, axis X) match the pinned e2e cells"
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
            f"feature seed {result['feature_seed']} step-5 index {result['index']}"
        )
        for entry in result["results"]:
            if entry["placed"]:
                print(
                    f"  y={entry['y']} placed axis {entry['axis']} center {entry['center']}: "
                    f"{len(entry['honey'])} honey_web, {len(entry['sticky'])} sticky"
                )
                for pos, state in entry["honey"]:
                    print(f"    honey {pos} {state}")
                for pos in entry["sticky"]:
                    print(f"    sticky {pos} {result['state'][pos]}")
            else:
                print(f"  y={entry['y']} not placed ({entry['reason']})")
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.error("--selftest, --plan SEED CX CZ or --check-e2e PATH is required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
