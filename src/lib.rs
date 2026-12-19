//! The Bumblezone for Horizon 26.3 — the one `impl Hooks` at the crate root.
//!
//! Slice 1 registers the dimension the jar declares (`the_bumblezone:the_bumblezone`)
//! and its two Java-named ids (`the_bumblezone:chunk_generator`,
//! `the_bumblezone:biome_source`) with the jar's `dimension_type` values. All pure
//! values, deterministic answers and the readout text live in [`runtime`]; this
//! file is only typed glue to the SDK.
//!
//! Slice 0.1.1 carries the jar's nine `worldgen/biome` definitions as authored
//! 26.3 data and composes the seven `BzBiomeSource` layer families in pure
//! logic, so the source answers mod biomes instead of vanilla stand-ins.
//! Slice 0.1.2 adds those nine biomes' mob spawner lists as authored values and a
//! `/the_bumblezone spawners <biome:id>` readout parsed in game. Slice 0.1.4 adds
//! their climate and effect colours plus the `spawn_costs` overlay, read out by
//! `/the_bumblezone biome <biome:id>`; 0.1.5 adds `/the_bumblezone biome-decoded
//! <biome:id>` (the game's decoded biome view) and 0.1.6 adds
//! `/the_bumblezone spawners-decoded <biome:id>` (the decoded spawner table).
//! The Java terrain shape and configured features remain measured gaps
//! (`blocked(configured-feature-not-registered)`, `blocked(level_reset:R11)`);
//! `notes.md` records both with their symbols.
use mod_api::{
    self, BiomeSource, BlockKey, BlockMetadata, BoundingBox, ChunkAccess, ChunkGenerator, Command,
    CommandArgumentValue, Compound, DimensionSettings, Flow, FoundStructure, GenerationContext,
    HeightmapType, Hooks, PieceContext, RegisterCommandsEvent, Registrar, RegistrationContext,
    RunModCommandEvent, ServerHost, StructureError, StructurePiece, StructureType, Tag, Text,
    VanillaStages,
};
use std::sync::Arc;

mod runtime;

/// The mod's biome source id. Its `possible_biomes` names the nine biomes the
/// package carries as authored 26.3 data (`runtime::BIOMES`), and `noise_biome`
/// answers one of them through the deterministic `BzBiomeSource` layer stack.
#[derive(Default)]
struct BzBiomeSource;

impl BiomeSource for BzBiomeSource {
    fn possible_biomes(&self) -> Vec<String> {
        runtime::BIOMES.iter().map(|id| (*id).to_owned()).collect()
    }

    fn noise_biome(&self, quart: [i32; 3], seed: i64) -> u16 {
        runtime::biome_index(quart, seed)
    }
}

/// The registered generator. The jar's `BzChunkGenerator` builds the Bumblezone's
/// honeycomb terrain; that terrain is a deep slice (no density-function types or
/// Java layer stack at this pin), so this generator leaves the chunk as air.
/// The level still exists, opens and accepts blocks — which is what the readout
/// and the in-game leg prove. `notes.md` records the gap.
struct BzChunkGenerator;

impl ChunkGenerator for BzChunkGenerator {
    fn build_terrain(&self, _chunk: &mut dyn ChunkAccess) {}

    fn vanilla_stages(&self) -> VanillaStages {
        VanillaStages::default()
    }
}

/// The temple's materials as the host registry resolves them once at startup.
#[derive(Clone, Copy, Debug)]
struct TempleMaterials {
    honey_block: BlockKey,
    honeycomb_block: BlockKey,
    red_glass: BlockKey,
    orange_glass: BlockKey,
    yellow_glass: BlockKey,
}

impl TempleMaterials {
    fn key(self, material: runtime::TempleMaterial) -> BlockKey {
        match material {
            runtime::TempleMaterial::HoneyBlock => self.honey_block,
            runtime::TempleMaterial::HoneycombBlock => self.honeycomb_block,
            runtime::TempleMaterial::RedGlass => self.red_glass,
            runtime::TempleMaterial::OrangeGlass => self.orange_glass,
            runtime::TempleMaterial::YellowGlass => self.yellow_glass,
        }
    }
}

/// The jar's structure type is a Java class (`GenericOptimizedStructure`): one
/// template at a projected surface height. This Rust type answers the same
/// carried declaration - it reads the structure JSON's own config for its start
/// height and heightmap projection, finds the surface column of the chunk and
/// lays one piece of the port's regenerated temple. The template itself is ARR
/// art and is not carried (`notes.md` records the gap); the game's spacing,
/// biome and terrain-adaptation checks around the start stay its own.
struct BzStructureType {
    materials: TempleMaterials,
}

impl StructureType for BzStructureType {
    fn find_generation_point(&self, context: &mut dyn GenerationContext) -> Option<FoundStructure> {
        let config = context.config();
        let offset = config_absolute_start_height(&config).unwrap_or(0);
        let heightmap = config_heightmap(&config);
        let chunk = context.chunk();
        let [x, z] = [chunk.x * 16, chunk.z * 16];
        let surface = context.base_height(x, z, heightmap);
        let min = context.min_y();
        let max = context.max_y() - runtime::TEMPLE_SIZE[1];
        let origin = [x, (surface + offset).clamp(min, max), z];
        let seed = context.random().next_long() as u64;
        Some(FoundStructure {
            position: origin,
            pieces: vec![Arc::new(BzTemplePiece {
                origin,
                seed,
                materials: self.materials,
            })],
        })
    }

    fn load_piece(
        &self,
        metadata: &dyn BlockMetadata,
        tag: &Compound,
    ) -> Result<Arc<dyn StructurePiece>, StructureError> {
        let origin = saved_position(tag, "origin")?;
        let seed = match tag.get(&"seed".into()) {
            Some(Tag::Long(value)) => *value as u64,
            _ => return Err(StructureError("missing or invalid saved seed".into())),
        };
        let saved = saved_text(tag, "honey_block")?;
        let known = metadata
            .name(self.materials.honey_block)
            .map_err(|error| StructureError(format!("saved material: {error:?}")))?;
        if saved != known {
            return Err(StructureError(format!(
                "saved block {saved} does not match this piece's {known}"
            )));
        }
        Ok(Arc::new(BzTemplePiece {
            origin,
            seed,
            materials: self.materials,
        }))
    }
}

/// One piece of the hive temple: the port's regenerated layout at `origin`,
/// rebuilt exactly from `seed`.
#[derive(Debug)]
struct BzTemplePiece {
    origin: [i32; 3],
    seed: u64,
    materials: TempleMaterials,
}

impl StructurePiece for BzTemplePiece {
    fn bounding_box(&self) -> BoundingBox {
        BoundingBox::new(
            self.origin,
            [
                self.origin[0] + runtime::TEMPLE_SIZE[0] - 1,
                self.origin[1] + runtime::TEMPLE_SIZE[1] - 1,
                self.origin[2] + runtime::TEMPLE_SIZE[2] - 1,
            ],
        )
    }

    fn post_process(&self, context: &mut dyn PieceContext) -> Result<(), StructureError> {
        for block in runtime::hive_temple(self.origin, self.seed) {
            let state = context.state(self.materials.key(block.material));
            context.set_block(block.pos, state);
        }
        Ok(())
    }

    fn add_additional_save_data(&self, tag: &mut Compound) {
        tag.insert("origin".into(), Tag::IntArray(self.origin.to_vec()));
        tag.insert("seed".into(), Tag::Long(self.seed as i64));
        tag.insert(
            "honey_block".into(),
            Tag::String("minecraft:honey_block".into()),
        );
    }
}

/// The structure config's `start_height.absolute`, as the jar declares it.
fn config_absolute_start_height(config: &Tag) -> Option<i32> {
    match config.get("start_height")?.get("absolute")? {
        Tag::Int(value) => Some(*value),
        _ => None,
    }
}

/// The structure config's `project_start_to_heightmap`, as the pin's heightmap
/// kinds name it; an unknown or absent value keeps the surface heightmap the
/// jar uses.
fn config_heightmap(config: &Tag) -> HeightmapType {
    let name = match config.get("project_start_to_heightmap") {
        Some(Tag::String(name)) => name.to_string().ok(),
        _ => None,
    };
    match name.as_deref() {
        Some("WORLD_SURFACE") => HeightmapType::WorldSurface,
        Some("OCEAN_FLOOR_WG") => HeightmapType::OceanFloorWg,
        Some("OCEAN_FLOOR") => HeightmapType::OceanFloor,
        Some("MOTION_BLOCKING") => HeightmapType::MotionBlocking,
        Some("MOTION_BLOCKING_NO_LEAVES") => HeightmapType::MotionBlockingNoLeaves,
        _ => HeightmapType::WorldSurfaceWg,
    }
}

/// A saved three-integer position.
fn saved_position(tag: &Compound, key: &str) -> Result<[i32; 3], StructureError> {
    match tag.get(&key.into()) {
        Some(Tag::IntArray(values)) if values.len() == 3 => Ok([values[0], values[1], values[2]]),
        _ => Err(StructureError(format!("missing or invalid saved {key}"))),
    }
}

/// A saved string.
fn saved_text(tag: &Compound, key: &str) -> Result<String, StructureError> {
    let Some(Tag::String(value)) = tag.get(&key.into()) else {
        return Err(StructureError(format!("missing or invalid saved {key}")));
    };
    value
        .to_string()
        .map_err(|error| StructureError(error.to_string()))
}

/// The jar's `dimension_type`, field for field where the SDK has a field.
///
/// The jar's `fixed_time: 6000` has no value field here: `has_fixed_time` plus
/// `day_cycle: "none"` keeps the clock still (the exact 6000 is recorded in
/// `notes.md`). `effects`, `natural` and the `main_biomes`/`blob_biomes` tags
/// have no counterpart on `DimensionSettings`.
fn settings() -> DimensionSettings {
    let v = runtime::dimension_values();
    DimensionSettings {
        min_y: v.min_y,
        height: v.height,
        logical_height: v.logical_height,
        has_skylight: v.has_skylight,
        has_ceiling: v.has_ceiling,
        ambient_light: v.ambient_light,
        coordinate_scale: v.coordinate_scale,
        monster_spawn_block_light_limit: v.monster_spawn_block_light_limit,
        monster_spawn_light_level: v.monster_spawn_light_level,
        can_start_raid: v.can_start_raid,
        respawn_anchor_works: v.respawn_anchor_works,
        piglins_zombify: v.piglins_zombify,
        has_fixed_time: v.fixed_time > 0,
        day_cycle: "none".to_owned(),
        // `bed_works: true`: sleep at night and set the respawn point, as the Overworld.
        bed_can_sleep: "when_dark".to_owned(),
        bed_can_set_spawn: "always".to_owned(),
        water_evaporates: v.ultrawarm,
        generator: runtime::CHUNK_GENERATOR_ID.to_owned(),
        noise_settings: runtime::NOISE_SETTINGS_ID.to_owned(),
        biome: "minecraft:plains".to_owned(),
        mod_biome_source: Some(runtime::BIOME_SOURCE_ID.to_owned()),
        infiniburn: "#minecraft:infiniburn_overworld".to_owned(),
        ..DimensionSettings::default()
    }
}

/// Once at startup: the source and generator first, then the level that names
/// both, then the structure type the carried `hive_temple` declaration names.
/// The short names are namespaced by the registrar to the jar's ids.
pub fn register(r: &mut dyn Registrar) {
    r.register_biome_source("biome_source", BzBiomeSource);
    r.register_chunk_generator("chunk_generator", BzChunkGenerator);
    r.register_dimension("the_bumblezone", settings());
    let materials = TempleMaterials {
        honey_block: r.block_key("minecraft:honey_block"),
        honeycomb_block: r.block_key("minecraft:honeycomb_block"),
        red_glass: r.block_key("minecraft:red_stained_glass"),
        orange_glass: r.block_key("minecraft:orange_stained_glass"),
        yellow_glass: r.block_key("minecraft:yellow_stained_glass"),
    };
    r.register_structure_type(runtime::STRUCTURE_TYPE_ID, BzStructureType { materials });
}

/// Plain usages, with no optional `[…]` group: the engine drops a usage whose
/// arguments are optional, so a single `[x]` form would never be in the tree.
pub fn register_commands(event: &mut RegisterCommandsEvent<'_>) {
    event
        .commands
        .push(Command::new("the_bumblezone dimension"));
    event.commands.push(Command::new(
        "the_bumblezone dimension <x:integer> <y:integer> <z:integer> <seed:integer>",
    ));
    event
        .commands
        .push(Command::new("the_bumblezone spawners <biome:id>"));
    event
        .commands
        .push(Command::new("the_bumblezone features <biome:id>"));
    event
        .commands
        .push(Command::new("the_bumblezone biome <biome:id>"));
    event
        .commands
        .push(Command::new("the_bumblezone biome-decoded <biome:id>"));
    event
        .commands
        .push(Command::new("the_bumblezone spawners-decoded <biome:id>"));
    event.commands.push(Command::new(
        "the_bumblezone biome-tag <biome:id> <tag:text>",
    ));
    event
        .commands
        .push(Command::new("the_bumblezone structure <structure:id>"));
}

/// Answer only our own `dimension`, `spawners`, `features`, `biome`,
/// `biome-decoded`, `spawners-decoded`, `biome-tag` and `structure` usages; let
/// everything else through.
pub fn run_command(host: &mut dyn ServerHost, event: &mut RunModCommandEvent<'_>) -> Flow {
    const NAME: &str = "the_bumblezone";
    if event.command.literals.first().map(String::as_str) != Some(NAME) {
        return Flow::Continue;
    }
    let line = match event.command.literals.get(1).map(String::as_str) {
        Some("dimension") => {
            let mut line = runtime::status_line();
            if let (
                Some(CommandArgumentValue::Integer(x)),
                Some(CommandArgumentValue::Integer(y)),
                Some(CommandArgumentValue::Integer(z)),
                Some(CommandArgumentValue::Integer(seed)),
            ) = (
                event.command.argument("x"),
                event.command.argument("y"),
                event.command.argument("z"),
                event.command.argument("seed"),
            ) {
                let index = runtime::biome_index([*x >> 2, *y >> 2, *z >> 2], i64::from(*seed));
                line.push_str(&format!(
                    " | biome {} ({index})",
                    runtime::BIOMES[usize::from(index)]
                ));
            }
            line
        }
        Some("spawners") => {
            // The `id` usage kind delivers a free `namespace:path` identifier as
            // its canonical String (not `CommandArgumentValue::Id`, which is for
            // `resource:<registry>` arguments that must name a held id).
            let Some(CommandArgumentValue::String(biome)) = event.command.argument("biome") else {
                return Flow::Continue;
            };
            runtime::spawners_line(biome)
        }
        Some("features") => {
            let Some(CommandArgumentValue::String(biome)) = event.command.argument("biome") else {
                return Flow::Continue;
            };
            runtime::features_line(biome)
        }
        Some("biome") => {
            let Some(CommandArgumentValue::String(biome)) = event.command.argument("biome") else {
                return Flow::Continue;
            };
            // Two feedback lines: the climate/effects contract and the
            // spawn-cost overlay, each parsed by the in-game leg.
            for line in [runtime::biome_line(biome), runtime::costs_line(biome)] {
                let _ = host.commands().feedback(Text::literal(line));
            }
            return Flow::Cancel;
        }
        Some("biome-decoded") => {
            let Some(CommandArgumentValue::String(biome)) = event.command.argument("biome") else {
                return Flow::Continue;
            };
            // The game's own decode of the authored biome JSON, read through the
            // Bumblezone level's biome table (`LevelRef::biome_properties` and
            // `biome_effects`): the same values `biome` prints from this port's
            // compiled contract, but answered by the 26.3 decoder.
            let level = host.levels().list_levels().into_iter().find(|level| {
                level.dimension().id(&*host).as_deref() == Some(runtime::DIMENSION_ID)
            });
            let decoded = match level {
                Some(level) => match (
                    level.biome_properties(&*host, biome),
                    level.biome_effects(&*host, biome),
                ) {
                    (Some(properties), Some(effects)) => Ok(runtime::DecodedBiome {
                        temperature: properties.temperature,
                        downfall: properties.downfall,
                        has_precipitation: properties.has_precipitation,
                        frozen: properties.frozen,
                        sky: effects.sky,
                        fog: effects.fog,
                        water: effects.water,
                        water_fog: effects.water_fog,
                    }),
                    _ => Err(runtime::DecodeGap::UnknownBiome),
                },
                None => Err(runtime::DecodeGap::LevelUnavailable),
            };
            let line = runtime::decoded_line(biome, decoded);
            let _ = host.commands().feedback(Text::literal(line));
            return Flow::Cancel;
        }
        Some("spawners-decoded") => {
            let Some(CommandArgumentValue::String(biome)) = event.command.argument("biome") else {
                return Flow::Continue;
            };
            // The game's own decode of the authored spawner lists, read through
            // the Bumblezone level's biome table (`LevelRef::biome_spawners`):
            // the same numbers `spawners` prints from this port's compiled
            // contract, but answered by the 26.3 decoder after it parsed the
            // authored `natural_mob_spawns` argument.
            let level = host.levels().list_levels().into_iter().find(|level| {
                level.dimension().id(&*host).as_deref() == Some(runtime::DIMENSION_ID)
            });
            let decoded = match level {
                Some(level) => match level.biome_spawners(&*host, biome) {
                    Some(categories) => {
                        let mut plain = Vec::new();
                        for category in categories {
                            let mut entries = Vec::new();
                            for entry in category.entries {
                                entries.push(runtime::DecodedSpawnEntry {
                                    entity: entry.entity,
                                    weight: entry.weight,
                                    min: entry.min,
                                    max: entry.max,
                                    constant: entry.constant,
                                });
                            }
                            plain.push(runtime::DecodedSpawnCategory {
                                category: category.category,
                                entries,
                            });
                        }
                        Ok(plain)
                    }
                    None => Err(runtime::DecodeGap::UnknownBiome),
                },
                None => Err(runtime::DecodeGap::LevelUnavailable),
            };
            let line = runtime::spawners_decoded_line(biome, decoded);
            let _ = host.commands().feedback(Text::literal(line));
            return Flow::Cancel;
        }
        Some("biome-tag") => {
            let Some(CommandArgumentValue::String(biome)) = event.command.argument("biome") else {
                return Flow::Continue;
            };
            let Some(CommandArgumentValue::String(tag)) = event.command.argument("tag") else {
                return Flow::Continue;
            };
            // Whether the level's live tag tables put the biome in the tag
            // (`LevelRef::biome_in_tag`): the tags this package carries are
            // merged with vanilla's and every other pack's, so the answer is
            // the game's, not this port's compiled mirror.
            let level = host.levels().list_levels().into_iter().find(|level| {
                level.dimension().id(&*host).as_deref() == Some(runtime::DIMENSION_ID)
            });
            let member = match level {
                Some(level) => {
                    let answer = level.biome_in_tag(&*host, biome, tag);
                    answer.ok_or(runtime::DecodeGap::UnknownBiome)
                }
                None => Err(runtime::DecodeGap::LevelUnavailable),
            };
            let line = runtime::biome_tag_line(biome, tag, member);
            let _ = host.commands().feedback(Text::literal(line));
            return Flow::Cancel;
        }
        Some("structure") => {
            let argument = event.command.argument("structure");
            let Some(CommandArgumentValue::String(structure)) = argument else {
                return Flow::Continue;
            };
            let _ = host
                .commands()
                .feedback(Text::literal(runtime::structure_line(structure)));
            // The tag row is the game's answer, not the compiled mirror: ask
            // the Bumblezone level's biome tag tables for every carried biome.
            if let Some(tag) = runtime::structure_tag(structure) {
                let level = host.levels().list_levels().into_iter().find(|level| {
                    level.dimension().id(&*host).as_deref() == Some(runtime::DIMENSION_ID)
                });
                let mut answers: Vec<(&str, Option<bool>)> = Vec::new();
                for biome in runtime::BIOMES {
                    let answer = match &level {
                        Some(level) => level.biome_in_tag(&*host, biome, tag),
                        None => None,
                    };
                    answers.push((biome, answer));
                }
                let line = runtime::structure_tag_line(tag, &answers);
                let _ = host.commands().feedback(Text::literal(line));
            }
            return Flow::Cancel;
        }
        _ => return Flow::Continue,
    };
    let _ = host.commands().feedback(Text::literal(line));
    Flow::Cancel
}

#[derive(Default)]
struct Mod;

#[mod_api::horizon_mod]
impl Hooks for Mod {
    fn register(&self, r: &mut dyn Registrar, _context: &RegistrationContext) {
        register(r);
    }

    fn register_commands(&self, _host: &mut dyn ServerHost, event: &mut RegisterCommandsEvent<'_>) {
        register_commands(event);
    }

    fn run_mod_command(
        &self,
        host: &mut dyn ServerHost,
        event: &mut RunModCommandEvent<'_>,
    ) -> Flow {
        run_command(host, event)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_registered_settings_pass_the_sdks_own_validation() {
        let actual = settings();
        assert_eq!(actual.invalid_field(), None);
        assert_eq!(actual.invalid_biome_source(), None);
    }

    #[test]
    fn the_settings_are_the_jars_dimension_type() {
        let actual = settings();
        let v = runtime::dimension_values();
        assert_eq!(actual.min_y, 0);
        assert_eq!(actual.height, 256);
        assert_eq!(actual.logical_height, 256);
        assert!(!actual.has_skylight);
        assert!(actual.has_ceiling);
        assert_eq!(actual.ambient_light, v.ambient_light);
        assert_eq!(actual.coordinate_scale, 4.0);
        assert_eq!(actual.monster_spawn_light_level, (11, 11));
        assert_eq!(actual.monster_spawn_block_light_limit, 12);
        assert!(!actual.can_start_raid);
        assert!(!actual.respawn_anchor_works);
        assert!(!actual.piglins_zombify);
        assert!(actual.has_fixed_time);
        assert_eq!(actual.generator, runtime::CHUNK_GENERATOR_ID);
        assert_eq!(actual.noise_settings, runtime::NOISE_SETTINGS_ID);
        assert_eq!(
            actual.mod_biome_source.as_deref(),
            Some(runtime::BIOME_SOURCE_ID)
        );
    }

    #[test]
    fn the_source_lists_the_jars_nine_biomes() {
        let source = BzBiomeSource;
        let biomes = source.possible_biomes();
        let want: Vec<String> = runtime::BIOMES.iter().map(|id| (*id).to_owned()).collect();
        assert_eq!(biomes, want);
        assert!(biomes.iter().all(|id| id.starts_with("the_bumblezone:")));
        for quart in [[0, 16, 0], [5, -8, 2]] {
            let index = source.noise_biome(quart, 20_261_105);
            assert!(usize::from(index) < biomes.len());
            assert!(biomes[usize::from(index)].starts_with("the_bumblezone:"));
        }
    }

    #[test]
    fn the_probed_cell_readout_names_a_mod_biome() {
        // Mirrors the in-game leg: `ctl chat "/the_bumblezone dimension 0 8 0 20261105"`.
        let index = runtime::biome_index([0 >> 2, 8 >> 2, 0 >> 2], 20_261_105);
        let id = runtime::BIOMES[usize::from(index)];
        assert!(
            id.starts_with("the_bumblezone:"),
            "the probed cell must name a mod biome, got {id}"
        );
    }

    #[test]
    fn the_readouts_are_declared_as_plain_usages() {
        let mut commands = Vec::new();
        let mut event = RegisterCommandsEvent {
            commands: &mut commands,
        };
        register_commands(&mut event);
        let usages: Vec<&str> = commands.iter().map(|c| c.usage.as_str()).collect();
        assert_eq!(
            usages,
            vec![
                "the_bumblezone dimension",
                "the_bumblezone dimension <x:integer> <y:integer> <z:integer> <seed:integer>",
                "the_bumblezone spawners <biome:id>",
                "the_bumblezone features <biome:id>",
                "the_bumblezone biome <biome:id>",
                "the_bumblezone biome-decoded <biome:id>",
                "the_bumblezone spawners-decoded <biome:id>",
                "the_bumblezone biome-tag <biome:id> <tag:text>",
                "the_bumblezone structure <structure:id>",
            ]
        );
        assert!(usages.iter().all(|usage| !usage.contains('[')));
        // The id usages take a namespaced biome id, delivered as a String and
        // parsed by `run_command`; the in-game leg asserts the game-side reply.
        assert!(usages[2].ends_with("<biome:id>"));
        assert!(usages[3].ends_with("<biome:id>"));
    }
}
