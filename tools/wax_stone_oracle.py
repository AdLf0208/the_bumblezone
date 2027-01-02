#!/usr/bin/env python3
"""Independent oracle for the carried `wax_and_stone_surface_bands` feature type.

The jar's `the_bumblezone:wax_and_stone_surface_bands` feature (configured
feature `{"biome": "the_bumblezone:howling_constructs"}`, placed feature with an
empty placement list, installed in `howling_constructs` step 0) runs once per
decorated chunk at the chunk origin. For each of the 16x16 columns, in
x-outer/z-inner order, it:

  1. checks the chunk section's stored noise biome at (x, 60, z) is the
     configured biome (`UnsafeBulkSectionAccess.getBiome`: the section palette
     at quart `[x >> 2, 15, z >> 2]`, no zoom);
  2. scans y from 60 down to 20 for a block that `canOcclude()` with a
     previous (above) block whose collision shape is empty (the floor surface);
  3. draws `OpenSimplex2F(seed).noise3_Classic(x * 0.01, z * 0.01, 0)` and
     classifies `noise1^2` into the two wax bands (`< 0.008f` grate,
     `< 0.023f` bricks, `> 0.3f` and `< 0.4f` bricks, `< 0.6f` grate,
     `< 0.7f` bricks); if none matched it draws
     `noise3_Classic(x * -0.011, z * -0.011, 0)` and classifies `noise2^2`
     into the sugar bands (`< 0.01f` sugar_infused_cobblestone, `< 0.04f`
     sugar_infused_stone, `> 0.3f` and `< 0.4f` stone, `< 0.6f` cobblestone,
     `< 0.7f` stone);
  4. on a match draws `random.nextInt(3) + 4` (the feature's placed-feature
     random, seeded with the step-0 index `tools/wax_oracle.py`
     `feature_index` derives from the authored biomes: 1 since 0.1.24's
     pollinated_caves is index 0) and fills that many
     occluding blocks downward from the surface with the chosen state,
     writing with `setBlockState(..., false)` (no updates).

This tool re-derives the placements in plain Python from the carried value
contracts (`tools/terrain_contract.json`, `tools/surface_contract.json`) and
`tools/terrain_noise.py`'s terrain/biome/surface samplers - no Rust and no
packaged byte. It is the independent expected value for the e2e's pinned cells
and the Rust unit tests' noise vectors:

    python3 tools/wax_stone_oracle.py --selftest
    python3 tools/wax_stone_oracle.py --plan 20261105 -64 -20
    python3 tools/wax_stone_oracle.py --check-e2e tools/e2e.sh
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

SEED = 20261105
CHUNK = (-64, -20)
ORIGIN = (-1024, -320)
CENTER = (-1016, -312)
GRATE_CELL = (-1012, 33, -312)
GRATE_BOTTOM_CELL = (-1012, 29, -312)
GRATE_STOP_CELL = (-1012, 28, -312)
BRICKS_CELL = (-1018, 33, -309)
STONE_CELL = (-1024, 38, -320)
COBBLE_CELL = (-1010, 32, -320)
NONE_CELL = (-1024, 37, -319)
MIDDLE_CELL = (-1016, 100, -312)
BIOME = "the_bumblezone:howling_constructs"
BIOME_INDEX = 7
HOWLING_READOUT = (
    "the_bumblezone:howling_constructs features: 27 entries in steps 0,3,4,5,6,7,8; "
    "carvers 0; 27 placed ids -> 14 types (7 carried); "
    "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
    "carried the_bumblezone:wax_and_stone_surface_bands (step 0); "
    "carried the_bumblezone:web_wall (step 5); "
    "carried the_bumblezone:honey_crystals_rare (step 6); "
    "carried the_bumblezone:sticky_honey_residue_feature (step 6); "
    "carried the_bumblezone:sticky_honey_residue_common_ceiling (step 6); "
    "carried the_bumblezone:sticky_honey_residue_common_floor (step 6)"
)

# Java float literals widened to double (the jar compares the double
# `noise * noise` against these float constants).
def _f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


WAX_GRATE_LIMIT = _f32(0.008)
WAX_BRICKS_LIMIT = _f32(0.023)
SUGAR_COBBLE_LIMIT = _f32(0.01)
SUGAR_STONE_LIMIT = _f32(0.04)
BAND_LOW = _f32(0.3)
BAND_1 = _f32(0.4)
BAND_2 = _f32(0.6)
BAND_3 = _f32(0.7)

PSIZE = 2048
PMASK = 2047
N3 = 0.030485933181293584

# K.jpg's OpenSimplex2F 48 3D gradients, divided by N3 exactly as the
# reference class initializer does.
OS2F_GRAD3 = [
    (-72.97611190577304, -72.97611190577304, -32.80201376986577),
    (-72.97611190577304, -72.97611190577304, 32.80201376986577),
    (-101.23575520696082, -38.448924468736266, 0.0),
    (-38.448924468736266, -101.23575520696082, 0.0),
    (-72.97611190577304, -32.80201376986577, -72.97611190577304),
    (-72.97611190577304, 32.80201376986577, -72.97611190577304),
    (-38.448924468736266, 0.0, -101.23575520696082),
    (-101.23575520696082, 0.0, -38.448924468736266),
    (-72.97611190577304, -32.80201376986577, 72.97611190577304),
    (-72.97611190577304, 32.80201376986577, 72.97611190577304),
    (-101.23575520696082, 0.0, 38.448924468736266),
    (-38.448924468736266, 0.0, 101.23575520696082),
    (-72.97611190577304, 72.97611190577304, -32.80201376986577),
    (-72.97611190577304, 72.97611190577304, 32.80201376986577),
    (-38.448924468736266, 101.23575520696082, 0.0),
    (-101.23575520696082, 38.448924468736266, 0.0),
    (-32.80201376986577, -72.97611190577304, -72.97611190577304),
    (32.80201376986577, -72.97611190577304, -72.97611190577304),
    (0.0, -101.23575520696082, -38.448924468736266),
    (0.0, -38.448924468736266, -101.23575520696082),
    (-32.80201376986577, -72.97611190577304, 72.97611190577304),
    (32.80201376986577, -72.97611190577304, 72.97611190577304),
    (0.0, -38.448924468736266, 101.23575520696082),
    (0.0, -101.23575520696082, 38.448924468736266),
    (-32.80201376986577, 72.97611190577304, -72.97611190577304),
    (32.80201376986577, 72.97611190577304, -72.97611190577304),
    (0.0, 38.448924468736266, -101.23575520696082),
    (0.0, 101.23575520696082, -38.448924468736266),
    (-32.80201376986577, 72.97611190577304, 72.97611190577304),
    (32.80201376986577, 72.97611190577304, 72.97611190577304),
    (0.0, 101.23575520696082, 38.448924468736266),
    (0.0, 38.448924468736266, 101.23575520696082),
    (72.97611190577304, -72.97611190577304, -32.80201376986577),
    (72.97611190577304, -72.97611190577304, 32.80201376986577),
    (38.448924468736266, -101.23575520696082, 0.0),
    (101.23575520696082, -38.448924468736266, 0.0),
    (72.97611190577304, -32.80201376986577, -72.97611190577304),
    (72.97611190577304, 32.80201376986577, -72.97611190577304),
    (101.23575520696082, 0.0, -38.448924468736266),
    (38.448924468736266, 0.0, -101.23575520696082),
    (72.97611190577304, -32.80201376986577, 72.97611190577304),
    (72.97611190577304, 32.80201376986577, 72.97611190577304),
    (38.448924468736266, 0.0, 101.23575520696082),
    (101.23575520696082, 0.0, 38.448924468736266),
    (72.97611190577304, 72.97611190577304, -32.80201376986577),
    (72.97611190577304, 72.97611190577304, 32.80201376986577),
    (101.23575520696082, 38.448924468736266, 0.0),
    (38.448924468736266, 101.23575520696082, 0.0),
]

class _LatticePoint3D:
    __slots__ = ("dxr", "dyr", "dzr", "xrv", "yrv", "zrv", "next_on_failure", "next_on_success")

    def __init__(self, xrv: int, yrv: int, zrv: int, lattice: int) -> None:
        self.dxr = -xrv + lattice * 0.5
        self.dyr = -yrv + lattice * 0.5
        self.dzr = -zrv + lattice * 0.5
        self.xrv = xrv + lattice * 1024
        self.yrv = yrv + lattice * 1024
        self.zrv = zrv + lattice * 1024
        self.next_on_failure = None
        self.next_on_success = None


def _lookup_3d() -> list:
    table = [None] * 8
    for i in range(8):
        i1 = i & 1
        j1 = (i >> 1) & 1
        k1 = (i >> 2) & 1
        i2 = i1 ^ 1
        j2 = j1 ^ 1
        k2 = k1 ^ 1
        c0 = _LatticePoint3D(i1, j1, k1, 0)
        c1 = _LatticePoint3D(i1 + i2, j1 + j2, k1 + k2, 1)
        c2 = _LatticePoint3D(i1 ^ 1, j1, k1, 0)
        c3 = _LatticePoint3D(i1, j1 ^ 1, k1, 0)
        c4 = _LatticePoint3D(i1, j1, k1 ^ 1, 0)
        c5 = _LatticePoint3D(i1 + (i2 ^ 1), j1 + j2, k1 + k2, 1)
        c6 = _LatticePoint3D(i1 + i2, j1 + (j2 ^ 1), k1 + k2, 1)
        c7 = _LatticePoint3D(i1 + i2, j1 + j2, k1 + (k2 ^ 1), 1)
        c0.next_on_failure = c0.next_on_success = c1
        c1.next_on_failure = c1.next_on_success = c2
        c2.next_on_failure = c3
        c2.next_on_success = c6
        c3.next_on_failure = c4
        c3.next_on_success = c5
        c4.next_on_failure = c4.next_on_success = c5
        c5.next_on_failure = c6
        c5.next_on_success = None
        c6.next_on_failure = c7
        c6.next_on_success = None
        c7.next_on_failure = c7.next_on_success = None
        table[i] = c0
    return table


LOOKUP_3D = _lookup_3d()


def _s64(value: int) -> int:
    value &= (1 << 64) - 1
    return value - (1 << 64) if value >= (1 << 63) else value


def _fast_floor(x: float) -> int:
    xi = int(x)
    return xi - 1 if x < xi else xi


class OpenSimplex2F:
    """K.jpg's OpenSimplex2F instance: `new OpenSimplex2F(seed)` + `noise3_Classic`."""

    def __init__(self, seed: int) -> None:
        self.perm = [0] * PSIZE
        self.perm_grad3 = [None] * PSIZE
        source = list(range(PSIZE))
        seed = _s64(seed)
        for i in range(PSIZE - 1, -1, -1):
            seed = _s64(seed * 6364136223846793005 + 1442695040888963407)
            r = _s64(seed + 31) % (i + 1)
            if r < 0:
                r += i + 1
            self.perm[i] = source[r]
            self.perm_grad3[i] = OS2F_GRAD3[self.perm[i] % 48]
            source[r] = source[i]

    def noise3_classic(self, x: float, y: float, z: float) -> float:
        r = (2.0 / 3.0) * (x + y + z)
        xr = r - x
        yr = r - y
        zr = r - z
        perm = self.perm
        perm_grad3 = self.perm_grad3
        xrb = _fast_floor(xr)
        yrb = _fast_floor(yr)
        zrb = _fast_floor(zr)
        xri = xr - xrb
        yri = yr - yrb
        zri = zr - zrb
        xht = int(xri + 0.5)
        yht = int(yri + 0.5)
        zht = int(zri + 0.5)
        index = xht | (yht << 1) | (zht << 2)
        value = 0.0
        c = LOOKUP_3D[index]
        while c is not None:
            dxr = xri + c.dxr
            dyr = yri + c.dyr
            dzr = zri + c.dzr
            attn = 0.5 - dxr * dxr - dyr * dyr - dzr * dzr
            if attn < 0:
                c = c.next_on_failure
            else:
                pxm = (xrb + c.xrv) & PMASK
                pym = (yrb + c.yrv) & PMASK
                pzm = (zrb + c.zrv) & PMASK
                grad = perm_grad3[perm[perm[pxm] ^ pym] ^ pzm]
                extrapolation = grad[0] * dxr + grad[1] * dyr + grad[2] * dzr
                attn *= attn
                value += attn * attn * extrapolation
                c = c.next_on_success
        return value


def _bits(value: float) -> int:
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def classify(noise1: float, noise2: float) -> str | None:
    """The jar's two-stage band rule for one column's two noise draws."""
    final1 = noise1 * noise1
    if final1 < WAX_GRATE_LIMIT:
        return "grate"
    if final1 < WAX_BRICKS_LIMIT:
        return "bricks"
    if final1 > BAND_LOW:
        if final1 < BAND_1:
            return "bricks"
        if final1 < BAND_2:
            return "grate"
        if final1 < BAND_3:
            return "bricks"
    final2 = noise2 * noise2
    if final2 < SUGAR_COBBLE_LIMIT:
        return "cobble"
    if final2 < SUGAR_STONE_LIMIT:
        return "stone"
    if final2 > BAND_LOW:
        if final2 < BAND_1:
            return "stone"
        if final2 < BAND_2:
            return "cobble"
        if final2 < BAND_3:
            return "stone"
    return None


# ----- terrain / surface sampling (the carried contracts) -----

_CONTRACT = json.loads((ROOT / "tools/terrain_contract.json").read_text())
_SURFACE_CONTRACT = json.loads((ROOT / "tools/surface_contract.json").read_text())
_FLOOR_NOISE = tn.NormalNoise(_CONTRACT["deferred"]["the_bumblezone:floor noise"], SEED)
_CEILING_NOISE = tn.NormalNoise(_CONTRACT["deferred"]["the_bumblezone:ceiling noise"], SEED)
_BIOME_FN = tn.BiomeFunction(_CONTRACT["biome_function"])
_SURFACE = tn.SurfaceSystem(SEED, _SURFACE_CONTRACT)
_CLAMP = _CONTRACT["final_density_clamp"]
_NOISE = OpenSimplex2F(SEED)
_FLOOR_CACHE: dict[tuple[int, int], int] = {}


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


def floor_top(x: int, z: int) -> int:
    key = (x, z)
    if key in _FLOOR_CACHE:
        return _FLOOR_CACHE[key]
    biome = _BIOME_FN.sample(x, z, SEED)
    top = -1
    for y in range(0, 256):
        if _density(x, y, z, biome) > 0.0:
            top = y
        elif top >= 0:
            break
    _FLOOR_CACHE[key] = top
    return top


def top_material(x: int, z: int, top: int) -> str:
    return _SURFACE.material(_SURFACE.rule, _SURFACE.context(x, top, z))


def stored_biome_at_quart(quart: list[int]) -> str:
    return tn.BIOMES[tn.biome_index(quart, SEED)]


def plan(cx: int, cz: int) -> list[dict]:
    """Every column the feature touches (plus the none-band columns it skips),
    with the depth drawn for each touched column in the jar's order."""
    rng = wo.WorldgenRandom()
    feature_seed = rng.set_decoration_seed(SEED, cx * 16, cz * 16)
    rng.set_feature_seed(
        feature_seed, wo.feature_index("wax_and_stone_surface_bands", 0), 0
    )
    ox, oz = cx * 16, cz * 16
    entries = []
    for x in range(16):
        for z in range(16):
            bx, bz = ox + x, oz + z
            if stored_biome_at_quart([bx >> 2, 60 >> 2, bz >> 2]) != BIOME:
                continue
            top = floor_top(bx, bz)
            # The scan starts at y 60 with no previous block and runs down to
            # y 20; a floor top above 59 or below 20 finds no surface.
            if top < 20 or top > 59:
                continue
            material = top_material(bx, bz, top)
            noise1 = _NOISE.noise3_classic(bx * 0.01, bz * 0.01, 0.0)
            noise2 = _NOISE.noise3_classic(bx * -0.011, bz * -0.011, 0.0)
            kind = classify(noise1, noise2)
            entry = {
                "x": x,
                "z": z,
                "bx": bx,
                "bz": bz,
                "top": top,
                "kind": kind,
                "material": material,
                "noise1": noise1,
                "noise1_bits": _bits(noise1),
                "noise2": noise2,
                "noise2_bits": _bits(noise2),
            }
            if kind is not None:
                depth = rng.next_int_bound(3) + 4
                entry["depth"] = depth
                entry["cells"] = [(bx, top - i, bz) for i in range(depth)]
            entries.append(entry)
    return entries


def selftest() -> int:
    bad = 0
    # OpenSimplex2F reference vectors: the jar's own class run on the JVM
    # (double bit patterns, big-endian hex).
    vectors = [
        (20261105, -2.39, 0.10, 0.0, 0x3FCF4C7933A00F89),
        (20261105, -2.56, -2.28, 0.0, 0xBFDC41EB6AAD6111),
        (20261105, -0.7, 1.3, 0.0, 0xBFD6AA5945E9ACFA),
        (0, 0.3, -0.7, 1.1, 0x3FC556FD06035578),
        (1, 0.3, -0.7, 1.1, 0xBFDC2421A5062119),
        (-1, 0.3, -0.7, 1.1, 0xBFD35C939A9EB5CB),
        (1234567890123, 0.3, -0.7, 1.1, 0xBFB464BB30C534A9),
    ]
    for seed, x, y, z, want in vectors:
        got = _bits(OpenSimplex2F(seed).noise3_classic(x, y, z))
        if got != want:
            print(f"FAIL OpenSimplex2F({seed}).noise3_Classic({x},{y},{z}): {got:016x} != {want:016x}", file=sys.stderr)
            bad += 1
    cell_vectors = [
        ((-1012, -312), 0x3FA609862C922388, 0xBFDB1FF84037AB61),
        ((-1018, -309), 0x3FC2EE183E849439, 0xBFE0BE17C1192E56),
        ((-1024, -320), 0x3FDE8854C5AA3456, 0xBFC69F80FA80AB24),
        ((-1010, -320), 0x3FCB1602778367FE, 0xBFB7F8E7C5D8AC3C),
        ((-1024, -319), 0x3FDDADC3FBC37268, 0xBFCA49A1B54B0399),
    ]
    for (bx, bz), want1, want2 in cell_vectors:
        got1 = _bits(_NOISE.noise3_classic(bx * 0.01, bz * 0.01, 0.0))
        got2 = _bits(_NOISE.noise3_classic(bx * -0.011, bz * -0.011, 0.0))
        if (got1, got2) != (want1, want2):
            print(f"FAIL cell noise ({bx},{bz}): {got1:016x}/{got2:016x} != {want1:016x}/{want2:016x}", file=sys.stderr)
            bad += 1
    cases = [
        ((0.0, 0.0), "grate"),
        ((0.08, 0.0), "grate"),
        ((0.09, 0.0), "bricks"),
        ((0.15, 0.0), "bricks"),
        ((0.152, 0.25), None),
        ((0.56, 0.0), "bricks"),
        ((0.65, 0.0), "grate"),
        ((0.8, 0.0), "bricks"),
        ((0.85, 0.25), None),
        ((0.3, 0.05), "cobble"),
        ((0.3, 0.15), "stone"),
        ((0.3, 0.25), None),
        ((0.3, 0.56), "stone"),
        ((0.3, 0.65), "cobble"),
        ((0.3, 0.8), "stone"),
        ((0.3, 0.85), None),
    ]
    for (n1, n2), want in cases:
        got = classify(n1, n2)
        if got != want:
            print(f"FAIL classify({n1},{n2}): {got!r} != {want!r}", file=sys.stderr)
            bad += 1
    entries = plan(*CHUNK)
    by_cell = {(e["bx"], e["top"], e["bz"]): e for e in entries}
    want_cells = [
        (GRATE_CELL, "grate", 5, "minecraft:dirt"),
        (BRICKS_CELL, "bricks", 4, "the_bumblezone:beehive_beeswax"),
        (STONE_CELL, "stone", 4, "the_bumblezone:filled_porous_honeycomb_block"),
        (COBBLE_CELL, "cobble", 5, "the_bumblezone:filled_porous_honeycomb_block"),
    ]
    for cell, kind, depth, material in want_cells:
        entry = by_cell.get(cell)
        if entry is None or entry["kind"] != kind or entry.get("depth") != depth:
            print(f"FAIL plan cell {cell}: {entry}", file=sys.stderr)
            bad += 1
        elif entry["material"] != material:
            print(f"FAIL plan cell {cell} material: {entry['material']} != {material}", file=sys.stderr)
            bad += 1
    none_entry = by_cell.get(NONE_CELL)
    if none_entry is None or none_entry["kind"] is not None:
        print(f"FAIL plan none cell {NONE_CELL}: {none_entry}", file=sys.stderr)
        bad += 1
    elif none_entry["material"] != "the_bumblezone:filled_porous_honeycomb_block":
        print(f"FAIL plan none cell material: {none_entry['material']}", file=sys.stderr)
        bad += 1
    if stored_biome_at_quart([CENTER[0] >> 2, 0, CENTER[1] >> 2]) != BIOME:
        print("FAIL the chunk centre is not howling_constructs at y 0", file=sys.stderr)
        bad += 1
    if GRATE_BOTTOM_CELL[1] != GRATE_CELL[1] - 4 or GRATE_STOP_CELL[1] != GRATE_BOTTOM_CELL[1] - 1:
        print("FAIL the grate depth cells disagree with the oracle depth", file=sys.stderr)
        bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        f"SELFTEST OK: 7 OpenSimplex2F reference vectors and 5 pinned cell pairs match the jar bit-for-bit; "
        f"{len(cases)} band thresholds match; plan {CHUNK} has {len(entries)} surface columns with the pinned 4 kinds"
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
        "WAXSTONE_X": str(ORIGIN[0]),
        "WAXSTONE_Z": str(ORIGIN[1]),
        "WAXSTONE_CENTER_X": str(CENTER[0]),
        "WAXSTONE_CENTER_Z": str(CENTER[1]),
        "WAXSTONE_GRATE_CELL": " ".join(map(str, GRATE_CELL)),
        "WAXSTONE_GRATE_BOTTOM_CELL": " ".join(map(str, GRATE_BOTTOM_CELL)),
        "WAXSTONE_GRATE_STOP_CELL": " ".join(map(str, GRATE_STOP_CELL)),
        "WAXSTONE_BRICKS_CELL": " ".join(map(str, BRICKS_CELL)),
        "WAXSTONE_STONE_CELL": " ".join(map(str, STONE_CELL)),
        "WAXSTONE_COBBLE_CELL": " ".join(map(str, COBBLE_CELL)),
        "WAXSTONE_NONE_CELL": " ".join(map(str, NONE_CELL)),
        "WAXSTONE_MIDDLE_CELL": " ".join(map(str, MIDDLE_CELL)),
        "WAXSTONE_BIOME": f"| biome {BIOME} ({BIOME_INDEX})",
        "WAXSTONE_HOWLING_READOUT": HOWLING_READOUT,
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    for marker in (
        "wax_stone_oracle.py",
        "--check-e2e",
        "BZ_WAXSTONE_GRATE",
        "BZ_WAXSTONE_BRICKS",
        "BZ_WAXSTONE_STONE",
        "BZ_WAXSTONE_COBBLE",
        "BZ_WAXSTONE_BOTTOM",
        "BZ_WAXSTONE_STOP",
        "BZ_WAXSTONE_NONE_ORIG",
        "BZ_WAXSTONE_NONE_WAX",
        "BZ_WAXSTONE_NONE_STONE",
        "BZ_WAXSTONE_MIDDLE",
        "BZ_WAXSTONE_CONTROL",
        "BZ_WAX_STONE",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    entries = plan(*CHUNK)
    by_cell = {(e["bx"], e["top"], e["bz"]): e for e in entries}
    for cell, kind, depth in (
        (GRATE_CELL, "grate", 5),
        (BRICKS_CELL, "bricks", 4),
        (STONE_CELL, "stone", 4),
        (COBBLE_CELL, "cobble", 5),
    ):
        entry = by_cell.get(cell)
        if entry is None or entry["kind"] != kind or entry.get("depth") != depth:
            problems.append(f"oracle plan cell {cell} is {entry}, expected {kind} depth {depth}")
    none_entry = by_cell.get(NONE_CELL)
    if none_entry is None or none_entry["kind"] is not None:
        problems.append(f"oracle none cell {NONE_CELL} is {none_entry}, expected no band")
    if GRATE_CELL[1] - 4 != GRATE_BOTTOM_CELL[1] or GRATE_BOTTOM_CELL[1] - 1 != GRATE_STOP_CELL[1]:
        problems.append("grate bottom/stop cells disagree with the depth 5 fill")
    if stored_biome_at_quart([CENTER[0] >> 2, 0, CENTER[1] >> 2]) != BIOME:
        problems.append("the chunk centre readout is not howling_constructs at y 0")
    for cell in (GRATE_CELL, BRICKS_CELL, STONE_CELL, COBBLE_CELL, NONE_CELL):
        if stored_biome_at_quart([cell[0] >> 2, 60 >> 2, cell[2] >> 2]) != BIOME:
            problems.append(f"the feature biome check at {cell} is not howling_constructs")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK WAXSTONE_GRATE_CELL = {want_vars['WAXSTONE_GRATE_CELL']} "
        f"(carvable_wax[carving=grate], noise1 {by_cell[GRATE_CELL]['noise1']:+.6f}, depth {by_cell[GRATE_CELL]['depth']})"
    )
    print(
        f"OK WAXSTONE_BRICKS_CELL = {want_vars['WAXSTONE_BRICKS_CELL']} "
        f"(carvable_wax[carving=bricks], noise1 {by_cell[BRICKS_CELL]['noise1']:+.6f}, depth {by_cell[BRICKS_CELL]['depth']})"
    )
    print(
        f"OK WAXSTONE_STONE_CELL = {want_vars['WAXSTONE_STONE_CELL']} "
        f"(sugar_infused_stone, noise2 {by_cell[STONE_CELL]['noise2']:+.6f}, depth {by_cell[STONE_CELL]['depth']})"
    )
    print(
        f"OK WAXSTONE_COBBLE_CELL = {want_vars['WAXSTONE_COBBLE_CELL']} "
        f"(sugar_infused_cobblestone, noise2 {by_cell[COBBLE_CELL]['noise2']:+.6f}, depth {by_cell[COBBLE_CELL]['depth']})"
    )
    print(
        f"OK WAXSTONE_NONE_CELL = {want_vars['WAXSTONE_NONE_CELL']} "
        f"({by_cell[NONE_CELL]['material']}, noise1 {by_cell[NONE_CELL]['noise1']:+.6f} noise2 {by_cell[NONE_CELL]['noise2']:+.6f}, no band)"
    )
    print(
        f"E2E ORACLE CHECK OK: {len(entries)} wax_and_stone_surface_bands surface columns at chunk {CHUNK} "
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
        entries = plan(cx, cz)
        print(f"chunk ({cx},{cz}) origin [{cx * 16},0,{cz * 16}] seed {SEED}: {len(entries)} surface columns")
        for e in entries:
            if e["kind"] is None:
                print(f"  ({e['bx']},{e['top']},{e['bz']}) none noise1={e['noise1']:+.6f} noise2={e['noise2']:+.6f}")
            else:
                print(
                    f"  ({e['bx']},{e['top']},{e['bz']}) {e['kind']} depth={e['depth']} "
                    f"y {e['top']}..{e['top'] - e['depth'] + 1} noise1={e['noise1']:+.6f} noise2={e['noise2']:+.6f}"
                )
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.error("--selftest, --plan SEED CX CZ or --check-e2e PATH is required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
