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
    self, AddPackFindersEvent, BiomeSource, BlockKey, BlockMetadata, BoundingBox, ChunkAccess,
    ChunkGenerator, Command, CommandArgumentValue, Compound, DimensionSettings, Flow,
    FoundStructure, GenerationContext, HeightmapType, Hooks, HostSide, Identifier,
    PackRegistration, PackType, PieceContext, RegisterCommandsEvent, Registrar,
    RegistrationContext, RunModCommandEvent, ServerHost, StructureError, StructurePiece,
    StructureRandom, StructureType, Tag, TagKey, Text, VanillaStages,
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

/// The registered generator. The jar's `BzChunkGenerator` builds the
/// Bumblezone's honeycomb terrain from `bz_noise_settings`; this port builds it
/// one layer family at a time. The layers so far are `final_density`
/// ([`runtime::final_density`]): its pure-y terms, the floor and ceiling
/// gradients (each moved by its own octave noise) and the Java
/// `biome_function` term ([`runtime::biome_function`]), clamped as the density
/// function declares. Both solid runs of every column are written with the
/// noise settings' default block. The level's surface stage then applies the
/// jar's `surface_rule` - carried as the 26.3 material rule
/// `the_bumblezone:bz_surface_rule` - over those runs, because
/// [`BzChunkGenerator::vanilla_stages`] asks for it.
struct BzChunkGenerator {
    default_block: BlockKey,
}

impl ChunkGenerator for BzChunkGenerator {
    fn build_terrain(&self, chunk: &mut dyn ChunkAccess) {
        // Resolve the state once per chunk, before the writing loop.
        let solid_block = chunk.state(self.default_block);
        let pos = chunk.pos();
        let min_y = chunk.min_y();
        let max_y = min_y + chunk.height() - 1;
        let seed = chunk.seed();
        let noise = runtime::TerrainNoise::new(seed);
        let min_x = pos.x * 16;
        let min_z = pos.z * 16;
        for x in 0..16 {
            for z in 0..16 {
                let (block_x, block_z) = (min_x + x, min_z + z);
                let biome_term = runtime::biome_function(block_x, block_z, seed);
                let column = runtime::ColumnTerrain::at(block_x, block_z, &noise, biome_term);
                for y in min_y..=max_y {
                    if column.solid(y) {
                        chunk.set_block([block_x, y, block_z], solid_block);
                    }
                }
            }
        }
    }

    fn vanilla_stages(&self) -> VanillaStages {
        terrain_stages()
    }
}

/// The vanilla stages the Bumblezone level runs over the port's terrain: the
/// surface stage paints the jar's material rule, and the FEATURES stage runs
/// the biomes' placed features (hive_pillar's step 0 carries the port's
/// `beehive_beeswax_boundaries`). Carvers and structures stay off: the jar's
/// biomes declare no carvers, and the BZ generator has no structure stages yet.
fn terrain_stages() -> VanillaStages {
    // The jar's surface rule is the level's material rule
    // (`data/the_bumblezone/worldgen/material_rule/bz_surface_rule.json`,
    // carried from the jar's values) and the noise settings that name it are
    // carried too, so the vanilla surface stage paints this terrain.
    VanillaStages {
        surface: true,
        features: true,
        ..VanillaStages::default()
    }
}

/// The jar's `beehive_beeswax_boundaries` feature type: it writes the mod's
/// beehive beeswax across the level's bottom seven and top six layers, over
/// the 16x16 area of the feature's origin, thinning the rows away from the
/// edge with the jar's own per-row chance. The rows and the chance are pure
/// logic in [`runtime`]; this struct is the typed glue. The jar's own feature
/// adds `origin.y` to the absolute layer index, which double-counts the origin
/// during decoration (it starts at y 0) and puts the write out of bounds from
/// a command at another height; this port writes the absolute level layers.
struct BzBeeswaxBoundaries {
    wax: BlockKey,
}

impl mod_api::FeatureType for BzBeeswaxBoundaries {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let (Some(min_y), Some(max_y)) = (context.min_y(), context.max_y()) else {
            return Ok(false);
        };
        let wax = context.state(self.wax);
        for (y, diff) in runtime::wax_boundary_layers(min_y, max_y) {
            for x in 0..16 {
                for z in 0..16 {
                    let written = match runtime::wax_layer_threshold(diff) {
                        None => true,
                        Some(threshold) => threshold < context.random().next_float(),
                    };
                    if written {
                        let pos = [origin[0] + x, y, origin[2] + z];
                        context.set_block(pos, wax, mod_api::BlockUpdateFlags::NONE);
                    }
                }
            }
        }
        Ok(true)
    }
}

/// The jar's `carvable_wax_roads` feature type: in the configured biome
/// (`the_bumblezone:floral_meadow` in the carried configured feature) it
/// scans each of the chunk's 16x16 columns from y 70 down to y 20 for the
/// topmost dirt-family block with an empty-collision block above it, then
/// writes `carvable_wax` with `carving=bricks` or `carving=flower` in the two
/// narrow OpenSimplex2 `noise3_ImproveXZ` bands around zero. The noise, the
/// bands, the z-skip and the biome-zoom quart are pure logic in [`runtime`];
/// this struct is the typed glue. The jar's 1.21.1 `BlockTags.DIRT` test is
/// carried as the 26.4.1 tag that merges the split dirt family
/// (`minecraft:substrate_overworld`), and its collision-shape emptiness is
/// read through `FeatureContext::can_occlude` (the API's state-level flag).
/// The jar's fluid branch that writes `rooted_dirt` under a fluid is not
/// reachable here: `FeatureContext` exposes no fluid state, and in the carried
/// `floral_meadow` configuration the block above the surface is air.
struct BzCarvableWaxRoads {
    wax: BlockKey,
    dirt_family: Option<TagKey>,
}

impl mod_api::FeatureType for BzCarvableWaxRoads {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let biome = match context.config().get("biome") {
            Some(mod_api::DatapackValue::Text(biome)) => biome.clone(),
            _ => return Ok(false),
        };
        let Some(seed) = context.seed() else {
            return Ok(false);
        };
        let Some(dirt_family) = self.dirt_family else {
            return Ok(false);
        };
        let bricks = context.state_with(self.wax, &[("carving", "bricks")]);
        let flower = context.state_with(self.wax, &[("carving", "flower")]);
        let (ox, oz) = (origin[0], origin[2]);
        for x in 0..16_i32 {
            let mut z = 0_i32;
            while z <= 15 {
                let bx = ox + x;
                let bz = oz + z;
                // The jar's `getBiome(x, 70, z).is(targetBiome)`: the zoomed
                // quart's stored noise biome, compared by id.
                let quart = runtime::zoomed_quart([bx, 70, bz], seed);
                if context.noise_biome_is(quart, &biome) != Some(true) {
                    z += 1;
                    continue;
                }
                // Scan y 70..=20 for the jar's candidate: a dirt-family block
                // with an empty-collision block above it.
                let mut surface_y = None;
                let mut y = 70_i32;
                let mut above_occludes = None;
                while y >= 20 {
                    let pos = [bx, y, bz];
                    let dirt = context.block_in_tag(pos, dirt_family) == Some(true);
                    if dirt && above_occludes == Some(false) {
                        surface_y = Some(y);
                        break;
                    }
                    above_occludes = Some(context.can_occlude(pos).unwrap_or(true));
                    y -= 1;
                }
                let Some(surface_y) = surface_y else {
                    z += 1;
                    continue;
                };
                let noise = runtime::open_simplex_noise3_improve_xz(
                    seed,
                    f64::from(bx) * 0.02225,
                    0.0,
                    f64::from(bz) * 0.02225,
                );
                if let Some(skip) = runtime::wax_road_z_skip(noise) {
                    // The jar's zSkipping then the for-loop's z++.
                    z += skip + 1;
                    continue;
                }
                let Some(carving) = runtime::wax_road_carving(noise) else {
                    z += 1;
                    continue;
                };
                let state = match carving {
                    runtime::WaxRoadCarving::Bricks => bricks,
                    runtime::WaxRoadCarving::Flower => flower,
                };
                // The jar writes with `setBlock(..., false)`: no updates.
                context.set_block([bx, surface_y, bz], state, mod_api::BlockUpdateFlags::NONE);
                z += 1;
            }
        }
        Ok(true)
    }
}

/// The jar's `glistering_honey_crystal_ceiling_bands` feature type: in the
/// configured biome (`the_bumblezone:bumbling_beepartments` in the carried
/// configured feature) it scans each of the chunk's 16x16 columns from y 100
/// up to y 220 for a `filled_porous_honeycomb_block` directly above air (the
/// ceiling bottom), draws OpenSimplex2 `noise3_ImproveXZ` at
/// `(x * 0.015, 0, z * 0.015)`, skips z columns in the jar's `zSkipping` band
/// (`noise - 0.21f > 0`), and in its fill band (`noise^2 < 0.0175f`) writes
/// `glistering_honey_crystal[facing=down]` upward from the ceiling bottom for
/// at most seven filled porous honeycomb blocks (the jar's `fillUpward`).
/// The band rule is pure logic in [`runtime`]; this struct is the typed glue.
struct BzGlisteringHoneyCrystalCeilingBands {
    filled_porous: BlockKey,
    crystal: BlockKey,
}

impl mod_api::FeatureType for BzGlisteringHoneyCrystalCeilingBands {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let biome = match context.config().get("biome") {
            Some(mod_api::DatapackValue::Text(biome)) => biome.clone(),
            _ => return Ok(false),
        };
        let Some(seed) = context.seed() else {
            return Ok(false);
        };
        let filled_porous = context.state(self.filled_porous);
        let crystal = context.state_with(self.crystal, &[("facing", "down")]);
        let (ox, oz) = (origin[0], origin[2]);
        for x in 0..16_i32 {
            let mut z = 0_i32;
            while z <= 15 {
                let bx = ox + x;
                let bz = oz + z;
                // The jar's `getBiome(x, 100, z).is(targetBiome)`: the zoomed
                // quart's stored noise biome, compared by id.
                let quart = runtime::zoomed_quart([bx, 100, bz], seed);
                if context.noise_biome_is(quart, &biome) != Some(true) {
                    z += 1;
                    continue;
                }
                // The jar's scan from y 100 to 220 for a filled porous honeycomb
                // block directly above air (the ceiling bottom). The air cell is
                // remembered from the previous read, so the first solid cell
                // below the ceiling cannot match.
                let mut previous: Option<mod_api::BlockState> = None;
                let mut ceiling_y = None;
                let mut y = 100_i32;
                while y <= 220 {
                    let pos = [bx, y, bz];
                    let Some(current) = context.block(pos) else {
                        break;
                    };
                    let above_air = previous.is_some_and(|state| context.is_air(state));
                    if current == filled_porous && above_air {
                        ceiling_y = Some(y);
                        break;
                    }
                    previous = Some(current);
                    y += 1;
                }
                let Some(ceiling_y) = ceiling_y else {
                    z += 1;
                    continue;
                };
                let noise = runtime::open_simplex_noise3_improve_xz(
                    seed,
                    f64::from(bx) * 0.015,
                    0.0,
                    f64::from(bz) * 0.015,
                );
                match runtime::glistering_ceiling_band(noise) {
                    runtime::GlisteringCeilingBand::Skip(extra) => {
                        // The jar's zSkipping then the for-loop's z++.
                        z += extra + 1;
                        continue;
                    }
                    runtime::GlisteringCeilingBand::Fill => {
                        // The jar's fillUpward: up to seven filled porous
                        // honeycomb blocks from the ceiling bottom, no updates.
                        for offset in 0..runtime::GLISTERING_BAND_HEIGHT {
                            let pos = [bx, ceiling_y + offset, bz];
                            if context.block(pos) == Some(filled_porous) {
                                context.set_block(pos, crystal, mod_api::BlockUpdateFlags::NONE);
                            } else {
                                break;
                            }
                        }
                    }
                    runtime::GlisteringCeilingBand::None => {}
                }
                z += 1;
            }
        }
        Ok(true)
    }
}

/// The jar's `wax_and_stone_surface_bands` feature type: in the configured
/// biome (`the_bumblezone:howling_constructs` in the carried configured
/// feature) it checks each column's stored noise biome at its y 60 start
/// (quart `[x >> 2, 15, z >> 2]`, the chunk section's generation palette),
/// scans y 60 down to 20 for a block that occludes with an empty-collision
/// block above it (the floor surface), draws K.jpg's
/// `OpenSimplex2F(seed).noise3_Classic(x * 0.01, z * 0.01, 0)` and its
/// `(x * -0.011, z * -0.011)` sibling, and in the jar's two band stages fills
/// `carvable_wax[carving=grate|bricks]` or
/// `sugar_infused_stone|cobblestone` downward for `random.nextInt(3) + 4`
/// occluding blocks, each written with `setBlock(..., false)` (no updates).
/// The bands and the noise are pure logic in [`runtime`]; this struct is the
/// typed glue.
struct BzWaxAndStoneSurfaceBands {
    carvable_wax: BlockKey,
    sugar_infused_stone: BlockKey,
    sugar_infused_cobblestone: BlockKey,
}

impl mod_api::FeatureType for BzWaxAndStoneSurfaceBands {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let biome = match context.config().get("biome") {
            Some(mod_api::DatapackValue::Text(biome)) => biome.clone(),
            _ => return Ok(false),
        };
        let Some(seed) = context.seed() else {
            return Ok(false);
        };
        let noise = runtime::OpenSimplex2f::new(seed);
        let grate = context.state_with(self.carvable_wax, &[("carving", "grate")]);
        let bricks = context.state_with(self.carvable_wax, &[("carving", "bricks")]);
        let stone = context.state(self.sugar_infused_stone);
        let cobblestone = context.state(self.sugar_infused_cobblestone);
        let (ox, oz) = (origin[0], origin[2]);
        for x in 0..16_i32 {
            for z in 0..16_i32 {
                let bx = ox + x;
                let bz = oz + z;
                // The jar's `bulkSectionAccess.getBiome(pos, level)` at the
                // column's y 60 start: the chunk section's stored noise biome
                // at quart [x >> 2, 15, z >> 2] (before the block-position
                // zoom).
                if context.noise_biome_is([bx >> 2, 60 >> 2, bz >> 2], &biome) != Some(true) {
                    continue;
                }
                // The jar's y 60..=20 scan for a block that occludes with an
                // empty-collision block above it.
                let mut previous_occludes = None;
                let mut surface_y = None;
                let mut y = 60_i32;
                while y >= 20 {
                    let pos = [bx, y, bz];
                    let current_occludes = context.can_occlude(pos).unwrap_or(true);
                    if current_occludes && previous_occludes == Some(false) {
                        surface_y = Some(y);
                        break;
                    }
                    previous_occludes = Some(current_occludes);
                    y -= 1;
                }
                let Some(surface_y) = surface_y else {
                    continue;
                };
                let noise1 = noise.noise3_classic(f64::from(bx) * 0.01, f64::from(bz) * 0.01, 0.0);
                let noise2 =
                    noise.noise3_classic(f64::from(bx) * -0.011, f64::from(bz) * -0.011, 0.0);
                let Some(band) = runtime::wax_and_stone_band(noise1, noise2) else {
                    continue;
                };
                let state = match band {
                    runtime::WaxStoneBand::WaxGrate => grate,
                    runtime::WaxStoneBand::WaxBricks => bricks,
                    runtime::WaxStoneBand::SugarStone => stone,
                    runtime::WaxStoneBand::SugarCobblestone => cobblestone,
                };
                // The jar's `fillDownward`: `random.nextInt(3) + 4` occluding
                // blocks downward, each written with `setBlock(..., false)`.
                let depth = context.random().next_int_bound(3) + 4;
                for offset in 0..depth {
                    let pos = [bx, surface_y - offset, bz];
                    if context.can_occlude(pos).unwrap_or(true) {
                        context.set_block(pos, state, mod_api::BlockUpdateFlags::NONE);
                    } else {
                        break;
                    }
                }
            }
        }
        Ok(true)
    }
}

/// The jar's `layered_block_surface` feature type: in the configured biome
/// (`the_bumblezone:pollinated_fields` for `pollinated_surface_thin` and
/// `the_bumblezone:pollinated_pillar` for `pollinated_surface_thick`) it walks
/// the chunk's 16x16 columns at the level's top y, reads the chunk section's
/// stored noise biome there (skipping the tag it must not fuzz into and
/// halving a neighbouring pile when a target biome sits two blocks away in a
/// horizontal direction), scans down to the sea level for a sturdy surface
/// with an air block above, and writes `pile_of_pollen[layers=...]` (or the
/// rare `pile_of_pollen_suspicious[dusted=0]`) upward for `height` blocks with
/// `setBlock(..., false)`. The layer height and the rare-state eligibility are
/// pure logic in [`runtime`]; this struct is the typed glue.
struct BzLayeredBlockSurface {
    pile: BlockKey,
    suspicious: BlockKey,
    air: BlockKey,
}

impl mod_api::FeatureType for BzLayeredBlockSurface {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let biome = match context.config().get("biome") {
            Some(mod_api::DatapackValue::Text(biome)) => biome.clone(),
            _ => return Ok(false),
        };
        let tag = match context.config().get("biome_tag_to_not_fuzz_into") {
            Some(mod_api::DatapackValue::Text(tag)) => tag.clone(),
            _ => return Ok(false),
        };
        let config_height = match context.config().get("height") {
            Some(mod_api::DatapackValue::Int(height)) => *height as i32,
            _ => return Ok(false),
        };
        let rare_chance = match context.config().get("rare_state_chance") {
            Some(mod_api::DatapackValue::Float(chance)) => *chance as f32,
            _ => return Ok(false),
        };
        let Some(seed) = context.seed() else {
            return Ok(false);
        };
        let Some(max_y) = context.max_y() else {
            return Ok(false);
        };
        let Some(sea_level) = context.sea_level() else {
            return Ok(false);
        };
        let noise = runtime::OpenSimplex2f::new(seed);
        let mut pile_states: Vec<mod_api::BlockState> = Vec::with_capacity(8);
        for layer in 1..=8_i32 {
            let value = layer.to_string();
            let state = context.state_with(self.pile, &[("layers", value.as_str())]);
            pile_states.push(state);
        }
        let rare_state = context.state_with(self.suspicious, &[("dusted", "0")]);
        let tag_members: &[&str] = match runtime::biome_tag_members(&tag) {
            Some(members) => members,
            None => &[],
        };
        let (ox, oz) = (origin[0], origin[2]);
        for x_offset in 0..16_i32 {
            for z_offset in 0..16_i32 {
                let bx = ox + x_offset;
                let bz = oz + z_offset;
                let mut lower_pile = false;
                let quart = [bx >> 2, max_y >> 2, bz >> 2];
                if context.noise_biome_is(quart, &biome) != Some(true) {
                    let mut in_tag = false;
                    for member in tag_members {
                        if context.noise_biome_is(quart, member) == Some(true) {
                            in_tag = true;
                            break;
                        }
                    }
                    if in_tag {
                        continue;
                    }
                    let mut skip_spot = true;
                    for [dx, dz] in runtime::LAYERED_SURFACE_FUZZ_DIRECTIONS {
                        let nearby = [(bx + dx) >> 2, max_y >> 2, (bz + dz) >> 2];
                        if context.noise_biome_is(nearby, &biome) == Some(true)
                            && context.random().next_boolean()
                        {
                            skip_spot = false;
                            lower_pile = true;
                            break;
                        }
                    }
                    if skip_spot {
                        continue;
                    }
                }
                let mut previous: Option<mod_api::BlockState> = None;
                let mut y = max_y;
                while y >= sea_level - 1 {
                    let Some(current) = context.block([bx, y, bz]) else {
                        break;
                    };
                    let previous_is_air = previous.is_some_and(|state| state.block() == self.air);
                    let is_pile =
                        current.block() == self.pile || current.block() == self.suspicious;
                    if !context.is_air(current) && previous_is_air && !is_pile {
                        let sturdy = context
                            .is_face_sturdy(
                                [bx, y, bz],
                                mod_api::BlockFace::Up,
                                mod_api::SupportType::Full,
                            )
                            .unwrap_or(false);
                        if !sturdy {
                            previous = Some(current);
                            y -= 1;
                            continue;
                        }
                        for height in 1..=config_height {
                            if y + height >= max_y {
                                break;
                            }
                            let final_pos = [bx, y + height, bz];
                            if height > 1 {
                                let Some(final_state) = context.block(final_pos) else {
                                    break;
                                };
                                if !context.is_air(final_state) {
                                    break;
                                }
                            }
                            let mut layer_height = 8;
                            if height == config_height {
                                let value =
                                    runtime::layered_surface_noise(&noise, bx, y, bz, height);
                                layer_height = runtime::layered_surface_layer_height(value);
                            }
                            if lower_pile {
                                layer_height = runtime::layered_surface_lower_pile(layer_height);
                            }
                            let rare = runtime::layered_surface_rare_eligible(
                                height,
                                config_height,
                                layer_height,
                            ) && context.random().next_float() < rare_chance;
                            let state = if rare {
                                rare_state
                            } else {
                                pile_states[(layer_height - 1) as usize]
                            };
                            context.set_block(final_pos, state, mod_api::BlockUpdateFlags::NONE);
                        }
                    }
                    previous = Some(current);
                    y -= 1;
                }
            }
        }
        Ok(true)
    }
}

/// The config schema of the jar's `layered_block_surface` feature type: the
/// carried configured features' fields (the jar's `BiomeBasedLayerConfig`
/// codec: height, state, rare_state, rare_state_chance,
/// suspicious_block_loot, biome and biome_tag_to_not_fuzz_into).
fn layered_surface_schema() -> Vec<mod_api::DatapackField> {
    use mod_api::{DatapackField, DatapackFieldKind};
    let state_block = |property: &str| DatapackFieldKind::Object {
        fields: vec![
            DatapackField::required("Name", DatapackFieldKind::Identifier),
            DatapackField::required(
                "Properties",
                DatapackFieldKind::Object {
                    fields: vec![DatapackField::required(
                        property,
                        DatapackFieldKind::Text { max_len: 16 },
                    )],
                    max_len: 64,
                },
            ),
        ],
        max_len: 256,
    };
    vec![
        DatapackField::required("biome", DatapackFieldKind::Identifier),
        DatapackField::required("biome_tag_to_not_fuzz_into", DatapackFieldKind::Identifier),
        DatapackField::required("height", DatapackFieldKind::Int { min: 0, max: 4064 }),
        DatapackField::required("state", state_block("layers")),
        DatapackField::required("rare_state", state_block("dusted")),
        DatapackField::required(
            "rare_state_chance",
            DatapackFieldKind::Float { min: 0.0, max: 1.0 },
        ),
        DatapackField::required("suspicious_block_loot", DatapackFieldKind::Identifier),
    ]
}

/// Tracks each chunk section's non-air block count so the jar's
/// `LevelChunkSection.hasOnlyAir` skip is reproduced exactly: the 16x16x16
/// section is scanned once and every write updates the count.
struct SectionAir {
    counts: std::collections::BTreeMap<[i32; 3], u32>,
}

impl SectionAir {
    fn new() -> Self {
        Self {
            counts: std::collections::BTreeMap::new(),
        }
    }

    /// Whether the chunk section holding `pos` has only air blocks, or `None`
    /// once a block read failed.
    fn only_air(
        &mut self,
        context: &mut dyn mod_api::FeatureContext,
        pos: [i32; 3],
    ) -> Option<bool> {
        let key = [pos[0] >> 4, pos[1] >> 4, pos[2] >> 4];
        if let Some(&count) = self.counts.get(&key) {
            return Some(count == 0);
        }
        let (bx, by, bz) = (key[0] << 4, key[1] << 4, key[2] << 4);
        let mut count = 0_u32;
        for dy in 0..16 {
            for dx in 0..16 {
                for dz in 0..16 {
                    let state = context.block([bx + dx, by + dy, bz + dz])?;
                    if !context.is_air(state) {
                        count += 1;
                    }
                }
            }
        }
        self.counts.insert(key, count);
        Some(count == 0)
    }

    /// Keep the section's non-air count exact after a write from `old_air` to
    /// `new_air` at `pos`.
    fn note_write(&mut self, pos: [i32; 3], old_air: bool, new_air: bool) {
        if old_air == new_air {
            return;
        }
        let key = [pos[0] >> 4, pos[1] >> 4, pos[2] >> 4];
        if let Some(count) = self.counts.get_mut(&key) {
            if new_air {
                *count = count.saturating_sub(1);
            } else {
                *count += 1;
            }
        }
    }
}

/// The resolved block states the jar's `pollinated_caves` carve writes.
struct CaveStates {
    pile: Vec<mod_api::BlockState>,
    filled_porous: mod_api::BlockState,
    cave_air: mod_api::BlockState,
}

/// The jar's `pollinated_caves` feature type: over the chunk's 16x16 columns
/// at y offsets 15..genDepth-15 (with the jar's all-air section skip) it draws
/// two OpenSimplex2F noises -- the level seed and seed + 3451 -- at
/// `(x * 0.01, z * 0.01, y * 0.0325)`, skips z columns on the 0.2/0.4/0.6
/// bands, and inside the `noise1^2 + noise2^2 + max((30f - yOffset) / 90f, 0)`
/// radius: carves `minecraft:cave_air`, writes `pile_of_pollen[layers=3]` on a
/// motion-blocking block with two cave_air blocks above it, and writes
/// `filled_porous_honeycomb_block` in the 0.0105f..0.015f shell band when
/// `(noise1 * 3) % 2 < 0.35`. The rule functions are pure in [`runtime`]; this
/// struct is the typed glue. The jar's NO_CAVES structure-start Y range and
/// its fluid-state checks are not expressible (`FeatureContext` has no
/// structure or fluid query; the port places no structures in worldgen and
/// the carried terrain places no fluids), and `blocksMotion()` is read as the
/// full upward sturdy face (equal on every carried full-cube terrain block).
struct BzPollinatedCaves {
    pile: BlockKey,
    filled_porous: BlockKey,
    cave_air: BlockKey,
    force_cave_tag: Option<TagKey>,
}

impl BzPollinatedCaves {
    fn carve(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        sections: &mut SectionAir,
        pos: [i32; 3],
        value: f64,
        noise1: f64,
        states: &CaveStates,
    ) {
        let Some(state) = context.block(pos) else {
            return;
        };
        if context.is_air(state) {
            return;
        }
        // The jar's fluid-state checks are assumed empty (no fluid query in
        // FeatureContext; the carried terrain places no fluids).
        if state.block() == self.pile {
            return;
        }
        let force_cave = self
            .force_cave_tag
            .is_some_and(|tag| context.block_in_tag(pos, tag) == Some(true));
        if force_cave {
            return;
        }
        if value > runtime::POLLINATED_CAVES_SHELL_LIMIT {
            if runtime::pollinated_caves_shell_phase(noise1) {
                context.set_block(pos, states.filled_porous, mod_api::BlockUpdateFlags::NONE);
            }
            return;
        }
        let below_pos = [pos[0], pos[1] - 1, pos[2]];
        let Some(below) = context.block(below_pos) else {
            return;
        };
        let sturdy = context
            .is_face_sturdy(
                below_pos,
                mod_api::BlockFace::Up,
                mod_api::SupportType::Full,
            )
            .unwrap_or(false);
        let below_motion = !context.is_air(below) && sturdy;
        if below_motion {
            let layers = runtime::pollinated_caves_pile_layers(noise1);
            let index = (layers.clamp(1, 8) - 1) as usize;
            context.set_block(pos, states.pile[index], mod_api::BlockUpdateFlags::NONE);
            let height = runtime::pollinated_caves_carve_height(noise1);
            for offset in 1..=height {
                let cursor = [pos[0], pos[1] + offset, pos[2]];
                let Some(old) = context.block(cursor) else {
                    return;
                };
                context.set_block(cursor, states.cave_air, mod_api::BlockUpdateFlags::NONE);
                sections.note_write(cursor, context.is_air(old), true);
            }
        } else {
            context.set_block(pos, states.cave_air, mod_api::BlockUpdateFlags::NONE);
            sections.note_write(pos, false, true);
        }
    }
}

impl mod_api::FeatureType for BzPollinatedCaves {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let Some(seed) = context.seed() else {
            return Ok(false);
        };
        let Some(min_y) = context.min_y() else {
            return Ok(false);
        };
        let Some(max_y) = context.max_y() else {
            return Ok(false);
        };
        let gen_depth = max_y - min_y + 1;
        let noise1_gen = runtime::OpenSimplex2f::new(seed);
        let second_seed = seed.wrapping_add(runtime::POLLINATED_CAVES_SEED_OFFSET);
        let noise2_gen = runtime::OpenSimplex2f::new(second_seed);
        let mut pile = Vec::with_capacity(8);
        for layer in 1..=8_i32 {
            let value = layer.to_string();
            pile.push(context.state_with(self.pile, &[("layers", value.as_str())]));
        }
        let states = CaveStates {
            pile,
            filled_porous: context.state(self.filled_porous),
            cave_air: context.state(self.cave_air),
        };
        let mut sections = SectionAir::new();
        let mut y_offset = 15_i32;
        while y_offset < gen_depth - 14 {
            let origin_pos = [origin[0], origin[1] + y_offset, origin[2]];
            let Some(only_air) = sections.only_air(context, origin_pos) else {
                return Ok(false);
            };
            if only_air {
                y_offset = runtime::pollinated_caves_section_skip(y_offset);
                continue;
            }
            let mut skipped = false;
            for dx in 0..16_i32 {
                let mut dz = 0_i32;
                while dz < 16 {
                    let pos = [origin[0] + dx, origin[1] + y_offset, origin[2] + dz];
                    let Some(only_air) = sections.only_air(context, pos) else {
                        return Ok(false);
                    };
                    if only_air {
                        y_offset = runtime::pollinated_caves_section_skip(y_offset);
                        skipped = true;
                        break;
                    }
                    let noise1 =
                        runtime::pollinated_caves_noise(&noise1_gen, pos[0], pos[1], pos[2]).abs();
                    if noise1 >= runtime::POLLINATED_CAVES_NOISE_GATE {
                        dz += runtime::pollinated_caves_dz_skip(noise1);
                    } else {
                        let noise2 =
                            runtime::pollinated_caves_noise(&noise2_gen, pos[0], pos[1], pos[2]);
                        let value = runtime::pollinated_caves_cave_value(noise1, noise2, y_offset);
                        if value < runtime::POLLINATED_CAVES_CAVE_LIMIT {
                            self.carve(context, &mut sections, pos, value, noise1, &states);
                        } else {
                            dz += runtime::pollinated_caves_dz_skip(value);
                        }
                    }
                    dz += 1;
                }
                if skipped {
                    break;
                }
            }
            if skipped {
                continue;
            }
            y_offset += 1;
        }
        Ok(true)
    }
}

/// The jar's `web_wall` feature type: at the chunk middle block of one of the
/// placed feature's height-range origins, when that block is
/// `minecraft:cave_air` it grows the connected air space in the X, Y then Z
/// axis plane through air, `pile_of_pollen` and `honey_web` up to 14 blocks
/// from the middle (`setIfValidSpace`); the first plane that stays inside that
/// bound places 12 `sticky_honey_residue_feature` attempts per cell
/// (`nextInt(9) - 4` offsets) and writes `honey_web` on every cell with the
/// axis property set (`X` northsouth, `Y` updown, `Z` eastwest), all with no
/// block updates. The cells are visited in the jar's Java `HashSet<BlockPos>`
/// iteration order, so the random draws follow it; the pure rules are in
/// [`runtime`]. The jar's `StickyHoneyResidueFeature` writes
/// `sticky_honey_residue` on air with all six faces set, keeps only faces
/// whose neighbour has a full face (the full sturdy face here) and clears
/// horizontal faces that point out of the sticky block's chunk, and schedules
/// a block tick (not exposed by `FeatureContext`; the data-only block has no
/// tick behaviour).
struct BzWebWall {
    cave_air: BlockKey,
    pile: BlockKey,
    honey_web: BlockKey,
    sticky: BlockKey,
}

fn web_wall_block_face(face: runtime::WebWallFace) -> mod_api::BlockFace {
    match face {
        runtime::WebWallFace::Down => mod_api::BlockFace::Down,
        runtime::WebWallFace::Up => mod_api::BlockFace::Up,
        runtime::WebWallFace::North => mod_api::BlockFace::North,
        runtime::WebWallFace::South => mod_api::BlockFace::South,
        runtime::WebWallFace::West => mod_api::BlockFace::West,
        runtime::WebWallFace::East => mod_api::BlockFace::East,
    }
}

/// `BlockState.isFaceFull`: the block at `pos` offers a full face toward
/// `face` (`is_face_sturdy` with the full support; the carried terrain blocks
/// are full cubes and the piles, webs and residues have no collision).
fn web_wall_face_full(
    context: &mut dyn mod_api::FeatureContext,
    pos: [i32; 3],
    face: runtime::WebWallFace,
) -> bool {
    context
        .is_face_sturdy(pos, web_wall_block_face(face), mod_api::SupportType::Full)
        .unwrap_or(false)
}

/// The jar's `StickyHoneyResidueFeature.place` at `pos`, shared by
/// `web_wall`'s sticky attempts and `sticky_honey_residue_feature`: an air
/// cell (`is_air`; the jar also refuses its `AIR_LIKE` tag, whose blocks are
/// not carried) survives when at least one of its six neighbours offers a
/// full sturdy face, keeps the faces whose neighbour does, clears horizontal
/// faces that leave the sticky block's chunk, needs at least one face left,
/// and writes `sticky_block` with all six boolean properties.
fn place_sticky_honey_residue(
    context: &mut dyn mod_api::FeatureContext,
    pos: [i32; 3],
    sticky_block: BlockKey,
) -> Option<bool> {
    let state = context.block(pos)?;
    // The jar refuses `BzTags.AIR_LIKE` (windy_air, heavy_air); neither
    // block is carried, so `is_air` alone is the carried world's check.
    if !context.is_air(state) {
        return Some(false);
    }
    let mut survives = false;
    for face in runtime::WebWallFace::ALL {
        let [dx, dy, dz] = face.offset();
        let neighbor = [pos[0] + dx, pos[1] + dy, pos[2] + dz];
        if web_wall_face_full(context, neighbor, face.opposite()) {
            survives = true;
            break;
        }
    }
    if !survives {
        return Some(false);
    }
    let mut attached = [false; 6];
    for (index, face) in runtime::WebWallFace::ALL.into_iter().enumerate() {
        let [dx, dy, dz] = face.offset();
        let neighbor = [pos[0] + dx, pos[1] + dy, pos[2] + dz];
        attached[index] = web_wall_face_full(context, neighbor, face.opposite());
    }
    let chunk_x = pos[0] >> 4;
    let chunk_z = pos[2] >> 4;
    for (index, face) in runtime::WebWallFace::ALL.into_iter().enumerate() {
        if !runtime::WebWallFace::HORIZONTAL.contains(&face) {
            continue;
        }
        let [dx, dy, dz] = face.offset();
        let neighbor = [pos[0] + dx, pos[1] + dy, pos[2] + dz];
        if (neighbor[0] >> 4, neighbor[2] >> 4) != (chunk_x, chunk_z) {
            attached[index] = false;
        }
    }
    if !attached.iter().any(|&value| value) {
        return Some(false);
    }
    let mut properties: Vec<(&str, &str)> = Vec::with_capacity(6);
    for (index, face) in runtime::WebWallFace::ALL.into_iter().enumerate() {
        properties.push((
            face.property(),
            if attached[index] { "true" } else { "false" },
        ));
    }
    let sticky = context.state_with(sticky_block, &properties);
    context.set_block(
        pos,
        sticky,
        mod_api::BlockUpdateFlags::NEIGHBORS | mod_api::BlockUpdateFlags::CLIENTS,
    );
    Some(true)
}

impl BzWebWall {
    /// The jar's `setIfValidSpace`: walks the plane of `axis` from `current`
    /// through air, `pile_of_pollen` and `honey_web`, adding each new cell to
    /// `spaces` in the jar's facing order; `None` on a failed world read.
    fn set_if_valid_space(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        axis: runtime::WebWallAxis,
        center: [i32; 3],
        current: [i32; 3],
        spaces: &mut Vec<[i32; 3]>,
        seen: &mut std::collections::HashSet<[i32; 3]>,
    ) -> Option<bool> {
        for offset in runtime::web_wall_facings(axis) {
            let [dx, dy, dz] = offset;
            let next = [current[0] + dx, current[1] + dy, current[2] + dz];
            if (next[0] - center[0]).abs() > runtime::WEB_WALL_MAX_DISTANCE
                || (next[1] - center[1]).abs() > runtime::WEB_WALL_MAX_DISTANCE
                || (next[2] - center[2]).abs() > runtime::WEB_WALL_MAX_DISTANCE
            {
                return Some(false);
            }
            if seen.contains(&next) {
                continue;
            }
            let state = context.block(next)?;
            let traversable = context.is_air(state)
                || state.block() == self.pile
                || state.block() == self.honey_web;
            if traversable {
                spaces.push(next);
                seen.insert(next);
                if !self.set_if_valid_space(context, axis, center, next, spaces, seen)? {
                    return Some(false);
                }
            }
        }
        Some(true)
    }

    /// The jar's `HoneyWeb` state at `pos` with `axis`'s property set: keeps
    /// an existing honey web's other properties, else starts from the default.
    fn honey_web_state(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        pos: [i32; 3],
        axis: runtime::WebWallAxis,
    ) -> mod_api::BlockState {
        let existing = context
            .block(pos)
            .filter(|state| state.block() == self.honey_web);
        let props = if let Some(existing) = existing {
            let metadata = context.metadata();
            let mut props = [false; 3];
            for (index, name) in runtime::WEB_WALL_HONEY_PROPERTIES.iter().enumerate() {
                props[index] = existing.property(metadata, name).ok().flatten() == Some("true");
            }
            let target = match axis {
                runtime::WebWallAxis::X => 0,
                runtime::WebWallAxis::Y => 2,
                runtime::WebWallAxis::Z => 1,
            };
            props[target] = true;
            props
        } else {
            runtime::web_wall_honey_props(axis)
        };
        let mut properties: Vec<(&str, &str)> = Vec::with_capacity(3);
        for (index, name) in runtime::WEB_WALL_HONEY_PROPERTIES.iter().enumerate() {
            properties.push((*name, if props[index] { "true" } else { "false" }));
        }
        context.state_with(self.honey_web, &properties)
    }
}

impl mod_api::FeatureType for BzWebWall {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let center = [
            (origin[0] >> 4) * 16 + 8,
            origin[1],
            (origin[2] >> 4) * 16 + 8,
        ];
        let Some(state) = context.block(center) else {
            return Ok(false);
        };
        if state.block() != self.cave_air {
            return Ok(false);
        }
        for axis in runtime::WebWallAxis::ALL {
            let mut spaces = vec![center];
            let mut seen = std::collections::HashSet::from([center]);
            let result =
                self.set_if_valid_space(context, axis, center, center, &mut spaces, &mut seen);
            let Some(valid) = result else {
                return Ok(false);
            };
            if !valid {
                continue;
            }
            for pos in runtime::java_hash_set_order(&spaces) {
                for _ in 0..runtime::WEB_WALL_STICKY_ATTEMPTS {
                    let dx = context
                        .random()
                        .next_int_bound(runtime::WEB_WALL_STICKY_SPREAD)
                        - runtime::WEB_WALL_STICKY_OFFSET;
                    let dy = context
                        .random()
                        .next_int_bound(runtime::WEB_WALL_STICKY_SPREAD)
                        - runtime::WEB_WALL_STICKY_OFFSET;
                    let dz = context
                        .random()
                        .next_int_bound(runtime::WEB_WALL_STICKY_SPREAD)
                        - runtime::WEB_WALL_STICKY_OFFSET;
                    let target = [pos[0] + dx, pos[1] + dy, pos[2] + dz];
                    if place_sticky_honey_residue(context, target, self.sticky).is_none() {
                        return Ok(false);
                    }
                }
                let honey = self.honey_web_state(context, pos, axis);
                context.set_block(pos, honey, mod_api::BlockUpdateFlags::NONE);
            }
            return Ok(true);
        }
        Ok(false)
    }
}

/// The jar's `web_ceiling` feature type: at a `web_ceiling_middle` origin
/// (the air cell directly under a glistering honey crystal or filled porous
/// honeycomb ceiling block found by the placed feature's vanilla
/// `environment_scan`), when the block above is non-air and the origin is
/// exactly `minecraft:air`, draws the strip axis (`nextBoolean`: true -> X
/// northsouth, false -> Z eastwest) and its length `5 + nextInt(4)`, then
/// writes downward from the origin while cells are air: `redstone_honey_web`
/// while `i <= length / 2` and `honey_web` after, with the chosen axis
/// property set and no block updates. The redstone web's default `power` is 0;
/// the jar's entity-triggered power, neighbor propagation and particles are
/// data-only block behaviour this port does not carry (the block keeps its
/// per-power light table through `state_light`).
struct BzWebCeiling {
    air: BlockKey,
    honey_web: BlockKey,
    redstone_honey_web: BlockKey,
}

impl mod_api::FeatureType for BzWebCeiling {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let above = [origin[0], origin[1].wrapping_add(1), origin[2]];
        let Some(above_state) = context.block(above) else {
            return Ok(false);
        };
        if context.is_air(above_state) {
            return Ok(false);
        }
        let Some(origin_state) = context.block(origin) else {
            return Ok(false);
        };
        if origin_state.block() != self.air {
            return Ok(false);
        }
        let axis = runtime::web_ceiling_axis(context.random().next_boolean());
        let draw = context
            .random()
            .next_int_bound(runtime::WEB_CEILING_LENGTH_SPREAD);
        let length = runtime::web_ceiling_length(draw);
        let property = axis.property();
        let mut pos = origin;
        for index in 0..length {
            let Some(state) = context.block(pos) else {
                return Ok(false);
            };
            if !context.is_air(state) {
                break;
            }
            let block = match runtime::web_ceiling_block(index, length) {
                runtime::WebCeilingBlock::RedstoneHoneyWeb => self.redstone_honey_web,
                runtime::WebCeilingBlock::HoneyWeb => self.honey_web,
            };
            let placed = context.state_with(block, &[(property, "true")]);
            context.set_block(pos, placed, mod_api::BlockUpdateFlags::NONE);
            pos[1] = pos[1].wrapping_sub(1);
        }
        Ok(true)
    }
}

/// The jar's `web_bridge` feature type: at a placed origin (the chunk middle
/// column at a drawn y, filtered air by the placement chain), it scans west up
/// to 20 blocks for a valid surface (`the_bumblezone:web_bridge/valid_surfaces`
/// after skipping air and cave_air; any other block refuses the bridge), then
/// walks east from that anchor with the f32 slope `(nextFloat() - 0.5) * 2 * 30`
/// and per-block y offset `0.36397022 * (slope / 30)`, looking for the far
/// valid surface. A span shorter than 7 blocks refuses; otherwise it writes
/// `honey_web[eastwest=true]` in the three end arch rings at each anchor and in
/// the main span (base `3 + absDx / 10`, half-width
/// `(int)(base * min(max(pow(|half - i| / half, 0.75), 0.4f), 1.0))`), and runs
/// 25 sticky honey residue attempts with `nextInt(5) - 2` offsets on the two
/// end columns and on every non-space cell, all with no block updates. The jar
/// returns false even after writing (its writes land directly in the level);
/// Horizon's mod feature adapter commits the call's write journal only when
/// `place` answers `Ok(true)`, so this port answers `Ok(true)` once a bridge
/// is placed.
struct BzWebBridge {
    air: BlockKey,
    cave_air: BlockKey,
    pile: BlockKey,
    sticky: BlockKey,
    honey_web: BlockKey,
    /// The carried members of `the_bumblezone:web_bridge/valid_surfaces`
    /// (`honey_block`, `honeycomb_block`, `porous_honeycomb_block`,
    /// `filled_porous_honeycomb_block`, `carvable_wax`). The decoration
    /// feature's tag table is the prepared worldgen bundle's, which does not
    /// include the mod's own block tag (a tag copy inside the worldgen pack's
    /// nested `data/` tree is refused by the content overlay's tag scan), so
    /// the feature tests these block keys directly as well as the live tag.
    surfaces: [BlockKey; 5],
    valid_surfaces: Option<TagKey>,
}

impl BzWebBridge {
    /// The jar's air check in the scans: exactly `minecraft:air` or
    /// `minecraft:cave_air`.
    fn is_air_block(&self, state: mod_api::BlockState) -> bool {
        let block = state.block();
        block == self.air || block == self.cave_air
    }

    /// The jar's `validSpace`: air, pile of pollen or sticky honey residue.
    fn valid_space(
        &self,
        context: &dyn mod_api::FeatureContext,
        state: mod_api::BlockState,
    ) -> bool {
        context.is_air(state) || state.block() == self.pile || state.block() == self.sticky
    }

    /// Whether `pos` is a valid surface anchor: `Ok(None)` for air/cave_air
    /// (keep scanning), `Ok(Some(valid))` for a solid block (a member of the
    /// live tag or one of its carried members), and `Err(())` on a failed
    /// world read.
    fn surface_at(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        pos: [i32; 3],
    ) -> Result<Option<bool>, ()> {
        let Some(state) = context.block(pos) else {
            return Err(());
        };
        if self.is_air_block(state) {
            return Ok(None);
        }
        let in_tag = self
            .valid_surfaces
            .is_some_and(|tag| context.block_in_tag(pos, tag) == Some(true));
        Ok(Some(in_tag || self.surfaces.contains(&state.block())))
    }

    /// Writes `honey_web[eastwest=true]` at `pos` when it is a valid space;
    /// `None` on a failed world read.
    fn write_honey_web(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        pos: [i32; 3],
    ) -> Option<bool> {
        let state = context.block(pos)?;
        if self.valid_space(context, state) {
            let placed = context.state_with(self.honey_web, &[("eastwest", "true")]);
            context.set_block(pos, placed, mod_api::BlockUpdateFlags::NONE);
            return Some(true);
        }
        Some(false)
    }

    /// One end arch: `ring`'s half-height and the `4 - ring` horizontal step
    /// from `anchor`, three half-heights tall, writing honey web on valid
    /// spaces.
    fn place_arch(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        anchor: [i32; 3],
        base: i32,
        ring: i32,
        direction: i32,
    ) -> Option<()> {
        let half_h = runtime::web_bridge_arch_half_height(base, ring);
        let offset = runtime::web_bridge_arch_offset(ring) * direction;
        let mut cursor = [
            anchor[0].wrapping_add(offset),
            anchor[1].wrapping_sub(half_h),
            anchor[2],
        ];
        for _ in -half_h..2 * half_h {
            self.write_honey_web(context, cursor)?;
            cursor[1] = cursor[1].wrapping_add(1);
        }
        Some(())
    }
}

impl mod_api::FeatureType for BzWebBridge {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        let Some(state) = context.block(origin) else {
            return Ok(false);
        };
        if !self.is_air_block(state) {
            return Ok(false);
        }
        let slope = runtime::web_bridge_slope(context.random().next_float());
        // The west scan: up to 20 blocks, air/cave_air skipped, the first
        // other block must be a valid surface or the bridge refuses.
        let mut cursor = origin;
        let mut start = None;
        for _ in 0..runtime::WEB_BRIDGE_MAX_LENGTH {
            cursor[0] = cursor[0].wrapping_sub(1);
            match self.surface_at(context, cursor) {
                Ok(None) => continue,
                Ok(Some(true)) => {
                    start = Some(cursor);
                    break;
                }
                Ok(Some(false)) | Err(()) => return Ok(false),
            }
        }
        let Some(start) = start else {
            return Ok(false);
        };
        // The east scan from the start anchor: the jar walks `origin.x -
        // start.x + 20` steps, moving y by the accumulated slope overflow.
        let distance = origin[0]
            .wrapping_sub(start[0])
            .wrapping_add(runtime::WEB_BRIDGE_MAX_LENGTH);
        let step = runtime::web_bridge_slope_step(slope);
        let mut y_offset = 0.0_f32;
        let mut cursor = start;
        let mut end = None;
        for _ in 0..distance {
            cursor[0] = cursor[0].wrapping_add(1);
            let (next, move_y) = runtime::web_bridge_y_offset_step(y_offset, step);
            y_offset = next;
            cursor[1] = cursor[1].wrapping_add(move_y);
            match self.surface_at(context, cursor) {
                Ok(None) => continue,
                Ok(Some(true)) => {
                    end = Some(cursor);
                    break;
                }
                Ok(Some(false)) | Err(()) => return Ok(false),
            }
        }
        let Some(end) = end else {
            return Ok(false);
        };
        let abs_dx = end[0].wrapping_sub(start[0]).abs();
        let dy = end[1].wrapping_sub(start[1]);
        if abs_dx < runtime::WEB_BRIDGE_MIN_LENGTH {
            return Ok(false);
        }
        let base = runtime::web_bridge_base(abs_dx);
        for ring in 1..=runtime::WEB_BRIDGE_ARCH_RINGS {
            if self.place_arch(context, start, base, ring, -1).is_none() {
                return Ok(false);
            }
        }
        // The main span: one column per x from start to end, half-width
        // `web_bridge_width`, sticky residue attempts on the end columns and
        // non-space cells.
        let half = abs_dx / 2;
        let span_step = runtime::web_bridge_span_step(dy, abs_dx);
        let mut y_acc = 0.0_f32;
        for i in 0..=abs_dx {
            let width = runtime::web_bridge_width(base, half, i);
            y_acc += span_step;
            let mut cursor = [
                start[0].wrapping_add(i),
                runtime::web_bridge_column_y(start[1], y_acc, width),
                start[2],
            ];
            for _ in -width..2 * width {
                let Some(state) = context.block(cursor) else {
                    return Ok(false);
                };
                let was_space = self.valid_space(context, state);
                if self.write_honey_web(context, cursor).is_none() {
                    return Ok(false);
                }
                if runtime::web_bridge_sticky_attempts(i, abs_dx, was_space) {
                    for _ in 0..runtime::WEB_BRIDGE_STICKY_ATTEMPTS {
                        let dx = context
                            .random()
                            .next_int_bound(runtime::WEB_BRIDGE_STICKY_SPREAD)
                            - runtime::WEB_BRIDGE_STICKY_OFFSET;
                        let dy = context
                            .random()
                            .next_int_bound(runtime::WEB_BRIDGE_STICKY_SPREAD)
                            - runtime::WEB_BRIDGE_STICKY_OFFSET;
                        let dz = context
                            .random()
                            .next_int_bound(runtime::WEB_BRIDGE_STICKY_SPREAD)
                            - runtime::WEB_BRIDGE_STICKY_OFFSET;
                        let target = [
                            cursor[0].wrapping_add(dx),
                            cursor[1].wrapping_add(dy),
                            cursor[2].wrapping_add(dz),
                        ];
                        if place_sticky_honey_residue(context, target, self.sticky).is_none() {
                            return Ok(false);
                        }
                    }
                }
                cursor[1] = cursor[1].wrapping_add(1);
            }
        }
        for ring in (1..=runtime::WEB_BRIDGE_ARCH_RINGS).rev() {
            if self.place_arch(context, end, base, ring, 1).is_none() {
                return Ok(false);
            }
        }
        Ok(true)
    }
}

/// A malformed `fixed_offset` placement config. The game decodes the JSON
/// against [`fixed_offset_schema`] first, so this is a defensive path.
#[derive(Debug)]
struct FixedOffsetConfigError(&'static str);

impl std::fmt::Display for FixedOffsetConfigError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(self.0)
    }
}

impl std::error::Error for FixedOffsetConfigError {}

impl From<FixedOffsetConfigError> for mod_api::FeatureError {
    fn from(error: FixedOffsetConfigError) -> Self {
        Self::new(error)
    }
}

/// The config schema of the jar's `fixed_offset` placement modifier: the one
/// `offset` list of three integers (the jar's `BlockPos.CODEC` field).
fn fixed_offset_schema() -> Vec<mod_api::DatapackField> {
    use mod_api::{DatapackField, DatapackFieldKind};
    vec![DatapackField::required(
        "offset",
        DatapackFieldKind::List {
            element: Box::new(DatapackFieldKind::Int {
                min: -30_000_000,
                max: 30_000_000,
            }),
            max_len: 3,
        },
    )]
}

/// The jar's `FixedOffset` placement modifier: `getPositions` answers the
/// input position shifted by the configured `offset` BlockPos.
struct BzFixedOffsetPlacement;

impl mod_api::PlacementModifierType for BzFixedOffsetPlacement {
    fn positions(
        &self,
        context: &mut dyn mod_api::PlacementModifierContext,
        origin: [i32; 3],
    ) -> Result<Vec<[i32; 3]>, mod_api::FeatureError> {
        use mod_api::DatapackValue;
        let Some(DatapackValue::List(values)) = context.config().get("offset") else {
            return Err(FixedOffsetConfigError("offset is not a list").into());
        };
        if values.len() != 3 {
            return Err(FixedOffsetConfigError("offset does not have three entries").into());
        }
        let mut offset = [0_i32; 3];
        for (index, value) in values.iter().enumerate() {
            let DatapackValue::Int(component) = value else {
                return Err(FixedOffsetConfigError("offset entry is not an integer").into());
            };
            offset[index] = i32::try_from(*component)
                .map_err(|_| FixedOffsetConfigError("offset entry is out of range"))?;
        }
        Ok(vec![[
            origin[0].wrapping_add(offset[0]),
            origin[1].wrapping_add(offset[1]),
            origin[2].wrapping_add(offset[2]),
        ]])
    }
}

/// Whether `state` carries water: the `minecraft:water` block itself or a
/// waterlogged state. `FeatureContext` and `PlacementModifierContext` expose
/// no fluid query at this pin; the carried terrain places no fluids, and this
/// is the carried approximation of the jar's `FluidTags.WATER` tests.
fn state_is_water(
    metadata: &dyn BlockMetadata,
    state: mod_api::BlockState,
    water: BlockKey,
) -> bool {
    state.block() == water || matches!(state.property(metadata, "waterlogged"), Ok(Some("true")))
}

/// The config schema of the jar's `honey_crystals_feature`: the one boolean
/// `exposed` field of `HoneyCrystalFeatureConfig`.
fn honey_crystals_schema() -> Vec<mod_api::DatapackField> {
    use mod_api::{DatapackField, DatapackFieldKind};
    vec![DatapackField::required("exposed", DatapackFieldKind::Bool)]
}

/// The jar's `honey_crystals_feature` (`the_bumblezone:honey_crystals_feature`
/// configured with `{"exposed": false}`, and
/// `the_bumblezone:honey_crystals_exposed_feature` with `{"exposed": true}`):
/// at an admitted origin it hangs one `honey_crystal[waterlogged=…]` on the
/// first of DOWN, UP, NORTH, SOUTH, WEST, EAST whose support block offers a
/// full face and lies in the origin's chunk. A non-exposed origin must be
/// `minecraft:cave_air` and all six cells seven blocks away must not be
/// `minecraft:air`; an exposed origin also admits air. The jar's `AIR_LIKE`
/// tag (windy_air, heavy_air) is not carried, so `is_air` alone is the
/// carried air test; the water branch uses [`state_is_water`].
struct BzHoneyCrystalsFeature {
    crystal: BlockKey,
    cave_air: BlockKey,
    air: BlockKey,
    water: BlockKey,
}

impl mod_api::FeatureType for BzHoneyCrystalsFeature {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        use mod_api::DatapackValue;
        let Some(DatapackValue::Bool(exposed)) = context.config().get("exposed") else {
            return Ok(false);
        };
        let exposed = *exposed;
        let Some(state) = context.block(origin) else {
            return Ok(false);
        };
        let is_water = state_is_water(context.metadata(), state, self.water);
        let is_air = context.is_air(state);
        let is_cave_air = state.block() == self.cave_air;
        if !runtime::honey_crystal_origin_allowed(is_cave_air, exposed, is_air, is_water) {
            return Ok(false);
        }
        if !exposed {
            for face in runtime::WebWallFace::ALL {
                let [dx, dy, dz] = face.offset();
                let distance = runtime::HONEY_CRYSTAL_CHECK_DISTANCE;
                let probe = [
                    origin[0].wrapping_add(dx * distance),
                    origin[1].wrapping_add(dy * distance),
                    origin[2].wrapping_add(dz * distance),
                ];
                let Some(probe_state) = context.block(probe) else {
                    return Ok(false);
                };
                if probe_state.block() == self.air {
                    return Ok(false);
                }
            }
        }
        let waterlogged = if is_water { "true" } else { "false" };
        let chunk_x = origin[0] >> 4;
        let chunk_z = origin[2] >> 4;
        for face in runtime::WebWallFace::ALL {
            let [dx, dy, dz] = face.offset();
            let behind = [
                origin[0].wrapping_sub(dx),
                origin[1].wrapping_sub(dy),
                origin[2].wrapping_sub(dz),
            ];
            let sturdy = context
                .is_face_sturdy(
                    behind,
                    web_wall_block_face(face),
                    mod_api::SupportType::Full,
                )
                .unwrap_or(false);
            if !sturdy {
                continue;
            }
            if (behind[0] >> 4) != chunk_x || (behind[2] >> 4) != chunk_z {
                return Ok(false);
            }
            let placed = context.state_with(
                self.crystal,
                &[("facing", face.property()), ("waterlogged", waterlogged)],
            );
            context.set_block(
                origin,
                placed,
                mod_api::BlockUpdateFlags::NEIGHBORS | mod_api::BlockUpdateFlags::CLIENTS,
            );
            return Ok(true);
        }
        Ok(false)
    }
}

/// A malformed `random_3d_underground_chunk_placement` config. The game
/// decodes the JSON against [`random_3d_underground_schema`] first, so this is
/// a defensive path.
#[derive(Debug)]
struct UndergroundConfigError(&'static str);

impl std::fmt::Display for UndergroundConfigError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(self.0)
    }
}

impl std::error::Error for UndergroundConfigError {}

impl From<UndergroundConfigError> for mod_api::FeatureError {
    fn from(error: UndergroundConfigError) -> Self {
        Self::new(error)
    }
}

/// The config schema of the jar's `random_3d_underground_chunk_placement`
/// modifier: `count` is the constant integer the carried placed features use
/// (the jar's `IntProvider.codec(0, 100000)` also accepts a provider object).
fn random_3d_underground_schema() -> Vec<mod_api::DatapackField> {
    use mod_api::{DatapackField, DatapackFieldKind};
    vec![DatapackField::required(
        "count",
        DatapackFieldKind::Int {
            min: 0,
            max: i64::from(runtime::RANDOM_3D_UNDERGROUND_COUNT_MAX),
        },
    )]
}

/// The jar's `random_3d_underground_chunk_placement` repeating placement
/// modifier, the third custom `PlacementModifierType` this port registers.
/// `positions` runs the jar's `count + 1` clusters (`chunkNum <= count`), each
/// with 8 centre attempts of `nextInt(4) + 8` on x/z and `nextInt(253) + 1`
/// on y at a `minecraft:cave_air` (or water) cell, then emits 181 positions
/// (`0..=180`) from three `nextInt(16)` draws in the jar's swapped
/// `(x, z, y)` offset order. The rule's constants and offset swap are in
/// [`runtime`].
struct BzRandom3DUndergroundChunkPlacement {
    cave_air: BlockKey,
    water: BlockKey,
}

impl mod_api::PlacementModifierType for BzRandom3DUndergroundChunkPlacement {
    fn positions(
        &self,
        context: &mut dyn mod_api::PlacementModifierContext,
        origin: [i32; 3],
    ) -> Result<Vec<[i32; 3]>, mod_api::FeatureError> {
        use mod_api::DatapackValue;
        let Some(DatapackValue::Int(count)) = context.config().get("count") else {
            return Err(UndergroundConfigError("count is not an integer").into());
        };
        let count =
            i32::try_from(*count).map_err(|_| UndergroundConfigError("count is out of range"))?;
        let mut positions = Vec::new();
        for _ in 0..=count {
            let mut center_y = None;
            for _ in 0..runtime::RANDOM_3D_UNDERGROUND_CENTRE_ATTEMPTS {
                let dx = context
                    .random()
                    .next_int_bound(runtime::RANDOM_3D_UNDERGROUND_CENTRE_SPREAD)
                    + runtime::RANDOM_3D_UNDERGROUND_CENTRE_OFFSET;
                let y = context
                    .random()
                    .next_int_bound(runtime::RANDOM_3D_UNDERGROUND_Y_BOUND)
                    + runtime::RANDOM_3D_UNDERGROUND_Y_OFFSET;
                let dz = context
                    .random()
                    .next_int_bound(runtime::RANDOM_3D_UNDERGROUND_CENTRE_SPREAD)
                    + runtime::RANDOM_3D_UNDERGROUND_CENTRE_OFFSET;
                let probe = [origin[0].wrapping_add(dx), y, origin[2].wrapping_add(dz)];
                let Some(state) = context.block(probe) else {
                    return Ok(positions);
                };
                if state.block() == self.cave_air
                    || state_is_water(context.metadata(), state, self.water)
                {
                    center_y = Some(y);
                    break;
                }
            }
            let Some(center_y) = center_y else {
                continue;
            };
            for _ in 0..=runtime::RANDOM_3D_UNDERGROUND_MAX_OFFSET {
                let first = context
                    .random()
                    .next_int_bound(runtime::RANDOM_3D_UNDERGROUND_SPREAD);
                let second = context
                    .random()
                    .next_int_bound(runtime::RANDOM_3D_UNDERGROUND_SPREAD);
                let third = context
                    .random()
                    .next_int_bound(runtime::RANDOM_3D_UNDERGROUND_SPREAD);
                let offset = runtime::random_3d_underground_offset(first, second, third);
                positions.push([
                    origin[0].wrapping_add(offset[0]),
                    center_y.wrapping_add(offset[1]),
                    origin[2].wrapping_add(offset[2]),
                ]);
            }
        }
        Ok(positions)
    }
}

/// The jar's `sticky_honey_residue_feature`: the configured feature `{}`
/// placed in step 6 of the eight biomes through the port's
/// `the_bumblezone:random_3d_cluster_placement` modifier. Each origin runs the
/// shared [`place_sticky_honey_residue`] rule (the jar's
/// `StickyHoneyResidueFeature.place`).
struct BzStickyHoneyResidueFeature {
    sticky: BlockKey,
}

impl mod_api::FeatureType for BzStickyHoneyResidueFeature {
    fn place(
        &self,
        context: &mut dyn mod_api::FeatureContext,
        origin: [i32; 3],
    ) -> Result<bool, mod_api::FeatureError> {
        Ok(place_sticky_honey_residue(context, origin, self.sticky).unwrap_or(false))
    }
}

/// The config sentinel for the jar's absent `height_range` (`Optional.empty()`
/// in the `Random3DClusterPlacement` codec): the schema's default object
/// decodes the omitted field to this type name.
const RANDOM_3D_CLUSTER_HEIGHT_RANGE_ABSENT: &str = "minecraft:absent";

/// A malformed or unsupported `random_3d_cluster_placement` config. The game
/// decodes the JSON against [`random_3d_cluster_schema`] first, so this is a
/// defensive path for values the schema's broad field kinds accept.
#[derive(Debug)]
struct ClusterConfigError(&'static str);

impl std::fmt::Display for ClusterConfigError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(self.0)
    }
}

impl std::error::Error for ClusterConfigError {}

impl From<ClusterConfigError> for mod_api::FeatureError {
    fn from(error: ClusterConfigError) -> Self {
        Self::new(error)
    }
}

/// The decoded `the_bumblezone:random_3d_cluster_placement` config: the
/// constant cluster count and the optional uniform height range. The jar's
/// `allow_underwater` field is validated as a boolean; the carried placed
/// features all set it false, and `PlacementModifierContext` has no fluid
/// query for the jar's true branch.
struct ClusterConfig {
    count: i32,
    height_range: Option<(i32, i32)>,
}

/// One text field of a decoded `height_range` object.
fn object_text<'a>(fields: &'a [(String, mod_api::DatapackValue)], name: &str) -> Option<&'a str> {
    fields.iter().find_map(|(key, value)| match value {
        mod_api::DatapackValue::Text(text) if key.as_str() == name => Some(text.as_str()),
        _ => None,
    })
}

/// One integer field of a decoded `height_range` object.
fn object_int(fields: &[(String, mod_api::DatapackValue)], name: &str) -> Option<i32> {
    fields.iter().find_map(|(key, value)| match value {
        mod_api::DatapackValue::Int(value) if key.as_str() == name => Some(*value as i32),
        _ => None,
    })
}

/// Read a decoded `random_3d_cluster_placement` config.
fn cluster_config(entry: &mod_api::DatapackEntry) -> Result<ClusterConfig, ClusterConfigError> {
    use mod_api::DatapackValue;
    let Some(DatapackValue::Int(count)) = entry.get("count") else {
        return Err(ClusterConfigError("count is not an integer"));
    };
    if !matches!(entry.get("allow_underwater"), Some(DatapackValue::Bool(_))) {
        return Err(ClusterConfigError("allow_underwater is not a boolean"));
    }
    let height_range = match entry.get("height_range") {
        Some(DatapackValue::Object(fields)) => match object_text(fields, "type") {
            Some("minecraft:uniform") => {
                let Some(min) = object_int(fields, "min_inclusive") else {
                    return Err(ClusterConfigError("height_range min is missing"));
                };
                let Some(max) = object_int(fields, "max_inclusive") else {
                    return Err(ClusterConfigError("height_range max is missing"));
                };
                if max < min {
                    return Err(ClusterConfigError("height_range bounds are reversed"));
                }
                Some((min, max))
            }
            Some(RANDOM_3D_CLUSTER_HEIGHT_RANGE_ABSENT) => None,
            _ => return Err(ClusterConfigError("unsupported height_range type")),
        },
        Some(_) => return Err(ClusterConfigError("height_range is not an object")),
        None => None,
    };
    Ok(ClusterConfig {
        count: *count as i32,
        height_range,
    })
}

/// The config schema of the jar's `random_3d_cluster_placement` modifier:
/// `count` is the constant integer the carried placed features use (the jar's
/// codec allows any `IntProvider` 0..100000), `height_range` is the optional
/// uniform object 0..256 (the schema's default is the absent sentinel) and
/// `allow_underwater` the jar's boolean.
fn random_3d_cluster_schema() -> Vec<mod_api::DatapackField> {
    use mod_api::{DatapackField, DatapackFieldKind, DatapackValue};
    let height_bound = i64::from(runtime::RANDOM_3D_CLUSTER_HEIGHT_RANGE_MAX);
    let height_range = DatapackFieldKind::Object {
        fields: vec![
            DatapackField::required("type", DatapackFieldKind::Text { max_len: 64 }),
            DatapackField::required(
                "min_inclusive",
                DatapackFieldKind::Int {
                    min: 0,
                    max: height_bound,
                },
            ),
            DatapackField::required(
                "max_inclusive",
                DatapackFieldKind::Int {
                    min: 0,
                    max: height_bound,
                },
            ),
        ],
        max_len: 256,
    };
    vec![
        DatapackField::required(
            "count",
            DatapackFieldKind::Int {
                min: 0,
                max: i64::from(runtime::RANDOM_3D_CLUSTER_COUNT_MAX),
            },
        ),
        DatapackField::with_default(
            "height_range",
            height_range,
            DatapackValue::Object(vec![
                (
                    "type".to_owned(),
                    DatapackValue::Text(RANDOM_3D_CLUSTER_HEIGHT_RANGE_ABSENT.to_owned()),
                ),
                ("min_inclusive".to_owned(), DatapackValue::Int(0)),
                ("max_inclusive".to_owned(), DatapackValue::Int(0)),
            ]),
        ),
        DatapackField::required("allow_underwater", DatapackFieldKind::Bool),
    ]
}

/// The jar's `random_3d_cluster_placement` repeating placement modifier, the
/// first custom `PlacementModifierType` this port registers. `positions` runs
/// the jar's `count + 1` clusters (`chunkNum <= count`), each with 8 centre
/// attempts of `nextInt(4) + 8` on x/z and y `nextInt(253) + 1` (or the
/// uniform `height_range`) reading an air block, then emits the `0..=8` offset
/// cube around the chunk origin whose Manhattan distance is `<= 12` and whose
/// `nextFloat` draw is `<= (8 - distance / 1.5) / 8` (f32). The rule's
/// constants and chance are in [`runtime`].
struct BzRandom3DClusterPlacement;

impl mod_api::PlacementModifierType for BzRandom3DClusterPlacement {
    fn positions(
        &self,
        context: &mut dyn mod_api::PlacementModifierContext,
        origin: [i32; 3],
    ) -> Result<Vec<[i32; 3]>, mod_api::FeatureError> {
        let config = cluster_config(context.config())?;
        let mut positions = Vec::new();
        for _ in 0..=config.count {
            let mut center_y = None;
            for _ in 0..runtime::RANDOM_3D_CLUSTER_CENTRE_ATTEMPTS {
                let dx = context
                    .random()
                    .next_int_bound(runtime::RANDOM_3D_CLUSTER_CENTRE_SPREAD)
                    + runtime::RANDOM_3D_CLUSTER_CENTRE_OFFSET;
                let y = match config.height_range {
                    Some((min, max)) => min + context.random().next_int_bound(max - min + 1),
                    None => {
                        context
                            .random()
                            .next_int_bound(runtime::RANDOM_3D_CLUSTER_DEFAULT_Y_BOUND)
                            + runtime::RANDOM_3D_CLUSTER_DEFAULT_Y_OFFSET
                    }
                };
                let dz = context
                    .random()
                    .next_int_bound(runtime::RANDOM_3D_CLUSTER_CENTRE_SPREAD)
                    + runtime::RANDOM_3D_CLUSTER_CENTRE_OFFSET;
                let probe = [origin[0].wrapping_add(dx), y, origin[2].wrapping_add(dz)];
                let Some(state) = context.block(probe) else {
                    return Ok(positions);
                };
                // The jar accepts air or, when allow_underwater is true, any
                // state that is not water. `PlacementModifierContext` has no
                // fluid query; every carried config sets allow_underwater
                // false, so the air-only check is the carried rule.
                if context.is_air(state) {
                    center_y = Some(y);
                    break;
                }
            }
            let Some(center_y) = center_y else {
                continue;
            };
            for x in 0..=runtime::RANDOM_3D_CLUSTER_MAX_RADIUS {
                for z in 0..=runtime::RANDOM_3D_CLUSTER_MAX_RADIUS {
                    for y in 0..=runtime::RANDOM_3D_CLUSTER_MAX_RADIUS {
                        let manhattan = x + y + z;
                        let Some(chance) = runtime::random_3d_cluster_chance(manhattan) else {
                            continue;
                        };
                        if context.random().next_float() <= chance {
                            positions.push([
                                origin[0]
                                    .wrapping_add(x)
                                    .wrapping_add(runtime::RANDOM_3D_CLUSTER_OFFSET),
                                center_y
                                    .wrapping_add(y)
                                    .wrapping_add(runtime::RANDOM_3D_CLUSTER_OFFSET),
                                origin[2]
                                    .wrapping_add(z)
                                    .wrapping_add(runtime::RANDOM_3D_CLUSTER_OFFSET),
                            ]);
                        }
                    }
                }
            }
        }
        Ok(positions)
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

/// The three material slots of one regenerated layout, resolved once.
#[derive(Clone, Copy, Debug)]
struct LayoutMaterials {
    primary: BlockKey,
    secondary: BlockKey,
    accent: BlockKey,
}

impl LayoutMaterials {
    fn key(self, kind: runtime::BlockKind) -> BlockKey {
        match kind {
            runtime::BlockKind::Primary => self.primary,
            runtime::BlockKind::Secondary => self.secondary,
            runtime::BlockKind::Accent => self.accent,
        }
    }
}

/// The materials one piece writes with: the temple's five, or a regenerated
/// layout's three.
#[derive(Clone, Copy, Debug)]
enum PieceMaterials {
    Temple(TempleMaterials),
    Regenerated(LayoutMaterials),
}

/// The jar's structure type is a Java class (`GenericOptimizedStructure` for
/// every carried structure but `honey_cave_room`, which has its own): one
/// template at a start height. This Rust type answers the carried declarations:
/// it reads each structure JSON's own config for its start height and
/// heightmap projection, finds the start column of the chunk and lays one piece
/// of the port's regenerated layout. The templates themselves are ARR art and
/// are not carried (`notes.md` records the gap); the game's spacing, biome and
/// terrain-adaptation checks around the start stay its own.
struct BzStructureType {
    temple: TempleMaterials,
    /// One resolved material set per `runtime::LAYOUTS` entry, in its order.
    layouts: Vec<LayoutMaterials>,
}

impl BzStructureType {
    fn layout_materials(&self, id: &str) -> Option<LayoutMaterials> {
        let index = runtime::LAYOUTS.iter().position(|spec| spec.id == id)?;
        self.layouts.get(index).copied()
    }

    /// The piece's box and materials for one carried structure id.
    fn piece_box(&self, id: &str) -> Result<([i32; 3], PieceMaterials), StructureError> {
        if id == "the_bumblezone:hive_temple" {
            return Ok((runtime::TEMPLE_SIZE, PieceMaterials::Temple(self.temple)));
        }
        let materials = self
            .layout_materials(id)
            .ok_or_else(|| StructureError(format!("{id} has no registered layout")))?;
        let size = runtime::structure_template_size(id)
            .ok_or_else(|| StructureError(format!("{id} has no carried template census")))?;
        Ok((size, PieceMaterials::Regenerated(materials)))
    }
}

impl StructureType for BzStructureType {
    fn find_generation_point(&self, context: &mut dyn GenerationContext) -> Option<FoundStructure> {
        let config = context.config();
        let pool = config_text(&config, "start_pool")?;
        let id = runtime::structure_id_for_pool(&pool)?;
        let (size, materials) = self.piece_box(id).ok()?;
        let start_height = config_start_height(&config);
        let heightmap = config_heightmap(&config);
        let offset = start_height.map_or(0, |height| height.sample(context.random()));
        // The jar's structures either start at an absolute height, or project
        // the start onto a heightmap and add the offset (vanilla's
        // `project_start_to_heightmap`): only the projected case adds terrain.
        let y = if runtime::structure_project_heightmap(id).is_some() {
            let chunk = context.chunk();
            let surface = context.base_height(chunk.x * 16, chunk.z * 16, heightmap);
            surface + offset
        } else {
            offset
        };
        let chunk = context.chunk();
        let origin = [
            chunk.x * 16,
            y.clamp(context.min_y(), context.max_y() - size[1]),
            chunk.z * 16,
        ];
        let seed = context.random().next_long() as u64;
        Some(FoundStructure {
            position: origin,
            pieces: vec![Arc::new(BzStructurePiece {
                origin,
                seed,
                size,
                structure: id,
                materials,
            })],
        })
    }

    fn load_piece(
        &self,
        _metadata: &dyn BlockMetadata,
        tag: &Compound,
    ) -> Result<Arc<dyn StructurePiece>, StructureError> {
        let origin = saved_position(tag, "origin")?;
        let seed = match tag.get(&"seed".into()) {
            Some(Tag::Long(value)) => *value as u64,
            _ => return Err(StructureError("missing or invalid saved seed".into())),
        };
        let saved = saved_text(tag, "structure")?;
        let structure = runtime::structure_id(&saved)
            .ok_or_else(|| StructureError(format!("saved structure {saved} is not carried")))?;
        let (size, materials) = self.piece_box(structure)?;
        Ok(Arc::new(BzStructurePiece {
            origin,
            seed,
            size,
            structure,
            materials,
        }))
    }
}

/// One piece of a carried structure: the port's regenerated layout at `origin`,
/// rebuilt exactly from `seed`.
#[derive(Debug)]
struct BzStructurePiece {
    origin: [i32; 3],
    seed: u64,
    size: [i32; 3],
    structure: &'static str,
    materials: PieceMaterials,
}

impl StructurePiece for BzStructurePiece {
    fn bounding_box(&self) -> BoundingBox {
        BoundingBox::new(
            self.origin,
            [
                self.origin[0] + self.size[0] - 1,
                self.origin[1] + self.size[1] - 1,
                self.origin[2] + self.size[2] - 1,
            ],
        )
    }

    fn post_process(&self, context: &mut dyn PieceContext) -> Result<(), StructureError> {
        match self.materials {
            PieceMaterials::Temple(materials) => {
                for block in runtime::hive_temple(self.origin, self.seed) {
                    let state = context.state(materials.key(block.material));
                    context.set_block(block.pos, state);
                }
            }
            PieceMaterials::Regenerated(materials) => {
                let blocks = runtime::regenerated(self.structure, self.origin, self.seed)
                    .ok_or_else(|| StructureError(format!("{} has no layout", self.structure)))?;
                for block in blocks {
                    let state = context.state(materials.key(block.kind));
                    context.set_block(block.pos, state);
                }
            }
        }
        Ok(())
    }

    fn add_additional_save_data(&self, tag: &mut Compound) {
        tag.insert("origin".into(), Tag::IntArray(self.origin.to_vec()));
        tag.insert("seed".into(), Tag::Long(self.seed as i64));
        tag.insert("structure".into(), Tag::String(self.structure.into()));
    }
}

/// A structure's `start_height`, as the jar declares it: one absolute value or
/// a uniform range (vanilla's `HeightProvider`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum StartHeight {
    Absolute(i32),
    Uniform { min: i32, max: i32 },
}

impl StartHeight {
    /// `HeightProvider.sample`: the absolute value; a uniform range draws from
    /// the start's own random, both bounds inclusive.
    fn sample(self, random: &mut dyn StructureRandom) -> i32 {
        match self {
            Self::Absolute(value) => value,
            Self::Uniform { min, max } => min + random.next_int_bound(max - min + 1),
        }
    }
}

/// One JSON integer as the narrowest NBT integer tag (`json_to_tag` tries
/// byte, short, then int), so every integer variant is read.
fn integer(tag: &Tag) -> Option<i32> {
    match tag {
        Tag::Byte(value) => Some(i32::from(*value)),
        Tag::Short(value) => Some(i32::from(*value)),
        Tag::Int(value) => Some(*value),
        Tag::Long(value) => i32::try_from(*value).ok(),
        _ => None,
    }
}

/// The structure config's `start_height`, as the jar declares it: an absolute
/// value, or vanilla's uniform range of two absolute bounds.
fn config_start_height(config: &Tag) -> Option<StartHeight> {
    let height = config.get("start_height")?;
    if let Some(absolute) = height.get("absolute") {
        return integer(absolute).map(StartHeight::Absolute);
    }
    let min = integer(height.get("min_inclusive")?.get("absolute")?)?;
    let max = integer(height.get("max_inclusive")?.get("absolute")?)?;
    Some(StartHeight::Uniform { min, max })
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

/// One string field of a structure config, as the jar's JSON declared it.
fn config_text(config: &Tag, key: &str) -> Option<String> {
    match config.get(key)? {
        Tag::String(value) => value.to_string().ok(),
        _ => None,
    }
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
/// both, then the two structure types the carried declarations name. The short
/// names are namespaced by the registrar to the jar's ids.
pub fn register(r: &mut dyn Registrar) {
    r.register_biome_source("biome_source", BzBiomeSource);
    let default_block = r.block_key(runtime::TERRAIN_DEFAULT_BLOCK);
    r.register_chunk_generator("chunk_generator", BzChunkGenerator { default_block });
    r.register_dimension("the_bumblezone", settings());
    let temple = TempleMaterials {
        honey_block: r.block_key("minecraft:honey_block"),
        honeycomb_block: r.block_key("minecraft:honeycomb_block"),
        red_glass: r.block_key("minecraft:red_stained_glass"),
        orange_glass: r.block_key("minecraft:orange_stained_glass"),
        yellow_glass: r.block_key("minecraft:yellow_stained_glass"),
    };
    let layouts: Vec<LayoutMaterials> = runtime::LAYOUTS
        .iter()
        .map(|spec| LayoutMaterials {
            primary: r.block_key(spec.primary),
            secondary: r.block_key(spec.secondary),
            accent: r.block_key(spec.accent),
        })
        .collect();
    r.register_structure_type(
        runtime::STRUCTURE_TYPE_ID,
        BzStructureType {
            temple,
            layouts: layouts.clone(),
        },
    );
    // `honey_cave_room` is the one carried structure on a Java type of its own.
    r.register_structure_type(
        runtime::HONEY_CAVE_ROOM_TYPE_ID,
        BzStructureType { temple, layouts },
    );
    // The ten feature types this port implements; their configured features
    // are the bundled worldgen pack's `worldgen/feature/<id>.json` files.
    let wax = r.block_key("the_bumblezone:beehive_beeswax");
    r.register_feature_type(
        "beehive_beeswax_boundaries",
        Vec::new(),
        BzBeeswaxBoundaries { wax },
    );
    let carvable_wax = r.block_key("the_bumblezone:carvable_wax");
    let dirt_family = Identifier::parse(runtime::WAX_ROADS_DIRT_TAG)
        .ok()
        .and_then(|id| mod_api::__private::tag_key(&id));
    r.register_feature_type(
        "carvable_wax_roads",
        vec![mod_api::DatapackField::required(
            "biome",
            mod_api::DatapackFieldKind::Identifier,
        )],
        BzCarvableWaxRoads {
            wax: carvable_wax,
            dirt_family,
        },
    );
    let filled_porous = r.block_key("the_bumblezone:filled_porous_honeycomb_block");
    let glistering = r.block_key("the_bumblezone:glistering_honey_crystal");
    r.register_feature_type(
        "glistering_honey_crystal_ceiling_bands",
        vec![mod_api::DatapackField::required(
            "biome",
            mod_api::DatapackFieldKind::Identifier,
        )],
        BzGlisteringHoneyCrystalCeilingBands {
            filled_porous,
            crystal: glistering,
        },
    );
    let sugar_infused_stone = r.block_key("the_bumblezone:sugar_infused_stone");
    let sugar_infused_cobblestone = r.block_key("the_bumblezone:sugar_infused_cobblestone");
    r.register_feature_type(
        "wax_and_stone_surface_bands",
        vec![mod_api::DatapackField::required(
            "biome",
            mod_api::DatapackFieldKind::Identifier,
        )],
        BzWaxAndStoneSurfaceBands {
            carvable_wax,
            sugar_infused_stone,
            sugar_infused_cobblestone,
        },
    );
    let pile_of_pollen = r.block_key("the_bumblezone:pile_of_pollen");
    let pile_of_pollen_suspicious = r.block_key("the_bumblezone:pile_of_pollen_suspicious");
    let air = r.block_key("minecraft:air");
    r.register_feature_type(
        "layered_block_surface",
        layered_surface_schema(),
        BzLayeredBlockSurface {
            pile: pile_of_pollen,
            suspicious: pile_of_pollen_suspicious,
            air,
        },
    );
    let cave_air = r.block_key("minecraft:cave_air");
    let force_cave_tag = Identifier::parse(runtime::FORCE_CAVE_TO_NOT_CARVE_TAG)
        .ok()
        .and_then(|id| mod_api::__private::tag_key(&id));
    r.register_feature_type(
        "pollinated_caves",
        Vec::new(),
        BzPollinatedCaves {
            pile: pile_of_pollen,
            filled_porous,
            cave_air,
            force_cave_tag,
        },
    );
    let honey_web = r.block_key("the_bumblezone:honey_web");
    let redstone_honey_web = r.block_key("the_bumblezone:redstone_honey_web");
    let sticky_honey_residue = r.block_key("the_bumblezone:sticky_honey_residue");
    r.register_feature_type(
        "web_wall",
        Vec::new(),
        BzWebWall {
            cave_air,
            pile: pile_of_pollen,
            honey_web,
            sticky: sticky_honey_residue,
        },
    );
    r.register_feature_type(
        "web_ceiling",
        Vec::new(),
        BzWebCeiling {
            air,
            honey_web,
            redstone_honey_web,
        },
    );
    r.register_placement_modifier_type(
        "random_3d_cluster_placement",
        random_3d_cluster_schema(),
        BzRandom3DClusterPlacement,
    );
    r.register_placement_modifier_type(
        "fixed_offset",
        fixed_offset_schema(),
        BzFixedOffsetPlacement,
    );
    let water = r.block_key("minecraft:water");
    r.register_placement_modifier_type(
        "random_3d_underground_chunk_placement",
        random_3d_underground_schema(),
        BzRandom3DUndergroundChunkPlacement { cave_air, water },
    );
    let honey_block = r.block_key("minecraft:honey_block");
    let honeycomb_block = r.block_key("minecraft:honeycomb_block");
    let porous_honeycomb = r.block_key("the_bumblezone:porous_honeycomb_block");
    let surfaces = [
        honey_block,
        honeycomb_block,
        porous_honeycomb,
        filled_porous,
        carvable_wax,
    ];
    r.register_feature_type(
        "web_bridge",
        Vec::new(),
        BzWebBridge {
            air,
            cave_air,
            pile: pile_of_pollen,
            sticky: sticky_honey_residue,
            honey_web,
            surfaces,
            valid_surfaces: Identifier::parse(runtime::WEB_BRIDGE_VALID_SURFACES_TAG)
                .ok()
                .and_then(|id| mod_api::__private::tag_key(&id)),
        },
    );
    r.register_feature_type(
        "sticky_honey_residue_feature",
        Vec::new(),
        BzStickyHoneyResidueFeature {
            sticky: sticky_honey_residue,
        },
    );
    let honey_crystal = r.block_key("the_bumblezone:honey_crystal");
    r.register_feature_type(
        "honey_crystals_feature",
        honey_crystals_schema(),
        BzHoneyCrystalsFeature {
            crystal: honey_crystal,
            cave_air,
            air,
            water,
        },
    );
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
    event.commands.push(Command::new("the_bumblezone recipes"));
    event.commands.push(Command::new("the_bumblezone loot"));
}

/// Answer only our own `dimension`, `spawners`, `features`, `biome`,
/// `biome-decoded`, `spawners-decoded`, `biome-tag`, `structure`, `recipes` and
/// `loot` usages; let everything else through.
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
        Some("recipes") => runtime::recipes_line(),
        Some("loot") => runtime::loot_line(),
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

    fn add_pack_finders(&self, _host: HostSide<'_>, event: &mut AddPackFindersEvent<'_>) {
        // The Bumblezone's worldgen values (its material rule and the noise
        // settings that name it) travel as a bundled data pack: a generator
        // reads them from the world's data packs, and this is the API that
        // registers one. It overrides no vanilla id.
        const PACK: &str = "the_bumblezone:data/the_bumblezone/worldgen_pack";
        let Ok(location) = Identifier::parse(PACK) else {
            return;
        };
        let mut pack = PackRegistration::new(
            location,
            PackType::ServerData,
            Text::literal("The Bumblezone worldgen"),
        );
        pack.always_active = true;
        pack.hidden = true;
        let _ = event.packs.add_pack_finders(pack);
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
    fn the_generator_runs_the_biomes_decoration() {
        // The level runs the FEATURES status (the biomes' placed features)
        // only when the generator asks for it; the carried placed feature in
        // hive_pillar's step 0 is proved in game in the e2e's decoration leg.
        let stages = terrain_stages();
        assert!(stages.surface, "the surface rule stage stays on");
        assert!(
            stages.features,
            "the biomes' placed features run at the FEATURES status"
        );
        assert!(!stages.carvers, "the jar declares no carvers");
        assert!(
            !stages.structures,
            "the BZ generator has no structure stages yet"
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
                "the_bumblezone recipes",
                "the_bumblezone loot",
            ]
        );
        assert!(usages.iter().all(|usage| !usage.contains('[')));
        // The id usages take a namespaced biome id, delivered as a String and
        // parsed by `run_command`; the in-game leg asserts the game-side reply.
        assert!(usages[2].ends_with("<biome:id>"));
        assert!(usages[3].ends_with("<biome:id>"));
    }
}
