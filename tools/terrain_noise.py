#!/usr/bin/env python3
"""The Bumblezone terrain noise probe: an independent sampler of final_density.

The two `minecraft:noise` terms of the jar's `final_density`
(`the_bumblezone:floor`, `the_bumblezone:ceiling`) are vanilla `NormalNoise`s:
each octave is a pair of improved-noise lattices, seeded through Xoroshiro128++
from the level seed and the noise id, summed at the octave's frequency. The
Java `the_bumblezone:biome_function` term is re-derived too: the 5x5 weighted
average of biome depths (BiomeInfluencedNoiseSampler) over a second
implementation of the port's seven-layer `biome_index`. This tool implements
both in plain Python (no dependency on the port's Rust) so the unit test's
pinned boundaries can be re-derived from `tools/terrain_contract.json`
instead of read from the code:

    python3 tools/terrain_noise.py --probe 0 0

prints the two solid-run boundaries (with the biome term and noise-only), the
biome term and the raw noise samples of the column at the e2e's seed
(20261105, `--seed` overrides). `--surface X Z` adds the material worker's
column context - the two vanilla surface noises (surface depth and secondary),
the positional jitter and the carried surface rule's answer at the run top and
the ceiling bottom - so a surface-material probe's column is re-derived, not
assumed. It is a derivation aid and evidence record; the port's
`src/runtime.rs` is the shipped implementation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "tools/terrain_contract.json"
SURFACE_SNAPSHOT = ROOT / "tools/surface_contract.json"

MASK64 = (1 << 64) - 1
GOLDEN_RATIO = 0x9E3779B97F4A7C15
SILVER_RATIO = 0x6A09E667F3BCC909

# Vanilla's 16 Perlin gradient directions, indexed by `perm & 15`.
GRADIENTS = [
    (1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0),
    (1, 0, 1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1),
    (0, 1, 1), (0, -1, 1), (0, 1, -1), (0, -1, -1),
    (1, 1, 0), (0, -1, 1), (-1, 1, 0), (0, -1, -1),
]


def f32(value: float) -> float:
    """The nearest IEEE single, so every step matches Rust's f32 arithmetic."""
    return struct.unpack("<f", struct.pack("<f", value))[0]


def mix_stafford13(value: int) -> int:
    value &= MASK64
    value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & MASK64
    return (value ^ (value >> 31)) & MASK64


class Xoroshiro:
    """Vanilla's worldgen stream: Xoroshiro128++, seeded from a level seed."""

    def __init__(self, lo: int, hi: int):
        if (lo | hi) == 0:
            lo, hi = GOLDEN_RATIO, SILVER_RATIO
        self.lo = lo & MASK64
        self.hi = hi & MASK64

    @classmethod
    def from_seed(cls, seed: int) -> "Xoroshiro":
        lo = (seed & MASK64) ^ SILVER_RATIO
        return cls(mix_stafford13(lo), mix_stafford13((lo + GOLDEN_RATIO) & MASK64))

    def next_long(self) -> int:
        lo = self.lo
        hi = self.hi ^ lo
        result = (((lo + self.hi) & MASK64) << 17 | ((lo + self.hi) & MASK64) >> 47)
        result = (result + lo) & MASK64
        self.lo = ((lo << 49 | lo >> 15) & MASK64) ^ hi ^ ((hi << 21) & MASK64)
        self.hi = (hi << 28 | hi >> 36) & MASK64
        return result

    def next_int(self) -> int:
        value = self.next_long() & 0xFFFFFFFF
        return value - (1 << 32) if value >= (1 << 31) else value

    def next_int_bound(self, bound: int) -> int:
        bound &= 0xFFFFFFFF
        threshold = ((-bound) & 0xFFFFFFFF) % bound
        while True:
            product = ((self.next_int() & 0xFFFFFFFF) * bound) & MASK64
            if (product & 0xFFFFFFFF) >= threshold:
                return product >> 32

    def next_double(self) -> float:
        return (self.next_long() >> 11) * (1.0 / 9007199254740992.0)


def name_seed(name: str) -> tuple[int, int]:
    """Vanilla's 128-bit id-derived seed: MD5's two halves as big-endian words."""
    return struct.unpack(">QQ", hashlib.md5(name.encode()).digest())


def wrap(value: float) -> float:
    half = struct.unpack("<d", struct.pack("<Q", struct.unpack("<Q", struct.pack("<d", 16777216.0))[0] - 1))[0]
    if -half <= value < half:
        return value
    return value - math.floor(value / 33554432.0 + 0.5) * 33554432.0


def smoothstep(value: float) -> float:
    """Vanilla's quintic fade, rounded after every operation like Rust's f32."""
    value = f32(value)
    fade = f32(f32(value * value) * value)
    inner = f32(f32(value * f32(6.0)) - f32(15.0))
    inner = f32(f32(inner * value) + f32(10.0))
    return f32(fade * inner)


def lerp(delta: float, start: float, end: float) -> float:
    return f32(start + f32(delta * f32(end - start)))


def lerp2(a: float, b: float, values: list[float]) -> float:
    return lerp(b, lerp(a, values[0], values[1]), lerp(a, values[2], values[3]))


def lerp3(fade: list[float], values: list[float]) -> float:
    return lerp(fade[2], lerp2(fade[0], fade[1], values[:4]), lerp2(fade[0], fade[1], values[4:]))


class Lattice:
    """One improved-noise lattice (vanilla ImprovedNoise)."""

    def __init__(self, random: Xoroshiro):
        self.offsets = [random.next_double() * 256.0 for _ in range(3)]
        perm = list(range(256))
        for index in range(256):
            other = index + random.next_int_bound(256 - index)
            perm[index], perm[other] = perm[other], perm[index]
        self.perm = perm

    def sample(self, x: float, y: float, z: float) -> float:
        shifted = [wrap(x) + self.offsets[0], wrap(y) + self.offsets[1], wrap(z) + self.offsets[2]]
        cell = [math.floor(value) for value in shifted]
        dx, dy, dz = (f32(shifted[axis] - cell[axis]) for axis in range(3))
        dx1, dy1, dz1 = f32(dx - 1.0), f32(dy - 1.0), f32(dz - 1.0)
        column = cell[0] & 255
        p, q = self.perm[column], self.perm[(column + 1) & 255]
        py, qy = (p + cell[1]) & 255, (q + cell[1]) & 255
        rows = [self.perm[py], self.perm[qy], self.perm[(py + 1) & 255], self.perm[(qy + 1) & 255]]
        gradients = []
        for corner in range(8):
            z_index = (rows[corner & 3] + cell[2]) & 255
            gradients.append(self.perm[(z_index + (1 if corner >= 4 else 0)) & 255] & 15)
        px = [dx, dx1, dx, dx1, dx, dx1, dx, dx1]
        pyv = [dy, dy, dy1, dy1, dy, dy, dy1, dy1]
        pz = [dz, dz, dz, dz, dz1, dz1, dz1, dz1]
        values = []
        for corner in range(8):
            gx, gy, gz = GRADIENTS[gradients[corner]]
            values.append(f32(f32(f32(gx * px[corner]) + f32(gy * pyv[corner])) + f32(gz * pz[corner])))
        return lerp3([smoothstep(dx), smoothstep(dy), smoothstep(dz)], values)


class NormalNoise:
    """Vanilla's NormalNoise for one `minecraft:noise` term."""

    def __init__(self, spec: dict, seed: int):
        self.xz_scale = float(spec["xz_scale"])
        self.y_scale = float(spec["y_scale"])
        first_octave = int(spec["octaves"]["firstOctave"])
        amplitudes = [float(value) for value in spec["octaves"]["amplitudes"]]
        count = len(amplitudes)
        frequency = 2.0**first_octave
        amplitude = (2.0 ** (count - 1)) / (2.0**count - 1.0)
        octaves = []
        for index, multiplier in enumerate(amplitudes):
            if multiplier != 0.0:
                octaves.append((first_octave + index, frequency, amplitude * multiplier))
            frequency *= 2.0
            amplitude *= 0.5
        sum_abs = sum(abs(octave[2]) for octave in octaves)
        variance = sum((0.2702247831245211 * abs(octave[2])) ** 2 for octave in octaves)
        normalization = (sum_abs / 3.0) / (math.sqrt(variance) * math.sqrt(2.0))

        stream = Xoroshiro.from_seed(seed)
        root = [stream.next_long(), stream.next_long()]
        name_lo, name_hi = name_seed(spec["noise"])
        random = Xoroshiro(root[0] ^ name_lo, root[1] ^ name_hi)
        first = [random.next_long(), random.next_long()]
        second = [random.next_long(), random.next_long()]
        self.layers = []
        for index, layer_frequency, layer_amplitude in octaves:
            octave_lo, octave_hi = name_seed(f"octave_{index}")
            scaled = f32(normalization * layer_amplitude)
            self.layers.append(
                (Lattice(Xoroshiro(first[0] ^ octave_lo, first[1] ^ octave_hi)), layer_frequency, scaled)
            )
            self.layers.append(
                (
                    Lattice(Xoroshiro(second[0] ^ octave_lo, second[1] ^ octave_hi)),
                    layer_frequency * 1.0181268882175227,
                    scaled,
                )
            )

    def sample(self, x: int, y: int, z: int) -> float:
        x, y, z = x * self.xz_scale, y * self.y_scale, z * self.xz_scale
        value = f32(0.0)
        for lattice, frequency, amplitude in self.layers:
            sample = lattice.sample(x * frequency, y * frequency, z * frequency)
            value = f32(value + f32(amplitude * sample))
        return value


def gradient(row: dict, y: int) -> float:
    if y <= row["from_y"]:
        return float(row["from_value"])
    if y >= row["to_y"]:
        return float(row["to_value"])
    t = (y - row["from_y"]) / (row["to_y"] - row["from_y"])
    return row["from_value"] + (row["to_value"] - row["from_value"]) * t


# ----- the Java `biome_function` term, re-derived independently -----
#
# The port's `runtime::biome_index` composes the seven BzBiomeSource layer
# families with a deterministic hash per layer. This is a second implementation
# of the same documented algorithm (same constants, plain Python), so the unit
# test's pinned boundaries can be re-derived without reading the Rust.
MASK64 = (1 << 64) - 1
SALT_BASE = 0x9E3779B97F4A7C15
SALT_PILLAR = 0xBF58476D1CE4E5B9
SALT_BLOB = 0x94D049BB133111EB
SALT_FIELD = 0xD1B54A32D192ED03
SALT_SUGAR = 0x27D4EB2F165A4507
SALT_RARE = 0x5851F42D4C957F2D
BIOMES = [
    "the_bumblezone:hive_pillar",
    "the_bumblezone:hive_wall",
    "the_bumblezone:pollinated_fields",
    "the_bumblezone:pollinated_pillar",
    "the_bumblezone:sugar_water_floor",
    "the_bumblezone:crystal_canyon",
    "the_bumblezone:floral_meadow",
    "the_bumblezone:howling_constructs",
    "the_bumblezone:bumbling_beepartments",
]
PILLARS = [0, 3]
BLOBS = [5, 0, 1]
RARE_BLOBS = [6, 7, 8]
POLLINATED = [3, 2]
SUGAR_WATER = 4


def cell_hash(cell: list[int], seed: int, salt: int) -> int:
    value = (seed & MASK64) ^ salt
    for axis, coordinate in enumerate(cell):
        value = ((value * SALT_BASE) & MASK64) ^ (
            (((coordinate & MASK64) + axis) & MASK64) * SALT_PILLAR & MASK64
        )
    value ^= value >> 30
    value = (value * SALT_PILLAR) & MASK64
    value ^= value >> 27
    value = (value * SALT_BLOB) & MASK64
    return value ^ (value >> 31)


def pick(group: list[int], quart: list[int], seed: int, salt: int) -> int:
    return group[cell_hash(quart, seed, salt) % len(group)]


def biome_index(quart: list[int], seed: int) -> int:
    x, y, z = quart
    if cell_hash([x >> 5, 0, z >> 5], seed, SALT_FIELD) % 100 < 22:
        return POLLINATED[1]
    if cell_hash([x >> 4, y >> 3, z >> 4], seed, SALT_RARE) % 100 < 12:
        return pick(RARE_BLOBS, quart, seed, SALT_RARE ^ SALT_BASE)
    if cell_hash([x >> 3, y >> 2, z >> 3], seed, SALT_BLOB) % 100 < 24:
        return pick(BLOBS, quart, seed, SALT_PILLAR)
    pillar = cell_hash([x >> 2, y >> 3, z >> 2], seed, SALT_PILLAR)
    if pillar % 100 < 32:
        if pillar % 3 == 0:
            return pick(POLLINATED, quart, seed, SALT_FIELD)
        return pick(PILLARS, quart, seed, SALT_BLOB)
    if cell_hash([x >> 2, y, z >> 2], seed, SALT_SUGAR) % 100 < 18:
        return SUGAR_WATER
    return PILLARS[0]


class BiomeFunction:
    """The Java `BiomeInfluencedNoiseSampler`: 5x5 weighted biome depths / 60."""

    def __init__(self, contract: dict):
        self.divisor = float(contract["divisor"])
        self.radius = int(contract["radius"])
        self.weight_scale = float(contract["weight_scale"])
        self.weight_bias = float(contract["weight_bias"])
        self.weight_divisor = float(contract["weight_divisor"])
        self.default = (float(contract["default"]["depth"]), float(contract["default"]["weight_modifier"]))
        self.terrain = {
            BIOMES.index(row["biome"]): (float(row["depth"]), float(row["weight_modifier"]))
            for row in contract["terrain"]
        }

    def weight(self, x_offset: int, z_offset: int) -> float:
        distance = f32(float(x_offset * x_offset + z_offset * z_offset))
        root = f32(math.sqrt(f32(distance + f32(self.weight_bias))))
        return f32(f32(self.weight_scale / root) / f32(self.weight_divisor))

    def terrain_at(self, index: int) -> tuple[float, float]:
        return self.terrain.get(index, self.default)

    def sample(self, x: int, z: int, seed: int) -> float:
        quart = [x >> 2, 40, z >> 2]
        center_depth, center_modifier = self.terrain_at(biome_index(quart, seed))
        total = f32(0.0)
        for x_offset in range(-self.radius, self.radius + 1):
            for z_offset in range(-self.radius, self.radius + 1):
                depth = self.terrain_at(
                    biome_index([quart[0] + x_offset, quart[1], quart[2] + z_offset], seed)
                )[0]
                weight = self.weight(x_offset, z_offset)
                if depth != center_depth:
                    depth = f32(depth + f32(center_modifier * f32(center_depth - depth)))
                total = f32(total + f32(depth * weight))
        return f32(total / f32(self.divisor))


# ----- the material worker's column context (the surface rule) -----
#
# The 26.3 material worker binds two vanilla noises by name from the level's
# noise registry (`horizon-world` `generator.rs`: `noise("minecraft:surface")`
# and `noise("minecraft:surface_secondary")`), and its depth is
# `(noise * 2.75 + 3 + positional_jitter * 0.25) as i32` with the secondary
# noise read directly (`material_surface.rs::depth_from_noise`). The noise
# definitions are the prepared 26.3 data's values
# (`data/minecraft/worldgen/noise/{surface,surface_secondary}.json` in the
# prepared root, read as values only, never copied):
#   surface:           base_octave -6, octave_count 3, base_amplitude 0.9381732587751008
#   surface_secondary: base_octave -6, octave_count 4, base_amplitude 1.0582769165096106,
#                      amplitude_modifiers [1, 1, 0, 1]
SURFACE_NOISE = {
    "noise": "minecraft:surface",
    "first_octave": -6,
    "amplitudes": [0.9381732587751008] * 3,
}
SECONDARY_NOISE = {
    "noise": "minecraft:surface_secondary",
    "first_octave": -6,
    "amplitudes": [1.0582769165096106, 1.0582769165096106, 0.0, 1.0582769165096106],
}


def position_seed(x: int, y: int, z: int) -> int:
    """`horizon-core`'s `position_seed`: Mth.getSeed's signed Java arithmetic."""
    def i32(value: int) -> int:
        value &= 0xFFFFFFFF
        return value - (1 << 32) if value >= 1 << 31 else value

    mixed = i32(x * 3129871) ^ (z * 116129781) ^ y
    mixed &= MASK64
    product = ((mixed * mixed) & MASK64) * 42317861 + mixed * 11
    product &= MASK64
    signed = product - (1 << 64) if product >= 1 << 63 else product
    return signed >> 16


# ----- the biome-at-block zoom (horizon-core biome.rs) -----
#
# The material worker asks the biome at the block through the level's biome
# manager: base = (block - 2) >> 2, then one of the eight quart corners with
# jitter from the obfuscated seed (SHA-256 of the little-endian world seed, its
# first eight digest bytes as a little-endian i64).
def obfuscate_seed(seed: int) -> int:
    digest = hashlib.sha256(seed.to_bytes(8, "little", signed=True)).digest()
    return int.from_bytes(digest[:8], "little", signed=True)


def _s64(value: int) -> int:
    value &= MASK64
    return value - (1 << 64) if value >= 1 << 63 else value


def _fiddle(seed: int) -> float:
    return (((seed >> 24) & 1023) / 1024.0 - 0.5) * 0.9


class BiomeZoom:
    """`horizon-core`'s `BiomeZoom::quart_at_block`, the block-to-quart lookup."""

    A = 6364136223846793005
    B = 1442695040888963407

    def __init__(self, world_seed: int):
        self.seed = obfuscate_seed(world_seed)

    def _g(self, value: int) -> int:
        return _s64(value * _s64(value * self.A + self.B))

    def corner_jitter(self, base: list[int]) -> list[list[float]]:
        coordinate = base
        seed = self.seed
        root = self._g(seed)
        g0 = [self._g(_s64(root + coordinate[0] + x)) for x in range(2)]
        g1 = [[self._g(_s64(g0[x] + coordinate[1] + y)) for y in range(2)] for x in range(2)]
        corners = []
        for corner in range(8):
            xi, yi, zi = (corner >> 2) & 1, (corner >> 1) & 1, corner & 1
            m2 = _s64(g1[xi][yi] + coordinate[2] + zi)
            m3 = _s64(self._g(m2) + coordinate[0] + xi)
            m4 = _s64(self._g(m3) + coordinate[1] + yi)
            m5 = _s64(self._g(m4) + coordinate[2] + zi)
            m6 = _s64(self._g(m5) + seed)
            m7 = _s64(self._g(m6) + seed)
            corners.append([_fiddle(m5), _fiddle(m6), _fiddle(m7)])
        return corners

    def quart_at_block(self, block: list[int]) -> list[int]:
        shifted = [value - 2 for value in block]
        base = [value >> 2 for value in shifted]
        fractions = [(value & 3) / 4.0 for value in shifted]
        jitter = self.corner_jitter(base)
        selected = 0
        best = float("inf")
        for corner, offset in enumerate(jitter):
            xi, yi, zi = (corner >> 2) & 1, (corner >> 1) & 1, corner & 1
            dx = fractions[0] - xi + offset[0]
            dy = fractions[1] - yi + offset[1]
            dz = fractions[2] - zi + offset[2]
            distance = dz * dz + dy * dy + dx * dx
            if best > distance:
                best = distance
                selected = corner
        return [
            base[0] + ((selected >> 2) & 1),
            base[1] + ((selected >> 1) & 1),
            base[2] + (selected & 1),
        ]


class SurfaceSystem:
    """The material worker's context: surface depth, secondary, and the rule."""

    def __init__(self, seed: int, surface_contract: dict):
        self.seed = seed
        self.zoom = BiomeZoom(seed)
        stream = Xoroshiro.from_seed(seed)
        self.root = (stream.next_long(), stream.next_long())
        self.surface = NormalNoise(self._spec(SURFACE_NOISE), seed)
        self.secondary = NormalNoise(self._spec(SECONDARY_NOISE), seed)
        self.rule = surface_contract["surface_rule"]

    @staticmethod
    def _spec(definition: dict) -> dict:
        return {
            "noise": definition["noise"],
            "xz_scale": 1.0,
            "y_scale": 1.0,
            "octaves": {
                "firstOctave": definition["first_octave"],
                "amplitudes": definition["amplitudes"],
            },
        }

    def depth(self, x: int, z: int) -> int:
        noise = self.surface.sample(x, 0, z)
        jitter = Xoroshiro(position_seed(x, 0, z) ^ self.root[0], self.root[1]).next_double()
        return int(noise * 2.75 + 3.0 + jitter * 0.25)

    def secondary_at(self, x: int, z: int) -> float:
        return float(self.secondary.sample(x, 0, z))

    def condition(self, condition: dict, context: dict) -> bool:
        kind = condition["type"]
        if kind == "minecraft:biome":
            return context["biome"] in condition["biome_is"]
        if kind == "minecraft:y_above":
            y = context["y"] + (context["stone_above"] if condition["add_stone_depth"] else 0)
            return y >= context["min_y"] + condition["anchor"]["above_bottom"] + (
                context["depth"] * condition["surface_depth_multiplier"]
            )
        if kind == "minecraft:stone_depth":
            stone = context["stone_below"] if condition["surface_type"] == "ceiling" else context["stone_above"]
            surface = context["depth"] if condition["add_surface_depth"] else 0
            span = condition["secondary_depth_range"]
            secondary = 0 if span == 0 else int(((context["secondary"] + 1.0) / 2.0) * span)
            return stone <= 1 + condition["offset"] + surface + secondary
        if kind == "minecraft:not":
            return not self.condition(condition["invert"], context)
        raise ValueError(kind)

    def material(self, node: dict, context: dict) -> str | None:
        kind = node["type"]
        if kind == "minecraft:block":
            state = node["result_state"]
            properties = state.get("properties") or {}
            inner = ",".join(f"{key}={properties[key]}" for key in sorted(properties))
            return f"{state['id']}[{inner}]" if inner else state["id"]
        if kind == "minecraft:sequence":
            for child in node["sequence"]:
                answer = self.material(child, context)
                if answer is not None:
                    return answer
            return None
        if kind == "minecraft:condition":
            if self.condition(node["if_true"], context):
                return self.material(node["then_run"], context)
            return None
        raise ValueError(kind)

    def context(self, x: int, y: int, z: int, stone_above: int = 1, stone_below: int = 1) -> dict:
        return {
            "biome": BIOMES[biome_index(self.zoom.quart_at_block([x, y, z]), self.seed)],
            "y": y,
            "depth": self.depth(x, z),
            "stone_above": stone_above,
            "stone_below": stone_below,
            "secondary": self.secondary_at(x, z),
            "min_y": 0,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", nargs=2, type=int, metavar=("X", "Z"))
    parser.add_argument("--surface", nargs=2, type=int, metavar=("X", "Z"))
    parser.add_argument("--seed", type=int, default=20261105)
    args = parser.parse_args()
    if args.probe is None and args.surface is None:
        parser.error("--probe X Z or --surface X Z is required")
    contract = json.loads(SNAPSHOT.read_text())
    deferred = contract["deferred"]
    floor_noise = NormalNoise(deferred["the_bumblezone:floor noise"], args.seed)
    ceiling_noise = NormalNoise(deferred["the_bumblezone:ceiling noise"], args.seed)
    floor_gradient = contract["floor_gradient"]
    ceiling_gradient = contract["ceiling_gradient"]
    clamp = contract["final_density_clamp"]
    x, z = args.probe if args.probe is not None else args.surface
    biome = BiomeFunction(contract["biome_function"]).sample(x, z, args.seed)

    # The noise is sampled once per y; the density is evaluated twice: the
    # jar's full sum (with the biome term) and the noise-only view the
    # differential uses.
    samples = []
    for y in range(contract["noise"]["min_y"], contract["noise"]["min_y"] + contract["noise"]["height"]):
        floor = gradient(floor_gradient, y) + floor_noise.sample(x, y, z)
        ceiling = gradient(ceiling_gradient, y) + ceiling_noise.sample(x, y, z)
        base = (
            gradient(contract["floor_final"], y)
            + gradient(contract["ceiling_final"], y)
            + gradient(contract["coast"], y)
            + max(floor, ceiling)
        )
        samples.append(
            (
                min(clamp["max"], max(clamp["min"], base + biome)),
                min(clamp["max"], max(clamp["min"], base)),
            )
        )

    def runs(which: int) -> tuple[int, int]:
        floor_top = contract["noise"]["min_y"] - 1
        for y, pair in enumerate(samples):
            if pair[which] > 0.0:
                floor_top = y
            else:
                break
        ceiling_bottom = contract["noise"]["min_y"] + contract["noise"]["height"]
        for y in range(len(samples) - 1, -1, -1):
            if samples[y][which] > 0.0:
                ceiling_bottom = y
            else:
                break
        return floor_top, ceiling_bottom

    with_biome = runs(0)
    noise_only = runs(1)
    print(f"seed {args.seed} column ({x},{z}): floor_top {with_biome[0]} ceiling_bottom {with_biome[1]}")
    print(f"  noise-only: floor_top {noise_only[0]} ceiling_bottom {noise_only[1]}")
    print(f"  biome term: {biome!r}")
    top = with_biome[0]
    if top + 1 < len(samples):
        print(f"floor density {top}->{top + 1}: {samples[top][0]!r} -> {samples[top + 1][0]!r}")
    bottom = with_biome[1]
    if 0 < bottom < len(samples):
        print(
            f"ceiling density {bottom - 1}->{bottom}: "
            f"{samples[bottom - 1][0]!r} -> {samples[bottom][0]!r}"
        )
    if args.surface is not None:
        surface = SurfaceSystem(args.seed, json.loads(SURFACE_SNAPSHOT.read_text()))
        top_context = surface.context(x, top, z)
        # The material worker scans a column from the top down and calls
        # update_y(above, y - bottom + 1, ...) (material_stage.rs): at a
        # ceiling run's bottom face `above` is the whole contiguous solid run
        # above it (including the face) and the block below is not solid, so
        # stone_below is 1. A floor-type stone_depth condition still reads
        # stone_above there, which is why the face is not the porous variant.
        bottom_context = surface.context(
            x, bottom, z, stone_above=len(samples) - bottom, stone_below=1
        )
        print(
            f"  surface: depth {top_context['depth']} secondary {top_context['secondary']!r}"
        )
        print(
            f"  floor top {top} biome {top_context['biome']} -> "
            f"{surface.material(surface.rule, top_context)}"
        )
        print(
            f"  ceiling bottom {bottom} biome {bottom_context['biome']} -> "
            f"{surface.material(surface.rule, bottom_context)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
