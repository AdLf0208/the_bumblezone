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
#[path = "spawner_data.rs"]
mod spawner_data;
#[path = "structure_data.rs"]
mod structure_data;
#[cfg(test)]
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

/// Feature types this port can actually place today. Empty: every configured
/// feature the jar's biomes reference needs a custom `FeatureType` whose Java
/// body places the mod's own blocks, fluids, entities or NBT templates, and
/// none of that content is registered yet. The readout prints the count so a
/// later slice that carries one flips it.
pub const CARRIED_TYPES: [&str; 0] = [];

/// The feature readout for one biome, from the compiled value contract: the
/// jar's decoration-step entry count, the steps that hold entries, the carver
/// count and the distinct configured types (and how many are carried). The
/// fail-capable in-game leg parses these numbers from the game-side reply.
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
    format!(
        "{biome} features: {} entries in steps {steps}; carvers {}; {} placed ids -> {} types ({carried} carried)",
        list.entries.len(),
        list.carvers,
        ids.len(),
        kinds.len()
    )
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
        for dy in 0..=length {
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
    format!(
        "{} structure: type {} | start_pool {} | biomes #{} | size {} | step {} | start_height absolute {}",
        row.id,
        row.ty,
        row.start_pool,
        row.biomes,
        row.size,
        row.step,
        row.start_height_absolute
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
             carvers 0; 17 placed ids -> 14 types (0 carried)"
        );
        assert_eq!(
            features_line("the_bumblezone:no_such_biome"),
            "the_bumblezone:no_such_biome features: unknown biome"
        );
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

    /// RED FIRST (slice 0.1.8): the carried structure declaration is the jar's
    /// (`hive_temple`, its Java type id kept, size 6, start height -8, the
    /// has_structure biome tag) and the pillar rows keep the jar's three
    /// trigger/range pairs.
    #[test]
    fn the_structure_contract_matches_the_jars() {
        assert_eq!(structure_data::STRUCTURES.len(), 1, "one carried structure");
        let row = &structure_data::STRUCTURES[0];
        assert_eq!(row.id, "the_bumblezone:hive_temple");
        assert_eq!(row.ty, STRUCTURE_TYPE_ID);
        assert_eq!(row.start_pool, "the_bumblezone:hive_temple");
        assert_eq!(row.biomes, "the_bumblezone:has_structure/hive_temple");
        assert_eq!(row.step, "surface_structures");
        assert_eq!(row.size, 6);
        assert_eq!(row.start_height_absolute, -8);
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
        assert_eq!(
            structure_data::HAS_STRUCTURE_TAGS[0].0,
            row.biomes,
            "the tag row is the structure's own biomes tag"
        );
        assert_eq!(
            structure_data::HAS_STRUCTURE_TAGS[0].1,
            &["#the_bumblezone:the_bumblezone"][..]
        );
        assert_eq!(structure_tag(row.id), Some(row.biomes));
        assert_eq!(structure_tag("the_bumblezone:no_such_structure"), None);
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

    /// RED FIRST (slice 0.1.8): the readout the in-game leg parses: the exact
    /// declaration line, and the refusal for an id no contract carries.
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
