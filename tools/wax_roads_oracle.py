#!/usr/bin/env python3
"""Independent oracle for the carried `carvable_wax_roads` feature type.

The jar's `the_bumblezone:carvable_wax_roads` feature (the configured feature
`{"biome": "the_bumblezone:floral_meadow"}`, placed in `floral_meadow` step 0
with an empty placement list) runs once per decorated chunk at the chunk
origin. For each of the 16x16 columns, in x-outer/z-inner order, it:

  1. checks `getBiome(x, 70, z)` is the configured biome (the game's jittered
     block-to-quart biome zoom, `horizon-core`'s `BiomeZoom::quart_at_block`);
  2. scans y from 70 down to 20 for the topmost block in the 1.21.1
     `BlockTags.DIRT` family (26.4.1 splits that tag; the port reads
     `minecraft:substrate_overworld`, which merges dirt, grass_blocks,
     moss_blocks and mud) with an empty-collision block above it;
  3. draws OpenSimplex2 `noise3_ImproveXZ(seed, x * 0.02225, 0, z * 0.02225)`:
     `|noise| - 0.12f > 0` jumps z ahead (`zSkipping`, then the for-loop z++),
     otherwise `noise^2 < 0.0025f` writes `carvable_wax[carving=bricks]` and
     `noise^2 < 0.0125f` writes `carvable_wax[carving=flower]`.

This tool re-derives the placements in plain Python from the carried value
contracts (`tools/terrain_contract.json`, `tools/surface_contract.json`) and
`tools/terrain_noise.py`'s terrain/biome/surface samplers - no Rust and no
packaged byte. It is the independent expected value for the e2e's pinned
cells and the Rust unit tests' noise/zoom vectors:

    python3 tools/wax_roads_oracle.py --selftest
    python3 tools/wax_roads_oracle.py --plan 20261105 -15 0
    python3 tools/wax_roads_oracle.py --check-e2e tools/e2e.sh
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

SEED = 20261105
CHUNK = (-15, 0)
ORIGIN = (-240, 0)
BRICKS_CELL = (-239, 42, 10)
FLOWER_CELL = (-238, 42, 9)
DIFF_CELL = (-237, 39, 1)
MIDDLE_CELL = (-239, 100, 10)
BIOME_AT_Y70 = "the_bumblezone:floral_meadow"
BIOME_INDEX_AT_Y70 = 6
DIFF_BIOME_AT_Y70 = "the_bumblezone:bumbling_beepartments"
DIFF_BIOME_INDEX_AT_Y70 = 8
FLORAL_READOUT = (
    "the_bumblezone:floral_meadow features: 22 entries in steps 0,3,4,5,6,7,8; "
    "carvers 0; 22 placed ids -> 13 types (3 carried); "
    "carried the_bumblezone:beehive_beeswax_boundaries (step 0); "
    "carried the_bumblezone:carvable_wax_roads (step 0); "
    "carried the_bumblezone:web_wall (step 5)"
)
# The 26.4.1 tag that merges the split 1.21.1 `#minecraft:dirt` family.
DIRT_FAMILY = {
    "minecraft:dirt",
    "minecraft:coarse_dirt",
    "minecraft:rooted_dirt",
    "minecraft:mud",
    "minecraft:muddy_mangrove_roots",
    "minecraft:moss_block",
    "minecraft:pale_moss_block",
    "minecraft:grass_block",
    "minecraft:podzol",
    "minecraft:mycelium",
}

# ----- OpenSimplex2 noise3_ImproveXZ (K.jpg's public-domain reference) -----

PRIME_X = 0x5205402B9270C86F
PRIME_Y = 0x598CD327003817B5
PRIME_Z = 0x5BCC226E9FA0BACB
HASH_MULTIPLIER = 0x53A3F72DEEC546F5
SEED_FLIP_3D = -0x52D547B2E96ED629
ROOT3OVER3 = 0.577350269189626
UNSKEW_2D = -0.21132486540518713
ROTATE_3D_ORTHOGONALIZER = UNSKEW_2D
RSQUARED_3D = 0.6000000238418579  # 0.6f widened to double, as the reference's float constant
NORMALIZER_3D = 0.07969837668935331


def _f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


def _f32bits(value: float) -> int:
    return struct.unpack("<I", struct.pack("<f", value))[0]


def _grad3() -> list[float]:
    """The 48 reference 3D gradients, normalised exactly as the reference does."""
    # The reference table is the fixed public-domain OpenSimplex2 grad3 table.
    raw = [
        (2.22474487139, 2.22474487139, -1.0, 0.0),
        (2.22474487139, 2.22474487139, 1.0, 0.0),
        (3.0862664687972017, 1.1721513422464978, 0.0, 0.0),
        (1.1721513422464978, 3.0862664687972017, 0.0, 0.0),
        (-2.22474487139, 2.22474487139, -1.0, 0.0),
        (-2.22474487139, 2.22474487139, 1.0, 0.0),
        (-1.1721513422464978, 3.0862664687972017, 0.0, 0.0),
        (-3.0862664687972017, 1.1721513422464978, 0.0, 0.0),
        (-1.0, -2.22474487139, -2.22474487139, 0.0),
        (1.0, -2.22474487139, -2.22474487139, 0.0),
        (0.0, -3.0862664687972017, -1.1721513422464978, 0.0),
        (0.0, -1.1721513422464978, -3.0862664687972017, 0.0),
        (-1.0, -2.22474487139, 2.22474487139, 0.0),
        (1.0, -2.22474487139, 2.22474487139, 0.0),
        (0.0, -1.1721513422464978, 3.0862664687972017, 0.0),
        (0.0, -3.0862664687972017, 1.1721513422464978, 0.0),
        (-2.22474487139, -2.22474487139, -1.0, 0.0),
        (-2.22474487139, -2.22474487139, 1.0, 0.0),
        (-3.0862664687972017, -1.1721513422464978, 0.0, 0.0),
        (-1.1721513422464978, -3.0862664687972017, 0.0, 0.0),
        (-2.22474487139, -1.0, -2.22474487139, 0.0),
        (-2.22474487139, 1.0, -2.22474487139, 0.0),
        (-1.1721513422464978, 0.0, -3.0862664687972017, 0.0),
        (-3.0862664687972017, 0.0, -1.1721513422464978, 0.0),
        (-2.22474487139, -1.0, 2.22474487139, 0.0),
        (-2.22474487139, 1.0, 2.22474487139, 0.0),
        (-3.0862664687972017, 0.0, 1.1721513422464978, 0.0),
        (-1.1721513422464978, 0.0, 3.0862664687972017, 0.0),
        (-1.0, 2.22474487139, -2.22474487139, 0.0),
        (1.0, 2.22474487139, -2.22474487139, 0.0),
        (0.0, 1.1721513422464978, -3.0862664687972017, 0.0),
        (0.0, 3.0862664687972017, -1.1721513422464978, 0.0),
        (-1.0, 2.22474487139, 2.22474487139, 0.0),
        (1.0, 2.22474487139, 2.22474487139, 0.0),
        (0.0, 3.0862664687972017, 1.1721513422464978, 0.0),
        (0.0, 1.1721513422464978, 3.0862664687972017, 0.0),
        (2.22474487139, -2.22474487139, -1.0, 0.0),
        (2.22474487139, -2.22474487139, 1.0, 0.0),
        (1.1721513422464978, -3.0862664687972017, 0.0, 0.0),
        (3.0862664687972017, -1.1721513422464978, 0.0, 0.0),
        (2.22474487139, -1.0, -2.22474487139, 0.0),
        (2.22474487139, 1.0, -2.22474487139, 0.0),
        (3.0862664687972017, 0.0, -1.1721513422464978, 0.0),
        (1.1721513422464978, 0.0, -3.0862664687972017, 0.0),
        (2.22474487139, -1.0, 2.22474487139, 0.0),
        (2.22474487139, 1.0, 2.22474487139, 0.0),
        (1.1721513422464978, 0.0, 3.0862664687972017, 0.0),
        (3.0862664687972017, 0.0, 1.1721513422464978, 0.0),
    ]
    out = []
    for row in raw:
        for value in row:
            out.append(_f32(_f32(value) / NORMALIZER_3D))
    return out


GRAD3 = _grad3()


def _i64(value: int) -> int:
    value &= (1 << 64) - 1
    return value - (1 << 64) if value >= (1 << 63) else value


def _i32(value: int) -> int:
    value &= 0xFFFFFFFF
    return value - (1 << 32) if value >= (1 << 31) else value


def _fast_round(x: float) -> int:
    return int(x - 0.5) if x < 0 else int(x + 0.5)


def _grad3_at(seed, xrbp, yrbp, zrbp, dx, dy, dz):
    h = _i64((seed ^ xrbp) ^ (yrbp ^ zrbp))
    h = _i64(h * HASH_MULTIPLIER)
    h = _i64(h ^ (h >> 58))
    gi = _i32(h) & ((256 - 1) << 2)
    base = ((gi >> 2) % 48) * 4
    g0, g1, g2 = GRAD3[base], GRAD3[base + 1], GRAD3[base + 2]
    return _f32(_f32(_f32(g0 * dx) + _f32(g1 * dy)) + _f32(g2 * dz))


def noise3_improve_xz(seed: int, x: float, y: float, z: float) -> float:
    xz = x + z
    s2 = xz * ROTATE_3D_ORTHOGONALIZER
    yy = y * ROOT3OVER3
    xr = x + s2 + yy
    zr = z + s2 + yy
    yr = xz * -ROOT3OVER3 + yy
    return _noise3_unrotated_base(seed, xr, yr, zr)


def _noise3_unrotated_base(seed, xr, yr, zr):
    xrb = _fast_round(xr)
    yrb = _fast_round(yr)
    zrb = _fast_round(zr)
    xri = _f32(xr - xrb)
    yri = _f32(yr - yrb)
    zri = _f32(zr - zrb)
    x_nsign = _i32(int(_f32(_f32(-1.0) - xri))) | 1
    y_nsign = _i32(int(_f32(_f32(-1.0) - yri))) | 1
    z_nsign = _i32(int(_f32(_f32(-1.0) - zri))) | 1
    ax0 = _f32(_f32(x_nsign) * _f32(-xri))
    ay0 = _f32(_f32(y_nsign) * _f32(-yri))
    az0 = _f32(_f32(z_nsign) * _f32(-zri))
    xrbp = _i64(_i64(xrb) * PRIME_X)
    yrbp = _i64(_i64(yrb) * PRIME_Y)
    zrbp = _i64(_i64(zrb) * PRIME_Z)
    value = _f32(0.0)
    a = _f32(_f32(RSQUARED_3D - _f32(xri * xri)) - _f32(_f32(yri * yri) + _f32(zri * zri)))
    layer = 0
    while True:
        if a > 0:
            t = _f32(a * a)
            value = _f32(value + _f32(_f32(t * t) * _grad3_at(seed, xrbp, yrbp, zrbp, xri, yri, zri)))
        if ax0 >= ay0 and ax0 >= az0:
            b = _f32(_f32(a + ax0) + ax0)
            if b > 1:
                b = _f32(b - 1)
                t = _f32(b * b)
                value = _f32(
                    value
                    + _f32(
                        _f32(t * t)
                        * _grad3_at(
                            seed,
                            _i64(xrbp - _i64(x_nsign) * PRIME_X),
                            yrbp,
                            zrbp,
                            _f32(xri + _f32(x_nsign)),
                            yri,
                            zri,
                        )
                    )
                )
        elif ay0 > ax0 and ay0 >= az0:
            b = _f32(_f32(a + ay0) + ay0)
            if b > 1:
                b = _f32(b - 1)
                t = _f32(b * b)
                value = _f32(
                    value
                    + _f32(
                        _f32(t * t)
                        * _grad3_at(
                            seed,
                            xrbp,
                            _i64(yrbp - _i64(y_nsign) * PRIME_Y),
                            zrbp,
                            xri,
                            _f32(yri + _f32(y_nsign)),
                            zri,
                        )
                    )
                )
        else:
            b = _f32(_f32(a + az0) + az0)
            if b > 1:
                b = _f32(b - 1)
                t = _f32(b * b)
                value = _f32(
                    value
                    + _f32(
                        _f32(t * t)
                        * _grad3_at(
                            seed,
                            xrbp,
                            yrbp,
                            _i64(zrbp - _i64(z_nsign) * PRIME_Z),
                            xri,
                            yri,
                            _f32(zri + _f32(z_nsign)),
                        )
                    )
                )
        if layer == 1:
            break
        ax0 = _f32(_f32(0.5) - ax0)
        ay0 = _f32(_f32(0.5) - ay0)
        az0 = _f32(_f32(0.5) - az0)
        xri = _f32(_f32(x_nsign) * ax0)
        yri = _f32(_f32(y_nsign) * ay0)
        zri = _f32(_f32(z_nsign) * az0)
        a = _f32(a + _f32(_f32(_f32(0.75) - ax0) - _f32(ay0 + az0)))
        xrbp = _i64(xrbp + (_i64(_i32(x_nsign >> 1)) & PRIME_X))
        yrbp = _i64(yrbp + (_i64(_i32(y_nsign >> 1)) & PRIME_Y))
        zrbp = _i64(zrbp + (_i64(_i32(z_nsign >> 1)) & PRIME_Z))
        x_nsign = -x_nsign
        y_nsign = -y_nsign
        z_nsign = -z_nsign
        seed = _i64(seed ^ SEED_FLIP_3D)
        layer += 1
    return value


# ----- the feature loop over a chunk -----

_FLOOR_CACHE: dict[tuple[int, int], int] = {}
_CONTRACT = json.loads((ROOT / "tools/terrain_contract.json").read_text())
_SURFACE_CONTRACT = json.loads((ROOT / "tools/surface_contract.json").read_text())
_FLOOR_NOISE = tn.NormalNoise(_CONTRACT["deferred"]["the_bumblezone:floor noise"], SEED)
_CEILING_NOISE = tn.NormalNoise(_CONTRACT["deferred"]["the_bumblezone:ceiling noise"], SEED)
_BIOME_FN = tn.BiomeFunction(_CONTRACT["biome_function"])
_ZOOM = tn.BiomeZoom(SEED)
_SURFACE = tn.SurfaceSystem(SEED, _SURFACE_CONTRACT)
_CLAMP = _CONTRACT["final_density_clamp"]
_FM = tn.BIOMES.index(BIOME_AT_Y70)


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


def zoomed_biome_at_y70(x: int, z: int) -> str:
    quart = _ZOOM.quart_at_block([x, 70, z])
    return tn.BIOMES[tn.biome_index(quart, SEED)]


def raw_biome_at_y70(x: int, z: int) -> str:
    return tn.BIOMES[tn.biome_index([x >> 2, 70 >> 2, z >> 2], SEED)]


def surface_top(x: int, z: int) -> tuple[int, str] | None:
    """The jar's y 70..20 scan: the topmost dirt-family block with air above."""
    top = floor_top(x, z)
    if top < 20:
        return None
    ctx = _SURFACE.context(x, top, z)
    material = _SURFACE.material(_SURFACE.rule, ctx)
    if material is None:
        return None
    block_id = material.split("[", 1)[0]
    if block_id in DIRT_FAMILY:
        return top, block_id
    return None


def classify(noise: float) -> tuple[str, float]:
    n = float(noise)
    distance = abs(n) - 0.11999999731779099  # 0.12f promoted to double
    final_noise = n * n
    if distance > 0:
        return "skip", distance
    if final_noise < 0.0025000000596046448:  # 0.0025f
        return "bricks", distance
    if final_noise < 0.012500000186264515:  # 0.0125f
        return "flower", distance
    return "none", distance


def zskip(z: int, distance: float) -> int:
    for threshold, step in (
        (0.85, 8), (0.75, 7), (0.7, 6), (0.65, 5),
        (0.6, 4), (0.55, 3), (0.5, 2), (0.4, 1),
    ):
        if distance >= threshold:
            return z + step
    return z


def plan(cx: int, cz: int) -> list[dict]:
    ox, oz = cx * 16, cz * 16
    placements = []
    for x in range(16):
        z = 0
        while z <= 15:
            bx, bz = ox + x, oz + z
            if zoomed_biome_at_y70(bx, bz) != BIOME_AT_Y70:
                z += 1
                continue
            found = surface_top(bx, bz)
            if found is None:
                z += 1
                continue
            y, top_block = found
            noise = noise3_improve_xz(SEED, bx * 0.02225, 0.0, bz * 0.02225)
            kind, distance = classify(noise)
            if kind == "skip":
                z = zskip(z, distance) + 1
                continue
            if kind in ("bricks", "flower"):
                placements.append(
                    {
                        "x": x,
                        "z": z,
                        "bx": bx,
                        "bz": bz,
                        "y": y,
                        "kind": kind,
                        "noise": noise,
                        "noise_bits": _f32bits(noise),
                        "top_block": top_block,
                    }
                )
            z += 1
    return placements


# ----- gates -----


def selftest() -> int:
    vectors = [
        (20261105, 0.0, 0.0, 0.02225, 0x3D444CAA),
        (20261105, 0.02225, 0.0, 0.02225, 0xBC7C4419),
        (20261105, 0.5, 0.0, 3.5, 0x3E444FDC),
        (20261105, 5 * 0.02225, 0.0, 7 * 0.02225, 0x3C62A3F1),
        (0, 0.3, -0.7, 1.1, 0xBF338911),
        (1, 0.3, -0.7, 1.1, 0x3F58BEBB),
        (-1, 0.3, -0.7, 1.1, 0xBF26C6DF),
        (1234567890123, 0.3, -0.7, 1.1, 0x3F084733),
    ]
    bad = 0
    for seed, x, y, z, want in vectors:
        got = _f32bits(noise3_improve_xz(seed, x, y, z))
        if got != want:
            print(f"FAIL noise seed={seed} x={x} y={y} z={z}: {got:08x} != {want:08x}", file=sys.stderr)
            bad += 1
    zooms = [
        ([0, 0, 0], [-1, 0, -1]),
        ([8, 70, 8], [2, 17, 2]),
        ([-239, 70, 10], [-60, 17, 2]),
        ([-238, 70, 9], [-60, 17, 2]),
        ([-237, 70, 1], [-60, 17, 0]),
        ([3456, 70, 4224], [864, 17, 1055]),
        ([100, 40, -37], [25, 10, -9]),
        ([-1, 63, -1], [-1, 15, -1]),
    ]
    if tn.obfuscate_seed(SEED) != -8941264170875653945:
        print(f"FAIL obfuscate_seed(20261105) = {tn.obfuscate_seed(SEED)}", file=sys.stderr)
        bad += 1
    for block, want in zooms:
        got = _ZOOM.quart_at_block(block)
        if got != want:
            print(f"FAIL zoom {block}: {got} != {want}", file=sys.stderr)
            bad += 1
    if bad:
        print(f"SELFTEST FAILED: {bad} mismatch(es)", file=sys.stderr)
        return 1
    print(
        f"SELFTEST OK: {len(vectors)} OpenSimplex2 noise3_ImproveXZ vectors match the "
        f"reference bit-for-bit; {len(zooms)} zoom quads and the seed hash match"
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
        "FLORAL_X": str(ORIGIN[0]),
        "FLORAL_Z": str(ORIGIN[1]),
        "WAXROADS_BRICKS_CELL": " ".join(map(str, BRICKS_CELL)),
        "WAXROADS_FLOWER_CELL": " ".join(map(str, FLOWER_CELL)),
        "WAXROADS_DIFF_CELL": " ".join(map(str, DIFF_CELL)),
        "WAXROADS_MIDDLE_CELL": " ".join(map(str, MIDDLE_CELL)),
        "WAXROADS_BIOME": f"| biome {BIOME_AT_Y70} ({BIOME_INDEX_AT_Y70})",
        "WAXROADS_DIFF_BIOME": f"| biome {DIFF_BIOME_AT_Y70} ({DIFF_BIOME_INDEX_AT_Y70})",
        "WAXROADS_FLORAL_READOUT": FLORAL_READOUT,
    }
    for name, want in want_vars.items():
        got = shell_var(text, name)
        if got != want:
            problems.append(f"{name}: e2e has {got!r}, oracle wants {want!r}")
    for marker in (
        "wax_roads_oracle.py",
        "--check-e2e",
        "BZ_WAXROADS_BRICKS",
        "BZ_WAXROADS_FLOWER",
        "BZ_WAXROADS_DIFF_GRASS",
        "BZ_WAXROADS_AIR",
        "BZ_WAX_ROADS",
    ):
        if marker not in text:
            problems.append(f"e2e is missing {marker!r}")
    placements = plan(*CHUNK)
    by_cell = {(p["bx"], p["y"], p["bz"]): p["kind"] for p in placements}
    if by_cell.get(BRICKS_CELL) != "bricks":
        problems.append(
            f"oracle plan has {by_cell.get(BRICKS_CELL)!r} at {BRICKS_CELL}, expected bricks"
        )
    if by_cell.get(FLOWER_CELL) != "flower":
        problems.append(
            f"oracle plan has {by_cell.get(FLOWER_CELL)!r} at {FLOWER_CELL}, expected flower"
        )
    if DIFF_CELL in by_cell:
        problems.append(f"oracle plan writes {by_cell[DIFF_CELL]!r} at the differential {DIFF_CELL}")
    if zoomed_biome_at_y70(DIFF_CELL[0], DIFF_CELL[2]) == BIOME_AT_Y70:
        problems.append(f"the differential cell {DIFF_CELL} is floral_meadow at y=70")
    diff_top = surface_top(DIFF_CELL[0], DIFF_CELL[2])
    if diff_top is None or diff_top[0] != DIFF_CELL[1]:
        problems.append(f"the differential cell's surface top is {diff_top}, expected y={DIFF_CELL[1]}")
    elif diff_top[1] != "minecraft:grass_block":
        problems.append(f"the differential cell's surface is {diff_top[1]}, expected grass_block")
    if MIDDLE_CELL in by_cell:
        problems.append(f"oracle plan writes at the middle cell {MIDDLE_CELL}")
    if tn.biome_index([-239 >> 2, 70 >> 2, 10 >> 2], SEED) != BIOME_INDEX_AT_Y70:
        problems.append("floral_meadow y=70 raw biome index drifted")
    if tn.biome_index([-237 >> 2, 70 >> 2, 1 >> 2], SEED) != DIFF_BIOME_INDEX_AT_Y70:
        problems.append("differential y=70 raw biome index drifted")
    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"E2E ORACLE CHECK FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(
        f"OK WAXROADS_BRICKS_CELL = {want_vars['WAXROADS_BRICKS_CELL']} "
        f"(carving=bricks, noise {next(p['noise'] for p in placements if (p['bx'], p['y'], p['bz']) == BRICKS_CELL):+.6f})"
    )
    print(
        f"OK WAXROADS_FLOWER_CELL = {want_vars['WAXROADS_FLOWER_CELL']} "
        f"(carving=flower, noise {next(p['noise'] for p in placements if (p['bx'], p['y'], p['bz']) == FLOWER_CELL):+.6f})"
    )
    print(
        f"OK WAXROADS_DIFF_CELL = {want_vars['WAXROADS_DIFF_CELL']} "
        f"(grass_block top, y=70 biome {zoomed_biome_at_y70(DIFF_CELL[0], DIFF_CELL[2])})"
    )
    print(
        f"E2E ORACLE CHECK OK: {len(placements)} carvable_wax_roads placements at chunk "
        f"{CHUNK} seed {SEED} match the pinned e2e cells"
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
                f"  ({p['bx']},{p['y']},{p['bz']}) carving={p['kind']} "
                f"noise={p['noise']:+.6f} bits={p['noise_bits']:08x} top={p['top_block']}"
            )
        return 0
    if args.check_e2e:
        return check_e2e(args.check_e2e)
    parser.error("--selftest, --plan SEED CX CZ or --check-e2e PATH is required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
