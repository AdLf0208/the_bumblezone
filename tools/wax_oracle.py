#!/usr/bin/env python3
"""Independent oracle for the thinned boundary wax rows of
`the_bumblezone:beehive_beeswax_boundaries` during chunk-generation decoration.

Slice 0.1.19: the carried feature runs in worldgen (0.1.18). Its four thinned
rows -- y 5/6 on the floor and y 250/251 on the ceiling -- draw `nextFloat()`
per 16x16 cell and write the cell only when the row's threshold is below the
draw (`wax_layer_threshold(diff)` = (diff-4)/3: 1/3 at diff 5, 2/3 at diff 6).
This tool re-derives, in plain Python, the exact draws the game hands the
feature during decoration of one chunk, so the in-game leg has an oracle that
is independent of the Rust code under test.

The draw stream is the pin's (`ports/_shared/sdk/ee172b7/api-source/crates/
horizon-core/src/random.rs` and `random/worldgen.rs`):
  * `XoroshiroRandom` = Xoroshiro128++ with the Stafford-13 seed mix;
  * `WorldgenRandom<XoroshiroRandom>` is the wrapped bit adapter
    (`next_bits` -> `worldgen_bits` -> `(next_long() as u64) >> (64 - count)`);
  * the game seeds a placed feature with
    `set_decoration_seed(world_seed, chunk_x*16, chunk_z*16)` and then
    `set_feature_seed(feature_seed, index, step)`; the game sorts the carried
    step-0 features across the biome source's sorted biomes (reversed
    post-order); this tool replays the pin's `build_features_per_step` over
    the authored biome JSONs (since 0.1.24 the order is pollinated_caves (0),
    wax_and_stone_surface_bands (1), beehive_beeswax_boundaries (2),
    carvable_wax_roads (3), glistering_honey_crystal_ceiling_bands (4));
    beehive's step is 0;
  * the feature draws in its own order: the ceiling run top-down
    (255, 254, 253, 252, 251, 250), then the floor run bottom-up (0..6); the
    rows with diff <= 4 are always filled and draw nothing; the thinned rows
    draw one `nextFloat()` per cell, x outer then z inner, and write when
    `threshold < draw`.

Usage:
  tools/wax_oracle.py --selftest
      Replay the pin's own XoroshiroRandom next_gaussian bit vectors
      (horizon-core/src/random.rs tests) to prove the stream matches.
  tools/wax_oracle.py --plan <seed> <chunk_x> <chunk_z>
      Print the per-row written-cell counts and the z=8 / x=8 masks.
  tools/wax_oracle.py --plan <seed> <chunk_x> <chunk_z> --row-mask <y> <fixed> <axis>
      Print the 16-character mask ('1' = wax) for one row along one line:
      axis z -> cells (x=0..15, z=fixed); axis x -> cells (x=fixed, z=0..15).
  tools/wax_oracle.py --check-e2e E2E_SH
      Verify the twenty-four masks hard-coded in tools/e2e.sh for the three
      decorated hive_pillar chunks: (216,264) [THIN_*], (232,232) [CHUNK2_*]
      and (248,216) [CHUNK3_*, a mixed 3x3 biome neighbourhood].
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MASK64 = (1 << 64) - 1
GOLDEN_RATIO = 0x9E37_79B9_7F4A_7C15
SILVER_RATIO = 0x6A09_E667_F3BC_C909


def _s64(value: int) -> int:
    value &= MASK64
    return value - (1 << 64) if value >= (1 << 63) else value


def _s32(value: int) -> int:
    value &= 0xFFFF_FFFF
    return value - (1 << 32) if value >= (1 << 31) else value


def mix_stafford13(value: int) -> int:
    value &= MASK64
    value = ((value ^ (value >> 30)) * 0xBF58_476D_1CE4_E5B9) & MASK64
    value = ((value ^ (value >> 27)) * 0x94D0_49BB_1331_11EB) & MASK64
    return (value ^ (value >> 31)) & MASK64


def rotl(value: int, k: int) -> int:
    value &= MASK64
    return ((value << k) | (value >> (64 - k))) & MASK64


class XoroshiroRandom:
    """horizon-core/src/random.rs `XoroshiroRandom` (Xoroshiro128++)."""

    def __init__(self, seed: int) -> None:
        lo = (seed & MASK64) ^ SILVER_RATIO
        self.lo = mix_stafford13(lo)
        self.hi = mix_stafford13((lo + GOLDEN_RATIO) & MASK64)
        if (self.lo | self.hi) == 0:
            self.lo, self.hi = GOLDEN_RATIO, SILVER_RATIO
        self.gaussian: float | None = None

    def set_seed(self, seed: int) -> None:
        self.__init__(seed)

    def next_long(self) -> int:
        lo = self.lo
        hi = self.hi ^ lo
        result = (rotl((lo + self.hi) & MASK64, 17) + lo) & MASK64
        self.lo = rotl(lo, 49) ^ hi ^ ((hi << 21) & MASK64)
        self.hi = rotl(hi, 28)
        return _s64(result)

    def next_int(self) -> int:
        return _s32(self.next_long())

    def next_int_bound(self, bound: int) -> int:
        """`XoroshiroRandom::next_int_bound` (plain source, not the adapter)."""
        if bound <= 0:
            raise ValueError("bound must be positive")
        bound_u = bound & 0xFFFF_FFFF
        threshold = ((-bound_u) & 0xFFFF_FFFF) % bound_u
        while True:
            product = (self.next_int() & 0xFFFF_FFFF) * bound_u
            if (product & 0xFFFF_FFFF) >= threshold:
                return (product >> 32) & 0xFFFF_FFFF

    def next_double(self) -> float:
        return ((self.next_long() & MASK64) >> 11) * (1.0 / 9_007_199_254_740_992.0)

    def next_float(self) -> float:
        return ((self.next_long() & MASK64) >> 40) * (1.0 / 16_777_216.0)

    def next_gaussian(self) -> float:
        # marsaglia_polar with a cached second value.
        if self.gaussian is not None:
            value = self.gaussian
            self.gaussian = None
            return value
        while True:
            x = 2.0 * self.next_double() - 1.0
            y = 2.0 * self.next_double() - 1.0
            radius = x * x + y * y
            if radius >= 1.0 or radius == 0.0:
                continue
            multiplier = math.sqrt((-2.0 * math.log(radius)) / radius)
            self.gaussian = y * multiplier
            return x * multiplier

    def fork(self) -> "XoroshiroRandom":
        out = XoroshiroRandom.__new__(XoroshiroRandom)
        out.lo = self.next_long() & MASK64
        out.hi = self.next_long() & MASK64
        if (out.lo | out.hi) == 0:
            out.lo, out.hi = GOLDEN_RATIO, SILVER_RATIO
        out.gaussian = None
        return out


class WorldgenRandom:
    """horizon-core/src/random/worldgen.rs `WorldgenRandom<XoroshiroRandom>`,
    the wrapped adapter the decoration stream uses."""

    def __init__(self) -> None:
        self.source = XoroshiroRandom(0)
        self.count = 0

    def set_seed(self, seed: int) -> None:
        self.source.set_seed(seed)

    def next_bits(self, bits: int) -> int:
        """`WorldgenRandom::next_bits` -> `worldgen_bits` -> `as i32`."""
        self.count += 1
        value = (self.source.next_long() & MASK64) >> (64 - bits)
        # The Rust cast is `as i32` on the shifted u64: a 32-bit draw with its
        # top bit set is a negative i32 (the wrapped adapter sign-extends it
        # in `next_long`, which is what makes the stream differ from plain).
        if value & (1 << 31):
            value -= 1 << 32
        return value

    def next_int(self) -> int:
        return self.next_bits(32)

    def next_long(self) -> int:
        # `let high = (next_bits(32) as i64) << 32; high.wrapping_add(next_bits(32) as i64)`
        high = _s64(self.next_bits(32) << 32)
        return _s64(high + self.next_bits(32))

    def next_int_bound(self, bound: int) -> int:
        if bound <= 0:
            raise ValueError("bound must be positive")
        if bound & (bound - 1) == 0:
            return _s64(bound * self.next_bits(31)) >> 31
        while True:
            bits = self.next_bits(31)
            value = bits % bound
            if _s64(_s64(bits - value) + (bound - 1)) >= 0:
                return value

    def next_float(self) -> float:
        return self.next_bits(24) * (1.0 / 16_777_216.0)

    def set_decoration_seed(self, seed: int, x: int, z: int) -> int:
        self.set_seed(seed)
        a = self.next_long() | 1
        b = self.next_long() | 1
        mixed = _s64(_s64(_s64(x * a) + _s64(z * b)) ^ _s64(seed))
        self.set_seed(mixed)
        return mixed

    def set_feature_seed(self, seed: int, index: int, step: int) -> None:
        self.set_seed(_s64(seed + index + step * 10000))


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


def feature_index(placed: str, step: int) -> int:
    """The step-local index `set_feature_seed` mixes into the feature seed."""
    order = feature_step_order().get(step, [])
    return order.index(f"the_bumblezone:{placed}")


def wax_boundary_layers(min_y: int, max_y: int) -> list[tuple[int, int]]:
    rows = [(y, max_y + 1 - y) for y in range(max_y - 5, max_y + 1)][::-1]
    rows += [(y, y - min_y) for y in range(min_y, min_y + 7)]
    return rows


def wax_layer_threshold(diff: int) -> float | None:
    return None if diff <= 4 else (diff - 4) / 3.0


def decoration_rows(seed: int, chunk_x: int, chunk_z: int) -> list[dict]:
    """The oracle for one decorated chunk: for each of the 13 boundary rows,
    the 16x16 cells the seeded draw writes wax into."""
    rng = WorldgenRandom()
    feature_seed = rng.set_decoration_seed(seed, chunk_x * 16, chunk_z * 16)
    rng.set_feature_seed(
        feature_seed, feature_index("beehive_beeswax_boundaries", 0), 0
    )
    out = []
    for y, diff in wax_boundary_layers(0, 255):
        threshold = wax_layer_threshold(diff)
        cells = [[False] * 16 for _ in range(16)]
        for x in range(16):
            for z in range(16):
                if threshold is None:
                    cells[x][z] = True
                else:
                    cells[x][z] = threshold < rng.next_float()
        out.append({"y": y, "diff": diff, "threshold": threshold, "cells": cells})
    return out


def row_mask(row: dict, fixed: int, axis: str) -> str:
    cells = row["cells"]
    if axis == "z":
        return "".join("1" if cells[x][fixed] else "0" for x in range(16))
    return "".join("1" if cells[fixed][z] else "0" for z in range(16))


def selftest() -> int:
    """Replay the pin's own XoroshiroRandom next_gaussian bit vectors
    (horizon-core/src/random.rs `next_gaussian_matches_vanilla_java_bits`)."""
    cases = [
        (
            0,
            [0xBFDF_10E8_21B3_B757, 0x3FDB_C687_8972_70BA, 0xBFD5_034D_41EE_3932, 0xBFE0_2B01_6F6C_D997],
            [0xBFF0_BEC1_7B36_DDB4, 0x3FD2_77E2_C2B9_8435, 0xBFD8_3133_8003_ED50],
        ),
        (
            42,
            [0x3FF7_7D68_4B37_57F5, 0xBFE3_8681_9688_B030, 0x3FE3_2692_7277_ED25, 0xBFF8_B209_1C41_D9CE],
            [0x3FF3_EA1C_8D00_1A96, 0x3FF0_0497_EED6_D3C6, 0xC007_114A_38FE_6514],
        ),
        (
            -1,
            [0x3FA4_CE48_9927_0884, 0x3FE3_DDCA_BEF9_4609, 0x3FD4_40A2_9F6F_5899, 0x3FE9_0E23_F3CE_43A6],
            [0x4007_3879_A949_AE03, 0x3FF3_4618_A8E4_3866, 0xBFE7_970B_8CCD_8C43],
        ),
    ]
    for seed, expected, expected_fork in cases:
        rng = XoroshiroRandom(seed)
        got = [struct.unpack(">Q", struct.pack(">d", rng.next_gaussian()))[0] for _ in range(4)]
        if got != expected:
            print(f"SELFTEST FAIL XoroshiroRandom({seed}) gaussian: {got!r} != {expected!r}")
            return 1
        fork = rng.fork()
        got_fork = [struct.unpack(">Q", struct.pack(">d", fork.next_gaussian()))[0] for _ in range(3)]
        if got_fork != expected_fork:
            print(f"SELFTEST FAIL XoroshiroRandom({seed}).fork(): {got_fork!r} != {expected_fork!r}")
            return 1
    # The wrapped WorldgenRandom adapter against the pinned jar's own oracle
    # (horizon-core/src/random/worldgen/oracle_tests.rs `the_xoroshiro_root_matches_the_jar`):
    # Java new WorldgenRandom(new XoroshiroRandomSource(0)): nextInt(1)=0,
    # nextInt(16)=12,4, nextLong=2160572956399813066; setDecorationSeed(0,16,-32)
    # = -7422581477381670832, setFeatureSeed(.., 3, 2): nextInt(16)=4,9.
    plain = XoroshiroRandom(0)
    plain_bounds = (plain.next_int_bound(1), plain.next_int_bound(16), plain.next_int_bound(16))
    plain_next = plain.next_long()
    if plain_bounds != (0, 2, 2) or plain_next != 2160572957309072155:
        print(f"SELFTEST FAIL plain XoroshiroRandom(0): bounds {plain_bounds!r}, next_long {plain_next}")
        return 1
    wrapped = WorldgenRandom()
    wrapped.set_seed(0)
    got = (wrapped.next_int_bound(1), wrapped.next_int_bound(16), wrapped.next_int_bound(16), wrapped.next_long())
    if got != (0, 12, 4, 2160572956399813066):
        print(f"SELFTEST FAIL wrapped XoroshiroRandom(0) stream: {got!r}")
        return 1
    wrapped = WorldgenRandom()
    seed = wrapped.set_decoration_seed(0, 16, -32)
    if seed != -7422581477381670832:
        print(f"SELFTEST FAIL setDecorationSeed(0, 16, -32) = {seed}")
        return 1
    wrapped.set_feature_seed(seed, 3, 2)
    got = (wrapped.next_int_bound(16), wrapped.next_int_bound(16))
    if got != (4, 9):
        print(f"SELFTEST FAIL setFeatureSeed(.., 3, 2) draws: {got!r}")
        return 1
    print("SELFTEST OK: XoroshiroRandom matches the pin's next_gaussian bit vectors (3 seeds, fork too);")
    print("             wrapped WorldgenRandom matches the jar's decoration/feature-seed oracle")
    return 0


E2E_CHUNKS = (("THIN", 216, 264), ("CHUNK2", 232, 232), ("CHUNK3", 248, 216))


def e2e_row_masks(seed: int, chunk_x: int, chunk_z: int) -> dict[str, str]:
    """The eight asserted masks for one chunk: four rows on each axis at fixed 8."""
    rows = {row["y"]: row for row in decoration_rows(seed, chunk_x, chunk_z)}
    return {
        f"{axis}8_{y}": row_mask(rows[y], 8, axis.lower())
        for axis in ("Z", "X")
        for y in (5, 6, 250, 251)
    }


def check_e2e(e2e_path: str, seed: int) -> int:
    """Verify the THIN_*, CHUNK2_* and CHUNK3_* masks hard-coded in tools/e2e.sh."""
    text = open(e2e_path, encoding="utf-8").read()
    bad = 0
    for prefix, chunk_x, chunk_z in E2E_CHUNKS:
        for suffix, mask in e2e_row_masks(seed, chunk_x, chunk_z).items():
            name = f"{prefix}_{suffix}"
            marker = f'{name}="'
            if marker not in text:
                print(f"MISSING {name} in {e2e_path}")
                bad += 1
                continue
            found = text.split(marker, 1)[1].split('"', 1)[0]
            if found != mask:
                print(f"MISMATCH {name}: e2e.sh has {found}, the oracle says {mask}")
                bad += 1
            else:
                print(f"OK {name} = {mask}")
    if bad:
        return 1
    chunks = ", ".join(f"({cx},{cz})" for _, cx, cz in E2E_CHUNKS)
    print(f"E2E ORACLE CHECK OK: {8 * len(E2E_CHUNKS)} masks match chunks {chunks} at seed {seed}")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--check-e2e", metavar="E2E_SH")
    parser.add_argument("--plan", nargs=3, metavar=("SEED", "CHUNK_X", "CHUNK_Z"))
    parser.add_argument("--row-mask", nargs=3, metavar=("Y", "FIXED", "AXIS"))
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.check_e2e:
        return check_e2e(args.check_e2e, 20261105)
    if not args.plan:
        parser.print_help()
        return 2
    seed, chunk_x, chunk_z = int(args.plan[0]), int(args.plan[1]), int(args.plan[2])
    rows = decoration_rows(seed, chunk_x, chunk_z)
    print(f"seed {seed} chunk ({chunk_x},{chunk_z}) origin ({chunk_x * 16},{chunk_z * 16})")
    if args.row_mask:
        y, fixed, axis = int(args.row_mask[0]), int(args.row_mask[1]), args.row_mask[2]
        row = next(r for r in rows if r["y"] == y)
        print(f"row {y} diff {row['diff']} threshold {row['threshold']} axis {axis} fixed {fixed}: {row_mask(row, fixed, axis)}")
        return 0
    for row in rows:
        total = sum(1 for x in range(16) for z in range(16) if row["cells"][x][z])
        print(
            f"y {row['y']:3d} diff {row['diff']} threshold {row['threshold']} written {total:3d}/256"
            f" z=8 mask {row_mask(row, 8, 'z')} x=8 mask {row_mask(row, 8, 'x')}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
