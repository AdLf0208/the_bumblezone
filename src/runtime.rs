//! The Bumblezone's pure slice-1 data contract: registered ids and the values of
//! the jar's `dimension_type`. No `mod_api` types live here — only the numbers
//! the typed glue in `lib.rs` hands to `Registrar`.
//!
//! Evidence: `tools/dimension_contract.json`, authored from
//! `data/the_bumblezone/dimension{,_type}/the_bumblezone.json` and the constant
//! pool of `BzDimension.class` by `tools/carry.py`; no jar byte is packaged.
//!
//! Slice 0.1.2 adds the nine biome files' mob spawner lists as compiled values
//! (`src/spawner_data.rs`, generated from `tools/spawner_contract.json`) and a
//! parsed readout. The 26.3 game decodes them from the authored biome JSON.

#[path = "attribute_data.rs"]
mod attribute_data;
#[path = "feature_data.rs"]
mod feature_data;
#[path = "loot_data.rs"]
mod loot_data;
#[path = "recipe_data.rs"]
mod recipe_data;
#[path = "spawner_data.rs"]
mod spawner_data;
#[path = "structure_data.rs"]
mod structure_data;
#[cfg(test)]
#[path = "surface_data.rs"]
mod surface_data;
#[path = "tag_data.rs"]
mod tag_data;

/// The dimension id, namespaced by the registrar from the short name
/// `the_bumblezone` (the package owns that namespace).
pub const DIMENSION_ID: &str = "the_bumblezone:the_bumblezone";
/// The Java name in `data/the_bumblezone/dimension/the_bumblezone.json`.
pub const CHUNK_GENERATOR_ID: &str = "the_bumblezone:chunk_generator";
/// The Java name in that dimension's `biome_source` object.
pub const BIOME_SOURCE_ID: &str = "the_bumblezone:biome_source";
/// The `settings` id the dimension file names.
pub const NOISE_SETTINGS_ID: &str = "the_bumblezone:bz_noise_settings";

/// The nine biomes of the artefact's `data/the_bumblezone/worldgen/biome/`,
/// in the order of its `tags/worldgen/biome/the_bumblezone.json`. They are
/// authored as 26.3-shape JSON by `tools/gen_biomes.py` from the values in
/// `tools/biome_contract.json` (no jar byte is carried). The registered source
/// answers these instead of four vanilla stand-ins.
pub const BIOMES: [&str; 9] = [
    "the_bumblezone:hive_pillar",
    "the_bumblezone:hive_wall",
    "the_bumblezone:pollinated_fields",
    "the_bumblezone:pollinated_pillar",
    "the_bumblezone:sugar_water_floor",
    "the_bumblezone:crystal_canyon",
    "the_bumblezone:floral_meadow",
    "the_bumblezone:howling_constructs",
    "the_bumblezone:bumbling_beepartments",
];

/// The seven `BzBiomeSource` layer classes, named from the artefact's
/// `BzBiomeSource.class` constant pool (read as strings, no decompilation).
/// The deterministic selector below composes their behaviour in the same
/// order: base → pillar → scale → blob → pollinated pillar → pollinated
/// fields → merge. It is a clean-room behavioural shape, not a Java port.
pub const LAYER_FAMILIES: [&str; 7] = [
    "BzBiomeLayer",
    "BzBiomePillarLayer",
    "BzBiomeScaleLayer",
    "BzBiomeBlobLayer",
    "BzBiomePollinatedPillarLayer",
    "BzBiomePollinatedFieldsLayer",
    "BzBiomeMergeLayer",
];

/// One spawn entry from a biome's `spawners` object (jar values, authored as
/// data). `min_count`/`max_count` become the 26.3 range count
/// `{"min_inclusive":…, "max_inclusive":…}`, so neither bound is lost.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct SpawnEntry {
    pub entity: &'static str,
    pub weight: u32,
    pub min_count: u32,
    pub max_count: u32,
}

/// One biome's non-empty categories: `(category, entries)`.
pub type SpawnCategories = [(&'static str, &'static [SpawnEntry])];
/// The compiled value contract: `(biome id, its categories)` for nine biomes.
pub type SpawnTable = [(&'static str, &'static SpawnCategories)];

/// One spawn-cost entry from a biome's `spawn_costs` object (jar values,
/// authored as data). 26.3 reads it inside the `natural_mob_spawns` argument;
/// the values are the jar's per-entity energy budget and charge.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct SpawnCost {
    pub entity: &'static str,
    pub energy_budget: f64,
    pub charge: f64,
}

/// The eight spawn categories of the 26.3 `natural_mob_spawns` attribute, in
/// the artefact's own key order.
pub const SPAWN_CATEGORIES: [&str; 8] = [
    "ambient",
    "axolotls",
    "creature",
    "misc",
    "monster",
    "underground_water_creature",
    "water_ambient",
    "water_creature",
];

/// The jar's `dimension_type` values, field for field where the SDK has a field.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
#[must_use]
pub struct DimensionValues {
    pub min_y: i32,
    pub height: i32,
    pub logical_height: i32,
    pub ambient_light: f32,
    pub has_skylight: bool,
    pub has_ceiling: bool,
    pub coordinate_scale: f64,
    pub monster_spawn_block_light_limit: i32,
    pub monster_spawn_light_level: (i32, i32),
    pub fixed_time: i32,
    pub can_start_raid: bool,
    pub respawn_anchor_works: bool,
    pub piglins_zombify: bool,
    pub bed_works: bool,
    pub ultrawarm: bool,
}

/// The values transcribed from `data/the_bumblezone/dimension_type/the_bumblezone.json`.
/// The jar's `has_raids: false` and `piglin_safe: true` are stored as their SDK
/// inverses (`can_start_raid`, `piglins_zombify`); the unit test asserts both.
pub fn dimension_values() -> DimensionValues {
    DimensionValues {
        min_y: 0,
        height: 256,
        logical_height: 256,
        ambient_light: 0.15,
        has_skylight: false,
        has_ceiling: true,
        coordinate_scale: 4.0,
        monster_spawn_block_light_limit: 12,
        monster_spawn_light_level: (11, 11),
        fixed_time: 6000,
        can_start_raid: false,
        respawn_anchor_works: false,
        piglins_zombify: false,
        bed_works: true,
        ultrawarm: false,
    }
}

/// The jar's `bz_noise_settings` noise block: the terrain spans y 0..256.
pub const TERRAIN_MIN_Y: i32 = 0;
/// The noise block's height (`min_y + height` is the first y outside it).
pub const TERRAIN_HEIGHT: i32 = 256;
/// The noise settings' `default_block`: what the noise fill writes where the
/// density is positive. The surface rule (a vanilla stage this port does not
/// ask for) would repaint the top few blocks; without it the fill is this block.
pub const TERRAIN_DEFAULT_BLOCK: &str = "minecraft:honeycomb_block";

/// One `y_clamped_gradient` of the jar's density functions: the value runs
/// linearly from `from_value` at `from_y` to `to_value` at `to_y` and is
/// clamped to those ends outside the range (vanilla `YClampedGradient`).
#[derive(Clone, Copy, Debug, PartialEq)]
#[must_use]
pub struct Gradient {
    pub from_y: i32,
    pub to_y: i32,
    pub from_value: f64,
    pub to_value: f64,
}

impl Gradient {
    /// The gradient at `y`, clamped to its declared ends.
    pub fn sample(self, y: i32) -> f64 {
        if y <= self.from_y {
            return self.from_value;
        }
        if y >= self.to_y {
            return self.to_value;
        }
        let t = f64::from(y - self.from_y) / f64::from(self.to_y - self.from_y);
        self.from_value + (self.to_value - self.from_value) * t
    }
}

// The y_clamped_gradient rows of the jar's density functions, values only
// (tools/terrain_contract.json is the checked-in snapshot; --check re-reads the
// jar and these constants).
pub const FLOOR_FINAL: Gradient = Gradient {
    from_y: 8,
    to_y: 38,
    from_value: 0.6,
    to_value: -0.5,
};
pub const CEILING_FINAL: Gradient = Gradient {
    from_y: 230,
    to_y: 248,
    from_value: -0.35,
    to_value: 1.0,
};
pub const COAST: Gradient = Gradient {
    from_y: 39,
    to_y: 50,
    from_value: 0.65,
    to_value: 0.0,
};
pub const FLOOR: Gradient = Gradient {
    from_y: 15,
    to_y: 135,
    from_value: 1.0,
    to_value: -2.0,
};
pub const CEILING: Gradient = Gradient {
    from_y: 95,
    to_y: 240,
    from_value: -2.0,
    to_value: 1.0,
};
/// `final_density`'s `clamp` bounds.
pub const FINAL_DENSITY_MIN: f64 = -0.0825;
pub const FINAL_DENSITY_MAX: f64 = 0.05;

/// The y-only skeleton of the jar's `final_density`: every pure-y term summed
/// and clamped exactly as the density function declares, with both noises and
/// the biome-function term read as 0. `tools/terrain_contract.json` records
/// them; the noise layer and the biome function below are measured against
/// this view.
#[cfg(test)]
pub fn final_density_y_only(y: i32) -> f64 {
    clamped_terms(y, FLOOR.sample(y).max(CEILING.sample(y)), 0.0)
}

/// The clamped sum of the pure-y terms, the taller floor/ceiling value and the
/// biome-function term.
fn clamped_terms(y: i32, taller: f64, biome_term: f64) -> f64 {
    let y_only = FLOOR_FINAL.sample(y) + CEILING_FINAL.sample(y) + COAST.sample(y);
    (y_only + biome_term + taller).clamp(FINAL_DENSITY_MIN, FINAL_DENSITY_MAX)
}

// ----- the two noise terms of final_density (vanilla NormalNoise) -----

/// One `minecraft:noise` term of `final_density`: the octave configuration of
/// its `worldgen/noise/<id>.json` and the input scales its density function
/// applies. Values only: `tools/terrain_contract.json` is the checked snapshot.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct NoiseSpec {
    /// The noise's resource id: vanilla derives every lattice seed from it.
    pub id: &'static str,
    /// The density function's horizontal and vertical input scales.
    pub xz_scale: f64,
    pub y_scale: f64,
    /// The lowest octave's exponent (vanilla `NoiseParameters.firstOctave`).
    pub first_octave: i32,
    /// The per-octave amplitudes, from the lowest octave up.
    pub amplitudes: &'static [f64],
}

/// The `the_bumblezone:floor` noise (the jar's `worldgen/noise/floor.json`).
pub const FLOOR_NOISE: NoiseSpec = NoiseSpec {
    id: "the_bumblezone:floor",
    xz_scale: 0.66,
    y_scale: 0.2,
    first_octave: -5,
    amplitudes: &[1.0, 0.5, 0.75, 0.5, 1.0, 1.0],
};

/// The `the_bumblezone:ceiling` noise: the same octaves under its own id.
pub const CEILING_NOISE: NoiseSpec = NoiseSpec {
    id: "the_bumblezone:ceiling",
    xz_scale: 0.66,
    y_scale: 0.2,
    first_octave: -5,
    amplitudes: &[1.0, 0.5, 0.75, 0.5, 1.0, 1.0],
};

/// One octave's standard deviation vanilla normalises a noise's amplitude to.
const TARGET_DEVIATION: f64 = 0.270_224_783_124_521_1;

/// The frequency ratio between an octave's two lattices (vanilla `NormalNoise`).
const INPUT_FACTOR: f64 = 1.018_126_888_217_522_7;

/// The 128-bit seed vanilla derives from a resource id: MD5 of its bytes, the
/// digest's two halves as big-endian words (vanilla `RandomSupport.seedFromHashOf`).
fn name_seed(name: &str) -> [u64; 2] {
    let digest = md5(name.as_bytes());
    [
        u64::from_be_bytes(digest[..8].try_into().expect("an 8-byte half")),
        u64::from_be_bytes(digest[8..].try_into().expect("an 8-byte half")),
    ]
}

/// The per-round left rotations of MD5 (RFC 1321 §3.4).
const MD5_SHIFT: [[u32; 4]; 4] = [
    [7, 12, 17, 22],
    [5, 9, 14, 20],
    [4, 11, 16, 23],
    [6, 10, 15, 21],
];

/// MD5's sine-derived constants, `floor(abs(sin(i)) * 2^32)` (RFC 1321 §3.4).
const MD5_SINE: [u32; 64] = [
    0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee, 0xf57c0faf, 0x4787c62a, 0xa8304613, 0xfd469501,
    0x698098d8, 0x8b44f7af, 0xffff5bb1, 0x895cd7be, 0x6b901122, 0xfd987193, 0xa679438e, 0x49b40821,
    0xf61e2562, 0xc040b340, 0x265e5a51, 0xe9b6c7aa, 0xd62f105d, 0x02441453, 0xd8a1e681, 0xe7d3fbc8,
    0x21e1cde6, 0xc33707d6, 0xf4d50d87, 0x455a14ed, 0xa9e3e905, 0xfcefa3f8, 0x676f02d9, 0x8d2a4c8a,
    0xfffa3942, 0x8771f681, 0x6d9d6122, 0xfde5380c, 0xa4beea44, 0x4bdecfa9, 0xf6bb4b60, 0xbebfbc70,
    0x289b7ec6, 0xeaa127fa, 0xd4ef3085, 0x04881d05, 0xd9d4d039, 0xe6db99e5, 0x1fa27cf8, 0xc4ac5665,
    0xf4292244, 0x432aff97, 0xab9423a7, 0xfc93a039, 0x655b59c3, 0x8f0ccc92, 0xffeff47d, 0x85845dd1,
    0x6fa87e4f, 0xfe2ce6e0, 0xa3014314, 0x4e0811a1, 0xf7537e82, 0xbd3af235, 0x2ad7d2bb, 0xeb86d391,
];

/// MD5 (RFC 1321) of `input`. A pure seed transform, not a security function:
/// vanilla hashes a resource id into its two state words this way.
fn md5(input: &[u8]) -> [u8; 16] {
    let mut state: [u32; 4] = [0x6745_2301, 0xefcd_ab89, 0x98ba_dcfe, 0x1032_5476];
    let bit_len = (input.len() as u64).wrapping_mul(8);
    let mut padded = input.to_vec();
    padded.push(0x80);
    while padded.len() % 64 != 56 {
        padded.push(0);
    }
    padded.extend_from_slice(&bit_len.to_le_bytes());
    let (blocks, _) = padded.as_chunks::<64>();
    for block in blocks {
        let words: [u32; 16] = std::array::from_fn(|i| {
            u32::from_le_bytes(block[i * 4..i * 4 + 4].try_into().expect("a 4-byte word"))
        });
        let [mut a, mut b, mut c, mut d] = state;
        for (round, sine) in MD5_SINE.iter().enumerate() {
            let (mix, word) = match round / 16 {
                0 => ((b & c) | (!b & d), round),
                1 => ((d & b) | (!d & c), (5 * round + 1) % 16),
                2 => (b ^ c ^ d, (3 * round + 5) % 16),
                _ => (c ^ (b | !d), (7 * round) % 16),
            };
            let rotated = a
                .wrapping_add(mix)
                .wrapping_add(*sine)
                .wrapping_add(words[word])
                .rotate_left(MD5_SHIFT[round / 16][round % 4]);
            (a, b, c, d) = (d, b.wrapping_add(rotated), b, c);
        }
        for (slot, value) in state.iter_mut().zip([a, b, c, d]) {
            *slot = slot.wrapping_add(value);
        }
    }
    std::array::from_fn(|i| state[i / 4].to_le_bytes()[i % 4])
}

/// The worldgen random vanilla seeds a noise's lattices from
/// (`Xoroshiro128++`), reduced to the draws a noise needs.
#[derive(Clone, Debug)]
struct Xoroshiro {
    lo: u64,
    hi: u64,
}

impl Xoroshiro {
    const GOLDEN_RATIO: u64 = 0x9e37_79b9_7f4a_7c15;
    const SILVER_RATIO: u64 = 0x6a09_e667_f3bc_c909;

    /// The stream a level seed opens (vanilla `XoroshiroRandomSource`).
    fn new(seed: i64) -> Self {
        let lo = (seed as u64) ^ Self::SILVER_RATIO;
        Self::from_state(
            mix_stafford13(lo),
            mix_stafford13(lo.wrapping_add(Self::GOLDEN_RATIO)),
        )
    }

    /// A stream from its two state words; the all-zero state is replaced by
    /// the default (vanilla refuses it).
    fn from_state(lo: u64, hi: u64) -> Self {
        if lo | hi == 0 {
            Self {
                lo: Self::GOLDEN_RATIO,
                hi: Self::SILVER_RATIO,
            }
        } else {
            Self { lo, hi }
        }
    }

    /// One 64-bit draw (`Xoroshiro128++`).
    fn next_long(&mut self) -> u64 {
        let lo = self.lo;
        let hi = self.hi ^ lo;
        let result = lo.wrapping_add(self.hi).rotate_left(17).wrapping_add(lo);
        self.lo = lo.rotate_left(49) ^ hi ^ (hi << 21);
        self.hi = hi.rotate_left(28);
        result
    }

    /// The low 32 bits as a signed int (vanilla `nextInt`).
    fn next_int(&mut self) -> i32 {
        self.next_long() as i32
    }

    /// A uniform draw in `0..bound` (vanilla `nextInt(bound)`); `bound` is positive.
    fn next_int_bound(&mut self, bound: i32) -> i32 {
        debug_assert!(bound > 0, "bound must be positive: {bound}");
        let bound = bound as u32;
        let threshold = bound.wrapping_neg() % bound;
        loop {
            let product = u64::from(self.next_int() as u32) * u64::from(bound);
            if product as u32 >= threshold {
                return (product >> 32) as i32;
            }
        }
    }

    /// A uniform double in `[0, 1)` (vanilla `nextDouble`).
    fn next_double(&mut self) -> f64 {
        (self.next_long() >> 11) as f64 * (1.0 / 9_007_199_254_740_992.0)
    }
}

/// The Stafford 13 mixer vanilla expands a 64-bit seed with.
fn mix_stafford13(mut value: u64) -> u64 {
    value = (value ^ (value >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
    value = (value ^ (value >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
    value ^ (value >> 31)
}

/// Vanilla's 16 Perlin gradient directions, indexed by `perm & 15`.
const GRADIENTS: [[f32; 3]; 16] = [
    [1.0, 1.0, 0.0],
    [-1.0, 1.0, 0.0],
    [1.0, -1.0, 0.0],
    [-1.0, -1.0, 0.0],
    [1.0, 0.0, 1.0],
    [-1.0, 0.0, 1.0],
    [1.0, 0.0, -1.0],
    [-1.0, 0.0, -1.0],
    [0.0, 1.0, 1.0],
    [0.0, -1.0, 1.0],
    [0.0, 1.0, -1.0],
    [0.0, -1.0, -1.0],
    [1.0, 1.0, 0.0],
    [0.0, -1.0, 1.0],
    [-1.0, 1.0, 0.0],
    [0.0, -1.0, -1.0],
];

/// One improved-noise lattice of a normal noise (vanilla `ImprovedNoise`):
/// a permutation table and three offsets drawn from its own seeded stream.
struct Lattice {
    offsets: [f64; 3],
    /// The 256 entries with `perm[0]` mirrored at 256, so a corner lookup
    /// never wraps by hand.
    perm: [u8; 257],
}

impl Lattice {
    /// The lattice a positional stream seeds: three offsets, then the
    /// Fisher-Yates shuffle of the permutation (vanilla `ImprovedNoise`).
    fn new(random: &mut Xoroshiro) -> Self {
        let offsets = std::array::from_fn(|_| random.next_double() * 256.0);
        let mut perm = [0u8; 257];
        for (index, slot) in perm.iter_mut().take(256).enumerate() {
            *slot = index as u8;
        }
        for index in 0..256 {
            let other = index + random.next_int_bound((256 - index) as i32) as usize;
            perm.swap(index, other);
        }
        perm[256] = perm[0];
        Self { offsets, perm }
    }

    /// The lattice at `(x, y, z)` (vanilla `ImprovedNoise.noise`): eight corner
    /// gradient dots of the point inside its cell, faded and trilinearly mixed.
    fn sample(&self, x: f64, y: f64, z: f64) -> f32 {
        let shifted = [
            wrap(x) + self.offsets[0],
            wrap(y) + self.offsets[1],
            wrap(z) + self.offsets[2],
        ];
        let cell = shifted.map(|value| value.floor() as i32);
        let dx = (shifted[0] - f64::from(cell[0])) as f32;
        let dy = (shifted[1] - f64::from(cell[1])) as f32;
        let dz = (shifted[2] - f64::from(cell[2])) as f32;
        let (dx1, dy1, dz1) = (dx - 1.0, dy - 1.0, dz - 1.0);
        let column = (cell[0] & 255) as usize;
        let p = i32::from(self.perm[column]);
        let q = i32::from(self.perm[column + 1]);
        let y0 = (p.wrapping_add(cell[1]) & 255) as usize;
        let y1 = (q.wrapping_add(cell[1]) & 255) as usize;
        let rows = [
            self.perm[y0],
            self.perm[y1],
            self.perm[y0 + 1],
            self.perm[y1 + 1],
        ];
        let gradients: [usize; 8] = std::array::from_fn(|corner| {
            let z = (i32::from(rows[corner & 3]).wrapping_add(cell[2]) & 255) as usize;
            usize::from(self.perm[z + usize::from(corner >= 4)] & 15)
        });
        let mut values = [0.0f32; 8];
        for (corner, value) in values.iter_mut().enumerate() {
            let gradient = GRADIENTS[gradients[corner]];
            let offset_x = if corner & 1 == 0 { dx } else { dx1 };
            let offset_y = if corner & 2 == 0 { dy } else { dy1 };
            let offset_z = if corner & 4 == 0 { dz } else { dz1 };
            *value = gradient[0] * offset_x + gradient[1] * offset_y + gradient[2] * offset_z;
        }
        lerp3([smoothstep(dx), smoothstep(dy), smoothstep(dz)], values)
    }
}

/// Vanilla's periodic coordinate reduction (`Mth.wrap`), with the far-lands
/// flag off: the input is folded into one 2^25-wide period.
fn wrap(value: f64) -> f64 {
    const PERIOD: f64 = 33_554_432.0;
    let half = f64::from_bits(16_777_216.0_f64.to_bits() - 1);
    if (-half..half).contains(&value) {
        value
    } else {
        value - (value / PERIOD + 0.5).floor() * PERIOD
    }
}

/// Vanilla's quintic fade `6t^5 - 15t^4 + 10t^3`.
fn smoothstep(value: f32) -> f32 {
    value * value * value * (value * (value * 6.0 - 15.0) + 10.0)
}

fn lerp(delta: f32, start: f32, end: f32) -> f32 {
    start + delta * (end - start)
}

fn lerp2(a: f32, b: f32, values: [f32; 4]) -> f32 {
    lerp(
        b,
        lerp(a, values[0], values[1]),
        lerp(a, values[2], values[3]),
    )
}

fn lerp3(fade: [f32; 3], values: [f32; 8]) -> f32 {
    lerp(
        fade[2],
        lerp2(
            fade[0],
            fade[1],
            [values[0], values[1], values[2], values[3]],
        ),
        lerp2(
            fade[0],
            fade[1],
            [values[4], values[5], values[6], values[7]],
        ),
    )
}

/// One octave layer: a lattice sampled at a frequency, scaled by its share of
/// the noise's amplitude.
struct NoiseLayer {
    lattice: Lattice,
    frequency: f64,
    amplitude: f32,
}

/// Vanilla's `NormalNoise`: the octave sum a `minecraft:noise` density term
/// samples, seeded from the level seed and the noise's resource id.
pub struct NormalNoise {
    /// The summed lattice layers, in the order vanilla adds them.
    layers: Vec<NoiseLayer>,
    xz_scale: f64,
    y_scale: f64,
}

impl NormalNoise {
    /// The noise `spec` describes for a level seed, seeded as vanilla seeds
    /// it: the level seed opens a positional stream, the noise id hashes into
    /// its state, and each octave lattice is named `octave_<index>`.
    pub fn new(spec: NoiseSpec, seed: i64) -> Self {
        let mut stream = Xoroshiro::new(seed);
        let root = [stream.next_long(), stream.next_long()];
        let [name_lo, name_hi] = name_seed(spec.id);
        let mut random = Xoroshiro::from_state(root[0] ^ name_lo, root[1] ^ name_hi);
        let first = [random.next_long(), random.next_long()];
        let second = [random.next_long(), random.next_long()];
        let octaves = octave_amplitudes(spec);
        let sum_abs = compensated_sum(octaves.iter().map(|(_, _, amplitude)| amplitude.abs()));
        let variance: f64 = octaves
            .iter()
            .map(|(_, _, amplitude)| (TARGET_DEVIATION * amplitude.abs()).powi(2))
            .sum();
        let normalization = (sum_abs / 3.0) / (variance.sqrt() * std::f64::consts::SQRT_2);
        let mut layers = Vec::with_capacity(octaves.len() * 2);
        for (index, frequency, amplitude) in octaves {
            let name = format!("octave_{index}");
            let [octave_lo, octave_hi] = name_seed(&name);
            let scaled = (normalization * amplitude) as f32;
            let mut first_stream =
                Xoroshiro::from_state(first[0] ^ octave_lo, first[1] ^ octave_hi);
            layers.push(NoiseLayer {
                lattice: Lattice::new(&mut first_stream),
                frequency,
                amplitude: scaled,
            });
            let mut second_stream =
                Xoroshiro::from_state(second[0] ^ octave_lo, second[1] ^ octave_hi);
            layers.push(NoiseLayer {
                lattice: Lattice::new(&mut second_stream),
                frequency: frequency * INPUT_FACTOR,
                amplitude: scaled,
            });
        }
        Self {
            layers,
            xz_scale: spec.xz_scale,
            y_scale: spec.y_scale,
        }
    }

    /// The noise at block `(x, y, z)`: every layer's lattice at its scaled,
    /// frequency-multiplied input, summed in vanilla's order as f32.
    pub fn sample(&self, x: i32, y: i32, z: i32) -> f64 {
        let x = f64::from(x) * self.xz_scale;
        let y = f64::from(y) * self.y_scale;
        let z = f64::from(z) * self.xz_scale;
        let mut value = 0.0f32;
        for layer in &self.layers {
            let frequency = layer.frequency;
            let sample = layer
                .lattice
                .sample(x * frequency, y * frequency, z * frequency);
            value += layer.amplitude * sample;
        }
        f64::from(value)
    }
}

/// The non-silent octaves of `spec` as `(octave index, frequency, amplitude)`,
/// with vanilla's octave-count amplitude normalisation applied.
fn octave_amplitudes(spec: NoiseSpec) -> Vec<(i32, f64, f64)> {
    let count = spec.amplitudes.len() as i32;
    let mut frequency = 2f64.powi(spec.first_octave);
    let mut amplitude = 2f64.powi(count - 1) / (2f64.powi(count) - 1.0);
    let mut octaves = Vec::new();
    for (index, multiplier) in spec.amplitudes.iter().enumerate() {
        if *multiplier != 0.0 {
            let octave = spec.first_octave + index as i32;
            octaves.push((octave, frequency, amplitude * multiplier));
        }
        frequency *= 2.0;
        amplitude *= 0.5;
    }
    octaves
}

/// Java `DoubleStream.sum`: compensated summation, so the normalisation sees
/// the same left-to-right sum vanilla computes.
fn compensated_sum(values: impl Iterator<Item = f64>) -> f64 {
    let (mut sum, mut correction, mut simple) = (0.0, 0.0, 0.0);
    for value in values {
        let adjusted = value - correction;
        let next = sum + adjusted;
        correction = (next - sum) - adjusted;
        sum = next;
        simple += value;
    }
    let result = sum - correction;
    if result.is_nan() && simple.is_infinite() {
        simple
    } else {
        result
    }
}

/// Both `minecraft:noise` terms of `final_density`, seeded once per level.
pub struct TerrainNoise {
    floor: NormalNoise,
    ceiling: NormalNoise,
}

impl TerrainNoise {
    /// The two noises for a level seed.
    pub fn new(seed: i64) -> Self {
        Self {
            floor: NormalNoise::new(FLOOR_NOISE, seed),
            ceiling: NormalNoise::new(CEILING_NOISE, seed),
        }
    }
}

/// The jar's `final_density` at one block: the pure-y terms, the taller of the
/// floor and ceiling gradients (each moved by its own noise) and the
/// biome-function term, clamped as the density function declares. Positive
/// means solid.
pub fn final_density(x: i32, y: i32, z: i32, noise: &TerrainNoise, biome_term: f64) -> f64 {
    let floor = FLOOR.sample(y) + noise.floor.sample(x, y, z);
    let ceiling = CEILING.sample(y) + noise.ceiling.sample(x, y, z);
    clamped_terms(y, floor.max(ceiling), biome_term)
}

/// The solid runs of one block column: the floor run from the bottom of the
/// noise block and the ceiling run from its top, each ending at the first
/// non-positive density (the same two-run shape the y-only skeleton has, now
/// moved per column by the two noises and the biome-function term).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ColumnTerrain {
    /// The last solid y of the floor run, or `TERRAIN_MIN_Y - 1` when empty.
    pub floor_top: i32,
    /// The first solid y of the ceiling run, or the first y above the noise
    /// block when empty.
    pub ceiling_bottom: i32,
}

impl ColumnTerrain {
    /// The two run boundaries at block column `(x, z)` for a biome term.
    #[must_use]
    pub fn at(x: i32, z: i32, noise: &TerrainNoise, biome_term: f64) -> Self {
        let top = TERRAIN_MIN_Y + TERRAIN_HEIGHT;
        let mut floor_top = TERRAIN_MIN_Y - 1;
        let mut y = TERRAIN_MIN_Y;
        while y < top && final_density(x, y, z, noise, biome_term) > 0.0 {
            floor_top = y;
            y += 1;
        }
        let mut ceiling_bottom = top;
        let mut y = top - 1;
        while y >= TERRAIN_MIN_Y && final_density(x, y, z, noise, biome_term) > 0.0 {
            ceiling_bottom = y;
            y -= 1;
        }
        Self {
            floor_top,
            ceiling_bottom,
        }
    }

    /// Whether the terrain writes its block at `y`.
    #[must_use]
    pub fn solid(self, y: i32) -> bool {
        y <= self.floor_top || y >= self.ceiling_bottom
    }
}

// ----- the biome-function term of final_density (the Java BiomeInfluencedNoiseSampler) -----

/// One biome's terrain influence (the Java `BzBiomeHeightRegistry.BiomeTerrain`):
/// a depth and the weight modifier the 5x5 average blends its neighbours with.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct BiomeTerrain {
    /// The biome's depth offset, in the Java registry's units.
    pub depth: f32,
    /// How strongly a neighbour is blended toward the centre biome's depth.
    pub weight_modifier: f32,
}

/// The nine carried biomes' terrain influence, in [`BIOMES`] order. The values
/// are the upstream `BzBiomeHeightRegistry` table: the jar's biome JSONs carry
/// no depth/scale at 1.21, while its `BzBiomeHeightRegistry.class` constant
/// pool carries the same float constants (`tools/terrain_contract.py` checks
/// both the table and the pool).
pub const BIOME_TERRAIN: [BiomeTerrain; 9] = [
    BiomeTerrain {
        depth: 22.0,
        weight_modifier: 0.35,
    }, // hive_pillar
    BiomeTerrain {
        depth: 19.0,
        weight_modifier: 0.25,
    }, // hive_wall
    BiomeTerrain {
        depth: 5.4,
        weight_modifier: 0.9,
    }, // pollinated_fields
    BiomeTerrain {
        depth: 22.5,
        weight_modifier: 0.05,
    }, // pollinated_pillar
    BiomeTerrain {
        depth: -3.7,
        weight_modifier: 0.75,
    }, // sugar_water_floor
    BiomeTerrain {
        depth: 0.0,
        weight_modifier: 0.75,
    }, // crystal_canyon
    BiomeTerrain {
        depth: 0.2,
        weight_modifier: 0.75,
    }, // floral_meadow
    BiomeTerrain {
        depth: 0.18,
        weight_modifier: 0.78,
    }, // howling_constructs
    BiomeTerrain {
        depth: 18.5,
        weight_modifier: 0.225,
    }, // bumbling_beepartments
];

/// The Java registry's fallback for a biome it has no row for (unreachable
/// here: the carried source answers only the nine biomes).
pub const BIOME_TERRAIN_DEFAULT: BiomeTerrain = BiomeTerrain {
    depth: 4.0,
    weight_modifier: 1.0,
};

/// The half-width of the Java sampler's weighted biome-depth window (`RADIUS`).
const BIOME_INFLUENCE_RADIUS: i32 = 2;
/// The divisor the Java sampler applies to its weighted depth sum.
const BIOME_INFLUENCE_DIVISOR: f32 = 60.0;

/// One biome's terrain influence, or the Java fallback for an unknown biome.
fn biome_terrain(index: u16) -> BiomeTerrain {
    BIOME_TERRAIN
        .get(usize::from(index))
        .copied()
        .unwrap_or(BIOME_TERRAIN_DEFAULT)
}

/// One cell's weight in the 5x5 window: the Java table's
/// `10 / sqrt(x² + z² + 0.2) / 22`, in f32. The weights are not normalised
/// (they sum to 7.0187...), so the sampler's 60 divisor scales that sum down.
fn biome_weight(x_offset: i32, z_offset: i32) -> f32 {
    let distance_squared = (x_offset * x_offset + z_offset * z_offset) as f32;
    (10.0 / (distance_squared + 0.2).sqrt()) / 22.0
}

/// The Java `the_bumblezone:biome_function` density term at block column
/// `(x, z)`: the 5x5 window of biome depths around the column's quart cell,
/// each weighted by [`biome_weight`] and blended toward the centre biome by
/// its weight modifier, divided by 60. The port's own [`biome_index`] answers
/// the biome at a quart, so the term follows the carried biome model.
#[must_use]
pub fn biome_function(x: i32, z: i32, seed: i64) -> f64 {
    let quart = [x >> 2, 40, z >> 2];
    let center = biome_terrain(biome_index(quart, seed));
    let mut total = 0.0f32;
    for x_offset in -BIOME_INFLUENCE_RADIUS..=BIOME_INFLUENCE_RADIUS {
        for z_offset in -BIOME_INFLUENCE_RADIUS..=BIOME_INFLUENCE_RADIUS {
            let cell = [quart[0] + x_offset, quart[1], quart[2] + z_offset];
            let mut depth = biome_terrain(biome_index(cell, seed)).depth;
            let weight = biome_weight(x_offset, z_offset);
            if depth != center.depth {
                depth += center.weight_modifier * (center.depth - depth);
            }
            total += depth * weight;
        }
    }
    f64::from(total / BIOME_INFLUENCE_DIVISOR)
}

// Index groups the artefact's biome tags select from (see biome_contract.json).
const PILLARS: [u16; 2] = [0, 3]; // tags/worldgen/biome/pillars.json
const BLOBS: [u16; 3] = [5, 0, 1]; // blob_biomes.json + the hive_wall filler
const RARE_BLOBS: [u16; 3] = [6, 7, 8]; // rare_blob_biomes.json
const POLLINATED: [u16; 2] = [3, 2]; // tags/worldgen/biome/pollinated.json
const SUGAR_WATER: u16 = 4; // tags/worldgen/biome/sugar_water.json

// Independent salts keep each layer's random field uncorrelated. Values are
// arbitrary odd 64-bit constants; only their distinctness matters.
const SALT_BASE: u64 = 0x9E37_79B9_7F4A_7C15;
const SALT_PILLAR: u64 = 0xBF58_476D_1CE4_E5B9;
const SALT_BLOB: u64 = 0x94D0_49BB_1331_11EB;
const SALT_FIELD: u64 = 0xD1B5_4A32_D192_ED03;
const SALT_SUGAR: u64 = 0x27D4_EB2F_165A_4507;
const SALT_RARE: u64 = 0x5851_F42D_4C95_7F2D;

/// A stable hash of one layer's cell and seed. SplitMix-style mixing gives a
/// well-distributed field without any dependency (R9 forbids one).
fn cell_hash(cell: [i32; 3], seed: i64, salt: u64) -> u64 {
    let mut hash = (seed as u64) ^ salt;
    for (axis, coordinate) in cell.iter().enumerate() {
        hash = hash.wrapping_mul(SALT_BASE)
            ^ ((*coordinate as u64)
                .wrapping_add(axis as u64)
                .wrapping_mul(SALT_PILLAR));
    }
    // SplitMix64 finalizer: avalanches the low bits so `% 100` and `% group`
    // are uniform for neighbouring cells instead of inheriting their pattern.
    hash ^= hash >> 30;
    hash = hash.wrapping_mul(SALT_PILLAR);
    hash ^= hash >> 27;
    hash = hash.wrapping_mul(SALT_BLOB);
    hash ^ (hash >> 31)
}

/// Pick one index from a layer's tag group, deterministic for a cell and seed.
fn pick(group: &[u16], quart: [i32; 3], seed: i64, salt: u64) -> u16 {
    group[usize::try_from(cell_hash(quart, seed, salt) % group.len() as u64)
        .expect("a modulo by a non-empty group fits usize")]
}

/// The biome index a quart cell gets from the registered source. Each branch
/// is one `BzBiomeSource` layer family, composed in the jar's order and settled
/// by the merge layer's priority. Pure and stateless, so a seed and cell always
/// answer the same biome; no game handle reaches this function.
#[must_use]
pub fn biome_index(quart: [i32; 3], seed: i64) -> u16 {
    let [x, y, z] = quart;
    // BzBiomePollinatedFieldsLayer: broad, flat fields.
    if cell_hash([x >> 5, 0, z >> 5], seed, SALT_FIELD) % 100 < 22 {
        return POLLINATED[1];
    }
    // BzBiomeBlobLayer: its rare blobs are a sparser, larger overlay.
    if cell_hash([x >> 4, y >> 3, z >> 4], seed, SALT_RARE) % 100 < 12 {
        return pick(&RARE_BLOBS, quart, seed, SALT_RARE ^ SALT_BASE);
    }
    let blob = cell_hash([x >> 3, y >> 2, z >> 3], seed, SALT_BLOB);
    if blob % 100 < 24 {
        return pick(&BLOBS, quart, seed, SALT_PILLAR);
    }
    // BzBiomePillarLayer, zoomed by BzBiomeScaleLayer; pollinated pillars split off.
    let pillar = cell_hash([x >> 2, y >> 3, z >> 2], seed, SALT_PILLAR);
    if pillar % 100 < 32 {
        return if pillar.is_multiple_of(3) {
            pick(&POLLINATED, quart, seed, SALT_FIELD)
        } else {
            pick(&PILLARS, quart, seed, SALT_BLOB)
        };
    }
    // Sugar-water floor, low in the column.
    if cell_hash([x >> 2, y, z >> 2], seed, SALT_SUGAR) % 100 < 18 {
        return SUGAR_WATER;
    }
    // BzBiomeLayer base: the dimension's main biome dominates.
    PILLARS[0]
}

/// The spawner readout for one biome, from the compiled value contract. Each
/// non-empty category prints its name, summed weight and entry count. The
/// fail-capable in-game leg parses those numbers from the game-side reply.
#[must_use]
pub fn spawners_line(biome: &str) -> String {
    let Some((_, categories)) = spawner_data::SPAWNERS.iter().find(|(id, _)| *id == biome) else {
        return format!("{biome} spawns: unknown biome");
    };
    let mut line = format!("{biome} spawns:");
    for category in SPAWN_CATEGORIES {
        if let Some((_, entries)) = categories.iter().find(|(name, _)| *name == category) {
            let weight: u32 = entries.iter().map(|entry| entry.weight).sum();
            line.push_str(&format!(
                " {category} weight={weight} ({} entries)",
                entries.len()
            ));
        }
    }
    line
}

/// Feature types this port can actually place today: the jar's
/// `beehive_beeswax_boundaries` (0.1.17), `carvable_wax_roads` (0.1.20),
/// `glistering_honey_crystal_ceiling_bands` (0.1.21),
/// `wax_and_stone_surface_bands` (0.1.22), `layered_block_surface`
/// (0.1.23), `pollinated_caves` (0.1.24), `web_wall` (0.1.25),
/// `sticky_honey_residue_feature` (0.1.26), `web_ceiling` (0.1.27),
/// `web_bridge` (0.1.28) and `honey_crystals_feature` (0.1.29), whose Java
/// bodies write only blocks the port carries (the boundary wax; the carving
/// wax and the vanilla dirt family; the glistering honey crystal and the
/// surface's filled porous honeycomb; the carving wax and the sugar-infused
/// stone/cobblestone; the layered pile of pollen and its suspicious variant;
/// the carved cave air, the pile of pollen and the filled porous shell; the
/// honey web and sticky honey residue; the sticky honey residue with its
/// random 3D cluster placement; the redstone honey web and honey web ceiling
/// strips; the honey web bridge and its sticky honey residue; the honey
/// crystal on its sturdy support). Every other configured feature the jar's
/// biomes reference needs a custom `FeatureType` whose Java body places blocks,
/// fluids, entities or NBT templates the port does not carry. The readout
/// prints the count of entries it carries.
pub const CARRIED_TYPES: [&str; 11] = [
    "the_bumblezone:beehive_beeswax_boundaries",
    "the_bumblezone:carvable_wax_roads",
    "the_bumblezone:glistering_honey_crystal_ceiling_bands",
    "the_bumblezone:wax_and_stone_surface_bands",
    "the_bumblezone:layered_block_surface",
    "the_bumblezone:pollinated_caves",
    "the_bumblezone:web_wall",
    "the_bumblezone:sticky_honey_residue_feature",
    "the_bumblezone:web_ceiling",
    "the_bumblezone:web_bridge",
    "the_bumblezone:honey_crystals_feature",
];

/// The boundary rows the jar's `beehive_beeswax_boundaries` feature writes, in
/// its draw order: the ceiling run top-down, then the floor run bottom-up, each
/// `(y, diff)` with `diff` the distance from the level edge the jar tests
/// (`maxY - y` for the ceiling, `y - minY` for the floor).
#[must_use]
pub fn wax_boundary_layers(min_y: i32, max_y: i32) -> Vec<(i32, i32)> {
    let mut rows = Vec::with_capacity(13);
    for y in (max_y - 5..=max_y).rev() {
        rows.push((y, max_y + 1 - y));
    }
    for y in min_y..=min_y + 6 {
        rows.push((y, y - min_y));
    }
    rows
}

/// The jar's per-row rule: `None` when a row is always filled (`diff <= 4`),
/// `Some(threshold)` when it fills only rows whose draw is above the threshold
/// (`(diff - 4) / 3f < nextFloat()`).
#[must_use]
pub fn wax_layer_threshold(diff: i32) -> Option<f32> {
    (diff > 4).then(|| (diff - 4) as f32 / 3.0)
}

/// The 26.4.1 block tag the port tests for the jar's 1.21.1
/// `BlockTags.DIRT`: 26.4 split the old dirt tag into `dirt`, `grass_blocks`,
/// `moss_blocks` and `mud`, and `substrate_overworld` merges those four.
pub const WAX_ROADS_DIRT_TAG: &str = "minecraft:substrate_overworld";

/// One carving the jar's `carvable_wax_roads` writes on its `carvable_wax`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum WaxRoadCarving {
    /// `carving=bricks`: `noise^2 < 0.0025f` (`|noise| < 0.05`).
    Bricks,
    /// `carving=flower`: `0.0025f <= noise^2 < 0.0125f`.
    Flower,
}

/// The jar's `carvable_wax_roads` z-skip: `Some(extra)` when
/// `|noise| - 0.12f > 0`, where the jar's `zSkipping` jumps `extra` columns
/// ahead (0 when the distance is below 0.4, so only the loop's own `z++`
/// moves); `None` when the column takes the carving bands instead.
#[must_use]
pub fn wax_road_z_skip(noise: f32) -> Option<i32> {
    let distance = f64::from(noise).abs() - f64::from(0.12_f32);
    if distance <= 0.0 {
        return None;
    }
    let step = if distance >= 0.85 {
        8
    } else if distance >= 0.75 {
        7
    } else if distance >= 0.7 {
        6
    } else if distance >= 0.65 {
        5
    } else if distance >= 0.6 {
        4
    } else if distance >= 0.55 {
        3
    } else if distance >= 0.5 {
        2
    } else if distance >= 0.4 {
        1
    } else {
        0
    };
    Some(step)
}

/// The jar's `carvable_wax_roads` band rule for one column's OpenSimplex2
/// draw: `None` when `|noise| - 0.12f > 0` (the z-skip branch) or when
/// `noise^2 >= 0.0125f`, else the carving the jar writes.
#[must_use]
pub fn wax_road_carving(noise: f32) -> Option<WaxRoadCarving> {
    let n = f64::from(noise);
    if n.abs() - f64::from(0.12_f32) > 0.0 {
        return None;
    }
    let final_noise = n * n;
    if final_noise < f64::from(0.0025_f32) {
        Some(WaxRoadCarving::Bricks)
    } else if final_noise < f64::from(0.0125_f32) {
        Some(WaxRoadCarving::Flower)
    } else {
        None
    }
}

/// One action of the jar's `glistering_honey_crystal_ceiling_bands` rule for
/// one column's OpenSimplex2 draw.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum GlisteringCeilingBand {
    /// `noise^2 < 0.0175f`: fill up to [`GLISTERING_BAND_HEIGHT`] filled porous
    /// honeycomb blocks upward from the ceiling bottom.
    Fill,
    /// `noise - 0.21f > 0`: the jar's `zSkipping` adds `extra` columns, then
    /// the loop's own `z++` moves one more.
    Skip(i32),
    /// Outside both bands: leave the column unchanged.
    None,
}

/// The jar's `fillUpward` cap: at most this many filled porous honeycomb
/// blocks from the ceiling bottom become glistering honey crystal.
pub const GLISTERING_BAND_HEIGHT: i32 = 7;

/// The jar's `glistering_honey_crystal_ceiling_bands` band rule for one
/// column's OpenSimplex2 draw: `noise - 0.21f > 0` is the `zSkipping` branch
/// (its distance thresholds 0.4..0.8 add 1..5 columns), else
/// `noise^2 < 0.0175f` fills the ceiling band, else the column is left alone.
#[must_use]
pub fn glistering_ceiling_band(noise: f32) -> GlisteringCeilingBand {
    let n = f64::from(noise);
    let distance = n - f64::from(0.21_f32);
    if distance > 0.0 {
        let step = if distance >= 0.8 {
            5
        } else if distance >= 0.7 {
            4
        } else if distance >= 0.6 {
            3
        } else if distance >= 0.5 {
            2
        } else if distance >= 0.4 {
            1
        } else {
            0
        };
        return GlisteringCeilingBand::Skip(step);
    }
    if n * n < f64::from(0.0175_f32) {
        GlisteringCeilingBand::Fill
    } else {
        GlisteringCeilingBand::None
    }
}

/// One block the jar's `wax_and_stone_surface_bands` writes at a surface cell.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum WaxStoneBand {
    /// `carvable_wax[carving=grate]`.
    WaxGrate,
    /// `carvable_wax[carving=bricks]`.
    WaxBricks,
    /// `the_bumblezone:sugar_infused_cobblestone`.
    SugarCobblestone,
    /// `the_bumblezone:sugar_infused_stone`.
    SugarStone,
}

/// The jar's `wax_and_stone_surface_bands` two-stage band rule for one
/// column's two OpenSimplex2F draws: `noise1^2` picks
/// `carvable_wax[carving=grate|bricks]` (`< 0.008f`, `< 0.023f`, and the
/// `> 0.3f` outer bands: `< 0.4f` bricks, `< 0.6f` grate, `< 0.7f` bricks);
/// otherwise `noise2^2` picks `sugar_infused_cobblestone|stone` (`< 0.01f`,
/// `< 0.04f`, and the same outer bands with stone at `< 0.4f`/`< 0.7f` and
/// cobblestone at `< 0.6f`). The jar widens its float constants to the double
/// the squares are compared against.
#[must_use]
pub fn wax_and_stone_band(noise1: f64, noise2: f64) -> Option<WaxStoneBand> {
    let final_noise = noise1 * noise1;
    if final_noise < 0.008_f32 as f64 {
        return Some(WaxStoneBand::WaxGrate);
    }
    if final_noise < 0.023_f32 as f64 {
        return Some(WaxStoneBand::WaxBricks);
    }
    if final_noise > 0.3_f32 as f64 {
        if final_noise < 0.4_f32 as f64 {
            return Some(WaxStoneBand::WaxBricks);
        }
        if final_noise < 0.6_f32 as f64 {
            return Some(WaxStoneBand::WaxGrate);
        }
        if final_noise < 0.7_f32 as f64 {
            return Some(WaxStoneBand::WaxBricks);
        }
    }
    let final_noise2 = noise2 * noise2;
    if final_noise2 < 0.01_f32 as f64 {
        return Some(WaxStoneBand::SugarCobblestone);
    }
    if final_noise2 < 0.04_f32 as f64 {
        return Some(WaxStoneBand::SugarStone);
    }
    if final_noise2 > 0.3_f32 as f64 {
        if final_noise2 < 0.4_f32 as f64 {
            return Some(WaxStoneBand::SugarStone);
        }
        if final_noise2 < 0.6_f32 as f64 {
            return Some(WaxStoneBand::SugarCobblestone);
        }
        if final_noise2 < 0.7_f32 as f64 {
            return Some(WaxStoneBand::SugarStone);
        }
    }
    None
}

/// The jar's `layered_block_surface` fuzz-into neighbour probes: the
/// horizontal directions in the jar's `Direction.Plane.HORIZONTAL` order
/// (north, east, south, west), each probed two blocks away.
pub const LAYERED_SURFACE_FUZZ_DIRECTIONS: [[i32; 2]; 4] = [[0, -2], [2, 0], [0, 2], [-2, 0]];

/// The jar's `layered_block_surface` noise scales: `xzScale = 0.035f`,
/// `yScale = 0.015f` (the Java int-to-float products widened to double).
pub const LAYERED_SURFACE_XZ_SCALE: f32 = 0.035;
pub const LAYERED_SURFACE_Y_SCALE: f32 = 0.015;

/// The jar's `layered_block_surface` noise draw for the top placed block:
/// `noise3_Classic(x * 0.035f, y * 0.015f + height, z * 0.035f)`, each
/// product computed in f32 as the jar's int-to-float promotion does.
#[must_use]
pub fn layered_surface_noise(noise: &OpenSimplex2f, x: i32, y: i32, z: i32, height: i32) -> f64 {
    let fx = (x as f32) * LAYERED_SURFACE_XZ_SCALE;
    let fy = (y as f32) * LAYERED_SURFACE_Y_SCALE + (height as f32);
    let fz = (z as f32) * LAYERED_SURFACE_XZ_SCALE;
    noise.noise3_classic(f64::from(fx), f64::from(fy), f64::from(fz))
}

/// The jar's `layered_block_surface` layer height from one noise draw:
/// `Math.max(1, (int)(((|noise| * 0.63D) + 0.4D) * 8D))`, clamped to 8.
#[must_use]
pub fn layered_surface_layer_height(noise: f64) -> i32 {
    let layer = ((noise.abs() * 0.63 + 0.4) * 8.0) as i32;
    layer.clamp(1, 8)
}

/// The jar's `lowerPile` adjustment: `Math.max(1, layerHeight / 2)`.
#[must_use]
pub fn layered_surface_lower_pile(layer_height: i32) -> i32 {
    (layer_height / 2).max(1)
}

/// Whether the jar's `layered_block_surface` draws the rare state at a height:
/// `height < configHeight || layerHeight == 8`.
#[must_use]
pub fn layered_surface_rare_eligible(height: i32, config_height: i32, layer_height: i32) -> bool {
    height < config_height || layer_height == 8
}

/// The carried biome tag members for `tag` (with or without its `#`), or
/// `None` when the tag is not one of the eight carried biome tags.
#[must_use]
pub fn biome_tag_members(tag: &str) -> Option<&'static [&'static str]> {
    let tag = tag_id(tag);
    tag_data::BIOME_TAGS
        .iter()
        .find(|row| row.tag == tag)
        .map(|row| row.members)
}

// ----- the jar's pollinated_caves feature rules -----

/// The jar's `pollinated_caves` noise scales: `noise3_Classic(x * 0.01D,
/// z * 0.01D, y * 0.0325D)`.
pub const POLLINATED_CAVES_XZ_SCALE: f64 = 0.01;
pub const POLLINATED_CAVES_Y_SCALE: f64 = 0.0325;

/// The second generator's seed offset: `new OpenSimplex2F(seed + 3451)`.
pub const POLLINATED_CAVES_SEED_OFFSET: i64 = 3451;

/// `noise1 >= 0.037D` leaves the cave branch (and `z` skips on these bands).
pub const POLLINATED_CAVES_NOISE_GATE: f64 = 0.037;
pub const POLLINATED_CAVES_SKIP_BAND_1: f64 = 0.2;
pub const POLLINATED_CAVES_SKIP_BAND_2: f64 = 0.4;
pub const POLLINATED_CAVES_SKIP_BAND_3: f64 = 0.6;

/// `finalNoise < 0.015f` carves; `finalNoise > 0.0105f` writes the filled
/// porous honeycomb shell when `(noise * 3) % 2 < 0.35D`. The jar compares the
/// double against the float literals widened to double.
pub const POLLINATED_CAVES_CAVE_LIMIT: f64 = 0.015_f32 as f64;
pub const POLLINATED_CAVES_SHELL_LIMIT: f64 = 0.0105_f32 as f64;
pub const POLLINATED_CAVES_SHELL_PHASE: f64 = 0.35;

/// The block tag the jar's `carve` refuses to cut (`BzTags.FORCE_CAVE_TO_NOT_CARVE`).
pub const FORCE_CAVE_TO_NOT_CARVE_TAG: &str =
    "the_bumblezone:worldgen_checks/force_cave_to_not_carve";

/// The jar's `Math.max((30f - y) / 90f, 0)` widened to double: the float
/// subtraction and division first, as the jar's float literals do.
#[must_use]
pub fn pollinated_caves_height_pressure(y_offset: i32) -> f64 {
    let pressure = (30.0_f32 - y_offset as f32) / 90.0_f32;
    f64::from(pressure.max(0.0_f32))
}

/// The jar's `finalNoise = noise1^2 + noise2^2 + heightPressure`.
#[must_use]
pub fn pollinated_caves_cave_value(noise1: f64, noise2: f64, y_offset: i32) -> f64 {
    noise1 * noise1 + noise2 * noise2 + pollinated_caves_height_pressure(y_offset)
}

/// The jar's z skip: `z += 6/4/2` on `>= 0.6/0.4/0.2`, else 0.
#[must_use]
pub fn pollinated_caves_dz_skip(value: f64) -> i32 {
    if value >= POLLINATED_CAVES_SKIP_BAND_3 {
        6
    } else if value >= POLLINATED_CAVES_SKIP_BAND_2 {
        4
    } else if value >= POLLINATED_CAVES_SKIP_BAND_1 {
        2
    } else {
        0
    }
}

/// The jar's pile layers: `(int) Math.max(Math.min((noise + 1D) * 3D, 8), 1)`.
#[must_use]
pub fn pollinated_caves_pile_layers(noise: f64) -> i32 {
    ((noise + 1.0) * 3.0).clamp(1.0, 8.0) as i32
}

/// The jar's cave clearance height:
/// `Math.abs((int)((noise * 1000) % 0.8D)) * 4 + 2`. In the carve branch
/// `noise < 0.037`, so the remainder is below 0.8 and the truncation is 0: the
/// jar clears 2 blocks above every pile.
#[must_use]
pub fn pollinated_caves_carve_height(noise: f64) -> i32 {
    (((noise * 1000.0) % 0.8) as i32).abs() * 4 + 2
}

/// The jar's filled porous shell phase: `(noise * 3) % 2 < 0.35D`.
#[must_use]
pub fn pollinated_caves_shell_phase(noise: f64) -> bool {
    (noise * 3.0) % 2.0 < POLLINATED_CAVES_SHELL_PHASE
}

/// The jar's all-air section skip: `y += 16 - (y % 16)` then the loop's own
/// `y++` (the next y offset the jar visits, which also skips the first block
/// of the following section).
#[must_use]
pub fn pollinated_caves_section_skip(y_offset: i32) -> i32 {
    y_offset + 16 - (y_offset % 16) + 1
}

/// The jar's noise draw for one cell: `noise3_Classic(x * 0.01, z * 0.01,
/// y * 0.0325)` (block coordinates in, the jar's argument order).
#[must_use]
pub fn pollinated_caves_noise(noise: &OpenSimplex2f, x: i32, y: i32, z: i32) -> f64 {
    noise.noise3_classic(
        f64::from(x) * POLLINATED_CAVES_XZ_SCALE,
        f64::from(z) * POLLINATED_CAVES_XZ_SCALE,
        f64::from(y) * POLLINATED_CAVES_Y_SCALE,
    )
}

// ----- the jar's web_ceiling feature rules -----

/// The jar's `web_ceiling` strip length base (`5 + nextInt(4)`).
pub const WEB_CEILING_LENGTH_BASE: i32 = 5;
/// The bound of the jar's `nextInt(4)` length draw (`5..=8`).
pub const WEB_CEILING_LENGTH_SPREAD: i32 = 4;

/// The jar's `WebCeiling.place` block choice for one downward strip cell.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum WebCeilingBlock {
    RedstoneHoneyWeb,
    HoneyWeb,
}

/// `nextBoolean() ? Direction.Axis.X : Direction.Axis.Z`: the random axis the
/// strip sets on every cell (`X` northsouth, `Z` eastwest).
#[must_use]
pub fn web_ceiling_axis(flag: bool) -> WebWallAxis {
    if flag { WebWallAxis::X } else { WebWallAxis::Z }
}

/// `5 + nextInt(4)`: the downward strip length (5..=8).
#[must_use]
pub fn web_ceiling_length(draw: i32) -> i32 {
    WEB_CEILING_LENGTH_BASE + draw
}

/// `(i > chosenLength / 2) ? HONEY_WEB : REDSTONE_HONEY_WEB`.
#[must_use]
pub fn web_ceiling_block(index: i32, length: i32) -> WebCeilingBlock {
    if index > length / 2 {
        WebCeilingBlock::HoneyWeb
    } else {
        WebCeilingBlock::RedstoneHoneyWeb
    }
}

// ----- the jar's web_bridge feature rules -----

/// The block tag the jar's `WebBridge` tests for its two end anchors
/// (`BzTags.WEB_BRIDGE_VALID_SURFACES`).
pub const WEB_BRIDGE_VALID_SURFACES_TAG: &str = "the_bumblezone:web_bridge/valid_surfaces";

/// The jar's west/east scan reach (`maxLength = 20`) and slope range
/// (`maxSlope = 30.0f`).
pub const WEB_BRIDGE_MAX_LENGTH: i32 = 20;
pub const WEB_BRIDGE_MAX_SLOPE: f32 = 30.0;
/// `0.36397022f`: the per-block slope increment (`tan(20°)`).
pub const WEB_BRIDGE_SLOPE_STEP: f32 = 0.36397022;
/// The jar's minimum bridge span (`absDx < 7` refuses).
pub const WEB_BRIDGE_MIN_LENGTH: i32 = 7;
/// `base = 3 + absDx / 10`.
pub const WEB_BRIDGE_BASE_OFFSET: i32 = 3;
pub const WEB_BRIDGE_BASE_DIVISOR: i32 = 10;
/// The three end arch rings (`ring = 1..=3`), the `4 - ring` horizontal step
/// and the `(base / 3) * (ring + 1)` half-height.
pub const WEB_BRIDGE_ARCH_RINGS: i32 = 3;
pub const WEB_BRIDGE_ARCH_REACH: i32 = 4;
pub const WEB_BRIDGE_ARCH_DIVISOR: i32 = 3;
/// The main-span width exponent and floor (`pow(x, 0.75D)` clamped to
/// `[0.4f as f64, 1.0]`).
pub const WEB_BRIDGE_WIDTH_EXPONENT: f64 = 0.75;
pub const WEB_BRIDGE_WIDTH_FLOOR: f64 = 0.4_f32 as f64;
/// The jar's sticky honey residue attempts per bridge cell (`k < 25`) with
/// `nextInt(5) - 2` offsets.
pub const WEB_BRIDGE_STICKY_ATTEMPTS: i32 = 25;
pub const WEB_BRIDGE_STICKY_SPREAD: i32 = 5;
pub const WEB_BRIDGE_STICKY_OFFSET: i32 = 2;

/// `Math.signum` for a finite float: `0.0` at zero (Rust's `f32::signum`
/// answers `1.0` at `+0.0`, unlike Java's `Math.signum(0.0f)`).
#[must_use]
fn java_signum(value: f32) -> f32 {
    if value > 0.0 {
        1.0
    } else if value < 0.0 {
        -1.0
    } else {
        0.0
    }
}

/// `(nextFloat() - 0.5f) * 2 * 30.0f`: the bridge's random slope (f32).
#[must_use]
pub fn web_bridge_slope(next_float: f32) -> f32 {
    (next_float - 0.5) * 2.0 * WEB_BRIDGE_MAX_SLOPE
}

/// `0.36397022f * (slope / 30.0f)`: the y offset added per eastward block (f32).
#[must_use]
pub fn web_bridge_slope_step(slope: f32) -> f32 {
    WEB_BRIDGE_SLOPE_STEP * (slope / WEB_BRIDGE_MAX_SLOPE)
}

/// One eastward scan step: `yOffset += step`; when `|yOffset| >= 1` subtract
/// `1 * signum(yOffset)` and move up by `(int)(1 * signum(yOffset))` of the
/// new offset. Returns `(yOffset, vertical move)`.
#[must_use]
pub fn web_bridge_y_offset_step(y_offset: f32, step: f32) -> (f32, i32) {
    let mut next = y_offset + step;
    let mut move_y = 0;
    if next.abs() >= 1.0 {
        next -= 1.0 * java_signum(next);
        move_y = (1.0_f32 * java_signum(next)) as i32;
    }
    (next, move_y)
}

/// `3 + absDx / 10`: the bridge's base width.
#[must_use]
pub fn web_bridge_base(abs_dx: i32) -> i32 {
    WEB_BRIDGE_BASE_OFFSET + abs_dx / WEB_BRIDGE_BASE_DIVISOR
}

/// `(base / 3) * (ring + 1)`: one end arch ring's half-height.
#[must_use]
pub fn web_bridge_arch_half_height(base: i32, ring: i32) -> i32 {
    (base / WEB_BRIDGE_ARCH_DIVISOR) * (ring + 1)
}

/// The horizontal offset of one arch ring from its anchor: `4 - ring` blocks
/// west of the start anchor (or east of the end anchor).
#[must_use]
pub fn web_bridge_arch_offset(ring: i32) -> i32 {
    WEB_BRIDGE_ARCH_REACH - ring
}

/// `(int)(base * min(max(pow(|half - i| / half, 0.75), 0.4f), 1.0))`: the main
/// span's half-width at index `i`.
#[must_use]
pub fn web_bridge_width(base: i32, half: i32, index: i32) -> i32 {
    let ratio = (half - index).abs() as f32 / half as f32;
    let factor = f64::from(ratio)
        .powf(WEB_BRIDGE_WIDTH_EXPONENT)
        .clamp(WEB_BRIDGE_WIDTH_FLOOR, 1.0);
    (f64::from(base) * factor) as i32
}

/// `(float)dy / (float)absDx`: the main span's per-block y step (f32).
#[must_use]
pub fn web_bridge_span_step(dy: i32, abs_dx: i32) -> f32 {
    dy as f32 / abs_dx as f32
}

/// `start.y + (int)yAcc - halfWidth`: the lowest y of one main-span column.
#[must_use]
pub fn web_bridge_column_y(start_y: i32, y_acc: f32, half_width: i32) -> i32 {
    start_y.wrapping_add(y_acc as i32).wrapping_sub(half_width)
}

/// `i == 0 || i == absDx || !validSpace`: whether one main-span cell runs the
/// jar's 25 sticky honey residue attempts.
#[must_use]
pub fn web_bridge_sticky_attempts(i: i32, abs_dx: i32, valid_space: bool) -> bool {
    i == 0 || i == abs_dx || !valid_space
}

// ----- the jar's honey_crystals_feature and random_3d_underground_chunk_placement rules -----

/// The jar's `Random3DUndergroundChunkPlacement`: the `count` IntProvider
/// bounds (`IntProvider.codec(0, 100000)`), the 8 centre attempts
/// (`nextInt(4) + 8` on x/z, `nextInt(253) + 1` on y) at a cave-air or water
/// cell, and the 181 (`0..=180`) offset draws of `nextInt(16)` in the jar's
/// swapped `(x, z, y)` argument order.
pub const RANDOM_3D_UNDERGROUND_COUNT_MAX: i32 = 100_000;
pub const RANDOM_3D_UNDERGROUND_CENTRE_ATTEMPTS: i32 = 8;
pub const RANDOM_3D_UNDERGROUND_CENTRE_SPREAD: i32 = 4;
pub const RANDOM_3D_UNDERGROUND_CENTRE_OFFSET: i32 = 8;
pub const RANDOM_3D_UNDERGROUND_Y_BOUND: i32 = 253;
pub const RANDOM_3D_UNDERGROUND_Y_OFFSET: i32 = 1;
pub const RANDOM_3D_UNDERGROUND_SPREAD: i32 = 16;
pub const RANDOM_3D_UNDERGROUND_MAX_OFFSET: i32 = 180;

/// The jar's offset draw `pos.offset(first, third, second)` over the three
/// `nextInt(16)` draws: the second and third draws are swapped on the way to
/// `(x, y, z)`.
#[must_use]
pub fn random_3d_underground_offset(first: i32, second: i32, third: i32) -> [i32; 3] {
    [first, third, second]
}

/// The jar's `HoneyCrystalFeature` origin gate: `minecraft:cave_air`, or the
/// exposed air branch, or water with an empty collision shape. The carried
/// world has no air-like blocks and the water branch is the carried
/// `minecraft:water`/waterlogged approximation, so the four booleans are the
/// whole rule here.
#[must_use]
pub fn honey_crystal_origin_allowed(
    is_cave_air: bool,
    exposed: bool,
    is_air: bool,
    is_water: bool,
) -> bool {
    is_cave_air || (exposed && is_air) || is_water
}

/// The jar's six-direction ±7 `minecraft:air` check distance for the
/// non-exposed `HoneyCrystalFeature` origin.
pub const HONEY_CRYSTAL_CHECK_DISTANCE: i32 = 7;

// ----- the jar's web_wall feature rules -----

/// The jar's `web_wall` scan radius (`maxDistance = 14`): one axis plane's
/// connected air space must stay within this Chebyshev distance of the chunk's
/// middle block.
pub const WEB_WALL_MAX_DISTANCE: i32 = 14;

/// The jar's sticky honey residue attempts per plane cell (`attempt < 12`) and
/// the offset spread (`nextInt(9) - 4` on each axis).
pub const WEB_WALL_STICKY_ATTEMPTS: i32 = 12;
pub const WEB_WALL_STICKY_SPREAD: i32 = 9;
pub const WEB_WALL_STICKY_OFFSET: i32 = 4;

/// `Direction.Axis` in the jar's `values()` order.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum WebWallAxis {
    X,
    Y,
    Z,
}

impl WebWallAxis {
    /// `Direction.Axis.values()`: X, Y, Z.
    pub const ALL: [Self; 3] = [Self::X, Self::Y, Self::Z];

    /// The `HoneyWeb` boolean property the jar sets for this axis.
    #[must_use]
    pub const fn property(self) -> &'static str {
        match self {
            Self::X => "northsouth",
            Self::Y => "updown",
            Self::Z => "eastwest",
        }
    }
}

/// The `HoneyWeb` property names in the order of [`web_wall_honey_props`]:
/// X's northsouth, Z's eastwest, Y's updown.
pub const WEB_WALL_HONEY_PROPERTIES: [&str; 3] = [
    WebWallAxis::X.property(),
    WebWallAxis::Z.property(),
    WebWallAxis::Y.property(),
];

/// The jar's `AXIS_TO_FACINGS` offsets, in the `ImmutableSet.of(...)` order.
#[must_use]
pub fn web_wall_facings(axis: WebWallAxis) -> [[i32; 3]; 4] {
    match axis {
        WebWallAxis::X => [[0, 0, -1], [0, 0, 1], [0, 1, 0], [0, -1, 0]],
        WebWallAxis::Z => [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]],
        WebWallAxis::Y => [[1, 0, 0], [-1, 0, 0], [0, 0, -1], [0, 0, 1]],
    }
}

/// The jar's `HoneyWeb` default state with one axis property set:
/// `(northsouth, eastwest, updown)`.
#[must_use]
pub fn web_wall_honey_props(axis: WebWallAxis) -> [bool; 3] {
    match axis {
        WebWallAxis::X => [true, false, false],
        WebWallAxis::Y => [false, false, true],
        WebWallAxis::Z => [false, true, false],
    }
}

/// One of the six `Direction` values in `Direction.values()` order.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum WebWallFace {
    Down,
    Up,
    North,
    South,
    West,
    East,
}

impl WebWallFace {
    /// `Direction.values()`: DOWN, UP, NORTH, SOUTH, WEST, EAST.
    pub const ALL: [Self; 6] = [
        Self::Down,
        Self::Up,
        Self::North,
        Self::South,
        Self::West,
        Self::East,
    ];

    /// `Direction.Plane.HORIZONTAL`: NORTH, EAST, SOUTH, WEST.
    pub const HORIZONTAL: [Self; 4] = [Self::North, Self::East, Self::South, Self::West];

    /// The face's unit offset.
    #[must_use]
    pub fn offset(self) -> [i32; 3] {
        match self {
            Self::Down => [0, -1, 0],
            Self::Up => [0, 1, 0],
            Self::North => [0, 0, -1],
            Self::South => [0, 0, 1],
            Self::West => [-1, 0, 0],
            Self::East => [1, 0, 0],
        }
    }

    /// The opposite face.
    #[must_use]
    pub fn opposite(self) -> Self {
        match self {
            Self::Down => Self::Up,
            Self::Up => Self::Down,
            Self::North => Self::South,
            Self::South => Self::North,
            Self::West => Self::East,
            Self::East => Self::West,
        }
    }

    /// The `StickyHoneyResidue` boolean property for this face.
    #[must_use]
    pub fn property(self) -> &'static str {
        match self {
            Self::Down => "down",
            Self::Up => "up",
            Self::North => "north",
            Self::South => "south",
            Self::West => "west",
            Self::East => "east",
        }
    }
}

/// Java `Vec3i.hashCode()` for a block position: `(y + z * 31) * 31 + x`,
/// wrapping as Java's 32-bit int arithmetic does.
#[must_use]
pub fn java_block_pos_hash(pos: [i32; 3]) -> i32 {
    pos[1]
        .wrapping_add(pos[2].wrapping_mul(31))
        .wrapping_mul(31)
        .wrapping_add(pos[0])
}

/// Java `HashMap.hash`: `h ^ (h >>> 16)` over the 32 bits.
fn java_hash_spread(hash: i32) -> u32 {
    let bits = hash as u32;
    bits ^ (bits >> 16)
}

/// The iteration order of a Java `HashSet<BlockPos>` holding `insertion` in
/// this insertion order: a `HashMap` with initial capacity 16 and load factor
/// 0.75, bucket order by the spread hash, insertion order within a bucket.
#[must_use]
pub fn java_hash_set_order(insertion: &[[i32; 3]]) -> Vec<[i32; 3]> {
    let mut buckets: Vec<Vec<[i32; 3]>> = Vec::new();
    let mut capacity = 0_usize;
    let mut threshold = 0_usize;
    let mut size = 0_usize;
    for &pos in insertion {
        if buckets.iter().any(|bucket| bucket.contains(&pos)) {
            continue;
        }
        if capacity == 0 {
            capacity = 16;
            threshold = 12;
            buckets = vec![Vec::new(); capacity];
        }
        let hash = java_hash_spread(java_block_pos_hash(pos));
        buckets[(hash as usize) & (capacity - 1)].push(pos);
        size += 1;
        if size > threshold {
            let old_capacity = capacity;
            let old = std::mem::take(&mut buckets);
            capacity = old_capacity * 2;
            threshold = capacity / 4 * 3;
            buckets = vec![Vec::new(); capacity];
            for (index, bucket) in old.into_iter().enumerate() {
                for key in bucket {
                    let hash = java_hash_spread(java_block_pos_hash(key));
                    let target = if (hash as usize & old_capacity) == 0 {
                        index
                    } else {
                        index + old_capacity
                    };
                    buckets[target].push(key);
                }
            }
        }
    }
    buckets.into_iter().flatten().collect()
}

// ----- the jar's random_3d_cluster_placement and sticky residue rules -----

/// The jar's `Random3DClusterPlacement` centre scan: 8 attempts of
/// `nextInt(4) + 8` on x/z and a y draw in 1..=253 when no `height_range`
/// is configured.
pub const RANDOM_3D_CLUSTER_CENTRE_ATTEMPTS: i32 = 8;
pub const RANDOM_3D_CLUSTER_CENTRE_SPREAD: i32 = 4;
pub const RANDOM_3D_CLUSTER_CENTRE_OFFSET: i32 = 8;
pub const RANDOM_3D_CLUSTER_DEFAULT_Y_BOUND: i32 = 253;
pub const RANDOM_3D_CLUSTER_DEFAULT_Y_OFFSET: i32 = 1;

/// The jar's offset box: a `maxRadius = 8` cube of `0..=8` offsets around the
/// centre, accepting only Manhattan distances `<= 12` and adding `+8` to
/// each offset. The acceptance chance is
/// `(maxRadius - (distance / 1.5f)) / maxRadius` in Java f32 arithmetic.
pub const RANDOM_3D_CLUSTER_MAX_RADIUS: i32 = 8;
pub const RANDOM_3D_CLUSTER_MANHATTAN_LIMIT: i32 = 12;
pub const RANDOM_3D_CLUSTER_DISTANCE_DIVISOR: f32 = 1.5;
pub const RANDOM_3D_CLUSTER_OFFSET: i32 = 8;

/// The jar's codec bounds: `count` is `IntProvider.codec(0, 100000)` and
/// `height_range` `IntProvider.codec(0, 256)`. The port's schema accepts the
/// constant integer `count` and the uniform `height_range` the carried
/// placed features use.
pub const RANDOM_3D_CLUSTER_COUNT_MAX: i32 = 100_000;
pub const RANDOM_3D_CLUSTER_HEIGHT_RANGE_MAX: i32 = 256;

/// The jar's offset acceptance chance for a Manhattan distance:
/// `(maxRadius - (distance / 1.5f)) / maxRadius` in f32, or `None` past the
/// `<= 12` gate (the jar short-circuits before drawing `nextFloat`).
#[must_use]
pub fn random_3d_cluster_chance(manhattan: i32) -> Option<f32> {
    if manhattan > RANDOM_3D_CLUSTER_MANHATTAN_LIMIT {
        return None;
    }
    let distance = manhattan as f32;
    let radius = RANDOM_3D_CLUSTER_MAX_RADIUS as f32;
    Some((radius - distance / RANDOM_3D_CLUSTER_DISTANCE_DIVISOR) / radius)
}

// ----- OpenSimplex2F noise3_Classic (the jar's wax_and_stone noise) -----
//
// The jar's `wax_and_stone_surface_bands` constructs K.jpg's `OpenSimplex2F`
// with the level seed and draws `noise3_Classic(x * 0.01, z * 0.01, 0)` and
// `noise3_Classic(x * -0.011, z * -0.011, 0)`. The tables and arithmetic below
// keep the reference's double order so the draws match the jar bit-for-bit
// (the unit test pins the JVM's double bit patterns).

const OS2F_PSIZE: usize = 2048;
const OS2F_PMASK: i32 = 2047;

#[rustfmt::skip]
const OS2F_GRAD3: [[f64; 3]; 48] = [
    [-72.97611190577304, -72.97611190577304, -32.80201376986577],
    [-72.97611190577304, -72.97611190577304, 32.80201376986577],
    [-101.23575520696082, -38.448924468736266, 0.0],
    [-38.448924468736266, -101.23575520696082, 0.0],
    [-72.97611190577304, -32.80201376986577, -72.97611190577304],
    [-72.97611190577304, 32.80201376986577, -72.97611190577304],
    [-38.448924468736266, 0.0, -101.23575520696082],
    [-101.23575520696082, 0.0, -38.448924468736266],
    [-72.97611190577304, -32.80201376986577, 72.97611190577304],
    [-72.97611190577304, 32.80201376986577, 72.97611190577304],
    [-101.23575520696082, 0.0, 38.448924468736266],
    [-38.448924468736266, 0.0, 101.23575520696082],
    [-72.97611190577304, 72.97611190577304, -32.80201376986577],
    [-72.97611190577304, 72.97611190577304, 32.80201376986577],
    [-38.448924468736266, 101.23575520696082, 0.0],
    [-101.23575520696082, 38.448924468736266, 0.0],
    [-32.80201376986577, -72.97611190577304, -72.97611190577304],
    [32.80201376986577, -72.97611190577304, -72.97611190577304],
    [0.0, -101.23575520696082, -38.448924468736266],
    [0.0, -38.448924468736266, -101.23575520696082],
    [-32.80201376986577, -72.97611190577304, 72.97611190577304],
    [32.80201376986577, -72.97611190577304, 72.97611190577304],
    [0.0, -38.448924468736266, 101.23575520696082],
    [0.0, -101.23575520696082, 38.448924468736266],
    [-32.80201376986577, 72.97611190577304, -72.97611190577304],
    [32.80201376986577, 72.97611190577304, -72.97611190577304],
    [0.0, 38.448924468736266, -101.23575520696082],
    [0.0, 101.23575520696082, -38.448924468736266],
    [-32.80201376986577, 72.97611190577304, 72.97611190577304],
    [32.80201376986577, 72.97611190577304, 72.97611190577304],
    [0.0, 101.23575520696082, 38.448924468736266],
    [0.0, 38.448924468736266, 101.23575520696082],
    [72.97611190577304, -72.97611190577304, -32.80201376986577],
    [72.97611190577304, -72.97611190577304, 32.80201376986577],
    [38.448924468736266, -101.23575520696082, 0.0],
    [101.23575520696082, -38.448924468736266, 0.0],
    [72.97611190577304, -32.80201376986577, -72.97611190577304],
    [72.97611190577304, 32.80201376986577, -72.97611190577304],
    [101.23575520696082, 0.0, -38.448924468736266],
    [38.448924468736266, 0.0, -101.23575520696082],
    [72.97611190577304, -32.80201376986577, 72.97611190577304],
    [72.97611190577304, 32.80201376986577, 72.97611190577304],
    [38.448924468736266, 0.0, 101.23575520696082],
    [101.23575520696082, 0.0, 38.448924468736266],
    [72.97611190577304, 72.97611190577304, -32.80201376986577],
    [72.97611190577304, 72.97611190577304, 32.80201376986577],
    [101.23575520696082, 38.448924468736266, 0.0],
    [38.448924468736266, 101.23575520696082, 0.0],
];

/// One `LatticePoint3D` of the reference's per-octant chain.
#[derive(Clone, Copy)]
struct Os2fLatticePoint {
    dxr: f64,
    dyr: f64,
    dzr: f64,
    xrv: i32,
    yrv: i32,
    zrv: i32,
    next_failure: Option<usize>,
    next_success: Option<usize>,
}

fn os2f_lattice_point(xrv: i32, yrv: i32, zrv: i32, lattice: i32) -> Os2fLatticePoint {
    let half = f64::from(lattice) * 0.5;
    Os2fLatticePoint {
        dxr: -f64::from(xrv) + half,
        dyr: -f64::from(yrv) + half,
        dzr: -f64::from(zrv) + half,
        xrv: xrv + lattice * 1024,
        yrv: yrv + lattice * 1024,
        zrv: zrv + lattice * 1024,
        next_failure: None,
        next_success: None,
    }
}

fn os2f_lookup(index: usize) -> [Os2fLatticePoint; 8] {
    let i1 = (index & 1) as i32;
    let j1 = ((index >> 1) & 1) as i32;
    let k1 = ((index >> 2) & 1) as i32;
    let i2 = i1 ^ 1;
    let j2 = j1 ^ 1;
    let k2 = k1 ^ 1;
    let mut nodes = [
        os2f_lattice_point(i1, j1, k1, 0),
        os2f_lattice_point(i1 + i2, j1 + j2, k1 + k2, 1),
        os2f_lattice_point(i1 ^ 1, j1, k1, 0),
        os2f_lattice_point(i1, j1 ^ 1, k1, 0),
        os2f_lattice_point(i1, j1, k1 ^ 1, 0),
        os2f_lattice_point(i1 + (i2 ^ 1), j1 + j2, k1 + k2, 1),
        os2f_lattice_point(i1 + i2, j1 + (j2 ^ 1), k1 + k2, 1),
        os2f_lattice_point(i1 + i2, j1 + j2, k1 + (k2 ^ 1), 1),
    ];
    let links = [
        (Some(1), Some(1)),
        (Some(2), Some(2)),
        (Some(3), Some(6)),
        (Some(4), Some(5)),
        (Some(5), Some(5)),
        (Some(6), None),
        (Some(7), None),
        (None, None),
    ];
    for (node, (failure, success)) in nodes.iter_mut().zip(links) {
        node.next_failure = failure;
        node.next_success = success;
    }
    nodes
}

fn os2f_fast_floor(x: f64) -> i32 {
    let xi = x as i32;
    if x < f64::from(xi) { xi - 1 } else { xi }
}

/// K.jpg's OpenSimplex2F instance (`new OpenSimplex2F(seed)`): the jar's
/// `wax_and_stone_surface_bands` draws `noise3_Classic` from this class.
pub struct OpenSimplex2f {
    perm: [u16; OS2F_PSIZE],
}

impl OpenSimplex2f {
    /// Build the permutation tables for `seed`.
    #[must_use]
    pub fn new(seed: i64) -> Self {
        let mut perm = [0_u16; OS2F_PSIZE];
        let mut source = [0_u16; OS2F_PSIZE];
        for (i, slot) in source.iter_mut().enumerate() {
            *slot = i as u16;
        }
        let mut state = seed;
        for i in (0..OS2F_PSIZE).rev() {
            state = state
                .wrapping_mul(6_364_136_223_846_793_005)
                .wrapping_add(1_442_695_040_888_963_407);
            let modulus = (i + 1) as i64;
            let mut r = (state.wrapping_add(31) % modulus) as i32;
            if r < 0 {
                r += i as i32 + 1;
            }
            let r = r as usize;
            perm[i] = source[r];
            source[r] = source[i];
        }
        Self { perm }
    }

    /// `OpenSimplex2F.noise3_Classic(x, y, z)`.
    #[must_use]
    pub fn noise3_classic(&self, x: f64, y: f64, z: f64) -> f64 {
        let r = (2.0 / 3.0) * (x + y + z);
        self.noise3_bcc(r - x, r - y, r - z)
    }

    fn noise3_bcc(&self, xr: f64, yr: f64, zr: f64) -> f64 {
        let xrb = os2f_fast_floor(xr);
        let yrb = os2f_fast_floor(yr);
        let zrb = os2f_fast_floor(zr);
        let xri = xr - f64::from(xrb);
        let yri = yr - f64::from(yrb);
        let zri = zr - f64::from(zrb);
        let xht = (xri + 0.5) as i32;
        let yht = (yri + 0.5) as i32;
        let zht = (zri + 0.5) as i32;
        let index = (xht | (yht << 1) | (zht << 2)) as usize;
        let nodes = os2f_lookup(index);
        let mut value = 0.0_f64;
        let mut next = Some(0_usize);
        while let Some(at) = next {
            let c = nodes[at];
            let dxr = xri + c.dxr;
            let dyr = yri + c.dyr;
            let dzr = zri + c.dzr;
            let mut attn = 0.5 - dxr * dxr - dyr * dyr - dzr * dzr;
            if attn < 0.0 {
                next = c.next_failure;
            } else {
                let px = (xrb + c.xrv) & OS2F_PMASK;
                let py = (yrb + c.yrv) & OS2F_PMASK;
                let pz = (zrb + c.zrv) & OS2F_PMASK;
                let first = self.perm[px as usize] as usize;
                let second = self.perm[first ^ py as usize] as usize;
                let third = self.perm[second ^ pz as usize] as usize;
                let grad = OS2F_GRAD3[third % 48];
                let extrapolation = grad[0] * dxr + grad[1] * dyr + grad[2] * dzr;
                attn *= attn;
                value += attn * attn * extrapolation;
                next = c.next_success;
            }
        }
        value
    }
}

// ----- OpenSimplex2 noise3_ImproveXZ (the jar's third-party noise) -----
//
// The jar's `carvable_wax_roads` feature calls K.jpg's public-domain
// OpenSimplex2 `noise3_ImproveXZ(seed, x * 0.02225, 0, z * 0.02225)`. The
// reference evaluates the lattice in f32 after the double rotation; these
// constants and the arithmetic below keep that order so the draws match the
// reference bit-for-bit (the unit test pins reference bit patterns).

const OS_PRIME_X: i64 = 0x5205_402b_9270_c86f;
const OS_PRIME_Y: i64 = 0x598c_d327_0038_17b5;
const OS_PRIME_Z: i64 = 0x5bcc_226e_9fa0_bacb;
const OS_HASH_MULTIPLIER: i64 = 0x53a3_f72d_eec5_46f5;
const OS_SEED_FLIP_3D: i64 = -0x52d5_47b2_e96e_d629;
const OS_ROOT3OVER3: f64 = 0.577_350_269_189_626;
const OS_ROTATE_3D_ORTHOGONALIZER: f64 = -0.211_324_865_405_187_13;
const OS_RSQUARED_3D: f32 = 0.6;

#[rustfmt::skip]
const OS_GRADIENTS_3D: [[f32; 4]; 48] = [
    [27.914557, 27.914557, -12.547307, 0.0],
    [27.914557, 27.914557, 12.547307, 0.0],
    [38.724335, 14.707342, 0.0, 0.0],
    [14.707342, 38.724335, 0.0, 0.0],
    [-27.914557, 27.914557, -12.547307, 0.0],
    [-27.914557, 27.914557, 12.547307, 0.0],
    [-14.707342, 38.724335, 0.0, 0.0],
    [-38.724335, 14.707342, 0.0, 0.0],
    [-12.547307, -27.914557, -27.914557, 0.0],
    [12.547307, -27.914557, -27.914557, 0.0],
    [0.0, -38.724335, -14.707342, 0.0],
    [0.0, -14.707342, -38.724335, 0.0],
    [-12.547307, -27.914557, 27.914557, 0.0],
    [12.547307, -27.914557, 27.914557, 0.0],
    [0.0, -14.707342, 38.724335, 0.0],
    [0.0, -38.724335, 14.707342, 0.0],
    [-27.914557, -27.914557, -12.547307, 0.0],
    [-27.914557, -27.914557, 12.547307, 0.0],
    [-38.724335, -14.707342, 0.0, 0.0],
    [-14.707342, -38.724335, 0.0, 0.0],
    [-27.914557, -12.547307, -27.914557, 0.0],
    [-27.914557, 12.547307, -27.914557, 0.0],
    [-14.707342, 0.0, -38.724335, 0.0],
    [-38.724335, 0.0, -14.707342, 0.0],
    [-27.914557, -12.547307, 27.914557, 0.0],
    [-27.914557, 12.547307, 27.914557, 0.0],
    [-38.724335, 0.0, 14.707342, 0.0],
    [-14.707342, 0.0, 38.724335, 0.0],
    [-12.547307, 27.914557, -27.914557, 0.0],
    [12.547307, 27.914557, -27.914557, 0.0],
    [0.0, 14.707342, -38.724335, 0.0],
    [0.0, 38.724335, -14.707342, 0.0],
    [-12.547307, 27.914557, 27.914557, 0.0],
    [12.547307, 27.914557, 27.914557, 0.0],
    [0.0, 38.724335, 14.707342, 0.0],
    [0.0, 14.707342, 38.724335, 0.0],
    [27.914557, -27.914557, -12.547307, 0.0],
    [27.914557, -27.914557, 12.547307, 0.0],
    [14.707342, -38.724335, 0.0, 0.0],
    [38.724335, -14.707342, 0.0, 0.0],
    [27.914557, -12.547307, -27.914557, 0.0],
    [27.914557, 12.547307, -27.914557, 0.0],
    [38.724335, 0.0, -14.707342, 0.0],
    [14.707342, 0.0, -38.724335, 0.0],
    [27.914557, -12.547307, 27.914557, 0.0],
    [27.914557, 12.547307, 27.914557, 0.0],
    [14.707342, 0.0, 38.724335, 0.0],
    [38.724335, 0.0, 14.707342, 0.0],
];

fn os_fast_round(x: f64) -> i32 {
    if x < 0.0 {
        (x - 0.5) as i32
    } else {
        (x + 0.5) as i32
    }
}

fn os_grad3(seed: i64, xrbp: i64, yrbp: i64, zrbp: i64, dx: f32, dy: f32, dz: f32) -> f32 {
    let mut hash = (seed ^ xrbp) ^ (yrbp ^ zrbp);
    hash = hash.wrapping_mul(OS_HASH_MULTIPLIER);
    hash ^= hash >> 58;
    // `(N_GRADS_3D - 1) << 2` = (256 - 1) * 4.
    let gi = hash as i32 & 1020;
    let gradient = OS_GRADIENTS_3D[(gi >> 2) as usize % OS_GRADIENTS_3D.len()];
    (gradient[0] * dx + gradient[1] * dy) + gradient[2] * dz
}

fn os_noise3_unrotated_base(seed: i64, xr: f64, yr: f64, zr: f64) -> f32 {
    let xrb = os_fast_round(xr);
    let yrb = os_fast_round(yr);
    let zrb = os_fast_round(zr);
    let mut xri = (xr - f64::from(xrb)) as f32;
    let mut yri = (yr - f64::from(yrb)) as f32;
    let mut zri = (zr - f64::from(zrb)) as f32;
    let mut x_nsign = (-1.0_f32 - xri) as i32 | 1;
    let mut y_nsign = (-1.0_f32 - yri) as i32 | 1;
    let mut z_nsign = (-1.0_f32 - zri) as i32 | 1;
    let mut ax0 = x_nsign as f32 * -xri;
    let mut ay0 = y_nsign as f32 * -yri;
    let mut az0 = z_nsign as f32 * -zri;
    let mut xrbp = i64::from(xrb).wrapping_mul(OS_PRIME_X);
    let mut yrbp = i64::from(yrb).wrapping_mul(OS_PRIME_Y);
    let mut zrbp = i64::from(zrb).wrapping_mul(OS_PRIME_Z);
    let mut value = 0.0_f32;
    let mut a = (OS_RSQUARED_3D - xri * xri) - (yri * yri + zri * zri);
    let mut seed = seed;
    let mut layer = 0_u8;
    loop {
        if a > 0.0 {
            let t = a * a;
            value += (t * t) * os_grad3(seed, xrbp, yrbp, zrbp, xri, yri, zri);
        }
        if ax0 >= ay0 && ax0 >= az0 {
            let mut b = a + ax0 + ax0;
            if b > 1.0 {
                b -= 1.0;
                let t = b * b;
                let g = os_grad3(
                    seed,
                    xrbp.wrapping_sub(i64::from(x_nsign).wrapping_mul(OS_PRIME_X)),
                    yrbp,
                    zrbp,
                    xri + x_nsign as f32,
                    yri,
                    zri,
                );
                value += (t * t) * g;
            }
        } else if ay0 > ax0 && ay0 >= az0 {
            let mut b = a + ay0 + ay0;
            if b > 1.0 {
                b -= 1.0;
                let t = b * b;
                let g = os_grad3(
                    seed,
                    xrbp,
                    yrbp.wrapping_sub(i64::from(y_nsign).wrapping_mul(OS_PRIME_Y)),
                    zrbp,
                    xri,
                    yri + y_nsign as f32,
                    zri,
                );
                value += (t * t) * g;
            }
        } else {
            let mut b = a + az0 + az0;
            if b > 1.0 {
                b -= 1.0;
                let t = b * b;
                let g = os_grad3(
                    seed,
                    xrbp,
                    yrbp,
                    zrbp.wrapping_sub(i64::from(z_nsign).wrapping_mul(OS_PRIME_Z)),
                    xri,
                    yri,
                    zri + z_nsign as f32,
                );
                value += (t * t) * g;
            }
        }
        if layer == 1 {
            break;
        }
        ax0 = 0.5 - ax0;
        ay0 = 0.5 - ay0;
        az0 = 0.5 - az0;
        xri = x_nsign as f32 * ax0;
        yri = y_nsign as f32 * ay0;
        zri = z_nsign as f32 * az0;
        a += (0.75 - ax0) - (ay0 + az0);
        xrbp = xrbp.wrapping_add(i64::from(x_nsign >> 1) & OS_PRIME_X);
        yrbp = yrbp.wrapping_add(i64::from(y_nsign >> 1) & OS_PRIME_Y);
        zrbp = zrbp.wrapping_add(i64::from(z_nsign >> 1) & OS_PRIME_Z);
        x_nsign = -x_nsign;
        y_nsign = -y_nsign;
        z_nsign = -z_nsign;
        seed ^= OS_SEED_FLIP_3D;
        layer += 1;
    }
    value
}

/// OpenSimplex2 `noise3_ImproveXZ(seed, x, y, z)`, the noise the jar's
/// `carvable_wax_roads` draws at `(x * 0.02225, 0, z * 0.02225)` and its
/// `glistering_honey_crystal_ceiling_bands` at `(x * 0.015, 0, z * 0.015)`.
/// The f32 arithmetic order matches the reference implementation bit-for-bit.
#[must_use]
pub fn open_simplex_noise3_improve_xz(seed: i64, x: f64, y: f64, z: f64) -> f32 {
    let xz = x + z;
    let s2 = xz * OS_ROTATE_3D_ORTHOGONALIZER;
    let yy = y * OS_ROOT3OVER3;
    let xr = x + s2 + yy;
    let zr = z + s2 + yy;
    let yr = xz * -OS_ROOT3OVER3 + yy;
    os_noise3_unrotated_base(seed, xr, yr, zr)
}

// ----- the world seed hash and the block-to-quart biome zoom -----

#[rustfmt::skip]
const SHA256_K: [u32; 64] = [
    0x428a_2f98, 0x7137_4491, 0xb5c0_fbcf, 0xe9b5_dba5, 0x3956_c25b, 0x59f1_11f1, 0x923f_82a4, 0xab1c_5ed5,
    0xd807_aa98, 0x1283_5b01, 0x2431_85be, 0x550c_7dc3, 0x72be_5d74, 0x80de_b1fe, 0x9bdc_06a7, 0xc19b_f174,
    0xe49b_69c1, 0xefbe_4786, 0x0fc1_9dc6, 0x240c_a1cc, 0x2de9_2c6f, 0x4a74_84aa, 0x5cb0_a9dc, 0x76f9_88da,
    0x983e_5152, 0xa831_c66d, 0xb003_27c8, 0xbf59_7fc7, 0xc6e0_0bf3, 0xd5a7_9147, 0x06ca_6351, 0x1429_2967,
    0x27b7_0a85, 0x2e1b_2138, 0x4d2c_6dfc, 0x5338_0d13, 0x650a_7354, 0x766a_0abb, 0x81c2_c92e, 0x9272_2c85,
    0xa2bf_e8a1, 0xa81a_664b, 0xc24b_8b70, 0xc76c_51a3, 0xd192_e819, 0xd699_0624, 0xf40e_3585, 0x106a_a070,
    0x19a4_c116, 0x1e37_6c08, 0x2748_774c, 0x34b0_bcb5, 0x391c_0cb3, 0x4ed8_aa4a, 0x5b9c_ca4f, 0x682e_6ff3,
    0x748f_82ee, 0x78a5_636f, 0x84c8_7814, 0x8cc7_0208, 0x90be_fffa, 0xa450_6ceb, 0xbef9_a3f7, 0xc671_78f2,
];

/// `horizon-core`'s `obfuscate_seed`: SHA-256 of the little-endian world seed,
/// its first eight digest bytes as a little-endian signed long. It is the seed
/// the block-to-quart biome zoom jitters with.
#[must_use]
pub fn obfuscate_seed(world_seed: i64) -> i64 {
    let bytes = world_seed.to_le_bytes();
    let mut w = [0_u32; 64];
    w[0] = u32::from_be_bytes([bytes[0], bytes[1], bytes[2], bytes[3]]);
    w[1] = u32::from_be_bytes([bytes[4], bytes[5], bytes[6], bytes[7]]);
    w[2] = 0x8000_0000;
    w[15] = 64;
    for i in 16..64 {
        let a = w[i - 15];
        let b = w[i - 2];
        let small0 = a.rotate_right(7) ^ a.rotate_right(18) ^ (a >> 3);
        let small1 = b.rotate_right(17) ^ b.rotate_right(19) ^ (b >> 10);
        w[i] = w[i - 16]
            .wrapping_add(small0)
            .wrapping_add(w[i - 7])
            .wrapping_add(small1);
    }
    let initial = [
        0x6a09_e667_u32,
        0xbb67_ae85,
        0x3c6e_f372,
        0xa54f_f53a,
        0x510e_527f,
        0x9b05_688c,
        0x1f83_d9ab,
        0x5be0_cd19,
    ];
    let [mut a, mut b, mut c, mut d, mut e, mut f, mut g, mut h] = initial;
    for i in 0..64 {
        let sum1 = e.rotate_right(6) ^ e.rotate_right(11) ^ e.rotate_right(25);
        let choice = (e & f) ^ (!e & g);
        let t1 = h
            .wrapping_add(sum1)
            .wrapping_add(choice)
            .wrapping_add(SHA256_K[i])
            .wrapping_add(w[i]);
        let sum0 = a.rotate_right(2) ^ a.rotate_right(13) ^ a.rotate_right(22);
        let majority = (a & b) ^ (a & c) ^ (b & c);
        let t2 = sum0.wrapping_add(majority);
        h = g;
        g = f;
        f = e;
        e = d.wrapping_add(t1);
        d = c;
        c = b;
        b = a;
        a = t1.wrapping_add(t2);
    }
    let first = a.wrapping_add(initial[0]).to_be_bytes();
    let second = b.wrapping_add(initial[1]).to_be_bytes();
    i64::from_le_bytes([
        first[0], first[1], first[2], first[3], second[0], second[1], second[2], second[3],
    ])
}

const ZOOM_A: i64 = 6364136223846793005;
const ZOOM_B: i64 = 1442695040888963407;

fn zoom_g(m: i64) -> i64 {
    m.wrapping_mul(m.wrapping_mul(ZOOM_A).wrapping_add(ZOOM_B))
}

fn zoom_fiddle(seed: i64) -> f64 {
    ((((seed >> 24) & 1023) as f64) / 1024.0 - 0.5) * 0.9
}

/// `horizon-core`'s `BiomeZoom::quart_at_block`: the jittered Voronoi quart
/// corner the game's block-to-quart biome zoom picks for `block` at
/// `world_seed`. The jar's `carvable_wax_roads` checks `getBiome(pos)` at
/// y 70 and `glistering_honey_crystal_ceiling_bands` at y 100; the port reads
/// the stored noise biome at this quart through `FeatureContext::noise_biome_is`,
/// the same cell the game's biome lookup resolves.
#[must_use]
pub fn zoomed_quart(block: [i32; 3], world_seed: i64) -> [i32; 3] {
    let seed = obfuscate_seed(world_seed);
    let shifted = block.map(|v| v.wrapping_sub(2));
    let base = shifted.map(|v| v >> 2);
    let fractions = shifted.map(|v| f64::from(v & 3) / 4.0);
    let coordinate = base.map(i64::from);
    let root = zoom_g(seed);
    let g0: [i64; 2] =
        std::array::from_fn(|x| zoom_g(root.wrapping_add(coordinate[0].wrapping_add(x as i64))));
    let g1: [[i64; 2]; 2] = std::array::from_fn(|x| {
        std::array::from_fn(|y| zoom_g(g0[x].wrapping_add(coordinate[1].wrapping_add(y as i64))))
    });
    let mut selected = 0_usize;
    let mut best = f64::INFINITY;
    for corner in 0..8_usize {
        let xi = (corner >> 2) & 1;
        let yi = (corner >> 1) & 1;
        let zi = corner & 1;
        let m2 = g1[xi][yi].wrapping_add(coordinate[2].wrapping_add(zi as i64));
        let m3 = zoom_g(m2).wrapping_add(coordinate[0].wrapping_add(xi as i64));
        let m4 = zoom_g(m3).wrapping_add(coordinate[1].wrapping_add(yi as i64));
        let m5 = zoom_g(m4).wrapping_add(coordinate[2].wrapping_add(zi as i64));
        let m6 = zoom_g(m5).wrapping_add(seed);
        let m7 = zoom_g(m6).wrapping_add(seed);
        let jitter = [zoom_fiddle(m5), zoom_fiddle(m6), zoom_fiddle(m7)];
        let dx = fractions[0] - xi as f64 + jitter[0];
        let dy = fractions[1] - yi as f64 + jitter[1];
        let dz = fractions[2] - zi as f64 + jitter[2];
        let distance = dz * dz + dy * dy + dx * dx;
        if best > distance {
            best = distance;
            selected = corner;
        }
    }
    [
        base[0].wrapping_add(((selected >> 2) & 1) as i32),
        base[1].wrapping_add(((selected >> 1) & 1) as i32),
        base[2].wrapping_add((selected & 1) as i32),
    ]
}

/// The feature readout for one biome, from the compiled value contract: the
/// jar's decoration-step entry count, the steps that hold entries, the carver
/// count, the distinct configured types (and how many are carried) and each
/// carried placed id with its step. The fail-capable in-game leg parses these
/// numbers from the game-side reply.
#[must_use]
pub fn features_line(biome: &str) -> String {
    let Some(list) = feature_data::BIOME_FEATURES
        .iter()
        .find(|list| list.biome == biome)
    else {
        return format!("{biome} features: unknown biome");
    };
    let mut steps: Vec<u8> = Vec::new();
    let mut ids: Vec<&str> = Vec::new();
    let mut kinds: Vec<&str> = Vec::new();
    for entry in list.entries {
        if !steps.contains(&entry.step) {
            steps.push(entry.step);
        }
        if !ids.contains(&entry.id) {
            ids.push(entry.id);
        }
        if !kinds.contains(&entry.kind) {
            kinds.push(entry.kind);
        }
    }
    let steps = if steps.is_empty() {
        "none".to_owned()
    } else {
        steps
            .iter()
            .map(u8::to_string)
            .collect::<Vec<_>>()
            .join(",")
    };
    let carried = list
        .entries
        .iter()
        .filter(|entry| CARRIED_TYPES.contains(&entry.kind))
        .count();
    let mut line = format!(
        "{biome} features: {} entries in steps {steps}; carvers {}; {} placed ids -> {} types ({carried} carried)",
        list.entries.len(),
        list.carvers,
        ids.len(),
        kinds.len()
    );
    let mut carried_ids: Vec<(&str, u8)> = Vec::new();
    for entry in list.entries {
        if CARRIED_TYPES.contains(&entry.kind) && !carried_ids.contains(&(entry.id, entry.step)) {
            carried_ids.push((entry.id, entry.step));
        }
    }
    for (id, step) in carried_ids {
        line.push_str(&format!("; carried {id} (step {step})"));
    }
    line
}

/// The carried recipe contract rows: the jar's recipes whose ingredients and
/// result are carried block items or vanilla items, authored as 26.3 recipe
/// JSON in both data roots (`tools/recipe_contract.py` ->
/// `tools/gen_recipe_data.py`). The fail-capable in-game leg crafts them.
#[must_use]
pub fn carried_recipes() -> &'static [recipe_data::CarriedRecipe] {
    recipe_data::CARRIED_RECIPES
}

/// The recipe readout: the carried/blocked counts and every carried recipe's
/// path, result stack, authored type and (for a cooking recipe) its
/// cookingtime and experience. The fail-capable in-game leg parses this line.
#[must_use]
pub fn recipes_line() -> String {
    let mut line = format!(
        "the_bumblezone recipes: {} carried of {}; {} blocked(unported-item)",
        carried_recipes().len(),
        recipe_data::TOTAL_RECIPES,
        recipe_data::BLOCKED_RECIPES
    );
    for recipe in carried_recipes() {
        if recipe.cookingtime > 0 {
            line.push_str(&format!(
                "; {} -> {} x{} ({} {}t {:.2}xp)",
                recipe.path,
                recipe.result,
                recipe.count,
                recipe.kind,
                recipe.cookingtime,
                recipe.experience
            ));
        } else {
            line.push_str(&format!(
                "; {} -> {} x{} ({})",
                recipe.path, recipe.result, recipe.count, recipe.kind
            ));
        }
    }
    line
}

/// The carried block-loot contract rows: the jar's carried-block loot tables
/// whose entries are carried block items or vanilla items, authored in the
/// 26.4 loot-table shape in both data roots (`tools/loot_contract.py` ->
/// `tools/gen_loot_data.py`). The fail-capable in-game leg breaks each block.
#[must_use]
pub fn carried_loot() -> &'static [loot_data::CarriedLoot] {
    loot_data::CARRIED_LOOT
}

/// The loot readout: the carried/blocked counts, every carried block's table
/// path and drops, and the jar's three mineable tool tags for its blocks. The
/// fail-capable in-game leg parses this line.
#[must_use]
pub fn loot_line() -> String {
    let mut line = format!(
        "the_bumblezone loot: {} carried of {} carried-block tables of {} jar loot tables; {} blocked(unported-item); {} no table blocked(brushable-block-entity)",
        carried_loot().len(),
        loot_data::CARRIED_BLOCK_TABLES,
        loot_data::TOTAL_LOOT_TABLES,
        loot_data::BLOCKED_LOOT,
        loot_data::NO_TABLE_LOOT
    );
    for row in carried_loot() {
        line.push_str(&format!("; {} [{}] -> {}", row.block, row.path, row.drops));
    }
    for tag in loot_data::TOOL_TAGS {
        line.push_str(&format!(
            "; tool tag {} -> {}",
            tag.tag,
            tag.blocks.join(", ")
        ));
    }
    line
}

/// The compiled climate/effects row for one biome, if the contract has one.
fn attributes(biome: &str) -> Option<&'static attribute_data::BiomeAttributes> {
    attribute_data::BIOME_ATTRIBUTES
        .iter()
        .find(|row| row.biome == biome)
}

/// The biome readout for one biome: the climate, effects and colour values the
/// 26.3 decoder reads, compiled from the jar by `tools/attribute_contract.py`.
/// An unknown biome is refused with its own text. The fail-capable in-game leg
/// parses this exact line.
#[must_use]
pub fn biome_line(biome: &str) -> String {
    let Some(values) = attributes(biome) else {
        return format!("{biome} biome: unknown biome");
    };
    format!(
        "{biome} biome: temperature={} downfall={} sky={} fog={} water={} water_fog={} foliage={} grass={}",
        values.temperature,
        values.downfall,
        values.sky,
        values.fog,
        values.water,
        values.water_fog,
        values.foliage,
        values.grass
    )
}

/// The spawn-cost overlay for one biome: the jar's per-entity entries, which
/// 26.3 reads from the `natural_mob_spawns` argument. Empty for most biomes.
#[must_use]
pub fn costs_line(biome: &str) -> String {
    let Some(values) = attributes(biome) else {
        return format!("{biome} costs: unknown biome");
    };
    let mut line = format!("{biome} costs: {} entries", values.spawn_costs.len());
    for cost in values.spawn_costs {
        line.push_str(&format!(
            "; {} budget={} charge={}",
            cost.entity, cost.energy_budget, cost.charge
        ));
    }
    line
}

/// The tag id without its optional leading `#` and surrounding space, as the
/// game accepts it (`LevelRef::biome_in_tag` strips the `#` itself).
fn tag_id(tag: &str) -> &str {
    let tag = tag.trim();
    tag.strip_prefix('#').unwrap_or(tag)
}

/// Whether a carried biome tag names `biome`, from the compiled contract. The
/// tag may be written with or without its leading `#`, as the game accepts it;
/// a tag no pack defines holds nothing (`false`), the game's own rule.
#[cfg(test)]
#[must_use]
pub fn biome_in_tag(biome: &str, tag: &str) -> bool {
    let tag = tag_id(tag);
    tag_data::BIOME_TAGS
        .iter()
        .find(|row| row.tag == tag)
        .is_some_and(|row| row.members.contains(&biome))
}

/// The biome-tag readout for one biome and one tag, as the game's tag tables
/// answered it (`LevelRef::biome_in_tag`): the tag canonically with its `#`,
/// then the membership or the refusal. The fail-capable in-game leg parses
/// this exact line.
#[must_use]
pub fn biome_tag_line(biome: &str, tag: &str, member: Result<bool, DecodeGap>) -> String {
    let tag = format!("#{}", tag_id(tag));
    match member {
        Ok(member) => format!("{biome} in {tag}: {member}"),
        Err(gap) => format!("{biome} in {tag}: {}", gap.text()),
    }
}

/// What the game's decoded biome table holds for one biome, in plain values:
/// the climate `BiomeProperties` carries and the colours `BiomeEffects`
/// carries. `lib.rs` fills it from the host's `biome_properties`/`biome_effects`
/// reads; keeping it plain keeps `mod_api` types out of this file.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct DecodedBiome {
    pub temperature: f32,
    pub downfall: f32,
    pub has_precipitation: bool,
    pub frozen: bool,
    pub sky: Option<u32>,
    pub fog: Option<u32>,
    pub water: u32,
    pub water_fog: u32,
}

/// Why the game's decoded view answered nothing for a biome.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum DecodeGap {
    /// No open level for the Bumblezone dimension (a stale or absent world).
    LevelUnavailable,
    /// The level's biome table has no such biome (an id no data pack defines).
    UnknownBiome,
}

impl DecodeGap {
    /// The refusal text the readout prints after the biome id.
    #[must_use]
    pub fn text(self) -> &'static str {
        match self {
            Self::LevelUnavailable => "level unavailable",
            Self::UnknownBiome => "unknown biome",
        }
    }
}

/// One spawn entry as the game's decoded biome table holds it: the 26.3
/// decoder's reading of one `natural_mob_spawns` entry. `constant` is true for
/// a fixed count (sampling draws nothing), false for a uniform range.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct DecodedSpawnEntry {
    pub entity: String,
    pub weight: u32,
    pub min: u32,
    pub max: u32,
    pub constant: bool,
}

/// One spawn category as the game's decoded biome table holds it: the
/// category name and its entries in the biome file's order.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct DecodedSpawnCategory {
    pub category: String,
    pub entries: Vec<DecodedSpawnEntry>,
}

/// The count text of one decoded entry: a range keeps both bounds (`1..=1`
/// included, so a range is never mistaken for a constant), a constant prints
/// its one number.
fn count_text(entry: &DecodedSpawnEntry) -> String {
    if entry.constant {
        entry.min.to_string()
    } else {
        format!("{}..={}", entry.min, entry.max)
    }
}

/// The decoded spawner readout for one biome: what the 26.3 decoder
/// (`BiomeInfo::from_json`) holds in `BiomeInfo.spawns` after reading the
/// authored biome JSON, as the level's biome table answers it. Every category
/// the file declares prints (an empty one as `weight=0 (0 entries)`), then each
/// entry's weight and count. This is the game's own reading, not this port's
/// compiled contract (`spawners_line`).
#[must_use]
pub fn spawners_decoded_line(
    biome: &str,
    decoded: Result<Vec<DecodedSpawnCategory>, DecodeGap>,
) -> String {
    let categories = match decoded {
        Ok(categories) => categories,
        Err(gap) => return format!("{biome} spawns decoded: {}", gap.text()),
    };
    let mut line = format!("{biome} spawns decoded:");
    for category in &categories {
        let weight: u32 = category.entries.iter().map(|entry| entry.weight).sum();
        line.push_str(&format!(
            " {} weight={weight} ({} entries)",
            category.category,
            category.entries.len()
        ));
        if category.entries.is_empty() {
            continue;
        }
        let mut entries: Vec<String> = Vec::new();
        for entry in &category.entries {
            entries.push(format!(
                "{} weight={} count={}",
                entry.entity,
                entry.weight,
                count_text(entry)
            ));
        }
        line.push_str(&format!(" [{}]", entries.join("; ")));
    }
    line
}

/// A colour as the decoded readout prints it: decimal, or `none` for an
/// omitted declaration (`BiomeEffects.sky`/`fog` preserve omission).
fn colour(value: Option<u32>) -> String {
    value.map_or_else(|| "none".to_owned(), |value| value.to_string())
}

/// The decoded readout for one biome: what the 26.3 decoder
/// (`BiomeInfo::from_json`) holds after reading the authored biome JSON, not
/// this port's compiled contract. The palette colours (grass/foliage/dry
/// foliage) are not in `BiomeEffects` and stay out:
/// `blocked(no-headless-client-meshing)`.
#[must_use]
pub fn decoded_line(biome: &str, decoded: Result<DecodedBiome, DecodeGap>) -> String {
    match decoded {
        Ok(decoded) => format!(
            "{biome} decoded: temperature={} downfall={} sky={} fog={} water={} water_fog={} precipitation={} frozen={}",
            decoded.temperature,
            decoded.downfall,
            colour(decoded.sky),
            colour(decoded.fog),
            decoded.water,
            decoded.water_fog,
            decoded.has_precipitation,
            decoded.frozen
        ),
        Err(gap) => format!("{biome} decoded: {}", gap.text()),
    }
}

/// The structure type id the jar's `hive_temple.json` names: its Java class is
/// `GenericOptimizedStructure`, and this port registers a Rust type under the
/// same id, so the carried declaration keeps its `type`.
pub const STRUCTURE_TYPE_ID: &str = "the_bumblezone:generic_optimized_structure";

/// The second Java structure type the jar declares: `honey_cave_room` is its
/// own class, so this port registers a Rust type under the same id.
pub const HONEY_CAVE_ROOM_TYPE_ID: &str = "the_bumblezone:honey_cave_room";

/// One material of the regenerated temple, in plain names: the glue maps it to
/// a host `BlockKey`, so no `mod_api` type lives in this file.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum TempleMaterial {
    /// `minecraft:honey_block`, the temple's shell.
    HoneyBlock,
    /// `minecraft:honeycomb_block`, its floor and pillars.
    HoneycombBlock,
    /// The red pillar trigger.
    RedGlass,
    /// The orange pillar trigger.
    OrangeGlass,
    /// The yellow pillar trigger.
    YellowGlass,
}

impl TempleMaterial {
    /// The jar processor's trigger block, for the three glass placeholders.
    #[must_use]
    pub fn trigger(self) -> Option<&'static str> {
        match self {
            Self::RedGlass => Some("minecraft:red_stained_glass"),
            Self::OrangeGlass => Some("minecraft:orange_stained_glass"),
            Self::YellowGlass => Some("minecraft:yellow_stained_glass"),
            Self::HoneyBlock | Self::HoneycombBlock => None,
        }
    }
}

/// One block of the regenerated temple, in absolute level coordinates.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct TempleBlock {
    pub pos: [i32; 3],
    pub material: TempleMaterial,
}

/// The temple's footprint: thirteen wide and deep, five tall.
pub const TEMPLE_SIZE: [i32; 3] = [13, 5, 13];

/// The stained-glass placeholders of the temple, in the order their pillar
/// lengths draw from the layout's own stream: the roof's centre and diagonals,
/// then one window per wall. Each is the trigger of one carried
/// `pillar_processor` row, and each becomes a downward pillar of
/// `honeycomb_block` exactly as that processor describes (direction `down`,
/// a uniform length inside its range).
const TEMPLE_MARKERS: [([i32; 3], TempleMaterial); 10] = [
    ([6, 4, 6], TempleMaterial::RedGlass),
    ([3, 4, 3], TempleMaterial::OrangeGlass),
    ([9, 4, 9], TempleMaterial::OrangeGlass),
    ([3, 4, 9], TempleMaterial::YellowGlass),
    ([9, 4, 3], TempleMaterial::YellowGlass),
    ([0, 2, 6], TempleMaterial::RedGlass),
    ([12, 2, 6], TempleMaterial::RedGlass),
    ([6, 2, 12], TempleMaterial::OrangeGlass),
    ([3, 2, 0], TempleMaterial::YellowGlass),
    ([9, 2, 0], TempleMaterial::YellowGlass),
];

/// SplitMix64: one step of a deterministic stream. The layout draws from this
/// instead of the game's random so a saved seed rebuilds the temple exactly.
fn splitmix64(state: &mut u64) -> u64 {
    *state = state.wrapping_add(0x9E37_79B9_7F4A_7C15);
    let mut z = *state;
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// The pillar length range of one marker's carried `pillar_processor` row.
fn pillar_range(material: TempleMaterial) -> (i32, i32) {
    let Some(trigger) = material.trigger() else {
        return (0, 0);
    };
    structure_data::PILLAR_PROCESSORS
        .iter()
        .find(|row| row.trigger == trigger)
        .map_or((0, 0), |row| (row.min, row.max))
}

/// The regenerated hive temple at `origin`: a 13x13 honeycomb floor, honey
/// walls with a doorway, a honey roof, and one downward honeycomb pillar under
/// each stained-glass marker of the jar's `pillar_processor` rows.
///
/// The jar's own 37x33x21 template is ARR art and is not carried (the port's
/// provenance gate forbids any jar byte); this is the port's clean-room
/// equivalent, built from the template's measured census (size and block mix
/// recorded in `tools/structure_contract.json`) with a layout of its own. The
/// pillar lengths are the only random part and draw from `seed` alone.
#[must_use]
pub fn hive_temple(origin: [i32; 3], seed: u64) -> Vec<TempleBlock> {
    let mut blocks = Vec::new();
    let mut put = |rel: [i32; 3], material: TempleMaterial| {
        blocks.push(TempleBlock {
            pos: [origin[0] + rel[0], origin[1] + rel[1], origin[2] + rel[2]],
            material,
        });
    };
    let [width, _, depth] = TEMPLE_SIZE;
    for x in 0..width {
        for z in 0..depth {
            put([x, 0, z], TempleMaterial::HoneycombBlock);
        }
    }
    for y in 1..=3 {
        for x in 0..width {
            for z in 0..depth {
                let edge = x == 0 || x == width - 1 || z == 0 || z == depth - 1;
                // The south wall's doorway stays open two blocks high.
                if !edge || (z == 0 && x == 6 && y <= 2) {
                    continue;
                }
                put([x, y, z], TempleMaterial::HoneyBlock);
            }
        }
    }
    for x in 0..width {
        for z in 0..depth {
            put([x, 4, z], TempleMaterial::HoneyBlock);
        }
    }
    let mut state = seed;
    for (rel, material) in TEMPLE_MARKERS {
        let (min, max) = pillar_range(material);
        if max < min {
            continue;
        }
        let span = (max - min + 1) as u64;
        let length = min + (splitmix64(&mut state) % span) as i32;
        // `pillar_length` is the pillar's own length: the marker is its first
        // block and the rest go below it.
        for dy in 0..length {
            let y = rel[1] - dy;
            // The floor is the temple's bottom: the jar's pillar processor
            // reaches into the terrain, which the air dimension has none of.
            if y < 1 {
                break;
            }
            put([rel[0], y, rel[2]], TempleMaterial::HoneycombBlock);
        }
    }
    blocks
}

/// The structure readout for one carried structure: its declaration values, or
/// the refusal. The fail-capable in-game leg parses this exact line.
#[must_use]
pub fn structure_line(id: &str) -> String {
    let Some(row) = structure_data::STRUCTURES.iter().find(|row| row.id == id) else {
        return format!("{id} structure: unknown structure");
    };
    let start_height = match row.start_height {
        structure_data::StartHeight::Absolute(value) => format!("absolute {value}"),
        structure_data::StartHeight::Uniform { min, max } => format!("uniform {min}..={max}"),
    };
    format!(
        "{} structure: type {} | start_pool {} | biomes #{} | size {} | step {} | start_height {}",
        row.id, row.ty, row.start_pool, row.biomes, row.size, row.step, start_height
    )
}

/// The `has_structure` biome tag a carried structure names, if this port
/// carries its row.
#[must_use]
pub fn structure_tag(id: &str) -> Option<&'static str> {
    let row = structure_data::STRUCTURES.iter().find(|row| row.id == id)?;
    structure_data::HAS_STRUCTURE_TAGS
        .iter()
        .find(|(tag, _)| *tag == row.biomes)
        .map(|(tag, _)| *tag)
}

/// The carried structure id one start pool belongs to: a structure JSON's own
/// `start_pool` is unique, so it identifies the declaration a mod type serves.
#[must_use]
pub fn structure_id_for_pool(pool: &str) -> Option<&'static str> {
    structure_data::STRUCTURES
        .iter()
        .find(|row| row.start_pool == pool)
        .map(|row| row.id)
}

/// A carried structure id, canonicalised: the saved piece stores it as text.
#[must_use]
pub fn structure_id(id: &str) -> Option<&'static str> {
    structure_data::STRUCTURES
        .iter()
        .find(|row| row.id == id)
        .map(|row| row.id)
}

/// The measured census box of one carried structure's primary template.
#[must_use]
pub fn structure_template_size(id: &str) -> Option<[i32; 3]> {
    structure_data::STRUCTURES
        .iter()
        .find(|row| row.id == id)
        .map(|row| row.template_size)
}

/// The jar's `project_start_to_heightmap` for one carried structure.
#[must_use]
pub fn structure_project_heightmap(id: &str) -> Option<&'static str> {
    structure_data::STRUCTURES
        .iter()
        .find(|row| row.id == id)
        .and_then(|row| row.project_start_to_heightmap)
}

/// The biome-tag row of the structure readout, as the game's tag tables
/// answered it (`LevelRef::biome_in_tag`): the tag canonically with its `#`,
/// then each carried biome's membership (`unknown` when the game has no
/// answer), and how many answered.
#[must_use]
pub fn structure_tag_line(tag: &str, answers: &[(&str, Option<bool>)]) -> String {
    let mut line = format!("#{}:", tag.trim_start_matches('#'));
    let mut known = 0;
    for (biome, answer) in answers {
        match answer {
            Some(member) => {
                line.push_str(&format!(" {biome}={member}"));
                known += 1;
            }
            None => line.push_str(&format!(" {biome}=unknown")),
        }
    }
    line.push_str(&format!(" ({known} of {})", answers.len()));
    line
}

/// The material slot of one regenerated structure block. The layout names a
/// slot; the glue resolves it to a host block key per structure.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum BlockKind {
    /// The census's dominant solid.
    Primary,
    /// The second material.
    Secondary,
    /// The accent.
    Accent,
}

/// One block of a regenerated structure layout, in absolute level coordinates.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct StructureBlock {
    pub pos: [i32; 3],
    pub kind: BlockKind,
}

/// The layout family of one carried structure, chosen from its template's
/// measured shape (the census in `tools/structure_contract.json`): the port's
/// own clean-room design, not a copy of the jar template.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum LayoutShape {
    /// A hull, a deck and a mast.
    Ship,
    /// A walled hut with a roof.
    House,
    /// An open yard with a back wall and rail lines.
    Range,
    /// A tiled dance floor with a light ring.
    DanceFloor,
    /// A round basin with a central column.
    Fountain,
    /// A fenced pen with a shed.
    Ranch,
    /// A standing stone on a plinth.
    Monolith,
    /// A stepped pyramid with a spear.
    Shrine,
    /// A climbing trail of platforms.
    Parkour,
    /// A hollow underground room with honey piles.
    CaveRoom,
    /// A hollow tower: a perimeter shell, a floor every eight levels, a shaft.
    Tower,
    /// A walled grid: a floor, a perimeter wall and internal walls with doors.
    Maze,
    /// A trunk with a layered canopy over a root floor.
    Grove,
    /// A walled yard with a gate, corner posts and a central dais.
    Arena,
}

/// One regenerated layout's design: its shape and the three material slots as
/// plain block ids. The glue resolves the ids through the host registry.
pub struct LayoutSpec {
    pub id: &'static str,
    pub shape: LayoutShape,
    pub primary: &'static str,
    pub secondary: &'static str,
    pub accent: &'static str,
}

/// The port's regenerated layouts, one per carried structure except
/// `hive_temple`, whose layout is [`hive_temple`] itself. Materials are this
/// port's own vanilla choices; the box each layout fills is the primary
/// template's measured census size in `structure_data::StructureRow`.
pub const LAYOUTS: &[LayoutSpec] = &[
    LayoutSpec {
        id: "the_bumblezone:pirate_ship",
        shape: LayoutShape::Ship,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:honey_block",
        accent: "minecraft:oak_log",
    },
    LayoutSpec {
        id: "the_bumblezone:bee_house",
        shape: LayoutShape::House,
        primary: "minecraft:yellow_wool",
        secondary: "minecraft:brown_wool",
        accent: "minecraft:white_wool",
    },
    LayoutSpec {
        id: "the_bumblezone:cannon_range",
        shape: LayoutShape::Range,
        primary: "minecraft:honey_block",
        secondary: "minecraft:honeycomb_block",
        accent: "minecraft:rail",
    },
    LayoutSpec {
        id: "the_bumblezone:dance_floor",
        shape: LayoutShape::DanceFloor,
        primary: "minecraft:black_concrete",
        secondary: "minecraft:honey_block",
        accent: "minecraft:yellow_stained_glass",
    },
    LayoutSpec {
        id: "the_bumblezone:honey_fountain",
        shape: LayoutShape::Fountain,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:honey_block",
        accent: "minecraft:glowstone",
    },
    LayoutSpec {
        id: "the_bumblezone:honey_slime_ranch",
        shape: LayoutShape::Ranch,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:bamboo_planks",
        accent: "minecraft:bamboo_block",
    },
    LayoutSpec {
        id: "the_bumblezone:ice_monolith",
        shape: LayoutShape::Monolith,
        primary: "minecraft:ice",
        secondary: "minecraft:snow_block",
        accent: "minecraft:amethyst_block",
    },
    LayoutSpec {
        id: "the_bumblezone:stinger_spear_shrine",
        shape: LayoutShape::Shrine,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:honey_block",
        accent: "minecraft:yellow_stained_glass",
    },
    LayoutSpec {
        id: "the_bumblezone:candle_parkour",
        shape: LayoutShape::Parkour,
        primary: "minecraft:polished_andesite",
        secondary: "minecraft:honeycomb_block",
        accent: "minecraft:glowstone",
    },
    LayoutSpec {
        id: "the_bumblezone:honey_cave_room",
        shape: LayoutShape::CaveRoom,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:honey_block",
        accent: "minecraft:moss_block",
    },
    LayoutSpec {
        id: "the_bumblezone:ancient_hoops",
        shape: LayoutShape::Arena,
        primary: "minecraft:polished_blackstone",
        secondary: "minecraft:chiseled_polished_blackstone",
        accent: "minecraft:gilded_blackstone",
    },
    LayoutSpec {
        id: "the_bumblezone:ancient_shrine",
        shape: LayoutShape::Shrine,
        primary: "minecraft:deepslate_tiles",
        secondary: "minecraft:polished_deepslate",
        accent: "minecraft:amethyst_block",
    },
    LayoutSpec {
        id: "the_bumblezone:battle_cubes",
        shape: LayoutShape::Arena,
        primary: "minecraft:red_concrete",
        secondary: "minecraft:blue_concrete",
        accent: "minecraft:glowstone",
    },
    LayoutSpec {
        id: "the_bumblezone:bumbling_beepartments",
        shape: LayoutShape::Tower,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:honey_block",
        accent: "minecraft:yellow_stained_glass",
    },
    LayoutSpec {
        id: "the_bumblezone:cell_maze",
        shape: LayoutShape::Maze,
        primary: "minecraft:polished_blackstone_bricks",
        secondary: "minecraft:blackstone",
        accent: "minecraft:glowstone",
    },
    LayoutSpec {
        id: "the_bumblezone:cherry_veteran_tree",
        shape: LayoutShape::Grove,
        primary: "minecraft:cherry_log",
        secondary: "minecraft:grass_block",
        accent: "minecraft:cherry_leaves",
    },
    LayoutSpec {
        id: "the_bumblezone:gazebuzz_cluster",
        shape: LayoutShape::Tower,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:honey_block",
        accent: "minecraft:glowstone",
    },
    LayoutSpec {
        id: "the_bumblezone:goliath_honey_fountain",
        shape: LayoutShape::Fountain,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:honey_block",
        accent: "minecraft:glowstone",
    },
    LayoutSpec {
        id: "the_bumblezone:hanging_garden",
        shape: LayoutShape::Grove,
        primary: "minecraft:moss_block",
        secondary: "minecraft:oak_log",
        accent: "minecraft:flowering_azalea_leaves",
    },
    LayoutSpec {
        id: "the_bumblezone:honitel",
        shape: LayoutShape::Tower,
        primary: "minecraft:honeycomb_block",
        secondary: "minecraft:honey_block",
        accent: "minecraft:red_stained_glass",
    },
    LayoutSpec {
        id: "the_bumblezone:mite_fortress",
        shape: LayoutShape::Tower,
        primary: "minecraft:cobbled_deepslate",
        secondary: "minecraft:deepslate",
        accent: "minecraft:glowstone",
    },
    LayoutSpec {
        id: "the_bumblezone:overgrown_flower",
        shape: LayoutShape::Grove,
        primary: "minecraft:moss_block",
        secondary: "minecraft:grass_block",
        accent: "minecraft:magenta_wool",
    },
    LayoutSpec {
        id: "the_bumblezone:phantasm_aviary",
        shape: LayoutShape::Tower,
        primary: "minecraft:white_wool",
        secondary: "minecraft:light_gray_wool",
        accent: "minecraft:glass",
    },
    LayoutSpec {
        id: "the_bumblezone:pollinated_stream",
        shape: LayoutShape::Grove,
        primary: "minecraft:moss_block",
        secondary: "minecraft:grass_block",
        accent: "minecraft:light_blue_stained_glass",
    },
    LayoutSpec {
        id: "the_bumblezone:sempiternal_sanctum_blue",
        shape: LayoutShape::Tower,
        primary: "minecraft:blue_concrete",
        secondary: "minecraft:honeycomb_block",
        accent: "minecraft:honey_block",
    },
    LayoutSpec {
        id: "the_bumblezone:sempiternal_sanctum_green",
        shape: LayoutShape::Tower,
        primary: "minecraft:green_concrete",
        secondary: "minecraft:honeycomb_block",
        accent: "minecraft:honey_block",
    },
    LayoutSpec {
        id: "the_bumblezone:sempiternal_sanctum_purple",
        shape: LayoutShape::Tower,
        primary: "minecraft:purple_concrete",
        secondary: "minecraft:honeycomb_block",
        accent: "minecraft:honey_block",
    },
    LayoutSpec {
        id: "the_bumblezone:sempiternal_sanctum_red",
        shape: LayoutShape::Tower,
        primary: "minecraft:red_concrete",
        secondary: "minecraft:honeycomb_block",
        accent: "minecraft:honey_block",
    },
    LayoutSpec {
        id: "the_bumblezone:sempiternal_sanctum_white",
        shape: LayoutShape::Tower,
        primary: "minecraft:white_concrete",
        secondary: "minecraft:honeycomb_block",
        accent: "minecraft:honey_block",
    },
    LayoutSpec {
        id: "the_bumblezone:sempiternal_sanctum_yellow",
        shape: LayoutShape::Tower,
        primary: "minecraft:yellow_concrete",
        secondary: "minecraft:honeycomb_block",
        accent: "minecraft:honey_block",
    },
    LayoutSpec {
        id: "the_bumblezone:subway",
        shape: LayoutShape::Maze,
        primary: "minecraft:stone_bricks",
        secondary: "minecraft:andesite",
        accent: "minecraft:redstone_lamp",
    },
    LayoutSpec {
        id: "the_bumblezone:throne_pillar",
        shape: LayoutShape::Tower,
        primary: "minecraft:quartz_block",
        secondary: "minecraft:chiseled_quartz_block",
        accent: "minecraft:gold_block",
    },
];

/// The layout design of one carried structure, if the port regenerates it.
#[must_use]
pub fn layout_spec(id: &str) -> Option<&'static LayoutSpec> {
    LAYOUTS.iter().find(|spec| spec.id == id)
}

/// Builds one layout inside the template's measured box. A block outside the
/// box is dropped, so a shape can never write past its census footprint.
struct LayoutBuilder {
    origin: [i32; 3],
    size: [i32; 3],
    seed: u64,
    blocks: Vec<StructureBlock>,
}

impl LayoutBuilder {
    fn new(origin: [i32; 3], size: [i32; 3], seed: u64) -> Self {
        Self {
            origin,
            size,
            seed,
            blocks: Vec::new(),
        }
    }

    fn put(&mut self, rel: [i32; 3], kind: BlockKind) {
        let inside = (0..3).all(|axis| rel[axis] >= 0 && rel[axis] < self.size[axis]);
        if !inside {
            return;
        }
        let [x, y, z] = rel;
        let pos = [self.origin[0] + x, self.origin[1] + y, self.origin[2] + z];
        self.blocks.push(StructureBlock { pos, kind });
    }

    /// One deterministic draw from the layout's own stream (the piece's saved
    /// seed), never the game's random.
    fn next(&mut self) -> u64 {
        splitmix64(&mut self.seed)
    }

    fn finish(self) -> Vec<StructureBlock> {
        self.blocks
    }
}

/// A hull with a deck, railings and a mast.
fn ship(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    for y in 0..=4 {
        for x in 0..width {
            for z in 0..depth {
                if x == 0 || x == width - 1 || z == 0 || z == depth - 1 {
                    b.put([x, y, z], BlockKind::Primary);
                }
            }
        }
    }
    // The keel spine keeps the hull's centre column solid for the whole height.
    for z in 2..depth - 2 {
        for y in 0..=4 {
            b.put([width / 2, y, z], BlockKind::Primary);
        }
    }
    for x in 0..width {
        for z in 0..depth {
            b.put([x, 5, z], BlockKind::Secondary);
            if x == 0 || x == width - 1 || z == 0 || z == depth - 1 {
                b.put([x, 6, z], BlockKind::Secondary);
            }
        }
    }
    let (mx, mz) = (width / 2, depth / 2);
    for y in 7..=height - 3 {
        b.put([mx, y, mz], BlockKind::Accent);
    }
    for x in mx - 3..=mx + 3 {
        b.put([x, height - 10, mz], BlockKind::Accent);
    }
    for x in mx - 1..=mx + 1 {
        for z in mz - 1..=mz + 1 {
            b.put([x, height - 4, z], BlockKind::Accent);
        }
    }
}

/// A walled hut with a doorway and a stepped roof.
fn house(b: &mut LayoutBuilder) {
    let [width, _, depth] = b.size;
    for x in 0..width {
        for z in 0..depth {
            b.put([x, 0, z], BlockKind::Secondary);
            b.put([x, 5, z], BlockKind::Accent);
        }
    }
    for y in 1..=4 {
        for x in 0..width {
            for z in 0..depth {
                if x == 0 || x == width - 1 || z == 0 || z == depth - 1 {
                    let door = z == 0 && (x == width / 2 || x == width / 2 + 1) && y <= 2;
                    if !door {
                        b.put([x, y, z], BlockKind::Primary);
                    }
                }
            }
        }
    }
    for x in 2..width - 2 {
        for z in 1..depth - 1 {
            b.put([x, 6, z], BlockKind::Accent);
        }
    }
    for y in 1..=2 {
        b.put([4, y, 2], BlockKind::Accent);
        b.put([width - 4, y, 2], BlockKind::Accent);
    }
}

/// An open yard with a back wall and two rail lines.
fn range(b: &mut LayoutBuilder) {
    let [width, _, depth] = b.size;
    for x in 0..width {
        for z in 0..depth {
            b.put([x, 0, z], BlockKind::Primary);
        }
    }
    for x in 0..width {
        for y in 1..=3 {
            b.put([x, y, 0], BlockKind::Secondary);
        }
        b.put([x, 1, depth - 1], BlockKind::Secondary);
    }
    for z in 2..depth - 2 {
        b.put([4, 1, z], BlockKind::Accent);
        b.put([width - 5, 1, z], BlockKind::Accent);
    }
    for x in (6..width - 6).step_by(6) {
        b.put([x, 2, 1], BlockKind::Accent);
    }
}

/// A tiled dance floor with a light ring and a DJ stand.
fn dance_floor(b: &mut LayoutBuilder) {
    let [width, _, depth] = b.size;
    for x in 0..width {
        for z in 0..depth {
            let middle = (3..width - 3).contains(&x) && (3..depth - 3).contains(&z);
            let tile = middle && (x + z) % 2 == 0;
            let kind = if tile {
                BlockKind::Accent
            } else {
                BlockKind::Primary
            };
            b.put([x, 0, z], kind);
        }
    }
    for x in (1..width - 1).step_by(4) {
        for z in (1..depth - 1).step_by(4) {
            b.put([x, 1, z], BlockKind::Accent);
        }
    }
    for x in (2..width - 1).step_by(3) {
        b.put([x, 1, 0], BlockKind::Secondary);
        b.put([x, 1, depth - 1], BlockKind::Secondary);
    }
    for y in 1..=2 {
        b.put([width / 2, y, depth - 2], BlockKind::Secondary);
    }
}

/// A round basin with a central column.
fn fountain(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    let (cx, cz) = (width / 2, depth / 2);
    let radius = width.min(depth) / 2 - 1;
    for x in 0..width {
        for z in 0..depth {
            let (dx, dz) = (x - cx, z - cz);
            let distance = dx * dx + dz * dz;
            if distance <= radius * radius {
                b.put([x, 0, z], BlockKind::Primary);
                let rim = distance > (radius - 2) * (radius - 2);
                let kind = if rim {
                    BlockKind::Primary
                } else {
                    BlockKind::Secondary
                };
                b.put([x, 1, z], kind);
            }
        }
    }
    for y in 2..=height - 4 {
        b.put([cx, y, cz], BlockKind::Primary);
    }
    for x in cx - 1..=cx + 1 {
        for z in cz - 1..=cz + 1 {
            b.put([x, height - 3, z], BlockKind::Accent);
        }
    }
}

/// A fenced pen with a shed in the corner.
fn ranch(b: &mut LayoutBuilder) {
    let [width, _, depth] = b.size;
    for x in 0..width {
        for z in 0..depth {
            b.put([x, 0, z], BlockKind::Secondary);
        }
    }
    for y in 1..=2 {
        for x in 0..width {
            let gate = x == width / 2 || x == width / 2 + 1;
            if !gate {
                b.put([x, y, 0], BlockKind::Primary);
            }
            b.put([x, y, depth - 1], BlockKind::Primary);
        }
        for z in 0..depth {
            b.put([0, y, z], BlockKind::Primary);
            b.put([width - 1, y, z], BlockKind::Primary);
        }
    }
    for x in 4..12 {
        for z in 4..10 {
            let edge = x == 4 || x == 11 || z == 4 || z == 9;
            if edge {
                for y in 1..=3 {
                    b.put([x, y, z], BlockKind::Accent);
                }
            }
            b.put([x, 4, z], BlockKind::Primary);
        }
    }
}

/// A standing stone on a plinth.
fn monolith(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    let (cx, cz) = (width / 2, depth / 2);
    for x in cx - 3..=cx + 3 {
        for z in cz - 3..=cz + 3 {
            b.put([x, 0, z], BlockKind::Secondary);
            b.put([x, 1, z], BlockKind::Secondary);
        }
    }
    for y in 2..=height - 2 {
        b.put([cx, y, cz], BlockKind::Primary);
        b.put([cx - 1, y, cz], BlockKind::Primary);
        b.put([cx, y, cz - 1], BlockKind::Primary);
        if y <= height / 2 {
            b.put([cx + 1, y, cz + 1], BlockKind::Primary);
        }
    }
    for y in (4..height - 2).step_by(4) {
        b.put([cx, y, cz + 1], BlockKind::Accent);
    }
}

/// A stepped pyramid with a spear and corner posts.
fn shrine(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    for level in 0..5 {
        for x in level..width - level {
            for z in level..depth - level {
                b.put([x, level, z], BlockKind::Primary);
            }
        }
    }
    for y in 5..=height - 1 {
        b.put([width / 2, y, depth / 2], BlockKind::Accent);
    }
    for y in 1..=3 {
        for (x, z) in [
            (0, 0),
            (width - 1, 0),
            (0, depth - 1),
            (width - 1, depth - 1),
        ] {
            b.put([x, y, z], BlockKind::Secondary);
        }
    }
}

/// A climbing trail of platforms up to a finish pillar.
fn parkour(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    for x in 1..=4 {
        for z in 1..=4 {
            b.put([x, 0, z], BlockKind::Primary);
        }
    }
    let mut x = 5;
    let mut y = 0;
    while x + 2 < width - 2 && y + 1 < height - 1 {
        for dx in 0..3 {
            for dz in 0..3 {
                b.put([x + dx, y, 3 + dz], BlockKind::Secondary);
            }
        }
        b.put([x + 1, y + 1, 4], BlockKind::Accent);
        x += 4;
        y += 2;
    }
    for step in 1..height - 2 {
        b.put([width - 3, step, depth - 3], BlockKind::Primary);
    }
    b.put([width - 3, height - 2, depth - 3], BlockKind::Accent);
}

/// A hollow underground room with seeded honey piles.
fn cave_room(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    for x in 0..width {
        for z in 0..depth {
            b.put([x, 0, z], BlockKind::Primary);
            b.put([x, height - 1, z], BlockKind::Primary);
        }
    }
    for y in 1..height - 1 {
        for x in 0..width {
            b.put([x, y, 0], BlockKind::Primary);
            b.put([x, y, depth - 1], BlockKind::Primary);
        }
        for z in 0..depth {
            b.put([0, y, z], BlockKind::Primary);
            b.put([width - 1, y, z], BlockKind::Primary);
        }
    }
    for (cx, cz) in [(12, 12), (30, 20), (20, 34)] {
        let radius = 3 + (b.next() % 2) as i32;
        for level in 1..=radius {
            for x in cx - radius..=cx + radius {
                for z in cz - radius..=cz + radius {
                    let (dx, dz) = (x - cx, z - cz);
                    if dx * dx + dz * dz <= radius * radius {
                        b.put([x, level, z], BlockKind::Secondary);
                    }
                }
            }
        }
    }
    for (x, z) in [(6, 40), (40, 6), (24, 24)] {
        b.put([x, 1, z], BlockKind::Accent);
        b.put([x, 2, z], BlockKind::Accent);
    }
}

/// A hollow tower: a perimeter shell on every level, a floor every eight
/// levels and a central shaft.
fn tower(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    for y in 0..height {
        for x in 0..width {
            for z in 0..depth {
                let edge = x == 0 || x == width - 1 || z == 0 || z == depth - 1;
                if edge {
                    b.put([x, y, z], BlockKind::Primary);
                }
            }
        }
        if y % 8 == 0 {
            for x in 0..width {
                for z in 0..depth {
                    b.put([x, y, z], BlockKind::Secondary);
                }
            }
        }
        b.put([width / 2, y, depth / 2], BlockKind::Accent);
    }
}

/// A walled grid: a floor, a perimeter wall and internal walls with doorways.
fn maze(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    for x in 0..width {
        for z in 0..depth {
            b.put([x, 0, z], BlockKind::Secondary);
        }
    }
    let wall_top = 2.min(height - 1);
    for x in 0..width {
        for z in 0..depth {
            let edge = x == 0 || x == width - 1 || z == 0 || z == depth - 1;
            let inner = (x % 4 == 2 || z % 4 == 2) && x > 0 && z > 0;
            let door = !edge && (x + z) % 7 == 0;
            if (edge || inner) && !door {
                for y in 1..=wall_top {
                    b.put([x, y, z], BlockKind::Primary);
                }
            }
            if x % 6 == 0 && z % 6 == 0 {
                b.put([x, 3.min(height - 1), z], BlockKind::Accent);
            }
        }
    }
}

/// A trunk with a layered canopy over a root floor.
fn grove(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    let (cx, cz) = (width / 2, depth / 2);
    for x in 0..width {
        for z in 0..depth {
            b.put([x, 0, z], BlockKind::Secondary);
        }
    }
    for y in 1..height {
        b.put([cx, y, cz], BlockKind::Primary);
        if y % 3 == 0 {
            b.put([cx - 1, y, cz], BlockKind::Primary);
            b.put([cx + 1, y, cz], BlockKind::Primary);
            b.put([cx, y, cz - 1], BlockKind::Primary);
            b.put([cx, y, cz + 1], BlockKind::Primary);
        }
    }
    for layer in 0..3 {
        let y = height - 2 - layer;
        if y <= 0 {
            break;
        }
        let radius = 3 + layer;
        for x in cx - radius..=cx + radius {
            for z in cz - radius..=cz + radius {
                let (dx, dz) = (x - cx, z - cz);
                if dx * dx + dz * dz <= radius * radius {
                    b.put([x, y, z], BlockKind::Accent);
                }
            }
        }
    }
}

/// A walled yard with a gate, corner posts and a central dais.
fn arena(b: &mut LayoutBuilder) {
    let [width, height, depth] = b.size;
    for x in 0..width {
        for z in 0..depth {
            b.put([x, 0, z], BlockKind::Secondary);
        }
    }
    for y in 1..=3.min(height - 1) {
        for x in 0..width {
            let gate = x == width / 2 || x == width / 2 + 1;
            if !gate {
                b.put([x, y, 0], BlockKind::Primary);
                b.put([x, y, depth - 1], BlockKind::Primary);
            }
        }
        for z in 0..depth {
            b.put([0, y, z], BlockKind::Primary);
            b.put([width - 1, y, z], BlockKind::Primary);
        }
    }
    for y in 1..height.min(6) {
        for (x, z) in [
            (0, 0),
            (width - 1, 0),
            (0, depth - 1),
            (width - 1, depth - 1),
        ] {
            b.put([x, y, z], BlockKind::Accent);
        }
    }
    for x in 2..width.saturating_sub(2) {
        for z in 2..depth.saturating_sub(2) {
            if x % 4 == 2 && z % 4 == 2 {
                b.put([x, 1, z], BlockKind::Primary);
            }
        }
    }
}

/// The regenerated layout of one carried structure at `origin`, rebuilt
/// exactly from `seed`; `None` for an id the port does not carry (or carries
/// only as [`hive_temple`]).
#[must_use]
pub fn regenerated(id: &str, origin: [i32; 3], seed: u64) -> Option<Vec<StructureBlock>> {
    let row = structure_data::STRUCTURES.iter().find(|row| row.id == id)?;
    let spec = layout_spec(id)?;
    let mut builder = LayoutBuilder::new(origin, row.template_size, seed);
    match spec.shape {
        LayoutShape::Ship => ship(&mut builder),
        LayoutShape::House => house(&mut builder),
        LayoutShape::Range => range(&mut builder),
        LayoutShape::DanceFloor => dance_floor(&mut builder),
        LayoutShape::Fountain => fountain(&mut builder),
        LayoutShape::Ranch => ranch(&mut builder),
        LayoutShape::Monolith => monolith(&mut builder),
        LayoutShape::Shrine => shrine(&mut builder),
        LayoutShape::Parkour => parkour(&mut builder),
        LayoutShape::CaveRoom => cave_room(&mut builder),
        LayoutShape::Tower => tower(&mut builder),
        LayoutShape::Maze => maze(&mut builder),
        LayoutShape::Grove => grove(&mut builder),
        LayoutShape::Arena => arena(&mut builder),
    }
    Some(builder.finish())
}

/// One line naming the three registered ids and the dimension_type numbers.
/// The fail-capable in-game leg asserts on this exact, parsed output.
#[must_use]
pub fn status_line() -> String {
    let v = dimension_values();
    format!(
        "{DIMENSION_ID} | generator {CHUNK_GENERATOR_ID} | biome source {BIOME_SOURCE_ID} | \
         min_y={} height={} ambient_light={} coordinate_scale={} \
         monster_spawn_light_level={}..={} | layers {}",
        v.min_y,
        v.height,
        v.ambient_light,
        v.coordinate_scale,
        v.monster_spawn_light_level.0,
        v.monster_spawn_light_level.1,
        LAYER_FAMILIES.len()
    )
}

/// The checked-in contract, authored by `tools/carry.py` from the jar. Embedded
/// in the source because `tools/` is not part of the delivered package, and
/// cross-checked against both the jar and `tools/dimension_contract.json` by
/// `tools/carry.py --check`.
#[cfg(test)]
const CONTRACT_JSON: &str = r##"{
  "ambient_light": 0.15,
  "bed_works": true,
  "biome_source": "the_bumblezone:biome_source",
  "chunk_generator": "the_bumblezone:chunk_generator",
  "coordinate_scale": 4.0,
  "dimension": "the_bumblezone:the_bumblezone",
  "fixed_time": 6000,
  "has_ceiling": true,
  "has_raids": false,
  "has_skylight": false,
  "height": 256,
  "infiniburn": "#minecraft:infiniburn_overworld",
  "jar_sha256": "859d87b44d3d17c63f38317ac34d124e30b6de8c3043fa61ee987ff8b1f236d6",
  "logical_height": 256,
  "main_biomes": "#the_bumblezone:the_bumblezone",
  "min_y": 0,
  "monster_spawn_block_light_limit": 12,
  "monster_spawn_light_level": 11,
  "natural": true,
  "noise_settings": "the_bumblezone:bz_noise_settings",
  "piglin_safe": true,
  "respawn_anchor_works": false,
  "ultrawarm": false
}"##;

#[cfg(test)]
mod tests {
    use super::*;

    /// The embedded snapshot is the jar's values, authored by `tools/carry.py`.
    fn contract() -> serde_json_like::Values {
        serde_json_like::parse_dimension(CONTRACT_JSON)
    }

    #[test]
    fn embedded_contract_matches_the_checked_in_snapshot() {
        let expected = include_str!("../tools/dimension_contract.json");
        let canon = |text: &str| -> String {
            text.lines()
                .map(str::trim)
                .filter(|line| !line.is_empty())
                .collect::<Vec<_>>()
                .join("\n")
        };
        // The snapshot carries one extra provenance note; compare its data lines only.
        let expected: Vec<&str> = expected
            .lines()
            .filter(|line| !line.contains("\"note\""))
            .map(str::trim)
            .filter(|line| !line.is_empty())
            .collect();
        let canonical = canon(CONTRACT_JSON);
        let actual: Vec<&str> = canonical.lines().collect();
        assert_eq!(
            actual, expected,
            "embedded contract drifted from tools/dimension_contract.json"
        );
    }

    /// RED FIRST: every field is zero in the stub, and the assertion names the
    /// first field that differs from the artefact.
    #[test]
    fn dimension_values_match_the_jar() {
        let want = contract();
        let got = dimension_values();
        assert_eq!(got.min_y, want.min_y, "min_y");
        assert_eq!(got.height, want.height, "height");
        assert_eq!(got.logical_height, want.logical_height, "logical_height");
        assert_eq!(got.ambient_light, want.ambient_light, "ambient_light");
        assert_eq!(got.has_skylight, want.has_skylight, "has_skylight");
        assert_eq!(got.has_ceiling, want.has_ceiling, "has_ceiling");
        assert_eq!(
            got.coordinate_scale, want.coordinate_scale,
            "coordinate_scale"
        );
        assert_eq!(
            got.monster_spawn_block_light_limit, want.monster_spawn_block_light_limit,
            "monster_spawn_block_light_limit"
        );
        assert_eq!(
            got.monster_spawn_light_level,
            (
                want.monster_spawn_light_level,
                want.monster_spawn_light_level
            ),
            "monster_spawn_light_level"
        );
        assert_eq!(got.fixed_time, want.fixed_time, "fixed_time");
        assert_eq!(
            got.can_start_raid, want.has_raids,
            "has_raids -> can_start_raid"
        );
        assert_eq!(
            got.respawn_anchor_works, want.respawn_anchor_works,
            "respawn_anchor_works"
        );
        assert_eq!(
            got.piglins_zombify, !want.piglin_safe,
            "piglin_safe -> piglins_zombify"
        );
        assert_eq!(got.bed_works, want.bed_works, "bed_works");
        assert_eq!(got.ultrawarm, want.ultrawarm, "ultrawarm");
    }

    #[test]
    fn the_registered_ids_are_the_jars() {
        let want = contract();
        assert_eq!(DIMENSION_ID, want.dimension);
        assert_eq!(CHUNK_GENERATOR_ID, want.chunk_generator);
        assert_eq!(BIOME_SOURCE_ID, want.biome_source);
        assert_eq!(NOISE_SETTINGS_ID, want.noise_settings);
    }

    #[test]
    fn the_readout_names_all_three_registered_ids() {
        let line = status_line();
        assert!(line.starts_with(DIMENSION_ID), "{line}");
        assert!(line.contains(CHUNK_GENERATOR_ID), "{line}");
        assert!(line.contains(BIOME_SOURCE_ID), "{line}");
    }

    #[test]
    fn biome_answers_are_deterministic_and_seed_sensitive() {
        for quart in [[0, 16, 0], [3, -4, 7], [-12, 0, 33]] {
            let first = biome_index(quart, 20_261_105);
            assert_eq!(first, biome_index(quart, 20_261_105));
            assert!(usize::from(first) < BIOMES.len());
        }
        // The seed must matter somewhere in the stack, but a given cell can
        // legitimately land in the same base biome for two nearby seeds.
        let mut differs = false;
        for x in -64..64 {
            for z in -64..64 {
                if biome_index([x, 2, z], 20_261_105) != biome_index([x, 2, z], 20_261_106) {
                    differs = true;
                }
            }
        }
        assert!(differs, "changing the seed must change some biome");
    }

    /// Every layer family's tag group is reachable over a representative
    /// slice of the dimension, and every answer is one of the nine ids.
    #[test]
    fn the_layer_stack_reaches_all_nine_biomes() {
        let mut seen = [false; 9];
        // Wide enough for the largest region scale (`x >> 5`): a small grid
        // only sees two region cells and cannot exercise the rare blobs.
        for x in (-128..128).step_by(4) {
            for z in (-128..128).step_by(4) {
                for y in (0..32).step_by(2) {
                    let index = biome_index([x, y, z], 20_261_105);
                    assert!(
                        usize::from(index) < 9,
                        "index {index} outside the nine biomes"
                    );
                    seen[usize::from(index)] = true;
                }
            }
        }
        assert_eq!(
            seen.iter().filter(|seen| **seen).count(),
            9,
            "the layer stack must reach every biome: {seen:?}"
        );
        // The layer families named by the artefact are all declared.
        assert_eq!(LAYER_FAMILIES.len(), 7);
    }

    /// RED FIRST (slice 0.1.1): the registered source must answer the jar's
    /// `worldgen/biome` set, not four vanilla stand-ins. The nine ids are the
    /// artefact's `data/the_bumblezone/worldgen/biome/*.json` files, in the
    /// order of its `tags/worldgen/biome/the_bumblezone.json`.
    #[test]
    fn the_source_answers_the_jars_biomes() {
        let want = [
            "the_bumblezone:hive_pillar",
            "the_bumblezone:hive_wall",
            "the_bumblezone:pollinated_fields",
            "the_bumblezone:pollinated_pillar",
            "the_bumblezone:sugar_water_floor",
            "the_bumblezone:crystal_canyon",
            "the_bumblezone:floral_meadow",
            "the_bumblezone:howling_constructs",
            "the_bumblezone:bumbling_beepartments",
        ];
        assert_eq!(
            BIOMES.as_slice(),
            &want,
            "the biome source must answer the jar's nine biomes, not vanilla stand-ins"
        );
    }

    /// RED FIRST (slice 0.1.2): the nine biome files' spawner lists must be
    /// carried as values. Each pair is the sum of the jar's `spawners` weights
    /// for `creature` and `monster` (read by tools/spawner_contract.py). The
    /// empty `bumbling_beepartments` monster list has no `monster` line.
    #[test]
    fn the_spawner_contract_matches_the_jars_biomes() {
        let want: [(&str, u32, u32); 9] = [
            ("the_bumblezone:hive_pillar", 80, 26),
            ("the_bumblezone:hive_wall", 70, 34),
            ("the_bumblezone:pollinated_fields", 100, 43),
            ("the_bumblezone:pollinated_pillar", 100, 44),
            ("the_bumblezone:sugar_water_floor", 80, 23),
            ("the_bumblezone:crystal_canyon", 89, 23),
            ("the_bumblezone:floral_meadow", 85, 28),
            ("the_bumblezone:howling_constructs", 99, 20),
            ("the_bumblezone:bumbling_beepartments", 60, 0),
        ];
        for (id, creature, monster) in want {
            let line = spawners_line(id);
            assert!(
                line.contains(&format!("creature weight={creature}")),
                "{id}: expected creature weight={creature}, got {line}"
            );
            if monster > 0 {
                assert!(
                    line.contains(&format!("monster weight={monster}")),
                    "{id}: expected monster weight={monster}, got {line}"
                );
            }
        }
    }

    /// The lossless part of the translation: the jar's `minCount`/`maxCount`
    /// survive as a 26.3 range, not collapsed to one number.
    #[test]
    fn spawner_entries_preserve_the_jars_ranges() {
        let (_, categories) = spawner_data::SPAWNERS
            .iter()
            .find(|(id, _)| *id == "the_bumblezone:hive_pillar")
            .expect("hive_pillar spawners");
        let (_, creature) = categories
            .iter()
            .find(|(name, _)| *name == "creature")
            .expect("hive_pillar creature spawns");
        assert_eq!(
            creature[0],
            SpawnEntry {
                entity: "minecraft:bee",
                weight: 50,
                min_count: 4,
                max_count: 8,
            },
            "the bee entry keeps its weight and both count bounds"
        );
    }

    /// RED FIRST (slice 0.1.3): the nine biome files' carvers and feature
    /// steps must be carried as values. The jar declares **no** carvers in any
    /// biome (empty `carvers` object) and names 49 distinct placed features
    /// across 172 step entries. This test names hive_pillar's exact counts and
    /// requires every carried biome to have a row with zero carvers.
    #[test]
    fn the_feature_contract_matches_the_jars_biomes() {
        for biome in BIOMES {
            assert!(
                feature_data::BIOME_FEATURES
                    .iter()
                    .any(|row| row.biome == biome),
                "missing feature row for {biome}"
            );
        }
        let hive = feature_data::BIOME_FEATURES
            .iter()
            .find(|row| row.biome == "the_bumblezone:hive_pillar")
            .expect("hive_pillar feature row");
        assert_eq!(hive.entries.len(), 17, "hive_pillar entries");
        assert_eq!(hive.carvers, 0, "hive_pillar carvers");
        let mut steps: Vec<u8> = hive.entries.iter().map(|entry| entry.step).collect();
        steps.dedup();
        assert_eq!(steps, [0, 3, 4, 5, 6, 8], "hive_pillar steps");
        for row in feature_data::BIOME_FEATURES {
            assert_eq!(row.carvers, 0, "{}: the jar declares no carvers", row.biome);
            for entry in row.entries {
                assert!(entry.kind.contains(':'), "{} has no type", entry.id);
            }
        }
    }

    /// The readout the in-game leg parses: exact counts, never the absence of
    /// an error. An unknown biome is refused with its own text.
    #[test]
    fn the_features_readout_prints_the_jar_lists() {
        assert_eq!(
            features_line("the_bumblezone:hive_pillar"),
            "the_bumblezone:hive_pillar features: 17 entries in steps 0,3,4,5,6,8; \
             carvers 0; 17 placed ids -> 14 types (6 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:web_wall (step 5); \
             carried the_bumblezone:web_bridge_lower (step 5); \
             carried the_bumblezone:web_bridge_upper (step 5); \
             carried the_bumblezone:honey_crystals_uncommon (step 6); \
             carried the_bumblezone:sticky_honey_residue_feature (step 6)"
        );
        assert_eq!(
            features_line("the_bumblezone:crystal_canyon"),
            "the_bumblezone:crystal_canyon features: 22 entries in steps 0,3,4,5,6,7,8; \
             carvers 0; 22 placed ids -> 14 types (8 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:web_wall (step 5); \
             carried the_bumblezone:web_bridge_lower (step 5); \
             carried the_bumblezone:web_bridge_upper (step 5); \
             carried the_bumblezone:honey_crystals_super_common (step 6); \
             carried the_bumblezone:honey_crystals_common (step 6); \
             carried the_bumblezone:sticky_honey_residue_feature (step 6); \
             carried the_bumblezone:sticky_honey_residue_common (step 6)"
        );
        assert_eq!(
            features_line("the_bumblezone:hive_wall"),
            "the_bumblezone:hive_wall features: 17 entries in steps 0,3,4,5,6,8; \
             carvers 0; 17 placed ids -> 14 types (6 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:web_wall (step 5); \
             carried the_bumblezone:web_bridge_lower (step 5); \
             carried the_bumblezone:web_bridge_upper (step 5); \
             carried the_bumblezone:honey_crystals_common (step 6); \
             carried the_bumblezone:sticky_honey_residue_feature (step 6)"
        );
        assert_eq!(
            features_line("the_bumblezone:sugar_water_floor"),
            "the_bumblezone:sugar_water_floor features: 22 entries in steps 0,3,4,5,6,7,8; \
             carvers 0; 22 placed ids -> 14 types (6 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:web_wall (step 5); \
             carried the_bumblezone:web_bridge_lower (step 5); \
             carried the_bumblezone:web_bridge_upper (step 5); \
             carried the_bumblezone:honey_crystals_rare (step 6); \
             carried the_bumblezone:sticky_honey_residue_feature (step 6)"
        );
        assert_eq!(
            features_line("the_bumblezone:floral_meadow"),
            "the_bumblezone:floral_meadow features: 22 entries in steps 0,3,4,5,6,7,8; \
             carvers 0; 22 placed ids -> 13 types (3 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:carvable_wax_roads (step 0); \
             carried the_bumblezone:web_wall (step 5)"
        );
        assert_eq!(
            features_line("the_bumblezone:bumbling_beepartments"),
            "the_bumblezone:bumbling_beepartments features: 12 entries in steps 0,3,4,5,6,8; \
             carvers 0; 12 placed ids -> 10 types (5 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0); \
             carried the_bumblezone:web_wall (step 5); \
             carried the_bumblezone:web_ceiling_middle (step 5); \
             carried the_bumblezone:sticky_honey_residue_feature (step 6)"
        );
        assert_eq!(
            features_line("the_bumblezone:howling_constructs"),
            "the_bumblezone:howling_constructs features: 27 entries in steps 0,3,4,5,6,7,8; \
             carvers 0; 27 placed ids -> 14 types (7 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:wax_and_stone_surface_bands (step 0); \
             carried the_bumblezone:web_wall (step 5); \
             carried the_bumblezone:honey_crystals_rare (step 6); \
             carried the_bumblezone:sticky_honey_residue_feature (step 6); \
             carried the_bumblezone:sticky_honey_residue_common_ceiling (step 6); \
             carried the_bumblezone:sticky_honey_residue_common_floor (step 6)"
        );
        assert_eq!(
            features_line("the_bumblezone:pollinated_fields"),
            "the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; \
             carvers 0; 19 placed ids -> 13 types (6 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:pollinated_caves (step 0); \
             carried the_bumblezone:pollinated_surface_thin (step 4); \
             carried the_bumblezone:web_wall (step 5); \
             carried the_bumblezone:honey_crystals_rare (step 6); \
             carried the_bumblezone:sticky_honey_residue_feature (step 6)"
        );
        assert_eq!(
            features_line("the_bumblezone:pollinated_pillar"),
            "the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8; \
             carvers 0; 14 placed ids -> 13 types (6 carried); \
             carried the_bumblezone:beehive_beeswax_boundaries (step 0); \
             carried the_bumblezone:pollinated_caves (step 0); \
             carried the_bumblezone:pollinated_surface_thick (step 4); \
             carried the_bumblezone:web_wall (step 5); \
             carried the_bumblezone:honey_crystals_rare (step 6); \
             carried the_bumblezone:sticky_honey_residue_feature (step 6)"
        );
        assert_eq!(
            features_line("the_bumblezone:no_such_biome"),
            "the_bumblezone:no_such_biome features: unknown biome"
        );
    }

    /// RED FIRST (slice 0.1.17): the wax boundary feature writes the level's
    /// bottom seven and top six layers, the ceiling first (the jar's draw
    /// order), and only rows past the fourth edge layer draw a random.
    #[test]
    fn the_wax_boundaries_follow_the_jars_layers() {
        let layers = wax_boundary_layers(0, 255);
        assert_eq!(layers.len(), 13, "six ceiling rows and seven floor rows");
        assert_eq!(layers[0], (255, 1), "the ceiling starts at the top");
        assert_eq!(layers[5], (250, 6), "the sixth ceiling row");
        assert_eq!(layers[6], (0, 0), "the floor starts at the bottom");
        assert_eq!(layers[12], (6, 6), "the seventh floor row");
        let drawing: Vec<(i32, i32)> = layers
            .iter()
            .copied()
            .filter(|&(_, diff)| wax_layer_threshold(diff).is_some())
            .collect();
        assert_eq!(drawing, [(251, 5), (250, 6), (5, 5), (6, 6)]);
        assert_eq!(wax_layer_threshold(4), None, "the first four rows are full");
        assert_eq!(wax_layer_threshold(5), Some(1.0 / 3.0));
        assert_eq!(wax_layer_threshold(6), Some(2.0 / 3.0));
    }

    /// RED FIRST (slice 0.1.20): the jar's `carvable_wax_roads` uses
    /// OpenSimplex2 `noise3_ImproveXZ`; these bit patterns come from the
    /// reference implementation for the seeded inputs the oracle pins.
    #[test]
    fn the_open_simplex_noise_matches_the_reference_vectors() {
        let vectors = [
            (
                20_261_105_i64,
                0.0_f64,
                0.0_f64,
                0.022_25_f64,
                0x3d44_4caa_u32,
            ),
            (20_261_105, 0.022_25, 0.0, 0.022_25, 0xbc7c_4419),
            (20_261_105, 0.5, 0.0, 3.5, 0x3e44_4fdc),
            (20_261_105, 5.0 * 0.022_25, 0.0, 7.0 * 0.022_25, 0x3c62_a3f1),
            (0, 0.3, -0.7, 1.1, 0xbf33_8911),
            (1, 0.3, -0.7, 1.1, 0x3f58_bebb),
            (-1, 0.3, -0.7, 1.1, 0xbf26_c6df),
            (1_234_567_890_123, 0.3, -0.7, 1.1, 0x3f08_4733),
        ];
        for (seed, x, y, z, want) in vectors {
            let got = open_simplex_noise3_improve_xz(seed, x, y, z).to_bits();
            assert_eq!(
                got, want,
                "noise3_ImproveXZ({seed}, {x}, {y}, {z}) = {got:#010x}, want {want:#010x}"
            );
        }
    }

    /// RED FIRST (slice 0.1.20): the seed hash and the block-to-quart biome
    /// zoom the jar's `getBiome(pos)` check resolves to (horizon-core's
    /// BiomeZoom; the vectors are re-derived by tools/terrain_noise.py).
    #[test]
    fn the_biome_zoom_matches_the_games_quart_choice() {
        assert_eq!(obfuscate_seed(20_261_105), -8_941_264_170_875_653_945);
        let vectors = [
            ([0, 0, 0], [-1, 0, -1]),
            ([8, 70, 8], [2, 17, 2]),
            ([-239, 70, 10], [-60, 17, 2]),
            ([-238, 70, 9], [-60, 17, 2]),
            ([-237, 70, 1], [-60, 17, 0]),
            ([-256, 100, -228], [-65, 24, -57]),
            ([3456, 70, 4224], [864, 17, 1055]),
            ([100, 40, -37], [25, 10, -9]),
            ([-1, 63, -1], [-1, 15, -1]),
        ];
        for (block, want) in vectors {
            assert_eq!(
                zoomed_quart(block, 20_261_105),
                want,
                "zoomed quart for {block:?}"
            );
        }
    }

    /// RED FIRST (slice 0.1.20): the jar's `carvable_wax_roads` bands and
    /// z-skip on the OpenSimplex2 draw. The two cell draws are the oracle's
    /// values for the carried floral_meadow chunk (-15,0); the rest pins the
    /// float thresholds and the `zSkipping` steps.
    #[test]
    fn the_wax_roads_follow_the_jars_bands() {
        let bricks =
            open_simplex_noise3_improve_xz(20_261_105, -239.0 * 0.022_25, 0.0, 10.0 * 0.022_25);
        let flower =
            open_simplex_noise3_improve_xz(20_261_105, -238.0 * 0.022_25, 0.0, 9.0 * 0.022_25);
        assert_eq!(wax_road_carving(bricks), Some(WaxRoadCarving::Bricks));
        assert_eq!(wax_road_carving(flower), Some(WaxRoadCarving::Flower));
        assert_eq!(wax_road_carving(0.0), Some(WaxRoadCarving::Bricks));
        assert_eq!(wax_road_carving(0.049), Some(WaxRoadCarving::Bricks));
        assert_eq!(wax_road_carving(0.05), Some(WaxRoadCarving::Flower));
        assert_eq!(wax_road_carving(0.11), Some(WaxRoadCarving::Flower));
        assert_eq!(wax_road_carving(0.112), None);
        assert_eq!(wax_road_z_skip(0.112), None);
        assert_eq!(wax_road_z_skip(0.121), Some(0));
        assert_eq!(wax_road_z_skip(0.6), Some(1));
        assert_eq!(wax_road_z_skip(0.9), Some(7));
        assert_eq!(wax_road_z_skip(1.0), Some(8));
    }

    /// RED FIRST (slice 0.1.21): the jar's
    /// `glistering_honey_crystal_ceiling_bands` draws OpenSimplex2 at
    /// `(x * 0.015, 0, z * 0.015)`: `noise^2 < 0.0175f` fills up to seven
    /// filled porous honeycomb blocks upward from the ceiling bottom,
    /// `noise - 0.21f > 0` skips z columns, and the rest leaves the column
    /// alone. The two cell draws are the oracle's values for the carried
    /// bumbling_beepartments chunk (-16,-15); the rest pins the float
    /// thresholds and the `zSkipping` steps.
    #[test]
    fn the_glistering_ceiling_bands_follow_the_jars_bands() {
        let placed =
            open_simplex_noise3_improve_xz(20_261_105, -256.0 * 0.015, 0.0, -228.0 * 0.015);
        assert_eq!(placed.to_bits(), 0x3da8_1613);
        assert_eq!(glistering_ceiling_band(placed), GlisteringCeilingBand::Fill);
        let diff = open_simplex_noise3_improve_xz(20_261_105, -256.0 * 0.015, 0.0, -229.0 * 0.015);
        assert_eq!(diff.to_bits(), 0x3db2_8091);
        assert_eq!(glistering_ceiling_band(diff), GlisteringCeilingBand::Fill);
        assert_eq!(GLISTERING_BAND_HEIGHT, 7);
        assert_eq!(glistering_ceiling_band(0.0), GlisteringCeilingBand::Fill);
        assert_eq!(glistering_ceiling_band(0.13), GlisteringCeilingBand::Fill);
        assert_eq!(glistering_ceiling_band(0.1323), GlisteringCeilingBand::None);
        assert_eq!(glistering_ceiling_band(0.21), GlisteringCeilingBand::None);
        assert_eq!(
            glistering_ceiling_band(0.22),
            GlisteringCeilingBand::Skip(0)
        );
        assert_eq!(
            glistering_ceiling_band(0.61),
            GlisteringCeilingBand::Skip(1)
        );
        assert_eq!(
            glistering_ceiling_band(0.71),
            GlisteringCeilingBand::Skip(1)
        );
        assert_eq!(
            glistering_ceiling_band(0.72),
            GlisteringCeilingBand::Skip(2)
        );
        assert_eq!(
            glistering_ceiling_band(0.81),
            GlisteringCeilingBand::Skip(3)
        );
        assert_eq!(
            glistering_ceiling_band(0.91),
            GlisteringCeilingBand::Skip(4)
        );
        assert_eq!(
            glistering_ceiling_band(1.02),
            GlisteringCeilingBand::Skip(5)
        );
    }

    /// RED FIRST (slice 0.1.22): the jar's OpenSimplex2F (the class the
    /// `wax_and_stone_surface_bands` feature constructs with the level seed)
    /// and its `noise3_Classic(x, z, 0)` draws. These double bit patterns are
    /// the jar's own class run on the JVM; tools/wax_stone_oracle.py pins the
    /// same vectors independently.
    #[test]
    fn the_open_simplex2f_noise_matches_the_jars_vectors() {
        let vectors = [
            (
                20_261_105_i64,
                -2.39_f64,
                0.1_f64,
                0.0_f64,
                0x3fcf_4c79_33a0_0f89_u64,
            ),
            (20_261_105, -2.56, -2.28, 0.0, 0xbfdc_41eb_6aad_6111),
            (20_261_105, -0.7, 1.3, 0.0, 0xbfd6_aa59_45e9_acfa),
            (0, 0.3, -0.7, 1.1, 0x3fc5_56fd_0603_5578),
            (1, 0.3, -0.7, 1.1, 0xbfdc_2421_a506_2119),
            (-1, 0.3, -0.7, 1.1, 0xbfd3_5c93_9a9e_b5cb),
            (1_234_567_890_123, 0.3, -0.7, 1.1, 0xbfb4_64bb_30c5_34a9),
        ];
        for (seed, x, y, z, want) in vectors {
            let got = OpenSimplex2f::new(seed).noise3_classic(x, y, z).to_bits();
            assert_eq!(
                got, want,
                "OpenSimplex2F({seed}).noise3_Classic({x}, {y}, {z}) = {got:#018x}, want {want:#018x}"
            );
        }
    }

    /// RED FIRST (slice 0.1.22): the jar's `wax_and_stone_surface_bands` two
    /// band stages: `noise1^2` picks `carvable_wax[carving=grate|bricks]`
    /// (`< 0.008f`, `< 0.023f`, and the `> 0.3f` outer bands), otherwise
    /// `noise2^2` picks `sugar_infused_cobblestone|stone` (`< 0.01f`,
    /// `< 0.04f`, and the `> 0.3f` outer bands). The five cell pairs are the
    /// pinned chunk (-64,-20) cells of tools/wax_stone_oracle.py.
    #[test]
    fn the_wax_and_stone_bands_follow_the_jars_bands() {
        let noise = OpenSimplex2f::new(20_261_105);
        let draws = |bx: f64, bz: f64| {
            (
                noise.noise3_classic(bx * 0.01, bz * 0.01, 0.0),
                noise.noise3_classic(bx * -0.011, bz * -0.011, 0.0),
            )
        };
        let (grate1, grate2) = draws(-1012.0, -312.0);
        assert_eq!(grate1.to_bits(), 0x3fa6_0986_2c92_2388);
        assert_eq!(grate2.to_bits(), 0xbfdb_1ff8_4037_ab61);
        assert_eq!(
            wax_and_stone_band(grate1, grate2),
            Some(WaxStoneBand::WaxGrate)
        );
        let (bricks1, bricks2) = draws(-1018.0, -309.0);
        assert_eq!(bricks1.to_bits(), 0x3fc2_ee18_3e84_9439);
        assert_eq!(bricks2.to_bits(), 0xbfe0_be17_c119_2e56);
        assert_eq!(
            wax_and_stone_band(bricks1, bricks2),
            Some(WaxStoneBand::WaxBricks)
        );
        let (stone1, stone2) = draws(-1024.0, -320.0);
        assert_eq!(stone1.to_bits(), 0x3fde_8854_c5aa_3456);
        assert_eq!(stone2.to_bits(), 0xbfc6_9f80_fa80_ab24);
        assert_eq!(
            wax_and_stone_band(stone1, stone2),
            Some(WaxStoneBand::SugarStone)
        );
        let (cobble1, cobble2) = draws(-1010.0, -320.0);
        assert_eq!(cobble1.to_bits(), 0x3fcb_1602_7783_67fe);
        assert_eq!(cobble2.to_bits(), 0xbfb7_f8e7_c5d8_ac3c);
        assert_eq!(
            wax_and_stone_band(cobble1, cobble2),
            Some(WaxStoneBand::SugarCobblestone)
        );
        let (none1, none2) = draws(-1024.0, -319.0);
        assert_eq!(none1.to_bits(), 0x3fdd_adc3_fbc3_7268);
        assert_eq!(none2.to_bits(), 0xbfca_49a1_b54b_0399);
        assert_eq!(wax_and_stone_band(none1, none2), None);
        assert_eq!(wax_and_stone_band(0.0, 0.0), Some(WaxStoneBand::WaxGrate));
        assert_eq!(wax_and_stone_band(0.08, 0.0), Some(WaxStoneBand::WaxGrate));
        assert_eq!(wax_and_stone_band(0.09, 0.0), Some(WaxStoneBand::WaxBricks));
        assert_eq!(wax_and_stone_band(0.15, 0.0), Some(WaxStoneBand::WaxBricks));
        assert_eq!(wax_and_stone_band(0.152, 0.25), None);
        assert_eq!(wax_and_stone_band(0.56, 0.0), Some(WaxStoneBand::WaxBricks));
        assert_eq!(wax_and_stone_band(0.65, 0.0), Some(WaxStoneBand::WaxGrate));
        assert_eq!(wax_and_stone_band(0.8, 0.0), Some(WaxStoneBand::WaxBricks));
        assert_eq!(wax_and_stone_band(0.85, 0.25), None);
        assert_eq!(
            wax_and_stone_band(0.3, 0.05),
            Some(WaxStoneBand::SugarCobblestone)
        );
        assert_eq!(
            wax_and_stone_band(0.3, 0.15),
            Some(WaxStoneBand::SugarStone)
        );
        assert_eq!(wax_and_stone_band(0.3, 0.25), None);
        assert_eq!(
            wax_and_stone_band(0.3, 0.56),
            Some(WaxStoneBand::SugarStone)
        );
        assert_eq!(
            wax_and_stone_band(0.3, 0.65),
            Some(WaxStoneBand::SugarCobblestone)
        );
        assert_eq!(wax_and_stone_band(0.3, 0.8), Some(WaxStoneBand::SugarStone));
        assert_eq!(wax_and_stone_band(0.3, 0.85), None);
    }

    /// RED FIRST (slice 0.1.23): the jar's `layered_block_surface` draws
    /// `OpenSimplex2F(seed).noise3_Classic(x * 0.035f, y * 0.015f + height,
    /// z * 0.035f)` for the top placed block, maps `|noise|` to a layer height
    /// in 1..=8, halves it for a fuzz-into neighbour pile, and draws the rare
    /// state only when `height < configHeight || layerHeight == 8`. The three
    /// draws are the pinned chunk (-3,1) cells of tools/layered_surface_oracle.py.
    #[test]
    fn the_layered_surface_bands_follow_the_jars_rule() {
        let noise = OpenSimplex2f::new(20_261_105);
        let rare = layered_surface_noise(&noise, -40, 60, 18, 1);
        assert_eq!(rare.to_bits(), 0xbfee_ea1b_beaf_6cc9);
        let layer8 = layered_surface_noise(&noise, -42, 58, 17, 1);
        assert_eq!(layer8.to_bits(), 0xbfee_e18f_8d0f_50ec);
        let layer5 = layered_surface_noise(&noise, -48, 55, 16, 1);
        assert_eq!(layer5.to_bits(), 0xbfe0_4680_751a_346d);
        assert_eq!(layered_surface_layer_height(rare), 8);
        assert_eq!(layered_surface_layer_height(layer8), 8);
        assert_eq!(layered_surface_layer_height(layer5), 5);
        assert_eq!(layered_surface_layer_height(-0.124_402_227_799_944_5), 3);
        assert_eq!(layered_surface_layer_height(0.0), 3);
        assert_eq!(layered_surface_layer_height(0.95), 7);
        assert_eq!(layered_surface_layer_height(0.96), 8);
        assert_eq!(layered_surface_layer_height(-1.0), 8);
        assert_eq!(layered_surface_lower_pile(8), 4);
        assert_eq!(layered_surface_lower_pile(5), 2);
        assert_eq!(layered_surface_lower_pile(3), 1);
        assert_eq!(layered_surface_lower_pile(1), 1);
        assert!(layered_surface_rare_eligible(1, 1, 8));
        assert!(!layered_surface_rare_eligible(1, 1, 7));
        assert!(layered_surface_rare_eligible(1, 3, 8));
        assert!(layered_surface_rare_eligible(2, 3, 5));
        assert!(layered_surface_rare_eligible(3, 3, 8));
        assert!(!layered_surface_rare_eligible(3, 3, 7));
        assert_eq!(
            LAYERED_SURFACE_FUZZ_DIRECTIONS,
            [[0, -2], [2, 0], [0, 2], [-2, 0]]
        );
        let pollinated: &[&str] = &[
            "the_bumblezone:pollinated_pillar",
            "the_bumblezone:pollinated_fields",
        ];
        assert_eq!(
            biome_tag_members("the_bumblezone:pollinated"),
            Some(pollinated)
        );
        assert_eq!(
            biome_tag_members("#the_bumblezone:pollinated"),
            biome_tag_members("the_bumblezone:pollinated")
        );
        assert_eq!(biome_tag_members("the_bumblezone:no_such_tag"), None);
    }

    /// RED FIRST (slice 0.1.24): the jar's `pollinated_caves` feature draws two
    /// OpenSimplex2F noises (the level seed and seed + 3451) at
    /// `(x * 0.01, z * 0.01, y * 0.0325)`, adds the `(30f - yOffset) / 90f`
    /// height pressure, carves `final < 0.015f`, writes the filled porous
    /// shell in `0.0105f..0.015f` when `(noise * 3) % 2 < 0.35`, and writes
    /// `pile_of_pollen[layers = (int) max(min((noise + 1) * 3, 8), 1)]` with
    /// `abs((int)((noise * 1000) % 0.8)) * 4 + 2` (always 2) cave air above.
    /// The noise vectors are the jar's own OpenSimplex2F class run on the JVM;
    /// the cell values are the pinned chunk (-18,-15) cells of
    /// tools/pollinated_caves_oracle.py.
    #[test]
    fn the_pollinated_caves_rule_follows_the_jars_rule() {
        let seed = 20_261_105_i64;
        let noise1 = OpenSimplex2f::new(seed);
        let noise2 = OpenSimplex2f::new(seed + POLLINATED_CAVES_SEED_OFFSET);
        let cells = [
            (
                -48,
                40,
                16,
                0x3fcd_3034_a05e_303e_u64,
                0x3f42_c265_120e_dc76_u64,
            ),
            (-42, 17, 59, 0x3fd1_e659_9de2_8022, 0x3fe7_bcf5_82cc_1939),
            (-40, 100, 24, 0xbf98_7954_6482_f3c7, 0xbfcc_7a82_dfa4_98b1),
            (-1, 0, 0, 0xbf59_24ac_7787_12e9, 0xbf9d_8a45_3fe8_318b),
        ];
        for (x, y, z, want1, want2) in cells {
            let got1 = pollinated_caves_noise(&noise1, x, y, z).to_bits();
            let got2 = pollinated_caves_noise(&noise2, x, y, z).to_bits();
            assert_eq!(got1, want1, "noise1 at ({x},{y},{z})");
            assert_eq!(got2, want2, "noise2 at ({x},{y},{z})");
        }
        assert_eq!(
            pollinated_caves_height_pressure(15).to_bits(),
            0x3fc5_5555_6000_0000
        );
        assert_eq!(
            pollinated_caves_height_pressure(29).to_bits(),
            0x3f86_c16c_2000_0000
        );
        assert_eq!(pollinated_caves_height_pressure(30), 0.0);
        assert_eq!(pollinated_caves_height_pressure(31), 0.0);
        assert_eq!(pollinated_caves_height_pressure(241), 0.0);
        assert!(pollinated_caves_height_pressure(15) > POLLINATED_CAVES_CAVE_LIMIT);
        assert!(pollinated_caves_height_pressure(29) < POLLINATED_CAVES_CAVE_LIMIT);
        // The pinned chunk (-18,-15) cells: (-288,31,-234) cave_air,
        // (-288,30,-234) pile_of_pollen[layers=3], (-288,29,-232) shell,
        // (-288,36,-240) untouched differential.
        let value_at = |x: i32, y: i32, z: i32| {
            let n1 = pollinated_caves_noise(&noise1, x, y, z).abs();
            let n2 = pollinated_caves_noise(&noise2, x, y, z);
            (n1, pollinated_caves_cave_value(n1, n2, y))
        };
        let (cave_n1, cave) = value_at(-288, 31, -234);
        assert_eq!(cave_n1.to_bits(), 0x3f8d_de10_9458_3a3f);
        assert_eq!(cave.to_bits(), 0x3f7a_1c6b_9194_5c56);
        assert!(cave < POLLINATED_CAVES_CAVE_LIMIT);
        assert!(cave <= POLLINATED_CAVES_SHELL_LIMIT);
        let (_, pile) = value_at(-288, 30, -234);
        assert_eq!(pile.to_bits(), 0x3f60_89a7_5c18_a498);
        assert!(pile < POLLINATED_CAVES_CAVE_LIMIT);
        let (shell_n1, shell) = value_at(-288, 29, -232);
        assert_eq!(shell.to_bits(), 0x3f88_b8a7_b96d_92fc);
        assert!(shell > POLLINATED_CAVES_SHELL_LIMIT && shell < POLLINATED_CAVES_CAVE_LIMIT);
        assert!(pollinated_caves_shell_phase(shell_n1));
        let (_, diff) = value_at(-288, 36, -240);
        assert_eq!(diff.to_bits(), 0x3fc8_87e5_1bea_854d);
        assert!(diff >= POLLINATED_CAVES_CAVE_LIMIT);
        for (noise, want) in [(0.0, 3), (0.037, 3), (0.5, 4), (1.0, 6)] {
            assert_eq!(pollinated_caves_pile_layers(noise), want, "layers({noise})");
        }
        for noise in [0.0, 0.001, 0.017, 0.036_999, 0.1, 0.5] {
            assert_eq!(
                pollinated_caves_carve_height(noise),
                2,
                "carve height({noise})"
            );
        }
        assert!(pollinated_caves_shell_phase(0.0));
        assert!(!pollinated_caves_shell_phase(0.12));
        for (value, want) in [(0.0, 0), (0.19, 0), (0.2, 2), (0.4, 4), (0.6, 6), (0.99, 6)] {
            assert_eq!(pollinated_caves_dz_skip(value), want, "dz skip({value})");
        }
        assert_eq!(pollinated_caves_section_skip(15), 17);
        assert_eq!(pollinated_caves_section_skip(16), 33);
        assert_eq!(pollinated_caves_section_skip(17), 33);
        assert_eq!(pollinated_caves_section_skip(32), 49);
        assert_eq!(pollinated_caves_section_skip(208), 225);
        assert_eq!(pollinated_caves_section_skip(225), 241);
        assert_eq!(pollinated_caves_section_skip(240), 257);
        assert_eq!(
            FORCE_CAVE_TO_NOT_CARVE_TAG,
            "the_bumblezone:worldgen_checks/force_cave_to_not_carve"
        );
        assert_eq!(POLLINATED_CAVES_XZ_SCALE, 0.01);
        assert_eq!(POLLINATED_CAVES_Y_SCALE, 0.0325);
        assert_eq!(POLLINATED_CAVES_SEED_OFFSET, 3451);
        assert_eq!(POLLINATED_CAVES_NOISE_GATE, 0.037);
        assert_eq!(POLLINATED_CAVES_CAVE_LIMIT, 0.015_f32 as f64);
        assert_eq!(POLLINATED_CAVES_SHELL_LIMIT, 0.0105_f32 as f64);
        assert_eq!(POLLINATED_CAVES_SHELL_PHASE, 0.35);
    }

    /// Every type the port claims to place must be a type the jar's biomes
    /// actually reference; a carried entry with no reference would be a claim
    /// the contract cannot back.
    #[test]
    fn the_carried_types_are_referenced_by_the_biomes() {
        assert_eq!(
            CARRIED_TYPES.as_slice(),
            [
                "the_bumblezone:beehive_beeswax_boundaries",
                "the_bumblezone:carvable_wax_roads",
                "the_bumblezone:glistering_honey_crystal_ceiling_bands",
                "the_bumblezone:wax_and_stone_surface_bands",
                "the_bumblezone:layered_block_surface",
                "the_bumblezone:pollinated_caves",
                "the_bumblezone:web_wall",
                "the_bumblezone:sticky_honey_residue_feature",
                "the_bumblezone:web_ceiling",
                "the_bumblezone:web_bridge",
                "the_bumblezone:honey_crystals_feature"
            ],
            "the eleven feature types this port installs"
        );
        for kind in CARRIED_TYPES {
            assert!(
                feature_data::BIOME_FEATURES
                    .iter()
                    .any(|row| row.entries.iter().any(|entry| entry.kind == kind)),
                "{kind} is not referenced by any carried biome"
            );
        }
        for biome in [
            "the_bumblezone:pollinated_fields",
            "the_bumblezone:pollinated_pillar",
        ] {
            let row = feature_data::BIOME_FEATURES
                .iter()
                .find(|row| row.biome == biome)
                .expect("carried pollinated biome");
            assert!(
                row.entries.iter().any(|entry| {
                    entry.step == 0
                        && entry.id == "the_bumblezone:pollinated_caves"
                        && entry.kind == "the_bumblezone:pollinated_caves"
                }),
                "{biome} does not reference pollinated_caves in step 0"
            );
        }
        for biome in [
            "the_bumblezone:crystal_canyon",
            "the_bumblezone:hive_pillar",
            "the_bumblezone:hive_wall",
            "the_bumblezone:sugar_water_floor",
        ] {
            let row = feature_data::BIOME_FEATURES
                .iter()
                .find(|row| row.biome == biome)
                .expect("carried web_bridge biome");
            for id in [
                "the_bumblezone:web_bridge_lower",
                "the_bumblezone:web_bridge_upper",
            ] {
                assert!(
                    row.entries.iter().any(|entry| {
                        entry.step == 5
                            && entry.id == id
                            && entry.kind == "the_bumblezone:web_bridge"
                    }),
                    "{biome} does not reference {id} in step 5"
                );
            }
        }
        for (biome, id) in [
            (
                "the_bumblezone:crystal_canyon",
                "the_bumblezone:honey_crystals_super_common",
            ),
            (
                "the_bumblezone:crystal_canyon",
                "the_bumblezone:honey_crystals_common",
            ),
            (
                "the_bumblezone:hive_pillar",
                "the_bumblezone:honey_crystals_uncommon",
            ),
            (
                "the_bumblezone:hive_wall",
                "the_bumblezone:honey_crystals_common",
            ),
            (
                "the_bumblezone:howling_constructs",
                "the_bumblezone:honey_crystals_rare",
            ),
            (
                "the_bumblezone:pollinated_fields",
                "the_bumblezone:honey_crystals_rare",
            ),
            (
                "the_bumblezone:pollinated_pillar",
                "the_bumblezone:honey_crystals_rare",
            ),
            (
                "the_bumblezone:sugar_water_floor",
                "the_bumblezone:honey_crystals_rare",
            ),
        ] {
            let row = feature_data::BIOME_FEATURES
                .iter()
                .find(|row| row.biome == biome)
                .expect("carried honey crystal biome");
            assert!(
                row.entries.iter().any(|entry| {
                    entry.step == 6
                        && entry.id == id
                        && entry.kind == "the_bumblezone:honey_crystals_feature"
                }),
                "{biome} does not reference {id} in step 6"
            );
        }
        for biome in BIOMES {
            let row = feature_data::BIOME_FEATURES
                .iter()
                .find(|row| row.biome == biome)
                .expect("carried biome");
            assert!(
                row.entries.iter().any(|entry| {
                    entry.step == 5
                        && entry.id == "the_bumblezone:web_wall"
                        && entry.kind == "the_bumblezone:web_wall"
                }),
                "{biome} does not reference web_wall in step 5"
            );
            assert_eq!(
                row.entries.iter().any(|entry| {
                    entry.step == 6
                        && entry.id == "the_bumblezone:sticky_honey_residue_feature"
                        && entry.kind == "the_bumblezone:sticky_honey_residue_feature"
                }),
                biome != "the_bumblezone:floral_meadow",
                "{biome}: sticky_honey_residue_feature in step 6"
            );
        }
    }

    /// RED FIRST (slice 0.1.4): the nine biome files' climate and effects
    /// values must be carried as values, not only their spawner lists. Each
    /// row is read from the jar by `tools/attribute_contract.py`; the 26.3
    /// decoder reads `temperature`, `downfall`, `effects.water_color` and the
    /// `minecraft:visual/{sky,fog,water_fog}_color` attributes.
    #[test]
    fn the_attribute_contract_matches_the_jars_biomes() {
        for biome in BIOMES {
            assert!(
                attribute_data::BIOME_ATTRIBUTES
                    .iter()
                    .any(|row| row.biome == biome),
                "missing attribute row for {biome}"
            );
        }
        let hive = attributes("the_bumblezone:hive_pillar").expect("hive_pillar attributes");
        assert_eq!(hive.temperature, 1.85, "hive_pillar temperature");
        assert_eq!(hive.downfall, 0.5, "hive_pillar downfall");
        assert_eq!(hive.sky, 16759808, "hive_pillar sky");
        assert_eq!(hive.fog, 12638463, "hive_pillar fog");
        assert_eq!(hive.water, 13429759, "hive_pillar water");
        assert_eq!(hive.water_fog, 12351267, "hive_pillar water_fog");
        assert_eq!(hive.foliage, 7593531, "hive_pillar foliage");
        assert_eq!(hive.grass, 7600187, "hive_pillar grass");
        for row in attribute_data::BIOME_ATTRIBUTES {
            assert_eq!(
                row.temperature, 1.85,
                "{}: the jar's temperature",
                row.biome
            );
            assert_eq!(row.downfall, 0.5, "{}: the jar's downfall", row.biome);
        }
    }

    /// The spawn-cost overlay is the jar's per-entity values, carried rather
    /// than dropped: hive_pillar names five entries (the jar's top-level
    /// `spawn_costs`), and a biome the jar gives none keeps an empty list.
    #[test]
    fn the_spawn_cost_overlay_keeps_the_jars_entries() {
        let hive = attributes("the_bumblezone:hive_pillar").expect("hive_pillar attributes");
        assert_eq!(hive.spawn_costs.len(), 5, "hive_pillar spawn costs");
        assert_eq!(
            hive.spawn_costs[0],
            SpawnCost {
                entity: "minecraft:cave_spider",
                energy_budget: 0.02,
                charge: 8.0,
            },
            "the cave spider cost keeps both values"
        );
        let empty = attributes("the_bumblezone:bumbling_beepartments")
            .expect("bumbling_beepartments attributes");
        assert!(
            empty.spawn_costs.is_empty(),
            "the jar declares no spawn costs in bumbling_beepartments"
        );
    }

    /// The readout the in-game leg parses: the exact climate line and the
    /// cost overlay, never the absence of an error. An unknown biome is
    /// refused with its own text.
    #[test]
    fn the_biome_readout_prints_the_jar_contract() {
        assert_eq!(
            biome_line("the_bumblezone:hive_pillar"),
            "the_bumblezone:hive_pillar biome: temperature=1.85 downfall=0.5 \
             sky=16759808 fog=12638463 water=13429759 water_fog=12351267 \
             foliage=7593531 grass=7600187"
        );
        assert_eq!(
            biome_line("the_bumblezone:no_such_biome"),
            "the_bumblezone:no_such_biome biome: unknown biome"
        );
        assert_eq!(
            costs_line("the_bumblezone:hive_pillar"),
            "the_bumblezone:hive_pillar costs: 5 entries; \
             minecraft:cave_spider budget=0.02 charge=8; \
             minecraft:enderman budget=0.02 charge=3; \
             minecraft:phantom budget=0.01 charge=2.5; \
             minecraft:slime budget=0.1 charge=1; \
             minecraft:spider budget=0.03 charge=8"
        );
    }

    /// RED FIRST (slice 0.1.7): the readout of a biome's membership in a biome
    /// tag as the game's tag tables answer it (`LevelRef::biome_in_tag`). The
    /// tag prints canonically with its `#`, whether or not the caller typed it,
    /// and both refusals print their own text.
    #[test]
    fn the_biome_tag_readout_prints_membership() {
        let hive = "the_bumblezone:hive_pillar";
        let beep = "the_bumblezone:bumbling_beepartments";
        let missing = "the_bumblezone:no_such_biome";
        let main_tag = "#the_bumblezone:the_bumblezone";
        let pillars_tag = "the_bumblezone:pillars";
        let unknown = Err(DecodeGap::UnknownBiome);
        let no_level = Err(DecodeGap::LevelUnavailable);
        assert_eq!(
            biome_tag_line(hive, main_tag, Ok(true)),
            "the_bumblezone:hive_pillar in #the_bumblezone:the_bumblezone: true"
        );
        assert_eq!(
            biome_tag_line(beep, pillars_tag, Ok(false)),
            "the_bumblezone:bumbling_beepartments in #the_bumblezone:pillars: false"
        );
        assert_eq!(
            biome_tag_line(missing, main_tag, unknown),
            "the_bumblezone:no_such_biome in #the_bumblezone:the_bumblezone: unknown biome"
        );
        assert_eq!(
            biome_tag_line(hive, main_tag, no_level),
            "the_bumblezone:hive_pillar in #the_bumblezone:the_bumblezone: level unavailable"
        );
    }

    /// RED FIRST (slice 0.1.7): the eight biome tags the jar ships (its
    /// `tags/worldgen/biome/*.json`, the `has_structure/` folder excluded) must
    /// be carried as values in the jar's order. `tools/gen_biome_tags.py`
    /// compiles `tools/biome_contract.json` into `src/tag_data.rs` and the
    /// packed tag files.
    #[test]
    fn the_biome_tag_contract_matches_the_jars() {
        let tags = tag_data::BIOME_TAGS;
        assert_eq!(tags.len(), 8, "the jar ships eight biome tags");
        fn members(tag: &str) -> Vec<&'static str> {
            tag_data::BIOME_TAGS
                .iter()
                .filter(|row| row.tag == tag)
                .flat_map(|row| row.members)
                .copied()
                .collect()
        }
        assert_eq!(
            members("the_bumblezone:the_bumblezone"),
            BIOMES,
            "the main tag is every carried biome, in registry order"
        );
        let want_pillars = [
            "the_bumblezone:hive_pillar",
            "the_bumblezone:pollinated_pillar",
        ];
        assert_eq!(members("the_bumblezone:pillars"), want_pillars);
        let want_blobs = [
            "the_bumblezone:crystal_canyon",
            "the_bumblezone:hive_pillar",
        ];
        assert_eq!(members("the_bumblezone:blob_biomes"), want_blobs);
        let want_rare = [
            "the_bumblezone:floral_meadow",
            "the_bumblezone:howling_constructs",
            "the_bumblezone:bumbling_beepartments",
        ];
        assert_eq!(members("the_bumblezone:rare_blob_biomes"), want_rare);
        let want_sugar = ["the_bumblezone:sugar_water_floor"];
        assert_eq!(members("the_bumblezone:sugar_water"), want_sugar);
        let hive = "the_bumblezone:hive_pillar";
        let beep = "the_bumblezone:bumbling_beepartments";
        assert!(biome_in_tag(hive, "#the_bumblezone:pillars"));
        assert!(!biome_in_tag(beep, "the_bumblezone:pillars"));
    }

    /// RED FIRST (slice 0.1.5): the readout of the game's own decoded biome
    /// table. These are the exact lines the in-game leg asserts; the values are
    /// the jar contract's, as the 26.3 decoder holds them after reading the
    /// authored JSON. An omitted sky/fog declaration stays distinguishable from
    /// a colour, and both refusals print their own text.
    #[test]
    fn the_decoded_readout_prints_the_games_biome_view() {
        let floral = DecodedBiome {
            temperature: 1.85,
            downfall: 0.5,
            has_precipitation: false,
            frozen: false,
            sky: Some(16_757_248),
            fog: Some(12_638_463),
            water: 13_429_759,
            water_fog: 12_351_267,
        };
        assert_eq!(
            decoded_line("the_bumblezone:floral_meadow", Ok(floral)),
            "the_bumblezone:floral_meadow decoded: temperature=1.85 downfall=0.5 \
             sky=16757248 fog=12638463 water=13429759 water_fog=12351267 \
             precipitation=false frozen=false"
        );
        let hive = DecodedBiome {
            sky: Some(16_759_808),
            ..floral
        };
        assert_eq!(
            decoded_line("the_bumblezone:hive_pillar", Ok(hive)),
            "the_bumblezone:hive_pillar decoded: temperature=1.85 downfall=0.5 \
             sky=16759808 fog=12638463 water=13429759 water_fog=12351267 \
             precipitation=false frozen=false"
        );
        let omitted = DecodedBiome {
            sky: None,
            fog: None,
            ..floral
        };
        assert!(
            decoded_line("the_bumblezone:floral_meadow", Ok(omitted)).contains("sky=none fog=none"),
            "an omitted sky/fog declaration prints none"
        );
        assert_eq!(
            decoded_line("the_bumblezone:no_such_biome", Err(DecodeGap::UnknownBiome)),
            "the_bumblezone:no_such_biome decoded: unknown biome"
        );
        assert_eq!(
            decoded_line(
                "the_bumblezone:floral_meadow",
                Err(DecodeGap::LevelUnavailable)
            ),
            "the_bumblezone:floral_meadow decoded: level unavailable"
        );
    }

    /// The decoded view and the compiled contract are two readings of the same
    /// jar values: the game's decode of the authored JSON must print exactly the
    /// contract's numbers. A drift means the authored data or the formatter
    /// changed one of them.
    #[test]
    fn the_decoded_view_agrees_with_the_carried_contract() {
        for row in attribute_data::BIOME_ATTRIBUTES {
            let decoded = DecodedBiome {
                temperature: row.temperature,
                downfall: row.downfall,
                has_precipitation: false,
                frozen: false,
                sky: Some(row.sky),
                fog: Some(row.fog),
                water: row.water,
                water_fog: row.water_fog,
            };
            let line = decoded_line(row.biome, Ok(decoded));
            let contract = biome_line(row.biome);
            for field in [
                format!("temperature={}", row.temperature),
                format!("downfall={}", row.downfall),
                format!("sky={}", row.sky),
                format!("fog={}", row.fog),
                format!("water={}", row.water),
                format!("water_fog={}", row.water_fog),
            ] {
                assert!(
                    contract.contains(&field),
                    "{}: the contract lacks {field}: {contract}",
                    row.biome
                );
                assert!(
                    line.contains(&field),
                    "{}: the decoded line lacks {field}: {line}",
                    row.biome
                );
            }
        }
    }

    fn entry(
        entity: &str,
        weight: u32,
        min_count: u32,
        max_count: u32,
        constant: bool,
    ) -> DecodedSpawnEntry {
        DecodedSpawnEntry {
            entity: entity.to_owned(),
            weight,
            min: min_count,
            max: max_count,
            constant,
        }
    }

    fn category(name: &str, entries: Vec<DecodedSpawnEntry>) -> DecodedSpawnCategory {
        DecodedSpawnCategory {
            category: name.to_owned(),
            entries,
        }
    }

    /// RED FIRST (slice 0.1.6): the readout of the game's own decoded spawner
    /// table. The expected line is the jar's hive_pillar spawner values as the
    /// 26.3 decoder holds them after reading the authored JSON: all eight
    /// declared categories (empty ones included), each category's summed
    /// weight and entry count, and every entry's weight and count range.
    #[test]
    fn the_decoded_spawner_readout_prints_the_games_table() {
        let creature = vec![
            entry("minecraft:bee", 50, 4, 8, false),
            entry("the_bumblezone:honey_slime", 20, 1, 3, false),
            entry("the_bumblezone:beehemoth", 5, 1, 1, false),
            entry("the_bumblezone:variant_bee", 5, 1, 2, false),
        ];
        let monster = vec![
            entry("minecraft:slime", 20, 1, 1, false),
            entry("minecraft:spider", 2, 1, 1, false),
            entry("minecraft:cave_spider", 1, 1, 1, false),
            entry("minecraft:enderman", 2, 1, 1, false),
            entry("minecraft:phantom", 1, 1, 1, false),
        ];
        let hive = vec![
            category("ambient", Vec::new()),
            category("axolotls", Vec::new()),
            category("creature", creature),
            category("misc", Vec::new()),
            category("monster", monster),
            category("underground_water_creature", Vec::new()),
            category("water_ambient", Vec::new()),
            category("water_creature", Vec::new()),
        ];
        assert_eq!(
            spawners_decoded_line("the_bumblezone:hive_pillar", Ok(hive)),
            "the_bumblezone:hive_pillar spawns decoded: ambient weight=0 (0 entries) axolotls \
            weight=0 (0 entries) creature weight=80 (4 entries) [minecraft:bee weight=50 \
            count=4..=8; the_bumblezone:honey_slime weight=20 count=1..=3; \
            the_bumblezone:beehemoth weight=5 count=1..=1; the_bumblezone:variant_bee weight=5 \
            count=1..=2] misc weight=0 (0 entries) monster weight=26 (5 entries) \
            [minecraft:slime weight=20 count=1..=1; minecraft:spider weight=2 count=1..=1; \
            minecraft:cave_spider weight=1 count=1..=1; minecraft:enderman weight=2 count=1..=1; \
            minecraft:phantom weight=1 count=1..=1] underground_water_creature weight=0 (0 \
            entries) water_ambient weight=0 (0 entries) water_creature weight=0 (0 entries)"
        );
        assert_eq!(
            spawners_decoded_line("the_bumblezone:no_such_biome", Err(DecodeGap::UnknownBiome)),
            "the_bumblezone:no_such_biome spawns decoded: unknown biome"
        );
        assert_eq!(
            spawners_decoded_line(
                "the_bumblezone:hive_pillar",
                Err(DecodeGap::LevelUnavailable),
            ),
            "the_bumblezone:hive_pillar spawns decoded: level unavailable"
        );
    }

    /// The decoded table and the compiled contract are two readings of the
    /// same jar values: for every carried biome, a decoded table built from the
    /// contract's own entries must print each entity with its weight and both
    /// count bounds. A drift means the formatter (or the authored JSON) lost a
    /// value the contract kept.
    #[test]
    fn the_decoded_spawners_agree_with_the_carried_contract() {
        for (biome, categories) in spawner_data::SPAWNERS {
            let mut decoded = Vec::new();
            for name in SPAWN_CATEGORIES {
                let found = categories.iter().find(|(carried, _)| *carried == name);
                let mut entries = Vec::new();
                if let Some((_, carried)) = found {
                    for entry in *carried {
                        entries.push(DecodedSpawnEntry {
                            entity: entry.entity.to_owned(),
                            weight: entry.weight,
                            min: entry.min_count,
                            max: entry.max_count,
                            constant: false,
                        });
                    }
                }
                decoded.push(DecodedSpawnCategory {
                    category: name.to_owned(),
                    entries,
                });
            }
            let line = spawners_decoded_line(biome, Ok(decoded));
            for (_, entries) in *categories {
                for entry in *entries {
                    let range = format!("{}..={}", entry.min_count, entry.max_count);
                    let text = format!("{} weight={} count={range}", entry.entity, entry.weight);
                    assert!(
                        line.contains(&text),
                        "{biome}: the decoded line lost {text}: {line}"
                    );
                }
            }
        }
    }

    /// A fixed count (a `minecraft:constant` count or a plain number) prints
    /// its one number, never a range: the decoder's `constant` flag is carried,
    /// not flattened into `4..=4`.
    #[test]
    fn a_constant_spawn_count_prints_one_number() {
        let zombie = entry("minecraft:zombie", 95, 4, 4, true);
        let decoded = vec![category("monster", vec![zombie])];
        assert_eq!(
            spawners_decoded_line("the_bumblezone:hive_pillar", Ok(decoded)),
            "the_bumblezone:hive_pillar spawns decoded: monster weight=95 (1 entries) \
             [minecraft:zombie weight=95 count=4]"
        );
    }

    /// RED FIRST (slice 0.1.9, extended 0.1.10): the carried structure
    /// declarations are the jar's for all 33 ids (type, start pool, size, start
    /// height, template census size, biome tag) and the pillar rows keep the
    /// jar's three trigger/range pairs.
    #[test]
    fn the_structure_contract_matches_the_jars() {
        assert_eq!(
            structure_data::STRUCTURES.len(),
            33,
            "every declaration of the jar's worldgen/structure/ is carried"
        );
        let row = structure_data::STRUCTURES
            .iter()
            .find(|row| row.id == "the_bumblezone:hive_temple")
            .expect("hive_temple carried");
        assert_eq!(row.ty, STRUCTURE_TYPE_ID);
        assert_eq!(row.start_pool, "the_bumblezone:hive_temple");
        assert_eq!(row.biomes, "the_bumblezone:has_structure/hive_temple");
        assert_eq!(row.step, "surface_structures");
        assert_eq!(row.size, 6);
        assert_eq!(row.start_height, structure_data::StartHeight::Absolute(-8));
        assert_eq!(row.project_start_to_heightmap, Some("WORLD_SURFACE_WG"));
        assert_eq!(row.template_size, [37, 33, 21]);
        let ship = structure_data::STRUCTURES
            .iter()
            .find(|row| row.id == "the_bumblezone:pirate_ship")
            .expect("pirate_ship carried");
        assert_eq!(ship.ty, STRUCTURE_TYPE_ID);
        assert_eq!(ship.start_pool, "the_bumblezone:pirate_ship/main");
        assert_eq!(ship.start_height, structure_data::StartHeight::Absolute(34));
        assert_eq!(ship.project_start_to_heightmap, None);
        assert_eq!(ship.template_size, [13, 31, 28]);
        let cave = structure_data::STRUCTURES
            .iter()
            .find(|row| row.id == "the_bumblezone:honey_cave_room")
            .expect("honey_cave_room carried");
        assert_eq!(cave.ty, HONEY_CAVE_ROOM_TYPE_ID);
        assert_eq!(cave.step, "underground_structures");
        assert_eq!(cave.start_height, structure_data::StartHeight::Absolute(0));
        assert_eq!(cave.template_size, [48, 29, 48]);
        for row in structure_data::STRUCTURES {
            assert_eq!(structure_tag(row.id), Some(row.biomes), "{}", row.id);
            assert!(
                structure_data::HAS_STRUCTURE_TAGS
                    .iter()
                    .any(|(tag, _)| *tag == row.biomes),
                "{} has no carried has_structure tag",
                row.id
            );
        }
        assert_eq!(structure_data::HAS_STRUCTURE_TAGS.len(), 28);
        let ranges: Vec<(&str, i32, i32)> = structure_data::PILLAR_PROCESSORS
            .iter()
            .map(|row| (row.trigger, row.min, row.max))
            .collect();
        assert_eq!(
            ranges,
            [
                ("minecraft:red_stained_glass", 16, 20),
                ("minecraft:orange_stained_glass", 4, 8),
                ("minecraft:yellow_stained_glass", 1, 2),
            ]
        );
        let temple_tag = structure_data::HAS_STRUCTURE_TAGS
            .iter()
            .find(|(tag, _)| *tag == "the_bumblezone:has_structure/hive_temple")
            .expect("hive_temple's own biomes tag carried");
        assert_eq!(temple_tag.1, &["#the_bumblezone:the_bumblezone"][..]);
        assert_eq!(structure_tag("the_bumblezone:no_such_structure"), None);
    }

    /// RED FIRST (slice 0.1.9): every carried structure except hive_temple has
    /// a regenerated layout that fills its census box deterministically; the
    /// seeded cave room changes with the seed; an uncarried id has none.
    #[test]
    fn the_regenerated_layouts_are_deterministic_and_inside_their_box() {
        let origin = [100, 40, -7];
        for row in structure_data::STRUCTURES {
            if row.id == "the_bumblezone:hive_temple" {
                assert!(
                    layout_spec(row.id).is_none(),
                    "the temple has its own layout"
                );
                continue;
            }
            let spec = layout_spec(row.id).unwrap_or_else(|| panic!("{} has no layout", row.id));
            assert!(spec.primary.starts_with("minecraft:"), "{}", row.id);
            assert!(spec.secondary.starts_with("minecraft:"), "{}", row.id);
            assert!(spec.accent.starts_with("minecraft:"), "{}", row.id);
            let blocks = regenerated(row.id, origin, 7).expect(row.id);
            assert!(!blocks.is_empty(), "{} laid no blocks", row.id);
            assert_eq!(
                blocks,
                regenerated(row.id, origin, 7).expect(row.id),
                "{} is not deterministic",
                row.id
            );
            for block in &blocks {
                for (axis, (pos, start)) in block.pos.iter().zip(origin.iter()).enumerate() {
                    assert!(*pos >= *start, "{} is below its box", row.id);
                    assert!(
                        *pos < *start + row.template_size[axis],
                        "{} is past its box",
                        row.id
                    );
                }
            }
        }
        let cave = "the_bumblezone:honey_cave_room";
        assert_ne!(
            regenerated(cave, origin, 7),
            regenerated(cave, origin, 8),
            "the cave room's piles draw from the seed"
        );
        assert_eq!(
            regenerated("the_bumblezone:no_such_structure", origin, 7),
            None
        );
    }

    /// RED FIRST (slice 0.1.8): the regenerated temple is deterministic for a
    /// seed, stays inside its declared footprint, and places its floor, walls,
    /// roof and open doorway where the layout says.
    #[test]
    fn the_hive_temple_layout_is_deterministic_and_inside_its_box() {
        let origin = [100, 40, -7];
        let blocks = hive_temple(origin, 7);
        assert_eq!(blocks, hive_temple(origin, 7), "same seed, same layout");
        assert_ne!(
            blocks,
            hive_temple(origin, 8),
            "the seed changes the pillars"
        );
        for block in &blocks {
            for axis in 0..3 {
                assert!(
                    block.pos[axis] >= origin[axis],
                    "{} is below the box's minimum",
                    block.pos[axis]
                );
                assert!(
                    block.pos[axis] < origin[axis] + TEMPLE_SIZE[axis],
                    "{} is past the box's maximum",
                    block.pos[axis]
                );
            }
        }
        let at = |rel: [i32; 3]| -> Option<TempleMaterial> {
            let pos = [origin[0] + rel[0], origin[1] + rel[1], origin[2] + rel[2]];
            blocks
                .iter()
                .rev()
                .find(|block| block.pos == pos)
                .map(|block| block.material)
        };
        assert_eq!(at([0, 0, 0]), Some(TempleMaterial::HoneycombBlock), "floor");
        assert_eq!(at([0, 1, 0]), Some(TempleMaterial::HoneyBlock), "wall");
        assert_eq!(at([0, 4, 0]), Some(TempleMaterial::HoneyBlock), "roof");
        assert_eq!(at([6, 1, 0]), None, "the doorway is open");
        assert_eq!(at([6, 2, 0]), None, "the doorway is open");
    }

    /// RED FIRST (slice 0.1.8): the three glass markers become downward
    /// honeycomb pillars with the jar's ranges. Seed 0 draws 16 for the roof
    /// centre (red, 16..=20), 4 for the roof's north-west orange marker,
    /// 1 for the south-west yellow marker and 2 for the north-east one.
    #[test]
    fn the_temple_pillar_markers_become_downward_pillars() {
        let blocks = hive_temple([0, 0, 0], 0);
        let at = |rel: [i32; 3]| -> Option<TempleMaterial> {
            blocks
                .iter()
                .rev()
                .find(|block| block.pos == rel)
                .map(|block| block.material)
        };
        assert_eq!(at([6, 4, 6]), Some(TempleMaterial::HoneycombBlock));
        assert_eq!(at([6, 3, 6]), Some(TempleMaterial::HoneycombBlock));
        assert_eq!(at([6, 1, 6]), Some(TempleMaterial::HoneycombBlock));
        assert_eq!(at([3, 4, 3]), Some(TempleMaterial::HoneycombBlock));
        assert_eq!(at([3, 1, 3]), Some(TempleMaterial::HoneycombBlock));
        // The south-west yellow marker draws 1: only itself.
        assert_eq!(at([3, 4, 9]), Some(TempleMaterial::HoneycombBlock));
        assert_eq!(at([3, 3, 9]), None);
        // The north-east yellow marker draws 2.
        assert_eq!(at([9, 3, 3]), Some(TempleMaterial::HoneycombBlock));
    }

    /// RED FIRST (slice 0.1.8, extended 0.1.9): the readout the in-game leg
    /// parses: the exact declaration line for the temple and for the two
    /// structures of the new leg (the ship on the generic type, the cave room
    /// on its own), and the refusal for an id no contract carries.
    #[test]
    fn the_structure_readout_prints_the_registered_row() {
        assert_eq!(
            structure_line("the_bumblezone:hive_temple"),
            "the_bumblezone:hive_temple structure: type \
             the_bumblezone:generic_optimized_structure | start_pool \
             the_bumblezone:hive_temple | biomes \
             #the_bumblezone:has_structure/hive_temple | size 6 | step \
             surface_structures | start_height absolute -8"
        );
        assert_eq!(
            structure_line("the_bumblezone:pirate_ship"),
            "the_bumblezone:pirate_ship structure: type \
             the_bumblezone:generic_optimized_structure | start_pool \
             the_bumblezone:pirate_ship/main | biomes \
             #the_bumblezone:has_structure/pirate_ship | size 6 | step \
             surface_structures | start_height absolute 34"
        );
        assert_eq!(
            structure_line("the_bumblezone:honey_cave_room"),
            "the_bumblezone:honey_cave_room structure: type \
             the_bumblezone:honey_cave_room | start_pool \
             the_bumblezone:honey_cave_room | biomes \
             #the_bumblezone:has_structure/honey_cave_room | size 6 | step \
             underground_structures | start_height absolute 0"
        );
        assert_eq!(
            structure_line("the_bumblezone:no_such_structure"),
            "the_bumblezone:no_such_structure structure: unknown structure"
        );
    }

    /// RED FIRST (slice 0.1.8): the tag row prints the game's answers, a false
    /// membership included, and an unanswered biome as `unknown`.
    #[test]
    fn the_structure_tag_row_prints_the_games_membership() {
        let answers = [
            ("the_bumblezone:hive_pillar", Some(true)),
            ("the_bumblezone:hive_wall", Some(false)),
            ("the_bumblezone:no_such_biome", None),
        ];
        assert_eq!(
            structure_tag_line("the_bumblezone:has_structure/hive_temple", &answers),
            "#the_bumblezone:has_structure/hive_temple: \
             the_bumblezone:hive_pillar=true the_bumblezone:hive_wall=false \
             the_bumblezone:no_such_biome=unknown (2 of 3)"
        );
    }

    /// RED FIRST (slice 0.1.10): every structure declaration and every unique
    /// `has_structure` tag the jar ships is carried, with the jar's values.
    #[test]
    fn the_full_structure_contract_matches_the_jar() {
        assert_eq!(
            structure_data::STRUCTURES.len(),
            33,
            "every declaration of the jar's worldgen/structure/ is carried"
        );
        assert_eq!(
            structure_data::HAS_STRUCTURE_TAGS.len(),
            28,
            "every unique has_structure tag is carried once"
        );
        let maze = structure_data::STRUCTURES
            .iter()
            .find(|row| row.id == "the_bumblezone:cell_maze")
            .expect("cell_maze carried");
        assert_eq!(maze.ty, STRUCTURE_TYPE_ID);
        assert_eq!(maze.start_pool, "the_bumblezone:cell_maze/start_pool");
        assert_eq!(maze.biomes, "the_bumblezone:has_structure/cell_maze");
        assert_eq!(maze.size, 7);
        assert_eq!(maze.template_size, [18, 13, 18]);
        assert_eq!(
            structure_line("the_bumblezone:cell_maze"),
            "the_bumblezone:cell_maze structure: type \
             the_bumblezone:generic_optimized_structure | start_pool \
             the_bumblezone:cell_maze/start_pool | biomes \
             #the_bumblezone:has_structure/cell_maze | size 7 | step \
             surface_structures | start_height absolute 40"
        );
        // Six sanctum declarations share one biome tag: it is carried once.
        let sanctums: Vec<_> = structure_data::STRUCTURES
            .iter()
            .filter(|row| {
                row.start_pool
                    .starts_with("the_bumblezone:sempiternal_sanctum/")
            })
            .collect();
        assert_eq!(sanctums.len(), 6);
        assert!(
            sanctums
                .iter()
                .all(|row| row.biomes == "the_bumblezone:has_structure/sempiternal_sanctums")
        );
        assert_eq!(
            structure_data::HAS_STRUCTURE_TAGS
                .iter()
                .filter(|(tag, _)| *tag == "the_bumblezone:has_structure/sempiternal_sanctums")
                .count(),
            1
        );
        // Every row names a tag the port carries, and no tag is carried twice.
        for row in structure_data::STRUCTURES {
            assert!(
                structure_data::HAS_STRUCTURE_TAGS
                    .iter()
                    .any(|(tag, _)| *tag == row.biomes),
                "{} has no carried has_structure tag",
                row.id
            );
        }
        let mut tags: Vec<_> = structure_data::HAS_STRUCTURE_TAGS
            .iter()
            .map(|(tag, _)| *tag)
            .collect();
        tags.sort_unstable();
        tags.dedup();
        assert_eq!(
            tags.len(),
            structure_data::HAS_STRUCTURE_TAGS.len(),
            "a tag is carried twice"
        );
    }

    /// RED FIRST (slice 0.1.10): a structure whose start height is a uniform
    /// range keeps both bounds in the readout (`pollinated_stream` 52..=65).
    #[test]
    fn a_uniform_start_height_keeps_both_bounds() {
        assert_eq!(
            structure_line("the_bumblezone:pollinated_stream"),
            "the_bumblezone:pollinated_stream structure: type \
             the_bumblezone:generic_optimized_structure | start_pool \
             the_bumblezone:pollinated_stream/waterfall_start | biomes \
             #the_bumblezone:has_structure/pollinated_stream | size 6 | step \
             surface_structures | start_height uniform 52..=65"
        );
    }

    #[test]
    fn the_gradient_samples_its_declared_range() {
        let gradient = Gradient {
            from_y: 10,
            to_y: 20,
            from_value: 1.0,
            to_value: -1.0,
        };
        assert_eq!(gradient.sample(0), 1.0, "below from_y clamps to from_value");
        assert_eq!(gradient.sample(10), 1.0, "from_y is from_value");
        assert_eq!(gradient.sample(15), 0.0, "the midpoint is halfway");
        assert_eq!(gradient.sample(20), -1.0, "to_y is to_value");
        assert_eq!(gradient.sample(30), -1.0, "above to_y clamps to to_value");
    }

    /// The compiled gradient table is the jar's density_function rows, read
    /// from the cached jar by `tools/terrain_contract.py` (its `--check`
    /// compares these same numbers back to the jar).
    #[test]
    fn the_gradient_table_is_the_jars_density_functions() {
        for (gradient, want) in [
            (FLOOR_FINAL, (8, 38, 0.6, -0.5)),
            (CEILING_FINAL, (230, 248, -0.35, 1.0)),
            (COAST, (39, 50, 0.65, 0.0)),
            (FLOOR, (15, 135, 1.0, -2.0)),
            (CEILING, (95, 240, -2.0, 1.0)),
        ] {
            let got = (
                gradient.from_y,
                gradient.to_y,
                gradient.from_value,
                gradient.to_value,
            );
            assert_eq!(got, want);
        }
        assert_eq!(FINAL_DENSITY_MIN, -0.0825);
        assert_eq!(FINAL_DENSITY_MAX, 0.05);
        assert_eq!(TERRAIN_MIN_Y, 0);
        assert_eq!(TERRAIN_HEIGHT, 256);
        assert_eq!(TERRAIN_DEFAULT_BLOCK, "minecraft:honeycomb_block");
    }

    /// RED FIRST (slice 0.1.11): the y-only skeleton of `final_density`. The
    /// expected numbers are re-derived by hand from the six density_function
    /// JSONs recorded in `tools/terrain_contract.json`, not from this code:
    /// y=41: floor_final -0.5 + ceiling_final -0.35 + coast (0.65 - 2*0.65/11)
    ///       + max(ceiling -2, floor (1 - 26*3/120)) = 0.03181818181818186
    /// y=42: the same rows one block up = -0.05227272727272725.
    #[test]
    fn the_y_only_density_matches_the_jars_density_functions() {
        assert_eq!(
            final_density_y_only(0),
            FINAL_DENSITY_MAX,
            "the bottom sum 1.9 is clamped to the jar's max 0.05"
        );
        assert!(
            (final_density_y_only(41) - 0.031_818_181_818_181_86).abs() < 1e-12,
            "y=41: {}",
            final_density_y_only(41)
        );
        assert!(
            (final_density_y_only(42) - (-0.052_272_727_272_727_25)).abs() < 1e-12,
            "y=42: {}",
            final_density_y_only(42)
        );
        assert_eq!(
            final_density_y_only(250),
            FINAL_DENSITY_MAX,
            "the top sum 1.5 is clamped to the jar's max 0.05"
        );
    }

    /// The y-only skeleton keeps the jar's two solid runs: the floor ends at
    /// 41 and the ceiling starts at 231. The numbers are re-derived by hand
    /// from the density rows in `tools/terrain_contract.json`:
    /// y=41: -0.5 - 0.35 + (0.65 - 2*0.65/11) + max(-2, 1 - 26*3/120)
    ///       = 0.03181818181818186;
    /// y=42: the same rows one block up = -0.05227272727272725;
    /// y=230: -0.5 - 0.35 + 23/29 = -1.65/29 = -0.05689655172413793;
    /// y=231: -0.5 - 0.275 + (-2 + 408/145) = 5.625/145 = 0.03879310344827586.
    #[test]
    fn the_y_only_skeleton_keeps_the_jars_two_runs() {
        let mut floor_top = TERRAIN_MIN_Y - 1;
        let mut y = TERRAIN_MIN_Y;
        while y < TERRAIN_MIN_Y + TERRAIN_HEIGHT && final_density_y_only(y) > 0.0 {
            floor_top = y;
            y += 1;
        }
        assert_eq!(floor_top, 41, "the first solid run ends at 41");
        assert!(final_density_y_only(41) > 0.0, "the last solid y");
        assert!(final_density_y_only(42) <= 0.0, "the first air y");
        let mut ceiling_bottom = TERRAIN_MIN_Y + TERRAIN_HEIGHT;
        let mut y = TERRAIN_MIN_Y + TERRAIN_HEIGHT - 1;
        while y >= TERRAIN_MIN_Y && final_density_y_only(y) > 0.0 {
            ceiling_bottom = y;
            y -= 1;
        }
        assert_eq!(ceiling_bottom, 231, "the second solid run starts at 231");
        assert!(final_density_y_only(230) <= 0.0, "the last air y under it");
        assert!(final_density_y_only(255) > 0.0, "the top of the block");
    }

    #[test]
    fn the_noise_specs_are_the_jars_octave_config() {
        for spec in [FLOOR_NOISE, CEILING_NOISE] {
            assert_eq!(spec.xz_scale, 0.66);
            assert_eq!(spec.y_scale, 0.2);
            assert_eq!(spec.first_octave, -5);
            assert_eq!(spec.amplitudes, [1.0, 0.5, 0.75, 0.5, 1.0, 1.0].as_slice());
        }
        assert_eq!(FLOOR_NOISE.id, "the_bumblezone:floor");
        assert_eq!(CEILING_NOISE.id, "the_bumblezone:ceiling");
    }

    /// RED FIRST (slice 0.1.13): the two noises move both solid-run boundaries
    /// per column. The expected boundaries are re-derived from the octave
    /// config by `tools/terrain_noise.py --probe <x> <z>` (an independent
    /// Python sampler of the same vanilla algorithm), not read from this code:
    /// column (0,0) floor top 46 / ceiling bottom 213; column (14,0) keeps the
    /// y-only 41 / 231. The biome-function term is 0 here: this test is the
    /// noise layer alone.
    #[test]
    fn the_noise_moves_both_run_boundaries_per_column() {
        let noise = TerrainNoise::new(20261105);
        let moved = ColumnTerrain::at(0, 0, &noise, 0.0);
        assert_eq!(
            (moved.floor_top, moved.ceiling_bottom),
            (46, 213),
            "the pinned boundaries at column (0,0)"
        );
        let kept = ColumnTerrain::at(14, 0, &noise, 0.0);
        assert_eq!(
            (kept.floor_top, kept.ceiling_bottom),
            (41, 231),
            "a column whose boundaries keep the y-only values"
        );
        assert!(moved.solid(41) && moved.solid(250), "both slabs stay solid");
        assert!(!moved.solid(47), "above the moved floor");
        assert!(!moved.solid(212), "below the moved ceiling");
    }

    /// The raw samples the boundaries are derived from, from the same
    /// independent probe (`--probe 0 0` prints them): the floor noise at its
    /// top and the ceiling noise at its bottom (f32, so a tolerance).
    #[test]
    fn the_noise_sampler_reads_the_reference_values() {
        let noise = TerrainNoise::new(20261105);
        let floor = noise.floor.sample(0, 46, 0);
        assert!(
            (floor - 0.441_846_67).abs() < 1e-6,
            "floor noise at [0,46,0]: {floor}"
        );
        let ceiling = noise.ceiling.sample(0, 213, 0);
        assert!(
            (ceiling - 0.419_036_95).abs() < 1e-6,
            "ceiling noise at [0,213,0]: {ceiling}"
        );
    }

    #[test]
    fn the_noise_is_deterministic_and_seeded() {
        let noise = TerrainNoise::new(20261105);
        let again = TerrainNoise::new(20261105);
        assert_eq!(
            ColumnTerrain::at(0, 0, &noise, 0.0),
            ColumnTerrain::at(0, 0, &again, 0.0),
            "the same seed gives the same column"
        );
        let other = TerrainNoise::new(20261106);
        assert_ne!(
            ColumnTerrain::at(0, 0, &noise, 0.0),
            ColumnTerrain::at(0, 0, &other, 0.0),
            "a different seed moves the column"
        );
        assert_ne!(
            noise.floor.sample(0, 41, 0),
            noise.ceiling.sample(0, 41, 0),
            "the two ids are two noises"
        );
    }

    /// The Java `BzBiomeHeightRegistry` table, recorded as values (depth and
    /// weight modifier per biome, in the carried biome order).
    #[test]
    fn the_biome_terrain_table_is_the_javas_registry() {
        let expected = [
            ("the_bumblezone:hive_pillar", 22.0f32, 0.35f32),
            ("the_bumblezone:hive_wall", 19.0, 0.25),
            ("the_bumblezone:pollinated_fields", 5.4, 0.9),
            ("the_bumblezone:pollinated_pillar", 22.5, 0.05),
            ("the_bumblezone:sugar_water_floor", -3.7, 0.75),
            ("the_bumblezone:crystal_canyon", 0.0, 0.75),
            ("the_bumblezone:floral_meadow", 0.2, 0.75),
            ("the_bumblezone:howling_constructs", 0.18, 0.78),
            ("the_bumblezone:bumbling_beepartments", 18.5, 0.225),
        ];
        for (index, (biome, depth, weight_modifier)) in expected.iter().enumerate() {
            assert_eq!(BIOMES[index], *biome);
            let want = BiomeTerrain {
                depth: *depth,
                weight_modifier: *weight_modifier,
            };
            assert_eq!(BIOME_TERRAIN[index], want, "{biome}");
        }
        let fallback = BiomeTerrain {
            depth: 4.0,
            weight_modifier: 1.0,
        };
        assert_eq!(BIOME_TERRAIN_DEFAULT, fallback, "the Java fallback");
    }

    /// The Java weight table's formula and its measured sum: the table is not
    /// normalised, so the 60 divisor scales a sum of 7.0187... down.
    #[test]
    fn the_biome_weights_are_the_javas_formula() {
        assert_eq!(biome_weight(0, 0), 10.0 / 0.2f32.sqrt() / 22.0);
        assert_eq!(biome_weight(1, 0), 10.0 / 1.2f32.sqrt() / 22.0);
        assert_eq!(
            biome_weight(0, 2),
            biome_weight(2, 0),
            "the window is symmetric"
        );
        let mut sum = 0.0f32;
        for x_offset in -2..=2 {
            for z_offset in -2..=2 {
                sum += biome_weight(x_offset, z_offset);
            }
        }
        assert!((sum - 7.018_747).abs() < 1e-4, "weight sum: {sum}");
    }

    /// RED FIRST (slice 0.1.14): the 5x5 weighted depth average, re-derived by
    /// `tools/terrain_noise.py --probe` (an independent Python sampler), not
    /// from this code: (0,0) 2.3090734481811523, (28,-13) -0.015816563740372658,
    /// (-56,-40) 2.573540449142456 (a uniform hive_pillar window:
    /// 22 * 7.0187... / 60).
    #[test]
    fn the_biome_influence_is_the_weighted_5x5_depth_average() {
        for (x, z, want) in [
            (0, 0, 2.309_073_448_181_152_3),
            (28, -13, -0.015_816_563_740_372_658),
            (-56, -40, 2.573_540_449_142_456),
        ] {
            let got = biome_function(x, z, 20261105);
            assert!((got - want).abs() < 1e-6, "biome_function({x},{z}): {got}");
        }
    }

    /// RED FIRST (slice 0.1.14): the biome term moves the solid runs. At
    /// (14,0) the +2.2438 term turns the noise-only slab (41/231) into a cave
    /// band 102..119 (floor top 101, ceiling bottom 120); at (0,0) the +2.3091
    /// term fills the whole column; at (28,-13) the -0.0158 term keeps both
    /// noise-only boundaries (41/232). Re-derived by `tools/terrain_noise.py`.
    #[test]
    fn the_biome_term_moves_the_run_boundaries() {
        let noise = TerrainNoise::new(20261105);
        let cave = ColumnTerrain::at(14, 0, &noise, biome_function(14, 0, 20261105));
        assert_eq!(
            (cave.floor_top, cave.ceiling_bottom),
            (101, 120),
            "the cave band"
        );
        assert!(cave.solid(101), "the cave floor");
        assert!(!cave.solid(102), "the first cave air");
        assert!(!cave.solid(119), "the last cave air");
        assert!(cave.solid(120), "the cave ceiling");
        let solid = ColumnTerrain::at(0, 0, &noise, biome_function(0, 0, 20261105));
        assert_eq!(
            (solid.floor_top, solid.ceiling_bottom),
            (255, 0),
            "the filled column"
        );
        assert!(solid.solid(0) && solid.solid(150) && solid.solid(255));
        let kept = ColumnTerrain::at(28, -13, &noise, biome_function(28, -13, 20261105));
        assert_eq!(
            (kept.floor_top, kept.ceiling_bottom),
            (41, 232),
            "the kept column"
        );
        let noise_only = ColumnTerrain::at(14, 0, &noise, 0.0);
        assert_eq!((noise_only.floor_top, noise_only.ceiling_bottom), (41, 231));
    }

    // ----- the jar's surface rule (the material rule over the terrain) -----

    /// One position's material-rule context, as the 26.3 surface worker binds
    /// it (`material_condition.rs`): the biome at the position, its y, the
    /// surface depth noise, the solid counts above and below, and the
    /// secondary depth noise.
    struct SurfaceContext<'a> {
        biome: &'a str,
        y: i32,
        depth: i32,
        stone_above: i32,
        stone_below: i32,
        secondary: f64,
    }

    /// The material the jar's rule gives at one position, if any. The mirror
    /// is the flat post-order list in `surface_data`, generated from
    /// `tools/surface_contract.json`.
    #[rustfmt::skip] // hand-formatted with its test table below
    fn surface_material(index: usize, context: &SurfaceContext<'_>) -> Option<&'static str> {
        match &surface_data::NODES[index] {
            surface_data::Node::Block(material) => Some(*material),
            surface_data::Node::Sequence(children) => children
                .iter()
                .find_map(|child| surface_material(*child, context)),
            surface_data::Node::Condition {
                condition,
                then_run,
            } => {
                if surface_condition(*condition, context) {
                    surface_material(*then_run, context)
                } else {
                    None
                }
            }
        }
    }

    /// One material condition, tested as the 26.3 worker tests it.
    #[rustfmt::skip] // hand-formatted with its test table below
    fn surface_condition(index: usize, context: &SurfaceContext<'_>) -> bool {
        match &surface_data::CONDITIONS[index] {
            surface_data::Condition::Biome(names) => names.contains(&context.biome),
            surface_data::Condition::YAbove {
                anchor,
                surface_depth_multiplier,
                add_stone_depth,
            } => {
                let y = context.y
                    + if *add_stone_depth {
                        context.stone_above
                    } else {
                        0
                    };
                y >= *anchor + context.depth * *surface_depth_multiplier
            }
            surface_data::Condition::StoneDepth {
                offset,
                add_surface_depth,
                secondary_depth_range,
                ceiling,
            } => {
                let stone = if *ceiling {
                    context.stone_below
                } else {
                    context.stone_above
                };
                let surface = if *add_surface_depth { context.depth } else { 0 };
                let secondary = if *secondary_depth_range == 0 {
                    0
                } else {
                    (((context.secondary + 1.0) / 2.0) * f64::from(*secondary_depth_range)) as i32
                };
                stone <= 1 + *offset + surface + secondary
            }
            surface_data::Condition::Not(child) => !surface_condition(*child, context),
        }
    }

    /// The compiled mirror names every material and condition the jar's
    /// `surface_rule` declares (`tools/surface_contract.json` carries the tree).
    #[test]
    fn the_surface_rule_is_the_jars_material_rule() {
        let materials: Vec<&str> = surface_data::NODES
            .iter()
            .filter_map(|node| match node {
                surface_data::Node::Block(material) => Some(*material),
                _ => None,
            })
            .collect();
        for want in [
            "minecraft:dirt",
            "minecraft:grass_block[snowy=false]",
            "minecraft:honeycomb_block",
            "the_bumblezone:beehive_beeswax",
            "the_bumblezone:carvable_wax",
            "the_bumblezone:carvable_wax[carving=wavy]",
            "the_bumblezone:filled_porous_honeycomb_block",
            "the_bumblezone:porous_honeycomb_block",
        ] {
            assert!(
                materials.contains(&want),
                "missing material {want}: {materials:?}"
            );
        }
        assert_eq!(materials.len(), 13, "the jar declares 13 block results");
        assert_eq!(
            surface_data::CONDITIONS.len(),
            25,
            "the jar declares 25 conditions"
        );
    }

    /// RED FIRST (slice 0.1.15): the rule's answer at exact contexts,
    /// re-derived by hand from the jar's tree, not read from the mirror. In a
    /// hive biome the top block is porous when `not y_above(40, x2, +stone)`
    /// holds (depth 0: 41 + 1 >= 40), filled when it does not (depth 3:
    /// 42 < 46), and the honeycomb fallback once the stone depth passes the
    /// band (10 > 1 + 3 + secondary). crystal_canyon paints carvable wax (the
    /// wavy variant inside a hollow: y 30 < 41), floral_meadow grass over
    /// dirt, bumbling_beepartments beeswax on the floor and the filled block on
    /// the ceiling above y 100; y 200 outside bumbling matches nothing.
    #[test]
    #[rustfmt::skip] // the case table is hand-aligned
    fn the_surface_rule_picks_the_jars_materials() {
        const POROUS: &str = "the_bumblezone:porous_honeycomb_block";
        const FILLED: &str = "the_bumblezone:filled_porous_honeycomb_block";
        const WAX: &str = "the_bumblezone:carvable_wax";
        const WAX_WAVY: &str = "the_bumblezone:carvable_wax[carving=wavy]";
        const BEESWAX: &str = "the_bumblezone:beehive_beeswax";
        const HONEYCOMB: &str = "minecraft:honeycomb_block";
        const GRASS: &str = "minecraft:grass_block[snowy=false]";
        const DIRT: &str = "minecraft:dirt";
        let case = |biome: &'static str, y: i32, depth: i32, stone_above: i32, secondary: f64| {
            SurfaceContext {
                biome,
                y,
                depth,
                stone_above,
                stone_below: 0,
                secondary,
            }
        };
        for (context, want) in [
            (
                case("the_bumblezone:hive_pillar", 41, 0, 1, 0.0),
                Some(POROUS),
            ),
            (
                case("the_bumblezone:hive_pillar", 41, 3, 1, 0.0),
                Some(FILLED),
            ),
            (
                case("the_bumblezone:hive_pillar", 41, 3, 10, 0.0),
                Some(HONEYCOMB),
            ),
            (
                case("the_bumblezone:crystal_canyon", 41, 0, 1, 0.0),
                Some(WAX),
            ),
            (
                case("the_bumblezone:crystal_canyon", 30, 0, 0, 0.0),
                Some(WAX_WAVY),
            ),
            (
                case("the_bumblezone:floral_meadow", 41, 0, 1, 0.0),
                Some(GRASS),
            ),
            (
                case("the_bumblezone:floral_meadow", 39, 0, 3, 0.0),
                Some(DIRT),
            ),
            (
                case("the_bumblezone:bumbling_beepartments", 41, 0, 1, 0.0),
                Some(BEESWAX),
            ),
            (
                case("the_bumblezone:hive_pillar", 200, 0, 1, 0.0),
                None,
            ),
        ] {
            assert_eq!(
                surface_material(surface_data::ROOT, &context),
                want,
                "{} at y {}",
                context.biome,
                context.y
            );
        }
        let ceiling = SurfaceContext {
            biome: "the_bumblezone:bumbling_beepartments",
            y: 120,
            depth: 0,
            stone_above: 0,
            stone_below: 1,
            secondary: 0.0,
        };
        assert_eq!(
            surface_material(surface_data::ROOT, &ceiling),
            Some(FILLED),
            "the ceiling block above y 100 in bumbling_beepartments"
        );
    }

    /// RED FIRST (slice 0.1.27): the jar's `web_ceiling` feature places a
    /// downward strip of `5 + nextInt(4)` (5..8) cells of the random X or Z
    /// axis (`nextBoolean`: true -> X, false -> Z), `redstone_honey_web` for
    /// `i <= length / 2` and `honey_web` after (`i > length / 2`), with the
    /// chosen axis property set and the redstone web's default `power=0`.
    #[test]
    #[rustfmt::skip]
    fn the_web_ceiling_feature_rule_follows_the_jars_rule() {
        assert_eq!(WEB_CEILING_LENGTH_BASE, 5);
        assert_eq!(WEB_CEILING_LENGTH_SPREAD, 4);
        assert_eq!(web_ceiling_length(0), 5);
        assert_eq!(web_ceiling_length(3), 8);
        assert_eq!(web_ceiling_axis(true), WebWallAxis::X);
        assert_eq!(web_ceiling_axis(false), WebWallAxis::Z);
        assert_eq!(web_ceiling_axis(true).property(), "northsouth");
        assert_eq!(web_ceiling_axis(false).property(), "eastwest");
        assert_eq!(
            web_wall_honey_props(web_ceiling_axis(true)),
            [true, false, false]
        );
        assert_eq!(
            web_wall_honey_props(web_ceiling_axis(false)),
            [false, true, false]
        );
        let cases: [(i32, &[u8]); 4] = [
            (5, &[0, 0, 0, 1, 1]),
            (6, &[0, 0, 0, 0, 1, 1]),
            (7, &[0, 0, 0, 0, 1, 1, 1]),
            (8, &[0, 0, 0, 0, 0, 1, 1, 1]),
        ];
        for (length, want) in cases {
            let got: Vec<u8> = (0..length)
                .map(|index| match web_ceiling_block(index, length) {
                    WebCeilingBlock::RedstoneHoneyWeb => 0,
                    WebCeilingBlock::HoneyWeb => 1,
                })
                .collect();
            assert_eq!(got.as_slice(), want, "web_ceiling block choice for length {length}");
        }
    }

    /// RED FIRST (slice 0.1.29): the jar's `honey_crystals_feature` and its
    /// third custom placement modifier `random_3d_underground_chunk_placement`.
    /// The modifier runs `count + 1` clusters of 8 centre attempts
    /// (`nextInt(4) + 8` on x/z, `nextInt(253) + 1` on y) at a cave-air or
    /// water cell, then emits 181 positions from three `nextInt(16)` draws in
    /// the jar's swapped `(x, z, y)` offset order. The feature admits cave-air,
    /// exposed air or water origins, checks the six ±7 cells for
    /// `minecraft:air` only when not exposed, and hangs the crystal on the
    /// first of DOWN, UP, NORTH, SOUTH, WEST, EAST whose support offers a full
    /// face inside the chunk.
    #[test]
    #[rustfmt::skip]
    fn the_honey_crystals_feature_rule_follows_the_jars_rule() {
        assert_eq!(RANDOM_3D_UNDERGROUND_COUNT_MAX, 100_000);
        assert_eq!(RANDOM_3D_UNDERGROUND_CENTRE_ATTEMPTS, 8);
        assert_eq!(RANDOM_3D_UNDERGROUND_CENTRE_SPREAD, 4);
        assert_eq!(RANDOM_3D_UNDERGROUND_CENTRE_OFFSET, 8);
        assert_eq!(RANDOM_3D_UNDERGROUND_Y_BOUND, 253);
        assert_eq!(RANDOM_3D_UNDERGROUND_Y_OFFSET, 1);
        assert_eq!(RANDOM_3D_UNDERGROUND_SPREAD, 16);
        assert_eq!(RANDOM_3D_UNDERGROUND_MAX_OFFSET, 180);
        assert_eq!(HONEY_CRYSTAL_CHECK_DISTANCE, 7);
        assert_eq!(random_3d_underground_offset(3, 7, 11), [3, 11, 7]);
        assert_eq!(random_3d_underground_offset(0, 15, 0), [0, 0, 15]);
        assert_eq!(random_3d_underground_offset(15, 0, 15), [15, 15, 0]);
        assert!(honey_crystal_origin_allowed(true, false, true, false));
        assert!(honey_crystal_origin_allowed(false, true, true, false));
        assert!(!honey_crystal_origin_allowed(false, false, true, false));
        assert!(!honey_crystal_origin_allowed(false, true, false, false));
        assert!(honey_crystal_origin_allowed(false, false, false, true));
        assert_eq!(
            WebWallFace::ALL.map(WebWallFace::property),
            ["down", "up", "north", "south", "west", "east"]
        );
    }

    /// RED FIRST (slice 0.1.30): the jar's carried-block recipe family. The
    /// jar ships 181 recipe files under `data/the_bumblezone/recipe/`; 10 name
    /// only carried block items or vanilla items (seven vanilla recipe types
    /// plus three `the_bumblezone:itemstack_smelting_recipe` recipes translated
    /// to `minecraft:smelting` with their result count); the other 171 are
    /// recorded `blocked(unported-item)` with their missing ids in
    /// `tools/recipe_contract.json`.
    #[test]
    #[rustfmt::skip]
    fn the_carried_recipes_use_only_carried_or_vanilla_items() {
        const CARRIED_BLOCKS: [&str; 13] = [
            "the_bumblezone:beehive_beeswax",
            "the_bumblezone:carvable_wax",
            "the_bumblezone:filled_porous_honeycomb_block",
            "the_bumblezone:glistering_honey_crystal",
            "the_bumblezone:honey_crystal",
            "the_bumblezone:honey_web",
            "the_bumblezone:pile_of_pollen",
            "the_bumblezone:pile_of_pollen_suspicious",
            "the_bumblezone:porous_honeycomb_block",
            "the_bumblezone:redstone_honey_web",
            "the_bumblezone:sticky_honey_residue",
            "the_bumblezone:sugar_infused_cobblestone",
            "the_bumblezone:sugar_infused_stone",
        ];
        let rows = carried_recipes();
        assert_eq!(rows.len(), 10);
        assert_eq!(recipe_data::TOTAL_RECIPES, 181);
        assert_eq!(recipe_data::BLOCKED_RECIPES, 171);
        for row in rows {
            assert!(
                matches!(
                    row.kind,
                    "minecraft:crafting_shaped"
                        | "minecraft:crafting_shapeless"
                        | "minecraft:smelting"
                ),
                "{}: {}",
                row.path,
                row.kind
            );
            assert!(
                row.result.starts_with("minecraft:") || CARRIED_BLOCKS.contains(&row.result),
                "{}: result {} is neither vanilla nor carried",
                row.path,
                row.result
            );
            assert!(row.count >= 1, "{}: zero result count", row.path);
        }
        let honey = rows
            .iter()
            .find(|row| row.path == "honey_web.json")
            .expect("the honey_web recipe");
        assert_eq!(honey.kind, "minecraft:crafting_shaped");
        assert_eq!(honey.result, "the_bumblezone:honey_web");
        assert_eq!(honey.count, 1);
        assert_eq!(honey.cookingtime, 0);
        assert_eq!(honey.experience, 0.0);
        let redstone = rows
            .iter()
            .find(|row| row.path == "redstone_honey_web/from_honey_web.json")
            .expect("the redstone honey web recipe");
        assert_eq!(redstone.kind, "minecraft:crafting_shapeless");
        assert_eq!(redstone.result, "the_bumblezone:redstone_honey_web");
        assert_eq!(redstone.count, 1);
        let carvable = rows
            .iter()
            .find(|row| row.path == "carvable_wax/from_honeycomb.json")
            .expect("the carvable wax recipe");
        assert_eq!(carvable.kind, "minecraft:crafting_shaped");
        assert_eq!(carvable.result, "the_bumblezone:carvable_wax");
        let nest = rows
            .iter()
            .find(|row| row.path == "beehive_beeswax_to_bee_nest.json")
            .expect("the bee nest recipe");
        assert_eq!(nest.kind, "minecraft:crafting_shaped");
        assert_eq!(nest.result, "minecraft:bee_nest");
        let smelts: [(&str, &str, u32, u32, f32); 6] = [
            (
                "carvable_wax/from_smelting_beehive_beeswax.json",
                "the_bumblezone:carvable_wax",
                1,
                160,
                0.08,
            ),
            (
                "cobblestone_smelting_sugar_infused_cobblestone.json",
                "minecraft:cobblestone",
                1,
                50,
                0.05,
            ),
            (
                "sticky_honey_residue/from_smelting_glistering_honey_crystal.json",
                "the_bumblezone:sticky_honey_residue",
                9,
                1000,
                6.0,
            ),
            (
                "sticky_honey_residue/from_smelting_honey_block.json",
                "the_bumblezone:sticky_honey_residue",
                6,
                520,
                4.0,
            ),
            (
                "sticky_honey_residue/from_smelting_honey_crystal.json",
                "the_bumblezone:sticky_honey_residue",
                4,
                420,
                3.7,
            ),
            (
                "stone_smelting_sugar_infused_stone.json",
                "minecraft:stone",
                1,
                50,
                0.05,
            ),
        ];
        for (path, result, count, cookingtime, experience) in smelts {
            let row = rows
                .iter()
                .find(|row| row.path == path)
                .unwrap_or_else(|| panic!("missing smelting recipe {path}"));
            assert_eq!(row.kind, "minecraft:smelting", "{path}");
            assert_eq!(row.result, result, "{path}");
            assert_eq!(row.count, count, "{path}");
            assert_eq!(row.cookingtime, cookingtime, "{path}");
            assert_eq!(row.experience, experience, "{path}");
        }
    }

    /// RED FIRST (slice 0.1.30): the recipe readout prints the jar's carried
    /// recipe contract — 10 carried of 181, 171 blocked(unported-item), and
    /// every carried recipe's path, result stack, authored type and (for a
    /// smelting recipe) its cookingtime and experience.
    #[test]
    #[rustfmt::skip]
    fn the_recipes_readout_prints_the_jar_lists() {
        assert_eq!(
            recipes_line(),
            "the_bumblezone recipes: 10 carried of 181; 171 blocked(unported-item); \
             beehive_beeswax_to_bee_nest.json -> minecraft:bee_nest x1 (minecraft:crafting_shaped); \
             carvable_wax/from_honeycomb.json -> the_bumblezone:carvable_wax x1 (minecraft:crafting_shaped); \
             carvable_wax/from_smelting_beehive_beeswax.json -> the_bumblezone:carvable_wax x1 (minecraft:smelting 160t 0.08xp); \
             cobblestone_smelting_sugar_infused_cobblestone.json -> minecraft:cobblestone x1 (minecraft:smelting 50t 0.05xp); \
             honey_web.json -> the_bumblezone:honey_web x1 (minecraft:crafting_shaped); \
             redstone_honey_web/from_honey_web.json -> the_bumblezone:redstone_honey_web x1 (minecraft:crafting_shapeless); \
             sticky_honey_residue/from_smelting_glistering_honey_crystal.json -> the_bumblezone:sticky_honey_residue x9 (minecraft:smelting 1000t 6.00xp); \
             sticky_honey_residue/from_smelting_honey_block.json -> the_bumblezone:sticky_honey_residue x6 (minecraft:smelting 520t 4.00xp); \
             sticky_honey_residue/from_smelting_honey_crystal.json -> the_bumblezone:sticky_honey_residue x4 (minecraft:smelting 420t 3.70xp); \
             stone_smelting_sugar_infused_stone.json -> minecraft:stone x1 (minecraft:smelting 50t 0.05xp)"
        );
    }

    /// RED FIRST (slice 0.1.28): the jar's `web_bridge` feature scans west up
    /// to 20 blocks for a valid surface, then east from it with the f32
    /// slope `(nextFloat() - 0.5) * 2 * 30` and step `0.36397022 * (slope / 30)`,
    /// refuses spans shorter than 7 blocks, and writes `honey_web[eastwest=true]`
    /// in the two end arches and the main span whose half-width is
    /// `(int)(base * min(max(pow(|half - i| / half, 0.75), 0.4f), 1.0))` with
    /// `base = 3 + absDx / 10`, running 25 sticky residue attempts with
    /// `nextInt(5) - 2` offsets on the end columns and non-space cells.
    #[test]
    #[rustfmt::skip]
    fn the_web_bridge_feature_rule_follows_the_jars_rule() {
        assert_eq!(
            WEB_BRIDGE_VALID_SURFACES_TAG,
            "the_bumblezone:web_bridge/valid_surfaces"
        );
        assert_eq!(WEB_BRIDGE_MAX_LENGTH, 20);
        assert_eq!(WEB_BRIDGE_MAX_SLOPE, 30.0);
        assert_eq!(WEB_BRIDGE_SLOPE_STEP, 0.36397022);
        assert_eq!(WEB_BRIDGE_MIN_LENGTH, 7);
        assert_eq!(WEB_BRIDGE_BASE_OFFSET, 3);
        assert_eq!(WEB_BRIDGE_BASE_DIVISOR, 10);
        assert_eq!(WEB_BRIDGE_ARCH_RINGS, 3);
        assert_eq!(WEB_BRIDGE_ARCH_REACH, 4);
        assert_eq!(WEB_BRIDGE_ARCH_DIVISOR, 3);
        assert_eq!(WEB_BRIDGE_WIDTH_EXPONENT, 0.75);
        assert_eq!(WEB_BRIDGE_WIDTH_FLOOR, 0.4_f32 as f64);
        assert_eq!(WEB_BRIDGE_STICKY_ATTEMPTS, 25);
        assert_eq!(WEB_BRIDGE_STICKY_SPREAD, 5);
        assert_eq!(WEB_BRIDGE_STICKY_OFFSET, 2);
        assert_eq!(web_bridge_slope(0.0), -30.0);
        assert_eq!(web_bridge_slope(0.75), 15.0);
        let draw = f32::from_bits(0x3e10_df3c);
        let slope = web_bridge_slope(draw);
        assert_eq!(slope.to_bits(), 0xc1ac_175c, "pinned slope for nextFloat 0.14147657");
        let step = web_bridge_slope_step(slope);
        assert_eq!(step.to_bits(), 0xbe85_9fa8, "pinned slope step");
        let (y, moved) = web_bridge_y_offset_step(0.0, step);
        assert_eq!(y.to_bits(), 0xbe85_9fa8, "one step stays under 1");
        assert_eq!(moved, 0);
        let (y, moved) = web_bridge_y_offset_step(0.9, 0.2);
        assert_eq!(y.to_bits(), 0x3dcc_ccd0);
        assert_eq!(moved, 1);
        let (y, moved) = web_bridge_y_offset_step(-0.9, -0.2);
        assert_eq!(y.to_bits(), 0xbdcc_ccd0);
        assert_eq!(moved, -1);
        assert_eq!(web_bridge_base(6), 3);
        assert_eq!(web_bridge_base(17), 4);
        assert_eq!(web_bridge_arch_half_height(4, 1), 2);
        assert_eq!(web_bridge_arch_half_height(4, 2), 3);
        assert_eq!(web_bridge_arch_half_height(4, 3), 4);
        assert_eq!(web_bridge_arch_half_height(3, 1), 2);
        assert_eq!(web_bridge_arch_half_height(3, 2), 3);
        assert_eq!(web_bridge_arch_half_height(3, 3), 4);
        assert_eq!(web_bridge_arch_offset(1), 3);
        assert_eq!(web_bridge_arch_offset(2), 2);
        assert_eq!(web_bridge_arch_offset(3), 1);
        let widths: Vec<i32> = (0..=8).map(|i| web_bridge_width(4, 8, i)).collect();
        assert_eq!(widths, [4, 3, 3, 2, 2, 1, 1, 1, 1]);
        let widths3: Vec<i32> = (0..=3).map(|i| web_bridge_width(3, 3, i)).collect();
        assert_eq!(widths3, [3, 2, 1, 1]);
        assert_eq!(web_bridge_span_step(-4, 17).to_bits(), 0xbe70_f0f1);
        assert_eq!(web_bridge_column_y(151, 0.0, 1), 150);
        assert!(web_bridge_sticky_attempts(0, 17, true));
        assert!(web_bridge_sticky_attempts(17, 17, true));
        assert!(web_bridge_sticky_attempts(5, 17, false));
        assert!(!web_bridge_sticky_attempts(5, 17, true));
    }

    /// RED FIRST (slice 0.1.26): the jar's `random_3d_cluster_placement`
    /// repeating modifier scans 8 centre attempts of `nextInt(4) + 8` on x/z
    /// with y `nextInt(253) + 1` (or a uniform height_range), accepts offsets
    /// up to Manhattan distance 12 inside the 8-block cube with the f32
    /// chance `(8 - dist / 1.5f) / 8`, and runs `count + 1` clusters (the
    /// jar's `chunkNum <= count` loop). The bit patterns are the JVM's f32
    /// values for those distances.
    #[test]
    #[rustfmt::skip]
    fn the_sticky_honey_residue_feature_rule_follows_the_jars_rule() {
        assert_eq!(RANDOM_3D_CLUSTER_CENTRE_ATTEMPTS, 8);
        assert_eq!(RANDOM_3D_CLUSTER_CENTRE_SPREAD, 4);
        assert_eq!(RANDOM_3D_CLUSTER_CENTRE_OFFSET, 8);
        assert_eq!(RANDOM_3D_CLUSTER_DEFAULT_Y_BOUND, 253);
        assert_eq!(RANDOM_3D_CLUSTER_DEFAULT_Y_OFFSET, 1);
        assert_eq!(RANDOM_3D_CLUSTER_MAX_RADIUS, 8);
        assert_eq!(RANDOM_3D_CLUSTER_MANHATTAN_LIMIT, 12);
        assert_eq!(RANDOM_3D_CLUSTER_DISTANCE_DIVISOR, 1.5);
        assert_eq!(RANDOM_3D_CLUSTER_OFFSET, 8);
        assert_eq!(RANDOM_3D_CLUSTER_COUNT_MAX, 100_000);
        assert_eq!(RANDOM_3D_CLUSTER_HEIGHT_RANGE_MAX, 256);
        assert_eq!(random_3d_cluster_chance(0).map(f32::to_bits), Some(0x3f80_0000));
        assert_eq!(random_3d_cluster_chance(1).map(f32::to_bits), Some(0x3f6a_aaab));
        assert_eq!(random_3d_cluster_chance(2).map(f32::to_bits), Some(0x3f55_5555));
        assert_eq!(random_3d_cluster_chance(5).map(f32::to_bits), Some(0x3f15_5556));
        assert_eq!(random_3d_cluster_chance(8).map(f32::to_bits), Some(0x3eaa_aaaa));
        assert_eq!(random_3d_cluster_chance(11).map(f32::to_bits), Some(0x3daa_aaa8));
        assert_eq!(random_3d_cluster_chance(12).map(f32::to_bits), Some(0));
        assert_eq!(random_3d_cluster_chance(13), None);
    }

    /// RED FIRST (slice 0.1.25): the jar's `web_wall` feature scans the chunk
    /// middle at one of three axes with the jar's facing order, a 14-block
    /// bound, a Java `HashSet<BlockPos>` iteration order (the random draws
    /// follow it), 12 sticky residue attempts per cell with `nextInt(9) - 4`
    /// offsets, and writes `honey_web` with the axis property set. The two
    /// `java_hash_set_order` vectors are OpenJDK's `HashSet` iteration order
    /// over `Vec3i.hashCode` for the same insertion sequences.
    #[test]
    #[rustfmt::skip]
    fn the_web_wall_rule_follows_the_jars_rule() {
        assert_eq!(WEB_WALL_MAX_DISTANCE, 14);
        assert_eq!(WEB_WALL_STICKY_ATTEMPTS, 12);
        assert_eq!(WEB_WALL_STICKY_SPREAD, 9);
        assert_eq!(WEB_WALL_STICKY_OFFSET, 4);
        assert_eq!(
            WebWallAxis::ALL.map(WebWallAxis::property),
            ["northsouth", "updown", "eastwest"]
        );
        assert_eq!(
            WEB_WALL_HONEY_PROPERTIES,
            ["northsouth", "eastwest", "updown"]
        );
        assert_eq!(web_wall_honey_props(WebWallAxis::X), [true, false, false]);
        assert_eq!(web_wall_honey_props(WebWallAxis::Y), [false, false, true]);
        assert_eq!(web_wall_honey_props(WebWallAxis::Z), [false, true, false]);
        assert_eq!(
            web_wall_facings(WebWallAxis::X),
            [[0, 0, -1], [0, 0, 1], [0, 1, 0], [0, -1, 0]]
        );
        assert_eq!(
            web_wall_facings(WebWallAxis::Z),
            [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]]
        );
        assert_eq!(
            web_wall_facings(WebWallAxis::Y),
            [[1, 0, 0], [-1, 0, 0], [0, 0, -1], [0, 0, 1]]
        );
        assert_eq!(
            WebWallFace::ALL.map(WebWallFace::property),
            ["down", "up", "north", "south", "west", "east"]
        );
        assert_eq!(
            WebWallFace::ALL.map(WebWallFace::offset),
            [[0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]]
        );
        assert_eq!(
            WebWallFace::ALL.map(WebWallFace::opposite),
            [
                WebWallFace::Up,
                WebWallFace::Down,
                WebWallFace::South,
                WebWallFace::North,
                WebWallFace::East,
                WebWallFace::West
            ]
        );
        assert_eq!(
            WebWallFace::HORIZONTAL.map(WebWallFace::property),
            ["north", "east", "south", "west"]
        );
        for (pos, want) in [
            ([8, 100, 8], 10_796),
            ([-300, 48, -240], -229_452),
            ([2_000_000_000, 1_000_000, 1_000_000], -1_302_967_296),
        ] {
            assert_eq!(java_block_pos_hash(pos), want, "hash of {pos:?}");
        }
        let seq1 = [
            [8, 100, 8], [8, 100, 7], [8, 100, 6], [8, 100, 5], [8, 100, 4], [8, 100, 3],
            [8, 100, 2], [8, 100, 1], [8, 101, 1], [8, 102, 1], [8, 103, 1], [8, 104, 1],
            [8, 104, 2], [8, 104, 3], [8, 104, 4], [8, 104, 5], [8, 104, 6], [8, 104, 7],
            [8, 104, 8], [8, 104, 9], [8, 103, 9], [8, 102, 9], [8, 101, 9], [8, 100, 9],
            [8, 99, 9], [8, 98, 9], [8, 97, 9], [8, 96, 9], [8, 95, 9], [8, 94, 9], [8, 93, 9],
        ];
        assert_eq!(
            java_hash_set_order(&seq1),
            vec![
                [8, 103, 1], [8, 101, 1], [8, 103, 9], [8, 101, 9], [8, 99, 9],
                [8, 97, 9], [8, 95, 9], [8, 93, 9], [8, 104, 1], [8, 104, 2],
                [8, 102, 1], [8, 104, 3], [8, 104, 4], [8, 100, 1], [8, 104, 5],
                [8, 100, 2], [8, 104, 6], [8, 100, 3], [8, 104, 7], [8, 100, 4],
                [8, 104, 8], [8, 100, 5], [8, 104, 9], [8, 100, 6], [8, 100, 7],
                [8, 102, 9], [8, 100, 8], [8, 100, 9], [8, 98, 9], [8, 96, 9],
                [8, 94, 9],
            ]
        );
        let seq2 = [
            [-300, 48, -240], [-299, 48, -240], [-300, 49, -240], [-300, 48, -241],
            [-299, 49, -241], [-298, 48, -240], [-297, 47, -239], [-296, 46, -238],
            [-295, 45, -237], [-294, 44, -236], [-293, 43, -235], [-292, 42, -234],
            [-291, 41, -233], [-290, 40, -232], [-289, 39, -231], [-288, 38, -230],
            [-287, 37, -229], [-286, 36, -228], [-285, 35, -227], [-284, 34, -226],
            [-283, 33, -225], [-282, 32, -224], [-281, 31, -223], [-280, 30, -222],
            [-279, 29, -221],
        ];
        assert_eq!(
            java_hash_set_order(&seq2),
            vec![
                [-296, 46, -238], [-285, 35, -227], [-300, 48, -240], [-299, 48, -240], [-298, 48, -240],
                [-287, 37, -229], [-289, 39, -231], [-300, 48, -241], [-280, 30, -222], [-291, 41, -233],
                [-293, 43, -235], [-282, 32, -224], [-284, 34, -226], [-295, 45, -237], [-297, 47, -239],
                [-286, 36, -228], [-288, 38, -230], [-300, 49, -240], [-299, 49, -241], [-290, 40, -232],
                [-279, 29, -221], [-292, 42, -234], [-281, 31, -223], [-294, 44, -236], [-283, 33, -225],
            ]
        );
    }

    /// RED FIRST (slice 0.1.31): the jar's carried-block loot family — 8 of
    /// the 12 carried-block tables carried (the 4 naming unported items are
    /// recorded `blocked(unported-item)` in `tools/loot_contract.json`;
    /// `pile_of_pollen_suspicious` has no table and stays
    /// `blocked(brushable-block-entity)`), and the jar's three mineable tool
    /// tags for its carried blocks.
    #[test]
    #[rustfmt::skip]
    fn the_carried_loot_tables_use_only_carried_or_vanilla_items() {
        const CARRIED_BLOCKS: [&str; 13] = [
            "the_bumblezone:beehive_beeswax",
            "the_bumblezone:carvable_wax",
            "the_bumblezone:filled_porous_honeycomb_block",
            "the_bumblezone:glistering_honey_crystal",
            "the_bumblezone:honey_crystal",
            "the_bumblezone:honey_web",
            "the_bumblezone:pile_of_pollen",
            "the_bumblezone:pile_of_pollen_suspicious",
            "the_bumblezone:porous_honeycomb_block",
            "the_bumblezone:redstone_honey_web",
            "the_bumblezone:sticky_honey_residue",
            "the_bumblezone:sugar_infused_cobblestone",
            "the_bumblezone:sugar_infused_stone",
        ];
        let rows = carried_loot();
        assert_eq!(rows.len(), 8);
        assert_eq!(loot_data::TOTAL_LOOT_TABLES, 157);
        assert_eq!(loot_data::CARRIED_BLOCK_TABLES, 12);
        assert_eq!(loot_data::BLOCKED_LOOT, 4);
        assert_eq!(loot_data::NO_TABLE_LOOT, 1);
        for row in rows {
            assert!(
                CARRIED_BLOCKS.contains(&row.block),
                "{}: not a carried block",
                row.block
            );
            assert!(
                row.path.starts_with("blocks/") && row.path.ends_with(".json"),
                "{}: {}",
                row.block,
                row.path
            );
            for token in row.drops.split([' ', '|', '+', ';']) {
                if !token.contains(':') {
                    continue;
                }
                assert!(
                    token.starts_with("minecraft:") || CARRIED_BLOCKS.contains(&token),
                    "{}: drop {} is neither vanilla nor carried",
                    row.block,
                    token
                );
            }
        }
        let filled = rows
            .iter()
            .find(|row| row.block == "the_bumblezone:filled_porous_honeycomb_block")
            .expect("the filled_porous_honeycomb_block table");
        assert_eq!(filled.path, "blocks/filled_porous_honeycomb_block.json");
        assert_eq!(
            filled.drops,
            "silk_touch the_bumblezone:filled_porous_honeycomb_block x1 | else \
             minecraft:honeycomb x1 + the_bumblezone:porous_honeycomb_block x1"
        );
        let honey_web = rows
            .iter()
            .find(|row| row.block == "the_bumblezone:honey_web")
            .expect("the honey_web table");
        assert_eq!(honey_web.drops, "nothing");
        for block in [
            "the_bumblezone:redstone_honey_web",
            "the_bumblezone:sticky_honey_residue",
        ] {
            let row = rows
                .iter()
                .find(|row| row.block == block)
                .unwrap_or_else(|| panic!("missing loot row {block}"));
            assert_eq!(row.drops, "nothing", "{block}");
        }
        for block in [
            "the_bumblezone:beehive_beeswax",
            "the_bumblezone:porous_honeycomb_block",
            "the_bumblezone:sugar_infused_cobblestone",
            "the_bumblezone:sugar_infused_stone",
        ] {
            let row = rows
                .iter()
                .find(|row| row.block == block)
                .unwrap_or_else(|| panic!("missing loot row {block}"));
            assert_eq!(row.drops, format!("{block} x1").as_str(), "{block}");
        }
        let tags = loot_data::TOOL_TAGS;
        assert_eq!(tags.len(), 3);
        let tag = |id: &str| {
            tags.iter()
                .find(|tag| tag.tag == id)
                .unwrap_or_else(|| panic!("missing tool tag {id}"))
        };
        assert_eq!(
            tag("minecraft:mineable/axe").blocks,
            &["the_bumblezone:beehive_beeswax"][..]
        );
        assert_eq!(
            tag("minecraft:mineable/pickaxe").blocks,
            &[
                "the_bumblezone:sugar_infused_cobblestone",
                "the_bumblezone:sugar_infused_stone"
            ][..]
        );
        assert_eq!(
            tag("minecraft:mineable/shovel").blocks,
            &[
                "the_bumblezone:pile_of_pollen",
                "the_bumblezone:pile_of_pollen_suspicious"
            ][..]
        );
    }

    /// RED FIRST (slice 0.1.31): the loot readout prints the jar's carried-block
    /// loot contract — 8 carried of 12 carried-block tables of 157 jar loot
    /// tables, 4 blocked(unported-item), 1 no table blocked(brushable-block-entity),
    /// every carried block's table path and drops, and the three mineable tags.
    #[test]
    #[rustfmt::skip]
    fn the_loot_readout_prints_the_jar_lists() {
        assert_eq!(
            loot_line(),
            "the_bumblezone loot: 8 carried of 12 carried-block tables of 157 jar loot tables; \
             4 blocked(unported-item); 1 no table blocked(brushable-block-entity); \
             the_bumblezone:beehive_beeswax [blocks/beehive_beeswax.json] -> the_bumblezone:beehive_beeswax x1; \
             the_bumblezone:filled_porous_honeycomb_block [blocks/filled_porous_honeycomb_block.json] -> silk_touch the_bumblezone:filled_porous_honeycomb_block x1 | else minecraft:honeycomb x1 + the_bumblezone:porous_honeycomb_block x1; \
             the_bumblezone:honey_web [blocks/honey_web.json] -> nothing; \
             the_bumblezone:porous_honeycomb_block [blocks/porous_honeycomb_block.json] -> the_bumblezone:porous_honeycomb_block x1; \
             the_bumblezone:redstone_honey_web [blocks/redstone_honey_web.json] -> nothing; \
             the_bumblezone:sticky_honey_residue [blocks/sticky_honey_residue.json] -> nothing; \
             the_bumblezone:sugar_infused_cobblestone [blocks/sugar_infused_cobblestone.json] -> the_bumblezone:sugar_infused_cobblestone x1; \
             the_bumblezone:sugar_infused_stone [blocks/sugar_infused_stone.json] -> the_bumblezone:sugar_infused_stone x1; \
             tool tag minecraft:mineable/axe -> the_bumblezone:beehive_beeswax; \
             tool tag minecraft:mineable/pickaxe -> the_bumblezone:sugar_infused_cobblestone, the_bumblezone:sugar_infused_stone; \
             tool tag minecraft:mineable/shovel -> the_bumblezone:pile_of_pollen, the_bumblezone:pile_of_pollen_suspicious"
        );
    }
}

/// A dependency-free reader for the six values the tests need from the
/// checked-in snapshot (R9 allows no serde in the package).
#[cfg(test)]
mod serde_json_like {
    #[derive(Debug)]
    pub struct Values {
        pub min_y: i32,
        pub height: i32,
        pub logical_height: i32,
        pub ambient_light: f32,
        pub has_skylight: bool,
        pub has_ceiling: bool,
        pub coordinate_scale: f64,
        pub monster_spawn_block_light_limit: i32,
        pub monster_spawn_light_level: i32,
        pub fixed_time: i32,
        pub has_raids: bool,
        pub respawn_anchor_works: bool,
        pub piglin_safe: bool,
        pub bed_works: bool,
        pub ultrawarm: bool,
        pub dimension: String,
        pub chunk_generator: String,
        pub biome_source: String,
        pub noise_settings: String,
    }

    pub fn parse_dimension(text: &str) -> Values {
        let number = |key: &str| -> f64 {
            let needle = format!("\"{key}\": ");
            let rest = text
                .split_once(&needle)
                .unwrap_or_else(|| panic!("no {key}"))
                .1;
            rest.split([',', '\n', '}'])
                .next()
                .unwrap_or_default()
                .trim()
                .parse::<f64>()
                .unwrap_or_else(|_| panic!("{key} is not a number"))
        };
        let boolean = |key: &str| -> bool {
            let needle = format!("\"{key}\": ");
            let rest = text
                .split_once(&needle)
                .unwrap_or_else(|| panic!("no {key}"))
                .1;
            rest.starts_with("true")
        };
        let string = |key: &str| -> String {
            let needle = format!("\"{key}\": \"");
            let rest = text
                .split_once(&needle)
                .unwrap_or_else(|| panic!("no {key}"))
                .1;
            rest.split_once('"')
                .unwrap_or_else(|| panic!("{key} unterminated"))
                .0
                .to_owned()
        };
        Values {
            min_y: number("min_y") as i32,
            height: number("height") as i32,
            logical_height: number("logical_height") as i32,
            ambient_light: number("ambient_light") as f32,
            has_skylight: boolean("has_skylight"),
            has_ceiling: boolean("has_ceiling"),
            coordinate_scale: number("coordinate_scale"),
            monster_spawn_block_light_limit: number("monster_spawn_block_light_limit") as i32,
            monster_spawn_light_level: number("monster_spawn_light_level") as i32,
            fixed_time: number("fixed_time") as i32,
            has_raids: boolean("has_raids"),
            respawn_anchor_works: boolean("respawn_anchor_works"),
            piglin_safe: boolean("piglin_safe"),
            bed_works: boolean("bed_works"),
            ultrawarm: boolean("ultrawarm"),
            dimension: string("dimension"),
            chunk_generator: string("chunk_generator"),
            biome_source: string("biome_source"),
            noise_settings: string("noise_settings"),
        }
    }
}
