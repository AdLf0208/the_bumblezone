# The Bumblezone — port notes (v0.1.15: the jar's surface rule over the terrain)

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

**Class + tier:** `content` / `deep` (worldgen/dimension). Ledger row
`the_bumblezone,The Bumblezone,content,deep,LGPL-3.0 (code); ARR (assets),pending,P0,,`.
Source map: `ports/_shared/source-map/atm10-sources.csv` (repo
`TelepathicGrunt/Bumblezone`). Approach from `horizon/docs/modpacks.md` §"Tiers"
and §"Carry-over": carry the artefact's ids and dimension values, write the
registrar glue as typed Rust, and leave the Java terrain/feature families as
measured gaps. No renderer or new vanilla hook in this slice.

**Pin:** Horizon `c666da0ce8ba97d5542e9d321d40f9df10455e29` + horizon-mixins
`4b21053b491513f3991272cca1898e39889de06c`, `api = "0.2"`, game 26.3, launcher
0.2.114 (since 0.1.16; earlier slices were built at `0a875da` and then `7ec3f5b`
- the pin is an identity field, not a build flag). Do not repin mid-wave.

**Licence: code LGPL-3.0-only (rank 1), assets ARR (`assets-arr`).** The jar ships
`LICENSE.txt` = "GNU LESSER GENERAL PUBLIC LICENSE, Version 3, 29 June 2007"
(7,817 B) and `LICENSE_ASSETS.txt` = "All Bumblezone Assets are ARR (All Rights
Reserved)" (523 B, with the author's reason: bought/borrowed music, a texture
lent from another mod, and the textures he made himself). `META-INF/neoforge.mods.toml`
says `license="MIT"`, but the specific files win — ARCHITECTURE.md §8's 2026-11-19
ruling names this mod. So:
- **every visual is regenerated**, jar-derived asset byte count **0**, measured by
  `tools/check_provenance.py` (log `ports/_shared/evidence/the_bumblezone/provenance.log`,
  record `PROVENANCE.md`); the icon is a **monogram** drawn by `tools/gen_icon.py`,
  never the project art;
- the **LGPL-3.0-only text travels with the port** (`LICENSE`, canonical SPDX text
  from the system collection, not the jar's file), with `LICENSE-NOTICE.md`
  crediting **TelepathicGrunt** and linking <https://github.com/TelepathicGrunt/Bumblezone>;
- the code is publishable under LGPL-3.0 with its complete corresponding source
  and maintainer approval; the ARR assets are never redistributed.

**Artefact:** `ports/_shared/licence-cache/the_bumblezone-7.17.3+1.21.1-neoforge.jar`,
83,641,779 B, SHA-256 `859d87b44d3d17c63f38317ac34d124e30b6de8c3043fa61ee987ff8b1f236d6`
(re-verified at dispatch). Upstream repo read only as analysis aid; no Java code
was copied or decompiled.

## Slice 0.1.4 — the nine biomes' climate, effects and spawn costs

**Decoder gate (measured in the pin checkout):**
`crates/horizon-client-render/src/biome.rs::BiomeInfo::from_json` reads
`temperature` (default 0.5), `downfall` (default 0.5), `effects.water_color`
(default 0x3F76E4), `effects.grass_color`/`foliage_color` (sampled from the
colormaps when absent), the `attributes["minecraft:visual/{sky,fog,water_fog}_color"]`
entries and `natural["spawn_costs"]` (`parse_costs`). Verdict: **accepted**; no
`blocked(...)` for this family.

**Carry:** `tools/attribute_contract.py --write` reads the nine jar biome files
(values only) into `tools/attribute_contract.json`: temperature **1.85** and
downfall **0.5** in all nine; sky **16759808** in six, **16757248** in
crystal_canyon/floral_meadow/howling_constructs; fog **12638463**, water
**13429759**, water_fog **12351267** in all nine; foliage **7593531** / grass
**7600187** except floral_meadow (**2414649**/**2883417**); **30** `spawn_costs`
entries across eight biomes (hive_pillar 5: cave_spider 0.02/8, enderman
0.02/3, phantom 0.01/2.5, slime 0.1/1, spider 0.03/8; bumbling_beepartments
none). `tools/gen_attribute_data.py` compiles `src/attribute_data.rs`;
`tools/gen_biomes.py` emits the values into the nine authored JSONs (spawn
costs inside the `natural_mob_spawns` argument where 26.3 reads them) and
cross-checks the two independent jar readings; both `--check` gates are green.
`check_provenance.py` stays at **0** jar-derived asset bytes (21 tree
candidates).

**Not carried (recorded):** `effects.music`, `effects.particle` and
`effects.ambient_sound` - the 26.3 decoder reads none of them, and no SDK
surface registers them.

**In-game assertion (fail-capable):** `ctl chat "/the_bumblezone biome
the_bumblezone:hive_pillar"` prints `the_bumblezone:hive_pillar biome:
temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759
water_fog=12351267 foliage=7593531 grass=7600187` plus `the_bumblezone:hive_pillar
costs: 5 entries; minecraft:cave_spider budget=0.02 charge=8; ...`; an unknown
biome is refused with `biome: unknown biome`; the unmodded control answers
`Unknown or incomplete command`; `SELFTEST=1` (inverted: the decoder defaults
temperature=0.5 downfall=0.5) ends `EXIT:1`.

**Red first:** run **50370613422** (`unit-test-red-014.log`, github): fmt
`EXIT:0`, then `the_attribute_contract_matches_the_jars_biomes ... FAILED`,
`the_spawn_cost_overlay_keeps_the_jars_entries ... FAILED`,
`the_biome_readout_prints_the_jar_contract ... FAILED`,
`test result: FAILED. 16 passed; 3 failed`; the e2e job was skipped by the
`needs: ladder` gate.

**Green:** run **50373526088**, branch `test/github-actions-the_bumblezone` at
`619e2fd` (push-triggered, default `ubuntu-24.04` GitHub-hosted runner; the
earlier Sengi dispatches 50283574698/50367412491 never got a runner and were
canceled). fmt `EXIT:0`; unit **19 passed, 0 failed** `EXIT:0`; clippy
`-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds
byte-identical** (`BUILD_CMP=identical`), **46,817 B**, SHA-256
`e7ad42c64e88c3a4f9dd1b98f848df1eda060b6558cdf35f56e4d0cd3b773bba`,
`cargo horizon-mod check` `CHECK_EXIT=0`, `fits --build 7ec3f5b46c…` →
*7ec3f5b made for* `FITS_EXIT=0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod`. E2E `PASS` + `EXIT:0`; inverted
`SELFTEST` `EXIT:1` (`SELFTEST: the biome readout named the jar's climate, not
the decoder defaults`, then `FAIL: SELFTEST: the inverted claims were false;
the package answers real values (selftest, must fail)`). The control leg
answered `Unknown or incomplete command`.

Visual: headless (tools/e2e.sh launches with --headless only, no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (red 50370613422 ROUTE_DECISION backend=github kind=full override=--backend; green 50373526088 push-triggered, ubuntu-24.04): single backend, no other backend executed a job (sengi dispatches 50283574698/50367412491 stayed queued with no runner and were canceled)

## Slice 0.1.3 — the biome feature-step contract at pin 7ec3f5b

**Pin re-check (the measure that decided the slice shape):**
`ports/_shared/evidence/the_bumblezone/pin-gaps-7ec3f5b.log`. At `7ec3f5b` the
SDK `surface.json` answers **3** occurrences of `register_feature`
(`handle:Registrar::register_feature_type`, `FeaturesRegistrar::add_feature_type`,
`FeatureType::place`) and **12** of `FeatureType` (`trait:FeatureType` under
`feature::FeatureType`), but **0** of `configured_feature` and **0** of
`PlacementModifier`. The 0a875da note "0 matches for all four" is superseded: the
feature-**type** registrar now exists.

**Decoder gate (the game side, measured in the pin checkout):** a pack's
`worldgen/carver`, `worldgen/feature` (26.3's name for 26.2's `configured_feature`)
and `worldgen/placed_feature` files are read into the carvers/features/
placed_features bundles (`crates/horizon-world/src/worldgen/overrides.rs:29-36`,
`crates/horizon-client/src/mod_content.rs:2699-2705`), and `BiomeInfo::features`
keeps each step's placed-feature ids
(`crates/horizon-client-render/src/biome.rs:296`). So the JSON decoder exists;
what is missing is a registered placer behind the ids.

**Carry (values only, zero jar bytes):** `tools/feature_contract.py` reads the
jar's nine `worldgen/biome/*.json` — the `carvers` object and every `features`
step list — resolves each placed id through its `placed_feature` file to the
`configured_feature` type, and writes `tools/feature_contract.json`;
`tools/gen_feature_data.py` compiles it into `src/feature_data.rs`. Measured:
**0 carvers** in all nine biomes (the jar's `carvers` is `{}`), **172 step
entries**, **49 referenced placed ids**, **23 configured types** (21 custom
`the_bumblezone:*` + `minecraft:tree` + `minecraft:spring_feature`).

**Why no feature data is packed:** every referenced placer is missing. The 21
custom Java types place the mod's own blocks, fluids, entities or NBT templates,
and none of that content is registered. `trees_cherry` needs
`the_bumblezone:roofed_dimension_surface_placement`, a custom placement modifier
with no registrar at this pin. The three sugar-waterfalls name
`the_bumblezone:sugar_water_still`, a fluid the port does not carry. Packing the
ids would be dead data the game skips, so the steps stay empty and the readout
counts `0 carried`.

**In-game assertion (fail-capable):** `ctl chat "/the_bumblezone features
the_bumblezone:hive_pillar"` prints `the_bumblezone:hive_pillar features: 17
entries in steps 0,3,4,5,6,8; carvers 0; 17 placed ids -> 14 types (0 carried)`;
the unmodded control answers `Unknown or incomplete command`; `SELFTEST=1`
(inverted: an empty feature list) ends `EXIT:1`.

**Red first:** run **50165368751** (`unit-test-red-013.log`):
`the_feature_contract_matches_the_jars_biomes ... FAILED` and
`the_features_readout_prints_the_jar_lists ... FAILED` (`left: "… unknown
biome"`), `test result: FAILED. 14 passed; 2 failed`.

**Green:** run **50266036567** on `test/github-actions-the_bumblezone`,
`ROUTE_DECISION backend=groundbox kind=full runner_label=groundbox-2vcpu-ubuntu-2404` (a prior
green run 50263808945 at the same source without the package icon is superseded by this one).
Ladder success: fmt `EXIT:0`, **16 passed**, clippy `-D warnings` `EXIT:0`.
Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **45,787 B**,
SHA-256 `9c6cce1a613e305b9fb7cc2f2b664e2cd12c2c448c972dfcfac7f29eb8784b7b`,
`cargo horizon-mod check` `EXIT:0`, `fits --build 7ec3f5b46c…` → *7ec3f5b made
for* `EXIT:0`. E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`. The control
leg (same Nightly without the package) answered `Unknown or incomplete command`.
The mirrored package was deployed to `ports/the_bumblezone/the_bumblezone.hmod`
(README and the regenerated monogram icon are inside it: the branch carries the
tree's README at commit 6a42b16 and `icon.png` at commit 1f9a032, since
`gh-slice.sh prepare` copies neither).

Visual: headless (tools/e2e.sh launches with --headless only, no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=groundbox (ROUTE_DECISION backend=groundbox kind=full runner_label=groundbox-2vcpu-ubuntu-2404); single backend: no other backend tried

## Slice 0.1.2 — the nine biomes' mob spawner lists

**Decoder gate (measured before the carry):**
`ports/_shared/evidence/the_bumblezone/spawner-decoder-gate.log`. The game's
`crates/horizon-client-render/src/biome.rs::BiomeInfo::from_json` (lines 209-225,
pin provider 1d63e0a) reads `attributes["minecraft:gameplay/natural_mob_spawns"]`
for a data-pack biome, unwrapping the `{argument, modifier: overlay}` form and
iterating `spawns_by_category` through `parse_entries`. That parser accepts a
plain number, a `minecraft:constant`, or **`{"min_inclusive","max_inclusive"}`** —
so the jar's `minCount`/`maxCount` translate losslessly to the 26.3 range shape.
`Biomes::with_packs` applies it to mod biome files; the fixture `glass_meadow.json`
and the published `twilightforest` port use the same shape. Verdict: **accepted**;
no `blocked(...)` for this family.

**Carry:** the jar's nine `spawners` objects hold **65 entries** across eight
categories (non-empty: `creature` in all nine, `monster` in eight). Values read
by `tools/spawner_contract.py --write` into `tools/spawner_contract.json`; emitted
as typed Rust by `tools/gen_spawner_data.py` into `src/spawner_data.rs` and as
26.3 JSON by `tools/gen_biomes.py` (count = `{min_inclusive, max_inclusive}`,
weight and type verbatim). All eight categories are declared in each biome JSON.
Zero jar-derived bytes remains green (19 tree candidates, 19 package entries).

**Red first:** `evidence/the_bumblezone/unit-test-red-012.log` shows
`the_spawner_contract_matches_the_jars_biomes ... FAILED` with
`the_bumblezone:hive_pillar: expected creature weight=80, got
the_bumblezone:hive_pillar spawns: unknown biome` (the stub had no data) and
`test result: FAILED. 12 passed; 2 failed`. Green after the carry: **14 passed**
in the final `sdk-test.log`.

**A defect found and fixed in the glue:** the first game leg answered
`Unknown or incomplete command` because `run_command` matched
`CommandArgumentValue::Id` for a `<biome:id>` argument. The pin's own command docs
(`horizon-mod-vocab/src/hooks/notes.rs`, `command/types.rs`) say the free `id`
kind is delivered as the canonical **String**; `CommandArgumentValue::Id` is only
for `resource:<registry>` arguments. The handler returned `Continue`, so the
dispatcher fell through to vanilla. Fixed by matching `String`; the failing log
is kept at `evidence/e2e-guard/the_bumblezone-20261124-142615-2316713.log`.

**In-game assertion (fail-capable):** `ctl chat "/the_bumblezone spawners
the_bumblezone:hive_pillar"` prints
`the_bumblezone:hive_pillar spawns: creature weight=80 (4 entries) monster
weight=26 (5 entries)`; the unmodded control answers `Unknown or incomplete
command`, `SELFTEST=1` (expecting an empty vanilla list) fails, and an unknown
biome is refused with `spawns: unknown biome`. New legs:
`e2e-spawners{,-control,-selftest}.log`; the four 0.1.1 legs were re-run on the
final binary and stay green.

## Slice 0.1.1 — the nine biomes and the `BzBiomeSource` layer stack

**Artefact count corrected by measurement.** The 0.1.0 gap line and the 0.1.1
brief said *ten* biome JSON files and *nine* layer families. The jar actually
ships **nine** `data/the_bumblezone/worldgen/biome/*.json` files
(`bumbling_beepartments`, `crystal_canyon`, `floral_meadow`, `hive_pillar`,
`hive_wall`, `howling_constructs`, `pollinated_fields`, `pollinated_pillar`,
`sugar_water_floor`) and **seven** `BzBiome*Layer` classes (base, pillar, scale,
blob, pollinated-pillar, pollinated-fields, merge). The artefact wins over the
inherited note (AGENTS.md "a gap line is not evidence"); both counts are
recorded by `tools/biome_contract.py --check` against the jar.

**Codec gate (measured, not assumed):** `evidence/the_bumblezone/biome-codec-gate.log`.
The SDK surface has no `register_biome` / `BiomeDefinition` decoder — only
`BiomeSource::possible_biomes`/`noise_biome`, biome *modifiers* and biome
*regions* (which require the biomes to already exist). `declare_datapack_registry`
refuses a vanilla registry key. The game's 26.3 biome decoder is
`horizon-client-render/src/biome.rs::BiomeInfo::from_json`, applied to data-pack
files by `Biomes::with_packs`; it is lenient (defaults for absent fields) and
adds new ids. The mod content loader reads `data/<ns>/worldgen/biome/*.json`.
So the codec **accepts** a mod biome definition: the nine are carried as
authored 26.3-shape JSON (`tools/biome_contract.json` values → `tools/gen_biomes.py`),
with zero jar-derived bytes. One shape trap was found by the gate and fixed: a
biome's `carvers` must be a **list** (`[]`); an empty object is decoded as one
carver missing its `type` and the world refuses to open. The generator emits
`[]`, and the full failed log is named in `VALIDATION.md`. The worldgen generator
still logs that new biomes are "left out" of terrain generation at this pin; the
fail-capable proof is the source's own readout, not shaped terrain.

**Carry:** `src/runtime.rs` declares the nine ids in the `the_bumblezone.json`
tag's registry order and composes the seven layer families as a pure,
deterministic `biome_index(quart, seed)` using the jar's biome tags. Mob
spawners, carvers and configured features are intentionally empty: the
configured-feature registrar is absent at this pin. Every art asset remains
regenerated (`check_provenance.py` reports **0** jar-derived bytes across 5,509
jar hashes and now 18 tree candidates).

**Red first:** `evidence/the_bumblezone/unit-test-red-011.log` ends with
`the_source_answers_the_jars_biomes ... FAILED`, `left: ["minecraft:plains",
"minecraft:forest", "minecraft:taiga", "minecraft:desert"]`, right: the nine
mod ids; `test result: FAILED. 9 passed; 1 failed`. Green is 12/12 in
`sdk-test.log`.

## Jar inventory (measured with `unzip -l` / `unzip -Z1`, before any family was chosen)

6,878 entries, 96,189,149 uncompressed bytes. Top-level census: `data/` 3,294,
`assets/` 1,959, `com/` 1,079 (Java classes), `resourcepacks/` 350, `datapacks/`
180, `META-INF/` 12.

| `data/the_bumblezone/` family | Files | Verdict |
|---|---:|---|
| `structure/` | 906 | 11 of the jar's 33 structure declarations carried (0.1.8-0.1.9); the `.nbt` templates and processor lists stay uncarried (ARR art / Java processors) |
| `worldgen/` (biome 10, noise_settings 1, others) | 624 | biomes/noise settings not carried; 10 biome ids are the artefact's |
| `tags/` | 548 | not ported in slice 1 |
| `bz_bee_queen_trades/` | 343 | custom data, not ported |
| `recipe/`, `recipes/` | 197 + 5 | not ported |
| `loot_table/` | 173 | not ported |
| `advancement/` | 162 | not ported |
| `bz_pollen_puff_entity_flowers/`, `bz_crystalline_flower_data/`, `bz_potion_candle_data/`, `neruina/`, `database/`, `loot_modifiers/` | 68 + 13 + 6 + 3 + 3 + 3 | custom data, not ported |
| `jukebox_song/`, `banner_pattern/`, `damage_type/`, `enchantment/` | 15 + 9 + 8 + 5 | not ported |
| **`dimension/`** | **2** | **the id this slice registers** (`the_bumblezone.json`) |
| **`dimension_type/`** | **2** | **the values this slice registers** (`the_bumblezone.json`) |

`assets/the_bumblezone/`: 884 textures, 864 models, 100 blockstates, 36 sounds,
14 langs, 13 particles, 5 shaders, 2 logos. **None carried** (ARR). Extra
`resourcepacks/{shader_emissive,anti_tropophobia}` and eight `datapacks/*_compat`
folders are not packed.

### The carried contract (ids and values, read from the artefact)

`data/the_bumblezone/dimension/the_bumblezone.json`:
`type = the_bumblezone:the_bumblezone`,
`generator.type = the_bumblezone:chunk_generator`,
`generator.settings = the_bumblezone:bz_noise_settings`,
`biome_source.type = the_bumblezone:biome_source`,
`main_biomes = #the_bumblezone:the_bumblezone`,
`blob_biomes = #the_bumblezone:blob_biomes`,
`rare_blob_biomes = #the_bumblezone:rare_blob_biomes`.

The two generator/biome-source ids are confirmed in the constant pool of
`com/telepathicgrunt/the_bumblezone/modinit/BzDimension.class` (tokens
`chunk_generator`, `biome_source`, `the_bumblezone`, `BZ_CHUNK_GENERATOR`,
`BZ_BIOME_SOURCE`) — read as strings only, no decompilation.

`data/the_bumblezone/dimension_type/the_bumblezone.json`, verbatim values:
`min_y 0`, `height 256`, `logical_height 256`, `ambient_light 0.15`,
`has_skylight false`, `has_ceiling true`,
`infiniburn #minecraft:infiniburn_overworld`, `coordinate_scale 4.0`,
`monster_spawn_block_light_limit 12`, `monster_spawn_light_level 11`,
`has_raids false`, `respawn_anchor_works false`, `bed_works true`,
`fixed_time 6000`, `piglin_safe true`, `ultrawarm false`, `natural true`,
`effects the_bumblezone:dimension_special_effects`.

These are transcribed as **values** into `src/runtime.rs` and recorded in
`tools/dimension_contract.json`; `tools/carry.py --check` compares the snapshot,
the embedded Rust contract and the jar. No JSON byte is copied. The SDK has no
field for the fixed time value, `natural`, or the client `effects` id: the port
uses `has_fixed_time = true` + `day_cycle = "none"` and records the 6000 here.

## Gaps / blocked symbols (measured, not guessed)

Evidence for both rows: `ports/_shared/evidence/the_bumblezone/pin-gaps.log`.

- **`blocked(feature-type-not-implemented)`** (re-measured at `7ec3f5b`,
  `pin-gaps-7ec3f5b.log`): the feature-**type** registrar now exists
  (`Registrar::register_feature_type`, `FeaturesRegistrar`, `FeatureType`), so
  the family is no longer API-blocked; `configured_feature` and
  `PlacementModifier` still have **0** matches. The 21 custom types the biomes
  reference need their Rust placer and the mod's own blocks/fluids/entities/NBT;
  `trees_cherry` needs `roofed_dimension_surface_placement` (no placement-modifier
  registrar); the sugar-waterfalls need the `sugar_water_still` fluid. No
  stand-in data is packed. **At c666da0 (0.1.17) one custom type is carried**:
  `beehive_beeswax_boundaries` is registered and its placed id sits in
  hive_pillar's step 0 (the readout counts 1 carried there). **At ee172b7
  (0.1.20) the second custom type is carried**: `carvable_wax_roads` (the jar's
  configured feature biome `the_bumblezone:floral_meadow`, placed in
  floral_meadow step 0 with an empty placement list) is registered and runs in
  worldgen. **At ee172b7 (0.1.21) the third custom type is carried**:
  `glistering_honey_crystal_ceiling_bands` (the jar's configured feature biome
  `the_bumblezone:bumbling_beepartments`, placed in bumbling_beepartments step 0
  with an empty placement list) is registered and runs in worldgen, and it
  registers the data-only `the_bumblezone:glistering_honey_crystal` block. **At
  0632bb9 (0.1.22) the fourth custom type is carried**:
  `wax_and_stone_surface_bands` (the jar's configured feature biome
  `the_bumblezone:howling_constructs`, placed in howling_constructs step 0 with
  an empty placement list) is registered and runs in worldgen, and it registers
  the data-only `the_bumblezone:sugar_infused_stone` and
  `the_bumblezone:sugar_infused_cobblestone` blocks. **At 0632bb9 (0.1.23) the
  fifth custom type is carried**: `layered_block_surface` (the jar's configured
  features `pollinated_surface_thin` in pollinated_fields step 4, height 1, and
  `pollinated_surface_thick` in pollinated_pillar step 4, height 3, both with
  empty placement lists) is registered and runs in worldgen, and it registers
  the data-only `the_bumblezone:pile_of_pollen` (layers 1..8) and
  `the_bumblezone:pile_of_pollen_suspicious` (dusted 0..3) blocks. **At
  0632bb9 (0.1.24) the sixth custom type is carried**: `pollinated_caves` (the
  jar's configured feature `{}`, placed in pollinated_fields step 0 and
  pollinated_pillar step 0 with empty placement lists) is registered and runs
  in worldgen, and it carries the jar's `force_cave_to_not_carve` block tag as
  our own authored tag file. **At 0632bb9 (0.1.25) the seventh custom type is
  carried**: `web_wall` (the jar's configured feature `{}`, placed in step 5 of
  all nine biomes with the vanilla count 5 / height_range / biome placement
  chain) is registered and runs in worldgen, and it registers the data-only
  `the_bumblezone:honey_web` (northsouth/eastwest/updown) and
  `the_bumblezone:sticky_honey_residue` (six face booleans) blocks. **At
  0632bb9 (0.1.26) the eighth custom type is carried**:
  `sticky_honey_residue_feature` (configured feature `{}`, placed in step 6 of
  eight biomes through the jar's `the_bumblezone:random_3d_cluster_placement`
  repeating modifier, the first custom `PlacementModifierType` the port
  registers through `register_placement_modifier_type`). **At 0632bb9 (0.1.27)
  the ninth custom type is carried**: `web_ceiling` (configured feature `{}`,
  placed in bumbling_beepartments step 5 as `web_ceiling_middle` with the
  jar's vanilla count 90 / in_square / height_range 100..136 /
  environment_scan chain), and it registers the data-only
  `the_bumblezone:redstone_honey_web` block. **At 0632bb9 (0.1.28) the tenth
  custom type is carried**: `web_bridge` (configured feature `{}`, placed in
  crystal_canyon, hive_pillar, hive_wall and sugar_water_floor step 5 as
  `web_bridge_lower`/`web_bridge_upper` through the second custom
  `PlacementModifierType` `the_bumblezone:fixed_offset` plus the jar's
  weighted_list count, trapezoid height_range and matching_blocks air chain),
  and it carries the block tag `the_bumblezone:web_bridge/valid_surfaces` (11
  values: 7 carried block ids + `#c:storage_blocks/honeycomb` + 3 optional
  block ids). **At 0632bb9 (0.1.29) the eleventh custom type is carried**:
  `honey_crystals_feature` (configured features `{"exposed": false}` and
  `{"exposed": true}`, placed in step 6 of crystal_canyon, hive_pillar,
  hive_wall, howling_constructs, pollinated_fields, pollinated_pillar and
  sugar_water_floor as `honey_crystals_super_common`/`_common`/`_uncommon`/
  `_rare` through the third custom `PlacementModifierType`
  `the_bumblezone:random_3d_underground_chunk_placement` + biome and the
  vanilla count 25/count 200/in_square/height_range chain), and it registers
  the data-only `the_bumblezone:honey_crystal` block. The jar's contract
  carries 23 custom configured types, so 11 are
  carried and **12 remain uncarried**: the NBT types (`nbt_feature`,
  `honeycomb_holes`, `bee_dungeon`, `spider_infested_bee_dungeon`,
  `tree_dungeon`), the sugar-water fluid types (`cave_sugar_waterfall`,
  `honeycomb_caves`), the unported block types
  (`giant_honey_crystal_feature` still needs its
  placer/placement even though its `glistering_honey_crystal` block is now
  registered; `floral_fill_with_rootmin`
  needs the rootmin entity), the entity types (`hanging_garden_mob`,
  `item_frame_with_random_item`) and `two_tone_spike_feature` (its honey/wax
  tip blocks are carried, but its placed features use the uncarried
  `two_tone_spikes/*` tags and the `roofed_dimension_*_placement` /
  `structure_disallow_by_tag` placement modifiers; the latter needs structure
  starts, which `PlacementModifierContext` does not expose). The rare
  `pile_of_pollen_suspicious` block's `BrushableBlockEntity` loot table
  (`the_bumblezone:archaeology/pollinated_field_suspicious`) is
  **`blocked(brushable-block-entity)`** (a data-only block has no block entity
  or brushing behavior); the block state itself is carried and written.
- **`blocked(level_reset:R11)`** — `surface.json` has **0** matches for
  `levels_reset` and `reset_vanilla`; the additive nightly that adds them is not
  our pin, and `var/autopilot/PLAN.md:199-200` records that registry rule R11
  refuses the required `[native] level_reset` manifest key. So no vanilla level
  or terrain override is packed: carrying one would rewrite a saved world's
  terrain on reload. **Superseded 2026-12-23** (see the level-reset re-check
  section at the end): at c666da0 both symbols exist and the key is accepted;
  the family stays unported because the artefact has no reset use, not because
  of R11.
- **Deep-slice gaps (not faked):** the Java `BzChunkGenerator` terrain layers are
  ported one family at a time: 0.1.11-0.1.14 carry `final_density` - the y-only gradients
  (both solid runs: the floor slab through y 41 and the ceiling slab y 231..255), since
  0.1.13 the two octave noises `the_bumblezone:floor`/`:ceiling` that move both run
  boundaries per column, and since 0.1.14 the Java `biome_function` (the 5x5 weighted
  biome-depth average / 60) - proved in game, so the generator shapes the column instead of
  leaving the chunk as air (the level has opened and accepted blocks since 0.1.0); since
  0.1.15 the jar's `surface_rule` (the material rule over the terrain) is carried as the
  26.3 material rule `bz_surface_rule` and applied by the level's vanilla surface stage,
  proved in game. Slice 0.1.1 **does** carry the nine biomes and
  composes the seven layer families, so the source no longer answers four vanilla
  stand-ins. Slice 0.1.2 **does** carry the biome files' mob spawner lists (65
  entries) as authored 26.3 values, proved in game; not carried: the carvers and
  the configured features they reference (`configured-feature-not-registered`),
  and the client `effects` id (no `DimensionSettings` field). The floor is shaped
  now, and since 0.1.14 the carried biome selection also shapes the terrain: the
  `biome_function` density term reads the same `biome_index` the registered source
  answers, so a column's surrounding biomes move its run boundaries (proved in game).
- **`blocked(no-structure-locator-for-mod-terrain)`** (0.1.8): `/place structure` in the BZ level
  answers `command.failed`. The command asks the level's structure locator, and a mod terrain with
  no vanilla stages (`ModLevel::Terrain`) sets none. The carried structure places in any level with a
  vanilla pipeline (proved in the Overworld); a structure-generating BZ generator belongs to the
  terrain slice.
- **`blocked(unported-item)` recipes (0.1.30):** of the jar's 181
  `data/the_bumblezone/recipe/**` files, 10 name only carried block items (the
  13 block declarations under `data/the_bumblezone/horizon/block/`) or vanilla
  items and are carried; the other **171** name at least one unported item or
  tag (e.g. `honey_crystal_shards`, `pollen_puff`, `sugar_water_bucket`,
  `royal_jelly_bottle`, the `carvable_wax_*` carved items, `luminescent_wax_*`,
  `string_curtain_*`, `super_candle_*`, `ancient_wax_*`) and are recorded
  `blocked(unported-item)` with their missing ids in
  `tools/recipe_contract.json`; none is faked. The jar's custom recipe
  serializers (`the_bumblezone:container_shapeless_recipe_bz`,
  `nbt_keeping_shapeless_recipe`, `potion_candle_recipe`) are not registered by
  the port; the three carried `the_bumblezone:itemstack_smelting_recipe`
  recipes are a vanilla `SmeltingRecipe` subclass with an `ItemStack` result
  and translate faithfully to `minecraft:smelting` with the same result count
  (26.4.1 reads `ItemStackTemplate` `count` 1..=99). Upstream inconsistency
  recorded (not fixed because the recipe is blocked on the unported
  `honey_crystal_shield`): `sticky_honey_residue/from_smelting_honey_crystal_shield.json`
  writes `"Count": 5` where the item-stack codec reads `"count"`.
- **`blocked(unported-item)` loot tables (0.1.31):** of the jar's 13 carried
  block declarations, 12 have a `loot_table/blocks/<block>.json` file; 8 name
  only carried block items or vanilla items and are carried in the 26.4
  loot-table shape; the other **4** name unported items and are recorded
  `blocked(unported-item)` with their missing ids in
  `tools/loot_contract.json` — `carvable_wax` (`carvable_wax_bricks`,
  `carvable_wax_chains`, `carvable_wax_chiseled`, `carvable_wax_diamond`,
  `carvable_wax_flower`, `carvable_wax_grate`, `carvable_wax_music`,
  `carvable_wax_wavy`), `glistering_honey_crystal` and `honey_crystal`
  (`honey_crystal_shards`), `pile_of_pollen` (`pollen_puff`).
  `pile_of_pollen_suspicious` has no jar loot table and stays
  `blocked(brushable-block-entity)`. The jar's **157** loot-table `.json` files
  (82 block tables: 12 for the carried blocks + 70 for unported blocks; 75
  other families: 45 structures, 12 archaeology, 9 gameplay, 7 entities, 1
  advancements, 1 fluids) leave the other families for later slices.
- **Not in scope of the artefact's first slice:** 906 structures, 548 tags, 157
  loot-table files, 162 advancements, songs, patterns and custom data
  families are recorded in the inventory above for later slices (10 of the 181
  recipes were carried in 0.1.30; the carried blocks' 8 loot tables and the 3
  mineable tool tags in 0.1.31).

## Coverage table

| Family in the jar | State | Evidence / reason |
|---|---|---|
| `the_bumblezone:the_bumblezone` dimension | registered | `src/lib.rs::register` → `Registrar::register_dimension("the_bumblezone", settings())`; in-game readout + `execute in` |
| `the_bumblezone:chunk_generator` id | registered + final_density with both noises and the biome function tested (0.1.11-0.1.14); the surface rule applied by the vanilla surface stage (0.1.15); the FEATURES status runs the biomes' placed features (0.1.18) | `register_chunk_generator("chunk_generator", …)`; `build_terrain` writes both solid runs of every column from `runtime::final_density`/`ColumnTerrain` (the y-only gradients, the `the_bumblezone:floor` and `:ceiling` NormalNoise octaves seeded from the level seed, and the Java `biome_function` term from `runtime::biome_function`); since 0.1.15 `vanilla_stages` asks for `surface` and the level runs the jar's material rule (`data/the_bumblezone/worldgen_pack` `bz_surface_rule`) over those runs; since 0.1.18 it also asks for `features`, so the decoration status executes the biome step lists (proved by the force-loaded hive_pillar chunk's wax floor before any `/place`, run 51451641321) |
| the noise settings + six `density_function` files (`final_density`, `floor_final`, `ceiling_final`, `coast`, `floor`, `ceiling`) | carried (values) + tested (0.1.11-0.1.14) | `tools/terrain_contract.py` -> `tools/terrain_contract.json` + the `src/runtime.rs` constants (gradients, clamp, both `NoiseSpec`s, the `biome_function` depth table); the in-game floor column `[0,40..43,0]` (two honeycomb, topmost 41) is the 0.1.11 assertion (run 50937219159), the ceiling column `[0,229..232,0]`, the top `[0,254..255,0]` and the client reads at 250/230 the 0.1.12 one (run 50963093899), the per-column boundaries - floor top 46 at `[0,34..48,0]`, 41 at `[14,34..48,0]`, ceiling bottom 213 at `[0,212..215,0]` - are the 0.1.13 assertion (run 50978710911), and the biome-term columns - solid `[0,30..60,0]`, cave band 102..119 at `[14,* ,0]`, moved floor 33 at `[52,*,40]`, kept floor 41 at `[28,*,-13]` - are the 0.1.14 one (run 50989979695) |
| the jar's `surface_rule` (7 condition types, 13 block results, 8 material states) | carried + tested (0.1.15) | `tools/surface_contract.py` -> `tools/surface_contract.json`; authored 26.3 material rule and noise settings under `data/the_bumblezone/worldgen_pack` (values only, zero jar bytes), applied by the level's vanilla surface stage through `VanillaStages.surface`; in game `[28,41,-13]` top reads `filled_porous_honeycomb_block`, ten below stays `honeycomb_block`, `[64,45,76]` top reads `carvable_wax`; run 51011950759 |
| the four surface materials (`porous_honeycomb_block`, `filled_porous_honeycomb_block`, `beehive_beeswax`, `carvable_wax`) | registered + tested (0.1.15) | `data/the_bumblezone/horizon/block/*.json` on the `minecraft:honeycomb_block` template; `carvable_wax` declares the jar blockstate's `carving` (9) and `facing` (6) values; placed and read back in game (incl. `carving=wavy`) |
| `the_bumblezone:glistering_honey_crystal` block | registered + tested (0.1.21) | `data/the_bumblezone/horizon/block/glistering_honey_crystal.json` on the `minecraft:honeycomb_block` template: `facing` enum (6 values, default `up`), hardness 0.4, explosion_resistance 0.4, light 11, map_color 40 (terracotta yellow), instrument `PLING`, `occludes: false`, `redstone_conductor: false`, `requires_tool: false`; placed via `setblock 8 62 8 the_bumblezone:glistering_honey_crystal[facing=down]` and read back in game (`BZ_PLACED_GLISTER`, run 52014233720), and written by the feature with `facing=down` in the ceiling band; the jar's custom honey-crystal sound events are not carried, so the template honeycomb sounds stand in (recorded deviation) |
| `the_bumblezone:sugar_infused_stone` / `the_bumblezone:sugar_infused_cobblestone` blocks | registered + tested (0.1.22) | `data/the_bumblezone/horizon/block/sugar_infused_stone.json` / `sugar_infused_cobblestone.json` on the `minecraft:stone` / `minecraft:cobblestone` templates: hardness 1.5 / 2.0, explosion_resistance 6.0, map_color 11 (MapColor.STONE), instrument BASEDRUM, requires_tool true; placed via `setblock 8 63 8` / `setblock 8 64 8` and read back in game (`BZ_PLACED_SUGAR_STONE` / `BZ_PLACED_SUGAR_COBBLE`, run 53166719006), and written by the feature (`sugar_infused_stone` at `(-1024,38,-320)`, `sugar_infused_cobblestone` at `(-1010,32,-320)`); recorded deviation: the jar's `neighborChanged`/`onPlace` `sugarifyNeighboringWater` (converting a neighboring convertible water source to sugar water) is not carried because a data-only block has no neighbor/place hook and the sugar-water fluid is not carried |
| `the_bumblezone:honey_web` / `the_bumblezone:sticky_honey_residue` blocks | registered + tested (0.1.25) | `data/the_bumblezone/horizon/block/honey_web.json` / `sticky_honey_residue.json` on the `minecraft:honeycomb_block` template: hardness 4.0/6.0, explosion_resistance 4.0/0.0, map_color 37 (MapColor.TERRACOTTA_ORANGE), sounds `minecraft:stone`, instrument HARP, occludes false, redstone_conductor false, requires_tool true/false, replaceable false/true; `honey_web` declares `northsouth`/`eastwest`/`updown` boolean state properties (all default false) with the jar's three bar shapes (7..9/16 planes) and empty collision; `sticky_honey_residue` declares `up`/`down`/`north`/`south`/`west`/`east` booleans (default false) with the jar's six 1/16 face plates and empty collision; written by the feature and read back in game (`BZ_WEB_WALL`/`BZ_WEB_WALL_LOW` `honey_web[northsouth=true]` at `(-1000,223,104)` and `(-1000,221,104)`, `BZ_WEB_WALL_AXIS` northsouth=true,eastwest=false,updown=false, `BZ_WEB_WALL_STICKY`/`BZ_WEB_WALL_STICKY_UP` `sticky_honey_residue[up=true,down=false]` at `(-1004,226,100)`, `BZ_WEB_WALL_DIFF` untouched solid `(-1000,224,104)`, run 53212962477); recorded deviations: `pushReaction DESTROY` is not expressible (Horizon's data-only `push_reaction` enum has no Destroy variant, the template reaction is inherited), the jar's `entityInside` slow effects and `StickyHoneyResidueFeature`'s `scheduleTick` are not carried (a data-only block has no entity/tick hook and `FeatureContext` exposes no schedule-tick method), and `StickyHoneyResidue`'s `getAnalogOutputSignal`/washing interaction is not carried |
| `the_bumblezone:redstone_honey_web` block | registered + tested (0.1.27) | `data/the_bumblezone/horizon/block/redstone_honey_web.json` on the `minecraft:honeycomb_block` template: hardness 4.0, explosion_resistance 4.0, map_color 50 (MapColor.TERRACOTTA_RED), sounds `minecraft:stone`, instrument HARP, occludes inherited (the 7.17.3 jar's `RedstoneHoneyWeb` does not call `noOcclusion`, unlike `HoneyWeb`), `redstone_conductor: false`, `requires_tool: true`; state properties `northsouth`/`eastwest`/`updown` booleans plus `power` enum 0..15 (default `0`), `state_light` `(power + 9) / 10` (power 0 -> 0, 1..10 -> 1, 11..15 -> 2), the jar's three 7..9/16 bar shapes and empty collision; written by `web_ceiling` with the chosen axis property true and `power=0` and read back in game (`BZ_WEB_CEILING`/`BZ_WEB_CEILING_POWER` `redstone_honey_web[eastwest=true,power=0,northsouth=false,updown=false]` at `(-255,116,-231)`, `BZ_WEB_CEILING_X` `redstone_honey_web[northsouth=true]` at `(-255,116,-232)`, `BZ_WEB_CEILING_KEPT` `redstone_honey_web[northsouth=true]` at `(-256,115,-231)`, negative probes empty, run 53231453810); recorded deviations: `pushReaction DESTROY` is not expressible (Horizon's data-only `push_reaction` enum has no Destroy variant, the template reaction is inherited), and the jar's `entityInside`/`tick`/`neighborChanged`/`getSignal`/`animateTick` power propagation and criterion are not carried (a data-only block has no entity/tick/redstone hook; the block keeps its `state_light` table) |
| `the_bumblezone:honey_crystal` block | registered + tested (0.1.29) | `data/the_bumblezone/horizon/block/honey_crystal.json` on the `minecraft:honeycomb_block` template: `facing` enum (down/east/north/south/up/west, default `up`), `waterlogged` boolean (default false), hardness 0.3, explosion_resistance 0.3, light 1, map_color 40 (terracotta yellow), instrument `HAT`, `occludes: false`, `redstone_conductor: false`, `requires_tool: false`, `push_reaction: POPPED` (the jar's `PushReaction.DESTROY`), the jar's six facing AABB shapes (one box per facing) and the block's own item (the jar's `asItem` returns the uncarried `honey_crystal_shards`; recorded deviation); written by `BzHoneyCrystalsFeature` as `honey_crystal[facing=...,waterlogged=false]` with `NEIGHBORS | CLIENTS`, read back in game at (-1004,43,109) `[facing=down,waterlogged=false]` (run 53267394597) |
| `the_bumblezone:pile_of_pollen` / `the_bumblezone:pile_of_pollen_suspicious` blocks | registered + tested (0.1.23) | `data/the_bumblezone/horizon/block/pile_of_pollen.json` / `pile_of_pollen_suspicious.json` on the `minecraft:honeycomb_block` template: hardness 0.1, explosion_resistance 0.1, map_color 18 (MapColor.COLOR_YELLOW), sounds `minecraft:snow_block` (SoundType.SNOW), occludes false, replaceable true/false, redstone_conductor false, requires_tool false, instrument HARP; `pile_of_pollen` declares `layers` enum 1..8 (default 1) with per-layer outline shapes (2/16 per layer) and empty collision shapes; `pile_of_pollen_suspicious` declares `dusted` enum 0..3 (default 0) and empty collision shapes; written by the feature and read back in game (`BZ_POLLEN_SURFACE` layers=8 at `(-42,59,17)`, `BZ_POLLEN_LAYER5` at `(-48,56,16)`, `BZ_POLLEN_LAYER3` at `(-48,65,25)`, `BZ_POLLEN_LAYER7` at `(-45,55,16)`, `BZ_POLLEN_RARE` `pile_of_pollen_suspicious[dusted=0]` at `(-40,61,18)`, run 53177689932); recorded deviations: `pushReaction DESTROY` is not expressible (Horizon's data-only `push_reaction` enum has no Destroy variant, the template reaction is inherited), `isSuffocating=false`/`isViewBlocking=true` and the `FallingBlock`/entity-slow/particle/canSurvive/canBeReplaced behaviors are not carried, and `pile_of_pollen_suspicious` has no `BrushableBlockEntity`/loot table (`blocked(brushable-block-entity)`) |
| `the_bumblezone:biome_source` id | registered | `register_biome_source("biome_source", …)`; answers the nine carried biomes (`runtime::BIOMES`) through the seven-layer stack |
| nine `worldgen/biome` definitions | carried (authored) | `tools/biome_contract.json` → `tools/gen_biomes.py`; 9 files, 6,705 B, zero jar-derived bytes; `gen_biomes.py --check` |
| seven `BzBiomeSource` layer families | carried (pure logic) | `runtime::LAYER_FAMILIES` + `biome_index`; coverage test reaches all nine ids; probed cell readout in game |
| nine biome files' mob spawner lists (65 entries) | carried + tested (0.1.2) | `tools/spawner_contract.py` → `tools/gen_spawner_data.py` + `tools/gen_biomes.py` (26.3 range counts); `/the_bumblezone spawners` readout; `e2e-spawners{,-control,-selftest}.log` |
| nine biome files' feature steps + carvers (172 entries) | carried + tested (0.1.3) | `tools/feature_contract.py` → `tools/gen_feature_data.py`; `/the_bumblezone features <biome:id>`; `e2e-013-default.log`; 0 carvers |
| nine biome files' climate, effect colours and `spawn_costs` (30 entries) | carried + tested (0.1.4; every one of the nine biomes read in game 2026-12-19, harness-only) | `tools/attribute_contract.py` → `tools/gen_attribute_data.py` + `tools/gen_biomes.py` (26.3 codec shape); `/the_bumblezone biome <biome:id>`; `e2e-014{,-control,-selftest}.log`; the per-biome phase in the 2026-12-19 section and run 50406406737 |
| the game's decoded biome view (`BiomeColorResolver` → `ResolverBiome` palette) | `blocked(no-headless-client-meshing)` | `decoded-view-gate.log`: the registrar exists (`register_color_resolvers`, `BiomeColorResolver`), but the port's headless e2e has no renderer/mesher, so no resolver is ever asked; no product byte changed. The palette fields are also not in `BiomeEffects` |
| the game's decoded biome view (`LevelRef::biome_properties`/`biome_effects`) | carried + tested (0.1.5) | `runtime::decoded_line`; `/the_bumblezone biome-decoded <biome:id>`; `e2e-human.log` (floral_meadow, hive_pillar, unknown biome, control); run 50481087949 |
| the game's decoded spawner table (`LevelRef::biome_spawners`) | carried + tested (0.1.6) | `runtime::spawners_decoded_line`; `/the_bumblezone spawners-decoded <biome:id>`; `e2e-016-default.log` (hive_pillar's full decoded line, unknown biome, control); run 50488943116 |
| biome `music`, `particle` and `ambient_sound` | not ported (no SDK surface registers them) | the 26.3 decoder reads none of them; recorded in the 0.1.4 section |
| biome carvers / configured features | partially carried (0.1.17: `beehive_beeswax_boundaries`; 0.1.18: the biome step executes it in worldgen; 0.1.20: `carvable_wax_roads` in floral_meadow step 0; 0.1.21: `glistering_honey_crystal_ceiling_bands` in bumbling_beepartments step 0; 0.1.22: `wax_and_stone_surface_bands` in howling_constructs step 0; 0.1.23: `layered_block_surface` in pollinated_fields and pollinated_pillar step 4; 0.1.24: `pollinated_caves` in pollinated_fields and pollinated_pillar step 0; 0.1.25: `web_wall` in step 5 of all nine biomes with the jar's vanilla count 5 / height_range / biome placement chain; 0.1.26: `sticky_honey_residue_feature` in step 6 of eight biomes with the first custom `PlacementModifierType`, `the_bumblezone:random_3d_cluster_placement`; 0.1.27: `web_ceiling` in bumbling_beepartments step 5 with the jar's vanilla count 90 / in_square / height_range 100..136 / environment_scan chain; 0.1.28: `web_bridge` in crystal_canyon, hive_pillar, hive_wall and sugar_water_floor step 5 as `web_bridge_lower`/`web_bridge_upper` with the jar's weighted_list count + custom `the_bumblezone:fixed_offset` + trapezoid height_range + matching_blocks air chain) | `register_feature_type`/`FeatureType` and `register_placement_modifier_type`/`PlacementModifierType` exist and eleven types plus three placement modifier types are implemented; every carried placed feature uses the jar's own empty placement list except `web_wall`'s vanilla placement chain, `web_ceiling_middle`'s vanilla count/in_square/height_range/environment_scan chain, the sticky honey residue features' rarity/count/height_range + `random_3d_cluster_placement` + biome chains and the web_bridge features' weighted_list count + `fixed_offset` + trapezoid height_range + matching_blocks air chains and the honey crystals features' `random_3d_underground_chunk_placement` count 4/2/1 + biome chains and vanilla count 25/count 200/in_square/height_range chain; 0.1.29: `honey_crystals_feature` in crystal_canyon, hive_pillar, hive_wall, howling_constructs, pollinated_fields, pollinated_pillar and sugar_water_floor step 6 as `honey_crystals_super_common`/`honey_crystals_common`/`honey_crystals_uncommon`/`honey_crystals_rare`; the remaining 12 custom types need unported blocks/fluids/entities/NBT, uncarried placement modifiers (or a structure query the placement context lacks); the jar declares no carvers |
| `the_bumblezone:random_3d_cluster_placement` placement modifier type | registered + tested (0.1.26) | `src/lib.rs` registers `BzRandom3DClusterPlacement` through `Registrar::register_placement_modifier_type` with `random_3d_cluster_schema()` (`count` 0..100000 constant int, optional `height_range` uniform object 0..256 with the absent sentinel default, `allow_underwater` bool); `PlacementModifierType::positions` runs the jar's `count + 1` clusters, 8 centre attempts of `nextInt(4) + 8` on x/z and y `nextInt(253) + 1` (or the uniform height range) reading an air block, then the 0..=8 offset cube accepted at Manhattan distance `<= 12` by the f32 chance `(8 - distance / 1.5) / 8`; pure rule `runtime::random_3d_cluster_chance` pinned by unit test; proved in game by the step-6 `sticky_honey_residue_feature` cells in chunk (-63,6) (`tools/sticky_residue_oracle.py`, run 53221354977); recorded deviations: the schema accepts the carried constant-integer `count` and uniform `height_range` shapes (the jar's `IntProvider` allows more), and `allow_underwater` is validated but the air-only branch is implemented because `PlacementModifierContext` has no fluid query (every carried config sets it false) |
| `the_bumblezone:fixed_offset` placement modifier type | registered + tested (0.1.28) | `src/lib.rs` registers `BzFixedOffsetPlacement` through `Registrar::register_placement_modifier_type` with `fixed_offset_schema()` (`offset` required `List` of 3 `Int` entries, each `-30000000..=30000000`); `PlacementModifierType::positions` answers the input origin shifted by the configured BlockPos offset (`origin + offset`, wrapping adds) — the jar's `FixedOffset.getPositions`; proved in game by the step-5 `web_bridge_upper` bridge origin `(-232,151,8)` from the chunk-origin placement `(-240,0,8)` + `[8,0,8]` and its 94 written `honey_web` cells (`tools/web_bridge_oracle.py`, run 53252921427); recorded deviation: the schema accepts the carried three-integer `offset` BlockPos shape (the jar's `BlockPos.CODEC` also accepts a map `{x,y,z}` form, which no carried config uses) |
| `the_bumblezone:random_3d_underground_chunk_placement` placement modifier type | registered + tested (0.1.29) | `src/lib.rs` registers `BzRandom3DUndergroundChunkPlacement` through `Registrar::register_placement_modifier_type` with `random_3d_underground_schema()` (`count` 0..100000 constant int); `PlacementModifierType::positions` runs the jar's `count + 1` clusters, 8 centre attempts of `nextInt(4) + 8` on x/z and `nextInt(253) + 1` on y at a `minecraft:cave_air` or water cell, then emits 181 positions (`0..=180`) from three `nextInt(16)` draws in the jar's swapped `(x, z, y)` `pos.offset(first, third, second)` order; pure rule `runtime::random_3d_underground_offset` pinned by unit test; proved in game by the step-6 `honey_crystals_rare` crystal in chunk (-63,6) (`tools/honey_crystals_oracle.py`, run 53267394597); recorded deviations: the schema accepts the carried constant-integer `count` shape (the jar's IntProvider allows more), and the water branch uses the `minecraft:water`/`waterlogged` approximation because `PlacementModifierContext` has no fluid query (the carried terrain places no fluids) |
| `dimension_type` values (17 fields) | carried as values | `tools/dimension_contract.json`, Rust data-contract test, in-game readout |
| fixed time 6000, `natural`, client `effects` | deviation recorded | no SDK field; `has_fixed_time` + `day_cycle = none` |
| configured / placed features | partially carried (0.1.17; three decoration origins proved 2026-12-24/25; 0.1.20: `carvable_wax_roads` in floral_meadow step 0, proved in a force-loaded floral_meadow chunk; 0.1.21: `glistering_honey_crystal_ceiling_bands` in bumbling_beepartments step 0, proved in a force-loaded bumbling_beepartments chunk; 0.1.22: `wax_and_stone_surface_bands` in howling_constructs step 0; 0.1.23: `layered_block_surface` in pollinated_fields and pollinated_pillar step 4) | `beehive_beeswax_boundaries` is registered, its placed id sits in hive_pillar step 0 and placed in game by `/place feature`; since 0.1.18 the generator asks for the FEATURES status, so the same step executes it during chunk generation (force-loaded hive_pillar chunk, wax floor read before any `/place`); runs 51429130749, 51451641321; 0.1.19 proved the four thinned rows at chunk (216,264), the 2026-12-24 harness-only slice proved the same 128-cell oracle at a second hive_pillar origin, chunk (232,232) `[3712,0,3712]` (run 51682054048), and the 2026-12-25 harness-only slice proved it at a third origin on a mixed 3x3 biome neighbourhood, chunk (248,216) `[3968,0,3456]` with 6 of 8 non-hive_pillar neighbours (run 51708236155). 0.1.20 adds the second custom type `carvable_wax_roads`: its configured feature (biome `the_bumblezone:floral_meadow`) and empty-placement placed feature are authored 26.3 data in floral_meadow step 0; in the force-loaded floral_meadow chunk (-15,0) `[-240,0,0]` at seed 20261105 it writes `carvable_wax[carving=bricks]` at `(-239,42,10)` and `[carving=flower]` at `(-238,42,9)`, leaves the differential grass-block column `(-237,39,1)` (y 70 biome bumbling_beepartments) untouched and the interior air cell `(-239,100,10)` empty, and `/the_bumblezone features the_bumblezone:floral_meadow` names `carried the_bumblezone:carvable_wax_roads (step 0)` (run 52000241614; independent oracle `tools/wax_roads_oracle.py`). 0.1.21 adds the third custom type `glistering_honey_crystal_ceiling_bands`: its configured feature (biome `the_bumblezone:bumbling_beepartments`) and empty-placement placed feature are authored 26.3 data in bumbling_beepartments step 0; in the force-loaded bumbling_beepartments chunk (-16,-15) `[-256,0,-240]` at seed 20261105 it writes `glistering_honey_crystal[facing=down]` upward from the ceiling bottom 125 for two blocks `(-256,125,-228)` and `(-256,126,-228)`, leaves the plain-honeycomb ceiling cell `(-256,115,-229)` (zoomed biome bumbling_beepartments at y 100, noise +0.087159 in the same fill band) untouched because the jar requires `filled_porous_honeycomb_block`, stops at the honeycomb block above the band `(-256,127,-228)`, leaves air below `(-256,124,-228)`, and `/the_bumblezone features the_bumblezone:bumbling_beepartments` names `carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0)` (run 52014233720; independent oracle `tools/glister_oracle.py`). 0.1.22 adds the fourth custom type `wax_and_stone_surface_bands`: its configured feature (biome `the_bumblezone:howling_constructs`) and empty-placement placed feature are authored 26.3 data in howling_constructs step 0; in the force-loaded howling_constructs chunk (-64,-20) `[-1024,0,-320]` at seed 20261105 it writes `carvable_wax[carving=grate]` at `(-1012,33,-312)` down six blocks `y 33..28` (the depth-6 bottom reads grate, `y 27` is not carvable_wax), `carvable_wax[carving=bricks]` at `(-1018,33,-309)`, `sugar_infused_stone` at `(-1024,38,-320)`, `sugar_infused_cobblestone` at `(-1010,32,-320)`, leaves the none-band `filled_porous_honeycomb_block` surface cell `(-1024,37,-319)` untouched (no wax, no stone) and the interior air cell `(-1016,100,-312)` empty; `/the_bumblezone features the_bumblezone:howling_constructs` names `carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:wax_and_stone_surface_bands (step 0)`; the added step-0 feature shifts the beehive boundary feature's decoration index from 0 to 1, and the updated `tools/wax_oracle.py` masks at chunks (216,264), (232,232) and (248,216) are proved in the same run (53166719006; independent oracle `tools/wax_stone_oracle.py`). 0.1.23 adds the fifth custom type `layered_block_surface`: its configured features `pollinated_surface_thin` (biome `the_bumblezone:pollinated_fields`, height 1, rare chance 0.1) and `pollinated_surface_thick` (biome `the_bumblezone:pollinated_pillar`, height 3, rare chance 0.01) with empty-placement placed features are authored 26.3 data in pollinated_fields and pollinated_pillar step 4; in the force-loaded pollinated_fields chunk (-3,1) `[-48,0,16]` at seed 20261105 the feature reads the y-255 stored biome (quart `[x>>2,63,z>>2]`), scans y 255 down to 39 for the sturdy floor top, and writes 256 `pile_of_pollen` columns in layers 3..8 with one rare `pile_of_pollen_suspicious[dusted=0]` at `(-40,61,18)`; the pinned cells are `pile_of_pollen[layers=8]` at `(-42,59,17)`, `layers=5` at `(-48,56,16)`, `layers=3` at `(-48,65,25)`, `layers=7` at `(-45,55,16)`, the rare suspicious cell at `(-40,61,18)`, air and no pile at the non-pollinated differential column `(-239,43,10)` (y-255 stored biome hive_pillar, floor top 42), and the readouts `the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; carvers 0; 19 placed ids -> 13 types (2 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_surface_thin (step 4)` and `the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8; carvers 0; 14 placed ids -> 13 types (2 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_surface_thick (step 4)` (run 53177689932; independent oracle `tools/layered_surface_oracle.py`; the step-4 order thick 0 / thin 1 leaves the step-0 beehive index unchanged). 0.1.24 adds the sixth custom type `pollinated_caves`: its configured feature `{}` and empty-placement placed feature are authored 26.3 data in pollinated_fields and pollinated_pillar step 0 (the jar's step-0 list is beehive then pollinated_caves; the port installs only the carried placed features, so pollinated_caves is index 0 of the step-0 order, shifting wax_and_stone_surface_bands to 1 and beehive_beeswax_boundaries to 2 — the wax and wax-stone oracles' masks/cells are re-derived and proved in the same run); in the force-loaded pollinated_fields chunk (-18,-15) `[-288,0,-240]` at seed 20261105 it carves `minecraft:cave_air` at `(-288,31,-234)`, writes `pile_of_pollen[layers=3]` at `(-288,30,-234)` and the `filled_porous_honeycomb_block` shell at `(-288,29,-232)`, leaves the untouched base `filled_porous_honeycomb_block` differential cell `(-288,36,-240)` unchanged, and the readouts `the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; carvers 0; 19 placed ids -> 13 types (3 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_caves (step 0); carried the_bumblezone:pollinated_surface_thin (step 4)` and `the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8; carvers 0; 14 placed ids -> 13 types (3 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_caves (step 0); carried the_bumblezone:pollinated_surface_thick (step 4)` (run 53198483378; independent oracle `tools/pollinated_caves_oracle.py`; the step-0 order is pollinated_caves 0, wax_and_stone_surface_bands 1, beehive_beeswax_boundaries 2, carvable_wax_roads 3, glistering_honey_crystal_ceiling_bands 4; the carried caves feature also runs in chunks whose 3x3 biome neighbourhood holds pollinated biomes, so the terrain probes at [0,30..60,0], [28,30..60,-13] and the surface probes moved to untouched cells where recorded). 0.1.25 adds the seventh custom type `web_wall`: its configured feature `{}` and placed feature with the jar's vanilla `minecraft:count 5` / `minecraft:height_range` (`above_bottom 48 .. below_top 16`) / `minecraft:biome` chain are authored 26.3 data in step 5 of all nine biomes (step 5 index 0; the step-0/4 orders unchanged); in the force-loaded pollinated_fields chunk (-63,6) `[-1008,0,96]` at seed 20261105 (3x3 neighbourhood pollinated_fields alone) the 4th height draw (y 223, after the earlier three fail the chunk-middle cave_air check) grows an X-axis (northsouth) plane of 3 `honey_web[northsouth=true,eastwest=false,updown=false]` cells at `(-1000,223,104)`, `(-1000,221,104)` (a `pile_of_pollen[layers=3]` cell the plane crosses) and `(-1000,222,104)`, places 5 `sticky_honey_residue` cells (`(-1004,226,100)` `[up=true,down=false]`, `(-1003,225,103)`, `(-1000,221,107)`, `(-998,224,100)`, `(-996,223,100)`), leaves the solid differential cell `(-1000,224,104)` untouched, and `/the_bumblezone features the_bumblezone:pollinated_fields` and the other eight biomes name `carried the_bumblezone:web_wall (step 5)` (run 53212962477; independent oracle `tools/web_wall_oracle.py`). 0.1.26 adds the eighth custom type `sticky_honey_residue_feature`: its configured feature `{}` and five placed features (`sticky_honey_residue_feature` with rarity_filter 3 / the port's `random_3d_cluster_placement` count 1 allow_underwater false / biome, installed in step 6 of the eight biomes whose jar step names it; `sticky_honey_residue_common` with count 50 in crystal_canyon; `sticky_honey_residue_common_ceiling` count 6 height_range 205..240 and `sticky_honey_residue_common_floor` count 6 height_range 40..60 in howling_constructs; and the authored but biome-unreferenced `structure_spawned/sticky_honey_residue` with count 80 / random_offset) are authored 26.3 data (step-6 order: sticky_honey_residue_feature 0, common_ceiling 1, common_floor 2, common 3; step-0/4/5 orders unchanged); in the force-loaded pollinated_fields chunk (-63,6) `[-1008,0,96]` at seed 20261105 (3x3 neighbourhood pollinated_fields alone), after step 0's pollinated_caves, step 4's pollinated_surface_thin and step 5's web_wall, the step-6 rarity draw passes (0.0796597), the first cluster centres on y 190 (the second on y 54) and emits 223 positions, placing 24 `sticky_honey_residue` cells at y 198..203; the pinned cell `(-1000,202,105)` reads `sticky_honey_residue[up=true,south=true,west=true]` (`BZ_STICKY_RESIDUE`/`BZ_STICKY_RESIDUE_FACE`), the emitted air cell `(-999,202,105)` stays air (`BZ_STICKY_RESIDUE_DIFF_AIR`, no `BZ_STICKY_RESIDUE_DIFF`), and the pollinated_fields readout names `carried the_bumblezone:sticky_honey_residue_feature (step 6)` (the bumbling readout 4 carried, howling 6 carried, pollinated_pillar 5 carried; run 53221354977; independent oracle `tools/sticky_residue_oracle.py`). 0.1.27 adds the ninth custom type `web_ceiling`: its configured feature `{}` and placed feature `web_ceiling_middle` (the jar's vanilla count 90 / in_square / height_range absolute 100..136 / environment_scan up max_steps 32 allowed `minecraft:air` target `the_bumblezone:glistering_honey_crystal` or `the_bumblezone:filled_porous_honeycomb_block` at offset [0,1,0]) are authored 26.3 data in bumbling_beepartments step 5 after web_wall (step-5 order web_wall 0, web_ceiling_middle 1; step-0/4/6 orders unchanged), and it registers the data-only `the_bumblezone:redstone_honey_web` block. In the force-loaded bumbling_beepartments chunk (-16,-15) `[-256,0,-240]` at seed 20261105 three emissions write 17 cells (10 `redstone_honey_web` with `power=0`, 7 `honey_web`): copy 0's X strip at `(-256,115,-231)` `redstone_honey_web[northsouth=true]` with `(-256,111,-231)` `honey_web[northsouth=true]` (kept: copy 40's scan hits that honey_web and emits nothing), copy 18's X strip at `(-255,116,-232)` `redstone_honey_web[northsouth=true]` with `(-255,113,-232)` `honey_web[northsouth=true]`, and copy 20's Z strip at `(-255,116,-231)` `redstone_honey_web[eastwest=true,power=0]` with `(-255,111,-231)` `honey_web[eastwest=true]`; the air differential cell `(-256,100,-231)` stays air, the bumbling readout names `carried the_bumblezone:web_ceiling_middle (step 5)` (12 entries, 10 types, 5 carried), and the unmodded control refuses `the_bumblezone:redstone_honey_web` (run 53231453810; independent oracle `tools/web_ceiling_oracle.py`). 0.1.28 adds the tenth custom type `web_bridge`: its configured feature `{}` and placed features `web_bridge_lower` (weighted_list count `{0:9, 1:1}`, `the_bumblezone:fixed_offset` `[8,0,8]`, trapezoid height_range absolute 50..90 plateau 75, matching_blocks `minecraft:air` offset `[0,0,0]`) and `web_bridge_upper` (weights `{0:7, 1:1}`, height 140..210) are authored 26.3 data in crystal_canyon, hive_pillar, hive_wall and sugar_water_floor step 5 (step-5 order web_wall 0, web_bridge_lower 1, web_bridge_upper 2; bumbling_beepartments keeps web_wall 0, web_ceiling_middle 1; step-0/4/6 orders unchanged), and it carries the block tag `the_bumblezone:web_bridge/valid_surfaces` (11 values). In the force-loaded floral_meadow chunk (-15,0) `[-240,0,0]` at seed 20261105 (3x3 biome neighbourhood covers all four target biomes; feature seed -2168131966583472479), the lower copy draws count 0 (8 of 10) and the upper copy draws count 1 (7 of 8) at y 151 with placement origin `(-232,151,8)` (chunk origin `(-240,0,8)` + fixed_offset `[8,0,8]`), slope `0xc1ac175c`, slope step `0xbe859fa8`, start `(-241,151,8)`, end `(-224,147,8)`, absDx 17, dy -4, base 4: the feature writes 94 `honey_web[eastwest=true]` cells (93 inside the chunk) plus 9 `sticky_honey_residue` cells; the pinned cells are `(-240,151,8)` `honey_web[eastwest=true]` (`BZ_WEB_BRIDGE`, axis negative probe empty), `(-232,150,8)` (`BZ_WEB_BRIDGE_MID`), `(-225,148,8)` (`BZ_WEB_BRIDGE_END`), the untouched air origin `(-232,151,8)` (`BZ_WEB_BRIDGE_ORIGIN_AIR`, honey_web probe empty) and the untouched air differential cell `(-232,147,8)` (`BZ_WEB_BRIDGE_DIFF_AIR`); the readouts name `carried the_bumblezone:web_bridge_lower (step 5)` / `carried the_bumblezone:web_bridge_upper (step 5)` in crystal_canyon (22 entries, 14 types, 6 carried), hive_pillar/hive_wall (17 entries, 14 types, 5 carried) and sugar_water_floor (22 entries, 14 types, 5 carried), and the unmodded control refuses `the_bumblezone:honey_web` (run 53252921427; independent oracle `tools/web_bridge_oracle.py`). 0.1.29 adds the eleventh custom type `honey_crystals_feature`: its two configured features `honey_crystals_feature` (`{"exposed": false}`) and `honey_crystals_exposed_feature` (`{"exposed": true}`) and four placed features in step 6 of seven biomes — `honey_crystals_super_common` (vanilla count 25 + count 200 + in_square + height_range uniform above_bottom 20..below_top 10 + biome, in crystal_canyon), `honey_crystals_common` (count 4, in crystal_canyon and hive_wall), `honey_crystals_uncommon` (count 2, in hive_pillar) and `honey_crystals_rare` (count 1, in howling_constructs, pollinated_fields, pollinated_pillar and sugar_water_floor), the last three through the third custom `the_bumblezone:random_3d_underground_chunk_placement` + biome chain — and registers the data-only `the_bumblezone:honey_crystal` block. In the force-loaded pollinated_fields chunk (-63,6) `[-1008,0,96]` at seed 20261105, after step 0's pollinated_caves, step 4's pollinated_surface_thin and step 5's web_wall, `honey_crystals_rare` (step-6 index 0, feature seed 4690791428644435649) draws centres y 43, 43, emits 362 positions (all passing the biome filter) and places one `honey_crystal[facing=down,waterlogged=false]` at `(-1004,43,109)` on the honeycomb block above; the emitted cave_air cell `(-1008,44,107)` has a sturdy west support but the exact `minecraft:air` cell seven blocks above refuses it (`BZ_HONEY_CRYSTAL_DIFF_AIR`); the readouts name `carried the_bumblezone:honey_crystals_rare (step 6)` in pollinated_fields (19 entries, 13 types, 6 carried), `honey_crystals_super_common`/`honey_crystals_common` in crystal_canyon (22 entries, 14 types, 8 carried), `honey_crystals_uncommon` in hive_pillar (17 entries, 14 types, 6 carried), `honey_crystals_common` in hive_wall (6 carried), `honey_crystals_rare` in howling_constructs (27 entries, 14 types, 7 carried), pollinated_pillar (14 entries, 13 types, 6 carried) and sugar_water_floor (22 entries, 14 types, 6 carried), the unmodded control refuses `the_bumblezone:honey_crystal` (run 53267394597; independent oracle `tools/honey_crystals_oracle.py`; the sticky residue step-6 feature moved to index 4 and its leg to chunk (-63,9) where its rarity roll passes and places 22 cells). |
| vanilla terrain / level reset | not ported (no use in the artefact) | the hook and the `[native] level_reset` key exist at c666da0 (`surface.json:28933, :77114, :87219`; `horizon-mod-package/src/manifest.rs:256`), R11 is closed, but the jar carries no vanilla override (84 `data/minecraft/` entries, all tags) and never resets a level; 2026-12-23 re-check |
| structures (33 of 33 carried), recipes, loot, advancements, songs, custom data | structures carried (0.1.10), the carried-block recipe subset carried (0.1.30), the carried blocks' loot subset carried (0.1.31), the rest later | 33 structure declarations + 28 unique `has_structure` tags + regenerated layouts (0.1.8-0.1.10); 10 of the 181 recipes carried (0.1.30), 171 recorded `blocked(unported-item)`; 8 of the 12 carried-block loot tables carried (0.1.31), 4 recorded `blocked(unported-item)`, 1 block has no table (`blocked(brushable-block-entity)`); the other 145 jar loot-table files, 162 advancements, songs and custom data remain later slices; no fake data |
| carried blocks' loot tables + mineable tool tags (13 blocks: 12 jar tables -> 8 carried, 4 `blocked(unported-item)`, 1 no table `blocked(brushable-block-entity)`; 3 `mineable/*` tags) | carried + tested (0.1.31) | `tools/loot_contract.py` -> `tools/loot_contract.json`; `tools/gen_loot_data.py` -> 16 authored 26.4 loot-table JSONs (8 x both data roots) + 3 `data/minecraft/tags/block/mineable/{axe,pickaxe,shovel}.json` + `src/loot_data.rs`; `/the_bumblezone loot` readout; `tools/loot_check.py` breaks each carried block in survival on the sky platform and asserts the `ctl break` drop record (self drops with the right tools, the `filled_porous_honeycomb_block` silk-touch vs plain pickaxe differential, empty pools drop nothing, the blocked table not packed) and the air readback; the unmodded control refuses `give the_bumblezone:beehive_beeswax`; run 53304094913 |
| recipes (181 jar files: 10 carried, 171 `blocked(unported-item)`) | carried + tested (0.1.30) | `tools/recipe_contract.py` -> `tools/recipe_contract.json`; `tools/gen_recipe_data.py` -> 20 authored 26.3 recipe JSONs (10 x both data roots) + `src/recipe_data.rs`; `/the_bumblezone recipes` readout; `tools/craft_check.py` crafts the four crafting recipes in a real crafting table and smelts the six smelting recipes in a furnace at their jar cookingtime (run 53284001686; 10 `recipe give` unlocks, 3 pattern/ingredient controls empty, chained honey_web -> redstone_honey_web, stick furnace control empty); the other 171 name an unported item/tag and are recorded `blocked(unported-item)` with their missing ids in `tools/recipe_contract.json` |
| `hive_temple` structure declaration + its `has_structure` tag | carried + tested (0.1.8) | `tools/structure_contract.json` -> `tools/gen_structure_data.py`; the JSON declaration and tag are our own bytes; `/the_bumblezone structure <id>`; run 50550892079 |
| the other ten structures (nine tiny_structures + `honey_cave_room`), their tags and regenerated layouts | carried + tested (0.1.9) | 11 declarations and tags in `tools/structure_contract.json` -> `tools/gen_structure_data.py`; `runtime::regenerated` layouts; both Java type ids registered; ship and cave room placed and read back in game; run 50749754578 |
| `the_bumblezone:generic_optimized_structure` type + the temple piece | carried + tested (0.1.8, regenerated) | `BzStructureType`/`BzTemplePiece` -> `runtime::hive_temple`; placed and read back in the Overworld; the BZ level's `/place structure` is `blocked(no-structure-locator-for-mod-terrain)` |
| the jar's `hive_temple.nbt` template, its pool and Java processors | not carried (ARR art + Java processor types) | the temple is regenerated from the measured census; the pillar behaviour is Rust with the jar's ranges |
| the 8 `tags/worldgen/biome/*.json` tags (21 memberships) | carried + tested (0.1.7) | `tools/biome_contract.json` values -> `tools/gen_biome_tags.py` (our own tag JSON, zero jar bytes); `/the_bumblezone biome-tag` over `LevelRef::biome_in_tag`; `run-50529268118` e2e |
| the remaining 22 structure declarations, their 17 unique tags and regenerated layouts | carried + tested (0.1.10) | `tools/structure_contract.py` (id list read from the jar) -> `tools/gen_structure_data.py`; four new `LayoutShape` families; `pollinated_stream`'s uniform 52..=65 start height sampled with the start's own random; the cell maze placed and its wall read at [0,41,0] in game; run 50787403436 |
| the other 540 tag files (item/block/entity_type/... and 0 remaining `has_structure/` biome tags) | not ported (later slices) | their ids (items, blocks, structures) are not registered yet; all 28 `has_structure` tags are carried (0.1.10) |
| all 1,959 `assets/**` files | not ported; regenerated monogram only | `LICENSE_ASSETS.txt` ARR; `check_provenance.py` zero bytes |

## Upstream defects fixed

None found in the two dimension files this slice carries. The jar's `mods.toml`
licence claim (MIT vs the LGPL/ARR files) is a documentation inconsistency, not a
behaviour defect; the specific file wins (ARCHITECTURE.md §8).

## Verification (fresh, 2026-11-24, version 0.1.2)

Package **`the_bumblezone.hmod` 42,589 B**, SHA-256
`fd31a9a6ffc0635181405ac8104951686936d99ed3b323433a7a2c40f15a36a9`, 19 entries;
runtime byte-identical in the tree and package (`52cbff42feee…`). Full table,
commands and transcript in [`VALIDATION.md`](VALIDATION.md).

- Red first (0.1.2): `the_spawner_contract_matches_the_jars_biomes ... FAILED`
  with `spawns: unknown biome`, `12 passed; 2 failed`
  (`unit-test-red-012.log`). Green after the carry: **14 passed**, clippy
  `-D warnings` clean, rustfmt clean; contract tools green (23 dimension keys,
  9 biomes / 8 tags / 7 families, 9 spawner biomes / 8 categories / 65 entries,
  9 generated biome files, generated `spawner_data.rs`).
- `cargo horizon-mod check`: *155 API items, Made for 0a875da*. Package check:
  *0.1.2, native-1/0a875da…, 42,589 bytes, sha fd31a9a6…*.
- `fits --build 0a875da`: **`0a875da made for`**; `fits --build 0b14f8a`:
  **`0b14f8a fits`** (exit 0 on both; no local `Block`/`Item` variant).
- **Zero jar-derived asset bytes**: `tools/check_provenance.py` hashed all 5,509
  distinct jar entries, the 19 candidate tree files (126,710 B) and all 19 package
  entries; matched: 0. The icon is the deterministic monogram
  (`c78c73abbb8239dce8824867ddbdd9790bd9183c8abfd868dc2f105e86da4834`, 2,096 B).
- `verify-sdk-package.py the_bumblezone` → **1/1** (including *package matches the
  tree*); `check-e2e-logs.py the_bumblezone-e2e --strict` →
  `logs=7 ok=7 missing-exit=0 bad-exit=0`;
  `check-skills.py --notes ports/the_bumblezone --strict` → PASS.

### In-game `ctl` transcript (headless creative, seed 20261105)

```
ctl state -> dimension minecraft:overworld, screen playing          # baseline
ctl command "execute in the_bumblezone:the_bumblezone run forceload add 8 8"
  -> "Marked chunk [0, 0] in the_bumblezone:the_bumblezone to be force loaded"
ctl command "execute in the_bumblezone:the_bumblezone run setblock 8 8 8 minecraft:glass"
  -> "Changed the block at 8, 8, 8"
ctl command "execute in the_bumblezone:the_bumblezone if block 8 8 8 minecraft:glass run say BZ_GLASS_OK"
  -> "[Player16656] BZ_GLASS_OK"
ctl chat "/the_bumblezone dimension"
  -> "the_bumblezone:the_bumblezone | generator the_bumblezone:chunk_generator |
      biome source the_bumblezone:biome_source | min_y=0 height=256 ambient_light=0.15
      coordinate_scale=4 monster_spawn_light_level=11..=11 | layers 7"
ctl chat "/the_bumblezone dimension 0 8 0 20261105"
  -> "... | layers 7 | biome the_bumblezone:sugar_water_floor (4)"
ctl command "execute in the_bumblezone:no_such_dimension run setblock 8 8 8 minecraft:glass"
  -> "Unknown dimension 'the_bumblezone:no_such_dimension'"
PASS / EXIT:0
```

Fail-capable legs: the same commands on the **unmodded control** end
`FAIL: the_bumblezone:the_bumblezone is unknown to this game` + `EXIT:1`;
`SELFTEST=1` (inverted readout) ends `FAIL: SELFTEST: the readout named the real ids`
+ `EXIT:1`; `BLOCK_SELFTEST=1` ends `FAIL: BLOCK_SELFTEST: the glass is present` +
`EXIT:1`. Logs: `ports/_shared/evidence/the_bumblezone-e2e/e2e{,-control,-selftest,-block-selftest}.log`.

### Spawner readout transcript (0.1.2, same seed, final 0.1.2 binary)

```
ctl chat "/the_bumblezone spawners the_bumblezone:hive_pillar"
  -> the_bumblezone:hive_pillar spawns: creature weight=80 (4 entries) monster weight=26 (5 entries)
ctl chat "/the_bumblezone spawners the_bumblezone:no_such_biome"
  -> the_bumblezone:no_such_biome spawns: unknown biome
PASS / EXIT:0
```

Fail-capable: the unmodded control answers `Unknown or incomplete command` +
`FAIL`/`EXIT:1`; `SELFTEST=1` (expecting an empty vanilla list) ends
`FAIL: SELFTEST: the spawner readout named category weights …` + `EXIT:1`.
Logs: `ports/_shared/evidence/the_bumblezone-e2e/e2e-spawners{,-control,-selftest}.log`.

## Next slice (proposed after 0.1.2)

**Family:** the biome files' **carvers and configured features** they reference
(`data/the_bumblezone/worldgen/biome/*.json` `carvers: []` and the seven empty
`features` steps). Both remain `blocked(configured-feature-not-registered)`: the
pin's `surface.json` has 0 matches for `configured_feature`, `register_feature`,
`FeatureType` and `PlacementModifier` (`pin-gaps.log`), so there is no registrar
to bind them to and no stand-in data may be packed.

**Gap line:** this document's coverage rows
*`biome carvers / configured features | blocked(configured-feature-not-registered)`*
and *`configured / placed features | blocked(configured-feature-not-registered)`*.

**Tier fit:** `deep` worldgen, but unlike 0.1.2 this is **not** a value family —
the 26.3 game decoder only stores feature *ids* in `BiomeInfo::features`; those
ids must be registered first. A re-check at the next pin is the honest slice:
grep the new SDK `surface.json` for the four symbols; if any registrar appears,
carry the configured/placed features from jar values with the same zero-byte
contract pattern and stop with `blocked(<symbol>)` naming the missing decoder if
one is still absent.

**Concrete `ctl` assertion (only if the registrar appears):** extend
`/the_bumblezone spawners` with a `/the_bumblezone features <biome>` readout and
assert in game that `ctl chat "/the_bumblezone features the_bumblezone:hive_pillar"`
prints the authored feature id in the correct decoration step, while the
unmodded control answers `Unknown or incomplete command` and `SELFTEST=1`
(expecting empty steps) ends `EXIT:1`. If the symbols are still absent, the
deliverable is the re-check log, not a package change (evidence-only, no bump).

## Next slice (proposed after 0.1.3)

**Family:** the nine `worldgen/biome` files' remaining climate and effects values
the 26.3 decoder already reads but the port does not carry: `temperature`,
`downfall`, `effects.water_color` and the colour attributes 26.3 reads
(`minecraft:visual/sky_color`, `fog_color`, `water_fog_color`; the jar's
`foliage_color`/`grass_color` are sampled from the colormaps unless carried),
plus the `spawn_costs` overlay (5 entries in `hive_pillar`; the jar also names
ambient sounds, music and a particle, which no SDK surface registers yet).

**Gap line:** the coverage table has no row for them; the slice-0.1.1 carry
records that the authored biome JSON holds only the attributes the decoder gate
proved (`natural_mob_spawns`, `creature_world_gen_spawn_probability`).

**Tier fit:** `data`/`logic` inside the `deep` dimension tree - a value family
exactly like the 0.1.2 spawner lists: `tools/attribute_contract.py` reads the
values from the jar, `tools/gen_biomes.py` emits them into the authored JSON and
a `/the_bumblezone biome <biome:id>` readout prints the parsed contract. No
registrar is needed, so it is not pin-gated.

**Concrete `ctl` assertion:** `ctl chat "/the_bumblezone biome
the_bumblezone:hive_pillar"` prints `the_bumblezone:hive_pillar biome:
temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759
water_fog=12351267 foliage=7593531 grass=7600187`; the unmodded control answers
`Unknown or incomplete command`; `SELFTEST=1` (inverted: the decoder defaults
`temperature=0.5 downfall=0.5`) ends `EXIT:1`.

## Top-up dispatch 2026-12-19 - the 0.1.4 family re-requested (no-op, no new version)

The brief `var/migration/brief-slice-the_bumblezone-topup.md` asked for the nine biomes'
climate/effect colours and the `spawn_costs` overlay - exactly the family delivered in
0.1.4 above (it quotes the older `## Next slice (proposed after 0.1.3)` text). Re-verified
before acting: `tools/attribute_contract.py --check` -> `OK jar/snapshot agree on 9 biomes,
6 effect colours, 30 spawn-cost entries; values only, no bytes`; `tools/gen_biomes.py
--check` -> `OK 9 biome files match the generator (26213 bytes)`; `check_provenance.py`
-> 0 jar-derived asset bytes; the delivered package is the 0.1.4 build (46,817 B, sha256
`e7ad42c6…`) and `verify-sdk-package.py` reports 1/1 against the deployed hosted run
50373526088. No product bytes changed, so the version stays 0.1.4 and no hosted run was
re-dispatched: a red run cannot be written honestly for a family whose tests are already
green, and AGENTS.md says not to redo verified work. Gate: `licence-gate.py` exit 0;
`dispatch-gate.py` exit 6 (registry OURS on main -> an Update, never an Add); `main`'s
entry carries 0.1.0-0.1.2 and open PR #2869 (`Update the_bumblezone 0.1.4`) is the
retained PR. Final gates 2026-12-19 all exit 0: `check-slice.py the_bumblezone --strict`,
`check-e2e-logs.py the_bumblezone --strict` (4 logs) and `the_bumblezone-e2e` (7 logs),
`check-skills.py --notes ports/the_bumblezone --strict`, `--vision`, `--ci`, and
`verify-sdk-package.py the_bumblezone` (1/1).

Visual: headless (no new e2e in this dispatch: the 0.1.4 in-game legs are already recorded, and tools/e2e.sh has no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (delivered 0.1.4 evidence: ROUTE_DECISION backend=github kind=full override=--backend on red 50370613422; green 50373526088 was push-triggered on ubuntu-24.04; this top-up dispatch ran no CI because the family is already delivered); single backend: no other backend tried (sengi dispatches 50283574698/50367412491 never got a runner and were canceled)

## Next slice (proposed after 0.1.4) - the remaining biome palettes and cost overlays in game

**Family:** per-biome in-game coverage of the carried climate/effect contract. The 0.1.4
phase prints only `hive_pillar`; three biomes carry different values that no in-game leg
ever read: `crystal_canyon`/`floral_meadow`/`howling_constructs` sky **16757248** (vs
16759808), `floral_meadow` foliage **2414649** / grass **2883417** (vs 7593531/7600187),
and the non-hive_pillar `spawn_costs` overlays (crystal_canyon 3 entries; floral_meadow 4,
including `the_bumblezone:rootmin`).

**Gap line:** the 0.1.4 section's in-game assertion names one biome while the contract
carries nine; the unit test covers them all but no game leg ever prints the other palettes.

**Tier fit:** `data`/`logic` inside `deep` - harness-only (`tools/e2e.sh` phase), no package
byte changes; it would be an evidence-only result (not a version) unless a defect is found.

**Concrete `ctl` assertion:** `ctl chat "/the_bumblezone biome the_bumblezone:crystal_canyon"`
prints `the_bumblezone:crystal_canyon biome: temperature=1.85 downfall=0.5 sky=16757248
fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187` and
`... floral_meadow` prints `... sky=16757248 ... foliage=2414649 grass=2883417` plus its 4
cost entries (`the_bumblezone:rootmin budget=0.1 charge=1`); the unmodded control answers
`Unknown or incomplete command`; `SELFTEST=1` (inverted) ends `EXIT:1`.

## Per-biome in-game coverage of the climate/effect contract (2026-12-19, harness-only, no new version)

**Family:** per-biome in-game coverage of the carried climate/effect contract. Until this
slice the 0.1.4 phase printed only `hive_pillar`; the contract carries nine palettes
(`crystal_canyon`/`floral_meadow`/`howling_constructs` sky **16757248** vs 16759808,
`floral_meadow` foliage **2414649** / grass **2883417** vs 7593531/7600187) and 30
`spawn_costs` entries across eight biomes, none of which any game leg ever read.

**Gap line:** the 0.1.4 section's in-game assertion names one biome while the contract
carries nine; the unit test covers them all but no game leg ever printed the other palettes.

**Change (harness only, `tools/e2e.sh`):** one exact-line probe per carried biome
(`BIOME_CASES`, values from `tools/attribute_contract.json` and independently cross-checked
against it: 9/9 rows) asserting both the `biome:` line and the full `costs:` overlay, the
unmodded control still answering `Unknown or incomplete command`, and two new inverted
SELFTEST claims (crystal_canyon uses the majority sky; floral_meadow the majority palette).
`tools/e2e.sh` is not part of the package, so no package byte changed: the hosted run
rebuilt the delivered 0.1.4 `.hmod` byte-identically.

**Hosted run (Tier G):** **50406406737** on `test/github-actions-the_bumblezone` (head
`793da13`), `ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04`
(GH active 8/20, core 99%). Ladder **success**, e2e **success**: fmt `EXIT:0`; unit
`test result: ok. 19 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, 0 warnings;
package **two builds byte-identical** (`BUILD_CMP=identical`), **46,817 B**, SHA-256
`e7ad42c64e88c3a4f9dd1b98f848df1eda060b6558cdf35f56e4d0cd3b773bba` (identical to the
delivered package), `CHECK_EXIT=0`, `FITS_EXIT=0` (*7ec3f5b made for*); e2e `PASS` +
`EXIT:0`; inverted `SELFTEST` `EXIT:1`.

**In-game lines (mirrored `e2e-human.log`):**
- `the_bumblezone:crystal_canyon biome: temperature=1.85 downfall=0.5 sky=16757248 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187` and `costs: 3 entries; minecraft:enderman budget=0.02 charge=3; minecraft:phantom budget=0.01 charge=2; minecraft:slime budget=0.1 charge=1`
- `the_bumblezone:floral_meadow biome: ... sky=16757248 ... foliage=2414649 grass=2883417` and `costs: 4 entries; ...; the_bumblezone:rootmin budget=0.1 charge=1`
- `the_bumblezone:howling_constructs` sky 16757248 with its own 3 cost entries (phantom budget=0.06), plus the other six biomes' exact lines and overlays (pollinated_fields phantom 0.015, pollinated_pillar 4 entries, bumbling_beepartments 0 entries).

**SELFTEST (inverted, must fail):** `SELFTEST: crystal_canyon printed its own sky, not the
majority one`; `SELFTEST: floral_meadow printed its own foliage/grass, not the majority
palette`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real
values (selftest, must fail)` + `EXIT:1`.

**No red-first run, stated honestly:** the family's product bytes are unchanged and its
tests are already green (0.1.4 carried every value and the 2026-12-19 re-check confirmed
the contract tools agree), so a failing ladder run cannot be written without rigging it;
a Rust unit test for the same values would itself be a package byte change, which an
evidence-only slice must not make. The fail-capable legs are the unmodded control and the
inverted SELFTEST inside the same hosted e2e.

**No version:** evidence-only result; the manifest and package stay **0.1.4**. Registry
`main` carries 0.1.0-0.1.2; open PR **#2869** (`Update the_bumblezone 0.1.4`, branch
`submit/the_bumblezone-0.1.3`) is the retained PR. Nothing was published or opened here.

Skills: superpowers/using-superpowers, test-driven-development, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (tools/e2e.sh launches with --headless only, no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (ROUTE_DECISION backend=github kind=full run=50406406737 runner_label=ubuntu-24.04); single backend: no other backend tried

## Re-dispatch 2026-12-19 - the per-biome coverage brief again (duplicate, no-op)

The same top-up brief was dispatched again after the section above landed. Its family is already
delivered and recorded there (hosted run **50406406737**), so nothing was re-run and no byte changed
(AGENTS.md: do not redo verified work; a red run cannot be written honestly for an already-green
family). Re-verified this dispatch from the mirrored evidence
(`ports/_shared/evidence/github-actions-probes/the_bumblezone/run-50406406737/`): **9** biome probes in
`e2e-human.log`, including `the_bumblezone:crystal_canyon biome: ... sky=16757248 ...` with its 3 cost
entries, `the_bumblezone:floral_meadow biome: ... foliage=2414649 grass=2883417` with 4 cost entries
(`the_bumblezone:rootmin budget=0.1 charge=1`), `PASS` + `EXIT:0`, inverted `SELFTEST` `EXIT:1`;
`ROUTE_BACKEND=github`, `ROUTE_RUNNER_LABEL=ubuntu-24.04`. Package **46,817 B**, sha256
`e7ad42c64e88c3a4f9dd1b98f848df1eda060b6558cdf35f56e4d0cd3b773bba`, manifest **0.1.4**. Gate: licence-gate
exit 0; dispatch-gate exit 6 (registry OURS on main -> an Update); `main`'s entry carries 0.1.0-0.1.2 and
open PR **#2869** (`Update the_bumblezone 0.1.4`) is the retained PR. Final gates re-run green:
`check-slice.py --strict`, `check-e2e-logs.py --strict` (both trees), `check-skills.py --notes --strict`,
`--vision` (report + notes), `--ci` (report + notes), `verify-sdk-package.py` (1/1).

Visual: headless (no new e2e in this dispatch: the per-biome in-game legs are already recorded above, and tools/e2e.sh has no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (delivered evidence: ROUTE_DECISION backend=github kind=full run=50406406737 runner_label=ubuntu-24.04; this re-dispatch ran no CI because the family is already delivered); single backend: no other backend tried

## Re-dispatch 2026-12-19 (third repeat) - the per-biome coverage brief again (duplicate, no-op)

The same top-up brief (`var/migration/brief-slice-the_bumblezone-topup.md`) was dispatched once
more after the two records above. Its family is already delivered (hosted run **50406406737**) and
already re-dispatched once as a no-op, so nothing was re-run and no byte changed (AGENTS.md: do not
redo verified work; a red run cannot be written honestly for an already-green family).

Re-verified this dispatch from the tree and the mirrored evidence
(`ports/_shared/evidence/github-actions-probes/the_bumblezone/run-50406406737/`):
- `tools/e2e.sh` carries **9** `BIOME_CASES` rows (one exact `biome:` line + one full `costs:`
  overlay each) and two inverted SELFTEST claims (crystal_canyon majority sky, floral_meadow
  majority palette).
- `e2e-human.log`: 9 `probe the_bumblezone:<biome>` lines including
  `the_bumblezone:crystal_canyon biome: ... sky=16757248 ...` with its 3 cost entries and
  `the_bumblezone:floral_meadow biome: ... foliage=2414649 grass=2883417` with 4 cost entries
  (`the_bumblezone:rootmin budget=0.1 charge=1`), the control leg answering `Unknown or
  incomplete command`, `PASS` + `EXIT:0`.
- `e2e-selftest-1.log`: `SELFTEST: crystal_canyon printed its own sky, not the majority one`,
  `SELFTEST: floral_meadow printed its own foliage/grass, not the majority palette`, then
  `FAIL: SELFTEST: ...` + `EXIT:1`.
- Ladder: fmt `EXIT:0`; unit `test result: ok. 19 passed; 0 failed` `EXIT:0`; clippy `-D warnings`
  `EXIT:0`, 0 warnings; package `BUILD_CMP=identical`, **46,817 B**, sha256
  `e7ad42c64e88c3a4f9dd1b98f848df1eda060b6558cdf35f56e4d0cd3b773bba`, `CHECK_EXIT=0`,
  `FITS_EXIT=0` (*7ec3f5b made for*).
- `route-decision.txt`: `ROUTE_DECISION backend=github kind=full run=50406406737
  runner_label=ubuntu-24.04`.

Gate: `licence-gate.py` exit 0; `dispatch-gate.py` exit 6 (registry OURS on main -> an Update,
never an Add); `mods/the_bumblezone.toml` on main is blob
`28052ab9f17a679154079b62b1668d1f7ba1c942` carrying 0.1.0-0.1.2; open PR **#2869**
(`Update the_bumblezone 0.1.4`, branch `submit/the_bumblezone-0.1.3`, `mergedAt: null`) is the
retained PR. Manifest and package stay **0.1.4**. One writer: no live process owns the port.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (no new e2e in this dispatch: the per-biome in-game legs are already recorded above, and tools/e2e.sh has no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (delivered evidence: ROUTE_DECISION backend=github kind=full run=50406406737 runner_label=ubuntu-24.04; this re-dispatch ran no CI because the family is already delivered); single backend: no other backend tried

## Re-dispatch 2026-12-19 (fourth repeat) - the per-biome coverage brief again (duplicate, no-op)

The same top-up brief was dispatched once more. Its family is already delivered (harness-only, hosted
run **50406406737**) and already re-recorded twice as a no-op, so nothing was re-run and no byte
changed (AGENTS.md: do not redo verified work; a red run cannot be written honestly for an
already-green family).

Gate re-measured this dispatch: `licence-gate.py` exit 0 (`assets-ARR only, code=LGPL-3.0-only ->
dispatchable`); `dispatch-gate.py` exit 6 (registry OURS on main -> an Update, never an Add; nothing
was published here). `mods/the_bumblezone.toml` on `main` is blob
`28052ab9f17a679154079b62b1668d1f7ba1c942` (4,137 B) carrying 0.1.0-0.1.2; open PR **#2869**
(`Update the_bumblezone 0.1.4`, branch `submit/the_bumblezone-0.1.3`, `mergedAt: null`) is the
retained PR. Manifest **0.1.4**; delivered package **46,817 B**, sha256
`e7ad42c64e88c3a4f9dd1b98f848df1eda060b6558cdf35f56e4d0cd3b773bba`.

Re-verified from the jar contract tools and the mirrored evidence
(`ports/_shared/evidence/github-actions-probes/the_bumblezone/run-50406406737/`):
- `tools/attribute_contract.py --check` -> `OK jar/snapshot agree on 9 biomes, 6 effect colours, 30
  spawn-cost entries; values only, no bytes`; `tools/gen_biomes.py --check` -> `OK 9 biome files
  match the generator (26213 bytes)`; `tools/gen_attribute_data.py --check` -> `OK
  src/attribute_data.rs matches the contract (8083 bytes)`.
- the harness's 9 `BIOME_CASES` rows, re-formatted independently from
  `tools/attribute_contract.json`: **9/9** exact matches of both the `biome:` line and the full
  `costs:` overlay.
- `e2e-human.log`: 9 biome probes; `crystal_canyon` sky=16757248 with its 3 cost entries;
  `floral_meadow` foliage=2414649 grass=2883417 with 4 entries including
  `the_bumblezone:rootmin budget=0.1 charge=1`; `howling_constructs` sky=16757248 phantom 0.06; the
  control replied `Unknown or incomplete command`; `PASS` + `EXIT:0`. `e2e-selftest-1.log` printed
  both inverted-claim lines and ended `FAIL: SELFTEST: ...` + `EXIT:1`.
- ladder in the same run: fmt `EXIT:0`; unit `test result: ok. 19 passed; 0 failed` `EXIT:0`;
  clippy `-D warnings` `EXIT:0`, 0 warnings; package `BUILD_CMP=identical`, 46,817 B, sha
  `e7ad42c6...`, `CHECK_EXIT=0`, `FITS_EXIT=0`.

No hosted run was re-dispatched: the family's product bytes are unchanged and its assertions are
already green, so the red-first step cannot be honest without rigging it; a Rust unit test would
change packed bytes (src is inside the .hmod) and force a version bump for a family already carried.

Final gates re-run green: `check-slice.py --strict`; `check-e2e-logs.py --strict` on both trees (4 and
7 logs); `check-skills.py --notes --strict`; `--vision`/`--ci` on this section and the report;
`verify-sdk-package.py` 1/1.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (no new e2e in this dispatch: the per-biome in-game legs are already recorded above, and tools/e2e.sh has no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (delivered evidence: ROUTE_DECISION backend=github kind=full run=50406406737 runner_label=ubuntu-24.04; this re-dispatch ran no CI because the family is already delivered); single backend: no other backend tried

## Re-dispatch 2026-12-19 (fifth repeat) - the per-biome coverage brief again (duplicate, no-op)

The same top-up brief was dispatched once more. Its family is already delivered (harness-only, hosted
run **50406406737**) and already recorded as no-ops in the 2026-12-19 sections above, so nothing was
re-run and no byte changed (AGENTS.md: do not redo verified work; a red run cannot be written honestly
for an already-green family).

Gate re-measured this dispatch: `licence-gate.py` exit 0 (`assets-ARR only, code=LGPL-3.0-only ->
dispatchable`); `dispatch-gate.py` exit 6 (registry OURS on main -> an Update, never an Add; nothing was
published here). `mods/the_bumblezone.toml` on `main` is blob `28052ab9f17a679154079b62b1668d1f7ba1c942`
(4,137 B) carrying 0.1.0-0.1.2; open PR **#2869** (`Update the_bumblezone 0.1.4`, branch
`submit/the_bumblezone-0.1.3`, `mergedAt: null`) is the retained PR. Manifest **0.1.4**; delivered
package **46,817 B**, sha256 `e7ad42c64e88c3a4f9dd1b98f848df1eda060b6558cdf35f56e4d0cd3b773bba`.

Re-verified this dispatch:
- the three contract tools: `attribute_contract.py --check` -> `OK jar/snapshot agree on 9 biomes, 6
  effect colours, 30 spawn-cost entries`; `gen_biomes.py --check` -> `OK 9 biome files match the
  generator (26213 bytes)`; `gen_attribute_data.py --check` -> OK (8,083 B); `check_provenance.py` ->
  **0** jar-derived asset bytes.
- the harness's 9 `BIOME_CASES` rows re-formatted independently from `tools/attribute_contract.json`:
  **9/9** exact matches of both the `biome:` line and the full `costs:` overlay.
- mirrored evidence `ports/_shared/evidence/github-actions-probes/the_bumblezone/run-50406406737/`:
  9 biome probes (crystal_canyon sky=16757248 + 3 costs; floral_meadow foliage=2414649
  grass=2883417 + 4 costs incl. `the_bumblezone:rootmin budget=0.1 charge=1`), control
  `Unknown or incomplete command`, `PASS` + `EXIT:0`; `e2e-selftest-1.log` carries both inverted-claim
  lines and ends `FAIL: SELFTEST: ...` + `EXIT:1`; ladder unit `19 passed; 0 failed`, package
  `BUILD_CMP=identical`, `CHECK_EXIT=0`, `FITS_EXIT=0`; route `ROUTE_DECISION backend=github kind=full
  run=50406406737 runner_label=ubuntu-24.04`.

No hosted run was re-dispatched: the family's product bytes are unchanged and its assertions are
already green, so the red-first step cannot be honest without rigging it; a Rust unit test would change
packed bytes (src is inside the `.hmod`) and force a version bump for a family already carried.

Final gates re-run green: `check-slice.py --strict`; `check-e2e-logs.py --strict` on both trees (4 and
7 logs); `check-skills.py --notes --strict`; `--vision`/`--ci` on this section and the report;
`verify-sdk-package.py` 1/1 (19 tests, clippy 0 warnings, sha matches deployed run 50406406737).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (no new e2e in this dispatch: the per-biome in-game legs are already recorded above, and tools/e2e.sh has no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (delivered evidence: ROUTE_DECISION backend=github kind=full run=50406406737 runner_label=ubuntu-24.04; this re-dispatch ran no CI because the family is already delivered); single backend: no other backend tried

## Re-dispatch 2026-12-19 (sixth) - the per-biome coverage brief again (duplicate, no-op)

The same top-up brief (`var/migration/brief-slice-the_bumblezone-topup.md`) was dispatched once
more. Its family is already delivered (harness-only, hosted run **50406406737**) and already
recorded as no-ops in the five 2026-12-19 sections above, so nothing was re-run and no byte
changed (AGENTS.md: do not redo verified work; a red run cannot be written honestly for an
already-green family).

Gate re-measured this dispatch: `licence-gate.py` exit 0 (`assets-ARR only, code=LGPL-3.0-only ->
dispatchable`); `dispatch-gate.py` exit 6 (registry OURS on main -> an Update, never an Add;
nothing was published here); `precheck-mod.py` exit 3 - it reads the jar licence (LGPL-3.0-only,
rank 1) and refuses a duplicate registry entry, which `dispatch-gate.py` resolves to OURS on
`main`. `mods/the_bumblezone.toml` on `main` is blob `28052ab9f17a679154079b62b1668d1f7ba1c942`
carrying 0.1.0-0.1.2; open PR **#2869** (`Update the_bumblezone 0.1.4`, branch
`submit/the_bumblezone-0.1.3`, `mergedAt: null`) is the retained PR. Manifest **0.1.4**; delivered
package **46,817 B**, sha256
`e7ad42c64e88c3a4f9dd1b98f848df1eda060b6558cdf35f56e4d0cd3b773bba`.

Re-verified this dispatch, independently of the sections above:
- the contract tools: `attribute_contract.py --check` -> `OK jar/snapshot agree on 9 biomes, 6
  effect colours, 30 spawn-cost entries; values only, no bytes`; `gen_biomes.py --check` -> `OK 9
  biome files match the generator (26213 bytes)`; `gen_attribute_data.py --check` -> OK (8,083 B);
  `check_provenance.py` -> **0** jar-derived asset bytes, 0 packaged art files.
- the harness's 9 `BIOME_CASES` rows re-derived independently from
  `tools/attribute_contract.json` (a fresh script, not the recorded claim): **9/9** exact
  `biome:` lines and **9/9** full `costs:` overlays.
- mirrored evidence `ports/_shared/evidence/github-actions-probes/the_bumblezone/run-50406406737/`:
  9 biome probes in `e2e-human.log`; `crystal_canyon sky=16757248` with its 3 cost entries;
  `floral_meadow foliage=2414649 grass=2883417` with 4 entries including
  `the_bumblezone:rootmin budget=0.1 charge=1`; `PASS` + `EXIT:0`; `e2e-selftest-1.log` carries
  both inverted-claim lines and ends `FAIL: SELFTEST: ...` + `EXIT:1`; ladder fmt `EXIT:0`, unit
  `19 passed; 0 failed` `EXIT:0`, clippy `EXIT:0` 0 warnings, package `BUILD_CMP=identical`,
  `CHECK_EXIT=0`, `FITS_EXIT=0`; route `ROUTE_DECISION backend=github kind=full run=50406406737
  runner_label=ubuntu-24.04`.

No hosted run was re-dispatched: the family's product bytes are unchanged and its assertions are
already green, so the red-first step cannot be honest without rigging it; a Rust unit test would
change packed bytes (src is inside the `.hmod`) and force a version bump for a family already
carried.

Final gates re-run green: `check-slice.py --strict`; `check-e2e-logs.py --strict` on both trees (4
and 7 logs); `check-skills.py --notes --strict`; `--vision`/`--ci` on this section and the report;
`verify-sdk-package.py` 1/1 (19 tests, clippy 0 warnings, sha matches deployed run 50406406737).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (no new e2e in this dispatch: the per-biome in-game legs are already recorded above, and tools/e2e.sh has no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (delivered evidence: ROUTE_DECISION backend=github kind=full run=50406406737 runner_label=ubuntu-24.04; this re-dispatch ran no CI because the family is already delivered); single backend: no other backend tried

## Top-up dispatch 2026-12-19 - the decoded biome view via `BiomeColorResolver` (gate blocked, no new version)

**Family:** the game's own decoded view of the carried biome values - what the 26.3 client holds in
`ResolverBiome` when it asks a mod's `BiomeColorResolver` while meshing: `temperature`, `downfall`
and the grass/foliage/dry-foliage/water palette after `biome_colors`.

**Gate first** - exact commands and outputs in
`ports/_shared/evidence/the_bumblezone/decoded-view-gate.log`:
- **(a) registration path - present at `7ec3f5b`:** `surface.json` carries
  `trait:BiomeColorResolver` + `method:BiomeColorResolver::color` and 9
  `register_color_resolvers` mentions; `ColorResolvers::register(Arc<dyn BiomeColorResolver>) ->
  ColorResolver` is declared at `horizon-mod-vocab/src/block/block_tint.rs:83` and the hook at
  `hooks/register_color_resolvers.rs:46,66`. `ResolverBiome` (block_tint.rs:57-65) carries
  `temperature`, `downfall` and `colors: BiomeColors{grass,foliage,dry_foliage,water}`.
- **(b) headless e2e meshing a section that asks it - absent:** `--headless` is "a client with no
  display, no window and no renderer" (`horizon-client/src/game/runtime/headless.rs:1`); the
  headless path runs `run_headless` and never enters winit's loop (`loading_screen.rs:26-27`), so
  no window exists, `build_renderer` (it takes `Arc<Window>`, `loading_window.rs:26-27`) is never
  called and `renderer` stays `None` (`game.rs:1201,11804`). The resolver is asked only by the
  mesher through a block tint source (`block_tint.rs:67-74`; `ResolverBiome` is built in
  `horizon-client-render/src/mesher/mod_tint.rs:43-55`), and meshing is the renderer's streaming
  subsystem (`streaming/viewed_meshing.rs`, `streaming/mesh_job.rs`). `tools/e2e.sh` launches
  only `--headless` (lines 91 and 301) and has no `--offscreen` leg or `ctl screenshot` call; the
  port registers no colour resolver and no block tint source (0 matches in `src/` and the
  manifest).

**Verdict: `blocked(no-headless-client-meshing)`.** No product byte changed: the manifest and
package stay **0.1.4**, **46,817 B**, sha256
`e7ad42c64e88c3a4f9dd1b98f848df1eda060b6558cdf35f56e4d0cd3b773bba`. A readout printing the
compiled Rust contract would be a stand-in, not the game's decode, so none was added.

**Registry state** (re-measured this dispatch): `mods/the_bumblezone.toml` on `main` is blob
`28052ab9f17a679154079b62b1668d1f7ba1c942` (4,137 B, versions 0.1.0-0.1.2); open PR **#2869**
(`Update the_bumblezone 0.1.4`, branch `submit/the_bumblezone-0.1.3`, `mergedAt: null`) is the
retained request. Nothing was published or opened here.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (tools/e2e.sh launches with --headless only, no --offscreen leg and no ctl screenshot call; this gate dispatch ran no e2e), no frames, no visual claim
CI: backend=github (delivered evidence: ROUTE_DECISION backend=github kind=full run=50406406737 runner_label=ubuntu-24.04; this gate dispatch ran no CI because no product byte changed); single backend: no other backend tried

## Slice 0.1.5 - the game's decoded biome view (`/the_bumblezone biome-decoded`)

**Family:** the part of the game's decoded biome view a headless leg can read - the level's decoded
biome table through `LevelRef::biome_properties` and `LevelRef::biome_effects` (`BiomeProperties`
temperature/downfall/has_precipitation/frozen; `BiomeEffects` sky/fog/water/water_fog). The
grass/foliage palette stays `blocked(no-headless-client-meshing)`.

**Decoder gate (measured in the pin checkout):** `horizon-mod-vocab/src/host/levels.rs:187,201`
declares the two Host helpers (side both); the game answers them from
`world_biomes!(self).effects/properties` (`native_level_refs.rs:283-320`), the same
`BiomeInfo::from_json` decode 0.1.4's readout only mirrors in compiled Rust
(`horizon-client-render/src/biome.rs:246-323`: temperature default 0.5, downfall 0.5,
`has_precipitation` default true, `temperature_modifier: frozen`, `effects.water_color`, and the
`minecraft:visual/{sky,fog,water_fog}_color` attributes). `BiomeProperties`/`BiomeEffects` live in
`horizon-mod-vocab/src/world/biome.rs`. Verdict: **accepted**; no `blocked(...)` for the fields it
carries.

**Change (product):** `src/runtime.rs` gains `DecodedBiome`, `DecodeGap` and the pure
`decoded_line`, unit-tested against the exact in-game lines and against the carried contract;
`src/lib.rs` registers `/the_bumblezone biome-decoded <biome:id>`, finds the Bumblezone level in
`host.levels().list_levels()` by its dimension id and fills the row from
`LevelRef::biome_properties`/`biome_effects`. The readout prints the decoder's own values, not the
contract: `... decoded: temperature=... downfall=... sky=... fog=... water=... water_fog=...
precipitation=... frozen=...` (the palette fields are not in `BiomeEffects` and stay out).

**In-game assertion (fail-capable):** `/the_bumblezone biome-decoded the_bumblezone:floral_meadow`
prints `the_bumblezone:floral_meadow decoded: temperature=1.85 downfall=0.5 sky=16757248
fog=12638463 water=13429759 water_fog=12351267 precipitation=false frozen=false` and
`... hive_pillar` prints `sky=16759808`; an unknown biome is refused with `decoded: unknown biome`;
the unmodded control answers `Unknown or incomplete command` for both readouts; `SELFTEST=1`
(inverted: the decoder defaults temperature=0.5) ends `EXIT:1`.

**Red first:** run **50477796339** (push-triggered, `test/github-actions-the_bumblezone` at
`53df821`): fmt `EXIT:0`; `the_decoded_readout_prints_the_games_biome_view ... FAILED`,
`the_decoded_view_agrees_with_the_carried_contract ... FAILED`,
`test result: FAILED. 19 passed; 2 failed`; the e2e job was skipped by the `needs: ladder` gate.
(Earlier red attempts in the same series - 50473013088, 50474002837, 50476212630 - failed before the
test: rustfmt on the new test code, then a match-arm type error; they are not the TDD red.)

**Green:** run **50481087949**, branch head **4012293** (push-triggered, default `ubuntu-24.04`
GitHub-hosted runner). Ladder success: fmt `EXIT:0`; unit `test result: ok. 21 passed; 0 failed`
`EXIT:0`; clippy `-D warnings` `EXIT:0`, 0 warnings. Package duty: **two builds byte-identical**
(`BUILD_CMP=identical`), **49,643 B**, SHA-256
`d949a8a5aff00b14f8a89f4653ddf59bd1223e97a42acc216adcafa8246a082c`, `cargo horizon-mod check`
`CHECK_EXIT=0`, `fits --build 7ec3f5b46c…` -> *7ec3f5b made for* `FITS_EXIT=0`; mirrored and
deployed to `ports/the_bumblezone/the_bumblezone.hmod` (the 0.1.5 README is inside the package,
committed to the branch at 4012293 because `gh-slice.sh prepare` does not copy it). E2E `PASS` +
`EXIT:0`; inverted `SELFTEST` `EXIT:1` (`SELFTEST: the decoded readout named the game's decoded
values, not the decoder defaults`, then `FAIL: SELFTEST: the inverted claims were false; the
package answers real values (selftest, must fail)`). The control leg answered `Unknown or
incomplete command` for both the biome and the decoded readout.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (tools/e2e.sh launches with --headless only, no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (push-triggered run 50481087949 on ubuntu-24.04; the dispatch route printed ROUTE_DECISION backend=github kind=full but admission was circuit-open from another agent's stalled queued run, so the run was started by the branch push); single backend: no other backend tried

## Next slice (proposed after 0.1.5) - the decoded spawner view

**Family:** the game's decoded spawner table for the nine biomes, read through
`LevelRef::biome_spawners` (the sibling Host helper in the same `levels.rs` area, side both). The
0.1.2 coverage row `nine biome files' mob spawner lists (65 entries) | carried + tested` proves this
port's compiled mirror; no game leg has ever read what the 26.3 decoder holds in
`BiomeInfo.spawns` after parsing the authored `natural_mob_spawns` argument.

**Gap line:** the 0.1.2 row, same shape as the 0.1.4 gap this slice closed for climate/effects.

**Tier fit:** `data`/`logic` inside `deep` - a readout family like this one: `level.biome_spawners`
answers `Vec<BiomeSpawners>` (category, entries with entity/weight/min/max/constant), formatted
purely in `runtime.rs`, no registrar and no package data change unless a defect is found.

**Concrete `ctl` assertion:** `ctl chat "/the_bumblezone spawners-decoded the_bumblezone:hive_pillar"`
prints `the_bumblezone:hive_pillar spawns decoded: creature weight=80 (4 entries) ... monster
weight=26 (5 entries) ...` with `minecraft:bee weight=50 count=4..=8` for the bee entry; the
unmodded control answers `Unknown or incomplete command`; `SELFTEST=1` (inverted: an empty vanilla
list) ends `EXIT:1`.

## Slice 0.1.6 - the game's decoded spawner table (`/the_bumblezone spawners-decoded`)

**Family:** the game's decoded spawner table for the nine biomes through
`LevelRef::biome_spawners` (the sibling Host helper in the same `levels.rs` area, side both):
what the 26.3 decoder holds in `BiomeInfo.spawns` after parsing the authored
`natural_mob_spawns` argument. The 0.1.2 row proves this port's compiled mirror; this slice
proves the game's own decode of the same values.

**Decoder gate (measured in the pin checkout):** `horizon-mod-vocab/src/host/levels.rs:182`
declares `level_biome_spawners(&self, level: LevelRef, biome: &str) -> Option<Vec<BiomeSpawners>>`
(side both); `horizon-client/src/game/modding/native_level_refs.rs:273-280` answers it from
`world_biomes!(self).spawners(biome)`; `horizon-client-render/src/biome.rs:592-606` builds it from
`BiomeInfo.spawns` (the `natural_mob_spawns` argument's `spawns_by_category`, parsed by
`parse_entries` at :26-56: a range object keeps min/max with `constant=false`). Categories are
sorted by name and every declared category is kept, empty ones included (`from_json` inserts each
key). `world/biome.rs:33-45` declares `BiomeSpawners {category, entries}` and
`SpawnEntry {entity, weight, min, max, constant}`. Verdict: **accepted**; no `blocked(...)` for
this family.

**Change (product):** `src/runtime.rs` gains `DecodedSpawnEntry`, `DecodedSpawnCategory` and the
pure `spawners_decoded_line`, unit-tested against the exact in-game line, the refusal texts and
the carried contract; `src/lib.rs` registers `/the_bumblezone spawners-decoded <biome:id>`,
finds the Bumblezone level in `host.levels().list_levels()` by its dimension id and prints the
decoded table from `LevelRef::biome_spawners`. The readout prints the decoder's own values, not
the contract: `{biome} spawns decoded: {category} weight={sum} ({n} entries) [{entity}
weight={w} count={min}..={max}; ...] ...`, a constant count as one number. Version **0.1.6**.

**In-game assertion (fail-capable):** `/the_bumblezone spawners-decoded the_bumblezone:hive_pillar`
prints the 695-byte line `the_bumblezone:hive_pillar spawns decoded: ambient weight=0 (0 entries)
... creature weight=80 (4 entries) [minecraft:bee weight=50 count=4..=8; the_bumblezone:honey_slime
weight=20 count=1..=3; the_bumblezone:beehemoth weight=5 count=1..=1; the_bumblezone:variant_bee
weight=5 count=1..=2] monster weight=26 (5 entries) ...` (asserted verbatim in `tools/e2e.sh`); an
unknown biome is refused with `spawns decoded: unknown biome`; the unmodded control answers
`Unknown or incomplete command`; `SELFTEST=1` (inverted: an empty vanilla list) ends `EXIT:1`.

**Red first:** run **50486416568** (`unit-test-red-016.log`, github, push-triggered, head
`0e9bfd9`): fmt `EXIT:0`; `a_constant_spawn_count_prints_one_number ... FAILED`,
`the_decoded_spawners_agree_with_the_carried_contract ... FAILED`,
`the_decoded_spawner_readout_prints_the_games_table ... FAILED`,
`test result: FAILED. 21 passed; 3 failed`; the e2e job was skipped by the `needs: ladder` gate.

**Green:** run **50488943116**, branch `test/github-actions-the_bumblezone` at `cd93646`
(push-triggered, default `ubuntu-24.04` GitHub-hosted runner; queued ~1 h behind 25+ other runs).
Ladder success: fmt `EXIT:0`; unit `test result: ok. 24 passed; 0 failed` `EXIT:0`; clippy
`-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds byte-identical**
(`BUILD_CMP=identical`), **54,317 B**, SHA-256
`9f0470f4c4e1da0ac077beb18336e59dd2e5ca9ab41533868957478e24195743`, `cargo horizon-mod check`
`CHECK_EXIT=0`, `fits --build 7ec3f5b46c…` `FITS_EXIT=0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod`. E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`
(`SELFTEST: the decoded spawner table named entries, not an empty vanilla list`, then `FAIL:
SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)`).
The control leg answered `Unknown or incomplete command` for all three probes.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (tools/e2e.sh launches with --headless only, no --offscreen leg and no ctl screenshot call), no frames, no visual claim
CI: backend=github (push-triggered run 50488943116 on the ubuntu-24.04 GitHub-hosted runner); single backend: no other backend tried

## Slice 0.1.7 - the eight biome tags and the game's tag-table membership

**Family:** the eight `data/the_bumblezone/tags/worldgen/biome/*.json` tags the jar ships (the 29
`has_structure/` files excluded), carried as our own 26.3 tag files, and their membership as the
level's live tag tables answer it through `LevelRef::biome_in_tag`.

**Decoder gate (measured in the pin checkout):** `horizon-mod-vocab/src/host/levels.rs:195` declares
`level_biome_in_tag(&self, level: LevelRef, biome: &str, tag: &str) -> Option<bool>` (side both; the
tag "with or without a leading `#`", "a tag no pack defines holds nothing, so false", None for a
stale handle, an unknown biome or a level without tag tables);
`horizon-client/src/game/modding/native_level_refs.rs:293-305` answers it from the level's biome
table (None for an unknown biome) and the loaded tag tables
(`horizon-world/src/worldgen/live.rs:457`); a pack's `data/<ns>/tags/worldgen/biome/*.json` join the
`biome_tags` bundle (`horizon-world/src/worldgen/overrides.rs:38-43`) and `build_tags`
(`worldgen/generator/data.rs:123-171`) resolves each entry against the loaded biomes. Verdict:
**accepted**; no `blocked(...)` for this family.

**Carry:** `tools/gen_biome_tags.py` takes the eight tags from `tools/biome_contract.json`
(`tools/biome_contract.py` re-reads them from the jar and proves they agree) and writes our own
one-line `{"values": [...]}` tag files plus the compiled mirror `src/tag_data.rs` (test-only). 8
tags, 21 memberships, 881 B of tag JSON + 1,823 B of Rust; `--check` green. `check_provenance.py`
stays at **0** jar-derived asset bytes (30 tree candidates).

**In-game assertion (fail-capable):** `/the_bumblezone biome-tag the_bumblezone:hive_pillar
#the_bumblezone:the_bumblezone` prints `the_bumblezone:hive_pillar in #the_bumblezone:the_bumblezone:
true`; `... bumbling_beepartments #the_bumblezone:pillars` prints `false`; an unknown biome is
refused with `unknown biome`; the unmodded control answers `Unknown or incomplete command`;
`SELFTEST=1` (inverted: every membership false) ends `EXIT:1`. The game runs `--offscreen` now, so
the leg also captures a baseline and a post-readout frame (`SHOT_DIR/tag-{baseline,chat}.png`,
asserted non-empty and different); the frame was read-open (see the Visual line).

**A defect found and fixed in the glue:** the first green attempt (run 50503385890) failed in game
with `<tag:word>` and the brief's `#...` form: `...ve_pillar #the_bumblezone:the_bumblezone<--[HERE]`
/ `Expected whitespace to end one argument, but found trailing data` - Brigadier's `word` cannot
carry `#`. The tag argument is the last argument, so it is now greedy `text`, trimmed by
`runtime::tag_id`, and the readout prints the canonical `#`.

**Red first:** run **50500912697** (branch head `1aca7db`): fmt `EXIT:0`;
`the_biome_tag_contract_matches_the_jars ... FAILED` (`left: 0 right: 8`) and
`the_biome_tag_readout_prints_membership ... FAILED` (`left: ""`), `test result: FAILED. 24 passed;
2 failed`; the e2e job was skipped by the `needs: ladder` gate.

**Green:** run **50529268118**, branch head `89de20f` (push-triggered, `ubuntu-24.04`). Ladder:
fmt `EXIT:0`; unit `test result: ok. 26 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0
warnings**. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **58,683 B**,
SHA-256 `d80b00fb06832a8a5d105da17ef02ab708bc4a3724c218e915f506c504eb3c33`, `CHECK_EXIT=0`,
`FITS_EXIT=0` (*7ec3f5b made for*); mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod`.
E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1` (`SELFTEST: the tag readout named a membership,
not an empty tag`, then `FAIL: SELFTEST: the inverted claims were false; the package answers real
values (selftest, must fail)`). The control leg answered `Unknown or incomplete command` for all
four probes.

**Green with the frame:** run **50530741600**, branch head `8b833d0` (push-triggered, `ubuntu-24.04`):
ladder and e2e success, the package again `BUILD_CMP=identical`, **58,683 B**, sha256 `d80b00fb...`
(the same bytes, redeployed); the main launch is `--offscreen` now and the tag leg printed
`frame: .../tag-chat.png 7dec80a6... 446354 B` before `PASS` + `EXIT:0` and the SELFTEST `EXIT:1`
(`SELFTEST: the tag readout named a membership, not an empty tag`). The frame was read-open:
`ports/_shared/evidence/the_bumblezone/visual-verdict.txt`.

**Intermediate attempts (not the TDD red, recorded honestly):** 50499123259 and 50502080208
(rustfmt on the new code), 50502609618 (clippy `dead_code`: the compiled tag mirror is test-only),
50503385890 (ladder and package green, e2e red on the `#` argument above).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 1 frame(s), sha256 8713eb4d6febdaf939a344945bf7114970ae0d1631393a1cf23e5e0f807d6360, verdict recorded (pass-visual: the chat HUD showed the three tag replies true/false/unknown biome as parsed; the default leg's own frame was 7dec80a6... before the SELFTEST leg overwrote the shared SHOT_DIR), PNGs deleted
CI: backend=github (push-triggered run 50529268118 on ubuntu-24.04, re-run with the offscreen frame as 50530741600; the dispatch route printed ROUTE_DECISION backend=github kind=full but admission was circuit-open from another agent's stalled queued run, so the branch push started the runs); single backend: no other backend tried

## Slice 0.1.8 - the hive_temple structure declaration, its biome tag and the regenerated temple

**Family:** one data-defined structure: `data/the_bumblezone/worldgen/structure/hive_temple.json` (its
Java type `the_bumblezone:generic_optimized_structure` registered as a Rust `StructureType`), its
`has_structure/hive_temple` biome tag, and the type's one piece.

**Gap line:** the coverage row `structures, recipes, loot, advancements, songs, custom data | not
ported (later slices)` and the tag census row for the 29 `has_structure` files.

**Decoder gate (measured in the pin checkout):** `horizon-mod-vocab/src/world/structure_type.rs`
declares `StructureType` (`find_generation_point`, `load_piece`, `after_place`) with `FoundStructure`,
`StructurePiece` (`bounding_box`, `post_process`, `add_additional_save_data`), `StructureRandom`,
`GenerationContext` (config, chunk, seed, sea level, min/max Y, random, base_height, noise_column,
noise_biome, column_has_valid_biome) and `PieceContext` (metadata, chunk box, random, state, set_block);
`parts/structures.rs` has `Registrar::register_structure_type`. The game reads a pack's
`data/<ns>/worldgen/structure/*.json` into the structures bundle (`horizon-client/src/mod_content.rs:2700`,
`horizon-world/src/worldgen/overrides.rs:38`) and resolves a mod `"type"` through
`mod_types::ModStructureTypes` (`worldgen/structure/mod_types.rs:65`, installed from the mods' declarations
at `game.rs:12495`). Verdict: **accepted**; this is carry + registrar glue.

**Carry (values only, zero jar bytes):** `tools/structure_contract.py` reads the jar's
`worldgen/structure/hive_temple.json`, its `.nbt` template census, its processor list and its biome tag
into `tools/structure_contract.json`: type `the_bumblezone:generic_optimized_structure`, start pool
`hive_temple`, size 6, max distance 80, biomes `#the_bumblezone:has_structure/hive_temple`, step
`surface_structures`, project `WORLD_SURFACE_WG`, terrain adaptation none, `ignore_waterlogging`, start
height absolute -8, no expansion hack; template **37x33x21**, **6,317** block instances (3,026 air, 1,693
beehive_beeswax, 1,244 carvable_wax states, 314 honey_block, 27 stained glass, 8 glistering honey
crystal, 5 honey cocoon; 5 block entities, 10 entities); three `pillar_processor` rows (red 16..=20,
orange 4..=8, yellow 1..=2, direction down). `tools/gen_structure_data.py` compiles it into
`src/structure_data.rs`; the two authored data files are our own bytes. Both `--check` gates are green.

**Not carried, with reasons:** the `.nbt` template (ARR art; the provenance gate forbids any jar byte -
the temple is regenerated in `runtime::hive_temple`); the `template_pool/hive_temple.json` (its only
element is that template); the `processor_list` (two Java processor types; the game refuses a list
holding an unknown type and every pool naming it - the pillar behaviour is Rust instead, with the jar's
ranges); the `spawn_overrides` (`the_bumblezone:honey_slime` is not ported); the
`structure_set/tiny_structures.json` entry (nine other uncarried structures in the set); the template's
mod blocks and entities.

**Change (product):** `src/lib.rs` registers `BzStructureType` under
`the_bumblezone:generic_optimized_structure`; it reads the structure config's own `start_height.absolute`
and `project_start_to_heightmap`, finds the surface height of the chunk, lays one `BzTemplePiece` and
seeds it from `context.random().next_long()`. The piece rebuilds `runtime::hive_temple` (13x13x5: a
honeycomb floor, honey walls with a two-high doorway, a honey roof, and one downward honeycomb pillar
under each of the ten stained-glass markers, its length drawn inside the jar's processor range from a
SplitMix64 stream) and saves `origin`, `seed` and its material name, which `load_piece` verifies. A new
`/the_bumblezone structure <structure:id>` readout prints the declaration and the game's tag-table row
for the nine carried biomes (`LevelRef::biome_in_tag`). Version **0.1.8**.

**In-game assertion (fail-capable):** `/the_bumblezone structure the_bumblezone:hive_temple` prints
`the_bumblezone:hive_temple structure: type the_bumblezone:generic_optimized_structure | start_pool
the_bumblezone:hive_temple | biomes #the_bumblezone:has_structure/hive_temple | size 6 | step
surface_structures | start_height absolute -8` and `#the_bumblezone:has_structure/hive_temple:
the_bumblezone:hive_pillar=true ... the_bumblezone:bumbling_beepartments=true (9 of 9)`;
`place structure the_bumblezone:hive_temple` answers `Generated structure ...` and the temple's floor,
wall, roof and red-marker pillar read back with `if block`; an unknown structure is refused; the
unmodded control answers `Unknown or incomplete command` and refuses the structure id with `There is no
structure with type`; `SELFTEST=1` (inverted: the structure id is unknown, the temple places nothing)
ends `EXIT:1`.

**Red first:** run **50543854385** (`test/github-actions-the_bumblezone` at `ca82800`): fmt `EXIT:0`;
`the_hive_temple_layout_is_deterministic_and_inside_its_box ... FAILED`,
`the_structure_contract_matches_the_jars ... FAILED`,
`the_structure_readout_prints_the_registered_row ... FAILED`,
`the_structure_tag_row_prints_the_games_membership ... FAILED`,
`the_temple_pillar_markers_become_downward_pillars ... FAILED`,
`test result: FAILED. 26 passed; 5 failed`; the e2e job was skipped by the `needs: ladder` gate.
(Intermediate attempts, not the TDD red, recorded honestly: 50542965315 rustfmt on the new code;
50544629427 rustfmt on `structure_line`; 50545651738 the pillar loop placed `length + 1` blocks (unit
`30 passed; 1 failed`); 50547707039 e2e red on the escaped-quote grep and measured `/place structure` in
the BZ level answering `command.failed`; 50549907499 e2e red on the same grep while the place, the floor
scan y=63 and the wall/roof/pillar reads all passed.)

**Green:** run **50550892079**, branch `test/github-actions-the_bumblezone` at
`e73ace7` (push-triggered, default `ubuntu-24.04` GitHub-hosted runner). Ladder:
fmt `EXIT:0`; unit `test result: ok. 31 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0
warnings**. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **67,468 B**, SHA-256
`ca9f5b932b96f8b28ea9d1351e5229359917bcdce629e869e9f2c86e1e84cdbb`, `cargo horizon-mod check`
`CHECK_EXIT=0`, `fits --build 7ec3f5b46c…` `FITS_EXIT=0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod`. E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`
(`SELFTEST: the structure id was registered, not unknown`, `SELFTEST: the temple placed blocks, not
nothing`, then `FAIL: SELFTEST: the inverted claims were false; the package answers real values
(selftest, must fail)`). The control leg answered `Unknown or incomplete command` for all five probes
and `There is no structure with type "the_bumblezone:hive_temple"` for the place.

**Measured pin limit (recorded, not a port defect):** in `the_bumblezone:the_bumblezone`,
`/place structure` answers `command.failed` (`An unexpected error occurred ...`):
`PlaceCommand.placeStructure` asks the level's structure locator, and the BZ level's generator is a mod
terrain with no vanilla stages (`ModLevel::Terrain` in `game/world/world_loading.rs`), so no locator is
set (`end.locator()` is `None`). The structure itself is registered and places in any level with a
vanilla pipeline (the Overworld leg above). A structure-generating BZ generator is the terrain slice's
business.

**Registry state:** `mods/the_bumblezone.toml` on `main` is blob
`28052ab9f17a679154079b62b1668d1f7ba1c942` (0.1.0-0.1.2); open PR **#2869**
(`Update the_bumblezone 0.1.7`, branch `submit/the_bumblezone-0.1.3`, `mergedAt: null`) is the retained
request. Nothing was published or opened here.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 3 frame(s), sha256 b746e45b80f0af09408e6a2249aa3d209eea3eea8fb60273691817da8166c097 c70fce876e33354b0000bd7c54e7a6afc7adb677afcbd96e2f2027f98684ef7f a6cce0e2d15712a720093885867b69a7cb3f927dacfd80042aaede29b10e9b40, verdict recorded (pass-visual: the tag baseline showed the decoded spawner reply, the tag frame the three tag replies true/false/unknown biome, and the structure frame the 9-of-9 tag row plus the unknown-structure refusal, each as parsed in e2e-human.log; file ports/_shared/evidence/the_bumblezone/visual-verdict-50550892079.txt), PNGs deleted
CI: backend=github (ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04 on run 50547707039; the green 50550892079 was push-triggered on ubuntu-24.04 after the queue backlog refused a dispatch); single backend: no other backend tried

## Slice 0.1.9 - the tiny_structures' other nine and the cave room's own type

**Family:** the remaining structures of the jar's `tiny_structures` set (the nine besides
`hive_temple`: `pirate_ship`, `bee_house`, `cannon_range`, `dance_floor`, `honey_fountain`,
`honey_slime_ranch`, `ice_monolith`, `stinger_spear_shrine`, `candle_parkour`) and
`honey_cave_room`, the one structure on a second Java type
(`the_bumblezone:honey_cave_room`), with their `has_structure` biome tags and one regenerated
layout each.

**Gap line:** the coverage row `the jar's hive_temple.nbt template, its pool and Java
processors | not carried` plus the tag census row (`28 remaining has_structure/ biome tags`;
eleven carried now, 17 left).

**Tier fit:** `deep` (worldgen) - the same carry + registrar shape proved in 0.1.8: one
structure declaration, its tag, and a regenerated template per structure.

**Carry (values only, zero jar bytes):** `tools/structure_contract.py` censuses all eleven
carried structures: each declaration's fields, its start pool's template list, the primary
template's measured census (size, blocks, air, entities, palette) and its `has_structure` tag
values. `tools/gen_structure_data.py` compiles them into `src/structure_data.rs` (11 rows,
11 tags, the three pillar rows) and writes the authored 26.3 declarations and tags. Both
`--check` gates are green; `check_provenance.py` stays at **0** jar-derived asset bytes.

**Not carried, with reasons:** every `.nbt` template (ARR art - each layout is regenerated
in pure Rust from the census); the template pools (each names only the templates); the Java
processors (the game refuses a list holding an unknown type); the `spawn_overrides`
(`the_bumblezone:honey_slime`, `:beehemoth` are not ported); the `structure_set` files (the
structures place only by `/place` - the BZ generator has no structure stages); the
`valid_biome_radius_check` custom key (recorded, no game decoder).

**Change (product):** `src/runtime.rs` gains `BlockKind`, `StructureBlock`, `LayoutShape`,
`LayoutSpec`, the ten regenerated layouts in `LAYOUTS` and `regenerated(id, origin, seed)`,
plus `structure_id_for_pool`, `structure_id`, `structure_template_size` and
`structure_project_heightmap`. `src/lib.rs` registers `BzStructureType` under both Java type
ids, selects the layout from the carried declaration's `start_pool`, and saves the structure
id with the piece. `/the_bumblezone structure <id>` answers every carried row. Version
**0.1.9**.

**A defect found in game and fixed:** the start height. `json_to_tag` stores a JSON integer
as the narrowest NBT integer (`integer_tag`: byte, then short, then int), so
`start_height.absolute` arrives as `Tag::Byte` - but `config_absolute_start_height` matched
only `Tag::Int` and fell back to 0. The 0.1.8 temple was therefore placed at the bare surface
height, not `surface - 8`; its e2e assertions were all relative to the scanned floor, so none
could see it. The ship leg exposed it (its mast bottom read 7, not 41): the harness now
asserts the mast bottom is 41, and the fixed read accepts every integer tag. A second defect
was in this slice's own generator: it prefixed `#` to a `biomes` value the jar already writes
with one, so every authored declaration read `##the_bumblezone:...`; the generator and the
contract check were both fixed and the files regenerated.

**In-game assertion (fail-capable):** `place structure the_bumblezone:pirate_ship 40 8 40`
answers `Generated structure "the_bumblezone:pirate_ship" at 40, 8, 40`; the mast run is
found by scanning the rel [6, *, 14] column for `minecraft:oak_log` and its bottom is
asserted at y 41 (origin 34 + rel 7, proving the absolute start height); the deck at
38 39 38 reads `minecraft:honey_block` and the hull at 32 35 32 `minecraft:honeycomb_block`;
`place structure the_bumblezone:honey_cave_room 40 8 40` answers `Generated structure`, and
its wall at 32 15 32 and ceiling at 40 28 40 read back; `/the_bumblezone structure
the_bumblezone:pirate_ship` prints its declaration and `#the_bumblezone:has_structure/
pirate_ship: ... (9 of 9)`; `... honey_cave_room` prints its own type's declaration and
`(9 of 9)`; the unmodded control refuses both ids with `There is no structure with type`
and all five readout probes with `Unknown or incomplete command`; `SELFTEST=1` ends
`EXIT:1`.

**Red first:** run **50729027209** (`test/github-actions-the_bumblezone` at `135727e`):
fmt `EXIT:0`; exactly the three new tests failed
(`the_regenerated_layouts_are_deterministic_and_inside_their_box`,
`the_structure_contract_matches_the_jars`,
`the_structure_readout_prints_the_registered_row`); `test result: FAILED. 29 passed;
3 failed` `EXIT:101`; the e2e job was skipped by the `needs: ladder` gate.

**Green:** run **50749754578**, branch `test/github-actions-the_bumblezone` at `7065b95`
(push-triggered, default `ubuntu-24.04` GitHub-hosted runner). Ladder: fmt `EXIT:0`; unit
`test result: ok. 32 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0
warnings**. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **81,526 B**,
SHA-256 `ac548ca60e3583354232f0e58103d64f4c2c362f9f2df33bcec0ed6e5cd59619`, `CHECK_EXIT=0`,
`FITS_EXIT=0` (*7ec3f5b made for*); mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=4`). E2E `PASS` +
`EXIT:0`; inverted `SELFTEST` `EXIT:1` (every inverted claim echoed, then `FAIL: SELFTEST:
the inverted claims were false; the package answers real values (selftest, must fail)`).
The control leg refused both structure ids and all five readout probes. Intermediate
attempts (not the green, recorded honestly): 50735011971 (clippy: five lints),
50736510362 (e2e: the start-height defect), 50741123909 (e2e: the same, scanned),
50746486031 (e2e: the control probe count overflowed `ctl messages 10`).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 4 frame(s), sha256 daf3f56542f92ee1febb9bb0a59c09614786d4d1a9ccaaaf41483027d01b38b7 c7ebee11bb753cadf360d78d190ebf2d93eed7f18626db24cb4a84fe80c0e9d8 4b6348f60f181c0b7cd910454ab8edebe78e72baf18c030d26250cfa67e83c20 41fd254dbfbe1e5de92029c2076cea814ad9b3a4316fed4b1387f5bc217789f1, verdict recorded (pass-visual: the tag frames showed the three tag replies true/false/unknown biome and the decoded spawner tail; the ship/structure frames showed the cave room tag row with (9 of 9), each as parsed in e2e-human.log; file ports/_shared/evidence/the_bumblezone/visual-verdict-50749754578.txt), PNGs deleted
CI: backend=github (ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04; push-triggered run 50749754578); single backend: no other backend tried

## Slice 0.1.10 - the other 22 structure declarations and the last 17 tags

**Family:** the remaining 22 declarations of the jar's 33 structure files
(`ancient_hoops`, `ancient_shrine`, `battle_cubes`, `bumbling_beepartments`,
`cell_maze`, `cherry_veteran_tree`, `gazebuzz_cluster`, `goliath_honey_fountain`,
`hanging_garden`, `honitel`, `mite_fortress`, `overgrown_flower`, `phantasm_aviary`,
`pollinated_stream`, the six `sempiternal_sanctum_*`, `subway`, `throne_pillar`) and
the remaining 17 unique `has_structure` biome tags: 33 declarations on 28 tags,
because the six sanctums share `has_structure/sempiternal_sanctums`.

**Gap line:** the coverage row `structures (11 of 33 carried) ... | partial (0.1.9)`
and the tag census row `... and 17 remaining has_structure/ biome tags`.

**Tier fit:** `deep` (worldgen) - the same carry + registrar shape proved in
0.1.8/0.1.9: every declaration on one of the two already registered Java type
ids, its tag, and a regenerated layout inside its primary template's measured box.

**Carry (values only, zero jar bytes):** `tools/structure_contract.py` now reads
its id list from the jar itself (33 declarations, never from a mod name), takes
each tag from the declaration's own `biomes` value (so the six sanctums map to one
tag), and records `start_height` verbatim - absolute, or the uniform
`min_inclusive`/`max_inclusive` object (`pollinated_stream` 52..=65 is the only
uniform one). `tools/gen_structure_data.py` emits one `StructureRow` per
declaration with `StartHeight::{Absolute, Uniform}`, and one `HAS_STRUCTURE_TAGS`
row per unique tag (28). Both `--check` gates are green;
`check_provenance.py` stays at **0** jar-derived asset bytes.

**A defect found and fixed in the tool:** the 0.1.9 `structure_contract.py`
assumed every structure's tag file was named after the structure
(`has_structure/<short>.json`) and that `start_height` always carried an
`absolute` key. The six sanctums share one tag and `pollinated_stream` is
uniform, so the first read crashed (`KeyError: 'absolute'`) and the tag read
missed the shared file. Fixed to read the declaration's own `biomes` and the
whole `start_height` object; the contract check now covers all 33.

**Not carried, with reasons:** every `.nbt` template (ARR art - each layout is
regenerated in pure Rust from the census); the template pools (they name only
templates); the Java processor lists (the game refuses a list holding an unknown
type); the `spawn_overrides` (`the_bumblezone:honey_slime`/`:beehemoth` are not
ported); the structure sets (the BZ generator has no structure stages).

**Change (product):** `src/runtime.rs` gains four layout families
(`LayoutShape::{Tower, Maze, Grove, Arena}`) and 22 `LAYOUTS` rows, one per new
declaration; `structure_line` prints `start_height absolute N` or
`start_height uniform min..=max`. `src/lib.rs` reads the config's
`start_height` as an owned `StartHeight` and samples a uniform range with the
start's own `StructureRandom` (`next_int_bound`, vanilla's `HeightProvider.sample`).
Version **0.1.10**.

**In-game assertion (fail-capable):** `place structure the_bumblezone:cell_maze 8 8 8`
answers `Generated structure "the_bumblezone:cell_maze" at 8, 8, 8`; `ctl block` over
the column [0, y, 0] from y 40 finds the maze's perimeter wall at **41**
(`{"block":"minecraft:polished_blackstone_bricks","loaded":true,"pos":[0,41,0],...}`)
- rel y 1 over the declaration's absolute start height 40, so the start height is
proved, not assumed; `/the_bumblezone structure the_bumblezone:cell_maze` prints
`the_bumblezone:cell_maze structure: type the_bumblezone:generic_optimized_structure |
start_pool the_bumblezone:cell_maze/start_pool | biomes
#the_bumblezone:has_structure/cell_maze | size 7 | step surface_structures |
start_height absolute 40` and `#the_bumblezone:has_structure/cell_maze:
the_bumblezone:hive_pillar=true the_bumblezone:hive_wall=true
the_bumblezone:pollinated_fields=true the_bumblezone:pollinated_pillar=true
the_bumblezone:sugar_water_floor=false the_bumblezone:crystal_canyon=false
the_bumblezone:floral_meadow=true the_bumblezone:howling_constructs=false
the_bumblezone:bumbling_beepartments=false (9 of 9)`; the unmodded control refuses
the id with `There is no structure with type "the_bumblezone:cell_maze"` and all five
readout probes with `Unknown or incomplete command`; `SELFTEST=1` ends `EXIT:1`
(`SELFTEST: the maze id was registered, not unknown`; `SELFTEST: the maze placed
blocks, not nothing`; then `FAIL: SELFTEST: the inverted claims were false; ...`).

**Red first:** run **50781130215** (`test/github-actions-the_bumblezone` at
`c989422`): fmt `EXIT:0`; exactly the two new tests failed -
`a_uniform_start_height_keeps_both_bounds` and
`the_full_structure_contract_matches_the_jar` - `test result: FAILED. 32 passed;
2 failed` `EXIT:101`; the e2e job was skipped by the `needs: ladder` gate.
Intermediate attempts (not the TDD red, recorded honestly): 50762588050 and
50784026830, both red on `cargo fmt --check` (a long closure line, then the arena
tuple array).

**Green:** run **50787403436**, branch `test/github-actions-the_bumblezone` at
`3a0f590` (push-triggered, default `ubuntu-24.04` GitHub-hosted runner). Ladder:
fmt `EXIT:0`; unit `test result: ok. 34 passed; 0 failed` `EXIT:0`; clippy
`-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds byte-identical**
(`BUILD_CMP=identical`), **99,875 B**, SHA-256
`879ee0d143004f1325ac8c59f023b5c199d952cd8fa1c34628d9bd8fe07d5ed5`, `cargo
horizon-mod check` `CHECK_EXIT=0`, `fits --build 7ec3f5b46c…` -> *7ec3f5b made
for* `FITS_EXIT=0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS run=50787403436
mod=the_bumblezone frames=5`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST`
`EXIT:1`.

**Registry state:** `mods/the_bumblezone.toml` on `main` is blob
`77eb10d120979d0c3961c3639fd19550b4e32edd` (6,423 B) carrying 0.1.0-0.1.2 and
0.1.6-0.1.8; no open PR for the id at this gate. Nothing was published or opened
here.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 5 frame(s), sha256 9fa595bc181350bf0ad94076ca2d3453e8968408b321472931c0f05fc8309404 41f6f04c19d1362a2dd77bc73b28c1f938dea7efb2b9a9775f113ad1b058c90a 1d6b325f32d43d46e7f0485041a0dd839efb5f241c929d9c73fd66ae12cccd11 a4ed69ed643237c3ad35a2270c544d20a9335155f35a1b356b7e82293e6092a6 636874b6db30dbcf15a4ae141e5936cf151e8919bb7afc3ab6069a2a26d1b1ca, verdict recorded (pass-visual: the tag frames show the three tag replies true/false/unknown biome and the decoded spawner tail, the maze frame shows the cell_maze declaration tail `start_height absolute 40` and the full 9-of-9 tag row, each as parsed in e2e-human.log; file ports/_shared/evidence/the_bumblezone/visual-verdict-50787403436.txt), PNGs deleted
CI: backend=github (push-triggered run 50787403436 on ubuntu-24.04; the route command printed ROUTE_DECISION backend=github kind=full as the GH queued fallback with a 39-run backlog); single backend: no other backend tried

## Next slice (proposed after 0.1.10) - the remaining layout families placed in game

**Family:** in-game placement coverage of the layout families no leg has placed
yet: the Tower family on `sempiternal_sanctum_blue`, the Grove family on
`cherry_veteran_tree`, and the Arena family on `ancient_hoops` (the maze already
places). Every one of the 33 declarations is also read through
`/the_bumblezone structure <id>`, so no carried row stays unread.

**Gap line:** the 0.1.10 section proves one new layout family in game while
`LAYOUTS` now has 32 rows; the 0.1.9 pattern placed only 2 of its 10.

**Tier fit:** `deep` worldgen, harness-only (no package byte change unless a
defect is found): the same `place structure` + `ctl block` leg that proved the
maze, one probe per family.

**Concrete `ctl` assertion:** `place structure the_bumblezone:sempiternal_sanctum_blue 8 8 8`
answers `Generated structure`, and `ctl block 0 75 0` reads
`minecraft:blue_concrete` (the tower's perimeter shell at rel y 1 over the
absolute start height 74); `place structure the_bumblezone:cherry_veteran_tree 8 8 8`
then `ctl block 12 42 12` reads `minecraft:cherry_log` (the trunk at rel y 1 over
the start height 41); `place structure the_bumblezone:ancient_hoops 8 8 8` then
`ctl block 1 39 0` reads `minecraft:polished_blackstone` (the yard wall at rel y 1
over the start height 38); the unmodded control refuses all three ids with
`There is no structure with type`, and `SELFTEST=1` ends `EXIT:1`.

## Top-up dispatch 2026-12-21 - the tower, grove and arena layout families placed in game (harness-only, no new version)

**Family:** in-game placement coverage of the last three layout families no leg
had placed: the Tower family on `sempiternal_sanctum_blue`, the Grove family on
`cherry_veteran_tree` and the Arena family on `ancient_hoops` (the maze already
placed in 0.1.10). Harness-only: `tools/e2e.sh` gains the three legs, their
server-side column scans, the control refusals, the inverted SELFTEST claims and
one offscreen frame; no package byte changed.

**Gap line:** this file's `## Next slice (proposed after 0.1.10)` - the 0.1.10
section proved one new layout family in game while `LAYOUTS` has 32 rows.

**Tier fit:** `deep` worldgen, harness-only: the same `place structure` +
`ctl block` leg that proved the maze, one probe per family, each corroborated by
a server-side `if block` scan of the column.

**Expected values re-derived from the product, not the note:**
`src/structure_data.rs` carries sempiternal_sanctum_blue absolute 74 box
[63, 74, 63], cherry_veteran_tree absolute 41 box [25, 22, 25] and
ancient_hoops absolute 38 box [9, 20, 5], all with no heightmap projection, so a
`/place structure <id> 8 8 8` start at chunk (0,0) has origin [0, <start>, 0].
The layout builders in `src/runtime.rs` then write the tower perimeter at rel
[0, 1, 0], the grove trunk at the box centre [12, 1, 12] and the arena yard wall
at rel [1, 1, 0] - hence [0, 75, 0] blue_concrete, [12, 42, 12] cherry_log and
[1, 39, 0] polished_blackstone.

**Red first:** run **50802424926** (push-triggered, branch at 1599668): the ladder
was green (`fmt EXIT:0`, unit ok, clippy ok, package `BUILD_CMP=identical`
99,875 B sha 879ee0d1) and the e2e job failed on the new assertion:
`FAIL: the sanctum's perimeter shell is not blue_concrete at [0,75,0] (origin 74 + rel 1): {"block":"minecraft:air","loaded":true,"pos":[0,75,0],"state":"minecraft:air"}`.

**Root cause (measured, not guessed):** `ctl block` reads the **client** level
(`horizon-client/src/game/runtime/agent/mod.rs:393 block_json -> self.world`),
while `if block` runs on the server level. A 58k-block sanctum place reaches the
client over several ticks, so the immediate read raced the sync. Run
**50811774693**'s diagnostics prove the tower is at origin 74: `[0,74,0]` =
honeycomb_block (its floor), `[31,75,31]` = honey_block (its shaft), and the
server-side scan finds blue_concrete at y=75 in column [0,*,0] while the
same-moment client read still said air. Harness fix: `settled_block`, a bounded
condition wait that re-reads the client world until it shows the expected block
(the same reason the temple glass leg waits after setblock). No product byte
changed.

**A second harness defect found and fixed:** the first run with the readout
probes (run **50821616612**) was green on all three placements - `sanctum shell
at [0,75,0]: {"block":"minecraft:blue_concrete",...}; first blue_concrete in
column [0,*,0]: 75`, `tree trunk at [12,42,12]:
{"block":"minecraft:cherry_log",...}; first cherry_log ...: 42`, `hoops wall at
[1,39,0]: {"block":"minecraft:polished_blackstone",...}; first
polished_blackstone ...: 39` - and then failed in the older hive_temple readout
leg: its readiness marker (`structure: type the_bumblezone:generic_optimized_structure`)
is generic, and the new probes' declaration lines satisfied it before the
hive_temple reply arrived (`FAIL: the structure readout did not print the jar's
declaration: #the_bumblezone:has_structure/ancient_hoops: ...`). The readout
probes were moved after every older readout leg and their own markers made
specific (`<id> structure: type`).

**Green:** run **50830501494**, branch head **5546b28** (push-triggered,
default `ubuntu-24.04` GitHub-hosted runner). Ladder: fmt `EXIT:0`; unit
`test result: ok. 34 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`,
**0 warnings**. Package duty: **two builds byte-identical**
(`BUILD_CMP=identical`), **99,875 B**, SHA-256
`879ee0d143004f1325ac8c59f023b5c199d952cd8fa1c34628d9bd8fe07d5ed5` (the delivered
bytes), `CHECK_EXIT=0`, `FITS_EXIT=0` (*7ec3f5b made for*). E2E `PASS` +
`EXIT:0`; inverted `SELFTEST` `EXIT:1`
(`FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)`),
including the three new inverted claims (`the tower id was registered, not
unknown`, `the tower placed blocks, not nothing`, and the grove/arena pairs).
The control leg refused all six structure ids with `There is no structure with
type` and all five readout probes with `Unknown or incomplete command`.

**In-game lines (mirrored `e2e-human.log`):**
- `sanctum shell at [0,75,0]: {"block":"minecraft:blue_concrete","loaded":true,"pos":[0,75,0],"state":"minecraft:blue_concrete"}; first blue_concrete in column [0,*,0]: 75`
- `tree trunk at [12,42,12]: {"block":"minecraft:cherry_log","loaded":true,"pos":[12,42,12],"state":"minecraft:cherry_log[axis=y]"}; first cherry_log in column [12,*,12]: 42`
- `hoops wall at [1,39,0]: {"block":"minecraft:polished_blackstone","loaded":true,"pos":[1,39,0],"state":"minecraft:polished_blackstone"}; first polished_blackstone in column [1,*,0]: 39`

**No version:** harness-only result. The runner rebuilt the delivered package
byte-identically, so the manifest and package stay **0.1.10**; the registry
`main` entry (blob 77eb10d1, 0.1.0-0.1.2 and 0.1.6-0.1.8) and open PR **#3488**
(`Update the_bumblezone 0.1.9`, branch `submit/the_bumblezone-0.1.9`) are
unchanged by this slice. Nothing was published or opened here.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 6 frame(s), sha256 356bace047cf6bfcfcbc5b88369ebe0e545d3d30460e3b4bce0e5d70a045f22f ab0cb05684cb02eafddeca270c83ac6c4a8a09c85c7731ccd4e674cc518d514b 3b6a96c4b28dda3df7534710fd1434b27c83adfab63c28536749c5636cea87c4 b640f3cea01204f53b7069c41a6dacacef82d599f6d864d9080d690fa24d58ac 8423bb8e11f9e331fa1f43194db603a436e99a0d592ffd2fa16d7d9f4d32f782 95ad9ccb35cdc5e56ccf10c03e06e825859d30a41344069513f415645d92bc67, verdict recorded (pass-visual: the tag frame shows the three tag replies true/false/unknown biome and the decoded spawner tail, the maze and layouts frames show the cell_maze and ancient_hoops 9-of-9 tag rows, the baseline shows the decoded hive_pillar table; the ship and structure frames show the maze row only because the chat HUD lagged their own probes - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-50830501494.txt), PNGs deleted
CI: backend=github (push-triggered run 50830501494 on ubuntu-24.04; the route command printed ROUTE_BACKEND=github kind=full as the GH queued fallback - circuit-open from a queue-stalled run and a 59-run backlog - so the branch push started the run); single backend: no other backend tried

## Slice 0.1.11 - the chunk generator's first terrain layer (the y-only `final_density` skeleton)

**Family:** the Bumblezone chunk generator's terrain - the deep-slice gap carried since
0.1.0 ("the Java `BzChunkGenerator` terrain layers are not ported, so the generator still
leaves the chunk as air"). This slice takes the first layer: the y-only skeleton of the jar's
`final_density` - `floor_final + ceiling_final + coast + max(floor, ceiling)` clamped to the
jar's `[-0.0825, 0.05]` - with the two noises and the Java `biome_function` deferred to their
own layers. No upstream Java code was read for it: the terms are the mod's own density-function
JSONs, read as values.

**Gap line:** the coverage row `the_bumblezone:chunk_generator id | registered | ... terrain
shaping not ported (deep slice)` and the deep-slice gap paragraph in this file.

**Tier fit:** `deep` worldgen - `ChunkGenerator::build_terrain` over `ChunkAccess`, carried
values from the jar's noise settings, no new registrar.

**Carry (values only, zero jar bytes):** `tools/terrain_contract.py` reads
`bz_noise_settings.json` (noise block `min_y 0`/`height 256`, `default_block`
`minecraft:honeycomb_block`, `default_fluid`, `sea_level 40`), `final_density.json` (the clamp
bounds and the summed terms) and the six density functions; the snapshot
`tools/terrain_contract.json` records the five gradients, the clamp, the noise block and the
deferred terms (the two noises with their octave configs, the Java `biome_function`).
`--check` re-reads the jar and `src/runtime.rs`: `OK snapshot/jar agree on 13 terrain keys;
src/runtime.rs carries the same gradients and clamp (note kept)`.

**Change (product):** `src/runtime.rs` gains `Gradient` (`y_clamped_gradient` sampling with
the declared clamp), the `FLOOR_FINAL`/`CEILING_FINAL`/`COAST`/`FLOOR`/`CEILING` constants,
`FINAL_DENSITY_MIN`/`MAX`, `TERRAIN_MIN_Y`/`TERRAIN_HEIGHT`/`TERRAIN_DEFAULT_BLOCK`,
`final_density_y_only`, `floor_top` (41) and `floor_solid`; `src/lib.rs`'s `BzChunkGenerator`
resolves the default block once and its `build_terrain` writes it from the dimension's
`min_y` to the last solid y. `horizon-mod.toml` / `Cargo.toml` -> **0.1.11**, README section.
No data or asset file changed.

**In-game assertion (fail-capable):** in `the_bumblezone:the_bumblezone` the server column
`[0,40..43,0]` reads two `minecraft:honeycomb_block` with the topmost at y 41, `ctl block
[0,41,0]` reads the floor block and `[0,42,0]` air; the unmodded control refuses the
dimension; `SELFTEST=1` (inverted: the column is air) ends `EXIT:1`.

**Red first:** run **50855815972** (`test/github-actions-the_bumblezone`): fmt `EXIT:0`; exactly
the two new density tests failed - `the_y_only_density_matches_the_jars_density_functions`
(`left: 0.6 right: 0.05`) and `the_floor_ends_where_the_jars_first_air_starts` (`left: 24
right: 41`) - `test result: FAILED. 36 passed; 2 failed` `EXIT:101`; the e2e job was skipped
by the `needs: ladder` gate.

**Intermediate attempts (not the TDD red, recorded honestly):** 50850400578 and 50857347203
red on `cargo fmt --check` (the gradient tuple); 50932009266 cancelled after review found
`settled_block`/`find_block_y` defined *after* their first use in the floor leg (bash would
have answered `command not found`), fixed by moving them beside `ctl()`; 50932729381 the same
fmt diff again after an edit reverted it.

**Green:** run **50937219159**, branch `test/github-actions-the_bumblezone` at `40301917`
(workflow_dispatch on the default `ubuntu-24.04` GitHub-hosted runner). Ladder: fmt `EXIT:0`;
unit `test result: ok. 38 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0
warnings**. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **102,869 B**,
SHA-256 `9ed5267c28f369200858e90c2cfdafefd89d790dad7156f97b71b53a66a34f9b`, `cargo horizon-mod
check` `CHECK_EXIT=0`, `fits --build 7ec3f5b46c…` -> *7ec3f5b made for* `FITS_EXIT=0`; mirrored
and deployed to `ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS run=50937219159
mod=the_bumblezone frames=8`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`
(`SELFTEST: the floor wrote its block, not air`, then `FAIL: SELFTEST: the inverted claims
were false; the package answers real values (selftest, must fail)`).

**In-game lines (mirrored `e2e-human.log`):**
- `server probe [0,41,0]: {"chat":["[Player36179] BZ_FLOOR_SOLID"],"ok":true}` and `[0,42,0]: BZ_FLOOR_AIR_ABOVE`
- `floor column [0,40..43,0] (server): {"blocks":[[0,40,0,"minecraft:honeycomb_block"],[0,41,0,"minecraft:honeycomb_block"]],"counts":{"minecraft:honeycomb_block":2},...}`
- `floor [0,41,0] (client): {"block":"minecraft:honeycomb_block","loaded":true,...}`; `above the floor [0,42,0] (client): {"block":"minecraft:air",...}`
- `enter the_bumblezone:the_bumblezone: {"chat":["Teleported Player36179 to 8.500000, 100.000000, 8.500000"],"ok":true}`; `leave to minecraft:overworld: ... 20.500000, 66.000000, -1.500000`
- SELFTEST leg: `SELFTEST: the floor wrote its block, not air` then the final `FAIL` + `EXIT:1`.

**Registry state (re-measured at the gate):** `mods/the_bumblezone.toml` on `main` is blob
`77eb10d120979d0c3961c3639fd19550b4e32edd` (6,423 B) carrying 0.1.0-0.1.2 and 0.1.6-0.1.8; open
PR **#3488** (`Update the_bumblezone 0.1.10`, branch `submit/the_bumblezone-0.1.9`,
`mergedAt: null`) is the retained request, so 0.1.11 is neither on `main` nor carried by an
open PR. Nothing was published or opened here. `licence-gate.py` exit 0; `dispatch-gate.py`
exit 6 (OURS on `main` -> an Update, never an Add).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 8 frame(s), sha256 62283f6476b033e6cfc29142a35b5ac14c2aa90dfb884da49226570f87e3165d 52c4ee3dd023c9f470966df1351e905b05101cd98de4594869aad93bc412552e 090c0ec0887cd3662e1f0a00d66cdef7705436e9b34a29ff2603d654816c16fa c35385f947e0b82713342ccf2d0d14aa4a85bb69f354f843824e337a87fd79b0 9fe1594cad36da057a76deb28e27abeac519a8f695ce1ee3b3ea161231c02766 60ea27c66b31ae6cad866bdd080c501ae4745e72bd3b846ce60d179865d193f9 8b183568502780a2d5f930bf8486df6df21a9ec985b8e4082e538447491d7153 2893b15b4620ff7dcb587065e35f3d337cfff3ea2c506debfe2bf5b40f83b3ef, verdict recorded (pass-visual: the floor frames show BZ_FLOOR_SOLID/AIR_ABOVE and the new BZ_FLOOR y41/y42 chat line under the Bumblezone sky; the tag frames show the tag replies true/false/unknown biome and the decoded spawner tail; the maze and layouts frames show the cell_maze and ancient_hoops 9-of-9 rows; the ship/structure frames lagged their own probes and show the maze row - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-50937219159.txt), PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04; the dispatch admission was circuit-open from another agent's queue-stalled run, so the run was started by a manual `gh workflow run test-pipeline.yml --ref test/github-actions-the_bumblezone`); single backend: no other backend tried

## Slice 0.1.12 - the terrain skeleton's ceiling slab

**Family:** the second solid run of the y-only `final_density` skeleton - the ceiling slab,
positive from y 231 through the top of the noise block (y 255): `ceiling_final` climbs from
-0.35 at y 230 and `ceiling` dominates the `max` there, so the sum crosses zero one block
above 230. 0.1.11 deliberately wrote only the first run (it stopped at the first non-positive y).

**Gap line:** the 0.1.11 record's **Gaps** paragraph (`the ceiling slab (the second solid run
of the same skeleton, above y ~231)`) and `tools/terrain_contract.json`'s `deferred` block
(the ceiling gradient was already carried; the slab was the unwritten half).

**Tier fit:** `deep` worldgen - the same `build_terrain` shape as 0.1.11: a second contiguous
run over the same carried density, no new registrar and no new data.

**Carry:** unchanged - `tools/terrain_contract.py --check` still reads the same 13 terrain
keys from the jar and `src/runtime.rs` (`OK snapshot/jar agree on 13 terrain keys;
src/runtime.rs carries the same gradients and clamp (note kept)`).

**Change (product):** `src/runtime.rs` gains `ceiling_bottom` (231: the first y of the run
that reaches the top, scanned down from y 255 while `final_density_y_only(y) > 0.0`),
`ceiling_solid` and `terrain_solid` (floor or ceiling), plus the unit test
`the_ceiling_starts_where_the_skeleton_turns_positive_again` (the boundary re-derived by
hand: y 230 = -1.65/29 = -0.05689655172413793, y 231 = 5.625/145 = 0.03879310344827586).
`src/lib.rs`'s `build_terrain` now writes every `terrain_solid` y of the chunk column (the
generator field is renamed `default_block`; it is no longer only the floor) instead of
stopping at `floor_top`. `horizon-mod.toml`/`Cargo.toml` -> **0.1.12**, README section.
No data or asset file changed.

**In-game assertion (fail-capable):** in `the_bumblezone:the_bumblezone` the server column
`[0,229..232,0]` holds exactly honeycomb_block at 231 and 232, the server column
`[0,254..255,0]` holds the top two blocks, `ctl block 0 250 0` reads
`minecraft:honeycomb_block` and `0 230 0` reads `minecraft:air`; the unmodded control
refuses the dimension; `SELFTEST=1` (inverted: the ceiling column is air) ends `EXIT:1`.

**Red first:** run **50951902732** (`test/github-actions-the_bumblezone` at `17069c5`):
fmt `EXIT:0`; exactly the new test failed -
`the_ceiling_starts_where_the_skeleton_turns_positive_again` (`left: 0 right: 231`) -
`test result: FAILED. 38 passed; 1 failed` `EXIT:101`; the e2e job was skipped by the
`needs: ladder` gate.

**Intermediate attempts (not the TDD red, recorded honestly):** 50950206181 red on
`cargo fmt --check` (the two long `assert!`s); 50958498054 red on clippy
`doc_lazy_continuation` (the new generator doc comment read as a list).

**Green:** run **50963093899**, branch `test/github-actions-the_bumblezone` at `7cfc705`
(push-triggered, default `ubuntu-24.04` GitHub-hosted runner). Ladder: fmt `EXIT:0`;
unit `test result: ok. 39 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`,
**0 warnings**. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`),
**103,968 B**, SHA-256 `cb14c8c42be9a238a61e506897c669861b0e7c3de2261870444546d515500efc`,
`CHECK_EXIT=0`, `FITS_EXIT=0` (*7ec3f5b made for*); mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS run=50963093899
mod=the_bumblezone frames=10`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`
(`SELFTEST: the ceiling wrote its block, not air`, then `FAIL: SELFTEST: the inverted
claims were false; the package answers real values (selftest, must fail)`).

**In-game lines (mirrored `e2e-human.log`):**
- `server probe [0,250,0]: {"chat":["[Player90779] BZ_CEILING_SOLID"],"ok":true}` and `[0,230,0]: ... BZ_CEILING_AIR_BELOW`
- `ceiling column [0,229..232,0] (server): {"blocks":[[0,231,0,"minecraft:honeycomb_block"],[0,232,0,"minecraft:honeycomb_block"]],"counts":{"minecraft:honeycomb_block":2},...}`
- `ceiling top [0,254..255,0] (server): {"blocks":[[0,254,0,"minecraft:honeycomb_block"],[0,255,0,"minecraft:honeycomb_block"]],"counts":{"minecraft:honeycomb_block":2},...}`
- `ceiling [0,250,0] (client): {"block":"minecraft:honeycomb_block","loaded":true,...}`; `below the ceiling [0,230,0] (client): {"block":"minecraft:air",...}`

**Registry state (re-measured this dispatch):** `mods/the_bumblezone.toml` on `main` is now
blob `a844a7ca12ad22d76e5115aabff7a96572ae6eec` (8,480 B) carrying 0.1.0-0.1.2 and
0.1.6-0.1.10; PR **#3488** (`Update the_bumblezone 0.1.10`) **merged
2026-12-22T02:25:52Z** while this slice ran, so the previously retained request is closed
history. 0.1.11 (delivered 102,869 B `9ed5267c…`, queued for append to #3488) is not on
`main` and can no longer be appended to the merged PR - it needs a fresh branch/PR, and
0.1.12 supersedes it in order. Nothing was published or opened here.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 10 frame(s), sha256 dc65eecec3df6c1fdfeb03c38e8356a5df40e586d3c01b6eea544126def8e14b 1f91f084168b0e77c61f21fa55e40b777eff96e4d689db9b24c22bd3414c66e0 6a12c5a84b4f59980dcf3f02cb5090e47a4303bac3f29b0202b807cfddd33798 51098dd23ef3e462b93c8781b9e5719f9ed302fe072c341f1cefc65bb5dac473 235e953e27e28b76643b3471b8fa8dab6cc18cfe7c0aee70e5eb5c930c5eb147 38d58e6916f65215bb9773737ddf3983d58e3d168e652dfeacb0445a190ce26f 508b04f6c2d0c10a018dc65b915a639cc6ab2f910604f381ca12d697c8d55efa 5ffe7f4e53e642b8bc58d352c01367b6e7308bd766be42f3715ee286b5430a56 fa4e8b3b13675541842a79e0ace0b676155e339440ffdf7b00f6852ef291087c e22b22b5e63fafd00adefbf4ca09cc95b7949204b36da5cf5c0442e1a54bb51a, verdict recorded (pass-visual: the ceiling frames show BZ_CEILING_SOLID/AIR_BELOW and the new BZ_CEILING y231/y230 chat line under the Bumblezone sky; the floor frames show the BZ_FLOOR line only after its say; the tag frames show the tag replies true/false/unknown biome over the decoded spawner tail; the maze frame shows the cell_maze 9-of-9 row and the layouts frame the ancient_hoops 9-of-9 row; the ship/structure frames lagged their own probes and show the maze row - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-50963093899.txt), PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04; the dispatch route was admission-refused on queue backlog, so runs 50951902732 and 50963093899 were started by the branch push on the ubuntu-24.04 GitHub-hosted runner); single backend: no other backend tried

## Next slice (proposed after 0.1.12) - the two deferred noises of `final_density`

**Family:** the two `minecraft:noise` terms `final_density` sums, `the_bumblezone:floor`
and `the_bumblezone:ceiling` (`xz_scale` 0.66, `y_scale` 0.2, `firstOctave` -5,
amplitudes [1, 0.5, 0.75, 0.5, 1, 1]) - the next terrain layer, which moves both solid-run
boundaries per column instead of leaving them the y-only 41 / 231.

**Gap line:** the `deferred` block of `tools/terrain_contract.json` and this file's
deep-slice gap paragraph (the two noises; the Java `biome_function` after them).

**Tier fit:** `deep` worldgen - the same `build_terrain` shape: a pure octave-noise
sampler in `runtime.rs` (vanilla's improved-noise lattice, seeded from the level seed),
`final_density_y_only(y)` becomes `final_density(x, y, z, seed)`, and `floor_top`/
`ceiling_bottom` become per-column. No new registrar and no new data.

**Concrete `ctl` assertion:** in `the_bumblezone:the_bumblezone` (seed 20261105), at a
column where the pinned sampler's floor noise is non-zero, `ctl simulation blocks` over
`[x, 34..48, z]` reads a topmost honeycomb y **different from 41** (the exact y pinned by
the slice's unit test from the octave config, not assumed), while a column where the noise
sampled zero keeps 41; the ceiling boundary at `[0, 250, 0]` still reads
`minecraft:honeycomb_block`; the unmodded control refuses the dimension; `SELFTEST=1`
(inverted: every boundary is the y-only value) ends `EXIT:1`.

## Slice 0.1.13 - the two deferred noises of `final_density`

**Family:** the two `minecraft:noise` terms `final_density` sums,
`the_bumblezone:floor` and `the_bumblezone:ceiling` (`xz_scale` 0.66,
`y_scale` 0.2, `firstOctave` -5, amplitudes [1, 0.5, 0.75, 0.5, 1, 1]) - the next
terrain layer, moving both solid-run boundaries per column instead of leaving
them the y-only 41 / 231.

**Gap line:** the `deferred` block of `tools/terrain_contract.json` and this
file's deep-slice gap paragraph (the two noises; the Java `biome_function`
after them).

**Tier fit:** `deep` worldgen - the same `build_terrain` shape: a pure
octave-noise sampler in `runtime.rs` (vanilla's improved-noise lattice, seeded
from the level seed), `final_density_y_only(y)` becomes
`final_density(x, y, z, &noise)` and the run scans are per column. No new
registrar and no new data.

**Carry:** unchanged - `tools/terrain_contract.py --check` still reads the 13
terrain keys from the jar and now also checks the two `NoiseSpec` constants in
`src/runtime.rs` against the snapshot's `deferred` octave configs
(`OK snapshot/jar agree on 13 terrain keys; src/runtime.rs carries the same
gradients and clamp (note kept)`).

**Change (product):** `src/runtime.rs` gains the vanilla `NormalNoise` chain as
plain Rust with no dependency: `NoiseSpec` + `FLOOR_NOISE`/`CEILING_NOISE`,
`md5`/`name_seed` (the id-derived 128-bit seed), `Xoroshiro` (Xoroshiro128++),
`Lattice` (one improved-noise permutation + offsets), `NormalNoise` (the octave
sum with vanilla's octave-count normalisation and compensated sum), the 16
gradient directions, `wrap`/`smoothstep`/`lerp*`, `TerrainNoise` (both noises
for a seed), `final_density(x, y, z, &noise)` and `ColumnTerrain` (the floor run
from the bottom, the ceiling run from the top, `solid(y)`). `src/lib.rs`'s
`build_terrain` builds the noise once per chunk from `chunk.seed()` and writes
every solid y of every column. `horizon-mod.toml`/`Cargo.toml` -> **0.1.13**,
README section. No data or asset file changed.

**Independent derivation (not from the code):** `tools/terrain_noise.py
--probe <x> <z>` re-implements the same octave config from
`tools/terrain_contract.json` in plain Python (f32-rounded at every step) and
prints a column's boundaries and raw samples. At seed 20261105:
`column (0,0): floor_top 46 ceiling_bottom 213`, `column (14,0): floor_top 41
ceiling_bottom 231`; floor noise at (0,46,0) 0.44184666872024536, ceiling
noise at (0,213,0) 0.41903695464134216. The unit test pins those numbers.
Cross-checks made while writing it: the normalisation factor reproduces the
pin's own pinned f64 bits (4_607_442_513_526_237_848) for the pin's
`normal_noise_reference_values` config, and the Python sampler agrees bit for
bit with a second, numpy-based implementation of the same algorithm.

**In-game assertion (fail-capable):** in `the_bumblezone:the_bumblezone`
(seed 20261105) the server column `[0,34..48,0]` has its topmost honeycomb at
**46** and `[14,34..48,0]` keeps **41**; `[0,212..215,0]` starts at **213**,
`[0,254..255,0]` still reaches the top, `ctl block` reads honeycomb at
[0,46,0] and [0,250,0] and air at [0,47,0] and [0,212,0]; the unmodded control
refuses the dimension; `SELFTEST=1` (inverted: both boundaries are the y-only
values) ends `EXIT:1`.

**Red first:** run **50977143883** (`test/github-actions-the_bumblezone`):
fmt `EXIT:0`; exactly the two new value tests failed -
`the_noise_moves_both_run_boundaries_per_column` (`left: (59, 202)` `right: (46, 213)`)
and `the_noise_sampler_reads_the_reference_values` (`floor noise at [0,46,0]:
0.8698856234550476`) - `test result: FAILED. 40 passed; 2 failed` `EXIT:101`; the
e2e job was skipped by the `needs: ladder` gate.

**Intermediate attempts (not the TDD red, recorded honestly):** 50975709352
red on `cargo fmt --check` (rustfmt re-wrapping five expressions); 50976425950
`error[E0689]` (the MD5 state array's element type was ambiguous); 50977771113
clippy `chunks_exact_to_as_chunks` (the unit suite had already passed there,
42 passed).

**Green:** run **50978710911**, branch `test/github-actions-the_bumblezone`
(`ROUTE_DECISION backend=sengi kind=full runner_label=sengi-basic-4-ubuntu-2404`,
Sengi managed runner). Ladder: fmt `EXIT:0`; unit `test result: ok. 42 passed;
0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**. Package duty:
**two builds byte-identical** (`BUILD_CMP=identical`), **111,339 B**, SHA-256
`97b83b79a3784d040d882681e62250709e96110f6a9e2acb045bcfbbcd9bf39a`,
`CHECK_EXIT=0`, `FITS_EXIT=0` (*7ec3f5b made for*); mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS run=50978710911
mod=the_bumblezone frames=10`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST`
`EXIT:1` (`SELFTEST: the floor boundary moved off the y-only 41`, `SELFTEST: the
ceiling boundary moved off the y-only 231`, then `FAIL: SELFTEST: the inverted
claims were false; the package answers real values (selftest, must fail)`).

**In-game lines (mirrored `e2e-human.log`):**
- `floor column [0,34..48,0] (server): {"blocks":[[0,34,0,"minecraft:honeycomb_block"],...],"counts":{"minecraft:honeycomb_block":13},...}` - topmost 46.
- `kept floor column [14,34..48,0] (server): ... "counts":{"minecraft:honeycomb_block":8}` - topmost 41, the y-only value kept at that column.
- `ceiling column [0,212..215,0] (server): {"blocks":[[0,213,0,...],[0,214,0,...],[0,215,0,...]]...}` - bottom 213.
- `ceiling top [0,254..255,0] (server): ... counts 2`; `floor [0,46,0] (client): honeycomb_block`; `above the floor [0,47,0] (client): air`; `ceiling [0,250,0] (client): honeycomb_block`; `below the ceiling [0,212,0] (client): air`.

**Registry state (re-measured this dispatch):** `mods/the_bumblezone.toml` on
`main` is blob `cbaa6a100409559d48e5c9ded42b223b89ea6cb3` (9,284 B) carrying
0.1.0-0.1.2 and 0.1.6-0.1.11; open PR **#3572** (`Update the_bumblezone 0.1.12`,
branch `submit/the_bumblezone-0.1.12`, `mergedAt: null`) is the retained
request for the 0.1.12 snapshot, so 0.1.13 is neither on `main` nor carried by
it. Nothing was published or opened here. `licence-gate.py` exit 0;
`dispatch-gate.py` exit 6 (OURS on `main` -> an Update, never an Add).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 10 frame(s), sha256 02ccb24a9d643ff734f924745f67ecab472d60998c6e64f32302a2f8ec9472fc 5cc9d188d9a7c8c3285816dd7ad504b008adf3feb1bcd421168be8c7f478a732 0c1e87b0f2e1a0f50ec555efaa167ae28137e7ea3f4a95f72240ce9a362b7c3c b098ca1582a2b7cc76a0573eb90db950b65d665001fda46fb882e6a32a807037 fb34ea27478d06e48a2084d5d1f74698191699253ca8b3e88a9aca7a9cb14e64 dc8f804b90ccef24cf06b070fa8edcaa71a6b77da36f335636e1f3ea15ad2ebd 280a66d79099fb190278a3f653758971a31d1da354fcd2f7ea355c1217ae2a2d c033d9fa52da50aef2f58f642a7bcf074ea1e752d31f883ca1660ebb2b550d52 8fd56c89d6c23fffdd864722df14b029ea02856cf139311919d0615569fdf6eb 38a1863fad19b5a5cb505b0ea47473ac64103f435ca713a8927a5c6df4aef8fa, verdict recorded (pass-visual for the floor/ceiling/tag/maze/layouts frames - the chat HUD showed BZ_FLOOR noise y46/y47 air, BZ_CEILING noise y213/y212 air, the three tag replies, the cell_maze and ancient_hoops 9-of-9 rows as parsed; the ship/structure frames lagged their own probes and show the maze row - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-50978710911.txt), PNGs deleted
CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full runner_label=sengi-basic-4-ubuntu-2404); single backend: no other backend tried

## Next slice (proposed after 0.1.13) - the Java `biome_function` term

**Family:** the last deferred term of `final_density`, the Java density function
`the_bumblezone:biome_function` (`BiomeInfluencedNoiseSampler`: 5x5 weighted
biome depths / 60), which biases the density by the surrounding biomes' depths.

**Gap line:** this file's deep-slice gap paragraph (the Java `biome_function`
remains a later layer) and `tools/terrain_contract.json`'s `deferred` block.

**Tier fit:** `deep` worldgen - the same `build_terrain` shape: the port's own
`biome_index` already answers the biome at a quart, so the term is a pure
weighted average of per-biome depth values (a new carried contract) over the 5x5
quart neighbourhood, added to `final_density` before the clamp. First step is a
gate: read the jar's biome `depth`/`scale` values and the sampler's divisor.

**Concrete `ctl` assertion:** at a column near a biome border, `ctl simulation
blocks` over `[x, 30..60, z]` reads the floor top pinned by the unit test with
the biome term (different from the noise-only boundary at the same column),
while a column inside one biome keeps the noise-only boundary; `SELFTEST=1`
(inverted: the biome term is zero) ends `EXIT:1`.

## Slice 0.1.14 - the Java `biome_function` term of `final_density`

**Family:** the last deferred term of `final_density`, the Java density function
`the_bumblezone:biome_function` (`BiomeInfluencedNoiseSampler`): a 5x5 window of weighted
biome depths divided by 60, which biases the density by the surrounding biomes' depths.

**Gate first (the brief asked for the jar's biome depth/scale values):** the jar's nine
`worldgen/biome/*.json` files carry **no** `depth`/`scale` fields (1.21 removed them) and the
jar has **no** `biome_height` data entries - the depths live in the upstream Java
`BzBiomeHeightRegistry`. Upstream source used as analysis aid only: the clone at
`ports/_shared/upstream/the_bumblezone` commit `8460bbc` (branch `1.21-Arch`,
`mod_version` 7.11.6); the `1.21-MDG` branch (`7.20.3`, fetched for the version check) carries
the identical table and sampler. The jar's own class files confirm the values as metadata
(constant pools parsed, no code decompiled): `BzBiomeHeightRegistry.class` holds the floats
`18.5 0.225 0.18 0.78 0.2 0.75 -3.7 22.5 0.05 5.4 0.9 19.0 0.25 22.0 0.35` and
`BiomeInfluencedNoiseSampler.class` holds `0.2 4.0 10.0 22.0 60.0` plus the int `2` - exactly
the recorded table, divisor, radius and weight formula. Gate: `licence-gate.py` exit 0
(assets-ARR only, code LGPL-3.0-only); `dispatch-gate.py` exit 6 (OURS on `main` -> an
Update, never an Add). `precheck-mod.py` exits 0 but its verdict still reads the stale
ledger status `pending` and an old "someone else ported it" ownership list; the registry
entry is this campaign's (`mods/the_bumblezone.toml` on `main`, blob `cbaa6a10...`,
`dispatch-gate` is the authority on ownership). Delivered at gate: manifest **0.1.13**,
package **111,339 B** sha256 `97b83b79a3784d040d882681e62250709e96110f6a9e2acb045bcfbbcd9bf39a`.

**Tier fit:** `deep` worldgen - the same `build_terrain` shape: the port's own `biome_index`
answers the biome at a quart, so the term is a pure weighted average of per-biome depth
values over the 5x5 quart neighbourhood, added to `final_density` before the clamp. No new
registrar and no new data.

**Carry (values only, zero jar bytes):** `tools/terrain_contract.py` now records the
`biome_function` block - `divisor 60`, `radius 2`, `weight_scale 10`, `weight_bias 0.2`,
`weight_divisor 22`, the default `(4, 1)` and the nine `(depth, weight modifier)` rows in
`runtime::BIOMES` order - and `--check` verifies both the Rust constants and the jar's class
pools (`OK snapshot/jar agree on 13 terrain keys; src/runtime.rs carries the same gradients,
clamp and biome-function table (note kept)`).

**Change (product):** `src/runtime.rs` gains `BiomeTerrain`, `BIOME_TERRAIN`,
`BIOME_TERRAIN_DEFAULT`, `BIOME_INFLUENCE_RADIUS`/`BIOME_INFLUENCE_DIVISOR`, `biome_terrain`,
`biome_weight` (the Java table's `10 / sqrt(x^2 + z^2 + 0.2) / 22` in f32) and
`biome_function(x, z, seed)` (the Java accumulation order, f32 throughout, widened to f64 at
the end); `final_density`/`clamped_terms` and `ColumnTerrain::at` take the biome term, and
`src/lib.rs`'s `build_terrain` computes it once per column from `chunk.seed()`. Four new unit
tests (the table, the weight formula and its sum, the three influence values, the boundary
outcomes) and the existing 0.1.13 tests now pass a zero term. `horizon-mod.toml`/`Cargo.toml`
-> **0.1.14**, README section. No data or asset file changed.

**Measured finding (recorded, not hidden):** the Java weight table sums to **7.0187...**, not
1, so a uniform 5x5 window gives `depth x 0.11698`: uniform hive_pillar is +2.5735 and fills the
column. The brief's assumption "a column inside one biome keeps the noise-only boundary" is
therefore only true for a depth-0 window (crystal_canyon), and no reachable 5x5 window in
+-400 blocks is uniform crystal_canyon. The kept column in the evidence is instead one whose
mixed window averages to -0.0158, small enough to keep both boundaries.

**Independent derivation (not from the code):** `tools/terrain_noise.py` now re-implements
the seven-layer `biome_index` and the sampler in plain Python (same constants, second
implementation) and `--probe <x> <z>` prints each column's boundaries with the biome term and
noise-only, plus the term. At seed 20261105: `(0,0)` term 2.3090734481811523 -> solid
`(255, 0)` vs noise-only `(46, 213)`; `(14,0)` term 2.2437968254089355 -> `(101, 120)` vs
`(41, 231)`; `(28,-13)` term -0.015816563740372658 -> `(41, 232)` both; `(52,40)` term
-0.37207821011543274 -> `(33, 240)` vs `(40, 236)`; `(-56,-40)` term 2.573540449142456
(uniform hive_pillar) -> `(131, 138)` vs `(44, 231)`.

**In-game assertion (fail-capable):** in `the_bumblezone:the_bumblezone` (seed 20261105)
`ctl simulation blocks` over `[0,30..60,0]` reads 31 honeycomb (the +2.309 term fills the
column), over `[14,95..105,0]` and `[14,115..125,0]` reads the cave band (7 blocks ending at
101, 6 starting at 120), over `[52,30..60,40]` reads 4 blocks ending at 33 (the -0.372 term;
noise-only would end at 40) and over `[28,30..60,-13]` reads 12 blocks ending at 41 (the
-0.0158 term keeps the noise-only boundary); `ctl block` reads honeycomb at [0,40,0],
[14,101,0], [14,120,0], [52,33,40] and air at [14,102,0], [52,34,40]; the unmodded control
refuses the dimension; `SELFTEST=1` (inverted: the biome term is zero) ends `EXIT:1`.

**Red first:** run **50988592017** (Sengi, `sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`;
exactly the two new value tests failed -
`the_biome_influence_is_the_weighted_5x5_depth_average` and
`the_biome_term_moves_the_run_boundaries` (`left: (41, 231)` `right: (101, 120)`) -
`test result: FAILED. 44 passed; 2 failed` `EXIT:101`; the e2e job was skipped by the
`needs: ladder` gate.

**Intermediate attempts (not the TDD red, recorded honestly):** 50986103417 and 50988051895
red on `cargo fmt --check` (the `BiomeTerrain` table and `assert_eq!` expansions); 50989047539
green ladder but the e2e failed at the first moved-column server probe
(`{"chat":[],"ok":true}` - the chunk at (52,40) was not loaded, an unloaded chunk answers
`if block` false silently), fixed by force-loading the probe chunks.

**Green:** run **50989979695**, branch `test/github-actions-the_bumblezone`
(`ROUTE_DECISION backend=sengi kind=full runner_label=sengi-basic-4-ubuntu-2404`, Sengi
managed runner). Ladder: fmt `EXIT:0`; unit `test result: ok. 46 passed; 0 failed`
`EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds
byte-identical** (`BUILD_CMP=identical`), **114,633 B**, SHA-256
`5fa536742434bbabec01a316efb84f03c4e415bbe35aa14b52006c138439cbd6`, `CHECK_EXIT=0`,
`FITS_EXIT=0` (*7ec3f5b made for*); mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS run=50989979695
mod=the_bumblezone frames=10`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`
(`SELFTEST: the biome term moved the floor off the noise-only 40`, `SELFTEST: the positive
biome term filled the column, not air`, `SELFTEST: the small term left the kept column at
the noise-only 41`, then `FAIL: SELFTEST: the inverted claims were false; the package
answers real values (selftest, must fail)`).

**In-game lines (mirrored `e2e-human.log`):**
- `server probe [0,40,0]: BZ_MASS_SOLID`; `[14,101,0]: BZ_CAVE_FLOOR`; `[14,102,0]: BZ_CAVE_AIR`; `[14,120,0]: BZ_CAVE_CEILING`; `[52,33,40]: BZ_MOVED_FLOOR`; `[52,34,40]: BZ_MOVED_AIR`; `[28,41,-13]: BZ_KEPT_FLOOR`; `[0,250,0]: BZ_CEILING_TOP_SOLID`.
- `solid column [0,30..60,0] (server): ... "counts":{"minecraft:honeycomb_block":31}`; `cave floor column [14,95..105,0]: ... counts 7`; `cave ceiling column [14,115..125,0]: ... counts 6`; `moved floor column [52,30..60,40]: ... counts 4`; `kept floor column [28,30..60,-13]: ... counts 12`; `ceiling top [0,254..255,0]: ... counts 2`.
- client reads: `[0,40,0] honeycomb_block`, `[14,101,0] honeycomb_block`, `[14,102,0] air`, `[14,120,0] honeycomb_block`, `[52,33,40] honeycomb_block`, `[52,34,40] air`, `[0,250,0] honeycomb_block`.
- the two new say lines read back in the frames: `BZ_BIOME_FUNCTION (0,0) solid (14,0) cave 102..119` and `BZ_BIOME_MOVED 52,40 floor 33 noise-only 40 kept 28,-13 floor 41`.

**Registry state (re-measured this dispatch):** `mods/the_bumblezone.toml` on `main` is blob
`cbaa6a100409559d48e5c9ded42b223b89ea6cb3` (9,284 B); open PR **#3572**
(`Update the_bumblezone 0.1.12`, branch `submit/the_bumblezone-0.1.12`, `mergedAt: null`)
carries 0.1.12 (0.1.13 was queued for append to it by the orchestrator), so 0.1.14 is
neither on `main` nor carried by any open request. Nothing was published or opened here.

**Gaps:** the jar's `surface_rule` (porous/filled porous honeycomb, beehive beeswax, carvable
wax, dirt/grass per biome) is the remaining terrain layer; the configured-feature and
level-reset gaps are unchanged.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 10 frame(s), sha256 0f6bc3047ccd4d66db217c003ed737d0b5f7620c99815b55050e85c72142cf25 e3fc268315b19eb1dbd0446458d728f26a8ff55c7df59fac87fd9d4aca7d5f93 89f84e57e4795906d45d12f7b46fb80f5eb4f4f7255b09a4e86f1e9a43678b5f 2202400f633ac8ff0c32ce49c4190b0cccdff3eecb7d2fe219661468dd6595b6 e1353133816c23af98045759092a5a51a7b40ce092e5af9be534e0ce54d719f3 19d041fb4dce5fdc3ecb3bc59f42cd4e8acca5a1ad4f198ac0515ec96d2d321f 806cf7d2620788dfe38a77588a1f47369427fc806d3633502fa4537de17687ea 27534390a8c7eb6863645e10f8d53cf1b6fabbc1c143cfa2178ee5760b2b3132 b8966021f21a2b8a95ef4d6c994f28ba08fa4cacfe3213b5e3c3dcd7283e6476 ca0f182a95b1b26aa36ebc113a44e1caa634c8b69b12dcb74eefcb57f0b30fb3, verdict recorded (pass-visual: the floor frames show the probe replies and the new BZ_BIOME_FUNCTION line, the ceiling frame the BZ_BIOME_MOVED line with floor 33 / kept 41, the tag frame the three tag replies, the maze and layouts frames the cell_maze and ancient_hoops rows; the ship/structure frames lagged their own probes and show the maze row - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-50989979695.txt), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full runner_label=sengi-basic-4-ubuntu-2404); single backend: no other backend tried

## Slice 0.1.15 - the jar's surface rule over the terrain (the material rule)

**Family:** the jar's `surface_rule`, the material rule its noise settings apply over the
generated terrain: `filled_porous_honeycomb_block` / `porous_honeycomb_block` over the hive
biomes, `beehive_beeswax` in bumbling_beepartments, `carvable_wax` in crystal_canyon,
dirt/grass in floral_meadow and `honeycomb_block` as the fallback.

**Gap line:** the 0.1.14 record's Gaps line and the coverage row of
`the_bumblezone:chunk_generator` (the `surface_rule` remained a later layer).

**Gate first - can `VanillaStages.surface` apply the jar settings?** The pin's surface stage
runs the level's material rule from its noise settings (`mod_terrain.rs`: `VanillaStages.surface`
-> `OverworldGenerator::for_mod` -> the stem's `settings` -> the material rule). The port
registered no noise settings, and a mod's `data/` files do not reach the worldgen overrides the
staged generator reads, so the first in-game attempt (run 51002146045) refused the level:
`chunk generator the_bumblezone:chunk_generator runs vanilla stages over the unknown noise
settings the_bumblezone:bz_noise_settings` (printed from the game log in run 51004994505's
`e2e-human.log`). The API route for a mod's own worldgen data is `add_pack_finders` with a
bundled data pack (`horizon-mod-vocab::hooks::add_pack_finders`; `PackRegistration`), which the
port now implements: a hidden, always-active ServerData pack at
`the_bumblezone:data/the_bumblezone/worldgen_pack` carrying the noise settings, the material
rule and the nine biome files the registered source names. Verdict: **accepted** - the engine
applies the jar rule itself, no reimplementation.

**Carry (values only, zero jar bytes):** `tools/surface_contract.py` reads the jar's
`surface_rule` as values and records it in 26.3 shape in `tools/surface_contract.json`:
`minecraft:sequence`/`condition`/`block` over `biome`, `y_above`, `stone_depth` and `not`
(5 biome, 5 not, 9 stone_depth and 6 y_above conditions; 13 block results, 8 material states).
Two 1.21.1 -> 26.3 conversions are carried, not hidden: a block result is `{"Name",
"Properties"}` -> `{"id", "properties"}`, and 26.3's `stone_depth` has no
`add_surface_secondary_depth` flag, so a node whose 1.21.1 flag is false carries
`secondary_depth_range` 0 (exactly what the flag meant). `tools/gen_surface_data.py` writes
the authored 26.3 pack files and the flat Rust mirror `src/surface_data.rs`; its `--check`
also re-evaluates the flat form against the tree over 232,050 contexts, and
`surface_contract.py --check` verifies the snapshot, the authored rule, the noise settings and
the mirror against the jar. `check_provenance.py` stays at 0 jar-derived asset bytes.

**Change (product):** `src/lib.rs` asks for the surface stage
(`VanillaStages { surface: true, .. }`) and registers the bundled pack in
`add_pack_finders`; `data/the_bumblezone/horizon/block/{porous_honeycomb_block,
filled_porous_honeycomb_block,beehive_beeswax,carvable_wax}.json` declare the four materials
(the three plain ones on the `minecraft:honeycomb_block` template; `carvable_wax` adds the jar
blockstate's `carving` and `facing` enums); `src/runtime.rs` gains the surface mirror module
(`#[cfg(test)]`, generated) and two tests (the rule's materials, and its answers at exact
contexts). `horizon-mod.toml`/`Cargo.toml` -> **0.1.15**, README section.

**Deviations recorded:** the authored noise settings use `minecraft:water` as the default
fluid (the jar's `the_bumblezone:sugar_water_block` is not carried; the surface stage places no
fluid and the aquifer is disabled) and the router's eight fields are the carried zeros (the
surface stage samples no router field; `final_density` is the port's Rust terrain). The four
blocks take the honeycomb template's behaviour (no oracle read the jar's own
`Block.Properties`); the rule's `carvable_wax[carving=wavy]` state is carried and the block
declares `carving`, so the state decodes, but a `ctl block` read names only the block id.

**In-game assertion (fail-capable):** in `the_bumblezone:the_bumblezone` (seed 20261105)
`[28,41,-13]` - a hive-group column, floor top 41 - reads
`filled_porous_honeycomb_block` on top (the dispatch expected `porous`; the measured answer is
the filled variant, because the surface-depth noise at that column is >= 2 so the
`not y_above` branch is false and the filled branch paints - the same porous family), two
blocks below reads `filled_porous_honeycomb_block` too (the band reaches
`1 + surface depth + secondary` down), ten below `[28,31,-13]` reads `honeycomb_block` (the
band's maximum reach is 1 + 5 + 4 = 10, so it cannot); `[64,45,76]` (crystal_canyon, top 45)
reads `carvable_wax` on top (client state `carving=uncarved,facing=north`) and `[64,35,76]`
reads `honeycomb_block`; a placed `carvable_wax[carving=wavy]` reads back; an unknown block id
is refused; the unmodded control refuses the dimension; `SELFTEST=1` (inverted: the top is
plain honeycomb everywhere) ends `EXIT:1` (`SELFTEST: the surface painted the top block, not
plain honeycomb`, then the final `FAIL`).

**Red first:** run **50997634389** (`test/github-actions-the_bumblezone`, `ROUTE_DECISION
backend=github kind=full runner_label=ubuntu-24.04`): fmt `EXIT:0`; exactly the two new
tests failed - `the_surface_rule_is_the_jars_material_rule` and
`the_surface_rule_picks_the_jars_materials` (`assertion left == right failed:
the_bumblezone:hive_pillar at y 41`) - `test result: FAILED. 46 passed; 2 failed; 0 ignored`
`EXIT:101`; the e2e job was skipped by the `needs: ladder` gate. (An earlier run
50996862899 was red on `cargo fmt --check` - the mod-declaration order and two asserts -
before the TDD red; recorded honestly.)

**Intermediate attempts (not the TDD red, recorded honestly):** 51002146045 ladder green
(48 tests, package 121,677 B `f2c9431a...`), e2e red at the level-open refusal above;
51004994505 the diagnostics run (game log printed); 51008836891 red on
`cargo fmt --check` (the lib.rs import wrap).

**Green:** run **51011950759**, branch `test/github-actions-the_bumblezone`
(`ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04`). Ladder: fmt `EXIT:0`;
unit `test result: ok. 48 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0
warnings**. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **130,629 B**,
SHA-256 `83c0cd64013a255f8df9bb0f37fa919d250f1dd08e5d8e80cbc6a58605492f3c`, `CHECK_EXIT=0`,
`FITS_EXIT=0` (*7ec3f5b made for*); mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS run=51011950759
mod=the_bumblezone frames=12`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.

**In-game lines (mirrored `e2e-human.log`):** `surface top [28,41,-13]:
filled_porous_honeycomb_block; two below [28,39,-13]: filled_porous_honeycomb_block
(diagnostic); ten below [28,31,-13]: none honeycomb=yes`; `surface top [64,45,76]
crystal_canyon: carvable_wax; ten below [64,35,76]: none honeycomb=yes`; `placed porous:
... BZ_PLACED_POROUS`; `placed carvable_wax[carving=wavy]: ... BZ_PLACED_WAVY`; `unknown block:
{"chat":["Unknown block type 'the_bumblezone:no_such_block'", ...]}`; client reads
`[28,41,-13] filled_porous_honeycomb_block` and `[64,45,76] carvable_wax[carving=uncarved,
facing=north]`.

**Registry state (re-measured this dispatch):** `mods/the_bumblezone.toml` on `main` is blob
`cbaa6a100409559d48e5c9ded42b223b89ea6cb3` (9,284 B) carrying 0.1.0-0.1.2 and 0.1.6-0.1.11;
open PR **#3572** (`Update the_bumblezone 0.1.12`, branch `submit/the_bumblezone-0.1.12`,
`mergedAt: null`) is the retained request; 0.1.13 and 0.1.14 are queued for append to it by
the orchestrator's helpers and were not touched. 0.1.15 is neither on `main` nor carried by an
open request. Nothing was published or opened here. `licence-gate.py` exit 0;
`dispatch-gate.py` exit 6 (OURS on `main` -> an Update, never an Add).

**Gaps:** the configured-feature and level-reset gaps are unchanged; carvable_wax's wavy
variant is written by the rule but a ctl block id read cannot show the property.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 12 frame(s), sha256 49341df7de2a7d55628b59eacfd2c873fba8dfdb24c6c9c4c1a8b633aab0a154 a509ebe188df889a5b23578f4a280b16b598b890a3ac5037aaa823ca874b0f3b ccd9595951e128bbe9eabf106805a87f396c567a8ab5b457e870c06251eb042e 4d89e1eb704b526f6a3a88ea6323e567ad6239d4d245ea926f86f0bdc396c49c 45672256eae7c70600ac70ad3c036fcdd1ecfa2d4b0870be8c1555077965fc80 ffbc720a7893776baa88c4365be447abaf24afae2d31e2901ba72dcb07f3e252 3b3c2b31635fa035c0c423ff650d8fa676606eab712ce3925735eb03871e7093 3cf4b5b2766b0b4e63a4d8c96cd3dfdc71259cbb3f016a1e06d31fc48fa45154 67dbd9104f710a36fcafcb929da5fad120e93f859aed285764d594b787eb0c4d b54a61b7ba63c9a81454d52f0abb43ffee91b7b97684f5d01dd882ac4f071965 f9fe28a6851ffc08a8154f8a4e0c275312aeef989e8eb9875fd9d931973963d0 11be2932fe3dc170e8a4b27c4ebfd59a991302db6b6aef28233f70d949d37682, verdict recorded (pass-visual: surface-chat shows the new BZ_SURFACE line "hive top filled_porous_honeycomb_block band-end none crystal top carvable_wax" plus the placed/unknown replies, floor/ceiling frames show their probe replies and BZ_BIOME_FUNCTION/BZ_BIOME_MOVED, tag frames the three tag replies, maze/layouts frames the cell_maze and ancient_hoops 9-of-9 rows; the ship/structure frames lagged their own probes and show the maze row - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-51011950759.txt), PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full run=51011950759 runner_label=ubuntu-24.04; earlier runs of this slice: 50997634389 github, 51002146045 github, 51004994505 sengi, 51008836891 github); single backend: no other backend tried in the green run

## Surface-rule biome branches in game (2026-12-22, harness-only, no new version)

**Family:** the jar's `surface_rule` branches no in-game leg had read yet: `floral_meadow`
(`minecraft:grass_block[snowy=false]` on the floor top, `minecraft:dirt` below it) and
`bumbling_beepartments` (the ceiling run's bottom block is
`the_bumblezone:filled_porous_honeycomb_block`); `crystal_canyon` was already read in 0.1.15.

**Gap line:** the 0.1.15 section's in-game assertion named the hive column and the crystal
column only; the rule's other biome branches had no game leg.

**Tier fit:** `deep` worldgen, harness-only (`tools/e2e.sh`): the same server-side `if block`
probes the surface leg already uses, no package byte.

**Columns derived independently (not assumed):** `tools/terrain_noise.py`'s plain-Python
reimplementations of the density (both noises + `biome_function`) and the seven-layer
`biome_index`, plus the surface rule's own evaluator, give at seed 20261105:
- `(-144,-20)`: floor top **44**; its biome cell is `floral_meadow` at y 41..46, so the top is
  `grass_block[snowy=false]` and y 42 (top-2) is `dirt`;
- `(-320,-200)`: ceiling bottom **231**; its biome cell is `bumbling_beepartments` at y
  229..233, so y 231 is `filled_porous_honeycomb_block` and y 230 (below the run) is air.

**Change (harness only, `tools/e2e.sh`):** two force-loaded columns with bounded waits, the
server probes `BZ_FLORAL_TOP` (`grass_block[snowy=false]` at 44), `BZ_FLORAL_DIRT` (dirt at 42),
`BZ_FLORAL_AIR` (air at 45), `BZ_BUMBLE_CEIL` (filled porous at 231), `BZ_BUMBLE_AIR` (air at
230), a `BZ_SURFACE_BRANCHES floral top grass_block top-2 dirt bumble ceiling filled_porous`
chat line before the surface frame, and three inverted SELFTEST claims. `tools/e2e.sh` is not
part of the package, so no package byte changed: the hosted run rebuilt the delivered 0.1.15
`.hmod` byte-identically.

**Hosted run (Tier G):** **51020056448** on `test/github-actions-the_bumblezone` (branch
`1cdf23d`), `ROUTE_DECISION backend=sengi kind=full runner_label=sengi-basic-4-ubuntu-2404`
(availability-aware least-utilization: github at capacity 22/20 active jobs; sengi 7/8;
groundbox quota-exhausted; circle token invalid; cloudflare platform-ineligible). Ladder
**success**, e2e **success**: fmt `EXIT:0`; unit `test result: ok. 48 passed; 0 failed`
`EXIT:0`; clippy `-D warnings` `EXIT:0`, 0 warnings; package **two builds byte-identical**
(`BUILD_CMP=identical`), **130,629 B**, SHA-256
`83c0cd64013a255f8df9bb0f37fa919d250f1dd08e5d8e80cbc6a58605492f3c` (the delivered package),
`CHECK_EXIT=0`, `FITS_EXIT=0` (*7ec3f5b made for*); `SHOT_GATE=PASS frames=12`; e2e `PASS` +
`EXIT:0`; inverted `SELFTEST` `EXIT:1`.

**In-game lines (mirrored `e2e-human.log`):**
- `surface floral top [(-144,44,-20)]: {"chat":["[Player52174] BZ_FLORAL_TOP"],"ok":true}; top-2: {"chat":["[Player52174] BZ_FLORAL_DIRT"],"ok":true}; above: {"chat":["[Player52174] BZ_FLORAL_AIR"],"ok":true}`
- `surface bumbling ceiling bottom [(-320,231,-200)]: {"chat":["[Player52174] BZ_BUMBLE_CEIL"],"ok":true}; below: {"chat":["[Player52174] BZ_BUMBLE_AIR"],"ok":true}`
- `[Player52174] BZ_SURFACE_BRANCHES floral top grass_block top-2 dirt bumble ceiling filled_porous`
- control: `control dimension: {"chat":["Unknown dimension 'the_bumblezone:the_bumblezone'"],"ok":true}`.

**SELFTEST (inverted, must fail):** `SELFTEST: the floral_meadow top painted grass_block, not
plain honeycomb`; `SELFTEST: the floral_meadow top-2 was dirt, not honeycomb`; `SELFTEST: the
bumbling_beepartments ceiling bottom was filled porous honeycomb, not plain`; then `FAIL:
SELFTEST: the inverted claims were false; the package answers real values (selftest, must
fail)` + `EXIT:1`.

**No red-first run, stated honestly:** the family's product bytes are unchanged and the rule is
already applied by the delivered package, so the first hosted run was green; a failing ladder
run cannot be written without rigging it. The fail-capable legs are the unmodded control
(refuses the dimension) and the inverted SELFTEST inside the same hosted run.

**No version:** harness-only result; the manifest and package stay **0.1.15** (130,629 B
`83c0cd64…`). The queued 0.1.15 snapshot/changelog
(`/tmp/opencode/publish-snapshots/the_bumblezone-0.1.15.hmod`,
`var/autopilot/changelog-the_bumblezone-0.1.15.txt`) were not touched. Registry `main` is blob
`2b8feecdd7d53b7ed76939fc8c42fb1745ad913c` (11,891 B, carries up to 0.1.14); no open PR for
the id at this gate. Nothing was published or opened here. `licence-gate.py` exit 0;
`dispatch-gate.py` exit 6 (OURS on `main` -> an Update, never an Add).

**Gaps:** the configured-feature and level-reset gaps are unchanged; the bumbling
`beehive_beeswax` floor branch and the hive `porous_honeycomb_block` variant (reachable only at
surface depth 0) remain unread in game.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 12 frame(s), sha256 64ad76e250d12a11d96d1f9ac1bd726f5cd35661e3844d4a0aebc3bf61db85c0 b4ed28b09d98c80bdfd337ce3b59d7814f72b8da2f79b9ceaa73db89854404ed 22c0c80bed246adb6d7f58f9f3e21c3c0de38185bb280766a2b5d4a312d490c5 91e977319608b3e8dd630905ddb7f4c56dfacd33f183ba1a5f65250e956f616b 1c8491e6352cc4a0958b2631da3550792680c39833f197aeabdbfdbfd3121179 63883d618e042dacd7f1e1d4b4cba3967980f392a1f9206861317499cfebb676 79dc44cd6ae056b5cb006c896244de7783149c70352b18fea694bf3dd1edde37 534256b759f167c6e12080861e9e8b040409f43dc299c96f03bbdf4d186d8347 0a7173577eee99b559e809f053874b01f66509dc2213f534f0f5bca2d1e2bc1a f3513eb8bfa1972a86ece1c6a592a55f6472063377f68d585c22fcaf6c6bbfab d4312ce225cad01f47227672fc2b8a4aa318114b4642f1c0abd1117c55e09784 e0467a751583fd56d8409e6057071c1978ec294428cc39d67c600b0da24d7cf2, verdict recorded (pass-visual: surface-chat shows BZ_SURFACE hive top filled_porous_honeycomb_block band-end none crystal top carvable_wax and BZ_SURFACE_BRANCHES floral top grass_block top-2 dirt bumble ceiling filled_porous, floor/ceiling frames show their probe replies and BZ_BIOME_FUNCTION/BZ_BIOME_MOVED, tag frames the three tag replies and the decoded spawner tail, maze/layouts frames the cell_maze and ancient_hoops 9-of-9 rows; the ship/structure frames lagged their own probes and show the maze row - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-51020056448.txt), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=51020056448 runner_label=sengi-basic-4-ubuntu-2404); single backend: no other backend tried

## Last unread surface materials in game: beehive_beeswax and depth-0 porous (2026-12-22, harness-only, no new version)

**Family:** the last two materials of the jar's surface rule no in-game leg had read: `beehive_beeswax`
on a `bumbling_beepartments` floor top, and the plain `porous_honeycomb_block` on a hive column at
surface depth 0 (the filled variant was read in 0.1.15).

**Gap line:** the 2026-12-22 surface-branches section's Gaps line - "the bumbling `beehive_beeswax`
floor branch and the hive `porous_honeycomb_block` variant (reachable only at surface depth 0)
remain unread in game".

**Tier fit:** `deep` worldgen, harness-only (`tools/e2e.sh` + `tools/terrain_noise.py`): server-side
`if block` probes, the same offscreen surface frame, no package byte.

**Columns derived independently (not assumed):** `tools/terrain_noise.py --surface X Z` now
re-implements the material worker's whole column context on top of its existing density/biome
sampler - the block-to-quart **biome zoom** (`BiomeZoom::quart_at_block`: block-2 shift, eight-corner
jitter from the obfuscated seed), the two vanilla surface noises (`minecraft:surface` depth and
`minecraft:surface_secondary`, decoded from the prepared 26.3 values), the positional jitter and the
carried rule's own evaluator. At seed 20261105:
- `(-256,46)`: floor top **43**, the zoomed biome at y 43 is `bumbling_beepartments`, depth **2**,
  secondary **-0.22634831070899963** -> `the_bumblezone:beehive_beeswax` (1 <= 1 + 2 + 1);
- `(-484,300)`: floor top **94**, zoomed biome `hive_wall`, depth **0**, secondary
  **-0.281891793012619** -> `the_bumblezone:porous_honeycomb_block` (the filled branch is skipped
  because y_above(40 + 2 x 0, +stone) holds at the top).

Cross-checked first against already-recorded in-game answers with the same tool: `(28,-13)` top filled
porous, `(64,76)` carvable wax, `(-144,-20)` grass at 44, `(-320,-200)` ceiling bottom 231 filled
porous. Evidence log
`ports/_shared/evidence/the_bumblezone/surface-materials-derivation-20261222.log`.

**Change (harness only):** `tools/e2e.sh` force-loads the two columns, probes `BZ_BEESWAX_FLOOR` and
`BZ_POROUS_DEPTH0` with bounded waits, asserts the three differentials (plain honeycomb absent at the
beeswax top; the filled variant and plain honeycomb absent at the depth-0 top), extends the
`BZ_SURFACE_BRANCHES` frame line with `bumble floor beeswax hive depth0 porous` and adds two inverted
SELFTEST claims. `tools/e2e.sh` and `tools/terrain_noise.py` are not part of the package, so no
package byte changed: the hosted run rebuilt the delivered 0.1.15 `.hmod` byte-identically.

**Hosted runs (Tier G, push-triggered `ubuntu-24.04` GitHub-hosted runner):**
- first attempt **51025198191**: e2e red - the beeswax probe at `(-256,44)` answered neither beeswax
  nor honeycomb. The raw biome source says bumbling there, but the material worker reads the
  **zoomed** biome (`BiomeZoom::quart_at_block`), which is floral_meadow. A harness derivation error,
  fixed by implementing the zoom in the sampler (the porous probe at `(-484,300)` was already green
  in this run);
- second attempt **51029413407**: e2e red - both new probes answered correctly, but the
  plain-honeycomb differential was asserted as an empty reply while `ctl command` always answers a
  JSON envelope (`{"chat":[],"ok":true}`). Fixed to grep for the marker;
- green **51034748466**, branch head **74fc7985**: ladder success - fmt `EXIT:0`; unit
  `test result: ok. 48 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, 0 warnings; package
  **two builds byte-identical** (`BUILD_CMP=identical`), **130,629 B**, SHA-256
  `83c0cd64013a255f8df9bb0f37fa919d250f1dd08e5d8e80cbc6a58605492f3c` (the delivered package),
  `CHECK_EXIT=0`, `FITS_EXIT=0` (*7ec3f5b made for*); `SHOT_GATE=PASS frames=12`; e2e `PASS` +
  `EXIT:0`; inverted `SELFTEST` `EXIT:1`.

**In-game lines (mirrored `e2e-human.log`):**
- `surface bumbling floor top [(-256,43,46)]: {"chat":["[Player42736] BZ_BEESWAX_FLOOR"],"ok":true}; honeycomb: {"chat":[],"ok":true}`
- `surface hive depth-0 top [(-484,94,300)]: {"chat":["[Player42736] BZ_POROUS_DEPTH0"],"ok":true}; filled: {"chat":[],"ok":true}; honeycomb: {"chat":[],"ok":true}`
- `[Player42736] BZ_SURFACE_BRANCHES floral top grass_block top-2 dirt bumble ceiling filled_porous bumble floor beeswax hive depth0 porous`

**SELFTEST (inverted, must fail):** `SELFTEST: the bumbling floor top was beehive_beeswax, not plain
honeycomb`; `SELFTEST: the depth-0 hive top was porous, not the filled variant`; then `FAIL: SELFTEST:
the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.

**No red-first run in the TDD sense, stated honestly:** the product bytes are unchanged (the rule is
already applied by the delivered package), so the ladder is green by construction; the two reds above
were harness defects. The fail-capable legs are the unmodded control (the control leg refuses the
dimension) and the inverted SELFTEST inside the same hosted run.

**No version:** evidence-only result; manifest and package stay **0.1.15** (130,629 B
`83c0cd64...`). The queued 0.1.15 snapshot/changelog were not touched. Registry `main` blob
`2b8feecdd7d53b7ed76939fc8c42fb1745ad913c` (carries up to 0.1.14); open PR **#3627**
(`Update the_bumblezone 0.1.15`) is the retained request. Nothing was published or opened here.
`licence-gate.py` exit 0; `dispatch-gate.py` exit 6 (OURS on `main` -> an Update, never an Add).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 12 frame(s), sha256 049f04a6bf9f650b4fe09fb4d908a6d56640dc6ad3a3478c1d606d5a76b14cee e36d56908ac2db7ab5e80db636cb854ca74aa2a2f8c7002d95b53d16a8d9bb98 b848519d8737e71c5ed63e7903b048913dd109b4820fe67c4b0e00b854d3a5dd bd8570ccb5974569aa656cd863a3a3e381a4794bde9b0b6b7dbd88a1ee51f0b2 fa787a6974026bdc2a44ac88b67edc54f260b739b0868d243a3722d74ec696d9 5c6839534f03c704783e049caf5786d7719605f716cb286a7d8ee23ec7b582f8 8748fa48eca1d1ef9a3ef4011c781c18251a9f145c5c6169d73e2ae3b9a18fcb 2ee5d3649da0c590208fd406597b8af0398a2a028293ba3511ac7f758fa21076 18e29a50058420fe5bf1f140e7cb9abb5e1cadea0fca633966f8b86cdcd2c061 4fb598b8d0d6d50051f9cd6df501653bb01335a90be2c0a65925c68ffe4489d8 17798565b701133e69e71070b2ad51de5cb107b523702008b0d62e0166c89440 067c0a9e8c6b66be65f39ed52b85c7ca28f2d047135db4129396b0435f0ae722, verdict recorded (pass-visual: surface-chat shows BZ_SURFACE hive top filled_porous_honeycomb_block band-end none crystal top carvable_wax and BZ_SURFACE_BRANCHES floral top grass_block top-2 dirt bumble ceiling filled_porous bumble floor beeswax hive depth0 porous; the floor/ceiling frames show their probe replies and BZ_BIOME_FUNCTION/BZ_BIOME_MOVED; the tag frames show the three tag replies and the decoded spawner tail; the maze and layouts frames show the cell_maze and ancient_hoops 9-of-9 rows; the ship/structure frames lagged their own probes and show the maze row - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-51034748466.txt), PNGs deleted

CI: backend=github (push-triggered runs 51025198191 and 51029413407 red, 51034748466 green, on the ubuntu-24.04 GitHub-hosted runner; no ROUTE_DECISION line was printed because the branch push started them); single backend: no other backend tried

## Slice 0.1.16 - the c666da0 re-cut and the surface-rule ceiling-face material

**Family:** the surface-rule material on the **ceiling face** of the depth-0 hive column `(-484,300)` - the last material outcome the rule can produce that no leg had read. It is the `## Next slice` of the 2026-12-22 "Last unread surface materials" record, executed.

**Gap line:** that record's Gaps line ("the depth-0 porous condition on the ceiling face (`stone_below`) is derived but unread in game").

**Pin re-cut (required before compiling):** `ports/tools/repin-port.sh the_bumblezone --bump patch --apply` moved `[native] horizon` to `c666da0ce8ba97d5542e9d321d40f9df10455e29` and `mixins` to `4b21053b491513f3991272cca1898e39889de06c`, staged `.horizon/sdk/` from the campaign SDK cache and removed the two retired 404 pin caches. Version **0.1.16**: 0.1.15 is already on `main` (blob `7550ccc1...`) and its queued snapshot must not be overwritten, so the re-cut's new package bytes take the next version. The staged `sdk.json`'s migration notes were read: `ChunkAccess` only gains `set_block_entity_nbt`, `ChunkGenerator::create_biomes` has a default, and `DimensionSettings` gains `flat` (covered by `..DimensionSettings::default()`); nothing the port implements breaks.

**In-flight failure diagnosed (run 51231971294, old pin 7ec3f5b, head ceaa2ca5):** the e2e asserted `the_bumblezone:porous_honeycomb_block` at `(-484,112,300)` and the game answered neither porous nor filled, but `minecraft:honeycomb_block`. The assertion was wrong, not the package: the hive porous condition is a **floor-type** `stone_depth`, and the material worker (`material_stage.rs`, `update_y(above, y - bottom + 1, ...)`) reads `stone_above` there - on a ceiling face that is the whole solid run above the face (144 blocks: 112..255), so `144 <= 1 + 0 + 0` is false and the plain honeycomb fallback paints.

**Columns derived independently (not assumed):** `tools/terrain_noise.py --surface -484 300` (the second plain-Python implementation) now models the worker's counters (`stone_above = len(samples) - bottom`, `stone_below = 1`) instead of passing 0: `ceiling bottom 112 biome the_bumblezone:hive_pillar -> minecraft:honeycomb_block`; the already-recorded columns still re-derive their measured materials (`(28,-13)` filled porous, `(64,76)` carvable wax, `(-144,-20)` grass, `(-320,-200)` filled porous, `(-256,46)` beehive beeswax).

**Change (harness only):** `tools/e2e.sh` probes `minecraft:honeycomb_block` as the primary ceiling-face block (`probe_until`) and asserts the porous and filled variants absent; the `BZ_SURFACE_BRANCHES` frame line carries `hive ceil0 plain`; the inverted SELFTEST claim requires the plain face. Neither `tools/e2e.sh` nor `tools/terrain_noise.py` is in the package.

**Hosted run (Tier G):** **51342602536**, branch `test/github-actions-the_bumblezone` at `55d3862`, `ROUTE_DECISION backend=sengi kind=full runner_label=sengi-basic-4-ubuntu-2404`. Ladder **success**, e2e **success**: fmt `EXIT:0`; unit `test result: ok. 48 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **131,378 B**, SHA-256 `85424aafd7e739097b159b90901c7c29c8f63f42b58800ab77a47234cc845048`, `CHECK_EXIT=0`, `FITS_EXIT=0` (*c666da0 made for*); mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=12`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.

**In-game line (mirrored `e2e-human.log`):** `surface hive depth-0 ceiling bottom [(-484,112,300)]: {"chat":[],"ok":true}; filled: {"chat":[],"ok":true}; honeycomb: {"chat":["[Player86379] BZ_POROUS_CEIL_PLAIN"],"ok":true}`. Control: `control dimension: {"chat":["Unknown dimension 'the_bumblezone:the_bumblezone'"],"ok":true}` - the unmodded game refuses the dimension.

**SELFTEST (inverted, must fail):** `SELFTEST: the depth-0 hive ceiling face was plain honeycomb, not porous`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.

**No red-first run in the TDD sense, stated honestly:** apart from the re-cut the product bytes are unchanged, so the ladder is green by construction; the red 51231971294 was a harness assertion defect, diagnosed above. The fail-capable legs are the unmodded control and the inverted SELFTEST inside the same hosted run.

**Registry state:** `mods/the_bumblezone.toml` on `main` is blob `7550ccc1ad6da90d4c5e6663144ac408e5e69514` (12,683 B, carries up to 0.1.15); no open PR for the id at this gate. Nothing was published or opened here; the 0.1.15 snapshot/changelog were not touched.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 12 frame(s), sha256 f32732fefa46ea6d9daac73990a4b5e1a95a12b98bc8b8c8b50bb1aef94bc702 a94c532026c7a71ce66e9e65b88df4ef80e6a8bc56cc36aeaed188dd60000f4e e8dacb48968755e9000070a495e6b23566f0a4c2ecb5e58b6e5c935db717de42 245d50ee4c272886f542733119de7fdd19f13c8da9ebe7b16376a6ec314c3b50 42c0980c7823441556fd0fadf7ef3d7aa5183bf8a5da61df5dbb4a9919b31c27 d687f9b25324debfec98a1401feadfaf6713fe8ce3df855821bc96b52f0ab6d1 fd582b1e784e4199b30a2eca4a2143b4f86ad4e43e3159c9df86d0e875e082b9 a5c1bbc119896c249f4350a4420611833df34656748ba0ddc5c18ea9b4633ac2 a933bb584db64dc0c96b0379190f0b814d33f9fbbc1da3698184728f15c01800 e5f11b9d0abcdcd7656dd5f29f3d7bb32579fd98d6f1acc481af02326695656e 1051b37d0e05a9fedefe6f56b7280212189bd990029f01575915d53411b1e4eb 56337b7db12cc27237e26de745d425be931a4fa86047f54d91b1927d56ebf47a, verdict recorded (pass-visual: the surface frames carry the BZ_SURFACE and BZ_SURFACE_BRANCHES lines exactly as parsed, including the new `hive ceil0 plain`; the ceiling/floor frames show their probe replies and BZ_BIOME_FUNCTION/BZ_BIOME_MOVED; the tag frames the three tag replies and the decoded spawner tail; the maze and layouts frames the cell_maze and ancient_hoops 9-of-9 rows; the ship and structure frames lagged their own probes and show the maze row - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-51342602536.txt), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=51342602536 runner_label=sengi-basic-4-ubuntu-2404); single backend: no other backend tried

## Next slice

**Family:** the level-reset family re-check at c666da0 - the pin that was `blocked(level_reset:R11)` now has `hook:levels_reset`, `Hooks::levels_reset`, `RuntimeLevels::reset_vanilla` and `LevelResetError` in the staged surface (measured this dispatch: 6 matches each for `levels_reset`/`reset_vanilla`, 0 at 7ec3f5b; `configured_feature` also moved 0 -> 2 with a `place_feature` handle, while `PlacementModifier` stays 0).

**Gap line:** the `blocked(level_reset:R11)` row ("`surface.json` has 0 matches for `levels_reset` and `reset_vanilla`; ... registry rule R11 refuses the required `[native] level_reset` manifest key").

**Tier fit:** `deep` worldgen - first a gate: read `LevelsResetEvent`/`RuntimeLevels` and check whether registry rule R11 still refuses `[native] level_reset`; if it is accepted, decide from the jar's dimension data whether the port carries a reset (a carried vanilla override rewrites a saved world's terrain on reload) and implement the smallest faithful use; if it is still refused, record the fresh evidence and stay blocked (evidence-only, no version).

**Concrete `ctl` assertion (only if the manifest key is accepted):** in the scratch world, set a marker block with `execute in minecraft:overworld run setblock`, invoke the reset with a new seed, and assert `ctl block` at that position no longer reads the marker and a known column reads the new seed's terrain, while a no-reset control keeps the marker; the unmodded control refuses the mod command; `SELFTEST=1` (inverted: the marker survives) ends `EXIT:1`.

## Top-up dispatch 2026-12-23 - the tower, grove and arena layouts re-requested (already delivered at c666da0, no-op)

**Family:** the brief `var/migration/brief-slice-the_bumblezone-next.md` asks for the remaining layout families placed in game - the Tower family on `sempiternal_sanctum_blue`, the Grove family on `cherry_veteran_tree`, the Arena family on `ancient_hoops` - with exact reads `blue_concrete` at [0,75,0], `cherry_log` at [12,42,12] and `polished_blackstone` at [1,39,0].

**Re-verified before acting - the family is already delivered and already proved at this pin:**
- Delivered 2026-12-21 by the top-up dispatch (hosted green **50830501494** at 7ec3f5b: the three placements, the three exact reads + column scans, the control refusals, the inverted SELFTEST claims and a captured frame).
- The current c666da0 e2e **re-ran the same legs** in hosted run **51342602536** (package 0.1.16; `ROUTE_DECISION backend=sengi kind=full runner_label=sengi-basic-4-ubuntu-2404`; ladder fmt `EXIT:0`, unit `48 passed`, clippy `EXIT:0`, two builds byte-identical, `CHECK_EXIT=0`, `FITS_EXIT=0`, `SHOT_GATE=PASS frames=12`; e2e `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`):
  - `sanctum shell at [0,75,0]: {"block":"minecraft:blue_concrete","loaded":true,"pos":[0,75,0],"state":"minecraft:blue_concrete"}; first blue_concrete in column [0,*,0]: 75`
  - `tree trunk at [12,42,12]: {"block":"minecraft:cherry_log","loaded":true,"pos":[12,42,12],"state":"minecraft:cherry_log[axis=y]"}; first cherry_log in column [12,*,12]: 42`
  - `hoops wall at [1,39,0]: {"block":"minecraft:polished_blackstone","loaded":true,"pos":[1,39,0],"state":"minecraft:polished_blackstone"}; first polished_blackstone in column [1,*,0]: 39`
  - control: `There is no structure with type "the_bumblezone:sempiternal_sanctum_blue"`, `... "the_bumblezone:cherry_veteran_tree"`, `... "the_bumblezone:ancient_hoops"`; the SELFTEST legs echo `the tower/grove/arena id was registered, not unknown` and `... placed blocks, not nothing`.

**Expected values re-derived from the product, not the note:** `src/structure_data.rs` rows `sempiternal_sanctum_blue` absolute 74 box [63,74,63], `cherry_veteran_tree` absolute 41 box [25,22,25], `ancient_hoops` absolute 38 box [9,20,5] (all `project_start_to_heightmap: None`); `src/runtime.rs` `LAYOUTS` maps them to `Tower`/`Grove`/`Arena` with primaries `blue_concrete`/`cherry_log`/`polished_blackstone`; `tower` writes the perimeter at every y, `grove` the trunk at [width/2, y, depth/2], `arena` the yard wall at [x, 1.., 0] with the gate at width/2..+1 - hence exactly [0,75,0], [12,42,12] and [1,39,0].

**Pin/package facts:** `horizon-mod.toml` 0.1.16 at `[native] horizon c666da0ce8ba97d5542e9d321d40f9df10455e29` / `mixins 4b21053b491513f3991272cca1898e39889de06c`; delivered `the_bumblezone.hmod` 131,378 B SHA-256 `85424aafd7e739097b159b90901c7c29c8f63f42b58800ab77a47234cc845048` (the hosted run's bytes).

**No version and no new hosted run:** the family's product bytes are unchanged and its assertions are already green at this pin, so the red-first step cannot be written without rigging it (AGENTS.md: do not redo verified work). Evidence-only dispatch; no product byte changed; version stays 0.1.16 (next unused 0.1.17).

**Gate state (this dispatch):** `licence-gate.py` exit 0 (assets-ARR only, code LGPL-3.0-only -> dispatchable); `dispatch-gate.py` exit 6 (registry OURS on main -> an Update, never an Add); `precheck-mod.py` exit 0 but its verdict still says "someone else ported it" from a stale ownership list - `dispatch-gate` is the authority on ownership (the 0.1.14 section records the same discrepancy). Registry `main` newest is 0.1.16 (brief fact); nothing was published or opened here.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (no new e2e in this dispatch: the family was already delivered and its legs re-ran green inside hosted run 51342602536 at c666da0; this dispatch is evidence-only and changes no product bytes), no frames, no visual claim
CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=51342602536 runner_label=sengi-basic-4-ubuntu-2404, the delivered evidence run; this dispatch ran no CI because the family is already delivered); single backend: no other backend tried

## Level-reset family re-check at c666da0 (2026-12-23, evidence-only, no new version)

**Family:** the level-reset family - `hook:levels_reset`, `Hooks::levels_reset`,
`RuntimeLevels::reset_vanilla` and `LevelResetError` - re-checked at the campaign pin c666da0.
This is the 0.1.16 record's `## Next slice`, executed.

**Gap line:** the `blocked(level_reset:R11)` row ("`surface.json` has 0 matches for `levels_reset`
and `reset_vanilla`; ... registry rule R11 refuses the required `[native] level_reset` manifest key").

**Measured at c666da0 (fresh, this dispatch):** `ports/_shared/sdk/c666da0/surface.json` carries
**6** matches each for `levels_reset` and `reset_vanilla` - `hook:levels_reset` (:28933, target
`Game::native_levels_reset` :28937), `method:Hooks::levels_reset` (:77114, signature
`fn levels_reset(&self, _: &mut dyn ServerHost, _: &mut LevelsResetEvent)` :77117),
`method:RuntimeLevels::reset_vanilla` (:87217, `fn reset_vanilla(&mut self, _: i64) -> Result<(), LevelResetError>` :87220) - plus `type:LevelResetError` (:178429, 15 mentions, with a
`Busy` variant :178482) and `type:LevelsResetEvent` (:178756, 3 mentions).

**R11 is closed, not a refusal:** the pin's manifest schema has `pub level_reset: bool`
(`crates/horizon-mod-package/src/manifest.rs:256`) and its docs state "Set `level_reset` in the
`[native]` section (default off) ... `level_reset = true`" (`docs/modding/src/reference/manifest.md:88-96`);
the game grants it from the loaded package's own declaration (`level_reset.rs:32-37`,
`native_world_request.rs:245`). The 2026-11-22 note in `var/autopilot/PLAN.md:199-200` was measured
with the stale installed `cargo-horizon-mod` binary; the 2026-12-09 tectonic re-check
(`ports/_shared/evidence/tectonic/repin-11cd443/REPORT.md` §3) already measured the pin's own tool
accepting `[native] level_reset = true`.

**Why nothing is implemented:** `reset_vanilla` regenerates only the Overworld, the Nether and the
End. The port has no faithful use for it: the jar's `data/minecraft/` is **84 entries of tags only**
(0 `worldgen`, 0 `dimension` - the one non-tag entry is the directory itself), the upstream source
has **0** `level_reset|reset_vanilla|LevelReset` matches, and its dimension config has no
override/reset option. Declaring the key and hook would reset vanilla to vanilla - a footgun with
no payoff (the tectonic ruling). No product byte changed.

**No version:** evidence-only; manifest and package stay **0.1.16** (131,378 B, SHA-256
`85424aafd7e739097b159b90901c7c29c8f63f42b58800ab77a47234cc845048`). Registry `main` newest is
0.1.16 (brief fact; `dispatch-gate.py` exit 6: OURS on main -> an Update). Nothing was published or
opened here.

**Evidence:** `ports/_shared/evidence/the_bumblezone/level-reset-gate-c666da0.log`.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: headless (evidence-only: no in-game leg ran - the level-reset family has no use in the_bumblezone's artefact, so there is nothing a frame could assert; the hook and the [native] level_reset key exist at c666da0 but the port carries no reset), no frames, no visual claim
CI: backend=sengi (delivered evidence: ROUTE_DECISION backend=sengi kind=full run=51342602536 runner_label=sengi-basic-4-ubuntu-2404 at c666da0; this evidence-only dispatch ran no CI because no product byte changed); single backend: no other backend tried

## Next slice

**Family:** the configured-feature family re-check at c666da0 - `LevelRef::place_feature` now exists
(`surface.json:109889`, signature `fn place_feature(self, _: &mut dyn ServerHost, _: &str, _: [i32; 3]) -> Result<bool, PlaceFeatureRefusal>` :109892; `configured_feature` 2 matches,
`place_feature` 4), while `PlacementModifier` stays **0** and the 21 custom Java feature types the
nine biomes reference are still unimplemented.

**Gap line:** the coverage row `configured / placed features | blocked(feature-type-not-implemented)`
and the 0.1.3 record's decision that the steps stay empty.

**Tier fit:** `deep` worldgen, gate first: read the `place_feature`/`PlaceFeatureRefusal` entries and
decide whether a registrar for a mod's own configured feature exists (the handle PLACES an installed
feature; it may not REGISTER one); if not, record the fresh evidence and stay blocked (no version).
If it does, carry one biome's feature data from the jar values with the zero-byte contract pattern
and extend the `/the_bumblezone features <biome:id>` readout to name a carried placed id in its step
with its registered type.

**Concrete `ctl` assertion (only if the registrar appears):** `ctl chat "/the_bumblezone features the_bumblezone:hive_pillar"` prints a carried placed id in its decoration step, while the unmodded
control answers `Unknown or incomplete command` and `SELFTEST=1` (expecting empty steps) ends `EXIT:1`.

## Slice 0.1.17 - the carried feature type: beehive_beeswax_boundaries

**Family:** the configured-feature family re-check at c666da0 and its first carried member. The pin now has a feature-type registrar and a feature-placement handle, so one of the jar's 21 custom feature types is implemented and its placed feature carried into a biome's decoration step.

**Gap line:** the coverage rows `biome carvers / configured features` and `configured / placed features` (both blocked since 0.1.3) and the 0.1.3 decision that the steps stay empty.

**Gate first (fresh at c666da0):** `ports/_shared/sdk/c666da0/surface.json` answers `configured_feature` **2**, `place_feature` **4** (`handle:LevelRef::place_feature` at :109889, `fn place_feature(self, _: &mut dyn ServerHost, _: &str, _: [i32; 3]) -> Result<bool, PlaceFeatureRefusal>` at :109892, and `place_placed_feature`), `PlacementModifier` **0**, `register_feature` 3 (the handle `Registrar::register_feature_type`), `FeatureType` 12 and `FeaturesRegistrar` 6. The registrar is `Registrar::register_feature_type<T: FeatureType>(name, config, ty)` (`horizon-mod-vocab/src/parts/features.rs:20`): a mod registers a type with a config schema, and a data-pack `worldgen/feature/` file whose `"type"` names it is decoded by the game and placed through the mod's code (`world/feature_type.rs:1-12`, `decode_feature_config` :189; the JSON's config fields sit flat next to `type`). So a mod's own configured feature **is** expressible at c666da0: the type is code, the instance is data. `PlacementModifier` stays 0, so a placed feature may use only the game's own modifiers.

**Pick from the jar (measured):** `beehive_beeswax_boundaries` is the one custom type whose Java body needs only content the port carries. `BeehiveBeewaxBoundaries.place` writes `beehive_beeswax` (registered since 0.1.15) at the level's bottom seven and top six layers, thinned by `(diff - 4) / 3f < nextFloat()`; its config is empty and its placement list is empty. The other simple types need unported blocks, entities, NBT templates or a custom placement modifier (`web_wall` nests a feature that needs `random_3d_cluster_placement`, `honeycomb_holes` needs NBT templates, `stone_tipped_spikes` needs jar block tags and mod blocks).

**Carry (values only, zero jar bytes):** `tools/feature_contract.py` now also records every placed feature's placement list; `tools/gen_feature_data.py` writes the authored 26.3 `worldgen/feature/beehive_beeswax_boundaries.json` (`{"type": "the_bumblezone:beehive_beeswax_boundaries"}`) and `worldgen/placed_feature/beehive_beeswax_boundaries.json` (`placement: []`, refused if the jar's list were non-empty) into both data roots; `tools/gen_biomes.py` puts the placed id into hive_pillar's jar step 0 (from the contract; a step past the authored 7 is refused). All `--check` gates green; `check_provenance.py` stays at **0** jar-derived asset bytes.

**Change (product):** `src/lib.rs` gains `BzBeeswaxBoundaries` (the `FeatureType` glue: the wax block resolved once at startup, each row written through `FeatureContext::set_block` with no update flags, the random drawn only on the rows past the fourth edge layer as the jar does) and registers it in `register()`. `src/runtime.rs` gains `wax_boundary_layers` (the 13 rows in the jar's draw order: ceiling top-down, floor bottom-up), `wax_layer_threshold` (the jar's per-row chance) and `CARRIED_TYPES` = the one type; `features_line` now names each carried placed id with its step. Version **0.1.17**.

**Upstream defect fixed:** the jar adds `origin.y` to the absolute layer index (`mutable.set(origin).move(x, y, z)` with `y` from `getMinY()`/`getGenDepth()`): during decoration the origin is `[chunk.x * 16, 0, chunk.z * 16]` (`generator_decoration.rs:381`), so the addition is inert there, and from `/place feature` at any other height it writes out of bounds. The port writes the absolute level layers and records the difference; x/z stay origin-relative as the jar has them.

**In-game assertion (fail-capable):** `place feature the_bumblezone:beehive_beeswax_boundaries 8 0 8` answers `Placed "the_bumblezone:beehive_beeswax_boundaries" at 8, 0, 8`; the server probes read `BZ_WAX_FLOOR` at [8,0,8] (always written, diff 0), `BZ_WAX_CEILING` at [8,255,8] (diff 1) and no wax at [8,100,8]; `ctl chat "/the_bumblezone features the_bumblezone:hive_pillar"` prints `... 14 types (1 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0)`; the unmodded control answers `Unknown or incomplete command` for the readout and `Can't find element 'the_bumblezone:beehive_beeswax_boundaries' in registry 'minecraft:worldgen/feature'` for the place; `SELFTEST=1` ends `EXIT:1`.

**Red first:** run **51411234160** (`test/github-actions-the_bumblezone`): fmt `EXIT:0`; exactly the three new tests failed - `the_carried_types_are_referenced_by_the_biomes` (`left: [] right: ["the_bumblezone:beehive_beeswax_boundaries"]`), `the_features_readout_prints_the_jar_lists` (`(0 carried)` vs `(1 carried); carried ...`), `the_wax_boundaries_follow_the_jars_layers` (`left: 0 right: 13`) - `test result: FAILED. 47 passed; 3 failed`; the e2e job was skipped by the `needs: ladder` gate. (An earlier attempt **51408773844** was red on a test compile error - `[&str; 0]` vs `[&str; 1]` - recorded honestly as not the TDD red.)

**Intermediate attempts (not the green, recorded honestly):** **51413083552** red on `cargo fmt --check` (the one-line register call); **51415021721** ladder green (package 135,812 B `20d18368...`) but e2e red on the control grep wording (`Can't find element ...` did not match `unknown`); **51419575987** ladder + e2e success but the SELFTEST leg aborted early at the wax claim (it grepped the block name from a reply that carries the `BZ_WAX_FLOOR` marker) - fixed in the harness.

**Green:** run **51429130749**, branch `test/github-actions-the_bumblezone` at `2f71b96` (push-triggered, `ubuntu-24.04` GitHub-hosted runner). Ladder: fmt `EXIT:0`; unit `test result: ok. 50 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **135,812 B**, SHA-256 `20d18368c9512cce1088696274522c2c5ddc201ec791f7cba91bd107c5621548`, `CHECK_EXIT=0`, `FITS_EXIT=0` (*c666da0 made for*); mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=13`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1` (`SELFTEST: the readout carried a placed id, not an empty list`; `SELFTEST: the placed feature wrote its wax, not nothing`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)`). The same package bytes were also built by run 51419575987 (a harness-only difference), so two independent hosted builds agree.

**In-game lines (mirrored `e2e-human.log`):**
- `place feature: {"chat":["Placed \"the_bumblezone:beehive_beeswax_boundaries\" at 8, 0, 8"],"ok":true}`
- `server floor [8,0,8]: {"chat":["[Player63782] BZ_WAX_FLOOR"],"ok":true}`; `server ceiling [8,255,8]: ... BZ_WAX_CEILING`; `server middle [8,100,8]: {"chat":[],"ok":true}`
- `the_bumblezone:hive_pillar features: 17 entries in steps 0,3,4,5,6,8; carvers 0; 17 placed ids -> 14 types (1 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0)`
- control: `Can't find element 'the_bumblezone:beehive_beeswax_boundaries' in registry 'minecraft:worldgen/feature'`.

**Registry state (re-measured at the gate):** `mods/the_bumblezone.toml` on `main` is blob `3fb5c592070231bb81cabcfef7d6f8f00910e21d` (13,540 B) carrying up to 0.1.16; no open PR for the id. Nothing was published or opened here. `licence-gate.py` exit 0; `dispatch-gate.py` exit 6 (OURS on `main` -> an Update, never an Add).

**Gaps:** 20 of the jar's 21 custom feature types are still unimplemented (each needs unported blocks/fluids/entities/NBT templates); `PlacementModifier` has no registrar, so a placed feature may use only the game's modifiers; the jar declares no carvers, and the other biomes' references to the carried feature stay uncarried. Step mapping caveat: the entry goes at the jar's step index into the authored 7-step array; only step 0 is carried and it is the first step in both versions (the jar is 1.21.1 with 11 steps).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 13 frame(s), sha256 1317249d15cfd1bec775601dc0d85ad5df437fd09313050696bb4cd5bf5b1880 2fb3adda39aeb1083c1a1d9bb70d8fdcc55332f3143bf354fad1da792c610199 207b4ebef4f340b1c7dfe5515c74f95f9d2ae450c98a431f7be0d3458e397a06 acae51bbe433dbd5b2ba964f6176d3ad050880f3f65285c564a267e7fe02fcec 6a6283b822bcda699cee26086f6a28ac683a36248242967f1eaf5a548e00312a 1bdc7317952c111f8fad6ce485121e4462a6294911cf0e323b479f94e4d96c6d 7f2cfd10ece57e7b8bcb9a796e4354ab196af0bba7d18316366780555381d368 467bad47ef5e5c057fe7ac59aa8b2c3639389754cb48043e391b14ff8d693fe5 dcd3d1ed4ee0e49be20fb5ec561b1e134ae6fbfd4ca8bfbf454da8305c70301e 8274448712622fb915d703ff4110e42b1ab75a318ea54102920c53b19c55b490 0f564035b21af5d5a53af0f2f8eb90cbe1e9ebdee3ac003fd2e919dd81c82d5a 07fa7a7e5afd89747ad89e6ab16e55b154a847cb453841b908ee07daad6f2208 78b5dbcebf31f85277cb68d7f3c96582026bea4274595bc0f930ccf27202b176, verdict recorded (pass-visual: the wax frame shows the place reply, BZ_WAX_FLOOR, BZ_WAX_CEILING and BZ_WAX_BOUNDARIES floor wax ceiling wax middle not-wax; every other frame shows its probe replies as parsed, the ship/structure frames lagging their own probes - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-51429130749.txt), PNGs deleted

CI: backend=github (push-triggered run 51429130749 on ubuntu-24.04; the last printed route was ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04 for dispatch 51419575987); single backend: no other backend tried

## Next slice

**Family:** the decoration path of the carried feature - prove that hive_pillar's step 0 actually runs the placed feature during chunk generation, not only through `/place feature`. The readout proves the step names the carried id and `/place feature` proves the type; no leg yet proves the biome step executes it in worldgen.

**Gap line:** this section's coverage rows and the 0.1.3 record that the steps were empty.

**Tier fit:** `deep` worldgen, harness-only: in a fresh BZ world, force-load a hive_pillar chunk and read a bottom-layer cell before any `/place`; the wax must already be there from decoration.

**Concrete `ctl` assertion:** in `the_bumblezone:the_bumblezone`, `execute in the_bumblezone:the_bumblezone if block <x> 0 <z> the_bumblezone:beehive_beeswax run say BZ_WAX_DECORATED` answers true in a hive_pillar chunk (the carried placed feature ran from the biome step) while a cell in a biome that does not carry it stays honeycomb; the unmodded control refuses the dimension; `SELFTEST=1` (inverted: the cell is plain honeycomb) ends `EXIT:1`.

## Slice 0.1.18 - the decoration path: hive_pillar step 0 runs the carried placed feature in worldgen

**Family:** the `## Next slice` of 0.1.17 - prove the carried placed feature executes
from hive_pillar's step 0 during chunk generation, not only through `/place
feature`. The readout proved the step names the id and `/place feature` proved the
type; no leg had proved the biome step itself.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features` (partially carried since 0.1.17) and the 0.1.3
record that the steps were empty.

**Gate first (fresh at c666da0):** `ports/_shared/sdk/c666da0/api-source/crates/
horizon-mod-vocab/src/world/chunk_generator.rs:97-112` declares `VanillaStages
{surface, carvers, structures, features}` and documents `features` as "the placed
features of the level's biomes" (:110-111); the default is none of them. The game
runs the FEATURES status for a mod generator only when it asks for it:
`horizon-world/src/worldgen/generator/mod_terrain.rs:307-329` refuses a generator
that asks for features with no placed-feature data, or one the game cannot place.
The decoration itself (`horizon-world/src/worldgen/decoration.rs:202-209`,
:233-257, :285) takes the chunk origin as the feature origin, selects each
biome's step list from the biomes present in the 3x3 chunk neighborhood, and
`placement/chain.rs:226-228` calls the feature once at that origin for an empty
placement list (the carried contract's `placement: []`). The port asked only
`surface: true`, so the FEATURES status never ran and the step-0 entry was inert
during generation. Verdict: expressible; the fix is the stage request.

**Change (product, one line):** `src/lib.rs` `terrain_stages()` now returns
`VanillaStages { surface: true, features: true, .. }` and `BzChunkGenerator::
vanilla_stages` answers it; the unit test `the_generator_runs_the_biomes_decoration`
asserts surface + features on and carvers/structures off. Version **0.1.18**.

**Change (harness, `tools/e2e.sh`):** a decoration phase before the `/place
feature` leg - it searches a chunk whose y=0 quart is hive_pillar with the
registered source's own readout (`/the_bumblezone dimension <x> 0 <z> 20261105`),
force-loads it, waits for the generated floor, then reads y 0 for
`the_bumblezone:beehive_beeswax` and `minecraft:honeycomb_block` before any
`/place`; it captures a baseline + chat frame pair; the control leg probes the
same cell on the unmodded game; `SELFTEST=1` inverts the plain-honeycomb claim.
The two y=250 ceiling probes became material-agnostic (`unless block … air`,
`settled_solid`), because the feature now writes the level's top six layers
(250..255) in decorated hive chunks - the run-top claim is unchanged.

**In-game assertion (fail-capable):** `decoration chunk [3712,0,3200] is
hive_pillar (the source's own readout)`; after `forceload add 3712 3200`,
`execute in the_bumblezone:the_bumblezone if block 3712 0 3200
the_bumblezone:beehive_beeswax run say BZ_WAX_DECORATED` answers
`[Player…] BZ_WAX_DECORATED` and the plain-honeycomb probe answers nothing;
control `Unknown dimension 'the_bumblezone:the_bumblezone'` (and the wax probe
refused with `Unknown block type 'the_bumblezone:beehive_beeswax'`);
`SELFTEST=1` ends `EXIT:1` (`SELFTEST: the decorated cell was wax, not plain
honeycomb`, then the final inverted-claims fail line).

**Red first:** run **51438512884** (`test/github-actions-the_bumblezone` at
`4d96833`): `tests::the_generator_runs_the_biomes_decoration ... FAILED` -
`the biomes' placed features run at the FEATURES status` - `test result: FAILED.
50 passed; 1 failed` `EXIT:101`; the e2e job was skipped by the `needs: ladder`
gate. (An earlier push **51435963009** was red on `cargo fmt --check` for the
macro-argument wrapping - recorded honestly, not the TDD red.)

**Intermediate attempts (not the green, recorded honestly):** **51440691318**
ladder green (package 136,292 B `fb3b1394…`), e2e red: the decoration leg itself
passed (`BZ_WAX_DECORATED`, plain probe empty) but the control leg's wax probe
assertion demanded "unknown dimension" while the unmodded game refuses the
unknown block id first (`Unknown block type 'the_bumblezone:beehive_beeswax'`);
**51448183482** ladder green, e2e red on the same control assertion - the
marker grep matched the refused command's echo text, not an executed `say`.

**Green:** run **51451641321**, branch `test/github-actions-the_bumblezone` at
`35fd5eb` (push-triggered, `ubuntu-24.04` GitHub-hosted runner). Ladder success:
fmt `EXIT:0`; unit `test result: ok. 51 passed; 0 failed` `EXIT:0`; clippy
`-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds byte-identical**
(`BUILD_CMP=identical`), **136,292 B**, SHA-256
`fb3b1394b07387ddc38e145d80faab71204e2672fc951314f006b0e736317096`,
`CHECK_EXIT=0`, `FITS_EXIT=0` (*c666da0 made for*); mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=15`). E2E
`PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.

**In-game lines (mirrored `e2e-human.log`):**
- `decoration chunk [3712,0,3200] is hive_pillar (the source's own readout)`
- `generated floor [3712,0,3200]: {"chat":["[Player17453] BZ_DECO_READY"],"ok":true}`
- `decorated floor [3712,0,3200]: {"chat":["[Player17453] BZ_WAX_DECORATED"],"ok":true}`
- `decorated floor plain honeycomb [3712,0,3200]: {"chat":[],"ok":true}`
- control: `Unknown dimension 'the_bumblezone:the_bumblezone'`; `Unknown block type 'the_bumblezone:beehive_beeswax'`

**Coverage rows updated:** `the_bumblezone:chunk_generator id` (the surface stage
and now the features stage), `biome carvers / configured features` and
`configured / placed features` (the biome step now executes the carried feature
during generation). Gaps unchanged otherwise: 20 of the jar's 21 custom feature
types, no `PlacementModifier` registrar, no carvers in the jar, the other biomes'
references uncarried. `check_provenance.py`: **0** jar-derived asset bytes.

**Registry state (at the gate):** `mods/the_bumblezone.toml` on `main` is the
0.1.16 entry (sha256 `85424aaf…`); open PR **#3824** (`Update the_bumblezone
0.1.17`) is the retained request; this slice's 0.1.18 is for the orchestrator to
publish. `licence-gate.py` exit 0; `dispatch-gate.py` exit 6 (OURS on main ->
an Update, never an Add).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 15 frame(s), sha256 551f43364c0b877de36a933fb000643c9ecc059377359fc01976fadd41749d2e 3cdaafccb7eee8cc39ba6593ef88a57873a5fc3914aca3d48b4de968670cbf28 c3be5e25aa5168234a5c8cd2f8fb96e17900cd40c53fd26e71763d943ea35d08 1096641bb1650947327ae3f443d12a237cb55909ff7c42c5551ffc69dd3c5269 38497821dd4afe270e9012323167e7c8953eeffabbdbbf994fd95f6e3cb9bbca 6111dedfcc24033b5f769aa852a6a9006985e2ad67765846c9b8eefb9f5520fb 6d94a5e4de27ae8629dc4aac65c15aee014f113a09ed3383a69ddcd34ddbf922 90a6b0975312d3109ac5b62c2bed0b12c55ed4e928926d180d9a36fea38f1028 7843a8e68bd2497e76ffaf4f9093279a6ad489a2f69cdda3295a9ab0bd921ca6 845392ce0e76e04e21d8f0d66e8b7709207bae7ed189644f56b9d2ac5abc249c 458d2f4c6772cb6c5e372affa1380d252b9d418bfc8351c832e9402b400f8ad1 f199dccba035c59e6fcf672c9c604f352bbc08fa5bb83e0fee995755d929ad3b 4a5bbdd8366d3cb13b266f49b32c2df55aee781985cb4fbe3ea5d7903d8e1c02 e3616546b7d87f7fe03482360b25c12534418334f90c2ce727a5ca9a290aaa67 ff3356e0789d81a6bcbaf511e23ad22cd736eb80464f8d06d44edc5d5115653c, verdict recorded (pass-visual: the decoration frame shows the force-load marker, BZ_DECO_READY, BZ_WAX_DECORATED and BZ_DECORATION hive chunk 232,200 wax yes plain no - the search-match probe line had scrolled out of the chat window, recorded; the floor/ceiling frames show every probe marker and their added BZ_BIOME_FUNCTION/BZ_BIOME_MOVED lines; the surface frame shows the asserted BZ_SURFACE/BZ_SURFACE_BRANCHES words; the tag frame the three tag replies; the wax frame the place reply and floor/ceiling/middle wax reads; the ship/structure/maze/layouts frames lagged their own probes and show the preceding rows - recorded, not hidden; file ports/_shared/evidence/the_bumblezone/visual-verdict-51451641321.txt), PNGs deleted

CI: backend=github (push-triggered run 51451641321 on ubuntu-24.04; the dispatch attempt for the red run printed ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04 and was refused at admission on the queue backlog, so branch pushes started every run); single backend: no other backend tried

## Slice 0.1.19 - ee172b7 re-cut and the thinned boundary wax rows in worldgen

**Family:** the decoration path of the carried placed feature `the_bumblezone:beehive_beeswax_boundaries` — its four thinned boundary rows (y 5/6 floor, y 250/251 ceiling) in chunk generation. This is the `## Next slice` of 0.1.18.

**Gap line:** the coverage rows `biome carvers / configured features` and `configured / placed features` (partially carried since 0.1.17, decoration path proved in 0.1.18), and the 0.1.18 `## Next slice` requiring `wax_layer_threshold` (2/3 and 1/3) to be asserted over N columns.

**Pin re-cut (required before compiling):** `ports/tools/repin-port.sh the_bumblezone --bump patch --apply` moved `[native] game` to `26.4.1`, `[native] horizon` to `ee172b7b26ebc080a62d0914363e5e3c4de68c84`, `mixins` stayed `4b21053b491513f3991272cca1898e39889de06c`, staged `.horizon/sdk/` from `ports/_shared/sdk/ee172b7/`, and bumped the manifest/Cargo version to **0.1.19**. `Cargo.toml` version and the manifest description match; 0.1.18 is already on `main` (sha256 `fb3b1394…`, no open PR at the gate).

**Gate first (measured before editing):** `licence-gate.py` exit 0 (`assets-ARR only, code=LGPL-3.0-only`); `dispatch-gate.py` exit 6 (OURS on `main`, an Update never an Add); `precheck-mod.py` exit 3 (precheck's stale registry-owner cache, overridden by the refreshed `registry-owners.json` and direct `main` blob check); `main` newest version 0.1.18, no open PR. At ee172b7 the pin's `horizon-core/src/random/worldgen.rs` and `random.rs` provide the exact stream the decoration path hands a placed feature (`WorldgenRandom<XoroshiroRandom>` wrapped bit adapter, `set_decoration_seed(world_seed, chunk.x*16, chunk.z*16)`, `set_feature_seed(feature_seed, 0, 0)`), and `horizon-world/src/worldgen/decoration.rs:202-209, :281-285` and `generator_decoration.rs:604` show the origin and the shared random. The carried feature is the only entry of hive_pillar's step 0.

**Product:** unchanged apart from the required ee172b7 re-cut (0.1.19 manifest identity + description). Evidence-only slice; no `src/*.rs` change.

**Harness and oracle (the actual work):**
- `tools/wax_oracle.py` (new): an independent plain-Python derivation of the feature's four thinned rows at a decorated chunk — Xoroshiro128++ with the Stafford-13 seed mix, the wrapped `WorldgenRandom` bit adapter (its `next_long` sign-extends both 32-bit halves), the decoration/feature seeding above, and the feature's draw order (ceiling top-down 255..250, then floor 0..6; one `nextFloat()` per 16x16 cell for rows with `diff > 4`, written when `(diff-4)/3 < draw`). `--selftest` replays the pin's own `next_gaussian` bit vectors (`horizon-core/src/random.rs`) **and** the pinned Java oracle for the wrapped adapter (`random/worldgen/oracle_tests.rs`: `XoroshiroRandom(0)` bound draws 0,2,2 then next_long `2160572957309072155`; wrapped 0,12,4 then `2160572956399813066`; `setDecorationSeed(0,16,-32) = -7422581477381670832`, `setFeatureSeed(..,3,2)` draws 4,9). `--check-e2e` verifies the eight masks hard-coded in `tools/e2e.sh`.
- `tools/e2e.sh`: (1) fixed the decoration chunk search to read only the *new* chat lines (jq array multiset diff of `ctl messages 20` before/after the probe) instead of grepping a whole 10-line chat window; the 0.1.18 search had matched a stale `hive_pillar` reply from probe #10 and landed on a pollinated_fields chunk (whose 3x3 neighbourhood happened to contain hive_pillar), so its log line calling chunk [3712,0,3200] hive_pillar was false. The fixed search picks chunk (216,264) = [3456,0,4224], whose own quart is `the_bumblezone:hive_pillar (0)`. (2) added the thinned-rows phase: 16-cell `if block the_bumblezone:beehive_beeswax` probes along z=8 (x=0..15) and x=8 (z=0..15) for each of y 5, 6, 250, 251 (128 probes), compared against the oracle's exact 16-bit masks; the always-filled rows y 4 and y 252 must be all wax at z=8; the interior cell [3464,100,4232] must not be wax; `BZ_WAX_THINNED` say line + baseline/chat frame pair in the same default e2e leg. (3) SELFTEST inverted claim: the thinned rows are all wax (no thinning), which is false and ends `EXIT:1`. (4) control leg's `place structure` refusal now accepts both 26.3's `There is no structure with type` and ee172b7/26.4.1's `Can't find element '...' of type 'minecraft:worldgen/structure'`.
- `tools/carry.py --check`: removed `data/the_bumblezone/worldgen/feature` from the blanket blocked-family list and allow-listed the one carried feature file (pre-existing stale check from 0.1.17, when the feature-type registrar landed); every `--check` tool gate is now green.
- `check_provenance.py`: **0** jar-derived asset bytes.

**In-game assertion (fail-capable, mirrored `e2e-human.log` of run 51668535537):**
- `search reply [3456,0,4224]: the_bumblezone:the_bumblezone | ... | layers 7 | biome the_bumblezone:hive_pillar (0)`
- `decoration chunk [3456,0,4224] is hive_pillar (the source's own readout)`; `BZ_DECO_READY`, `BZ_WAX_DECORATED`, plain-honeycomb probe empty.
- `thinned rows chunk [216,264]:`
  `y 4 (z=8, full): 1111111111111111`, `y 252 (z=8, full): 1111111111111111`;
  `y 5 (z=8, 1/3): 0010011111101111`, `y 6 (z=8, 2/3): 1010010111001000`,
  `y 250 (z=8, 2/3): 0100000100010100`, `y 251 (z=8, 1/3): 1100110110111100`;
  `y 5 (x=8, 1/3): 1111011111001111`, `y 6 (x=8, 2/3): 0000001110000011`,
  `y 250 (x=8, 2/3): 0000000100000011`, `y 251 (x=8, 1/3): 0001100110111011` — all eight got == want;
  `middle [3464,100,4232]: {"chat":[],"ok":true}`.
- control: `Unknown dimension 'the_bumblezone:the_bumblezone'`; `Unknown block type 'the_bumblezone:beehive_beeswax'`; `Can't find element 'the_bumblezone:hive_temple' of type 'minecraft:worldgen/structure'`.
- `SELFTEST=1`: `SELFTEST: the thinned rows were thinned, not all wax (y5 0010011111101111 y6 1010010111001000 y250 0100000100010100 y251 1100110110111100)`, then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.

**Intermediate hosted runs (recorded honestly, all harness defects diagnosed and fixed):**
- **51654828009** (github, branch `39439dc`): ladder success (51 tests), e2e red — the fixed oracle still had a sign-extension bug in wrapped `next_long`, and the decoration search raced the server (read the previous probe's reply). Its 8 in-game masks for chunk (232,200) became the cross-check that proved the fixed oracle bit-for-bit.
- **51667003548** (github, branch `c404f68`): ladder success, e2e red only on the control leg's `place structure` refusal wording at 26.4.1; all 8 thinned masks at chunk (216,264) already passed got == want.

**Green hosted run:** **51668535537**, branch `test/github-actions-the_bumblezone` at `9b75cec` (push-triggered, `ubuntu-24.04` GitHub-hosted runner, `ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04`). Ladder: fmt `EXIT:0`; unit `test result: ok. 51 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, 0 warnings. Package duty: **two builds byte-identical** (`BUILD_CMP=identical`), **136,577 B**, SHA-256 `004fd3784f50ecba0d6fc32e61eb025a9ce69f177718f56b7f973fe0c1c267e6`, `CHECK_EXIT=0`, `FITS_EXIT=0` (*ee172b7 made for*, for 26.4.1); mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=17`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.

**Coverage rows updated:** `the_bumblezone:chunk_generator id`, `biome carvers / configured features` and `configured / placed features` (the four thinned rows of the carried placed feature are now proved against the game's placed-feature random over 128 server-side cell probes, with the always-filled rows and interior cell as differential). Gaps unchanged otherwise: 20 of the jar's 21 custom feature types, no `PlacementModifier` registrar, no carvers in the jar, the other biomes' references uncarried.

**Registry state (at the gate):** `mods/the_bumblezone.toml` on `main` was blob `3e211111a05a206f0f2f71106f8632b7ed6763f5` (15,605 B, newest version 0.1.18); no open PR for the id. **Post-publish (this slice):** `publish.py` opened **PR 3958** (`Update the_bumblezone 0.1.19`, https://github.com/horizon-rust/horizon-mods/pull/3958) with the release asset 136,577 B sha256 `004fd378…`; Cloudflare `validate-release` passed (`LIVE_VALIDATION=PASS`, `EXIT:0`, lines below).

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 17 frame(s), sha256 d9de1537370b7cf27ee9cfef53e4038d8d301c1333eafec4f8d8afe62c07c5e8 086c5b439e0ddf12eed4f0d35e87c40ef33af912172aae66b80a7faf16ed6192 8be298efcadb8786f4bacd2ad3d1cbd4ad4fccb85ec7755cb592a49fc1dc7fef a1739f1b39965c13f72eb72b1c6ac0fa82c1b9f10ea4cfa5e5f336bfac43e658 a25ba616d271d2706b7a46d63ce47e422ae7265a6f133b822496df2c2ebb2823 dc1425035b23e0166d2218fd634b9f54219e0478f5a50a74f101898eaaf6da21 a6e3a39cae02a47ed65d3fe8557cea98922abcdb2d6ac99c76327b3c30af68a9 878d5d630caabc71c25d3b68be0b76fb2d2fa29771910654b6c75ab0096fa683 2a8da025efd06e31e9668320b0e2515f00a6de9999541e7d061cc4470d315477 f675f1ada7cb3514cbd19c0511df8858990b48fd1a1fb9f9fd851b0ecc19e95c 3334d62d1efc5d1205736e5e988322c108d0eba9e97815774bfda33515780f25 c4de2e3096356b1f524ff450ff41a10270b817b95d582702704e31cb3ef2181f 774f556fe5768df34ce368d1dea65a1104adb4d50ef3ad857688d3a13fa2ba15 ad9627f057e3fedcb5a7d3da0782653f189bd6c6f6a1406a1a11bbc94db07a9a 0ed55d1b0c7986c5ecc2dff07be63b81343392cc7c88a518a4fef6cbb46ddd52 e862034e6132709a596e2b104e2bf1a1a139c438d334804f9a28c2dea2ec0f37 f7491212d32c91865d4676bb8cad9e1c98b6cdb42be8326bbbbe9cd43812f610, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-51668535537.txt), PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04 for runs 51654828009, 51667003548 and green 51668535537); single backend: no other backend tried

0.1.19's post-publish Cloudflare release validation evidence (PR 3958, build
e5bc9373-cf91-4d18-8c0a-d563b3b14ce7, version_id 42779f9e-a939-4e6f-8e39-5048f968f13b,
sha256 004fd3784f50ecba0d6fc32e61eb025a9ce69f177718f56b7f973fe0c1c267e6, EXIT:0) is
archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.19.txt` (the newest
slice below is harness-only and does not publish).

## Next slice

**Family:** the carried feature's thinned rows under a second hive_pillar decoration origin — no product change, harness-only extension of the oracle proof.

**Gap line:** the coverage row `configured / placed features` (one of 21 custom feature types carried; the decoration oracle is now proved at one hive_pillar chunk only).

**Tier fit:** `deep` worldgen, harness-only.

**Concrete `ctl` assertion:** at the force-loaded hive_pillar chunk [3712,0,3712] (chunk 232,232), assert the 16-cell masks at y 5/6/250/251 along z=8 and x=8 equal `tools/wax_oracle.py --plan 20261105 232 232`, the always-filled rows y 4/252 are all wax, and `BZ_WAX_CHUNK2` is read back in the captured frame; the unmodded control refuses the dimension; `SELFTEST=1` (inverted: all four thinned rows are all wax) ends `EXIT:1`.

## Second hive_pillar decoration origin in game (2026-12-24, harness-only, no new version)

**Family:** the `## Next slice` of 0.1.19 — the carried placed feature
`the_bumblezone:beehive_beeswax_boundaries`'s thinned rows under a second hive_pillar
decoration origin, chunk (232,232) at `[3712,0,3712]`. **Gap line:** the coverage row
`configured / placed features` (the decoration oracle was proved at one chunk only,
(216,264)). **Tier fit:** `deep` worldgen, harness-only; `tools/wax_oracle.py` was already
extended with `E2E_CHUNKS = (("THIN", 216, 264), ("CHUNK2", 232, 232))` in 0.1.19, so
`wax_oracle.py --check-e2e tools/e2e.sh` was red with 8 `MISSING CHUNK2_*` lines.

**Change (harness only, `tools/e2e.sh`):** the eight `CHUNK2_*` masks from
`tools/wax_oracle.py --plan 20261105 232 232`, origin-parameterized `thin_mask_z_at` /
`thin_mask_x_at`, and a second decoration phase asserting the chunk's own hive_pillar
quart via `dimension_biome_at 3712 3712`, `BZ_DECO2_WAX` at `[3712,0,3712]`, the full
rows y 4/252, the eight thinned rows (128 server-side cell probes) and the interior cell
`[3720,100,3720]`, with a baseline/chat frame pair carrying `BZ_WAX_CHUNK2` in the
same default e2e leg; `SELFTEST=1` gained the inverted CHUNK2 claim (all four thinned
rows all wax). No product byte changed: the rebuilt package is byte-identical to 0.1.19.

**Red first:** hosted run **51679838417** (`cdadffd`, `ROUTE_DECISION backend=github
kind=full runner_label=ubuntu-24.04`): ladder success (fmt `EXIT:0`, unit 51 passed,
clippy 0 warnings), e2e failure `MISSING CHUNK2_Z8_5 … CHUNK2_X8_251` and
`FAIL: the thinned-row harness masks disagree with tools/wax_oracle.py`,
`SHOT_GATE=SKIP frames=0`. A push twin **51681743718** was cancelled by the workflow's
`cancel-in-progress: true` concurrency group when the same head was re-dispatched.

**Green:** hosted run **51682054048**, branch `test/github-actions-the_bumblezone` at
`e49fcf8` (`ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04`;
push-triggered `ubuntu-24.04` after `dispatch` was refused admission on GH queue backlog
21 ≥ 20). Ladder: fmt `EXIT:0`, unit `test result: ok. 51 passed; 0 failed` `EXIT:0`,
clippy `-D warnings` `EXIT:0` 0 warnings. Package: **two builds byte-identical**,
**136,577 B**, SHA-256 `004fd3784f50ecba0d6fc32e61eb025a9ce69f177718f56b7f973fe0c1c267e6`,
`CHECK_EXIT=0`, `FITS_EXIT=0` (*ee172b7 made for*, game 26.4.1), deployed by
`gh-slice.sh mirror`. E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`
(`SELFTEST: the chunk2 thinned rows were thinned, not all wax (y5 1101111101111111
y6 1000010100001000 y250 1000011101000010 y251 1110001110110011)`); `SHOT_GATE=PASS
frames=19`.

**In-game lines (mirrored `e2e-human.log`):**
- `chunk2 search reply [3712,0,3712]: … | layers 7 | biome the_bumblezone:hive_pillar (0)`;
  `decorated floor [3712,0,3712]: {"chat":["[Player96987] BZ_DECO2_WAX"],"ok":true}`.
- `thinned rows chunk [232,232]:` y 4/y 252 (z=8, full) `1111111111111111`; y 5 (z=8,
  1/3) `1101111101111111`, y 6 (z=8, 2/3) `1000010100001000`, y 250 (z=8, 2/3)
  `1000011101000010`, y 251 (z=8, 1/3) `1110001110110011`; y 5 (x=8, 1/3)
  `1100011101111110`, y 6 (x=8, 2/3) `0010010001011110`, y 250 (x=8, 2/3)
  `1100001100111110`, y 251 (x=8, 1/3) `1010110110111111` — all eight `got == want`;
  `middle [3720,100,3720]: {"chat":[],"ok":true}`.
- `BZ_WAX_CHUNK2 chunk 232,232 y5 14 y6 4 y250 6 y251 10 of 16` read back in
  `chunk2-chat.png`; the first origin's `BZ_WAX_THINNED chunk 216,264 y5 11 y6 7 y250 4
  y251 10 of 16` is unchanged.
- Control: `Unknown dimension 'the_bumblezone:the_bumblezone'`; `Unknown block type
  'the_bumblezone:beehive_beeswax'`; `Can't find element
  'the_bumblezone:beehive_beeswax_boundaries' in registry 'minecraft:worldgen/feature'`.

**Registry state:** no version and no publish (harness-only evidence-only slice);
manifest and package stay **0.1.19**, which is already on `main` via merged PR **3958**.
Gaps unchanged: 20 of the jar's 21 custom feature types, no `PlacementModifier`
registrar, no carvers in the jar, the other biomes' references uncarried.
`wax_oracle.py --selftest` and `--check-e2e` green; `carry.py --check` green;
`check_provenance.py` 0 jar-derived asset bytes. Full report:
`var/migration/slice-the_bumblezone-hy4.md`.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 19 frame(s), sha256 7f62571d13ad8e2faf01ddecf0bbee8fefee9b700cc8ff3f87fb4349a0b93ed5 eb3335db8e0b14522d2ff32f191d92827f135e09df393f1cf36ff1c20ff598cf fdce18bd6bc24286aba7ab89ce5f583f6cd1e94738f4017d7448bdb5d3dc8f4c db50c1e21adf50a9d20ff1b748d79f9e0cc221e072f59ddbed0766b39b1af786 fd6c3be6679d5ae306e781ffc7df5a4265a3a71368fd0c993a4bc7ca2922ea3e eb857167b9e55be974410d29fc59274a2c7f72d393822658ce7dbe17a4d9938e 6a2943f354b5c5ee4e07b09f8528e650b1fee7aa539d1923014221ff2fbd64d9 db8b35aa7f7ebb28d16bd80c4b8a4bb64db205ce2f8d225cb3da83784920ae1e dc5aa818369310e5869e72ae7c337bda4498db10381824a889fcb3a7888dfc1c e5e219d1a6b3a592f79d5c759bfba0c71a58ae99d8dbba51bbc57dfcc41ffba5 67a61a2bb054b97fb526e5c034ab68b4c63497ff8c5f7dc8d894e8be974a5a94 12ce7558492b29d6f243ba34667b01860a8e20b94cd792616028a5169de70b1d 7b4c2a25fa0bb0f944e954b7a49574c84b026592e7d648be2b0db7fb2fd1a3d8 fd53a37c6250f2344213dd1613e015b96e57c804469857a36d179ea862f10732 0a7264e28744c6f259bc9cb5bd42e62c88ff00510004aaeefb7cb99d73d8698a 6616bb833ed884552f5a61b3681f5f5af36f86025203a313baa4f88c6717777d 76b05751ff2e44a8b242df15a1a5b373173928b35e4e7605327523a600d422aa c0101451baec2808f9b5a5e57c047dbc1c10f4cb1b3604bc81564b8b26a591de 84ba475a2a505bf403627541c425e9e5a5ab672084c5c978c16c1ae6ab86b880, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-51682054048.txt), PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04 for red 51679838417 and green 51682054048; push-triggered ubuntu-24.04 after GH queue-backlog admission refusal); single backend: no other backend tried

CF: existing validation of the unchanged 0.1.19 package (harness-only evidence-only extension; no product byte changed, no version bump and no new publish):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.19 build=e5bc9373-cf91-4d18-8c0a-d563b3b14ce7 trigger=push_event outcome=success version_id=42779f9e-a939-4e6f-8e39-5048f968f13b sha256=004fd3784f50ecba0d6fc32e61eb025a9ce69f177718f56b7f973fe0c1c267e6 size=136577
BUILD_UUID=e5bc9373-cf91-4d18-8c0a-d563b3b14ce7
VERSION_ID=42779f9e-a939-4e6f-8e39-5048f968f13b
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.19 sha256=004fd3784f50ecba0d6fc32e61eb025a9ce69f177718f56b7f973fe0c1c267e6 size_bytes=136577
EXIT:0

## Next slice

**Family:** the carried feature's thinned rows at a **third** hive_pillar decoration origin on a mixed 3x3 biome neighbourhood — harness-only extension of the oracle proof, still no product change.

**Gap line:** the coverage row `configured / placed features` (the decoration oracle is now proved at two hive_pillar chunks with uniform hive_pillar neighbourhoods, (216,264) and (232,232); the decoration path's 3x3 biome step selection has not been probed on a boundary chunk).

**Tier fit:** `deep` worldgen, harness-only.

**Concrete `ctl` assertion:** choose a hive_pillar chunk whose 3x3 neighbourhood includes a non-hive_pillar quart (found with `ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"` and its 3x3 neighbour probes), force-load it, assert `BZ_DECO3_READY` plus `BZ_DECO3_WAX` at its origin cell, assert the 16-cell masks at y 5/6/250/251 along z=8 and x=8 equal `tools/wax_oracle.py --plan 20261105 <cx> <cz>`, the always-filled rows y 4/252 are all wax, and `BZ_WAX_CHUNK3` is read back in the captured frame; the unmodded control refuses the dimension; `SELFTEST=1` (inverted: all four thinned rows are all wax) ends `EXIT:1`.

## Third hive_pillar decoration origin on a mixed 3x3 neighbourhood (2026-12-25, harness-only, no new version)

**Family:** the `## Next slice` of 2026-12-24 — the carried placed feature
`the_bumblezone:beehive_beeswax_boundaries`'s thinned rows at a third hive_pillar decoration origin,
chunk (248,216) at `[3968,0,3456]`, whose 3x3 biome neighbourhood is mixed: the nine probes show
6 of 8 neighbours are non-hive_pillar (`pollinated_fields`, `bumbling_beepartments`,
`howling_constructs`), while every party-verified hive_pillar origin (216,264)/(232,232) sat on a
uniform neighbourhood. **Gap line:** the coverage row `configured / placed features` (decoration
oracle proved at two hive_pillar chunks so far). **Tier fit:** `deep` worldgen, harness-only.

**Change (harness only, zero product bytes; package stays 0.1.19):**
- `tools/wax_oracle.py`: `E2E_CHUNKS` extended with `("CHUNK3", 248, 216)`; `--check-e2e tools/e2e.sh`
  now checks 24 masks; docstring/OK count updated.
- `tools/e2e.sh`: third-origin phase at `[3968,0,3456]` (chunk 248,216) with nine 3x3 neighbour
  probes (mixed-neighbour assertion `>= 1` non-hive_pillar; measured 6 of 8), `BZ_DECO3_READY` +
  `BZ_DECO3_WAX`, always-filled rows y 4/252, all eight thinned masks (z=8 and x=8 at y 5/6/250/251;
  128 probes) equal to `tools/wax_oracle.py --plan 20261105 248 216`, interior cell not wax, a
  `chunk3-baseline.png`/`chunk3-chat.png` frame pair carrying `BZ_WAX_CHUNK3`, and an inverted
  `SELFTEST` claim (all four thinned rows all wax). `dimension_biome_at` was made race-free: it
  emits a unique `say BZQ_<x>_<z>` marker, sends the probe, and reads the biome reply newer than
  the marker (`.chat[]` is newest-first). `bash -n` and `wax_oracle.py --check-e2e` green (24 masks).

**Hosted evidence (all runs mirrored under `ports/_shared/evidence/github-actions-probes/the_bumblezone/`):**
- **Red first:** run **51686838674**, branch `d3202fc` (push-triggered ubuntu-24.04):
  fmt `EXIT:0`; unit `test result: ok. 51 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`
  0 warnings; package **two builds byte-identical** (`BUILD_CMP=identical`) **136,577 B**
  sha256 `004fd3784f50ecba0d6fc32e61eb025a9ce69f177718f56b7f973fe0c1c267e6`, `CHECK_EXIT=0`,
  `FITS_EXIT=0`; e2e failure `MISSING CHUNK3_Z8_5 … CHUNK3_X8_251` and
  `FAIL: the thinned-row harness masks disagree with tools/wax_oracle.py` (the pre-launch oracle check exits non-zero before the harness trap arms, so the mirrored log carries no `EXIT:` line; the run jobs report `ladder=success e2e=failure`).
- **Intermediate harness-fix runs (recorded honestly, all e2e failures):** 51688887332 (chosen
  chunk (248,232) read as non-hive_pillar: the old before/after multiset diff lost a repeated reply
  in the sliding 20-line window), 51691536013 (grid search picked a wrong origin from a stale reply),
  51696469566 (echo-anchored read found no replies: slash-command echoes are not recorded in
  `.chat[]`), 51706722099 (marker parser read older lines from newest-first `.chat[]` and selected
  chunk (232,200)). Each was mirrored and the root cause fixed before the next push.
- **Green:** run **51708236155**, branch `721a5e6` (push-triggered ubuntu-24.04): fmt `EXIT:0`;
  unit `test result: ok. 51 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**;
  package **two builds byte-identical**, **136,577 B**, SHA-256
  `004fd3784f50ecba0d6fc32e61eb025a9ce69f177718f56b7f973fe0c1c267e6`, `CHECK_EXIT=0`, `FITS_EXIT=0`
  (*ee172b7 made for*, game 26.4.1), deployed to `ports/the_bumblezone/the_bumblezone.hmod`
  (`SHOT_GATE=PASS frames=21`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1` including
  `SELFTEST: the chunk3 thinned rows were thinned, not all wax (y5 1111111110111111 y6 0000010000011010 y250 0011100010100000 y251 1100001110111111)`.
  The control leg refused the dimension (`Unknown dimension 'the_bumblezone:the_bumblezone'`),
  the block id and the five readout probes.

**In-game lines (mirrored `e2e-human.log` of run 51708236155):**
- `E2E ORACLE CHECK OK: 24 masks match chunks (216,264), (232,232), (248,216) at seed 20261105`.
- `search reply [3456,0,4224]` / chunk2 at `[3712,0,3712]` and the 3x3 probes: `[3952,0,3440] hive_pillar (0)`,
  `[3952,0,3456] pollinated_fields (2)`, `[3952,0,3472] pollinated_fields (2)`,
  `[3968,0,3440] bumbling_beepartments (8)`, `[3968,0,3456] hive_pillar (0)`,
  `[3968,0,3472] pollinated_fields (2)`, `[3984,0,3440] howling_constructs (7)`,
  `[3984,0,3456] hive_pillar (0)`, `[3984,0,3472] pollinated_fields (2)`;
  `chunk3 3x3 mixed non-hive_pillar neighbours: 6 of 8`.
- `generated floor [3968,0,3456]: {"chat":["[Player46543] BZ_DECO3_READY"],"ok":true}`;
  `decorated floor [3968,0,3456]: {"chat":["[Player46543] BZ_DECO3_WAX"],"ok":true}`.
- `thinned rows chunk [248,216]:` y 4/y 252 `1111111111111111`; y 5 z8 `1111111110111111`,
  y 6 z8 `0000010000011010`, y 250 z8 `0011100010100000`, y 251 z8 `1100001110111111`,
  y 5 x8 `0011011010010100`, y 6 x8 `1010100001100100`, y 250 x8 `0100000111010000`,
  y 251 x8 `1011101111111110` — all `got == want`; `middle [3976,100,3464]: {"chat":[],"ok":true}`.
- `BZ_WAX_CHUNK3 chunk 248,216 y5 15 y6 4 y250 5 y251 11 of 16` read back in `chunk3-chat.png`;
  the previous origins' `BZ_WAX_THINNED chunk 216,264 y5 11 y6 7 y250 4 y251 10 of 16` and
  `BZ_WAX_CHUNK2 chunk 232,232 y5 14 y6 4 y250 6 y251 10 of 16` still agree.

**Coverage rows updated:** `configured / placed features` (three origins, one on a mixed 3x3
neighbourhood). Gaps unchanged: 20 of 21 custom feature types, no `PlacementModifier` registrar,
no carvers in the jar, other biomes' references uncarried. `check_provenance.py`: **0** jar-derived
asset bytes.

**Registry state:** no version and no publish (harness-only evidence-only slice; no product byte
changed, AGENTS.md "An evidence-only slice is not a version"). Manifest and package stay **0.1.19**,
already merged on `main` via PR **3958**. Nothing was published or opened here.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 21 frame(s), sha256 90cff9ca8efeb029e10bdd8a7a03f683095a8f4969d015da48ecf8b02ae8810b 0d480fdfe27c00e8b2f9ad2941af6495d81d2b11dd06bd223c7217c59208fc45 77cd080dcfb54886e50708e9fc54ecbbae0b0ad5c5eb09c040e291626183e286 ee17ca031ab9e423b63ad4669535a9c242a399231bf50fae57a52436b2a2290e 68a13dd486af1cb04387dd3429a2971669323a8a2718a00355d90832cf1716c4 7038db746c243ca72c26114b5dfb05cc12280aa0e3dd09047aeddd92e09bb2fe 05141e2586e8c4b500951e694a5295bfaedc34a08bc3d324b9c38a0607be2577 845ae7af29282e5fc0c2bdb8e0a531f2ded606b251fda3e8681d9d77253043bf a61b9ba6d422999f7a3fd04f226d6332d827dbe9d0729e7f1411a878e997d1ee 58948b506330dd5f552d5edbc56bd17da1445844b5cc86c835227a620b72df49 3d410f897a1a3e2ad863423e1c905cd20cdc33abf8a98ac15f97426f78d3d549 05befc8a3c7a1f4c81be87fef0fd8888688fdde5899eee3f8831f0b01ff68c96 46f18971ecb8ef0f8b15724342c1eb235a562ad47182a1b5d4d2596755d34300 a4c5c4cd6b5843f5123ddc5732093cf28e08213c46094a0cdfe39cb1272b7882 cb6db583585f4286b2282b895387b4607fd240c983318ef8f6eeee47a58420dd b10e2a7f0a202af99587026cc1431a5d35881d9fba4420c63f046c6be07f37de fa3b18965a68bee27641bf5a0873591711d73711772d665286783dfea661929d 455bdc0a5884c4d5654c5e3611c79d378f8e3bc97cad450487a70ebbff94a8dd 9de639d65b62b3c279f78eab77969a2f620588ec9c9363a1e7b83e0288c4435b 33a9e07d7e873fdd67824895539cd3377747d26f66c1c387cdbd9a9ac88f8360 eec3cc8ce00540bd6b26419e59198cf52dcac35818eecf50ccfa2b5dc258c80a, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-51708236155.txt; chunk3-baseline shows the BZ_C3X251 markers and chunk3-chat the BZ_WAX_CHUNK3 chunk 248,216 y5 15 y6 4 y250 5 y251 11 of 16 line matching the four oracle masks' 1-bit counts; chunk2 and thinned frames show their own oracle counts; surface/wax/tag/floor/ceiling/decoration frames agree with their parsed replies; known HUD lag on ship/structure/maze/layouts frames recorded, not hidden), PNGs deleted

CI: backend=github (push-triggered runs 51686838674 red and 51708236155 green on ubuntu-24.04 after `gh-slice.sh prepare`; route probe printed ROUTE_BACKEND=github kind=full runner_label=ubuntu-24.04; admission refused on GH queue backlog/health so the pushed branch started the runs); single backend: no other backend tried

CF: not-applicable — see the report `var/migration/slice-the-bumblezone-hy4.md`; the unchanged 0.1.19 package sha256 004fd3784f50ecba0d6fc32e61eb025a9ce69f177718f56b7f973fe0c1c267e6 is the previously validated release (validation evidence at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.19.txt`)

## Slice 0.1.20 - the second custom feature type: carvable_wax_roads in floral_meadow

**Family:** the jar's second custom feature type the port can place today,
`the_bumblezone:carvable_wax_roads` (configured feature
`{"biome": "the_bumblezone:floral_meadow"}`, placed feature with the jar's own
empty placement list, installed in `floral_meadow` step 0). The jar's biome
steps place it in `floral_meadow`, not `hive_pillar`; the artefact wins over
the 0.1.19 `## Next slice` wording, so it is carried in its jar-declared biome
and step instead of fabricating a `hive_pillar` entry.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 57 placed
ids resolving to 26 distinct configured types (23 custom `the_bumblezone:*` +
3 vanilla: `minecraft:spring_feature`, `minecraft:tree`, `minecraft:vanilla`);
`beehive_beeswax_boundaries` was the only carried custom type, so
`carvable_wax_roads` is the second and **21 custom types remain uncarried**
(the earlier 20/21 wording was a miscount; the gap bullet now states the
measured 23/2/21).

**Pin:** Horizon `ee172b7b26ebc080a62d0914363e5e3c4de68c84` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.123, game 26.4.1; the
manifest and `Cargo.toml` were already at **0.1.20** with `[native] game =
"26.4.1"`, horizon `ee172b7b26…`, mixins `4b21053b…`, so no re-cut was needed.

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py` reads the jar's nine biome files, placed features
  and configured features into `tools/feature_contract.json`: 9 biomes, 57
  placed ids, 26 distinct configured types, 172 step entries, **0 carvers**;
  `configs.carvable_wax_roads = {"biome": "the_bumblezone:floral_meadow"}` and
  `placement.the_bumblezone:carvable_wax_roads = []`. `--check` green.
- `tools/gen_feature_data.py` (`CARRIED` now `beehive_beeswax_boundaries` and
  `carvable_wax_roads`) writes our own `worldgen/feature/carvable_wax_roads.json`
  (`{"biome": "the_bumblezone:floral_meadow", "type":
  "the_bumblezone:carvable_wax_roads"}`) and
  `worldgen/placed_feature/carvable_wax_roads.json` (`{"feature":
  "the_bumblezone:carvable_wax_roads", "placement": []}`) into both `data/` and
  the bundled `worldgen_pack`; `tools/gen_biomes.py` puts the placed id into
  `floral_meadow` step 0 of both authored biome JSONs (the other jar step
  entries stay out, since their types are uncarried); `tools/carry.py`
  allow-lists the second feature file. `--check` gates green;
  `check_provenance.py` reports **0** jar-derived asset bytes (119 tree
  candidates, 605,554 B; package 116 entries, 0 packaged art files).

**Change (product):**
- `src/runtime.rs` gains `WAX_ROADS_DIRT_TAG = "minecraft:substrate_overworld"`
  (26.4.1's merge of the 1.21.1 `BlockTags.DIRT` split), `WaxRoadCarving`
  (`Bricks`/`Flower`), `wax_road_z_skip` (the jar's `zSkipping` step table),
  `wax_road_carving` (the two bands: `noise^2 < 0.0025f` bricks, `< 0.0125f`
  flower), the bit-exact OpenSimplex2 `noise3_ImproveXZ`
  (`open_simplex_noise3_improve_xz`, f32 arithmetic order and the reference
  48-gradient table), the SHA-256 seed hash `obfuscate_seed` (`horizon-core`'s
  `obfuscate_seed`) and the jittered Voronoi `zoomed_quart`
  (`BiomeZoom::quart_at_block`); `CARRIED_TYPES` now names both types.
- `src/lib.rs` registers `BzCarvableWaxRoads` under
  `the_bumblezone:carvable_wax_roads` with the required `biome` identifier
  config field. Its `FeatureType::place` scans the chunk's 16x16 columns (x
  outer, z inner) from y 70 down to 20 for the topmost block in
  `minecraft:substrate_overworld` with a non-occluding block above
  (`FeatureContext::block_in_tag` + `can_occlude`), checks the zoomed quart at
  y 70 through `FeatureContext::noise_biome_is(zoomed_quart([bx, 70, bz],
  seed), biome)`, draws the noise at `(x * 0.02225, 0, z * 0.02225)`, applies
  the z-skip and writes `carvable_wax[carving=bricks|flower]` with
  `BlockUpdateFlags::NONE` (the jar's `setBlock(..., false)`). The jar's fluid
  branch (rooted dirt under a fluid) is not expressible: `FeatureContext`
  exposes no fluid state, and in the carried `floral_meadow` configuration the
  block above the surface is air — recorded as a deviation, not faked.
- Version **0.1.20** in `horizon-mod.toml` and `Cargo.toml`; `README.md` and
  `PROVENANCE.md` updated (own bytes; README is packed, PROVENANCE is not).
  `tools/wax_roads_oracle.py` (new) independently re-derives the placements in
  plain Python from the carried contracts (`--selftest` against 8 reference
  OpenSimplex2 vectors + 8 zoom quads + seed hash, `--plan`, `--check-e2e`).

**In-game assertion (fail-capable, mirrored `e2e-human.log` of run 52000241614):**
- `E2E ORACLE CHECK OK: 24 masks match chunks (216,264), (232,232), (248,216) at seed 20261105`
  and `E2E ORACLE CHECK OK: 12 carvable_wax_roads placements at chunk (-15, 0) seed 20261105 match the pinned e2e cells`
- `floral search reply [-240,70,10]: the_bumblezone:the_bumblezone | ... | layers 7 | biome the_bumblezone:floral_meadow (6)`
- `floral differential reply [-237,70,1]: ... | layers 7 | biome the_bumblezone:bumbling_beepartments (8)`
- `generated floor [-240,0,0]: {"chat":["[Player47331] BZ_WAXROADS_READY"],"ok":true}`
- `wax roads bricks [-239 42 10]: {"chat":["[Player47331] BZ_WAXROADS_BRICKS"],"ok":true}`
- `wax roads flower [-238 42 9]: {"chat":["[Player47331] BZ_WAXROADS_FLOWER"],"ok":true}`
- `wax roads bricks cell air probe [-239 42 10]: {"chat":[],"ok":true}`
- `wax roads differential grass [-237 39 1]: {"chat":["[Player47331] BZ_WAXROADS_DIFF_GRASS"],"ok":true}`
- `wax roads differential wax probe [-237 39 1]: {"chat":[],"ok":true}`
- `wax roads middle [-239 100 10]: {"chat":[],"ok":true}`
- `reply: the_bumblezone:floral_meadow features: 22 entries in steps 0,3,4,5,6,7,8; carvers 0; 22 placed ids -> 13 types (2 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:carvable_wax_roads (step 0)`
- control: `Unknown dimension 'the_bumblezone:the_bumblezone'`; `Unknown block type 'the_bumblezone:carvable_wax'`
- `SELFTEST=1` inverted claims (`SELFTEST: the wax roads cell was carvable_wax, not air`;
  `SELFTEST: the differential cell stayed grass_block, not carvable_wax`) end
  `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.

**Red first:** run **51998461435** (`unit-test-red-020.log`, github,
push-triggered on `test/github-actions-the_bumblezone` at head `4473885`): fmt
`EXIT:0`; unit `test result: FAILED. 51 passed; 3 failed` —
`the_biome_zoom_matches_the_games_quart_choice` (left 20261105, right
-8941264170875653945), `the_open_simplex_noise_matches_the_reference_vectors`
(`noise3_ImproveXZ(20261105, 0, 0, 0.02225) = 0x00000000, want 0x3d444caa`) and
`the_wax_roads_follow_the_jars_bands` (left `None`, right `Some(Bricks)`) —
`EXIT:101`; the e2e job was skipped by the `needs: ladder` gate.
**Intermediate hosted runs (recorded honestly, not the TDD red or green):**
51997429255 (fmt `EXIT:1` on the new test's formatting), 51997938161 (fmt
`EXIT:0`; unit compile `E0502` borrow errors, 5 errors, `EXIT:101`),
51999160672 (fmt `EXIT:1` on the `zoom_g` wrapping; its push twin 51999145062
was cancelled by `cancel-in-progress`), 51999598569 (fmt `EXIT:0`; unit
`54 passed; 0 failed` `EXIT:0`; clippy `EXIT:101`, 96 `excessive_precision`
errors on the OpenSimplex gradient table).

**Green:** run **52000241614**, branch `test/github-actions-the_bumblezone` at
`878feae5724d3cf9aff762fc643ee8cfb7eb37ba` (push-triggered, `ubuntu-24.04`;
`ROUTE_DECISION backend=github kind=full run=52000241614 runner_label=ubuntu-24.04`):
fmt `EXIT:0`; unit `test result: ok. 54 passed; 0 failed` `EXIT:0`; clippy
`-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds
byte-identical** (`BUILD_CMP=identical`), **145,473 B**, SHA-256
`8dba7b6cc74c72629affa044d40ef8da1e3e92575d0f76796e48e69b65341dcc`;
`package-check.log` reads `the_bumblezone 0.1.20 (native-mod, format
native-1/ee172b7b26ebc080a62d0914363e5e3c4de68c84/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 145473 bytes, SHA-256 8dba7b6c…` `CHECK_EXIT=0`; `package-fits.log`
reads `ee172b7  made for` `FITS_EXIT=0`; `native-build.log` reads
`native-ee172b7-006dc8fbc9cc built and selected for its instance.` `EXIT:0`;
mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod`
(`SHOT_GATE=PASS frames=23`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST`
`EXIT:1`. `verify-sdk-package.py the_bumblezone` → 1/1 (package matches the
tree; runtime byte-identical `33c0e7882b56`; 54 tests; 0 clippy warnings).

**Coverage rows updated:** `biome carvers / configured features` and
`configured / placed features` (0.1.20: `carvable_wax_roads` in `floral_meadow`
step 0, proved in a force-loaded `floral_meadow` chunk); the
`Gaps / blocked symbols` bullet records 2 carried of 23 custom configured types
and 21 remaining uncarried. `carry.py --check`, `feature_contract.py --check`,
`gen_feature_data.py --check`, `wax_roads_oracle.py --selftest` and
`--check-e2e tools/e2e.sh` are all green; `check_provenance.py` reports **0**
jar-derived asset bytes.

**Upstream defects:** none new in this slice. The jar's 1.21.1
`BlockTags.DIRT` vs 26.4.1's split tags (`minecraft:substrate_overworld`) is a
version-shape translation, not a defect; the jar's fluid branch is a recorded
deviation above. The earlier gap-line miscount (21 custom types) is corrected
to the measured 23 custom configured types.

**Publishing / Cloudflare release validation:** PR **4184**
(`Update the_bumblezone 0.1.20`, https://github.com/horizon-rust/horizon-mods/pull/4184)
is **MERGED** (2026-12-26T20:57:56Z, merged by NikitaMGrimm), branch
`submit/the_bumblezone-0.1.20` (fork AdLf0208), head
`cb8725b8dd5ae68056e0b31beb3f953d4296c793`, one commit off `main` adding the
0.1.20 `[[versions]]` record newest-first; `main` entry blob is now
`41789f2c7fb0efd6ce728c9a9c9f46e48e6e943b` carrying 0.1.20 (the pre-merge
`main` entry blob `2d923238f326bb0f8a59f7e036faae32ce3a5e2d` carried 0.1.19);
release asset `the_bumblezone-0.1.20` 145,473 B sha256
`8dba7b6cc74c72629affa044d40ef8da1e3e92575d0f76796e48e69b65341dcc` on
AdLf0208/the_bumblezone. `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.20`
passed:

ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.20 build=4d06037a-1e41-484c-bc1b-1586616d0a43 trigger=push_event outcome=success version_id=5ecbd90b-6316-430b-8ea3-005889beaf3c sha256=8dba7b6cc74c72629affa044d40ef8da1e3e92575d0f76796e48e69b65341dcc size=145473
BUILD_UUID=4d06037a-1e41-484c-bc1b-1586616d0a43
VERSION_ID=5ecbd90b-6316-430b-8ea3-005889beaf3c
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.20 sha256=8dba7b6cc74c72629affa044d40ef8da1e3e92575d0f76796e48e69b65341dcc size_bytes=145473
EXIT:0

(archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.20.txt`)

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 23 frame(s), sha256 1148456b3a12dc8c3b8149863cef3e6ef27903165ddeea125a3acd1c66d93486 11bfcd6221ba5ff9e218266494851fabf4b02e5f23b013534551eacbdee1d269 12bcdaafd3197c61b51667511fb878495e95a2cb8b231aaea9dda0136119f1ee d0c0d7dd022f67da598fcbe2319356c0a194a9c2ae2a8ddc0d26ab058586aa01 f762effb1c3f816c6d7cacdd644db5127a83597e239e211ca15b59c294a9b21a ed637d8e433387c09fceafc2f750d13cd1c8a77622bfcf75d4086b12ac91d482 d14b6e5799001e324e2142a8e6112a79590863aaace435bdd31869109bc3cf88 005419ee460637aa4aec2811fbb7033f288e36423ad17e96c6511ecbc5e01992 ca9ad6e20a1e441ee12311fbdf74dabb5245b20ec0df10adc67a727a87c9ac46 72edb28cd5bd3bb5b70fa44699431ffc9d46164dc696df06c992de929a5c063b c287d03bc9c476cf4ae438ce554f233eda21e165dee4aa4b14a6a1581a9ba1aa 2abf0e1c8d90c77fb0aaec0e4d5939f400788617b4d787df8bf2803f076cf5e9 12d1af929ba8a364879b93a40bdfdf404ba3eddfba790619e0f5344fbd555b0f d8067f4ad4b49d5e4511b59e0f322444f54c0897a9c28c63408be43308b69c5a bb6b0a89e550e976c7aa4f6cdef774ed81ad4be804f390fe914da6951270ce6b 93387ccacb93531262da638759eb6b887ffb8e5c01d93fb45a4c45d4886c9562 f8d7ceb0baf34a9ffffdbc94f71592a51b5b96073e2373276808c76c5857e863 4b5e0835167e2bc5205441b7fcd4b6f8e2b26b807be125adae7af66f9bf162ae 3750fe291c8f775a066cc4f0fd5ad284af5706064022d2f5f0c0cc15cee0a351 950053165e3aad2318bf15b5bae272c178d2f20fc480ba55294a13de548f109e b610988fde725092a9088650fe272747159d37d2953d69b6ca306dc805214873 394af666948c402f2f4aeb98143983bc0363e3dc24455931c8ea1d2487711b86 9c899a25ee6258191857648f2c583ef2acd9f548c1f28089a53096023c5abe11, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-52000241614.txt; the two new 0.1.20 frames waxroads-baseline/waxroads-chat show the BZ_WAXROADS_BRICKS/FLOWER/DIFF_GRASS sentinels, the floral_meadow readout naming carvable_wax_roads in step 0 and the BZ_WAX_ROADS chunk -15,0 bricks yes flower yes diff-grass yes summary; the other 21 frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden), PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full run=52000241614 runner_label=ubuntu-24.04; push-triggered ubuntu-24.04; the TDD red 51998461435 and intermediates 51997429255, 51997938161, 51999160672, 51999598569 were all GitHub push-triggered); single backend: no other backend tried

## Next slice

**Family:** the jar's next custom feature type with an empty placement list and one
new data-driven block: `the_bumblezone:glistering_honey_crystal_ceiling_bands`
(configured feature `{"biome": "the_bumblezone:bumbling_beepartments"}`, placed
feature `placement: []`, `bumbling_beepartments` step 0), writing the port's
own registered `the_bumblezone:glistering_honey_crystal` block (data-only block
JSON on the `minecraft:honeycomb_block` template, as `carvable_wax` was) in
the jar's ceiling bands.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features` (2 of the jar's 23 custom configured types
carried; `glistering_honey_crystal_ceiling_bands` is in `bumbling_beepartments`
step 0 and needs only the one unported block) and the `Gaps / blocked symbols`
bullet `blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed
feature shape proved in 0.1.17/0.1.20: a data-only block registration, an
authored 26.3 configured/placed feature pair with the jar's empty placement
list, and a pure-Rust placer with an independent oracle, zero jar bytes.

**Concrete `ctl` assertion:** find a `bumbling_beepartments` chunk with
`ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"` (expect `... | biome
the_bumblezone:bumbling_beepartments (8)`), force-load it and before any
`/place feature` probe the oracle-derived ceiling cell(s) with `ctl command
"execute in the_bumblezone:the_bumblezone if block <x> <y> <z>
the_bumblezone:glistering_honey_crystal run say BZ_GLISTER_CEILING"` (sentinel
`BZ_GLISTER_CEILING` present, a differential air/plain ceiling cell empty),
assert `ctl chat "/the_bumblezone features the_bumblezone:bumbling_beepartments"`
prints `... carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0)`,
the unmodded control refuses the dimension and the block (`Unknown dimension` /
`Unknown block type 'the_bumblezone:glistering_honey_crystal'`), and
`SELFTEST=1` (inverted: the cell is air) ends `EXIT:1`; a `SHOT_GATE=PASS`
frame shows the sentinel.

## Slice 0.1.21 - the third custom feature type: glistering_honey_crystal_ceiling_bands in bumbling_beepartments

**Family:** the jar's third custom feature type the port can place today,
`the_bumblezone:glistering_honey_crystal_ceiling_bands` (configured feature
`{"biome": "the_bumblezone:bumbling_beepartments"}`, placed feature with the
jar's own empty placement list, installed in `bumbling_beepartments` step 0),
writing the port's own registered data-only `the_bumblezone:glistering_honey_crystal`
block in the jar's ceiling bands.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 57 placed
ids resolving to 26 distinct configured types (23 custom `the_bumblezone:*` +
3 vanilla); 3 custom types are now carried and **20 remain uncarried**.

**Pin:** Horizon `ee172b7b26ebc080a62d0914363e5e3c4de68c84` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.123, game 26.4.1; the
manifest and `Cargo.toml` were already at ee172b7/26.4.1 and were bumped to
**0.1.21** (no re-cut needed).

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py --check` -> `OK 9 biomes / 57 feature types / 172 entries / carvers 0`;
  `configs.glistering_honey_crystal_ceiling_bands = {"biome": "the_bumblezone:bumbling_beepartments"}`
  and `placement.the_bumblezone:glistering_honey_crystal_ceiling_bands = []`.
- `tools/gen_feature_data.py` (`CARRIED` now `beehive_beeswax_boundaries`,
  `carvable_wax_roads`, `glistering_honey_crystal_ceiling_bands`) writes our
  own `worldgen/feature/glistering_honey_crystal_ceiling_bands.json`
  (`{"biome": "the_bumblezone:bumbling_beepartments", "type":
  "the_bumblezone:glistering_honey_crystal_ceiling_bands"}`) and
  `worldgen/placed_feature/glistering_honey_crystal_ceiling_bands.json`
  (`{"feature": "the_bumblezone:glistering_honey_crystal_ceiling_bands",
  "placement": []}`) into both `data/` and the bundled `worldgen_pack`;
  `tools/gen_biomes.py` puts the placed id into `bumbling_beepartments` step 0
  of both authored biome roots and now checks/writes both roots; `tools/carry.py`
  allow-lists the third feature file. `gen_feature_data.py --check` ->
  `OK src/feature_data.rs and 12 worldgen files match the contract`;
  `gen_biomes.py --check` -> `OK 9 biome files match the generator in both data roots`;
  `carry.py --check` green; `check_provenance.py` reports **0** jar-derived
  asset bytes (124 tree candidates, 618,835 B; package 121 entries, 0 packaged
  art files).

**Change (product):**
- `data/the_bumblezone/horizon/block/glistering_honey_crystal.json` (new): the
  data-only block on the `minecraft:honeycomb_block` template with the jar's
  `facing` enum (6 values, default `up`), hardness 0.4, explosion_resistance
  0.4, light 11, map_color 40 (terracotta yellow), instrument `PLING`,
  `occludes: false`, `redstone_conductor: false`, `requires_tool: false`.
  Deviation recorded: the jar's custom honey-crystal sound events are not
  carried, so the template honeycomb sounds stand in; the jar's
  `getStateForPlacement` facing choice has no hook on a data-only block, so
  player-placed blocks keep the default `facing=up` while the feature writes
  `facing=down` as the jar does.
- `src/runtime.rs` gains `GlisteringCeilingBand` (`Fill`/`Skip(i32)`/`None`),
  `GLISTERING_BAND_HEIGHT = 7`, `glistering_ceiling_band(noise)` (the jar's
  `noise - 0.21f > 0` z-skip with distance thresholds 0.4..0.8 adding 1..5,
  else `noise^2 < 0.0175f` fill), and `CARRIED_TYPES` now names all three
  carried types. `src/lib.rs` registers `BzGlisteringHoneyCrystalCeilingBands`
  under `the_bumblezone:glistering_honey_crystal_ceiling_bands` with the
  required `biome` identifier config field. Its `FeatureType::place` scans the
  chunk's 16x16 columns (x outer, z inner) from y 100 up to y 220 for a
  `filled_porous_honeycomb_block` directly above air (the ceiling bottom),
  checks the zoomed quart at y 100 via
  `FeatureContext::noise_biome_is(zoomed_quart([bx, 100, bz], seed), biome)`,
  draws the bit-exact OpenSimplex2 `noise3_ImproveXZ` at
  `(x * 0.015, 0, z * 0.015)`, applies the z-skip and writes
  `glistering_honey_crystal[facing=down]` upward for at most 7 filled porous
  honeycomb blocks with `BlockUpdateFlags::NONE` (the jar's `setBlock(..., false)`).
- `tools/glister_oracle.py` (new) independently re-derives the placement in
  plain Python from the carried terrain/surface contracts (`--selftest` against
  the 8 reference OpenSimplex2 vectors, 3 pinned 0.015-scale cell draws and 11
  band/skip thresholds; `--plan`, `--check-e2e`). `--selftest` ->
  `SELFTEST OK: 8 OpenSimplex2 reference vectors and 3 cell draws match bit-for-bit; 11 band/skip thresholds match; plan (-16, -15) writes the pinned 2-block band`;
  `--check-e2e tools/e2e.sh` -> `E2E ORACLE CHECK OK: 1 glistering_honey_crystal_ceiling_bands placement at chunk (-16, -15) seed 20261105 matches the pinned e2e cells`.
- Version **0.1.21** in `horizon-mod.toml` and `Cargo.toml`; `README.md` and
  `PROVENANCE.md` updated (own bytes; README is packed, PROVENANCE is not).

**In-game assertion (fail-capable, mirrored `e2e-human.log` of run 52014233720):**
- `E2E ORACLE CHECK OK: 1 glistering_honey_crystal_ceiling_bands placement at chunk (-16, -15) seed 20261105 matches the pinned e2e cells`;
  `OK GLISTER_CELL = -256 125 -228 (glistering_honey_crystal[facing=down], noise +0.082073 bits=3da81613, band y 125..126)`.
- `glister search reply [-248,0,-232]: the_bumblezone:the_bumblezone | ... | layers 7 | biome the_bumblezone:bumbling_beepartments (8)`
- `generated floor [-256,0,-240]: {"chat":["[Player36141] BZ_GLISTER_READY"],"ok":true}`
- `glister ceiling cell [-256 125 -228]: ... BZ_GLISTER_CEILING`;
  `glister ceiling cell facing=down [-256 125 -228]: ... BZ_GLISTER_FACING`;
  `glister band top [-256 126 -228]: ... BZ_GLISTER_TOP`;
  `glister cell below band air [-256 124 -228]: ... BZ_GLISTER_AIR`;
  `glister cell above band honeycomb [-256 127 -228]: ... BZ_GLISTER_ABOVE`;
  `glister cell above band crystal probe [-256 127 -228]: {"chat":[],"ok":true}`;
  `glister differential honeycomb cell [-256 115 -229]: ... BZ_GLISTER_DIFF_HONEY`
  (zoomed biome bumbling_beepartments at y 100, noise +0.087159 in the same
  fill band, but the ceiling block is plain `minecraft:honeycomb_block`, not
  filled porous, so only the jar's material test keeps it clean);
  `glister differential crystal probe [-256 115 -229]: {"chat":[],"ok":true}`;
  `glister ceiling cell air probe [-256 125 -228]: {"chat":[],"ok":true}`.
- `placed glistering_honey_crystal[facing=down]: {"chat":["[Player36141] BZ_PLACED_GLISTER"],"ok":true}`
  (surface setblock/readback at `8 62 8`); `unknown block: ... Unknown block type 'the_bumblezone:no_such_block'`.
- `reply: the_bumblezone:bumbling_beepartments features: 12 entries in steps 0,3,4,5,6,8; carvers 0; 12 placed ids -> 10 types (2 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0)`
- control: `control dimension: {"chat":["Unknown dimension 'the_bumblezone:the_bumblezone'"],"ok":true}`;
  `control glistering probe: {"chat":["Unknown block type 'the_bumblezone:glistering_honey_crystal'","... 125 -228 the_bumblezone:glistering_honey_crystal run say BZ_GLISTER_CONTROL<--[HERE]"],"ok":true}`.
- `SELFTEST=1`: `SELFTEST: the glistering ceiling cell was glistering_honey_crystal, not air`;
  `SELFTEST: the differential plain honeycomb ceiling cell stayed honeycomb_block, not glistering_honey_crystal`;
  `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.

**Red first:** run **52011745145** (`unit-test-red-021.log`, github,
push-triggered on `test/github-actions-the_bumblezone` at head `5f79481`): fmt
`EXIT:0`; unit `test result: FAILED. 52 passed; 3 failed` —
`the_carried_types_are_referenced_by_the_biomes` (left 2 types, right 3),
`the_features_readout_prints_the_jar_lists` (bumbling readout `1 carried`
without the glistering id, expected `2 carried` with it) and
`the_glistering_ceiling_bands_follow_the_jars_bands` (left `None`, right
`Fill`) — `EXIT:101`; the e2e job was skipped by the `needs: ladder` gate.
**Intermediate hosted runs (recorded honestly, not the TDD red or green):**
52011228808 (fmt `EXIT:1` on the new test's formatting; e2e skipped) and
52012877020 (ladder success 55 tests, package 149,908 B sha256
`65fd736e…`; e2e failure at the `fillUpward` stop probe: the oracle had
predicted `porous_honeycomb_block` for the block above the band and for the
differential cell by passing `stone_above=1` to the surface rule, while the
material worker walks the ceiling run with `stone_above = 256 - y`, making the
floor-type conditions fail to plain `minecraft:honeycomb_block`; fixed the
oracle and pinned the plain-honeycomb differential; its 22 failed-run frames
were swept into `ports/_shared/evidence/SCREENSHOT-HASHES.txt` as text and
deleted).

**Green:** run **52014233720**, branch `test/github-actions-the_bumblezone` at
`c3709d725402ebdec1dec8d3ac06198393e6d63c` (push-triggered, `ubuntu-24.04`;
`ROUTE_DECISION backend=github kind=full run=52014233720 runner_label=ubuntu-24.04`):
fmt `EXIT:0`; unit `test result: ok. 55 passed; 0 failed` `EXIT:0`; clippy
`-D warnings` `EXIT:0`, **0 warnings**. Package duty: **two builds
byte-identical** (`BUILD_CMP=identical`), **149,911 B**, SHA-256
`35c5192398303f52e512ed8f9f336ef1a1023a666c616dd6b5b81bee78e3b431`;
`package-check.log` reads `the_bumblezone 0.1.21 (native-mod, format
native-1/ee172b7b26ebc080a62d0914363e5e3c4de68c84/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 149911 bytes, SHA-256 35c51923…` `CHECK_EXIT=0`; `package-fits.log`
reads `ee172b7  made for` `FITS_EXIT=0`; `native-build.log` reads
`native-ee172b7-b8d181f42f54 built and selected for its instance.` `EXIT:0`;
mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod`
(`SHOT_GATE=PASS frames=25`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST`
`EXIT:1`. `verify-sdk-package.py the_bumblezone` -> **1/1** (package matches
the tree; runtime byte-identical `dc2d95ceaf4a`; 55 tests; 0 clippy warnings).

**Coverage rows updated:** `biome carvers / configured features` and
`configured / placed features` (0.1.21: `glistering_honey_crystal_ceiling_bands`
in `bumbling_beepartments` step 0, proved in a force-loaded
`bumbling_beepartments` chunk); the new `the_bumblezone:glistering_honey_crystal`
block row; the `Gaps / blocked symbols` bullet records 3 carried of 23 custom
configured types and 20 remaining uncarried. `carry.py --check`,
`feature_contract.py --check`, `gen_feature_data.py --check`,
`gen_biomes.py --check`, `glister_oracle.py --selftest` and `--check-e2e tools/e2e.sh`
are all green; `check_provenance.py` reports **0** jar-derived asset bytes.

**Upstream defects:** none new in this slice. Recorded deviations: the jar's
custom honey-crystal sound events are not carried (template honeycomb sounds
stand in) and a data-only block has no placement-facing hook (default
`facing=up`, while the feature writes `facing=down` as the jar does).

**Publishing / Cloudflare release validation:** PR **4189**
(`Update the_bumblezone 0.1.21`, https://github.com/horizon-rust/horizon-mods/pull/4189)
is **OPEN** (head `802154bdd8221e29b953de636656be88970c6bdc`, branch
`submit/the_bumblezone-0.1.21`, fork AdLf0208), one commit off `main` adding
the 0.1.21 `[[versions]]` record newest-first; `main` entry blob at the gate was
`41789f2c7fb0efd6ce728c9a9c9f46e48e6e943b` carrying 0.1.20; release asset
`the_bumblezone-0.1.21` 149,911 B sha256
`35c5192398303f52e512ed8f9f336ef1a1023a666c616dd6b5b81bee78e3b431` on
AdLf0208/the_bumblezone. `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.21`
passed:

ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.21 build=750cecb7-d655-4021-be93-fcf4920978ae trigger=push_event outcome=success version_id=eba36181-c1f3-465a-af12-0ee471a2abf5 sha256=35c5192398303f52e512ed8f9f336ef1a1023a666c616dd6b5b81bee78e3b431 size=149911
BUILD_UUID=750cecb7-d655-4021-be93-fcf4920978ae
VERSION_ID=eba36181-c1f3-465a-af12-0ee471a2abf5
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.21 sha256=35c5192398303f52e512ed8f9f336ef1a1023a666c616dd6b5b81bee78e3b431 size_bytes=149911
EXIT:0

(archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.21.txt`)

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 25 frame(s), sha256 c6c5d6f62e82f2fe6564c6540b3d049c41d73766a41d9474c7f2406ec30dccc8 de4fad03c11fe0a98ccda854e1b652b788f7b16128cacb9e9976398b573be046 43893135c90df040e782b2436c1394a5a5f20cf1755def8de9afc7c46157b2e7 487de0da22593420bd6f75922a894192724d255aa64f7b96cfc5bc91c78b0e00 2e8861c2edff50f8f3f7ca4cc9c089c89b3d51b77c3b7e8fec69461980310b19 03020ad90464e52107f72389fe5317634753045b8d3bc55269f4efea5d1c399c 7dc5a3f2c6aef38e56fbe02f7b1aab8d3a6899f95b2dfbac1a882b2b4d963785 4c6f29ef7841d999e3fdd2baaaa9b49a5a10b0f602b05c55f028aa5e9687dfef 08805fe1e4d3ead990403b3ebfb1522a5816045eb114bc412a154ce8a237df9f 83997a85a059e97ddbce8161b6969619fd62acd2d7581bd23c33ff9ba45d9982 163b853b368fb47d02b82bf6b29edf114b057a35777193e92bb82c5e40819a49 c2f9292eb301c425992e9958995597c147293a1ed98c8ca0c9882008a4728133 6732529048a6c6bf2ce6f14ac9c58146172875d9bb5b359251557d5fb88c5a39 75aaa49b2cff16e7a95b70ef434ac98d5bf4537e37bd8504ce332d5c17ea9961 42ed205ad4b5ebe65cd4b6e7575b6d4ab8a5dfb59197a25a41cba5ee49406b63 cc8942c6eb7c43dab1583254ac0b1d4231a5571c6c54d468eb204a411c91ba3e fa3caee1c382a9a06d9b15815ff63128c4780ab16840e329c9af02457999d17a 931f5f363889d60568267d6c88db585eea7b5f19420a3b9d8fe828e380379697 891b347e1aff51a20a599159588480bed5a32228e0ff86860fbe3b5d5b55a97f 442bc329966f02989a8fb9c69b99f73c3d6e458a86143fad7bd1b1bb756204a2 f4723d38448cf48f52f9eb031088be5b3612538ea82d0f2e7c83ce9a5d336ef9 cdeaee54c94be4bbd0e7e49801eb3d1209375ba8b11eeb15f8fd8e526b985c8d 777d981da9d07f713d1db133e1cc2b8707652cd987177d0a9dd6f7f357f9c2bf 76b5faa53a4c7b12611db0f35a27a115d969c1e19cbf3cb00ac30e038288282e 0d9d464187af92fb8bf22ddb49a57ee3e610c47cdfc94be4c3f8f522a5b7780a, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-52014233720.txt and shots-manifest.txt; the two new 0.1.21 frames glister-baseline/glister-chat show the bumbling_beepartments readout naming carried glistering_honey_crystal_ceiling_bands (step 0) and the BZ_GLISTER_BANDS chunk -16,-15 ceiling 125 glister yes top yes diff-honey yes summary; surface-baseline/chat show BZ_PLACED_GLISTER and the unknown-block refusal; the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full run=52014233720 runner_label=ubuntu-24.04; push-triggered ubuntu-24.04; the TDD red 52011745145 and intermediates 52011228808, 52012877020 were all GitHub push-triggered); single backend: no other backend tried

## Next slice

**Family:** the jar's next custom feature type with an empty placement list and
two new data-only blocks: `the_bumblezone:wax_and_stone_surface_bands`
(configured feature `{"biome": "the_bumblezone:howling_constructs"}`, placed
feature `placement: []`, `howling_constructs` step 0), writing
`carvable_wax[carving=grate|bricks]` and the port's own registered
`the_bumblezone:sugar_infused_stone` / `the_bumblezone:sugar_infused_cobblestone`
blocks (data-only block JSON on the vanilla stone/cobblestone templates) in the
jar's two OpenSimplex2 bands (`(x * 0.01, 0, z * 0.01)` and
`(x * -0.011, 0, z * -0.011)`).

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features` (3 of the jar's 23 custom configured types
carried; `wax_and_stone_surface_bands` is in `howling_constructs` step 0 and
needs only those two data-driven blocks) and the `Gaps / blocked symbols`
bullet `blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed
feature shape proved in 0.1.17/0.1.20/0.1.21: two data-only block
registrations, an authored 26.3 configured/placed feature pair with the jar's
empty placement list, and a pure-Rust placer with an independent oracle, zero
jar bytes.

**Concrete `ctl` assertion:** find a `howling_constructs` chunk with
`ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"` (expect `... | biome
the_bumblezone:howling_constructs (7)`), force-load it and before any
`/place feature` probe the oracle-derived surface cells with `ctl command
"execute in the_bumblezone:the_bumblezone if block <x> <y> <z>
the_bumblezone:carvable_wax[carving=grate] run say BZ_WAXSTONE_GRATE"` and
`... sugar_infused_stone` / `sugar_infused_cobblestone` sentinels (one of each
present, a differential air cell empty), assert `ctl chat "/the_bumblezone
features the_bumblezone:howling_constructs"` prints `... carried
the_bumblezone:wax_and_stone_surface_bands (step 0)`, the unmodded control
refuses the dimension and the blocks (`Unknown dimension` / `Unknown block
type 'the_bumblezone:sugar_infused_stone'`), and `SELFTEST=1` (inverted: the
cell is air) ends `EXIT:1`; a `SHOT_GATE=PASS` frame shows the sentinel.

## Slice 0.1.22 - the fourth custom feature type: wax_and_stone_surface_bands in howling_constructs

**Family:** the jar's fourth custom feature type the port can place today,
`the_bumblezone:wax_and_stone_surface_bands` (configured feature
`{"biome": "the_bumblezone:howling_constructs"}`, placed feature with the jar's
own empty placement list, installed in `howling_constructs` step 0), writing
`carvable_wax[carving=grate|bricks]` and the port's own registered data-only
`the_bumblezone:sugar_infused_stone` / `the_bumblezone:sugar_infused_cobblestone`
blocks in the jar's two OpenSimplex2F bands (`(x * 0.01, z * 0.01)` and
`(x * -0.011, z * -0.011)`).

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 57 placed
ids resolving to 26 distinct configured types (23 custom `the_bumblezone:*` +
3 vanilla); 4 custom types are now carried and **19 remain uncarried**.

**Pin:** Horizon `0632bb989214233e82dcd837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
re-cut from the retired ee172b7 pin with
`ports/tools/repin-port.sh the_bumblezone --apply` (no bump: version stayed
**0.1.22**; the manifest diff moved only `[native] horizon` to 0632bb9 and
staged `.horizon/sdk/` from `ports/_shared/sdk/0632bb9/`).

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py --check` -> `OK 9 biomes / 57 feature types / 172 entries / carvers 0`;
  `configs.wax_and_stone_surface_bands = {"biome": "the_bumblezone:howling_constructs"}`
  and `placement.the_bumblezone:wax_and_stone_surface_bands = []`.
- `tools/gen_feature_data.py` (`CARRIED` now four) writes our own
  `worldgen/feature/wax_and_stone_surface_bands.json` (`{"biome":
  "the_bumblezone:howling_constructs", "type":
  "the_bumblezone:wax_and_stone_surface_bands"}`) and
  `worldgen/placed_feature/wax_and_stone_surface_bands.json` (`{"feature":
  "the_bumblezone:wax_and_stone_surface_bands", "placement": []}`) into both
  `data/` and the bundled `worldgen_pack`; `tools/gen_biomes.py` puts the placed
  id into `howling_constructs` step 0 of both authored biome roots;
  `tools/carry.py` allow-lists the fourth feature file.
  `gen_feature_data.py --check` -> `OK src/feature_data.rs and 16 worldgen
  files match the contract`; `gen_biomes.py --check` -> `OK 9 biome files match
  the generator in both data roots (26438 bytes)`; `carry.py --check` green;
  `check_provenance.py` reports **0** jar-derived asset bytes (130 tree
  candidates, 643,252 B; package 127 entries, 0 packaged art files).

**Change (product):**
- `data/the_bumblezone/horizon/block/sugar_infused_stone.json` and
  `sugar_infused_cobblestone.json` (new): data-only blocks on the
  `minecraft:stone` / `minecraft:cobblestone` templates with hardness 1.5 /
  2.0, explosion_resistance 6.0, map_color 11 (MapColor.STONE), instrument
  BASEDRUM, requires_tool true. Deviation recorded: the jar's
  `neighborChanged`/`onPlace` `sugarifyNeighboringWater` is not carried (a
  data-only block has no neighbor/place hook and the sugar-water fluid is not
  carried).
- `src/runtime.rs` gains `WaxStoneBand`
  (`WaxGrate`/`WaxBricks`/`SugarCobblestone`/`SugarStone`),
  `wax_and_stone_band(noise1, noise2)` (the jar's two stages: `noise1^2` picks
  `carvable_wax[carving=grate|bricks]` at `< 0.008f`, `< 0.023f` and the
  `> 0.3f` outer bands `< 0.4f` bricks / `< 0.6f` grate / `< 0.7f` bricks; else
  `noise2^2` picks `sugar_infused_cobblestone|stone` at `< 0.01f`, `< 0.04f`
  and the same outer bands with stone at `< 0.4f`/`< 0.7f` and cobblestone at
  `< 0.6f`), and the bit-exact K.jpg `OpenSimplex2F` (`new(seed)`,
  `noise3_classic`, the 48-gradient table, perm table and per-octant lattice
  chain) that the jar's feature constructs with the level seed;
  `CARRIED_TYPES` names all four carried types. `src/lib.rs` registers
  `BzWaxAndStoneSurfaceBands` under `the_bumblezone:wax_and_stone_surface_bands`
  with the required `biome` identifier config field; its `FeatureType::place`
  loops the chunk's 16x16 columns (x outer, z inner), checks the stored noise
  biome at y 60 (`context.noise_biome_is([bx >> 2, 60 >> 2, bz >> 2], &biome)`,
  the jar's section-palette `getBiome` before zoom), scans y 60 down to 20 for
  an occluding block with a non-occluding block above (the floor surface),
  draws `OpenSimplex2f::new(seed).noise3_classic(x * 0.01, z * 0.01, 0)` and
  `(x * -0.011, z * -0.011)`, applies `wax_and_stone_band`, draws
  `context.random().next_int_bound(3) + 4` and writes the chosen state downward
  over that many occluding blocks with `BlockUpdateFlags::NONE` (the jar's
  `setBlock(..., false)`). Recorded deviation: the jar's surface test uses the
  previous block's `getCollisionShape(level, pos).isEmpty()`; `FeatureContext`
  exposes no collision-shape query (only `can_occlude`), so the port uses
  `can_occlude() == false` as the closest proxy (identical for air above the
  floor; differs only for a non-occluding block with a non-empty collision shape
  above the floor).
- `tools/wax_stone_oracle.py` (new) independently re-derives the placements in
  plain Python (`--selftest` against the 7 JVM OpenSimplex2F double bit patterns
  and 5 pinned cell pairs, 16 band thresholds and the pinned plan; `--plan`,
  `--check-e2e`). `--selftest` -> `SELFTEST OK: 7 OpenSimplex2F reference
  vectors and 5 pinned cell pairs match the jar bit-for-bit; 16 band thresholds
  match; plan (-64, -20) has 64 surface columns with the pinned 4 kinds`;
  `--check-e2e tools/e2e.sh` -> `E2E ORACLE CHECK OK: 64
  wax_and_stone_surface_bands surface columns at chunk (-64, -20) seed 20261105
  match the pinned e2e cells`. `tools/wax_oracle.py` updated for the step-0
  index shift: with `wax_and_stone_surface_bands` in howling_constructs the
  sorted-biome feature order is wax_and_stone (index 0),
  beehive_beeswax_boundaries (index 1), carvable_wax_roads (2),
  glistering_honey_crystal_ceiling_bands (3), so the beehive boundary draws use
  index 1 and the 24 pinned masks in `tools/e2e.sh` were updated and re-proved
  in the same run.
- Version **0.1.22** in `horizon-mod.toml` and `Cargo.toml`; `README.md` and
  `PROVENANCE.md` updated (own bytes; README is packed, PROVENANCE is not).

**In-game assertion (fail-capable, mirrored `e2e-human.log` of run 53166719006):**
- `E2E ORACLE CHECK OK: 64 wax_and_stone_surface_bands surface columns at chunk (-64, -20) seed 20261105 match the pinned e2e cells`;
  `OK WAXSTONE_GRATE_CELL = -1012 33 -312 (carvable_wax[carving=grate], noise1 +0.043041, depth 6)`;
  `OK WAXSTONE_BRICKS_CELL = -1018 33 -309 (carvable_wax[carving=bricks], noise1 +0.147891, depth 4)`;
  `OK WAXSTONE_STONE_CELL = -1024 38 -320 (sugar_infused_stone, noise2 -0.176743, depth 5)`;
  `OK WAXSTONE_COBBLE_CELL = -1010 32 -320 (sugar_infused_cobblestone, noise2 -0.093642, depth 5)`;
  `OK WAXSTONE_NONE_CELL = -1024 37 -319 (the_bumblezone:filled_porous_honeycomb_block, noise1 +0.463731 noise2 -0.205372, no band)`.
- `waxstone search reply [-1016,0,-312]: the_bumblezone:the_bumblezone | ... | layers 7 | biome the_bumblezone:howling_constructs (7)`
- `generated floor [-1024,0,-320]: {"chat":["[Player79545] BZ_WAXSTONE_READY"],"ok":true}`
- `waxstone grate cell [-1012 33 -312]: ... BZ_WAXSTONE_GRATE`;
  `waxstone bricks cell [-1018 33 -309]: ... BZ_WAXSTONE_BRICKS`;
  `waxstone sugar stone cell [-1024 38 -320]: ... BZ_WAXSTONE_STONE`;
  `waxstone sugar cobble cell [-1010 32 -320]: ... BZ_WAXSTONE_COBBLE`;
  `waxstone grate depth bottom [-1012 28 -312]: ... BZ_WAXSTONE_BOTTOM`;
  `waxstone grate depth stop [-1012 27 -312]: {"chat":[],"ok":true}`;
  `waxstone none-band cell [-1024 37 -319]: ... BZ_WAXSTONE_NONE_ORIG`;
  `waxstone none-band wax probe [-1024 37 -319]: {"chat":[],"ok":true}`;
  `waxstone none-band stone probe [-1024 37 -319]: {"chat":[],"ok":true}`;
  `waxstone interior air cell [-1016 100 -312]: ... BZ_WAXSTONE_MIDDLE`.
- `placed sugar_infused_stone: ... BZ_PLACED_SUGAR_STONE`;
  `placed sugar_infused_cobblestone: ... BZ_PLACED_SUGAR_COBBLE` (surface
  setblock/readback at 8 63 8 / 8 64 8).
- `reply: the_bumblezone:howling_constructs features: 27 entries in steps 0,3,4,5,6,7,8; carvers 0; 27 placed ids -> 14 types (2 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:wax_and_stone_surface_bands (step 0)`
- control: `control dimension: {"chat":["Unknown dimension 'the_bumblezone:the_bumblezone'"],"ok":true}`;
  `control sugar stone probe: {"chat":["Unknown block type 'the_bumblezone:sugar_infused_stone'","...4 38 -320 the_bumblezone:sugar_infused_stone run say BZ_WAXSTONE_CONTROL<--[HERE]"],"ok":true}`.
- `SELFTEST=1`: `SELFTEST: the wax and stone grate cell was carvable_wax, not air`;
  `SELFTEST: the none-band filled_porous cell stayed untouched, not carvable_wax`;
  then `FAIL: SELFTEST: the inverted claims were false; the package answers real
  values (selftest, must fail)` + `EXIT:1`.
- The updated beehive masks are proved in the same run: chunk (216,264)
  `BZ_WAX_THINNED chunk 216,264 y5 10 y6 7 y250 7 y251 13 of 16`; chunk
  (232,232) `BZ_WAX_CHUNK2 chunk 232,232 y5 14 y6 3 y250 5 y251 11 of 16`;
  chunk (248,216) `BZ_WAX_CHUNK3 chunk 248,216 y5 9 y6 6 y250 5 y251 9 of 16`.

**Red first:** run **52028268381** (`unit-test-red-022.log`, github
workflow_dispatch on `test/github-actions-the_bumblezone` at head `cd9ecaa`,
old pin ee172b7): fmt `EXIT:0`; unit `test result: FAILED. 53 passed; 4
failed` — `the_carried_types_are_referenced_by_the_biomes` (left 3 types, right
4), `the_features_readout_prints_the_jar_lists` (howling readout `1 carried`
without wax_and_stone, expected `2 carried`),
`the_open_simplex2f_noise_matches_the_jars_vectors` (0x0, want
0x3fcf4c7933a00f89) and `the_wax_and_stone_bands_follow_the_jars_bands` (0, want
0x3fa609862c922388) — `EXIT:101`; the e2e job was skipped by the `needs:
ladder` gate. **Intermediate hosted runs (recorded honestly, not the TDD red or
green):** 52021314498 (fmt `EXIT:1` on the new tests' formatting; e2e skipped),
52026216348 (workflow_dispatch on sengi, queued-stalled 905s, cancelled),
52029133620 (push-triggered on the old pin at head `d318d51`, fmt `EXIT:1` on
the `noise2` call in `src/lib.rs`; e2e skipped). After the 0632bb9 re-cut and
the fmt fix the first new-pin run was green.

**Green:** hosted run **53166719006**, branch
`test/github-actions-the_bumblezone` at
`206c7e830cab2fc4180953cc4fe9bd07963b46a4` (push-triggered workflow run,
`sengi-basic-4-ubuntu-2404`; `ROUTE_DECISION backend=sengi kind=full
run=53166719006 runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit
`test result: ok. 57 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`,
**0 warnings**; package **two builds byte-identical** (`BUILD_CMP=identical`),
**157,446 B**, SHA-256
`4f66d532a25c89c663f857f7edcd58903b634fdaea084eb32980022008416e92`;
`package-check.log` reads `the_bumblezone 0.1.22 (native-mod, format
native-1/0632bb989214233e82dcd837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 157446 bytes, SHA-256 4f66d532…` `CHECK_EXIT=0`;
`package-fits.log` reads `0632bb9  made for` `FITS_EXIT=0`;
`native-build.log` reads `native-0632bb9-382440b83e56 built and selected for
its instance.` `EXIT:0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=27`). E2E
`PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.
`verify-sdk-package.py the_bumblezone` -> **1/1** (package matches the tree;
runtime byte-identical `42c0df8c624a`; 57 tests; 0 clippy warnings).

**Coverage rows updated:** `biome carvers / configured features` and
`configured / placed features` (0.1.22: `wax_and_stone_surface_bands` in
`howling_constructs` step 0, proved in a force-loaded `howling_constructs`
chunk; the beehive masks re-proved at the shifted step-0 index); the new
`the_bumblezone:sugar_infused_stone` / `sugar_infused_cobblestone` block row;
the `Gaps / blocked symbols` bullet records 4 carried of 23 custom configured
types and 19 remaining uncarried. `carry.py --check`,
`feature_contract.py --check`, `gen_feature_data.py --check`,
`gen_biomes.py --check`, `wax_stone_oracle.py --selftest` and `--check-e2e
tools/e2e.sh`, `wax_oracle.py --selftest` and `--check-e2e tools/e2e.sh` are all
green; `check_provenance.py` reports **0** jar-derived asset bytes.

**Upstream defects:** none new in this slice. Recorded deviations: (1) the
surface scan approximates the jar's `previous.getCollisionShape(level, pos).isEmpty()`
with `can_occlude() == false` because `FeatureContext` has no collision-shape
query (only differs for a non-occluding block with non-empty collision above
the floor); (2) the jar's `neighborChanged`/`onPlace` `sugarifyNeighboringWater`
on the two data-only blocks is not carried (no neighbor/place hook; the
sugar-water fluid is not carried).

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.22.txt`
names the exact digest and hosted proof; publish opened **PR 4753**
(`Update the_bumblezone 0.1.22`,
https://github.com/horizon-rust/horizon-mods/pull/4753, **OPEN**, head
`71d2e788e76a328dd7c9e770f0e286bf71437d69`, branch
`submit/the_bumblezone-0.1.22`, one commit off `main` adding the 0.1.22
`[[versions]]` record newest-first and naming the superseded merged PR 4189;
`main` entry blob at the gate was `ba833cbb80a1d3adb5c37e6e5f54930616c0ed45`
carrying 0.1.21; release asset `the_bumblezone-0.1.22` 157,446 B, digest
`sha256:4f66d532a25c89c663f857f7edcd58903b634fdaea084eb32980022008416e92` on
AdLf0208/the_bumblezone). `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.22`
passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.22.txt`):

ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.22 build=5a51f185-880b-4ffc-aaef-426bcad3038e trigger=push_event outcome=success version_id=f03bde22-acc6-46a9-92a0-e1a7ac422601 sha256=4f66d532a25c89c663f857f7edcd58903b634fdaea084eb32980022008416e92 size=157446
BUILD_UUID=5a51f185-880b-4ffc-aaef-426bcad3038e
VERSION_ID=f03bde22-acc6-46a9-92a0-e1a7ac422601
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.22 sha256=4f66d532a25c89c663f857f7edcd58903b634fdaea084eb32980022008416e92 size_bytes=157446
EXIT:0

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 27 frame(s), sha256 1bd2e9a6e9451f561b7ef9a2efa67b8e22491ea27b82b04cc9eca808dfcac1bc 499badd24d650cc6576e78a6d79821b8a16500cb34c218249640685920a17f4c 6ca4cbd89399acb4b1593391644c9ef88f00dc3512114ebb6882d07469c08346 0fd343ae78a5660578ad28a8314aa21d901a4a5eb8c938a5002a46f3d9ad8fd5 7ad4d0aa9b45d470b8d302f47d0a1fdf7a88168f58d6d50ac24e37396b8acd2c 32130405ac45f49b7a6f2c4710507440879d752a13ba5c590f4a2b8c769636b5 b4c7c504b748e75c1a41f19675ddb0ff9bf95becc96c1f3105ad0208c1e3e760 ebb7eb9f739d71566722b7c58915fd4142f430a7ec9ae0af3bf93d24df12527c a3a47f1451b640f663faa50570540d4542610028e41ffaf4c765cad7f88f72a8 58f407e518e7b84897f33141c1a5d9e895a64a10d3a60ff1bf5c6a93cde6412a 2c222b7e52ad4bfff8aaf78be80b7764c0466370e1049e669e62b56911220629 68c78d452d8080bae865691ebf31db57b2e88d82a86244a4eb0a7520548fda18 64b53f03ed6c1cc43a029d0f45582269293aaf51e13e911ecee197dc8466fdb9 0d8d3d8c0ad76e5bda0f468fa88832ab0346a77e46c400d5b6d5d599b834440b 1cb0982946647a6a3852cc1778805aba614dfdee87adc3b1b7163d06a51b80de 25d1ed74c04af4b8678e9cab48cfff0342f074ff900ed5465a45c6f531c2954b c01ffc4e21426037d44ddfa7cd565913bb58dc10fcdf8badd844946b59072a90 2c9078f78d6d8048bb4381bbb4622854adb6685519ba56df8cde0d147d005444 7d5e15a9372647d433fb670b30e4572afe79ea48dd391f092ed44434a4e8b186 9b285c3b6f9365303a66916da827690f1a8b19150bae7d1911393147fff1bef8 8cca6beea1d6df761131d74cd540a1f41fd0c9d415f0e85e3d5f64a006ee3802 0099e6fe62fdaeb7960292d549fc15f9b69ab26b8bd55ad0565496c87b6acfcc bbf75b9463732eb0ffdd24fe19a5fbc349c91755d42d96d366c2a36223341822 46bb822bb33967db3a2bc093610a807dff9e69e9bb05a1684eab6740cc89ec5a 9cada654dc722b22adc5a03958031bde40bbf1e4139b8daa8054b5e3fdc02473 0f6cf96545c72d9044dcdab6fc519db17e0549b15b0a306fc339166bcf237254 4b7a1926aa8a9a4c3ebf0833d13ce176580eb720668d92c580d4a925196c956d, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53166719006.txt and shots-manifest.txt; the two new 0.1.22 frames waxstone-baseline/waxstone-chat show the BZ_WAXSTONE_* sentinels, the howling_constructs readout naming carried wax_and_stone_surface_bands (step 0) and the BZ_WAX_STONE chunk -64,-20 grate yes bricks yes stone yes cobble yes none-orig yes summary; the surface frames show BZ_PLACED_SUGAR_STONE/COBBLE and the surface rule; the updated chunk2/chunk3/thinned frames match the shifted beehive masks (10/7/7/13, 14/3/5/11, 9/6/5/9); the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53166719006 runner_label=sengi-basic-4-ubuntu-2404; push-triggered workflow run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at 206c7e8; the TDD red 52028268381 and intermediates 52021314498, 52026216348, 52029133620 were GitHub runs); single backend: no other backend tried

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.22` (PR 4753, https://github.com/horizon-rust/horizon-mods/pull/4753):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.22 build=5a51f185-880b-4ffc-aaef-426bcad3038e trigger=push_event outcome=success version_id=f03bde22-acc6-46a9-92a0-e1a7ac422601 sha256=4f66d532a25c89c663f857f7edcd58903b634fdaea084eb32980022008416e92 size=157446
BUILD_UUID=5a51f185-880b-4ffc-aaef-426bcad3038e
VERSION_ID=f03bde22-acc6-46a9-92a0-e1a7ac422601
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.22 sha256=4f66d532a25c89c663f857f7edcd58903b634fdaea084eb32980022008416e92 size_bytes=157446
EXIT:0

## Next slice

**Family:** the jar's next custom feature type with an empty placement list and
one new data-only block: `the_bumblezone:layered_block_surface` in
`pollinated_fields` step 4 (`the_bumblezone:pollinated_surface_thin`,
configured feature `{"biome": "the_bumblezone:pollinated_fields",
"biome_tag_to_not_fuzz_into": "the_bumblezone:pollinated", "height": 1,
"state": {"Name": "the_bumblezone:pile_of_pollen", "Properties": {"layers":
"8"}}, "rare_state": {"Name": "the_bumblezone:pile_of_pollen_suspicious",
"Properties": {"dusted": "0"}}, "rare_state_chance": 0.1,
"suspicious_block_loot": "the_bumblezone:archaeology/pollinated_field_suspicious"}`,
placed feature `placement: []`), writing the port's own registered data-only
`the_bumblezone:pile_of_pollen` block (layers 1..8; noOcclusion, noCollision,
strength 0.1, replaceable, pushReaction destroy, snow sound, yellow map color)
and, if carried, `pile_of_pollen_suspicious` (`dusted` 0..3) in the jar's
`OpenSimplex2F.noise3_Classic` layer-height bands (`0.035` xz scale, `0.015` y
scale, `layerHeight = clamp(1, (|noise| * 0.63 + 0.4) * 8, 8)`); the feature
walks the 3x3 chunks around the origin and writes upward over a sturdy face
above the sea-level scan, `setBlock(..., false)`, with the rare-state
`nextFloat() < rareStateChance` draw.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features` (4 of the jar's 23 custom configured types
carried; `layered_block_surface` is in `pollinated_fields` step 4 /
`pollinated_pillar` step 4 and needs the `pile_of_pollen` data-only block) and
the `Gaps / blocked symbols` bullet `blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed
feature shape proved in 0.1.17/0.1.20/0.1.21/0.1.22: one data-only block
registration, an authored 26.3 configured/placed feature pair with the jar's
empty placement list, and a pure-Rust placer reusing the carried
`OpenSimplex2F`, with an independent oracle and zero jar bytes. The suspicious
block's `BrushableBlockEntity` loot table is not expressible through a
data-only block and must be recorded as a deviation (or the rare state left
unplaced with `blocked(brushable-block-entity)`).

**Concrete `ctl` assertion:** find a `pollinated_fields` chunk with
`ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"` (expect `... | biome
the_bumblezone:pollinated_fields (2)`), force-load it and before any
`/place feature` probe the oracle-derived surface cells with `ctl command
"execute in the_bumblezone:the_bumblezone if block <x> <y> <z>
the_bumblezone:pile_of_pollen[layers=8] run say BZ_POLLEN_SURFACE"` and a
differential non-`pollinated_fields` column probe empty, assert `ctl chat
"/the_bumblezone features the_bumblezone:pollinated_fields"` prints `... carried
the_bumblezone:pollinated_surface_thin (step 4)`, the unmodded control refuses
the dimension and the block (`Unknown dimension` / `Unknown block type
'the_bumblezone:pile_of_pollen'`), and `SELFTEST=1` (inverted: the cell is air)
ends `EXIT:1`; a `SHOT_GATE=PASS` frame shows the sentinel.

## Slice 0.1.23 - the fifth custom feature type: layered_block_surface in pollinated_fields and pollinated_pillar step 4

**Family:** the jar's fifth custom feature type the port can place today,
`the_bumblezone:layered_block_surface`, with its two configured features
`pollinated_surface_thin` (`the_bumblezone:pollinated_fields`, height 1,
rare_state_chance 0.1) and `pollinated_surface_thick`
(`the_bumblezone:pollinated_pillar`, height 3, rare_state_chance 0.01), both
placed features with the jar's empty placement list, installed in
pollinated_fields / pollinated_pillar step 4, writing the port's own data-only
`the_bumblezone:pile_of_pollen` (`layers` 1..8) and
`the_bumblezone:pile_of_pollen_suspicious` (`dusted` 0..3) blocks in the jar's
`OpenSimplex2F.noise3_Classic` layer-height bands.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 57 placed
ids resolving to 26 distinct configured types (23 custom `the_bumblezone:*` +
3 vanilla); 5 custom types are now carried and **18 remain uncarried**.

**Artefact re-derivation (the 7.17.3 jar wins over the older source):** the
0.1.22 `## Next slice` described the 7.11.6 upstream `LayeredBlockSurface`
(the 3x3 chunk walk). The cached jar 7.17.3's `LayeredBlockSurface.class`
(matching upstream tag 7.16.0) walks **only the origin chunk's** 16x16 columns:
it reads the section's stored noise biome at the column's y-255 quart
(`UnsafeBulkSectionAccess.getBiome`), skips a column in
`biome_tag_to_not_fuzz_into` (`the_bumblezone:pollinated`), otherwise probes
north/east/south/west two blocks away and draws `nextBoolean()` when a target
biome is there (`lowerPile` halves the top layer, `max(1, layer/2)`), scans y
255 down to sea level - 1 (39) for a non-air block with air above and a sturdy
up face, writes upward for `height` blocks (`y + height < 255`, `setBlock(...,
false)`), computes the top layer from `OpenSimplex2F.noise3_Classic(x * 0.035f,
y * 0.015f + height, z * 0.035f)` as `clamp(1, (int)((|noise| * 0.63 + 0.4) *
8), 8)`, and draws `nextFloat() < rareStateChance` when `height < configHeight
|| layerHeight == 8`. The 0.1.23 placer follows the jar, not the older source.

**Pin:** Horizon `0632bb989214233e82dcd837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.23**).

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py --check` -> `OK 9 biomes / 57 feature types / 172
  entries / carvers 0`; `configs.pollinated_surface_thin = {...}` and
  `configs.pollinated_surface_thick = {...}` (the jar's `biome`,
  `biome_tag_to_not_fuzz_into`, `height`, `state`, `rare_state`,
  `rare_state_chance`, `suspicious_block_loot` values); both placements `[]`.
- `tools/gen_feature_data.py` (`CARRIED` now six; the configured feature config
  is looked up by the placed short name because both `pollinated_surface_thin`
  and `_thick` have type `the_bumblezone:layered_block_surface`) writes our own
  `worldgen/feature/pollinated_surface_thin.json` / `_thick.json` and
  `worldgen/placed_feature/pollinated_surface_thin.json` / `_thick.json` into
  both `data/` and the bundled `worldgen_pack`; `tools/gen_biomes.py` puts the
  placed ids into `pollinated_fields` / `pollinated_pillar` step 4 of both
  authored biome roots; `tools/carry.py` allow-lists the two feature files.
  `gen_feature_data.py --check` -> `OK src/feature_data.rs and 24 worldgen
  files match the contract`; `gen_biomes.py --check` -> `OK 9 biome files match
  the generator in both data roots (26543 bytes)`; `carry.py --check` green;
  `check_provenance.py` reports **0** jar-derived asset bytes (140 tree
  candidates, 664,992 B; package 137 entries, 0 packaged art files).

**Change (product):**
- `data/the_bumblezone/horizon/block/pile_of_pollen.json` and
  `pile_of_pollen_suspicious.json` (new): data-only blocks on the
  `minecraft:honeycomb_block` template with hardness 0.1,
  explosion_resistance 0.1, map_color 18 (MapColor.COLOR_YELLOW), sounds
  `minecraft:snow_block`, occludes false, redstone_conductor false,
  requires_tool false, instrument HARP; `pile_of_pollen` declares `layers` enum
  `1..8` (default 1) with per-layer outline shapes (2/16 per layer) and empty
  collision shapes; `pile_of_pollen_suspicious` declares `dusted` enum `0..3`
  (default 0) and empty collision shapes.
- `src/runtime.rs` gains `LAYERED_SURFACE_FUZZ_DIRECTIONS`,
  `LAYERED_SURFACE_XZ_SCALE` / `LAYERED_SURFACE_Y_SCALE`,
  `layered_surface_noise` (the f32-promoted `OpenSimplex2F.noise3_Classic`
  draw), `layered_surface_layer_height` (the `clamp(1, (int)((|noise| * 0.63 +
  0.4) * 8), 8)` rule), `layered_surface_lower_pile` (`max(1, layer/2)`),
  `layered_surface_rare_eligible` (`height < configHeight || layerHeight ==
  8`) and `biome_tag_members` (the carried tag lookup); `CARRIED_TYPES` names
  all five carried types; `mod tag_data` is no longer `#[cfg(test)]` because
  the feature reads the carried tag in production. `src/lib.rs` registers
  `BzLayeredBlockSurface` under `the_bumblezone:layered_block_surface` with the
  full `BiomeBasedLayerConfig` schema (biome, biome_tag_to_not_fuzz_into,
  height Int 0..4064, state/rare_state Object schemas, rare_state_chance Float
  0..1, suspicious_block_loot Identifier); its `FeatureType::place` loops the
  chunk's 16x16 columns (x outer, z inner), checks
  `context.noise_biome_is([bx >> 2, max_y >> 2, bz >> 2], &biome)`, skips the
  tag members, probes the four directions two blocks away with
  `context.random().next_boolean()`, scans `y >= sea_level - 1` with
  `previous.block() == air`, `is_face_sturdy(..., BlockFace::Up,
  SupportType::Full)`, writes `pile_of_pollen[layers=layerHeight]` (or
  `pile_of_pollen_suspicious[dusted=0]` on a rare draw) upward for `height`
  blocks with `BlockUpdateFlags::NONE`. `tools/layered_surface_oracle.py` (new)
  independently re-derives the feature order (`build_features_per_step`),
  the stored-biome gate, the layer heights and the rare draws
  (`--selftest` -> `SELFTEST OK: 5 OpenSimplex2F reference vectors and 3 pinned
  cell draws match bit-for-bit; step-4 order is thick 0 / thin 1 and step 0 is
  unchanged; plan (-3, 1) has 256 pollen columns with layers [3, 4, 5, 6, 7, 8]
  and 1 rare cell; thick plan (-8, -4) has 22 lowered columns`; `--check-e2e
  tools/e2e.sh` -> `E2E ORACLE CHECK OK: 256 layered_block_surface surface
  columns at chunk (-3, 1) seed 20261105 match the pinned e2e cells`). Version
  **0.1.23** in `horizon-mod.toml` and `Cargo.toml`; `README.md` and
  `PROVENANCE.md` updated.

**In-game assertion (fail-capable, mirrored `e2e-human.log` of run 53177689932):**
- `E2E ORACLE CHECK OK: 256 layered_block_surface surface columns at chunk (-3, 1) seed 20261105 match the pinned e2e cells`; `OK POLLEN_SURFACE_CELL = -42 59 17 (pile_of_pollen[layers=8], noise -0.965034 bits=bfeee18f8d0f50ec)`; `OK POLLEN_RARE_CELL = -40 61 18 (pile_of_pollen_suspicious[dusted=0], noise -0.966078 bits=bfeeea1bbeaf6cc9, layer 8)`; `OK POLLEN_LAYER5_CELL = -48 56 16 (pile_of_pollen[layers=5], noise -0.508606)`; `OK POLLEN_DIFF_CELL = -239 43 10 (hive_pillar at y 255, floor top 42, air, no pile)`.
- `pollen search reply [-40,0,24]: the_bumblezone:the_bumblezone | ... | layers 7 | biome the_bumblezone:pollinated_fields (2)`; `pollen top quart reply [-40,255,18]: ... | layers 7 | biome the_bumblezone:pollinated_fields (2)`.
- `generated floor [-48,0,16]: {"chat":["[Player41215] BZ_POLLEN_READY"],"ok":true}`; `pollen surface cell [-42 59 17]: ... BZ_POLLEN_SURFACE`; `pollen layer 5 cell [-48 56 16]: ... BZ_POLLEN_LAYER5`; `pollen layer 3 cell [-48 65 25]: ... BZ_POLLEN_LAYER3`; `pollen layer 7 cell [-45 55 16]: ... BZ_POLLEN_LAYER7`; `pollen rare cell [-40 61 18]: ... BZ_POLLEN_RARE`; `pollen surface cell air probe [-42 59 17]: {"chat":[],"ok":true}`; `pollen differential air cell [-239 43 10]: ... BZ_POLLEN_DIFF_AIR`; `pollen differential pile probe [-239 43 10]: {"chat":[],"ok":true}`.
- `reply: the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; carvers 0; 19 placed ids -> 13 types (2 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_surface_thin (step 4)`; `reply: the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8; carvers 0; 14 placed ids -> 13 types (2 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_surface_thick (step 4)`.
- control: `control dimension: {"chat":["Unknown dimension 'the_bumblezone:the_bumblezone'"],"ok":true}`; `control pollen probe: {"chat":["Unknown block type 'the_bumblezone:pile_of_pollen'","...-42 59 17 the_bumblezone:pile_of_pollen[layers=8] run say BZ_POLLEN_CONTROL<--[HERE]"],"ok":true}`.
- `SELFTEST=1`: `SELFTEST: the pollen surface cell was pile_of_pollen, not air`; `SELFTEST: the differential column stayed air, not pile_of_pollen`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.
- the exported frame `pollen-chat.png` shows `[Player28063] BZ_POLLEN_SUMMARY chunk -3,1 layer8 yes layer5 yes layer3 yes layer7 yes rare yes diff-air yes` and both step-4 readouts.

**Red first:** run **53175134021** (`unit-test-red-023.log`, sengi, branch `test/github-actions-the_bumblezone` at `0cadf7d`): fmt `EXIT:0`; unit `test result: FAILED. 55 passed; 3 failed` — `the_carried_types_are_referenced_by_the_biomes` (left 4 types, right 5), `the_features_readout_prints_the_jar_lists` (pollinated_fields readout `1 carried` without pollinated_surface_thin, expected `2 carried` with it in step 4) and `the_layered_surface_bands_follow_the_jars_rule` (left 0, right 13830248910585556169 = `0xbfeeea1bbeaf6cc9`) — `EXIT:101`; the e2e job was skipped by the `needs: ladder` gate. **Intermediate hosted runs (recorded honestly, not the TDD red or green):** 53174613138 (fmt `EXIT:1` on the new test's `assert_eq!` wrapping; e2e skipped), 53177091113 (fmt `EXIT:0`; compile `E0433` `tag_data` unresolved because `mod tag_data` was `#[cfg(test)]`-only; e2e skipped).

**Green:** hosted run **53177689932**, branch `test/github-actions-the_bumblezone` at `481047fdff392e2c4e090e8863143aebf79ea4f9` (`ROUTE_DECISION backend=sengi kind=full run=53177689932 runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit `test result: ok. 58 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**; package **two builds byte-identical** (`BUILD_CMP=identical`), **166,100 B**, SHA-256 `912a38de0cd31623c9252b58c1a80135778e99996c8d9b2c1e36c6fae8b0cae0`; `package-check.log` reads `the_bumblezone 0.1.23 (native-mod, format native-1/0632bb989214233e82dcd837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c, for 26.4.1) 166100 bytes, SHA-256 912a38de0cd31623c9252b58c1a80135778e99996c8d9b2c1e36c6fae8b0cae0, unsigned` `CHECK_EXIT=0`; `package-fits.log` reads `0632bb9  made for` `FITS_EXIT=0`; `native-build.log` reads `native-0632bb9-5b88438e500c built and selected for its instance.` `EXIT:0`; mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=29`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`. `verify-sdk-package.py the_bumblezone` -> **1/1** (package matches the tree; runtime byte-identical `7536647f2e8d`; 58 tests; 0 clippy warnings).

**Coverage rows updated:** `biome carvers / configured features` and
`configured / placed features` (0.1.23: `layered_block_surface` in
`pollinated_fields` / `pollinated_pillar` step 4, proved in a force-loaded
`pollinated_fields` chunk; the step-4 order is thick 0 / thin 1 and the step-0
beehive index is unchanged); the new `the_bumblezone:pile_of_pollen` /
`pile_of_pollen_suspicious` block row; the `Gaps / blocked symbols` bullet
records 5 carried of 23 custom configured types and 18 remaining uncarried.
`carry.py --check`, `feature_contract.py --check`, `gen_feature_data.py
--check`, `gen_biomes.py --check`, `layered_surface_oracle.py --selftest` and
`--check-e2e tools/e2e.sh`, `wax_oracle.py --check-e2e`, `wax_roads_oracle.py
--check-e2e`, `glister_oracle.py --check-e2e`, `wax_stone_oracle.py
--check-e2e` are all green; `check_provenance.py` reports **0** jar-derived
asset bytes.

**Upstream defects:** none new in this slice. Recorded deviations: (1) the
jar's fluid-state check (`currentBlockState.getFluidState().isEmpty()`) is
assumed true because `FeatureContext` exposes no fluid query and the carried
BZ terrain places no fluids; (2) no `scheduleTick` on `pile_of_pollen` (no
FeatureContext schedule-tick method; the data-only block has no falling
behavior); (3) `pile_of_pollen_suspicious` is a data-only block with `dusted`
0..3 but no `BrushableBlockEntity` / loot table
`the_bumblezone:archaeology/pollinated_field_suspicious`
(`blocked(brushable-block-entity)`); (4) data-only block properties not
expressible: `pushReaction DESTROY` (Horizon's `push_reaction` enum has no
Destroy variant; the template reaction is inherited), `isSuffocating=false`,
`isViewBlocking=true`, `FallingBlock`, entity slow, particles, `canSurvive` and
`canBeReplaced`; (5) `setBlock(..., false)` is `BlockUpdateFlags::NONE`; the
section palette is read through `noise_biome_is` and the exact air check
through the `minecraft:air` BlockKey.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 29 frame(s), sha256 11e01ce23b75f14330b15158a514f28f6d629603dd2a3b02c783ed6e7e19c292 3c3d18627d47d130b2fd00ad10ae53bac771ebca2162823d2bcfc9a2bc9fb721 2d278312b0d14e91d681d4ba9655b036b460b7b5615e4c5b7dc887141e3d52c5 1eeee1ff5c4fe3c53d5f5b5d0802bd75f0fa2808f869f671fa4dd92f904120ae 30074e245c6d5fb6aa34154f26a66241423a6bd1936cf6f062e9efc36bceecb0 8ff82ebd8de256c955cd17ad0104bf244d45ef7217b188320dfa657919c81e57 815e6dfaa5cf6438062162f99aa27842f8591eeb65d6f710be3f139906586106 4cbdb960f0cb57905e1cf24229c680fac92c3054488b1c0cd3dc8ec8d913da1b b581de7329a13e480b626196079f7c4465527d8123b3239d3da8144820bb6e9f 4c670a26403103970846e078bdf0667428c066bf2e55f40bcf5bc07bec36feed 47060122b228eb84d38e71efa91af190af315805dae991da09b44fc1aba4a824 8f1ff260ecd6782d405e3a7579e977c96478056bbf1e6469c8f78ebf6eb2264d 03eeec91401e2f007fd1f98c1916d04600ddfafd8aa78baace3c06c487fc7118 a34e7a59d7b328b134640c37c925c7997b056cfd56f89d8e04841780720ffedb 38089a21726f3a1f5fc037ee63f74284a4dfd75beac53e160dc9c93ec0066666 b7af558ae0816a84ff98caf7c6f8721f1c4e1ebcc3ca5bbe9f203a10c1a32189 6c6424d4f80ca9d2c7fc4a8de6a15796ca1a053f4cf907d47aff89cb198dccca 87c9f9331dc88e5f4c6cbe1569c3ac312edacbc06faf94ded24d56dc96e11225 afa59a88d8847241fef6f8ec416c575d3cd16698e7f79026c1e5ae885fae4f84 154eb8f5c478fe406fbc7f96d13a31e17c85b7743428182de65ea47ee0c6766a a3bd85d10e5a0ad8703698a31abc6360ff5bb4c602970c9f6be2598a07a2aeba 7279ceeb1144edd088a23a2f0c55d7d767ba28462a64b1056fc30a34be9984c2 dad2eb47b0f97058cb220876b683a4b0ca032fb0d268eb11db6654e49cce92b6 e14c369444c0592f2b862b4b3a6149d13ebd2a3105a157d060720a081b2b2a86 3178d8100c3cacce39cf758f660d20be03c13bf793c9e378471f3d4db1cad664 c07547ba5efa7b9201e3cc58a054ba318c3fc7375fadb30574667db893386f98 253094356b2e73955b2f1b78e414cb543d00979fa17b1752e78552bae669ec21 59993827878d0bf779ccf35128595fe89b1b2aafacafd931c781e635c40ab723 a99ce64bd960e2055b5372af6b57766d12a5aa76636b70efd90579c5cccea4f6, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53177689932.txt and shots-manifest.txt; the two new 0.1.23 pollen frames pollen-baseline/pollen-chat show BZ_POLLEN_RARE, BZ_POLLEN_DIFF_AIR, both step-4 feature readouts and the BZ_POLLEN_SUMMARY chunk -3,1 layer8 yes layer5 yes layer3 yes layer7 yes rare yes diff-air yes summary; the wax-chat frame shows the same summary plus BZ_WAX_BOUNDARIES; the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53177689932 runner_label=sengi-basic-4-ubuntu-2404; push-triggered workflow run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at 481047f; the TDD red 53175134021 and intermediates 53174613138, 53177091113 were all sengi runs on the same branch); single backend: no other backend tried

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.23.txt` names the exact digest and hosted proof; PR 4753 (`Update the_bumblezone 0.1.22`) was verified **MERGED** (2027-01-01T17:57:14Z) before publishing, so publish opened **PR 4766** (`Update the_bumblezone 0.1.23`, https://github.com/horizon-rust/horizon-mods/pull/4766, **OPEN**, head `909e3a1c1c814e098071beacafc074ce7cb0fbd6`, branch `submit/the_bumblezone-0.1.23`, one commit off `main` adding the 0.1.23 `[[versions]]` record newest-first; the body names the superseded merged PR 4753; `main` entry blob at the gate was `d8e5ef7445cc305872491a82895075add5d027f7` carrying 0.1.22; release asset `the_bumblezone-0.1.23` 166,100 B, digest `sha256:912a38de0cd31623c9252b58c1a80135778e99996c8d9b2c1e36c6fae8b0cae0` on AdLf0208/the_bumblezone). `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.23` passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.23.txt`):

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.23` (PR 4766, https://github.com/horizon-rust/horizon-mods/pull/4766):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.23 build=89004d25-4aac-4368-ade3-91e37007c146 trigger=push_event outcome=success version_id=2bf40db7-5ce3-46b0-a932-4695b5325870 sha256=912a38de0cd31623c9252b58c1a80135778e99996c8d9b2c1e36c6fae8b0cae0 size=166100
BUILD_UUID=89004d25-4aac-4368-ade3-91e37007c146
VERSION_ID=2bf40db7-5ce3-46b0-a932-4695b5325870
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.23 sha256=912a38de0cd31623c9252b58c1a80135778e99996c8d9b2c1e36c6fae8b0cae0 size_bytes=166100
EXIT:0

## Next slice

**Family:** the jar's next custom feature type with an empty placement list and
config `{}`: `the_bumblezone:pollinated_caves` (placed in `pollinated_fields`
step 0 and `pollinated_pillar` step 0 with empty placement lists; configured
feature `{}`), carving caves into `minecraft:cave_air` and writing
`the_bumblezone:pile_of_pollen[layers=1..8]` and
`the_bumblezone:filled_porous_honeycomb_block` from two OpenSimplex2F noises
(seed and seed + 3451), now that `pile_of_pollen` is registered.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features` (5 of the jar's 23 custom configured types
carried; `pollinated_caves` is the only remaining custom type with an empty
placement list and no custom placement modifier) and the `Gaps / blocked
symbols` bullet `blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed
feature shape proved in 0.1.17/0.1.20/0.1.21/0.1.22/0.1.23: no new block (the
carried `pile_of_pollen` and `filled_porous_honeycomb_block` blocks plus the
vanilla `minecraft:cave_air`), an authored 26.3 configured/placed feature pair
with the jar's empty placement list, and a pure-Rust placer reusing the
carried `OpenSimplex2F`, with an independent oracle and zero jar bytes. The
jar's `NO_CAVES` structure-start range is not expressible (FeatureContext has
no structure query; the port places no structures in worldgen) and must be
recorded as a deviation, and the fluid-state checks are the same deviation as
0.1.23.

**Concrete `ctl` assertion:** find a `pollinated_fields` chunk with `ctl chat
"/the_bumblezone dimension <x> 0 <z> 20261105"` (expect `... | biome
the_bumblezone:pollinated_fields (2)`), force-load it and before any `/place
feature` probe the oracle-derived carved cell with `ctl command "execute in
the_bumblezone:the_bumblezone if block <x> <y> <z> minecraft:cave_air run say
BZ_POLLEN_CAVE"` and a pile cell with `... if block <x> <y> <z>
the_bumblezone:pile_of_pollen[layers=<n>] run say BZ_POLLEN_CAVE_PILE"`, a
differential untouched `filled_porous_honeycomb_block` cell probe, assert `ctl
chat "/the_bumblezone features the_bumblezone:pollinated_fields"` prints
`... carried the_bumblezone:pollinated_caves (step 0)` alongside the carried
beehive/thin entries, the unmodded control refuses the dimension and the block
(`Unknown dimension` / `Unknown block type 'the_bumblezone:pile_of_pollen'`),
and `SELFTEST=1` (inverted: the carved cell is solid) ends `EXIT:1`; a
`SHOT_GATE=PASS` frame shows the sentinel.
## Slice 0.1.24 - the sixth custom feature type: pollinated_caves in pollinated_fields and pollinated_pillar step 0

**Family:** the jar's sixth custom feature type the port can place today,
`the_bumblezone:pollinated_caves` (configured feature `{}`, placed feature
with the jar's empty placement list, installed in `pollinated_fields` step 0
and `pollinated_pillar` step 0), carving `minecraft:cave_air` and writing
`the_bumblezone:pile_of_pollen[layers=3]` and
`the_bumblezone:filled_porous_honeycomb_block` from two OpenSimplex2F noises
(the level seed and seed + 3451), and carrying the jar's
`force_cave_to_not_carve` block tag as our own authored tag file.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 57 placed
ids resolving to 26 distinct configured types (23 custom `the_bumblezone:*` +
3 vanilla); 6 custom types are now carried and **17 remain uncarried**.

**Artefact re-derivation (the 7.17.3 jar wins):** the jar's
`data/the_bumblezone/worldgen/configured_feature/pollinated_caves.json` is
`{"config": {}, "type": "the_bumblezone:pollinated_caves"}` and its
`placed_feature/pollinated_caves.json` is
`{"feature": "the_bumblezone:pollinated_caves", "placement": []}`; the jar's
`pollinated_fields` and `pollinated_pillar` step 0 both list
`the_bumblezone:beehive_beeswax_boundaries` then `the_bumblezone:pollinated_caves`
(index 1 of 2). The cached jar's `PollinatedCaves.class` (matching upstream tag
7.16.0) walks y offsets 15..genDepth-15 with the `LevelChunkSection.hasOnlyAir`
skip (`y += 16 - (y % 16)` then the loop's own `y++`, which also skips the first
block of the following section), draws `OpenSimplex2F(seed)` and
`OpenSimplex2F(seed + 3451)` at `(x * 0.01, z * 0.01, y * 0.0325)`, gates on
`noise1 = |draw| >= 0.037` (skipping z by 6/4/2 at 0.6/0.4/0.2), computes
`final = noise1^2 + noise2^2 + max((30f - yOffset) / 90f, 0)`, carves
`final < (double) 0.015f`, writes the filled porous shell in
`(double) 0.0105f..0.015f` when `(noise1 * 3) % 2 < 0.35`, and otherwise skips
z on `final >= 0.6/0.4/0.2`. `carve` refuses air, `pile_of_pollen` and the
`force_cave_to_not_carve` tag (`data/the_bumblezone/tags/block/worldgen_checks/
force_cave_to_not_carve.json`, 23 values: grass_block, obsidian, crying
obsidian, purpur block/pillar, 16 concretes, `#minecraft:leaves`,
`#minecraft:logs`); a motion-blocking block below becomes
`pile_of_pollen[layers = (int) max(min((noise1 + 1) * 3, 8), 1)]` (always 3,
because the carve branch runs only under noise1 < 0.037) with
`carveHeight = abs((int)((noise1 * 1000) % 0.8)) * 4 + 2` (always 2: the
remainder is below 1) `cave_air` blocks above, else the cell becomes
`cave_air`. The step-0 feature order is re-derived: `pollinated_caves` is
index 0, then `wax_and_stone_surface_bands` 1, `beehive_beeswax_boundaries` 2,
`carvable_wax_roads` 3, `glistering_honey_crystal_ceiling_bands` 4; step 4
stays thick 0 / thin 1.

**Pin:** Horizon `0632bb989214233e82d837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.24**).

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py --check` -> `OK 9 biomes / 57 feature types / 172
  entries / carvers 0 / block tags 1 (23 values)`; the contract now also holds
  `block_tags` (the jar's `force_cave_to_not_carve` values, nested vanilla tags
  kept verbatim).
- `tools/gen_feature_data.py` (`CARRIED` now seven) writes our own
  `worldgen/feature/pollinated_caves.json` (`{"type":
  "the_bumblezone:pollinated_caves"}`) and `worldgen/placed_feature/
  pollinated_caves.json` (`{"feature": "the_bumblezone:pollinated_caves",
  "placement": []}`) into both `data/` and the bundled `worldgen_pack`, and our
  own `data/the_bumblezone/tags/block/worldgen_checks/
  force_cave_to_not_carve.json` (`{"values": [...]}`); `gen_biomes.py` puts
  the placed id into `pollinated_fields` and `pollinated_pillar` step 0 of both
  authored biome roots; `tools/carry.py` allow-lists `pollinated_caves.json`;
  `check_provenance.py` classifies the block tag as authored.
  `gen_feature_data.py --check` -> `OK src/feature_data.rs, 28 worldgen files
  and 1 block tag file(s) match the contract`; `gen_biomes.py --check` -> `OK 9
  biome files match the generator in both data roots (26633 bytes)`;
  `carry.py --check` green; `check_provenance.py` reports **0** jar-derived
  asset bytes (145 tree candidates, 688,879 B; the rebuilt package 173,553 B).

**Change (product):**
- `src/runtime.rs` gains the pollinated_caves constants and pure rules:
  `POLLINATED_CAVES_XZ_SCALE` (0.01), `POLLINATED_CAVES_Y_SCALE` (0.0325),
  `POLLINATED_CAVES_SEED_OFFSET` (3451), `POLLINATED_CAVES_NOISE_GATE` (0.037),
  `POLLINATED_CAVES_SKIP_BAND_1/2/3` (0.2/0.4/0.6),
  `POLLINATED_CAVES_CAVE_LIMIT` (`0.015_f32 as f64`),
  `POLLINATED_CAVES_SHELL_LIMIT` (`0.0105_f32 as f64`),
  `POLLINATED_CAVES_SHELL_PHASE` (0.35), `FORCE_CAVE_TO_NOT_CARVE_TAG`,
  `pollinated_caves_height_pressure` (the f32 `(30 - y) / 90` max 0 widened to
  f64), `pollinated_caves_cave_value`, `pollinated_caves_dz_skip`,
  `pollinated_caves_pile_layers` (clamp 1..8), `pollinated_caves_carve_height`,
  `pollinated_caves_shell_phase`, `pollinated_caves_section_skip` and
  `pollinated_caves_noise`; `CARRIED_TYPES` names all six carried types.
- `src/lib.rs` registers `BzPollinatedCaves` under `the_bumblezone:pollinated_caves`
  with the empty schema `Vec::new()`; its `FeatureType::place` walks y offsets
  15..genDepth-15 with a `SectionAir` cache reproducing the jar's
  `hasOnlyAir` skip (a 16x16x16 section scan once, non-air count kept exact on
  writes), draws both noises, applies the 0.2/0.4/0.6 z skips, and calls
  `carve`: refuses air, `pile_of_pollen` and the `force_cave_to_not_carve` tag
  (`block_in_tag`), writes `filled_porous_honeycomb_block` in the shell band
  when `(noise1 * 3) % 2 < 0.35`, and in the cave branch writes
  `pile_of_pollen[layers=3]` on a motion-blocking block below
  (`is_face_sturdy(..., Up, Full)`) with two `minecraft:cave_air` blocks above,
  else `cave_air`, all with `BlockUpdateFlags::NONE`.
- `tools/pollinated_caves_oracle.py` (new) independently re-derives the
  feature over the carried terrain contracts (`--selftest` -> `SELFTEST OK: 5
  JVM OpenSimplex2F reference vectors and 4 pinned cell draws match
  bit-for-bit; ... chunk (-18, -15) has 136 cave_air, 68 pile_of_pollen (layers
  [3]) and 55 filled_porous shell cells, with the untouched
  the_bumblezone:filled_porous_honeycomb_block differential cell`; `--check-e2e
  tools/e2e.sh` -> `E2E ORACLE CHECK OK: 136 cave_air, 68 pile_of_pollen
  (layers [3]) and 55 filled_porous shell cells at chunk (-18, -15) seed
  20261105 match the pinned e2e cells`). `tools/layered_surface_oracle.py` now
  simulates the step-0 caves before its step-4 scan (pinned cells unchanged);
  `tools/wax_oracle.py` derives the step-0 feature index (beehive 2) and its
  24 masks were re-derived; `tools/wax_stone_oracle.py` derives its index (1)
  and its pinned depths changed (grate 5, stone 4); the older terrain/surface
  e2e probes that the carried feature legitimately changes were moved or
  updated ([0,30..60,0] count 25 with pile at 46 + cave_air at 47; kept floor
  [28,30..60,-13] count 10 with pile at 35; bumbling ceiling bottom probe moved
  to the untouched (-320,232,-199); depth-0 hive top probe moved to the
  untouched (-484,86,292)). Version **0.1.24** in `horizon-mod.toml` and
  `Cargo.toml`; `README.md` and `PROVENANCE.md` updated.

**In-game assertion (fail-capable, mirrored `e2e-human.log` of run 53198483378):**
- `E2E ORACLE CHECK OK: 136 cave_air, 68 pile_of_pollen (layers [3]) and 55
  filled_porous shell cells at chunk (-18, -15) seed 20261105 match the pinned
  e2e cells`; `OK POLLEN_CAVE_CELL = -288 31 -234 (cave_air);
  POLLEN_CAVE_PILE_CELL = -288 30 -234 (pile:3); POLLEN_CAVE_SHELL_CELL = -288
  29 -232 (filled_porous); POLLEN_CAVE_DIFF_CELL = -288 36 -240 (untouched
  the_bumblezone:filled_porous_honeycomb_block)`.
- `pollen caves search reply [-280,0,-232]: ... | biome
  the_bumblezone:pollinated_fields (2)`; `generated floor [-288,0,-240]:
  {"chat":["[Player08076] BZ_POLLEN_CAVE_READY"],"ok":true}`; `pollen cave cell
  [-288 31 -234]: ... BZ_POLLEN_CAVE`; `pollen cave pile cell [-288 30 -234]:
  ... BZ_POLLEN_CAVE_PILE`; `pollen cave shell cell [-288 29 -232]: ...
  BZ_POLLEN_CAVE_SHELL`; `pollen cave differential untouched cell [-288 36
  -240]: ... BZ_POLLEN_CAVE_DIFF`; the differential cave and pile probes at
  [-288 36 -240] answered `{"chat":[],"ok":true}`.
- `reply: the_bumblezone:pollinated_fields features: 19 entries in steps
  0,3,4,5,6,7,8; carvers 0; 19 placed ids -> 13 types (3 carried); carried
  the_bumblezone:beehive_beeswax_boundaries (step 0); carried
  the_bumblezone:pollinated_caves (step 0); carried
  the_bumblezone:pollinated_surface_thin (step 4)`; `reply:
  the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8;
  carvers 0; 14 placed ids -> 13 types (3 carried); carried
  the_bumblezone:beehive_beeswax_boundaries (step 0); carried
  the_bumblezone:pollinated_caves (step 0); carried
  the_bumblezone:pollinated_surface_thick (step 4)`.
- control: `Unknown dimension 'the_bumblezone:the_bumblezone'` for the cave
  probe; `Unknown block type 'the_bumblezone:pile_of_pollen'` for the pile
  probe; `SELFTEST=1`: `SELFTEST: the carved cell was cave_air, not solid`;
  `SELFTEST: the pile cell was pile_of_pollen, not solid`; then `FAIL:
  SELFTEST: the inverted claims were false; the package answers real values
  (selftest, must fail)` + `EXIT:1`.
- the exported frame `pollen-caves-chat.png` shows `[Player30364]
  BZ_POLLEN_CAVE_SUMMARY chunk -18,-15 cave yes pile yes shell yes diff yes`
  and the updated 3-carried pollinated_fields readout; the other frames agree
  with their parsed assertions (the known chat-HUD lag on
  ship/structure/maze/layouts recorded, not hidden).

**Red first:** run **53188998746** (`unit-test-red-024.log`, push-triggered,
branch `test/github-actions-the_bumblezone` at `51498e0`): fmt `EXIT:0`; unit
`test result: FAILED. 56 passed; 3 failed` — `the_carried_types_are_referenced_by_the_biomes`
(left 5 types, right 6), `the_features_readout_prints_the_jar_lists`
(pollinated_fields readout `2 carried` without pollinated_caves, expected `3
carried` with it in step 0) and `the_pollinated_caves_rule_follows_the_jars_rule`
(noise1 at (-48,40,16) left 0, right 4597383797202104382 = `0x3fcd3034a05e303e`)
— `EXIT:101`; the e2e job was skipped by the `needs: ladder` gate. Intermediate
hosted runs (recorded honestly, not the TDD red or green): 53188103457 (fmt
`EXIT:1` on the new test's `assert_eq!` wrapping; e2e skipped), 53190331299
(fmt `EXIT:1` on the `is_face_sturdy` call wrapping in `src/lib.rs`; e2e
skipped), 53190831596 (fmt `EXIT:0`; unit `59 passed; 0 failed` `EXIT:0`;
clippy `EXIT:101` `manual_clamp` on `pollinated_caves_pile_layers`; e2e
skipped), 53191326683 (ladder success, package 173,553 B deployed; e2e failed
on the old terrain probe `[0,30..60,0]` still expecting 31 blocks while the
carried caves carve left 25; 4 frames), 53196050991 (ladder success; e2e
failed on the new pile assertion's jq field `.[2]` vs `.[3]`; 4 frames),
53197249770 (ladder success; e2e failed on the pollinated_fields readout
probe's marker colliding with the stale pollinated_pillar reply; 28 frames).

**Green:** hosted run **53198483378**, branch `test/github-actions-the_bumblezone`
at `d25af32a704cca874c0d995db889d098ca3bef57` (push-triggered, `ubuntu-24.04`;
`ROUTE_DECISION backend=github kind=full run=53198483378`): fmt `EXIT:0`; unit
`test result: ok. 59 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`,
**0 warnings**; package **two builds byte-identical** (`BUILD_CMP=identical`),
**173,553 B**, SHA-256
`604289ccd21c062241bbc3196c4168739a8a13dd3f228be0c92d70c183e0e614`;
`package-check.log` reads `the_bumblezone 0.1.24 (native-mod, format
native-1/0632bb989214233e82d837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 173553 bytes, SHA-256 604289cc…` `CHECK_EXIT=0`;
`package-fits.log` reads `0632bb9  made for` `FITS_EXIT=0`; `native-build.log`
reads `native-0632bb9-bda117bd626d built and selected for its instance.`
`EXIT:0`; mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod`
(`SHOT_GATE=PASS frames=31`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST`
`EXIT:1`. `verify-sdk-package.py the_bumblezone` -> **1/1** (package matches
the tree; 59 tests; 0 clippy warnings).

**Coverage rows updated:** `biome carvers / configured features` and
`configured / placed features` (0.1.24: `pollinated_caves` in
`pollinated_fields` / `pollinated_pillar` step 0, proved in a force-loaded
`pollinated_fields` chunk; the step-0 order is pollinated_caves 0,
wax_and_stone_surface_bands 1, beehive_beeswax_boundaries 2,
carvable_wax_roads 3, glistering_honey_crystal_ceiling_bands 4, step 4
unchanged); the new `the_bumblezone:force_cave_to_not_carve` block tag row; the
`Gaps / blocked symbols` bullet records 6 carried of 23 custom configured types
and 17 remaining uncarried. `carry.py --check`, `feature_contract.py --check`,
`gen_feature_data.py --check`, `gen_biomes.py --check`,
`pollinated_caves_oracle.py --selftest` and `--check-e2e tools/e2e.sh`,
`layered_surface_oracle.py --selftest` and `--check-e2e`, `wax_oracle.py
--selftest` and `--check-e2e`, `wax_stone_oracle.py --selftest` and
`--check-e2e`, `wax_roads_oracle.py --selftest` and `--check-e2e`,
`glister_oracle.py --selftest` and `--check-e2e` are all green;
`check_provenance.py` reports **0** jar-derived asset bytes.

**Upstream defects:** none new in this slice. Recorded deviations: (1) the
jar's NO_CAVES structure-start Y range is not expressible (`FeatureContext`
has no structure query; the port places no structures in worldgen), so no
structure-range skip runs; (2) the jar's fluid-state checks (current block and
six neighbours, plus the upward loop's neighbours) are assumed empty (no fluid
query in `FeatureContext`; the carried BZ terrain places no fluids); (3)
`state.hasBlockEntity()` / `removeBlockEntity` is not exposed (the carried
terrain has no block entities; the engine's own `set_block` handles a live
world's block entity); (4) `scheduleTick` on `pile_of_pollen` is not exposed
(no FeatureContext schedule-tick method); (5) `belowState.blocksMotion()` is
read as the full upward sturdy face (`is_face_sturdy(..., Up, Full)`), equal
on every carried full-cube terrain block; (6) `setBlock(..., false)` is
`BlockUpdateFlags::NONE`; (7) the jar's
`Math.abs((int)((noise * 1000) % 0.8D)) * 4 + 2` is a dead expression (the
remainder is below 1, so the clearance is always 2): the port reproduces the
artefact's observable behaviour rather than inventing a height.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 31 frame(s), sha256 700b2c1c180c78d245ad625040ab69fb39577e4f8dbab60e94580089d939370a a324d5351754f39533d596098bae88ce2058763bfac2cd8d37a2f33e5390cda4 11068dd5a30d51689cc5dc9fd22f432e6c223e30c7d14f00fd5e5b964757d083 fbd72a0d5cecc4f340aa402167cc8c0bb41da5429e21d5dfc84924a2d2cccd54 95f28b6d00e44b08fa6824e451b06b1f8409498295e7bb843460ecd091db7924 5cc17329fc5c8afc9901ec631f5c29a4e4a1a1efcea78ad7860eb5f685c7dd07 b05f3782ee36eae5bdb8b8e76f1529576163d29fc812012a8eec10852a5a4084 5adb44f5cd13630e198e55a64dd6b86f345be4f3404a5b790795b23d3eac1619 1eea08ab87838a5b2f11e599d83abc8f92c49667d43db17d8602c95d54df7ce6 1dbbcb586b36ae32b69d013d9be2c29d4ea537a884647ade5b331a1ad7d45ffc f3c909a5e9273b621809ba2bd15225512116f489538cfee21b2e239620567146 634d5806a33e00a4a2499e8e10e638e5ad85a0b1120bb4682ea167708d1878d4 0ad0555f4c64c6881b743182b77e27262061fb17bc57edbc8d0b048f91773a62 776eb79e2d13fda0f1038db91b8420193e6421bbe6e322b1325074601dd8a4c4 36af54e3992657e19b1abb7fba7e130291fe32a21447b2d179212cd53afe0209 0235cb71a96dbd4494bb94868636a24d0e31962afb2730b873be90483f0fc86c cf0f5ac3e38e0b39ece701ca0e0bc89de49f7ac370d830c19924bfc5b7066c24 8463356fe305186883444e4518a6432c73c2ff2bc2838522b7e4069325fd61e1 3280269fdb522336fb6af2c0b39c52b227f41f9cbde01031197f42db99b9acb2 73c5a256c6a2980117247b4b84f7b8fa17e500bcc02a81a92ad580ba4bae98a0 10deb98cf80b35f311efb6545b35930cd54fb7d60afed88f9309707afb0a25d8 ad048775b8ede9293dd32222aa991babe6d9074d588c7ab4f4794da07c81b1a7 2dddcc0e57815a4952842845f8098031cc4a3ef5fb2d2f15d3d9feec9b67e735 d165fffad60b3546891a8d64f34afce967be9a68bbf2692dc1d4c3ca8fe48328 3afff0b9b464d57fb896c35e51d8e9661797180af5c78be9afa5d179c764cfe1 3f3b910bccc40695b5c2deff466b88a11813820884a2af61d969e1e3ba735319 be17bf28e53f8e55f034bf3bbea562c680753ca7c64fc3cf0e24ecf270ee79f0 83dea356a551aeed83f6bcaaf6ab2e1587d8e4e11262aacacad9c08d856a6c93 81f099f9ac75dc2027ef98d2d031122fe1e4d9a10671c36c30e763f4fed8de17 bf2182aba537ffd2c2b51079049b42f95452f2eaf42bd714c0d003704c44ac6d 2c51b85d07b13e90ed60d72b9539ab1750afa9af9dc21f0b15a890fea4d648f5, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53198483378.txt and shots-manifest.txt; the two new 0.1.24 pollen-caves frames show BZ_POLLEN_CAVE/PILE/SHELL/DIFF, the 3-carried pollinated_fields readout and BZ_POLLEN_CAVE_SUMMARY chunk -18,-15 cave yes pile yes shell yes diff yes; the pollen frames show both 3-carried readouts and BZ_POLLEN_SUMMARY; the terrain/surface frames show the caves carve (BZ_CAVE0_AIR, kept floor summary) and the moved surface probes; the wax/waxroads/glister/waxstone frames match their oracles and the updated masks; the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full run=53198483378 runner_label=ubuntu-24.04; push-triggered workflow run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at d25af32; the TDD red 53188998746 and intermediates 53188103457, 53190331299, 53190831596, 53191326683, 53196050991, 53197249770 were all GitHub runs); single backend: no other backend tried

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.24.txt` names the exact digest and hosted proof; PR 4766 (`Update the_bumblezone 0.1.23`) was verified **MERGED** (2027-01-01T18:54:54Z) before publishing, so publish opened **PR 4771** (`Update the_bumblezone 0.1.24`, https://github.com/horizon-rust/horizon-mods/pull/4771, **OPEN**, head `6290898cba351052d5496198ba34e6bcb4b46690`, branch `submit/the_bumblezone-0.1.24`, one commit off `main` adding the 0.1.24 `[[versions]]` record newest-first; the body names the superseded merged PR 4766; `main` entry blob at the gate `947a4764d70855c2070aeb498fe260027cd00b84` carrying 0.1.23; release asset `the_bumblezone-0.1.24` 173,553 B, digest `sha256:604289ccd21c062241bbc3196c4168739a8a13dd3f228be0c92d70c183e0e614` on AdLf0208/the_bumblezone). `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.24` passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.24.txt`):

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.24` (PR 4771, https://github.com/horizon-rust/horizon-mods/pull/4771):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.24 build=5f20c9c8-5da9-4c0e-a4f0-68939de76d0d trigger=push_event outcome=success version_id=3d338984-12be-427d-98e6-9f20a3897f53 sha256=604289ccd21c062241bbc3196c4168739a8a13dd3f228be0c92d70c183e0e614 size=173553
BUILD_UUID=5f20c9c8-5da9-4c0e-a4f0-68939de76d0d
VERSION_ID=3d338984-12be-427d-98e6-9f20a3897f53
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.24 sha256=604289ccd21c062241bbc3196c4168739a8a13dd3f228be0c92d70c183e0e614 size_bytes=173553
EXIT:0

## Next slice

**Family:** the jar's next custom feature type with only vanilla placement
modifiers: `the_bumblezone:web_wall` (configured feature `{}`, placed feature
`the_bumblezone:web_wall` with placement `[minecraft:count 5,
minecraft:height_range (above_bottom 48 .. below_top 16), minecraft:biome]`,
installed in step 5 of nine biomes), writing the data-only
`the_bumblezone:honey_web` block (the jar's `x`/`y`/`z` axis booleans) and
calling the `sticky_honey_residue_feature` sub-feature (so the data-only
`the_bumblezone:sticky_honey_residue` block is needed too); `web_ceiling`
needs `redstone_honey_web` as well and `web_bridge` uses the custom
`fixed_offset` placement modifier, so `web_wall` is the workable next step.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features` (6 of the jar's 23 custom configured types
carried; `web_wall` is the next one whose placed feature uses only vanilla
modifiers and needs only data-only blocks) and the `Gaps / blocked symbols`
bullet `blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed
feature shape proved in 0.1.17/0.1.20-0.1.24, now the first carried placed
feature with non-empty vanilla placement modifiers (`minecraft:count`,
`minecraft:height_range`, `minecraft:biome`), two data-only blocks, an
independent oracle replaying the placement modifiers and the feature's random
draws, zero jar bytes.

**Concrete `ctl` assertion:** find a `pollinated_fields` (or `hive_pillar`)
chunk with `ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"`, force-load
it and before any `/place feature` probe an oracle-derived `honey_web` cell
with `ctl command "execute in the_bumblezone:the_bumblezone if block <x> <y> <z>
the_bumblezone:honey_web run say BZ_WEB_WALL"` (plus an axis-property probe
`the_bumblezone:honey_web[x=true]`), assert `ctl chat "/the_bumblezone features
<biome>"` prints `carried the_bumblezone:web_wall (step 5)`, the unmodded
control refuses the dimension and the block (`Unknown dimension` / `Unknown
block type 'the_bumblezone:honey_web'`), and `SELFTEST=1` (inverted: the cell
is not honey_web) ends `EXIT:1`; a `SHOT_GATE=PASS` frame shows the sentinel.
## Slice 0.1.25 - the seventh custom feature type: web_wall in all nine biomes step 5

**Family:** the jar's seventh custom feature type the port can place today,
`the_bumblezone:web_wall` (configured feature `{}`, placed feature with the
jar's vanilla placement chain `[minecraft:count 5, minecraft:height_range
(above_bottom 48 .. below_top 16), minecraft:biome]`, installed in step 5 of
all nine biomes), writing the data-only `the_bumblezone:honey_web` block (the
jar's `northsouth`/`eastwest`/`updown` axis booleans) and calling the
`sticky_honey_residue_feature` sub-feature, so the data-only
`the_bumblezone:sticky_honey_residue` block (six face booleans) is carried too.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 57 placed
ids resolving to 26 distinct configured types (23 custom `the_bumblezone:*` +
3 vanilla); 7 custom types are now carried and **16 remain uncarried**.

**Artefact re-derivation (the 7.17.3 jar wins):** the jar's
`configured_feature/web_wall.json` is `{"config": {}, "type":
"the_bumblezone:web_wall"}` and its `placed_feature/web_wall.json` is the
`count 5` / `height_range` (`above_bottom` 48, `below_top` 16, `uniform`) /
`biome` chain; all nine biome JSONs list `the_bumblezone:web_wall` first in
step 5. The jar's `HoneyWeb` declares `northsouth`/`eastwest`/`updown`
(not `x`/`y`/`z`; the brief's axis shorthand was a paraphrase, the artefact
wins), `map_color TERRACOTTA_ORANGE` (37), `noOcclusion`, `noCollission`,
`requiresCorrectToolForDrops`, `strength(4.0F)`, `pushReaction DESTROY`, and
three 7..9/16 bar shapes; `StickyHoneyResidue` declares six face booleans
(`up`/`down`/`north`/`south`/`west`/`east`), `strength(6.0f, 0.0f)`,
`noCollission`, `noOcclusion`, `replaceable`, `pushReaction DESTROY`, and six
1/16 face plates. The jar's `WebWall` checks the chunk middle block
`(chunk_x*16+8, origin.y, chunk_z*16+8)` is `minecraft:cave_air`, then walks
the X, Y, Z axis planes in order (facings X: N,S,U,D; Z: E,W,U,D; Y: E,W,N,S)
through air, `pile_of_pollen` and `honey_web` within Chebyshev distance 14; the
first valid plane iterates its cells in Java `HashSet<BlockPos>` order
(`(y + z*31)*31 + x`, spread `h ^ (h >>> 16)`), makes 12
`StickyHoneyResidueFeature` attempts per cell with `nextInt(9) - 4` offsets
(air only, all six faces then kept only where the neighbour has a full face,
horizontal faces leaving the sticky block's chunk cleared, at least one face
left, `setBlock(..., 3)`), and writes `honey_web` with the axis property set
(X northsouth, Y updown, Z eastwest), preserving an existing web's properties,
with `setBlock(..., false)`.

**Pin:** Horizon `0632bb989214233e82dcd837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.25**).

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py --check` -> `OK 9 biomes / 57 feature types / 172
  entries / carvers 0 / block tags 1 (23 values)`; the contract already held
  `web_wall`'s config `{}`, its placement chain and step 5 in all nine biomes.
- `tools/gen_feature_data.py` (`CARRIED` now eight) writes our own
  `worldgen/feature/web_wall.json` (`{"type":
  "the_bumblezone:web_wall"}`) and `worldgen/placed_feature/web_wall.json`
  (the jar's vanilla count/height_range/biome placement chain, our own bytes)
  into both `data/` and the bundled `worldgen_pack`; `tools/gen_biomes.py`
  puts `the_bumblezone:web_wall` into step 5 of all nine biome files in both
  roots; `tools/carry.py` allow-lists `web_wall.json`; `check_provenance.py`
  reports **0** jar-derived asset bytes (151 tree candidates, 744,002 B; the
  rebuilt package 183,399 B, 148 entries).
  `gen_feature_data.py --check` -> `OK src/feature_data.rs, 32 worldgen files
  and 1 block tag file(s) match the contract`; `gen_biomes.py --check` -> `OK 9
  biome files match the generator in both data roots (26966 bytes)`;
  `carry.py --check` green; `check_provenance.py` 0 jar-derived bytes.
- `data/the_bumblezone/horizon/block/honey_web.json` (northsouth/eastwest/
  updown booleans, 8 shape combos of the 7..9/16 bars, empty collision) and
  `sticky_honey_residue.json` (six face booleans, 64 shape combos of the 1/16
  face plates, empty collision) on the `minecraft:honeycomb_block` template:
  hardness 4.0/6.0, explosion_resistance 4.0/0.0, map_color 37, sounds
  `minecraft:stone`, instrument HARP, occludes false, redstone_conductor
  false, requires_tool true/false, replaceable false/true.

**Change (product):**
- `src/runtime.rs` gains the web_wall constants and pure rules:
  `WEB_WALL_MAX_DISTANCE` (14), `WEB_WALL_STICKY_ATTEMPTS` (12),
  `WEB_WALL_STICKY_SPREAD` (9), `WEB_WALL_STICKY_OFFSET` (4),
  `WebWallAxis` (`ALL`, `property`), `WEB_WALL_HONEY_PROPERTIES`,
  `web_wall_facings`, `web_wall_honey_props`, `WebWallFace` (`ALL`,
  `HORIZONTAL`, `offset`, `opposite`, `property`), `java_block_pos_hash`,
  `java_hash_spread` and `java_hash_set_order` (the Java `HashSet<BlockPos>`
  iteration order); `CARRIED_TYPES` names all seven carried types.
- `src/lib.rs` registers `BzWebWall` under `the_bumblezone:web_wall` with the
  empty schema `Vec::new()`: `FeatureType::place` resolves the chunk middle
  block, checks `minecraft:cave_air`, walks each axis plane with
  `set_if_valid_space`, visits the valid plane in `java_hash_set_order`, runs
  the 12 sticky honey residue attempts per cell (full sturdy face checks,
  horizontal chunk-boundary clearing, `state_with` of the six properties,
  `NEIGHBORS | CLIENTS` flags) and writes `honey_web` with the axis property
  preserved from an existing web or from the default (`NONE` flags).
- `tools/web_wall_oracle.py` (new) independently re-derives the pinned chunk
  (-63,6) over the carried terrain contracts: step-0 `pollinated_caves` +
  step-4 `pollinated_surface_thin` + step-5 `web_wall` (`--selftest` ->
  `SELFTEST OK: Java HashSet<BlockPos> order matches the OpenJDK vector, the
  wrapped WorldgenRandom stream matches the jar oracle, chunk (-63, 6)
  feature seed 4690791428644435649 draws [109, 213, 224, 223, 180] and places
  3 honey_web[northsouth=true] cells and 5 sticky_honey_residue cells at y 223
  axis X, with the untouched solid differential cell`; `--check-e2e
  tools/e2e.sh` -> `E2E ORACLE CHECK OK: 3 honey_web[northsouth=true] cells
  and 5 sticky_honey_residue cells at chunk (-63, 6) seed 20261105 (y 223,
  axis X) match the pinned e2e cells`). `tools/layered_surface_oracle.py`'s
  `plan` accepts a pre-simulated state (one `pollinated_caves` simulate per
  chunk); the five other oracles' readout constants gained the web_wall step-5
  entry (step-0/4 feature order unchanged). Version **0.1.25** in
  `horizon-mod.toml` and `Cargo.toml`; `README.md` and `PROVENANCE.md` updated.

**In-game assertion (fail-capable, mirrored `e2e-human.log` of run 53212962477):**
- `E2E ORACLE CHECK OK: 3 honey_web[northsouth=true] cells and 5
  sticky_honey_residue cells at chunk (-63, 6) seed 20261105 (y 223, axis X)
  match the pinned e2e cells`; `OK WEB_WALL_CELL = -1000 223 104
  (honey_web[northsouth=true]); WEB_WALL_LOW_CELL = -1000 221 104
  (honey_web[northsouth=true], was pile_of_pollen[layers=3]);
  WEB_WALL_STICKY_CELL = -1004 226 100 (sticky_honey_residue[up=true]);
  WEB_WALL_DIFF_CELL = -1000 224 104 (untouched solid)`.
- `web wall search reply [-1000,0,104]: ... | biome
  the_bumblezone:pollinated_fields (2)`; `generated floor [-1008,0,96]:
  {"chat":["[Player11585] BZ_WEB_WALL_READY"],"ok":true}`; `web wall honey cell
  [-1000 223 104]: ... BZ_WEB_WALL`; `web wall low honey cell [-1000 221 104]:
  ... BZ_WEB_WALL_LOW`; `web wall axis cell [-1000 223 104]: ...
  BZ_WEB_WALL_AXIS`; `web wall eastwest probe [-1000 223 104]:
  {"chat":[],"ok":true}`; `web wall sticky cell [-1004 226 100]: ...
  BZ_WEB_WALL_STICKY`; `web wall sticky up cell [-1004 226 100]: ...
  BZ_WEB_WALL_STICKY_UP`; `web wall differential cell [-1000 224 104]: ...
  BZ_WEB_WALL_DIFF`.
- `reply: the_bumblezone:pollinated_fields features: 19 entries in steps
  0,3,4,5,6,7,8; carvers 0; 19 placed ids -> 13 types (4 carried); carried
  the_bumblezone:beehive_beeswax_boundaries (step 0); carried
  the_bumblezone:pollinated_caves (step 0); carried
  the_bumblezone:pollinated_surface_thin (step 4); carried
  the_bumblezone:web_wall (step 5)` (also the other eight biomes' readouts name
  web_wall step 5; the pollinated_pillar readout prints 4 carried too).
- control: `Unknown block type 'the_bumblezone:honey_web'` for the honey probe;
  `SELFTEST=1`: `SELFTEST: the web wall cell was honey_web, not air`;
  `SELFTEST: the sticky cell was sticky_honey_residue, not air`; then `FAIL:
  SELFTEST: the inverted claims were false; the package answers real values
  (selftest, must fail)` + `EXIT:1`.
- the exported frame `web-wall-chat.png` shows `[Player29039]
  BZ_WEB_WALL_SUMMARY chunk -63,6 honey yes low yes axis yes sticky yes diff
  yes` and the 4-carried pollinated_fields readout; the other 31 frames agree
  with their parsed assertions (the known chat-HUD lag on
  ship/structure/maze/layouts recorded, not hidden).

**Red first:** run **53209055410** (`unit-test-red-025.log`, sengi,
`test/github-actions-the_bumblezone` at `47a6f2a`): fmt `EXIT:0`; unit
`test result: FAILED. 57 passed; 3 failed` —
`the_carried_types_are_referenced_by_the_biomes` (left 6 types, right 7),
`the_features_readout_prints_the_jar_lists` (hive_pillar readout `1 carried`
without web_wall, expected `2 carried` with it in step 5) and
`the_web_wall_rule_follows_the_jars_rule` (`not yet implemented: web_wall
slice`) — `EXIT:101`; the e2e job was skipped by the `needs: ladder` gate.
Intermediate hosted runs (recorded honestly, not the TDD red or green):
53211534121 (fmt `EXIT:1`, 5 rustfmt hunks), 53212027299 (fmt `EXIT:0`; unit
`60 passed; 0 failed` `EXIT:0`; clippy `EXIT:101` dead_code on
`WEB_WALL_MIN_Y`/`WEB_WALL_MAX_Y`/`WebWallAxis::property`), 53212539556 (fmt
`EXIT:0`; unit 60 passed; clippy `EXIT:101` `explicit_auto_deref` on `*name`).

**Green:** hosted run **53212962477**, branch `test/github-actions-the_bumblezone`
at `1d3baa4e646f64f69ba7031f030a2c514c5599c4` (workflow_dispatch,
`ROUTE_DECISION backend=sengi kind=full run=53212962477
runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit `test result: ok.
60 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**;
package **two builds byte-identical** (`BUILD_CMP=identical`), **183,399 B**,
SHA-256 `1d5a707bfa1bf93d91da27baa82e4361ed965cc4b653671c65e09b382f6d4ecf`;
`package-check.log` reads `the_bumblezone 0.1.25 (native-mod, format
native-1/0632bb989214233e82d837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 183399 bytes, SHA-256 1d5a707b…` `CHECK_EXIT=0`;
`package-fits.log` reads `0632bb9  made for` `FITS_EXIT=0`; `native-build.log`
reads `native-0632bb9-a62246ead9a0 built and selected for its instance.`
`EXIT:0`; mirrored and deployed to `ports/the_bumblezone/the_bumblezone.hmod`
(`SHOT_GATE=PASS frames=33`). E2E `PASS` + `EXIT:0`; inverted `SELFTEST`
`EXIT:1`. `verify-sdk-package.py the_bumblezone` -> **1/1** (package matches
the tree; runtime byte-identical `5f4b9071a89e`; 60 tests; 0 clippy warnings).

**Coverage rows updated:** `biome carvers / configured features` and
`configured / placed features` (0.1.25: `web_wall` in step 5 of all nine
biomes with the vanilla placement chain, proved in a force-loaded
`pollinated_fields` chunk (-63,6); step-5 index 0, step-0/4 orders unchanged);
the new `the_bumblezone:honey_web` / `the_bumblezone:sticky_honey_residue`
block row; the `Gaps / blocked symbols` bullet records 7 carried of 23 custom
configured types and 16 remaining uncarried. `web_wall_oracle.py --selftest`
and `--check-e2e`, the other six oracles' `--selftest` and `--check-e2e`,
`carry.py --check`, `feature_contract.py --check`, `gen_feature_data.py
--check`, `gen_biomes.py --check` and `check_provenance.py` are all green.

**Upstream defects:** none new in this slice. Recorded deviations: (1)
`FeatureContext` exposes no schedule-tick method, so the jar's
`scheduleTick(pos, sticky_honey_residue, 0)` is not called (the data-only block
has no tick behaviour); (2) the jar's `AIR_LIKE` tag check in
`StickyHoneyResidueFeature` is not needed because `windy_air`/`heavy_air` are
not carried; (3) `isFaceFullFast` (collision-shape face) is read as
`is_face_sturdy(..., Full)` — equal on every carried full-cube terrain block
and false for the empty-collision piles, webs and residues; (4) `pushReaction
DESTROY` is not expressible (Horizon's data-only `push_reaction` enum has no
Destroy variant, the template reaction is inherited); (5) the data-only blocks
carry no `entityInside` slow effects, `getAnalogOutputSignal`, or washing
interaction; (6) `WebWall` writes with `setBlock(..., false)` mapped to
`BlockUpdateFlags::NONE` and the sticky residue with flags 3 mapped to
`NEIGHBORS | CLIENTS`; (7) the sticky block's `updateShape`/`tick` behaviours
are not carried, so the written state is the one computed at placement.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 33 frame(s), sha256 a405f8a4c055603ba78c8a3686fc6deeab9f4ccb22abeb8327b6fb9d3cced2fc 0d1ce28b1dbbb050ffd65073a31f7d75da846f280c5f5b0f17fc972aa0463faf 7a58b6ab49ba2ef92b9228f58d7c0a588c56d3b7d49fc3eecfc62664617c6d50 16bbf1f898e1a86eeecbf76fc8cb3200b83e0c677318cd7b9f126f49a3681927 805d9701440743f1219fcb87ad70f5b25825110dc1892cd42a22d018d737802a 44969e861ed881dccd54a89f7591ef3d8f83a22328fab2a0f10908855bef64d1 7501d979784445fe4ae8dcca9190a8e0cd69b016809b69870840aa4be77a8475 2a3cc677fa3f4d1a24168f1b3b9665fdc393e0c2e071882c9a187d78aff0901e a413c2b3d0f80505097246fa5a789648a624f3115d774f83979c534fe2048ff2 c46559a4454e83508a0f5284a59c29a256d7fba0deabc458a2c98eae39f1f213 bfa96149eb44cf311dd4a31aaa11bf8d1715174e496111fdf39f1f156956b615 22613e693bef090ea16cbda710381d68c916c9e32568a076f5901e316f96b798 7345dcc53bb1e578e031e47c9ee3cd42ef182d9b2a9f1e1b257b68416649126d e0133bf88fab8990fbd10abd375116e838be54458740b60604f4cbd1058efb91 134fcb56fd79ba3cbc5949968ff32dfd37e3a8a69cd15370ce270e1c8718d5b9 4b35206d54f5e5a829f4168b48e69b39d54def0dc9048d55064085b979311185 5cc16e350339055fa40f0b95cd0011bd2f73fa5dd195ed0c00b9564795937d17 a2b85b8ae48e5112dd517a5a30f1f8394e453dd95e5f639f833f96c2bac2aa1f 733728b3d10de4273136b17e5eeadff713a045bec0cc9d8bceab1e8c3bb6e1c4 c8383919d550ade8e45e18632c420d3c1ddea0f011fb9abe57af88905d429cb8 fd2d49c3b6a3afbe27f1c3b3dc15805c5c10b359afeec000c682ece258d3f6f5 6af9edcfbb6cb0587e4b91ac0da50d7732ea05ac03e99d13f512d3cd7a43bba3 b5df0ceb98b3ce57fe49fd11f913612086e0a299648aca9ba6626389ebdc9407 da0e2e85a69e6267b0257e9bdabcdd303e4aba183b9f1c0ea00918900eab18f5 3133b0cd29c463a05807cde79b384177278711ec8ae2c0140e45ef59efe98086 cbcfedc95eccfc0c046d40cdb4e50bda7014b974b97faef4bc577515afbf60f9 68a6354b0bbeb00942fe2918956b804246285dd77e9ce0cf498a60cdda259d96 82ccbcf6c4c4f636c11021416aedd05a7824b58e46f0b2d472400000ec8dc96b e306912d8615288e27667d3d5729fcfd140c95fa8b468d70755171fe8fbe7b93 384f1d99121ec6c92ad51b76a0ac9010f0eb14f370b08eb7afff1c0f4ae63055 cee632c25a107d809f8b7401fd2fc42b3cc2217f65dba220fd56f2e14a435f4c fe9613433361f03991d3f36ed7c22f32684ed27ab4d4cb53dd61729a963ba35d db9ff22a2a9b6405fba8f24be0507b2fcf3f89054a59382b48c3305891c80a2a, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53212962477.txt and shots-manifest.txt; the two new 0.1.25 web-wall frames show BZ_WEB_WALL_AXIS/STICKY/STICKY_UP/DIFF, the 4-carried pollinated_fields readout and BZ_WEB_WALL_SUMMARY chunk -63,6 honey yes low yes axis yes sticky yes diff yes; the pollen frames show both 4-carried readouts and BZ_POLLEN_SUMMARY/BZ_POLLEN_CAVE_SUMMARY; the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53212962477 runner_label=sengi-basic-4-ubuntu-2404; workflow_dispatch run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at 1d3baa4; the TDD red 53209055410 and intermediates 53211534121, 53212027299, 53212539556 were all sengi runs on the same branch); single backend: no other backend tried

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.25.txt` names the exact digest and hosted proof; PR 4771 (`Update the_bumblezone 0.1.24`) was verified **MERGED** (2027-01-01T21:55:36Z) before publishing, so publish opened **PR 4776** (`Update the_bumblezone 0.1.25`, https://github.com/horizon-rust/horizon-mods/pull/4776, **OPEN**, head `11f37499ac5f98dbdafc4c0e96c0b76494a66ea8`, branch `submit/the_bumblezone-0.1.25`, one commit off `main` adding the 0.1.25 `[[versions]]` record newest-first; the body names the superseded merged PR 4771; `main` entry blob at the gate `a7beb264ae16b48422e951975af2be88c8b05e4d` carrying 0.1.24; release asset `the_bumblezone-0.1.25` 183,399 B, digest `sha256:1d5a707bfa1bf93d91da27baa82e4361ed965cc4b653671c65e09b382f6d4ecf` on AdLf0208/the_bumblezone). `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.25` passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.25.txt`):

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.25` (PR 4776, https://github.com/horizon-rust/horizon-mods/pull/4776):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.25 build=e3427335-311a-4fe1-9c5c-42adf0fece43 trigger=push_event outcome=success version_id=f3a741cf-ff2d-4ceb-96c6-d1c60ee4dc0f sha256=1d5a707bfa1bf93d91da27baa82e4361ed965cc4b653671c65e09b382f6d4ecf size=183399
BUILD_UUID=e3427335-311a-4fe1-9c5c-42adf0fece43
VERSION_ID=f3a741cf-ff2d-4ceb-96c6-d1c60ee4dc0f
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.25 sha256=1d5a707bfa1bf93d91da27baa82e4361ed965cc4b653671c65e09b382f6d4ecf size_bytes=183399
EXIT:0

## Next slice

**Family:** the jar's next custom feature type now that `sticky_honey_residue`
is registered: `the_bumblezone:sticky_honey_residue_feature` (configured
feature `{}`, placed in step 6 of eight biomes as
`sticky_honey_residue_feature` / `sticky_honey_residue_common` /
`sticky_honey_residue_common_ceiling` / `sticky_honey_residue_common_floor`
with the jar's custom `the_bumblezone:random_3d_cluster_placement` repeating
placement modifier and `minecraft:biome`; `structure_spawned/
sticky_honey_residue` adds `minecraft:random_offset`), carrying the first
custom `PlacementModifierType` through `register_placement_modifier_type`
(the `RepeatingPlacement` count provider and 24-attempt cave_air/sugar-water
centre scan, then 180 offsets per cluster) and the sticky residue placer
already in `BzWebWall` (refactored into a shared helper).

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features` (7 of the jar's 23 custom configured types
carried; `sticky_honey_residue_feature`'s block is now carried and only its
custom placement modifier is missing) and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed
feature shape proved in 0.1.17/0.1.20-0.1.25, now the first carried custom
placement modifier type plus the carried sticky residue block, with an
independent oracle replaying the repeating placement draws, zero jar bytes.

**Concrete `ctl` assertion:** find a `pollinated_fields` (or `hive_pillar`)
chunk with `ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"`,
force-load it and before any `/place feature` probe an oracle-derived
`sticky_honey_residue` cell with `ctl command "execute in
the_bumblezone:the_bumblezone if block <x> <y> <z>
the_bumblezone:sticky_honey_residue[up=true] run say
BZ_STICKY_RESIDUE"` (a face-property probe plus a differential cell that is
not sticky), assert `ctl chat "/the_bumblezone features <biome>"` prints
`carried the_bumblezone:sticky_honey_residue_feature (step 6)`, the unmodded
control refuses the dimension and the block (`Unknown dimension` / `Unknown
block type 'the_bumblezone:sticky_honey_residue'`), and `SELFTEST=1`
(inverted: the cell is not sticky_honey_residue) ends `EXIT:1`; a
`SHOT_GATE=PASS` frame shows the sentinel.

## Slice 0.1.26 - the eighth custom feature type: sticky_honey_residue_feature and the first custom placement modifier

**Family:** the jar's eighth custom feature type the port can place today,
`the_bumblezone:sticky_honey_residue_feature` (configured feature `{}`, placed
in step 6 of eight biomes as `sticky_honey_residue_feature` with
`minecraft:rarity_filter` chance 3 / the port's
`the_bumblezone:random_3d_cluster_placement` count 1 allow_underwater false /
`minecraft:biome`, `sticky_honey_residue_common` with `minecraft:count` 50 in
crystal_canyon, `sticky_honey_residue_common_ceiling` / `_floor` with count 6
and uniform `height_range` 205..240 / 40..60 in howling_constructs, and the
authored but biome-unreferenced `structure_spawned/sticky_honey_residue` with
count 80 / `minecraft:random_offset`), carrying the first custom
`PlacementModifierType` through `register_placement_modifier_type` and reusing
the sticky residue placer shared with `web_wall`.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 23 custom
configured types; 8 are now carried and **15 remain uncarried**.

**Artefact re-derivation (the 7.17.3 jar wins):** the jar's
`configured_feature/sticky_honey_residue_feature.json` is `{"config": {},
"type": "the_bumblezone:sticky_honey_residue_feature"}`; its placed features
are `sticky_honey_residue_feature` (`rarity_filter` 3 /
`random_3d_cluster_placement` `{count: 1, allow_underwater: false}` / `biome`),
`sticky_honey_residue_common` (`count` 50 / the same cluster config / `biome`),
`sticky_honey_residue_common_ceiling` (`count` 6 / cluster with uniform
`height_range` 205..240 / `biome`), `sticky_honey_residue_common_floor`
(`count` 6 / cluster with uniform `height_range` 40..60 / `biome`) and
`structure_spawned/sticky_honey_residue` (`count` 80 / `random_offset` ±7/±3);
all name the one configured feature. Step 6 lists the feature in
bumbling_beepartments, crystal_canyon, hive_pillar, hive_wall,
howling_constructs, pollinated_fields, pollinated_pillar and sugar_water_floor
(floral_meadow's step 6 has only `floral_surface`). The jar's
`Random3DClusterPlacement.class` (bytecode constant pool and methods, matching
its source) is the real rule: 8 centre attempts (not 24), `nextInt(4) + 8` on
x/z, `nextInt(253) + 1` for y when `height_range` is absent (or the uniform
provider), `allow_underwater` false requiring air; the loop is
`chunkNum = 0; chunkNum <= count`, so `count + 1` clusters; then `x, z, y` in
`0..=8` with `|x|+|y|+|z| <= 12` and `nextFloat() <= (8 - dist / 1.5f) / 8`
(f32, the draw short-circuited outside the Manhattan gate) emits
`(chunk_min_x + x + 8, centre_y + y + 8, chunk_min_z + z + 8)`; the brief's
"24-attempt cave_air/sugar-water centre scan, then 180 offsets per cluster"
was a paraphrase and the artefact wins. `StickyHoneyResidueFeature.place`
writes `sticky_honey_residue` on air with all six faces set, keeps faces whose
neighbour has a full sturdy face, clears horizontal faces leaving the sticky
block's chunk, needs at least one face, and writes with flags 3 (the shared
helper already proved in 0.1.25).

**Pin:** Horizon `0632bb989214233e82d837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.26**).

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py` now also records the placed-to-configured id map
  (`configured`), so the shared `the_bumblezone:sticky_honey_residue_feature`
  is authored once and the four `sticky_honey_residue_common*` placed files
  point at it; `--check` -> `OK 9 biomes / 57 feature types / 172 entries /
  carvers 0 / block tags 1 (23 values)`.
- `tools/gen_feature_data.py` (`CARRIED` now thirteen placed ids) writes our
  own `worldgen/feature/sticky_honey_residue_feature.json` (`{"type":
  "the_bumblezone:sticky_honey_residue_feature"}`) and the five authored
  `worldgen/placed_feature/...` files (the four biome placed features plus
  `structure_spawned/sticky_honey_residue.json`) into both `data/` and the
  bundled `worldgen_pack`; `tools/gen_biomes.py` puts the placed ids into
  step 6 of the eight biomes (howling_constructs also `_common_ceiling` and
  `_common_floor`, crystal_canyon also `_common`); `tools/carry.py` allow-lists
  `sticky_honey_residue_feature.json`; `check_provenance.py` reports **0**
  jar-derived asset bytes (163 tree candidates, 772,862 B; package 193,873 B,
  160 entries). `gen_feature_data.py --check` -> `OK src/feature_data.rs, 44
  worldgen files and 1 block tag file(s) match the contract`; `gen_biomes.py
  --check` -> `OK 9 biome files match the generator in both data roots (27592
  bytes)`; `carry.py --check` green.

**Change (product):**
- `src/runtime.rs` gains `RANDOM_3D_CLUSTER_CENTRE_ATTEMPTS` (8),
  `RANDOM_3D_CLUSTER_CENTRE_SPREAD` (4), `RANDOM_3D_CLUSTER_CENTRE_OFFSET` (8),
  `RANDOM_3D_CLUSTER_DEFAULT_Y_BOUND` (253),
  `RANDOM_3D_CLUSTER_DEFAULT_Y_OFFSET` (1),
  `RANDOM_3D_CLUSTER_MAX_RADIUS` (8), `RANDOM_3D_CLUSTER_MANHATTAN_LIMIT` (12),
  `RANDOM_3D_CLUSTER_DISTANCE_DIVISOR` (1.5), `RANDOM_3D_CLUSTER_OFFSET` (8),
  `RANDOM_3D_CLUSTER_COUNT_MAX` (100000),
  `RANDOM_3D_CLUSTER_HEIGHT_RANGE_MAX` (256) and
  `random_3d_cluster_chance(manhattan) -> Option<f32>` (f32
  `(8 - dist / 1.5) / 8`, `None` past 12); `CARRIED_TYPES` names all eight
  carried types.
- `src/lib.rs` moves the sticky residue placer out of `BzWebWall` into the
  shared `web_wall_face_full` / `place_sticky_honey_residue(context, pos,
  sticky_block)` helpers, adds `BzStickyHoneyResidueFeature` (configured
  feature `{}`), adds `BzRandom3DClusterPlacement` implementing the SDK's
  `PlacementModifierType` with `random_3d_cluster_schema()` (count Int
  0..100000, `height_range` Object with the absent sentinel default
  `minecraft:absent`, `allow_underwater` Bool) and registers both in
  `register()` via `register_placement_modifier_type` and
  `register_feature_type`. `tools/sticky_residue_oracle.py` (new) independently
  re-derives the pinned chunk (-63,6) over the carried contract and
  `web_wall_oracle.simulate` state (`--selftest` -> `SELFTEST OK: the f32
  offset chances match the JVM values; ... chunk (-63, 6) feature seed
  4690791428644435649 rarity roll 0.07965970039367676 clusters at y [190, 54]
  emit 223 positions and place 24 sticky_honey_residue cells (pinned (-1000,
  202, 105) sticky:up=true,north=false,east=false,south=true,west=true,
  down=false), with the emitted air differential cell (-999, 202, 105)`;
  `--check-e2e tools/e2e.sh` -> `E2E ORACLE CHECK OK: 24 sticky_honey_residue
  cells at chunk (-63, 6) seed 20261105 (step 6, clusters y [190, 54]) match
  the pinned e2e cells`); the six other oracles' readout constants gained the
  sticky step-6 entries (step-0/4/5 orders unchanged). Version **0.1.26** in
  `horizon-mod.toml` and `Cargo.toml`; `README.md` and `PROVENANCE.md`
  updated.

**Red first:** run **53218964509** (`unit-test-red-026.log`, sengi,
`test/github-actions-the_bumblezone` at `84017a8`): fmt `EXIT:0`; unit
`test result: FAILED. 58 passed; 3 failed` —
`the_carried_types_are_referenced_by_the_biomes` (left 7 types, right 8),
`the_features_readout_prints_the_jar_lists` (hive_pillar readout `2 carried`
without sticky_honey_residue_feature, expected `3 carried` with it in step 6)
and `the_sticky_honey_residue_feature_rule_follows_the_jars_rule` (`not yet
implemented: sticky_honey_residue_feature slice`) — `EXIT:101`; the e2e job
was skipped by the `needs: ladder` gate. **Intermediate hosted run (recorded
honestly, not the TDD red or green):** 53220577402 (fmt `EXIT:1`, one
rustfmt hunk on `object_text`'s signature; e2e skipped).

**Green:** hosted run **53221354977**, branch
`test/github-actions-the_bumblezone` at
`f404942ac390b9ab8aa6ac25c410d42e09623384` (workflow_dispatch,
`ROUTE_DECISION backend=sengi kind=full run=53221354977
runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit `test result: ok.
61 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**;
package **two builds byte-identical** (`BUILD_CMP=identical`), **193,873 B**,
SHA-256 `e382340e12a4e35516d056be91910f67968ccf23ffdf8387d2f93748f8622592`;
`package-check.log` reads `the_bumblezone 0.1.26 (native-mod, format
native-1/0632bb989214233e82d837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 193873 bytes, SHA-256 e382340e12a4e35516d056be91910f67968ccf23ffdf8387d2f93748f8622592,
unsigned` `CHECK_EXIT=0`; `package-fits.log` reads `0632bb9  made for`
`FITS_EXIT=0`; `native-build.log` reads `native-0632bb9-d9c2751987a6 built and
selected for its instance.` `EXIT:0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=35`). E2E
`PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.
`verify-sdk-package.py the_bumblezone` -> **1/1** (package matches the tree;
runtime byte-identical `e74d631e107b`; 61 tests; 0 clippy warnings).

**In-game lines (mirrored `e2e-human.log` of run 53221354977):**
- `OK STICKY_RESIDUE_CELL = -1000 202 105 (sticky_honey_residue[up=true,south=true,west=true]); STICKY_RESIDUE_DIFF_CELL = -999 202 105 (air, emitted but no full face)`; `E2E ORACLE CHECK OK: 24 sticky_honey_residue cells at chunk (-63, 6) seed 20261105 (step 6, clusters y [190, 54]) match the pinned e2e cells`.
- `sticky residue search reply [-1000,0,104]: ... | biome the_bumblezone:pollinated_fields (2)`; `sticky residue cell [-1000 202 105]: {"chat":["[Player31674] BZ_STICKY_RESIDUE"],"ok":true}`; `sticky residue face cell [-1000 202 105]: {"chat":["[Player31674] BZ_STICKY_RESIDUE_FACE"],"ok":true}`; `sticky residue face negative probe [-1000 202 105]: {"chat":[],"ok":true}`; `sticky residue differential cell [-999 202 105]: {"chat":[],"ok":true}`; `sticky residue differential air cell [-999 202 105]: {"chat":["[Player31674] BZ_STICKY_RESIDUE_DIFF_AIR"],"ok":true}`.
- `reply: the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; carvers 0; 19 placed ids -> 13 types (5 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_caves (step 0); carried the_bumblezone:pollinated_surface_thin (step 4); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:sticky_honey_residue_feature (step 6)` (the bumbling readout prints 4 carried, howling 6 carried with the three sticky entries, pollinated_pillar 5 carried, hive_pillar 3 carried).
- control: `control sticky residue probe: {"chat":["Unknown block type 'the_bumblezone:sticky_honey_residue'", ...], "ok":true}`; `SELFTEST=1`: `SELFTEST: the sticky residue cell was sticky_honey_residue, not air`; `SELFTEST: the differential cell stayed air, not sticky_honey_residue`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.
- the exported frames `sticky-residue-baseline.png` / `sticky-residue-chat.png` show `BZ_STICKY_RESIDUE`, `BZ_STICKY_RESIDUE_FACE`, `BZ_STICKY_RESIDUE_DIFF_AIR`, the 5-carried pollinated_fields readout and `BZ_STICKY_RESIDUE_SUMMARY chunk -63,6 cell yes face yes diff-air yes`; the other 33 frames agree with their parsed assertions (the known chat-HUD lag on ship/structure/maze/layouts recorded, not hidden).

**Coverage / gaps / upstream defects:** coverage rows `biome carvers /
configured features` and `configured / placed features` updated for 0.1.26,
and a new `the_bumblezone:random_3d_cluster_placement` placement-modifier row;
`Gaps / blocked symbols` records 8 carried of 23 custom configured types and
15 remaining uncarried. No new upstream defect; recorded deviations: (1) the
modifier schema accepts the carried constant-integer `count` and uniform
`height_range` object shapes (the jar's `IntProvider` codec allows more
provider kinds); (2) `allow_underwater` is validated but only the air-only
branch is implemented because `PlacementModifierContext` has no fluid query
(every carried config sets it false); (3) the absent `height_range` is
represented in the schema by the default sentinel object
`{"type": "minecraft:absent", "min_inclusive": 0, "max_inclusive": 0}` (the
jar's `Optional.empty()`, drawing `nextInt(253) + 1`); (4)
`structure_spawned/sticky_honey_residue` is authored but no carried biome or
regenerated structure references it; (5) the sticky residue block's
`AIR_LIKE` tag check and data-only block behaviours are the 0.1.25
deviations unchanged. `check_provenance.py`: 0 jar-derived asset bytes.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 35 frame(s), sha256 228e14138f6cd1ecfafc95e0e34abbd8910f9d6c52686e6416bfd5e19126de54 c7694175935633012ca1ce37ef4f289418be6eb8564dd7be0c2ad6205c3966c8 71fb040e6ef231159e0601e0a3f2d4ef5e1cdacd100ab816a00905f62d8ed0c5 58c442dd452ad5e0ae5cb1cf93df2e181438bd4776b4606208e48b2220eb47d7 631a263806e26330df053f76a264be2d07a50c9ceb2d0d09df797aec53b4634b 299eb962879fe10237d0849202fbac4479cb26b605a5f6dcfc7c83b3b129dfc1 cfa7109ccf9837cd7c5ffc4273f1ea293c8fcd640706d4a2b93aa6f4354f2815 285615ae3c9c2225e6fb98b728ee1f8d13fa36d57a98bacdd9b80105ce64b650 d1ecb1158de946d4c00762e65ff41a64de2f0d15477d16042d13ce6e85af502e ccf638765184e17e7b2a9aae54f1a32f50e1f7e60cb5eb022e448a6c044c8398 ee681494781d32127b1ac22b0dfb13fbe7af6baa52b72073b4d1bf988e648d53 d393f627d8c64510fabf0c36b6f2dc056ee2b18bf6547aa21ed7f186635fe130 0b819edb02e1cfd48491cc18df607acb511efa3e4c9c55f6d5464cac48cc60e7 a83cb16e7c6034098b7c1272e262d2e0a30992e1672b243d96c558c8e0374add f3907f09b93f4abc2c6470403172f36a4d129197fe167f713b700d37cd43e331 58baad4353f68b165b862001fae484989d0f168289676c6b35a2fb182fb92d5a 17a85635e263c9d1421da1b063db1afdcfdcbf23cd8a9a2786e270c7f3a3b378 bd277992de6d798845a61655b4fab2463a354795a49f7f94e2a4d39a16db169b 473e37a42d6eeecdf507b9b5b38bc4d25e949d40b86d8a3eec64ba99a8850ead cc0e0fa4c9b81f78f68dd855e19b903deb853ad1413f54fe5f1721327d0a7acd 6036ce8b0770bf256149f79f68cee56f0f9e43848ee9df9997f6c672419f5a5a 888527393b3a261f0ee5af785dcd8f9c53d411ec7186db39a29337df7032c049 ce0c8f24595603a27610a7083518b1f27b932e5a8527944968e34332c41cee20 62b485266e28c1bf957abf050daa659207d1e4f864417e7f5a66779988e3d895 cc27ebeec47523858637d03d849af4457bb438d87ebf2942deeacb37de98d075 68604a67bad23ef3cd822a75e1016db100d43da4f35795932e5f0637200a77e6 4d76c3a9a63bc9d3310965a829295c4438c89d701d941c40d9b79732ffe7e2df 7306d6953586d1f30c2918b19fbebafc1b24bf6427378e994434cf65e9334d8f bd495a287016e0b44b1db3782ee69b8987993ece82a7fc8bada85f3f19814d8b ef45d08122d6f92e9a12b36e9fa9b203dcdba0a4d5e2f7570690e8178af2760a b53a141ca5674568b8a0e347aa31d54961e1bce64a2425acc89103bb70465930 3e7456e9bd4d967dc392154b470273b82da2babfc163bc088527bc743764d4d0 bcdad5312e8015436867c6078249fa79dd01d1666749baca0e0f6ef159fdc694 a9db848124b9a7eb335c798e068e6e6ceec89db25c233d460ac3927eac6fc73c 64ed8450e51ebfa561605e40f0ef341b89647f263ff193b4cf47595adc72f94a, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53221354977.txt and shots-53221354977/shots-manifest.txt; the two new 0.1.26 sticky-residue frames show BZ_STICKY_RESIDUE/FACE/DIFF_AIR, the 5-carried pollinated_fields readout and BZ_STICKY_RESIDUE_SUMMARY chunk -63,6 cell yes face yes diff-air yes; the pollen/glister/waxstone frames show the updated 5/4/6-carried readouts; the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53221354977 runner_label=sengi-basic-4-ubuntu-2404; workflow_dispatch run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at f404942a; the TDD red 53218964509 and intermediate 53220577402 were sengi runs on the same branch); single backend: no other backend tried

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.26.txt` names the exact digest and hosted proof; PR 4776 (`Update the_bumblezone 0.1.25`) was verified **OPEN** (not merged; head `11f37499ac5f98dbdafc4c0e96c0b76494a66ea8`, branch `submit/the_bumblezone-0.1.25`) before publishing, so publish appended 0.1.26 newest-first to that retained PR's branch and retitled it **PR 4776** (`Update the_bumblezone 0.1.26`, https://github.com/horizon-rust/horizon-mods/pull/4776, **OPEN**, head `9110c1de99d941e365995bf31d6df524a15b3c4c`; the body was rewritten to name the 0.1.26 record and the superseded merged PR 4771; `main` entry blob at the gate `a7beb264ae16b48422e951975af2be88c8b05e4d` carrying 0.1.24; release asset `the_bumblezone-0.1.26` 193,873 B, digest `sha256:e382340e12a4e35516d056be91910f67968ccf23ffdf8387d2f93748f8622592` on AdLf0208/the_bumblezone). `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.26` passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.26.txt`):

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.26` (PR 4776, https://github.com/horizon-rust/horizon-mods/pull/4776):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.26 build=db6b2bd1-1a60-4b3e-9e75-28704b2122ba trigger=push_event outcome=success version_id=94f203c9-5cf9-465d-b7db-49b002556f62 sha256=e382340e12a4e35516d056be91910f67968ccf23ffdf8387d2f93748f8622592 size=193873
BUILD_UUID=db6b2bd1-1a60-4b3e-9e75-28704b2122ba
VERSION_ID=94f203c9-5cf9-465d-b7db-49b002556f62
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.26 sha256=e382340e12a4e35516d056be91910f67968ccf23ffdf8387d2f93748f8622592 size_bytes=193873
EXIT:0

## Next slice

**Family:** the jar's next custom feature type now that the custom placement-modifier surface is carried: `the_bumblezone:web_ceiling` (configured feature `{}`, placed in bumbling_beepartments step 5 as `the_bumblezone:web_ceiling_middle` with the vanilla chain `minecraft:count 90` / `minecraft:in_square` / `minecraft:height_range` (absolute 100..136) / `minecraft:environment_scan` (up, max_steps 32, allowed `minecraft:air`, target `the_bumblezone:glistering_honey_crystal` or `the_bumblezone:filled_porous_honeycomb_block` offset [0,1,0])), writing the uncarried data-only `the_bumblezone:redstone_honey_web` block and the carried `the_bumblezone:honey_web` in a 5..8-block downward strip of the random X or Z axis (`nextBoolean`, `nextInt(4)`), the first half `redstone_honey_web` and the rest `honey_web`.

**Gap line:** the coverage rows `biome carvers / configured features` and `configured / placed features` (8 of the jar's 23 custom configured types carried; `web_ceiling`'s placed chain uses only vanilla modifiers already supported at this pin, and only its `redstone_honey_web` block and feature body are missing) and the `Gaps / blocked symbols` bullet `blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed feature shape proved in 0.1.17/0.1.20-0.1.26, now a data-only block with the jar's state properties plus a vanilla `environment_scan` placement chain and a small random-axis placer with an independent oracle, zero jar bytes.

**Concrete `ctl` assertion:** find a `bumbling_beepartments` chunk with `ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"`, force-load it and before any `/place feature` probe an oracle-derived `redstone_honey_web` cell with `ctl command "execute in the_bumblezone:the_bumblezone if block <x> <y> <z> the_bumblezone:redstone_honey_web[<axis>=true] run say BZ_WEB_CEILING"` (plus a `honey_web` tail cell and a differential cell that stays untouched), assert `ctl chat "/the_bumblezone features the_bumblezone:bumbling_beepartments"` prints `carried the_bumblezone:web_ceiling (step 5)`, the unmodded control refuses the dimension and the block (`Unknown dimension` / `Unknown block type 'the_bumblezone:redstone_honey_web'`), and `SELFTEST=1` (inverted: the cell is not redstone_honey_web) ends `EXIT:1`; a `SHOT_GATE=PASS` frame shows the sentinel.

## Slice 0.1.27 - the ninth custom feature type: web_ceiling and the redstone_honey_web block

**Family:** the jar's ninth custom feature type the port can place today,
`the_bumblezone:web_ceiling` (configured feature `{}`, placed in
`bumbling_beepartments` step 5 after `web_wall` as
`the_bumblezone:web_ceiling_middle` with the vanilla chain `minecraft:count`
90 / `minecraft:in_square` / `minecraft:height_range` (uniform absolute
100..136) / `minecraft:environment_scan` (up, max_steps 32, allowed
`minecraft:air` at offset `[0,0,0]`, target
`the_bumblezone:glistering_honey_crystal` or
`the_bumblezone:filled_porous_honeycomb_block` at offset `[0,1,0]`)), and it
registers the data-only `the_bumblezone:redstone_honey_web` block.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 23 custom
configured types; 9 are now carried and **14 remain uncarried**.

**Artefact re-derivation (the 7.17.3 jar wins):** the jar's
`configured_feature/web_ceiling.json` is `{"config": {},
"type": "the_bumblezone:web_ceiling"}`; its only placed feature is
`web_ceiling_middle` (`feature` `the_bumblezone:web_ceiling`, chain count 90 /
in_square / height_range uniform absolute 100..136 / environment_scan up
max_steps 32 target `glistering_honey_crystal` or
`filled_porous_honeycomb_block` offset `[0,1,0]` allowed `minecraft:air` at
offset `[0,0,0]`), named only by `bumbling_beepartments` step 5. The jar's
`WebCeiling.class` (bytecode and matching source) starts at `origin.up()`:
when the block above is non-air and the moved-down origin is exactly
`Blocks.AIR`, it draws `nextBoolean() ? Axis.X : Axis.Z` and
`5 + nextInt(4)`, then writes downward from the origin while cells are air:
`redstone_honey_web` while `i <= chosenLength / 2`, `honey_web` after, each
with `HoneyWeb.AXIS_TO_PROP[axis] = true` and no block updates
(`setBlockState(pos, state, false)`). `RedstoneHoneyWeb.class` extends
`HoneyWeb`: `Properties.of().mapColor(TERRACOTTA_RED).lightLevel(state ->
(power + 9) / 10).noCollission().requiresCorrectToolForDrops().strength(4.0F)
.pushReaction(DESTROY)` — it does NOT call `noOcclusion` (unlike
`HoneyWeb`), and neither class calls `forceSolidOn` in the 7.17.3 jar (the
source clone is newer); state properties are `northsouth`/`eastwest`/`updown`
booleans plus `power` 0..15 default 0, with the inherited `HoneyWeb` bar
shapes (7..9/16 planes) and empty collision.

**Pin:** Horizon `0632bb989214233e82d837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.27**).

**Carry / contract (values only, zero jar bytes):**
- `tools/gen_feature_data.py` (`CARRIED` now fourteen placed ids) writes our
  own `worldgen/feature/web_ceiling.json` (`{"type":
  "the_bumblezone:web_ceiling"}`) and `worldgen/placed_feature/
  web_ceiling_middle.json` (the jar's chain) into both data roots;
  `tools/gen_biomes.py` puts `the_bumblezone:web_ceiling_middle` into
  bumbling_beepartments step 5 after `web_wall` (step-5 order `web_wall` 0,
  `web_ceiling_middle` 1; step-0/4/6 orders unchanged); `tools/carry.py`
  allow-lists `web_ceiling.json`; `check_provenance.py` reports **0**
  jar-derived asset bytes (168 tree candidates, 787,423 B; package 198,639 B,
  165 entries). `gen_feature_data.py --check` -> `OK src/feature_data.rs, 48
  worldgen files and 1 block tag file(s) match the contract`;
  `gen_biomes.py --check` -> `OK 9 biome files match the generator in both
  data roots (27635 bytes)`; `feature_contract.py --check` -> `OK 9 biomes /
  57 feature types / 172 entries / carvers 0 / block tags 1 (23 values)`;
  `carry.py --check` green.

**Change (product):**
- `src/runtime.rs` gains `WEB_CEILING_LENGTH_BASE` (5),
  `WEB_CEILING_LENGTH_SPREAD` (4), `WebCeilingBlock { RedstoneHoneyWeb,
  HoneyWeb }`, `web_ceiling_axis(flag) -> WebWallAxis` (true -> X northsouth,
  false -> Z eastwest), `web_ceiling_length(draw) -> 5 + draw`,
  `web_ceiling_block(index, length) -> HoneyWeb if index > length / 2 else
  RedstoneHoneyWeb`; `CARRIED_TYPES` names all nine carried types.
- `data/the_bumblezone/horizon/block/redstone_honey_web.json` (new): on the
  `minecraft:honeycomb_block` template, hardness 4.0,
  explosion_resistance 4.0, map_color 50 (TERRACOTTA_RED), sounds
  `minecraft:stone`, instrument HARP, `redstone_conductor: false`,
  `requires_tool: true`, `occludes` inherited (true, as the jar's
  `RedstoneHoneyWeb` does not call `noOcclusion`), state properties
  `eastwest`/`northsouth`/`updown` booleans + `power` enum `"0".."15"` (default
  `"0"`), `state_light` on `power` (`0` -> 0, `1..10` -> 1, `11..15` -> 2),
  the three bar shapes and empty collision.
- `src/lib.rs` adds `BzWebCeiling` implementing `mod_api::FeatureType`: reads
  `above = origin + [0,1,0]`, refuses when `context.is_air(above)`, refuses
  unless `context.block(origin).block() == minecraft:air`, draws
  `context.random().next_boolean()` and `next_int_bound(4)`, then writes
  downward while `context.is_air(state)`, choosing the block from
  `runtime::web_ceiling_block`, building the state with
  `context.state_with(block, &[(axis.property(), "true")])` (redstone web's
  default `power=0`) and `BlockUpdateFlags::NONE`; registers
  `register_feature_type("web_ceiling", Vec::new(), BzWebCeiling { air,
  honey_web, redstone_honey_web })`.
- `tools/web_ceiling_oracle.py` (new) independently re-derives the pinned
  chunk (-16,-15) over the terrain/biome/surface samplers, keeping the
  mutable web state so later copies see earlier writes (`--selftest` ->
  `SELFTEST OK: ... chunk (-16, -15) feature seed 6237364520061845793 places
  3 strips (17 cells: 10 redstone_honey_web, 7 honey_web) with pinned
  redstone (-255, 116, -231) (redstone_honey_web:eastwest=true,power=0) and
  honey (-255, 111, -231) (honey_web:eastwest=true), the X strip (-255, 116,
  -232)/(-255, 113, -232), the kept first strip (-256, 115, -231)/(-256, 111,
  -231), and the untouched air differential cell (-256, 100, -231)`;
  `--check-e2e tools/e2e.sh` -> `E2E ORACLE CHECK OK: 3 web_ceiling strips
  (17 cells: 10 redstone_honey_web, 7 honey_web) at chunk (-16, -15) seed
  20261105 (step 5 index 1) match the pinned e2e cells`); the other oracles'
  bumbling readout (12 entries, 10 types, 5 carried, web_ceiling_middle step
  5) and step-5 order constants were updated and all nine oracle selftests and
  `--check-e2e` checks pass. Version **0.1.27** in `horizon-mod.toml` and
  `Cargo.toml`; `README.md` and `PROVENANCE.md` updated.

**Red first:** run **53227090041** (`unit-test-red-027.log`, sengi,
`test/github-actions-the_bumblezone` at `e102b95`): fmt `EXIT:0`; unit
`test result: FAILED. 59 passed; 3 failed` —
`the_carried_types_are_referenced_by_the_biomes` (left 8 types, right 9),
`the_features_readout_prints_the_jar_lists` (bumbling readout 12 entries / 4
carried vs the new expectation) and
`the_web_ceiling_feature_rule_follows_the_jars_rule` (`not yet implemented:
web_ceiling slice`) — `EXIT:101`; e2e skipped by `needs: ladder`.
**Intermediate hosted runs (recorded honestly, not the TDD red or green):**
53228531868 (fmt `EXIT:1`, two rustfmt hunks on the draw chain and
single-line if-else; e2e skipped); 53229047799 (fmt `EXIT:0`, unit compile
E0308 array-size error in the new test's case table; e2e skipped);
53229469484 (fmt `EXIT:0`, unit `61 passed; 1 failed` — the jar's bumbling
readout is 12 entries / 10 types / 5 carried once `web_ceiling` joins
`CARRIED_TYPES`, not 13 / 11, so the test expectation was corrected; e2e
skipped); 53230011973 (ladder green 62 tests / 0 clippy warnings / package
198,547 B sha `026fc0fc…`; e2e `EXIT:1` at the web_ceiling phase because the
oracle's `block_at` ignored earlier copies' web writes — the probe showed
`(-256,115,-231)` matched `northsouth=true`, not `eastwest=true`; root cause:
copy 0's X strip is visible to copy 40's scan and the origin air check, so
only 3 placements / 17 cells occur; the oracle was fixed to keep mutable
state and the pinned cells updated).

**Green:** hosted run **53231453810**, branch
`test/github-actions-the_bumblezone` at
`89ee8aa9e2e211c3055e5f06bedbb7225fb2ad8e` (workflow_dispatch,
`ROUTE_DECISION backend=sengi kind=full run=53231453810
runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit `test result: ok.
62 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**;
package **two builds byte-identical** (`BUILD_CMP=identical`), **198,639 B**,
SHA-256 `837afb7e69ca54d58ea7a91d7e08971aadf25bdeeb5607a57f3a19645fdfabb5`;
`package-check.log` reads `the_bumblezone 0.1.27 (native-mod, format
native-1/0632bb989214233e82d837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 198639 bytes, SHA-256 837afb7e69ca54d58ea7a91d7e08971aadf25bdeeb5607a57f3a19645fdfabb5,
unsigned` `CHECK_EXIT=0`; `package-fits.log` reads `0632bb9  made for`
`FITS_EXIT=0`; `native-build.log` reads `native-0632bb9-bd78a806dc6a built and
selected for its instance.` `EXIT:0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=37`). E2E
`PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.
`verify-sdk-package.py the_bumblezone` -> **1/1** (package matches the tree;
runtime byte-identical `c2988be7a16e`; 62 tests; 0 clippy warnings).

**In-game lines (mirrored `e2e-human.log` of run 53231453810):**
- `web ceiling search reply [-248,0,-232]: ... | biome the_bumblezone:bumbling_beepartments (8)`.
- `web ceiling redstone cell [-255 116 -231]: {"chat":["[Player24790] BZ_WEB_CEILING"],"ok":true}`; `web ceiling power cell [-255 116 -231]: {"chat":["[Player24790] BZ_WEB_CEILING_POWER"],"ok":true}`; `web ceiling axis negative probe [-255 116 -231]: {"chat":[],"ok":true}`; `web ceiling X redstone cell [-255 116 -232]: {"chat":["[Player24790] BZ_WEB_CEILING_X"],"ok":true}`; `web ceiling honey cell [-255 111 -231]: {"chat":["[Player24790] BZ_WEB_CEILING_HONEY"],"ok":true}`; `web ceiling X honey cell [-255 113 -232]: {"chat":["[Player24790] BZ_WEB_CEILING_HONEY_X"],"ok":true}`; `web ceiling honey redstone negative probe [-255 111 -231]: {"chat":[],"ok":true}`; `web ceiling kept first strip cell [-256 115 -231]: {"chat":["[Player24790] BZ_WEB_CEILING_KEPT"],"ok":true}`; `web ceiling kept axis negative probe [-256 115 -231]: {"chat":[],"ok":true}`; `web ceiling kept honey cell [-256 111 -231]: {"chat":["[Player24790] BZ_WEB_CEILING_KEPT_HONEY"],"ok":true}`; `web ceiling differential cell [-256 100 -231]: {"chat":[],"ok":true}`; `web ceiling differential air cell [-256 100 -231]: {"chat":["[Player24790] BZ_WEB_CEILING_DIFF_AIR"],"ok":true}`.
- `reply: the_bumblezone:bumbling_beepartments features: 12 entries in steps 0,3,4,5,6,8; carvers 0; 12 placed ids -> 10 types (5 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_ceiling_middle (step 5); carried the_bumblezone:sticky_honey_residue_feature (step 6)`.
- control: `control web ceiling probe: {"chat":["Unknown block type 'the_bumblezone:redstone_honey_web'", ...], "ok":true}`; `SELFTEST=1`: `SELFTEST: the web ceiling cell was redstone_honey_web, not air`; `SELFTEST: the web ceiling tail cell was honey_web, not air`; `SELFTEST: the kept first strip cell was redstone_honey_web, not air`; `SELFTEST: the kept first strip honey cell was honey_web, not air`; `SELFTEST: the differential cell stayed air, not redstone_honey_web`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.
- the exported frames `web-ceiling-baseline.png` / `web-ceiling-chat.png` show `BZ_WEB_CEILING_KEPT_HONEY`, `BZ_WEB_CEILING_DIFF_AIR`, the 5-carried bumbling readout and `BZ_WEB_CEILING_SUMMARY chunk -16,-15 redstone yes power yes x yes honey yes kept yes kept-honey yes diff-air yes`; the other 35 frames agree with their parsed assertions (the known chat-HUD lag on ship/structure/maze/layouts recorded, not hidden).

**Coverage / gaps / upstream defects:** coverage rows `biome carvers /
configured features` and `configured / placed features` updated for 0.1.27,
and a new `the_bumblezone:redstone_honey_web` block row; `Gaps / blocked
symbols` records 9 carried of 23 custom configured types and 14 remaining
uncarried. No new upstream defect; recorded deviations: (1) `pushReaction
DESTROY` is not expressible (Horizon's data-only `push_reaction` enum has no
Destroy variant, the template reaction is inherited); (2) the jar's
`RedstoneHoneyWeb` `entityInside`/`tick`/`neighborChanged`/`getSignal`/
`animateTick` power propagation, the criterion and particles are not carried
(a data-only block has no entity/tick/redstone hook; the block keeps its
`state_light` `(power + 9) / 10` table); (3) `occludes` is inherited true on
`redstone_honey_web` (the jar's `RedstoneHoneyWeb` does not call
`noOcclusion`, unlike `HoneyWeb` which the port sets `occludes: false`); (4)
the 7.17.3 jar bytecode is the oracle: neither `HoneyWeb` nor
`RedstoneHoneyWeb` calls `forceSolidOn` in the jar (the source clone is
newer); (5) the feature keeps the jar's exact `minecraft:air` origin check
and non-air-above check, which is why copy 40's second visit to
`(-256,115,-231)` emits nothing once copy 0's strip occupies the column; (6)
recipes/loot stay in the later-slice row unchanged. `check_provenance.py`: 0
jar-derived asset bytes.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 37 frame(s), sha256 2c27b78d8e8c42cc454c1062bb1a88150b90c7a9b371c1331faa5ed7b705aa43 0148e71fcb90b6941d48ec7aa7238f454a193baaa53b46d09a9c3dde2c4f7b4f a1a75f4de668e2503137e41eff02ec5db46726a9e08f0b1af6d592dc7c729fd0 66fe2e2887fef4d7a219d26b17e716c63676815222a07f30eef1697aedece484 3191733753f9d32b3243729f64e1ebc4fc6b7355dd224a941bc41eb96813c051 24a48eab03ea0b17d390e1163897fa629cea497be7d5079d4c70518de1b9bf3b 75982062e8f87a664dbf0412c8779f3635d3f420adbbe68c0db38a0fe36b2faf d08ac0ca604fbe402003285511f46520d203ef3473b2620350b4acb113a92a2b f2f48274630ee35003f0693f050f31904c71b34a717eb7fbc231e3abf401d9ca f01e1929a7b93141cfd899739be1cc08e4166609ff8828d144569f9a830148c2 42295c5e47f7f54366072190e9cdc0706594b26f3728e59229e23ac82dc7d572 710795d40aebca13d28a573c877789ec8143df6d343c317e70aee6bc9261d4e1 8aaaf947abf75388ec21f30996ef72367a85f7d96327a2dd684a052fd1af52dd da25b6c2b1050e1dfd8300973d3a1fa9fd856b218067ae217433ba472fbbbc57 ebc4720bbc005f04e71e051ae6f94aaee93a66153651d5528cc09cf853f352bf 855a8188c4145b43bf63b01779e0e6b1981fe9bb225800114ef88818858f65b0 69650485b1e8fada97abc313ee9dd0e215120c7310a79e9f607c168740c98c23 db2db3b0f64b0818d52b030c9d8d03fe6865d22adf078c22d62cadd27bdbafdf b4fa30425a13a950781ecb7f28768b35e92fd58d76b338dbd5f026f64d7e3408 959b0f0e3002bc3b6417d574f893837c6417f4a1f0733aa145a05f5d8829b7c5 e407259a3c907c41346a8c093f62a2f4a4e0ddcd2072925edbd3c275911848ec babedabb1acd15dd88c6e930d23f6ac46160d74b51224685d042185d11496a24 1ae3e1855a7791940c2cedb4dde907055ab3f1d4951f73f6bc8bebaa8c55a754 af46ac0ea91c596f226c2f123dc1a7279804d95edc13a7a5d7d3afd30265063d 8f74282f602e478b43dafb56f1f996ebb587476cc4fcd6978112cc671cdf528d 43b20330416682aca29ef2b1ee98086560eb45651f9f9dfa3de89d377c97ef2f 7945cb3ba7c09726e3b558ca8f2542e1b608f2abc45ccfe1ab15850a64644c06 637d62db6b30cf2b9e880649ccf309499e6eb92d2573335fbae78cbabced912d 7b318bc6e2045f32b9aee2af32b906b94e5d87cd7bd9b696d9a0a7fae0b0c58d f1ce29fdd268e99d2e521f0bb4e5a8f4b9d97e7cadd3c039a5d0b17f3089a32d 3e270295b43a38fe5b234b156db3490432c8f30bfe18a72b4db14370f403647e 587778aedfe02e04e2c900de43ceaaf163b0cde6dff7b40cf7b3720d337bbb17 a24fb7b6e1b470d75e0004bc5fa5755c8d27f41971856b1bd9c1f74f87342aae 8f60d77969c3b80aba7fcddf93ac40545f27190d9961a206baa5adb4a645d715 54b53b9a95f0a0657db42f4481371718692e44e392d707ca60719d516a941dee 77a688e7ab1f0c2d6ce2acc575f07d0fc4089be1c7b3c44f4bd9bbd22e4cbd14 8b33f4ad938e50a573a6817269827967d15e2e2fd0e5981ce0692048873b9ea5, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53231453810.txt and shots-53231453810/shots-manifest.txt; the two new 0.1.27 web-ceiling frames show BZ_WEB_CEILING_KEPT_HONEY, BZ_WEB_CEILING_DIFF_AIR, the 5-carried bumbling readout and BZ_WEB_CEILING_SUMMARY chunk -16,-15 redstone yes power yes x yes honey yes kept yes kept-honey yes diff-air yes; the glister frames show the updated 5-carried bumbling readout; the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53231453810 runner_label=sengi-basic-4-ubuntu-2404; workflow_dispatch run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at 89ee8aa9; the TDD red 53227090041 and intermediates 53228531868, 53229047799, 53229469484, 53230011973 were sengi runs on the same branch); single backend: no other backend tried

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.27.txt` names the exact digest and hosted proof; PR 4776 (`Update the_bumblezone 0.1.26`) was verified **OPEN** (not merged; head `9110c1de99d941e365995bf31d6df524a15b3c4c`, branch `submit/the_bumblezone-0.1.25`) before publishing, so publish appended 0.1.27 newest-first to that retained PR's branch and retitled it **PR 4776** (`Update the_bumblezone 0.1.27`, https://github.com/horizon-rust/horizon-mods/pull/4776, **OPEN**, head `eabdcc9dfef9dc8141a48bffeedfc87ea63d470e`; the body was rewritten to name the 0.1.27 record and the superseded merged PR 4771; `main` entry blob at the gate `a7beb264ae16b48422e951975af2be88c8b05e4d` carrying 0.1.24; release tag `the_bumblezone-0.1.27` asset `the_bumblezone.hmod` 198,639 B, digest `sha256:837afb7e69ca54d58ea7a91d7e08971aadf25bdeeb5607a57f3a19645fdfabb5` on AdLf0208/the_bumblezone). `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.27` passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.27.txt`):

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.27` (PR 4776, https://github.com/horizon-rust/horizon-mods/pull/4776):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.27 build=9e89d54c-bd2a-4301-bb2e-460566617632 trigger=push_event outcome=success version_id=74b12ac9-8685-43b9-add7-16eec1959f52 sha256=837afb7e69ca54d58ea7a91d7e08971aadf25bdeeb5607a57f3a19645fdfabb5 size=198639
BUILD_UUID=9e89d54c-bd2a-4301-bb2e-460566617632
VERSION_ID=74b12ac9-8685-43b9-add7-16eec1959f52
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.27 sha256=837afb7e69ca54d58ea7a91d7e08971aadf25bdeeb5607a57f3a19645fdfabb5 size_bytes=198639
EXIT:0

## Next slice

**Family:** the jar's next custom feature type the port can carry: `the_bumblezone:web_bridge` (configured feature `{}`, placed in `the_bumblezone:bumbling_beepartments` / `hive_wall`? re-derive at the gate from the jar's `configured_feature/web_bridge.json`, `placed_feature/web_bridge_lower.json` and `web_bridge_upper.json` and the biome steps; it uses the carried `redstone_honey_web`/`honey_web` blocks and the jar's custom `roofed_dimension_surface_placement` / `web_bridge` placement modifiers, the next custom `PlacementModifierType`/feature body after `random_3d_cluster_placement`).

**Gap line:** the coverage rows `biome carvers / configured features` and `configured / placed features` (9 of the jar's 23 custom configured types carried; `web_bridge`'s blocks are now carried and its placed features' custom placement chain and feature body are missing) and the `Gaps / blocked symbols` bullet `blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed feature shape proved in 0.1.17/0.1.20-0.1.27, now a carried custom placement modifier plus a feature body writing the already-carried web blocks, with an independent oracle and zero jar bytes.

**Concrete `ctl` assertion:** find a biome chunk the jar places `web_bridge_lower`/`web_bridge_upper` in with `ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"`, force-load it and before any `/place feature` probe an oracle-derived `web_bridge` block cell with `ctl command "execute in the_bumblezone:the_bumblezone if block <x> <y> <z> the_bumblezone:<bridge block>[<property>=true] run say BZ_WEB_BRIDGE"` (plus a differential cell that stays untouched), assert `ctl chat "/the_bumblezone features <biome>"` prints `carried the_bumblezone:web_bridge_lower (step <n>)` / `carried the_bumblezone:web_bridge_upper (step <n>)`, the unmodded control refuses the dimension and block (`Unknown dimension` / `Unknown block type`), and `SELFTEST=1` (inverted: the cell is not the bridge block) ends `EXIT:1`; a `SHOT_GATE=PASS` frame shows the sentinel.

## Slice 0.1.28 - the tenth custom feature type: web_bridge and the fixed_offset placement modifier

**Family:** the jar's tenth custom feature type the port can place today,
`the_bumblezone:web_bridge` (configured feature `{}`, placed in
`crystal_canyon`, `hive_pillar`, `hive_wall` and `sugar_water_floor` step 5
after `web_wall` as `the_bumblezone:web_bridge_lower` and
`the_bumblezone:web_bridge_upper` with the jar's chain `minecraft:count`
(weighted_list) / the second custom `PlacementModifierType`
`the_bumblezone:fixed_offset` / `minecraft:height_range` (trapezoid) /
`minecraft:block_predicate_filter` (matching_blocks `minecraft:air`)), and it
carries the block tag `the_bumblezone:web_bridge/valid_surfaces`.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 23 custom
configured types; 10 are now carried and **13 remain uncarried**.

**Artefact re-derivation (the 7.17.3 jar wins):**
- `configured_feature/web_bridge.json`: `{"config": {}, "type":
  "the_bumblezone:web_bridge"}`.
- `placed_feature/web_bridge_lower.json`: `minecraft:count` `weighted_list`
  `{0: 9, 1: 1}`, `the_bumblezone:fixed_offset` `offset [8,0,8]`,
  `minecraft:height_range` `trapezoid` plateau 75 absolute 50..90,
  `minecraft:block_predicate_filter` `matching_blocks` `minecraft:air` offset
  `[0,0,0]`; `web_bridge_upper.json` is the same with weights `{0: 7, 1: 1}`
  and height 140..210.
- Biomes `crystal_canyon`, `hive_pillar`, `hive_wall`, `sugar_water_floor`
  step 5: `[web_wall, web_bridge_lower, web_bridge_upper]`.
- `tags/block/web_bridge/valid_surfaces.json`: `minecraft:honey_block`,
  `minecraft:honeycomb_block`, `the_bumblezone:porous_honeycomb_block`,
  `the_bumblezone:filled_porous_honeycomb_block`,
  `the_bumblezone:empty_honeycomb_brood_block` (optional, uncarried),
  `the_bumblezone:honeycomb_brood_block` (optional, uncarried),
  `the_bumblezone:carvable_wax`, `#c:storage_blocks/honeycomb` (optional),
  `productivebees:configurable_comb` (optional),
  `buzzier_bees:crystallized_honey_block` (optional),
  `buzzier_bees:honeycomb_tiles` (optional).
- `WebBridge.class` bytecode and matching source: refuse unless the origin
  block is exactly `minecraft:air`/`minecraft:cave_air`; draw
  `slope = (nextFloat() - 0.5) * 2 * 30`; scan west up to 20 blocks (air and
  cave_air skipped; the first other block must be a valid surface or the
  bridge refuses); scan east `distance = origin.x - start.x + 20` steps with
  `step = 0.36397022f * (slope / 30f)`, accumulating `yOffset` and moving y
  by the truncated overflow; refuse `absDx < 7`; `base = 3 + absDx / 10`;
  start arches rings 1..3 west (`4 - ring` x offset,
  `halfH = (base / 3) * (ring + 1)`, 3 * halfH tall); main span `i = 0..=absDx`
  with width `(int)(base * min(max(pow(|half - i| / half, 0.75), 0.4f), 1.0))`
  (half = absDx / 2, f32 y step `dy / absDx` accumulated), y
  `start.y + (int)yAcc - halfWidth`; 25 sticky honey residue attempts
  `nextInt(5) - 2` on the end columns and every non-space cell; end arches
  rings 3..1 east; writes only `honey_web[eastwest=true]` and always returns
  `false` in the jar (see deviation 1).
- `FixedOffset.class`: `offset` BlockPos codec; `getPositions` answers
  `origin + offset`.

**Pin:** Horizon `0632bb989214233e82d837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.28**).

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py` now records the second block tag
  (`web_bridge/valid_surfaces`, 11 values with the optional members marked
  `{"id": ..., "required": false}`); `--check` -> `OK 9 biomes / 57 feature
  types / 172 entries / carvers 0 / block tags 2 (34 values)`.
- `tools/gen_feature_data.py` (`CARRIED` now sixteen placed ids) writes our
  own `worldgen/feature/web_bridge.json` and `worldgen/placed_feature/
  web_bridge_lower.json` / `web_bridge_upper.json` into both data roots and
  the single top-level `data/the_bumblezone/tags/block/web_bridge/
  valid_surfaces.json` (the optional unported brood blocks dropped, the
  carried members kept); `--check` -> `OK src/feature_data.rs, 54 worldgen
  files and 2 block tag file(s) match the contract`.
- `tools/gen_biomes.py` puts `web_bridge_lower` / `web_bridge_upper` into
  step 5 of crystal_canyon, hive_pillar, hive_wall and sugar_water_floor
  after `web_wall` (`--check` -> `OK 9 biome files match the generator in
  both data roots (27963 bytes)`); `tools/carry.py` allow-lists
  `web_bridge.json` (`--check` green); `check_provenance.py` reports **0**
  jar-derived asset bytes (175 tree candidates, 819,156 B; package 208,183 B,
  172 entries).

**Change (product):**
- `src/runtime.rs` gains `WEB_BRIDGE_VALID_SURFACES_TAG`
  (`the_bumblezone:web_bridge/valid_surfaces`), `WEB_BRIDGE_MAX_LENGTH` (20),
  `WEB_BRIDGE_MAX_SLOPE` (30.0), `WEB_BRIDGE_SLOPE_STEP` (0.36397022),
  `WEB_BRIDGE_MIN_LENGTH` (7), `WEB_BRIDGE_BASE_OFFSET` (3),
  `WEB_BRIDGE_BASE_DIVISOR` (10), `WEB_BRIDGE_ARCH_RINGS` (3),
  `WEB_BRIDGE_ARCH_REACH` (4), `WEB_BRIDGE_ARCH_DIVISOR` (3),
  `WEB_BRIDGE_WIDTH_EXPONENT` (0.75), `WEB_BRIDGE_WIDTH_FLOOR` (0.4f32 as
  f64), `WEB_BRIDGE_STICKY_ATTEMPTS` (25), `WEB_BRIDGE_STICKY_SPREAD` (5),
  `WEB_BRIDGE_STICKY_OFFSET` (2), and the pure rules `web_bridge_slope`,
  `web_bridge_slope_step`, `web_bridge_y_offset_step`, `web_bridge_base`,
  `web_bridge_arch_half_height`, `web_bridge_arch_offset`, `web_bridge_width`
  (f32 powf with `clamp`), `web_bridge_span_step`, `web_bridge_column_y`,
  `web_bridge_sticky_attempts`; `CARRIED_TYPES` names all ten carried types
  and the unit test pins the f32 bit vectors (`0xbe70f0f1` span step for
  dy -4 / absDx 17, etc.).
- `src/lib.rs` adds `BzWebBridge` implementing `mod_api::FeatureType`
  (origin air check, west surface scan, east slope scan, refusal `absDx < 7`,
  arches, main span with the f32 y accumulation, 25 sticky attempts per cell
  through the shared sticky residue placer, writes `honey_web[eastwest=true]`
  with `BlockUpdateFlags::NONE`); it tests the tag's five carried members by
  `BlockKey` (`surfaces: [BlockKey; 5]` = `honey_block`, `honeycomb_block`,
  `porous_honeycomb_block`, `filled_porous_honeycomb_block`,
  `carvable_wax`) as well as the live `block_in_tag` tag; adds
  `BzFixedOffsetPlacement` implementing `mod_api::PlacementModifierType` with
  `fixed_offset_schema()` (`offset` required `List` of `Int` entries
  -30000000..=30000000, max_len 3) answering `origin + offset`; registers both
  through `register_feature_type("web_bridge", Vec::new(), BzWebBridge { .. })`
  and `register_placement_modifier_type("fixed_offset", fixed_offset_schema(),
  BzFixedOffsetPlacement)`; adds the `honey_block` / `honeycomb_block` /
  `porous_honeycomb` block keys.
- `tools/web_bridge_oracle.py` (new) independently re-derives chunk (-15,0)
  over the terrain/biome/surface samplers and the step-5 chain (`--selftest` ->
  `SELFTEST OK: the web_bridge placement chains match the jar values
  (weighted_list count, fixed_offset [8,0,8], trapezoid height_range 50..90 /
  140..210, matching_blocks air); step-5 order is web_wall 0, web_bridge_lower
  1, web_bridge_upper 2, web_ceiling_middle 3; chunk (-15, 0) feature seed
  -2168131966583472479 upper draws count 1 at y 151 origin (-232, 151, 8)
  slope 0xc1ac175c step 0xbe859fa8, start (-241, 151, 8) end (-224, 147, 8)
  absDx 17 dy -4 base 4, writes 94 honey_web[eastwest=true] cells (93 in
  chunk) and 9 sticky_honey_residue cells, pinned (-240, 151, 8)/(-232, 150,
  8)/(-225, 148, 8) and untouched air (-232, 151, 8)/(-232, 147, 8)`;
  `--check-e2e tools/e2e.sh` -> `E2E ORACLE CHECK OK: 94 web_bridge honey_web
  cells (93 in chunk) and 9 sticky_honey_residue cells at chunk (-15, 0) seed
  20261105 (step 5 indices 1/2) match the pinned e2e cells`).
- `tools/web_ceiling_oracle.py` updated for the step-5 index shift (web_ceiling
  is index 3 now) and the single 5-cell strip (`--check-e2e` -> `E2E ORACLE
  CHECK OK: 1 web_ceiling strip (5 cells: 3 redstone_honey_web, 2 honey_web)
  at chunk (-16, -15) seed 20261105 (step 5 index 3) match the pinned e2e
  cells`); `tools/glister_oracle.py`, `tools/sticky_residue_oracle.py` and
  the other oracles' step-5 order constants and readouts updated (all ten
  `--check-e2e` and `--selftest` pass).
- `tools/e2e.sh` adds the web_bridge leg (chunk (-15,0), pinned cells, axis
  negative probe, origin/differential air probes, four biome readouts, control
  probe `control web bridge probe`, SELFTEST inverted claims), rewrites the
  glister leg's below-band check (assert no `glistering_honey_crystal` at y 124
  instead of air, because the step-5 web_ceiling strip writes there), the
  web_ceiling leg for the single strip, and captures `web-bridge-baseline.png`
  / `web-bridge-chat.png`.

**Red first:** run **53236892763** (`unit-test-red-028.log`, sengi,
`test/github-actions-the_bumblezone` at `b56d974`): fmt `EXIT:0`; unit
`test result: FAILED. 60 passed; 3 failed` —
`the_carried_types_are_referenced_by_the_biomes` (left 9, right 10),
`the_features_readout_prints_the_jar_lists` (hive_pillar 3 vs 5 carried) and
`the_web_bridge_feature_rule_follows_the_jars_rule` (`not yet implemented:
web_bridge slice`) — `EXIT:101`; e2e skipped by `needs: ladder`.
**Intermediate hosted runs (recorded honestly, not the TDD red or green):**
53240413052 (fmt `EXIT:1`, two rustfmt hunks in `lib.rs`; e2e skipped;
`fmt-028-intermediate.log`); 53240892815 (fmt `EXIT:0`, unit `62 passed; 1
failed` — `web_bridge_arch_half_height(3, 2)` expectation corrected; e2e
skipped; `unit-028-intermediate.log`); 53241351982 (fmt `EXIT:0`, unit 63
passed, clippy `EXIT:101` with 3 errors: dead `WEB_BRIDGE_FIXED_OFFSET`, dead
`web_bridge_honey_props`, `manual_clamp`; fixed;
`clippy-028-intermediate.log`); 53241791579 (ladder green 63 tests / 0 clippy
warnings / package 207,813 B sha
`e0b93687d552e702782a085d9f0cbcaa8951d4b03b31b3eed69218810fc3cc17`; e2e
`EXIT:1` at the web_bridge phase: `web_bridge wrote no honey_web[eastwest=
true] at [-240 151 8]` — the placed feature ran but the mod feature adapter
commits its write journal only when `place` answers `Ok(true)`, and the port
returned the jar's `false`; fixed to `Ok(true)` once a bridge is placed, see
deviation 1); 53244962847 (ladder green, package 208,768 B sha
`66c0481655bd483cb4abd34254dc4e0717f88d78563a8a1358dd41b42a301ad9`; e2e
launch failed: a second copy of the tag inside the worldgen pack's nested
`data/` tree made the content overlay refuse the pack with `invalid tag
identifier: the_bumblezone/worldgen_pack/data/the_bumblezone:web_bridge/
valid_surfaces`, falling back to vanilla resources and unknown mod blocks;
fixed by keeping only the top-level tag); 53246968665 (same nested-tag launch
crash; `e2e-028-intermediate-nested-tag.log`); 53248023771 (nested tag
removed, `BzWebBridge` matches the five carried tag members by `BlockKey`,
ladder green package 208,105 B sha
`8924d82e16b2a9fe2bd6c96c3753fd56ca51f6ccb8fe6d05b27e55eed3e4f320`; e2e still
empty at the bridge cells); 53249827737 (same package; e2e failed with empty
bridge cells — root cause found: `place` returned `Ok(false)` and the adapter
journals writes only on `Ok(true)`; `e2e-028-intermediate-journal.log`);
53250956433 (ladder green package 208,183 B sha
`6aa90e7d72644071298fd291492beac5ee9518fa7697ffca7c36bc006eb13798`; bridge
cells now green; e2e failed at the hive_pillar readout probe because the
probe marker `carried the_bumblezone:web_bridge_lower (step 5)` already
appeared in the stale crystal_canyon chat line, so the wait loop broke before
the hive_pillar reply arrived; fixed with the unique marker
`the_bumblezone:hive_pillar features:`; `e2e-028-intermediate-probe-marker.log`);
53251673563 (same package; bridge and readouts green; e2e failed at the
glister leg's old below-band air assertion `the ceiling bottom has no air
below it at [-256 124 -228]`, because the rewritten step-5 web_ceiling strip
writes `redstone_honey_web` there; fixed the glister leg and oracle to assert
no glistering crystal at y 124 instead of air;
`e2e-028-intermediate-glister-below.log`).

**Green:** hosted run **53252921427**, branch
`test/github-actions-the_bumblezone` at
`a3b5c208a7c5ecbe1ca65b544e8524ffa503e8ec` (workflow_dispatch,
`ROUTE_DECISION backend=sengi kind=full run=53252921427
runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit `test result: ok.
63 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**;
package **two builds byte-identical** (`BUILD_CMP=identical`), **208,183 B**,
SHA-256 `6aa90e7d72644071298fd291492beac5ee9518fa7697ffca7c36bc006eb13798`;
`package-check.log` reads `the_bumblezone 0.1.28 (native-mod, format
native-1/0632bb989214233e82d837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 208183 bytes, SHA-256 6aa90e7d72644071298fd291492beac5ee9518fa7697ffca7c36bc006eb13798,
unsigned` `CHECK_EXIT=0`; `package-fits.log` reads `0632bb9  made for`
`FITS_EXIT=0`; `native-build.log` reads `native-0632bb9-d04aed653c65 built
and selected for its instance.` `EXIT:0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=39`). E2E
`PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.
`verify-sdk-package.py the_bumblezone` -> **1/1** (package matches the tree;
runtime byte-identical `ba762e7ba508`; 63 tests; 0 clippy warnings).

**In-game lines (mirrored `e2e-human.log` of run 53252921427):**
- `E2E ORACLE CHECK OK: 94 web_bridge honey_web cells (93 in chunk) and 9 sticky_honey_residue cells at chunk (-15, 0) seed 20261105 (step 5 indices 1/2) match the pinned e2e cells`; `E2E ORACLE CHECK OK: 1 web_ceiling strip (5 cells: 3 redstone_honey_web, 2 honey_web) at chunk (-16, -15) seed 20261105 (step 5 index 3) match the pinned e2e cells`.
- `web bridge cell [-240 151 8]: {"chat":["[Player01222] BZ_WEB_BRIDGE"],"ok":true}`; `web bridge axis negative probe [-240 151 8]: {"chat":[],"ok":true}`; `web bridge mid cell [-232 150 8]: {"chat":["[Player01222] BZ_WEB_BRIDGE_MID"],"ok":true}`; `web bridge end cell [-225 148 8]: {"chat":["[Player01222] BZ_WEB_BRIDGE_END"],"ok":true}`; `web bridge origin air cell [-232 151 8]: {"chat":["[Player01222] BZ_WEB_BRIDGE_ORIGIN_AIR"],"ok":true}`; `web bridge origin web probe [-232 151 8]: {"chat":[],"ok":true}`; `web bridge differential cell [-232 147 8]: {"chat":[],"ok":true}`; `web bridge differential air cell [-232 147 8]: {"chat":["[Player01222] BZ_WEB_BRIDGE_DIFF_AIR"],"ok":true}`.
- `reply: the_bumblezone:crystal_canyon features: 22 entries in steps 0,3,4,5,6,7,8; carvers 0; 22 placed ids -> 14 types (6 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_bridge_lower (step 5); carried the_bumblezone:web_bridge_upper (step 5); carried the_bumblezone:sticky_honey_residue_feature (step 6); carried the_bumblezone:sticky_honey_residue_common (step 6)`; `reply: the_bumblezone:hive_pillar features: 17 entries in steps 0,3,4,5,6,8; carvers 0; 17 placed ids -> 14 types (5 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_bridge_lower (step 5); carried the_bumblezone:web_bridge_upper (step 5); carried the_bumblezone:sticky_honey_residue_feature (step 6)` (hive_wall the same 5 carried; sugar_water_floor 22 entries, 14 types, 5 carried; floral_meadow 3 carried; bumbling_beepartments 5 carried with web_ceiling_middle).
- glister: `glister cell below band crystal probe [-256 124 -228]: {"chat":[],"ok":true}`; web ceiling: `web ceiling redstone cell [-256 124 -228]: {"chat":["[Player01222] BZ_WEB_CEILING"],"ok":true}`; `web ceiling power cell [-256 124 -228]: ... BZ_WEB_CEILING_POWER`; `web ceiling mid redstone cell [-256 122 -228]: ... BZ_WEB_CEILING_MID`; `web ceiling honey cell [-256 120 -228]: ... BZ_WEB_CEILING_HONEY`; `web ceiling differential air cell [-256 100 -231]: ... BZ_WEB_CEILING_DIFF_AIR`.
- control: `control web bridge probe: {"chat":["Unknown block type 'the_bumblezone:honey_web'","...240 151 8 the_bumblezone:honey_web[eastwest=true] run say BZ_WEB_BRIDGE_CONTROL<--[HERE]"],"ok":true}`; `SELFTEST=1`: `SELFTEST: the web bridge cell was honey_web, not air`; `SELFTEST: the web bridge origin stayed air, not honey_web`; `SELFTEST: the differential cell stayed air, not honey_web`; `SELFTEST: the hive_pillar readout carried web_bridge_lower in step 5`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.
- the exported frames `web-bridge-baseline.png` / `web-bridge-chat.png` show the sugar_water_floor readout naming `carried the_bumblezone:web_bridge_lower (step 5); carried the_bumblezone:web_bridge_upper (step 5)` and `BZ_WEB_BRIDGE_SUMMARY chunk -15,0 cell yes mid yes end yes axis-neg-empty yes origin-air yes diff-air yes`; `web-ceiling-baseline.png` / `web-ceiling-chat.png` show the rewritten single-strip summary `BZ_WEB_CEILING_SUMMARY chunk -16,-15 redstone yes power yes mid yes honey yes diff-air yes`; `glister-baseline.png` / `glister-chat.png` show the 5-carried bumbling readout and `BZ_GLISTER_BANDS chunk -16,-15 ceiling 125 glister yes top yes diff-honey yes`; the other 33 frames agree with their parsed assertions (the known chat-HUD lag on ship/structure/maze/layouts recorded, not hidden).

**Coverage / gaps / upstream defects:** coverage rows `biome carvers /
configured features` and `configured / placed features` updated for 0.1.28,
plus a new `the_bumblezone:fixed_offset` placement-modifier row; `Gaps /
blocked symbols` records 10 carried of 23 custom configured types and 13
remaining uncarried. No new upstream defect; recorded deviations: (1) the jar's
`WebBridge.place` returns `false` after writing (its writes land directly in
the level); Horizon's mod feature adapter commits the call's write journal
only when `place` answers `Ok(true)`, so this port answers `Ok(true)` once a
bridge is placed — the jar's `false` silently discards every write (proved by
runs 53241791579/53248023771/53249827737 and the green 53252921427); (2) the
block tag `the_bumblezone:web_bridge/valid_surfaces` is carried as a single
top-level data file, but the decoration feature's tag table is the prepared
worldgen bundle's and does not bind mod-authored tags (a nested copy inside
the worldgen pack's `data/` tree makes the content overlay refuse the pack
with `invalid tag identifier: the_bumblezone/worldgen_pack/data/
the_bumblezone:web_bridge/valid_surfaces`, observed in runs
53244962847/53246968665), so `BzWebBridge` matches the tag's five carried
members by `BlockKey` (`honey_block`, `honeycomb_block`,
`porous_honeycomb_block`, `filled_porous_honeycomb_block`, `carvable_wax`) as
well as the live `block_in_tag`; the four optional unported members (the two
brood blocks, `productivebees:configurable_comb`, the two buzzier_bees blocks,
`#c:storage_blocks/honeycomb`) are in the tag file but cannot be matched in
game; (3) pre-existing latent gap noted, not fixed in this slice: the
`pollinated_caves` `worldgen_checks/force_cave_to_not_carve` tag is likewise
unbound in the worldgen tag table; (4) the `fixed_offset` schema accepts the
carried three-integer `offset` BlockPos shape (the jar's `BlockPos.CODEC`
also accepts a `{x,y,z}` map form, unused by carried configs); (5) the jar's
`WebBridge` writes only `honey_web[eastwest=true]` (no redstone web) and its
sticky residue writes use the shared sticky residue placer deviations
unchanged; (6) the glister leg assertion moved from air below the band to
"no glistering_honey_crystal at y 124" because the step-5 web_ceiling strip
(index 3 now) writes `redstone_honey_web` at `(-256,124,-228)` in chunk
(-16,-15). `check_provenance.py`: 0 jar-derived asset bytes.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 39 frame(s), sha256 4cb2f3713a29612843213e06737292e5561eda71cc4277273a6447f31266d193 8f61249faa5c173cd3d9fbdb000ca489e648d9b0a0e6b675873f29da67b87bd1 37810e22762e85a6ae1051f07ffccb5c5611c3a28e087bf4853d430920d28ab3 27f7ca95c3fdcee685187d0a7d322e39b5bd5e1c7cb66d9e403669c78fea78ca cfd920d4d629a90fd3464486fbe33910754b925a54915daffaf7feaebe401ae8 cbbaa497374eb7a0c119cbb4a162031af48360e772df0d03361ab3c1e913918f 32848dae406da3b1e56d9aa05fa98a0eb133067534e9735d4e15dd62536edd9d 238590edd1394207948086b8c0087f9e0d740c7297bbd781998fcebc5e7f40a0 d75deae19ff241120564bfdcbe4b3575a92695bf087b6a748e056f17f6b2e374 d6b12b2ad39013a652158d76736c0e33cad4e78259394e1d6ef0683f365ca604 8419b604379b426fa68f2c705cb47f7c1523e2e8cc0857b19e4b9ca223fb019a 65fe3d37b0ef8179341df4016d18e019221f22bcfc6eb749d20849949eba7ab8 33f13886d3c8004ce3b9a638023abdc99df209cd40e68a2f608e07fdfaafe1fc 5cd672af3790e6396736d77fa8b2b8c45c5be9c22c36b0ada5e1503715ecdc84 0614d186d38fe374b4cac3ac607b60e14e166ca1ecd8ed3b49c807d6fb4f5aae 633c1e25634b06f55d419601b170b86c02eb3782fdade9198bca2f4d7852282f 2abd9314aae9ba6cad7f4d5965e6ae6036e8c9b1e5d871fdb3769cdf22e376c8 5f9488e741c08c3a18a6d354794842f7fbaf98616ab9958d24120683327b33ef cf6e4eeba260b08d3edbf8feff6e9018e518c251a7855ea80086bd68859a3fa8 ff6b4c4b199e648691a47bf922dfa9eb8bf96908e78b232549deb13ec0e5cd40 b705afcf3f979ef42a70a1d23616f6c45f9850f4ba207292aaa6976b52ebbb46 170e3a3e1304bd35a48b79aa3a21e853a98c2163e8efcf3390ab21bbafb9080a 9caedf8b9c8862e49a75a9726518c7ed1708898fd6789610a9e8a9ce15e53e69 4d6b7aaa9b476483d87b02b0930c5fc1fc084a33205a49f6c134a481df3895b7 10469ce830ccac0d98146d0bb9b184fd564fb9d397971ad6427fa2a48c127d66 4e7d7a28a4dc4ce7aeb2fb6acd4e69045a96b60ad793a2b60d5f61e6d0805c92 76d40a101efd5bb55782e3f8a951dd3d89e7a1467a8cb815472cf4db253eddc3 5790c3f038c92f19d7fb8ebba439ed9b901bbb96bf8975e8c17fdba1149be117 c022790e95f802eb1160e0814a035ec0277b5acee34d7bc8dee20f0db7d174cc adc4b9e3faf48b7f82f9a2b48d8d4f51f04efdd4c8d798c187ec0d693e4e21b2 0972d732bcdead46a65ec462cf0f19c810186cdfd677bc6cb6633913ac5f46ca 4a2705d59c5534b7b52e3d05643287b78a70cc26ec39812bc047c75a6984332c e6b0ad4cd29fc80352e95cc67c9946ad028a2e6aaae920a078eaeea35941ee65 3b5944f0b02400d175a7cd93def73a6c3beb5e00c4691c7443102039149d76d5 8cf69060f7c0bf7492a0e138f25e87e38d4183062db88cc842db3c1b67fdcd8f 0562ef14ae10df39ed34f1f1622760eb77b43319be72c1bffb4a03f6c7eb8ea0 265075dd5641602a0d29c0068db51a39e102d6270bdaefd3d7c349631a7f2bca 2d4f6abd78220f386f6e9d4833599f7e8358f6d9d6576b1029e0f072631bc22b 660ce055b7ddb04bb62942076c86311d1f1624e0cf0b1632b5f218ba1d3b7a9b, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53252921427.txt and shots-53252921427/shots-manifest.txt; the two new 0.1.28 web-bridge frames show BZ_WEB_BRIDGE_SUMMARY chunk -15,0 cell yes mid yes end yes axis-neg-empty yes origin-air yes diff-air yes and the sugar_water_floor readout with web_bridge_lower/upper step 5; the web-ceiling frames show the rewritten single 5-cell strip summary chunk -16,-15 redstone yes power yes mid yes honey yes diff-air yes; the glister frames show the 5-carried bumbling readout and BZ_GLISTER_BANDS chunk -16,-15 ceiling 125 glister yes top yes diff-honey yes; the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze/layouts recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53252921427 runner_label=sengi-basic-4-ubuntu-2404; workflow_dispatch run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at a3b5c208; the TDD red 53236892763 and intermediates 53240413052, 53240892815, 53241351982, 53241791579, 53244962847, 53246968665, 53248023771, 53249827737, 53250956433, 53251673563 were sengi runs on the same branch); single backend: no other backend tried

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.28.txt` names the exact digest and hosted proof; PR 4776 (`Update the_bumblezone 0.1.27`) was verified **MERGED** (mergedAt `2027-01-02T02:11:04Z`, head `eabdcc9dfef9dc8141a48bffeedfc87ea63d470e`, branch `submit/the_bumblezone-0.1.25`) with no open PR for the id (`[]`) before publishing, and `main` entry blob `95d08a605ca4ff01379bbf01a8c894e60ecbcfe5` carried 0.1.27 newest-first, so publish opened a **fresh PR 4793** off `main` (`Update the_bumblezone 0.1.28`, https://github.com/horizon-rust/horizon-mods/pull/4793, **OPEN**, branch `submit/the_bumblezone-0.1.28`, head `4781937fe8052b20b7bd3f6ed69ee2abc6d9fcee`; it supersedes the merged PR 4776 and adds the 0.1.28 record newest-first; release tag `the_bumblezone-0.1.28` asset `the_bumblezone.hmod` 208,183 B, digest `sha256:6aa90e7d72644071298fd291492beac5ee9518fa7697ffca7c36bc006eb13798` on AdLf0208/the_bumblezone). `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.28` passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.28.txt`):

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.28` (PR 4793, https://github.com/horizon-rust/horizon-mods/pull/4793):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.28 build=01237a1a-ce82-444d-86ba-8f5606d83ad6 trigger=push_event outcome=success version_id=2edfc250-413f-4865-ad20-be1ec0711e77 sha256=6aa90e7d72644071298fd291492beac5ee9518fa7697ffca7c36bc006eb13798 size=208183
BUILD_UUID=01237a1a-ce82-444d-86ba-8f5606d83ad6
VERSION_ID=2edfc250-413f-4865-ad20-be1ec0711e77
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.28 sha256=6aa90e7d72644071298fd291492beac5ee9518fa7697ffca7c36bc006eb13798 size_bytes=208183
EXIT:0

## Next slice

**Family:** the jar's next custom feature type the port can carry: `the_bumblezone:honey_crystals_feature` (configured feature `{"exposed": false}`, placed in step 6 of crystal_canyon as `honey_crystals_common` (count 4) and `honey_crystals_super_common` (the exposed variant `honey_crystals_exposed_feature`, count 25 + count 200 + in_square + height_range + biome), hive_pillar `honey_crystals_uncommon` (count 2), hive_wall `honey_crystals_common`, and howling_constructs/pollinated_fields/pollinated_pillar/sugar_water_floor `honey_crystals_rare` (count 1), all through the custom placement modifier `the_bumblezone:random_3d_underground_chunk_placement` + `minecraft:biome`), registering the data-only `the_bumblezone:honey_crystal` block; re-derive the exact configured/placed JSON and the modifier/feature bodies at the gate from the 7.17.3 jar (`HoneyCrystalFeature.class`, `HoneyCrystalFeatureConfig.class`, the `random_3d_underground_chunk_placement` class and the `honey_crystal` block properties).

**Gap line:** the coverage rows `biome carvers / configured features` and `configured / placed features` (10 of the jar's 23 custom configured types carried; `honey_crystals_feature` needs its `honey_crystal` block and the uncarried `random_3d_underground_chunk_placement` placement modifier) and the `Gaps / blocked symbols` bullet `blocked(feature-type-not-implemented)`.

**Tier fit:** `deep` (worldgen) — the same feature-type + configured/placed feature shape proved in 0.1.17/0.1.20-0.1.28, now a third custom `PlacementModifierType` plus a data-only block and a feature body writing it, with an independent oracle and zero jar bytes.

**Concrete `ctl` assertion:** find a biome chunk the jar places `honey_crystals_*` in with `ctl chat "/the_bumblezone dimension <x> 0 <z> 20261105"`, force-load it and before any `/place feature` probe an oracle-derived `honey_crystal` cell with `ctl command "execute in the_bumblezone:the_bumblezone if block <x> <y> <z> the_bumblezone:honey_crystal[<property>=...] run say BZ_HONEY_CRYSTAL"` (plus a differential cell that stays untouched), assert `ctl chat "/the_bumblezone features <biome>"` prints `carried the_bumblezone:honey_crystals_common (step 6)` / `carried the_bumblezone:honey_crystals_rare (step 6)` (and `honey_crystals_uncommon`/`honey_crystals_super_common` in their biomes), the unmodded control refuses the dimension and the block (`Unknown dimension` / `Unknown block type 'the_bumblezone:honey_crystal'`), and `SELFTEST=1` (inverted: the cell is not honey_crystal) ends `EXIT:1`; a `SHOT_GATE=PASS` frame shows the sentinel.


## Slice 0.1.29 - the eleventh custom feature type: honey_crystals_feature and the random_3d_underground_chunk_placement placement modifier

**Family:** the jar's eleventh custom feature type the port can place today,
`the_bumblezone:honey_crystals_feature`: its two configured features
`honey_crystals_feature` (`{"exposed": false}`) and
`honey_crystals_exposed_feature` (`{"exposed": true}`) and four placed
features in step 6 of seven biomes — `honey_crystals_common` (count 4),
`honey_crystals_uncommon` (count 2) and `honey_crystals_rare` (count 1) through
the third custom `PlacementModifierType`
`the_bumblezone:random_3d_underground_chunk_placement` + `minecraft:biome`, and
`honey_crystals_super_common` through the vanilla `minecraft:count` 25 /
`minecraft:count` 200 / `minecraft:in_square` / `minecraft:height_range`
uniform `above_bottom 20 .. below_top 10` / `minecraft:biome` chain — plus the
data-only `the_bumblezone:honey_crystal` block.

**Gap line:** the coverage rows `biome carvers / configured features` and
`configured / placed features`, and the `Gaps / blocked symbols` bullet
`blocked(feature-type-not-implemented)`. The measured contract has 23 custom
configured types; 11 are now carried and **12 remain uncarried**.

**Artefact re-derivation (the 7.17.3 jar wins):**
- `configured_feature/honey_crystals_feature.json`: `{"config": {"exposed":
  false}, "type": "the_bumblezone:honey_crystals_feature"}`;
  `honey_crystals_exposed_feature.json` the same with `exposed: true`.
- `placed_feature/honey_crystals_common.json`: `the_bumblezone:random_3d_underground_chunk_placement`
  count 4 then `minecraft:biome`; `_uncommon` count 2; `_rare` count 1 (all
  naming `the_bumblezone:honey_crystals_feature`). `_super_common`:
  `minecraft:count` 25, `minecraft:count` 200, `minecraft:in_square`,
  `minecraft:height_range` uniform `min_inclusive {"above_bottom": 20}` /
  `max_inclusive {"below_top": 10}`, `minecraft:biome`, naming
  `the_bumblezone:honey_crystals_exposed_feature`.
- Biome step 6: `crystal_canyon` names `honey_crystals_super_common` and
  `honey_crystals_common` (after the uncarried `giant_honey_crystals`),
  `hive_pillar` `honey_crystals_uncommon`, `hive_wall` `honey_crystals_common`,
  and `howling_constructs`, `pollinated_fields`, `pollinated_pillar` and
  `sugar_water_floor` `honey_crystals_rare` (all after the uncarried
  `giant_honey_crystals_cave`). That is **seven** biomes, not the brief's
  paraphrase "eight"; the artefact wins.
- `HoneyCrystalFeature.class` bytecode and matching source: the origin gate is
  `state.block == CAVE_AIR || (config.exposed && state.isAir() &&
  !state.is(BzTags.AIR_LIKE)) || (water fluid && collision shape empty)`; when
  not exposed, all six cells ±7 blocks away must not be `minecraft:air`; then
  in `Direction.values()` order (DOWN, UP, NORTH, SOUTH, WEST, EAST) the first
  direction whose support block (one step opposite the facing) offers a full
  sturdy face inside the origin's chunk writes
  `honey_crystal[facing=<direction>,waterlogged=<origin is water>]` with flags
  3 (`NEIGHBORS | CLIENTS`) and returns true; a sturdy support outside the
  chunk refuses the placement.
- `Random3DUndergroundChunkPlacement.class`: a `RepeatingPlacement` whose
  `count` is an `IntProvider` `0..100000`; `getPositions` runs `count + 1`
  clusters (`chunkNum <= count`), each trying 8 times
  `pos.move(nextInt(4) + 8, nextInt(253) + 1, nextInt(4) + 8)` from
  `(origin.x, 0, origin.z)` for a `minecraft:cave_air` or water block, resets
  to `(origin.x, centre_y, origin.z)`, then adds 181 (`0..=180`) positions from
  `pos.offset(nextInt(16), nextInt(16), nextInt(16))` where the bytecode passes
  the draws as `(first, third, second)` — the port's pure rule
  `runtime::random_3d_underground_offset` returns `[first, third, second]`.
- `HoneyCrystal.class`: `Properties.of().mapColor(TERRACOTTA_YELLOW)
  .instrument(HAT).lightLevel(s -> 1).strength(0.3f, 0.3f)
  .sound(BzSounds.HONEY_CRYSTALS_TYPE).noOcclusion()
  .pushReaction(DESTROY)`; states `WATERLOGGED` boolean + `FACING` six
  directions, default `facing=up, waterlogged=false`; the six facing AABBs are
  `down [0,0.0625,0,1,1,1]`, `up [0,0,0,1,0.9375,1]`, `north
  [0,0,0.0625,1,1,1]`, `south [0,0,0,1,1,0.9375]`, `west [0.0625,0,0,1,1,1]`,
  `east [0,0,0,0.9375,1,1]`; `asItem()` returns the uncarried
  `honey_crystal_shards` and `getCloneItemStack` the `honey_crystal` item.

**Pin:** Horizon `0632bb989214233e82d837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.29**).

**Carry / contract (values only, zero jar bytes):**
- `tools/feature_contract.py --check` -> `OK 9 biomes / 57 feature types / 172
  entries / carvers 0 / block tags 2 (34 values)` (the contract already carried
  the honey crystals placed/config values; no change needed).
- `tools/gen_feature_data.py` (`CARRIED` now twenty placed ids) writes our own
  `worldgen/feature/honey_crystals_feature.json` and
  `honey_crystals_exposed_feature.json` and `worldgen/placed_feature/
  honey_crystals_{common,uncommon,rare,super_common}.json` into both data
  roots; `--check` -> `OK src/feature_data.rs, 66 worldgen files and 2 block
  tag file(s) match the contract`.
- `tools/gen_biomes.py` puts the four placed ids into step 6 of the seven
  biomes in jar order; `--check` -> `OK 9 biome files match the generator in
  both data roots (28331 bytes)`. The step-6 feature order (the pin's
  `build_features_per_step`) becomes `honey_crystals_rare` 0,
  `honey_crystals_uncommon` 1, `honey_crystals_super_common` 2,
  `honey_crystals_common` 3, `sticky_honey_residue_feature` 4,
  `sticky_honey_residue_common_ceiling` 5,
  `sticky_honey_residue_common_floor` 6, `sticky_honey_residue_common` 7 (the
  jar's order has honey crystals before sticky residues; the sticky feature's
  index shifts from 0 to 4, so its pinned chunk moves to (-63,9) where the
  index-4 rarity roll 0.096 passes and it places 22 cells).
- `tools/carry.py` allow-lists `honey_crystals_feature.json` and
  `honey_crystals_exposed_feature.json` (`--check` -> `OK snapshot/jar agree on
  23 keys; ids in src/runtime.rs; blocked families absent`).
- New block declaration `data/the_bumblezone/horizon/block/honey_crystal.json`
  (values above; template `minecraft:honeycomb_block`, push reaction `POPPED`,
  the jar's six shapes). `tools/surface_contract.py --check` stays green;
  `tools/check_provenance.py` reports **0** jar-derived asset bytes (188 tree
  candidates, 844,849 B; package 185 entries, 217,476 B, 0 packaged art files).

**Change (product):**
- `src/runtime.rs` gains `RANDOM_3D_UNDERGROUND_COUNT_MAX` (100000),
  `RANDOM_3D_UNDERGROUND_CENTRE_ATTEMPTS` (8), `_CENTRE_SPREAD` (4),
  `_CENTRE_OFFSET` (8), `_Y_BOUND` (253), `_Y_OFFSET` (1), `_SPREAD` (16),
  `_MAX_OFFSET` (180), `HONEY_CRYSTAL_CHECK_DISTANCE` (7), the pure rules
  `random_3d_underground_offset(first, second, third) -> [first, third, second]`
  and `honey_crystal_origin_allowed(is_cave_air, exposed, is_air, is_water)`;
  `CARRIED_TYPES` names all eleven carried types.
- `src/lib.rs` adds `BzHoneyCrystalsFeature` implementing `mod_api::FeatureType`
  with `honey_crystals_schema()` (`exposed` required Bool): origin gate, the
  six ±7 `minecraft:air` checks when not exposed, the DOWN/UP/NORTH/SOUTH/WEST/
  EAST sturdy-support search via `is_face_sturdy(..., SupportType::Full)`, the
  same-chunk support check, `state_with(crystal, [facing, waterlogged])` and
  `set_block(..., NEIGHBORS | CLIENTS)`; and
  `BzRandom3DUndergroundChunkPlacement` implementing
  `mod_api::PlacementModifierType` with `random_3d_underground_schema()`
  (`count` 0..100000 Int) and the `count + 1` clusters / 8 centre attempts /
  181 swapped-offset positions. Both are registered through
  `register_feature_type("honey_crystals_feature", ...)` and
  `register_placement_modifier_type("random_3d_underground_chunk_placement",
  ...)`; the water branch uses the shared `state_is_water` helper
  (`minecraft:water` or `waterlogged=true`).
- `tools/honey_crystals_oracle.py` (new) independently re-derives the contract,
  the authored files, the block declaration, chunk (-63,6) and chunk (-15,0):
  `--selftest` -> `SELFTEST OK: honey_crystals_feature carries the exposed
  false/true configs, the random_3d_underground count 4/2/1 + biome chains and
  the super_common count 25 + count 200 + in_square + height_range
  above_bottom 20..below_top 10 chain in seven biomes' step 6; ... chunk (-63,
  6) feature seed 4690791428644435649 centres [43, 43] emits 362 positions and
  places 1 honey_crystal at (-1004, 43, 109) honey_crystal:facing=down,
  waterlogged=false on minecraft:honeycomb_block, the emitted cell (-1008, 44,
  107) stays cave_air (sturdy west support, air seven above), and the step-6
  sticky residue index 4 rarity 0.8968343138694763 fails; chunk (-15, 0)
  super_common emits 5000 positions, filters 209 to crystal_canyon and places 2
  crystals without touching the web_bridge or wax-roads pinned cells`;
  `--check-e2e tools/e2e.sh` -> `E2E ORACLE CHECK OK: 1 honey_crystal cell at
  chunk (-63, 6) seed 20261105 (step 6 index 0, centres [43, 43], 362 emitted
  positions) matches the pinned e2e cells`. `tools/sticky_residue_oracle.py`
  was updated to chunk (-63,9), index 4, 22 cells and the 6-carried readout;
  the other oracles' readout strings and step-6 order checks were updated.
- `tools/e2e.sh` adds the honey-crystals leg in the already force-loaded
  pollinated_fields chunk (-63,6): the pinned crystal cell `(-1004,43,109)`
  `honey_crystal[facing=down,waterlogged=false]`, facing=up negative probe,
  cave_air negative probe, the emitted differential `(-1008,44,107)` staying
  cave_air, the pollinated_fields and crystal_canyon readout assertions, the
  `BZ_HONEY_CRYSTAL_SUMMARY chunk -63,6 cell yes face yes diff-air yes` frame,
  the control probe (`Unknown block type 'the_bumblezone:honey_crystal'`) and
  the inverted SELFTEST claims; the sticky residue leg force-loads chunk
  (-63,9) and probes `(-1000,197,154)` `[up=true,north=true,west=true]` and the
  differential `(-1000,195,156)` air. Version **0.1.29** in `horizon-mod.toml`
  and `Cargo.toml`; `README.md` and `PROVENANCE.md` updated.

**Red first:** run **53260645952** (`unit-test-red-029.log`, sengi,
`test/github-actions-the_bumblezone` at `c670490`): fmt `EXIT:0`; unit
`test result: FAILED. 61 passed; 3 failed` —
`the_carried_types_are_referenced_by_the_biomes` (left 10, right 11),
`the_features_readout_prints_the_jar_lists` and
`the_honey_crystals_feature_rule_follows_the_jars_rule` (`not yet implemented:
honey_crystals slice`) — `EXIT:101`; e2e skipped by `needs: ladder`.
**Intermediate hosted runs (recorded honestly, not the TDD red or green):**
53260191459 (fmt `EXIT:1`, one rustfmt hunk in `runtime.rs`; e2e skipped);
53264805626 (fmt `EXIT:1`, three rustfmt hunks in `lib.rs`; e2e skipped);
53265437012 (green ladder + e2e, package 217,476 B sha
`9f77cef01d776e1085231815071e1f915cf604d6ff7e058dc5e296a587433beb`,
`SHOT_GATE=PASS frames=41`, but the new honey summary line printed
`BZ_HONEY_CRYSTAL_SUMMARY chunk -62,6` because `-1000 / 16` truncates toward
zero in bash; fixed to `cell_x >> 4` / `cell_z >> 4` and the sticky/honey
summary screenshots wait 5 s, then re-run; its 41 PNGs were swept into
`SCREENSHOT-HASHES.txt` as residual text).

**Green:** hosted run **53267394597**, branch
`test/github-actions-the_bumblezone` at
`333d3547cbd8b3e5577f756dade6e95d04050ec7` (workflow_dispatch,
`ROUTE_DECISION backend=sengi kind=full run=53267394597
runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit `test result: ok.
64 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**;
package **two builds byte-identical** (`BUILD_CMP=identical`), **217,476 B**,
SHA-256 `9f77cef01d776e1085231815071e1f915cf604d6ff7e058dc5e296a587433beb`;
`package-check.log` reads `the_bumblezone 0.1.29 (native-mod, format
native-1/0632bb989214233e82d837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 217476 bytes, SHA-256 9f77cef01d776e1085231815071e1f915cf604d6ff7e058dc5e296a587433beb,
unsigned` `CHECK_EXIT=0`; `package-fits.log` reads `0632bb9  made for`
`FITS_EXIT=0`; `native-build.log` reads `native-0632bb9-2fe76611e905 built
and selected for its instance.` `EXIT:0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=41`). E2E
`PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.
`verify-sdk-package.py the_bumblezone` -> **1/1** (package matches the tree;
runtime byte-identical `44c9f5f8b89e`; 64 tests; 0 clippy warnings).

**In-game lines (mirrored `e2e-human.log` of run 53267394597):**
- `E2E ORACLE CHECK OK: 1 honey_crystal cell at chunk (-63, 6) seed 20261105 (step 6 index 0, centres [43, 43], 362 emitted positions) matches the pinned e2e cells`; `E2E ORACLE CHECK OK: 22 sticky_honey_residue cells at chunk (-63, 9) seed 20261105 (step 6, clusters y [187, 179]) match the pinned e2e cells`.
- `honey crystal cell [-1004 43 109]: {"chat":["[Player48223] BZ_HONEY_CRYSTAL"],"ok":true}`; `honey crystal facing cell [-1004 43 109]: ... BZ_HONEY_CRYSTAL_FACE`; `honey crystal facing negative probe [-1004 43 109]: {"chat":[],"ok":true}`; `honey crystal cave_air probe [-1004 43 109]: {"chat":[],"ok":true}`; `honey crystal differential cell [-1008 44 107]: {"chat":[],"ok":true}`; `honey crystal differential air cell [-1008 44 107]: {"chat":["[Player48223] BZ_HONEY_CRYSTAL_DIFF_AIR"],"ok":true}`.
- readouts: `reply: the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; carvers 0; 19 placed ids -> 13 types (6 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_caves (step 0); carried the_bumblezone:pollinated_surface_thin (step 4); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:honey_crystals_rare (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6)`; crystal_canyon `22 entries ... 14 types (8 carried); ... carried the_bumblezone:honey_crystals_super_common (step 6); carried the_bumblezone:honey_crystals_common (step 6); ...`; hive_pillar `17 entries ... 14 types (6 carried); ... carried the_bumblezone:honey_crystals_uncommon (step 6); ...`; hive_wall `6 carried` with `honey_crystals_common (step 6)`; howling_constructs `27 entries ... 14 types (7 carried); ... carried the_bumblezone:honey_crystals_rare (step 6); ...`; pollinated_pillar `14 entries ... 13 types (6 carried); ... honey_crystals_rare (step 6)`; sugar_water_floor `22 entries ... 14 types (6 carried); ... honey_crystals_rare (step 6)`.
- sticky: `sticky residue cell [-1000 197 154]: ... BZ_STICKY_RESIDUE`; `sticky residue face cell [-1000 197 154]: ... BZ_STICKY_RESIDUE_FACE`; `sticky residue face negative probe [-1000 197 154]: {"chat":[],"ok":true}`; `sticky residue differential cell [-1000 195 156]: {"chat":[],"ok":true}`; `sticky residue differential air cell [-1000 195 156]: ... BZ_STICKY_RESIDUE_DIFF_AIR`.
- control: `control honey crystal probe: {"chat":["Unknown block type 'the_bumblezone:honey_crystal'","...04 43 109 the_bumblezone:honey_crystal[facing=down] run say BZ_HONEY_CRYSTAL_CONTROL<--[HERE]"],"ok":true}`; `SELFTEST=1`: `SELFTEST: the honey crystal cell was honey_crystal, not air`; `SELFTEST: the differential cell stayed cave_air, not honey_crystal`; `SELFTEST: the crystal_canyon readout carried honey_crystals_super_common in step 6`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.
- the exported frames `honey-crystal-baseline.png` / `honey-crystal-chat.png` show the crystal_canyon 8-carried readout naming `carried the_bumblezone:honey_crystals_super_common (step 6); carried the_bumblezone:honey_crystals_common (step 6)` and `BZ_HONEY_CRYSTAL_SUMMARY chunk -63,6 cell yes face yes diff-air yes`; `sticky-residue-baseline.png` / `sticky-residue-chat.png` show the pollinated_fields 6-carried readout naming `carried the_bumblezone:honey_crystals_rare (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6)` and `BZ_STICKY_RESIDUE_SUMMARY chunk -63,9 cell yes face yes diff-air yes`; the other 37 frames agree with their parsed assertions (the known chat-HUD lag on ship/structure/maze and wax-chat recorded, not hidden).

**Coverage / gaps / upstream defects:** coverage rows `biome carvers /
configured features` and `configured / placed features` updated for 0.1.29,
plus a new `the_bumblezone:honey_crystal` block row and a new
`the_bumblezone:random_3d_underground_chunk_placement` placement-modifier row;
`Gaps / blocked symbols` records 11 carried of 23 custom configured types and 12
remaining uncarried. No new upstream defect; recorded deviations: (1) the jar's
water-origin branch (`FluidTags.WATER` with an empty collision shape) is
approximated by the `minecraft:water` block or a `waterlogged=true` state
because `FeatureContext` and `PlacementModifierContext` expose no fluid query
at this pin, and the carried terrain places no fluids; (2) the jar's `AIR_LIKE`
tag holds only the uncarried `windy_air`/`heavy_air`, so `is_air` is the
carried air test; (3) the `random_3d_underground_chunk_placement` schema
accepts the carried constant-integer `count` shape (the jar's `IntProvider`
allows provider objects, unused by carried configs); (4) the block's custom
`BzSounds.HONEY_CRYSTALS_TYPE` sound is not carried, so the template
honeycomb_block sound is used; (5) the block's own item is registered as
`the_bumblezone:honey_crystal` while the jar's `asItem()` returns the uncarried
`honey_crystal_shards` (its `getCloneItemStack` is the `honey_crystal` item);
(6) the jar's step-6 order puts honey crystals before the sticky residue
features, so the sticky feature's index shifts from 0 to 4; its old pinned
chunk (-63,6) now fails the index-4 rarity roll (0.8968), so the sticky residue
e2e leg moved to chunk (-63,9) where it places 22 cells (pinned
`(-1000,197,154)` and differential `(-1000,195,156)`); (7) the brief's "eight
biomes" was a paraphrase — the jar names `honey_crystals_*` in seven biomes'
step 6. `check_provenance.py`: 0 jar-derived asset bytes.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 41 frame(s), sha256 3a3923ea042a8d0cad758c7886087984a28b88c14acc2c378b89bcfe2f620c2d f58ba29143bc909640251159c2af839b4bb4b632b70ec71a7a141dde87f3df37 4c1a4f0fdf262cb48d797f39a641c40c717df1e3aa68211c579b60e695a6f0e4 bff8ceb1f533fdb1c732c827debd6a728bba513be6cb2767658d5d67b59b1c47 77a0e3ff3fcd97571274319231461aa2749490321de55b0f4016a302fdf475a8 f7126ba1152cc2db61c31cbf1c44f89c3337c7983574a0bc4e8dce86ea46a49d 360e405842f5d79bab21c2e57a0ef6a39147d852e7fe3424240a361a8096b657 7768ebcb373e100d513f5e396edafb0a100c96cdfb0da3b03413b739b40d9ba2 400d904bb31a5b97f71495fd62dc9d5c1feedaff90664f38094e9ce4790470ea cceba644c3c02ab00c67fcf243480b5e8c06c249603bd3cfc888723dd10c92b0 905b8dfb719749031a64adf1dda39216240e00d51f8cdcf4312382d7181056e9 e3595a64984a0262b0aad591bc043524f78bfaf5068b54d915ad5086a9067013 5c299af8fafc2c3b1dff49c8d5ad0089901e76586cf6d67e8e5031620a3908d9 c5d243fe74135d3b83f2c2248795a93cc8111aaac1df19b04ac1e116cf9295e8 c6eb5acb3885c55406421b30b9f07b28ac58323de88b255db3dd541a889f8aee 8f0c71f0e741fec7b19363f0f05282c455e05bf487b568ea080b31b7373927e3 599d7589e5e67dc9363ce4c0213232fac699f9ae6c4575c492d6f0803fe23d3b 75c276d4ce666068636de58e193ba71f13f058df2864463b5d585cdd7293857e 12c3025a8dc4408df1d06a6d3b2c629092b6334819e75b6ab9e3c5461faa9737 57029b5dfa0389486131caabbccfde0c6f985748923d4e9679b7a51d3cf9dfd2 d8ef5669d2175556fe0e509904fa13a59132cef502e024c91842222e613e5fba 92509d9e4a6b18cf81b101e219c384285dbbbced2ef76617eafcf227a77c7b0e f440aeb23247ebd96c654e67f55ef03562a86d2126ada43b9a73b7532b0f1f8e 217515d7407d57e08d0d3c7312f4adfa8e60dcdd833a6b983b807f25cbbac4f8 8d28f92ee577a62dffa5fff6a2bb77d2965d4f109dfe6670917d7ee0cc68224b eb8dffb175a07b932b2452a3c8af4d869ef76adb77bb621be57abc92be7824ae 044a6977f62fb88a56c1500896689f0f1fd4e85aa9bd317a0e010a8a48a5321e 3043e22b98ad2bcb8bbba562a448e5e65e2fda8ed6c6f9659974ac8b6f3a998c a7f19017e6d1f4b50342eba6c449cb7bdcee537362b902776d1ca94a8d9c3149 6a7555865f2b9be09bef8908b20d5c7ec036146e28e55880b61d4bcb787026b1 bb19f66ea32232367e114167a9cc1a118fb199a4628a74fa4630a41f5527f516 59b54728f96d482c409cb78c8b7f4ccf24a5b272a9fa7f6f8357bdd8f9739f23 79c3b5626a9591cf40882eb7deeb4ce32e57521c54bd64501e68fa75fd5f18dc 501e1bf0d9ae417abd93e65faf97b03a90e2bc804e48df949d8ed336426ed0c6 af0ef8d4fc4788130288b0bb1793d4958e6b34f5725699f6b587ed96071229fa 2f19748e4cd0fddd0744fd1f507c9a9f3f175502ec13f6dadd563d05403c3e39 814adeccfc486f83edac8866d38a7f198cc5a73a85d37528b5c42a36fe688fd6 02e1c86148bd6682afdf6c2ace30bbd82b7fde5bb605c70102143b122a5df4a3 6f4c177724caadd541866527b194e0147068ee6776996b5679d7c0306e0e7fc3 7a8e9b2ebf85b420d3830651f213f132fa90457e8b2fd63b2d800f4026e180c9 981ddfb3f75e6b8680fe1ce1393394d6aabd95943fc391d661d2961e90eaf4c4, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53267394597.txt and shots-53267394597/shots-manifest.txt; the two new 0.1.29 honey-crystal frames show the crystal_canyon readout with 8 carried including honey_crystals_super_common/common step 6 and BZ_HONEY_CRYSTAL_SUMMARY chunk -63,6 cell yes face yes diff-air yes; the sticky-residue frames show the pollinated_fields 6-carried readout with honey_crystals_rare step 6 and BZ_STICKY_RESIDUE_SUMMARY chunk -63,9 cell yes face yes diff-air yes; the web-bridge/waxstone/pollen/pollen-caves/glister/web-ceiling frames show the updated 8/7/6/6/5/5-carried readouts and their summaries; the other frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze and wax-chat recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53267394597 runner_label=sengi-basic-4-ubuntu-2404; workflow_dispatch run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at 333d3547; the TDD red 53260645952 and intermediates 53260191459, 53264805626, 53265437012 were sengi runs on the same branch); single backend: no other backend tried

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.29.txt` names the exact digest and hosted proof; PR 4793 (`Update the_bumblezone 0.1.28`) was verified **MERGED** (mergedAt `2027-01-02T05:56:45Z`) with no open PR for the id (`[]`) and `main` entry blob `b1d6b81c72a73b98ae9895fdad27738b184398e1` carrying 0.1.28 newest-first before publishing, so publish opened a **fresh PR 4807** off `main` (`Update the_bumblezone 0.1.29`, https://github.com/horizon-rust/horizon-mods/pull/4807, **OPEN**, branch `submit/the_bumblezone-0.1.29`, head `984ca34b1120017c41b8797dd5b9aac3862c3e09`, branch entry blob `5d24bdef018d3d23c95e3a62a150cffb0fa793d3` with versions `['0.1.29', '0.1.28', '0.1.27', ...]` newest-first; it supersedes the merged PR 4793; release tag `the_bumblezone-0.1.29` asset `the_bumblezone.hmod` 217,476 B, digest `sha256:9f77cef01d776e1085231815071e1f915cf604d6ff7e058dc5e296a587433beb` on AdLf0208/the_bumblezone). `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.29` passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.29.txt`):

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.29` (PR 4807, https://github.com/horizon-rust/horizon-mods/pull/4807):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.29 build=1e75c4b0-1762-49c7-a934-af186a98181f trigger=push_event outcome=success version_id=b11a1038-d20c-4877-b75e-9f64ba062d8f sha256=9f77cef01d776e1085231815071e1f915cf604d6ff7e058dc5e296a587433beb size=217476
BUILD_UUID=1e75c4b0-1762-49c7-a934-af186a98181f
VERSION_ID=b11a1038-d20c-4877-b75e-9f64ba062d8f
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.29 sha256=9f77cef01d776e1085231815071e1f915cf604d6ff7e058dc5e296a587433beb size_bytes=217476
EXIT:0

## Next slice

**Family:** the carried blocks' recipe and loot family: carry the subset of the jar's 181 `data/the_bumblezone/recipe/**/*.json` files whose ingredients and results are carried block items (the block declarations register `the_bumblezone:sticky_honey_residue`, `honey_web`, `redstone_honey_web`, `carvable_wax`, `pile_of_pollen`, `honey_crystal`, `glistering_honey_crystal`, `sugar_infused_stone`/`cobblestone`, `beehive_beeswax`, `porous_honeycomb_block`, `filled_porous_honeycomb_block`) or vanilla items, e.g. `honey_web` (shaped 3 `sticky_honey_residue` -> `honey_web`), `redstone_honey_web/from_honey_web` (shapeless `honey_web` + `minecraft:redstone` -> `redstone_honey_web`), `carvable_wax/from_honeycomb` and the smelting recipes that only name carried blocks, authored as 26.3 recipe JSON in both data roots and checked by a new `tools/recipe_contract.py`; recipes needing unported items (`honey_crystal_shards`, `pollen_puff`, `sugar_water_bucket`, ...) are recorded as `blocked(unported-item)` rather than faked.

**Gap line:** the coverage row `structures (33 of 33 carried), recipes, loot, advancements, songs, custom data` ("204 recipes, 173 loot tables, 162 advancements, songs and custom data remain later slices; no fake data") and `Gaps / blocked symbols`; no carried recipe or loot table exists yet.

**Tier fit:** `deep` (worldgen/dimension port with data-tier content) — carried-over authored data with a fail-capable in-game crafting assertion, no new Java algorithm; the same zero-jar-byte contract tools and oracle discipline as 0.1.17-0.1.29.

**Concrete `ctl` assertion:** in a creative world (`tools/e2e.sh`, `--offscreen`), give 3 `the_bumblezone:sticky_honey_residue` and open a crafting table (`ctl menu` / `click-slot` to place the three in a vertical column) and assert the crafted `the_bumblezone:honey_web` result slot id/count is 1 and the three ingredients were consumed; then craft `the_bumblezone:redstone_honey_web` from one `the_bumblezone:honey_web` + one `minecraft:redstone` in the same menu and assert the result id/count; the unmodded control refuses `give the_bumblezone:sticky_honey_residue` (`Unknown item`), and `SELFTEST=1` (inverted: the recipe result is not `honey_web`) ends `EXIT:1`; a `SHOT_GATE=PASS` frame shows the crafted item in the inventory.

## Slice 0.1.30 - the carried blocks' recipe family

**Family:** the jar's carried-block recipe family: of the jar's 181
`data/the_bumblezone/recipe/**/*.json` files, the ten whose ingredients and
result are carried block items or vanilla items are authored as 26.3 recipe
JSON in both data roots - `honey_web.json` (shaped 3
`the_bumblezone:sticky_honey_residue` -> 1 `the_bumblezone:honey_web`),
`redstone_honey_web/from_honey_web.json` (shapeless `the_bumblezone:honey_web`
+ `minecraft:redstone` -> 1 `the_bumblezone:redstone_honey_web`),
`carvable_wax/from_honeycomb.json` (9 `minecraft:honeycomb` -> 1
`the_bumblezone:carvable_wax`), `beehive_beeswax_to_bee_nest.json` (8
`the_bumblezone:beehive_beeswax` around 1 `minecraft:honeycomb` -> 1
`minecraft:bee_nest`), `carvable_wax/from_smelting_beehive_beeswax.json`
(smelting `beehive_beeswax` -> `carvable_wax` x1, 160t, 0.08xp),
`cobblestone_smelting_sugar_infused_cobblestone.json` (smelting
`sugar_infused_cobblestone` -> `minecraft:cobblestone` x1, 50t, 0.05xp),
`stone_smelting_sugar_infused_stone.json` (smelting `sugar_infused_stone` ->
`minecraft:stone` x1, 50t, 0.05xp), and the three
`the_bumblezone:itemstack_smelting_recipe` recipes translated to
`minecraft:smelting` with their result count:
`sticky_honey_residue/from_smelting_glistering_honey_crystal.json` (x9, 1000t,
6.0xp), `sticky_honey_residue/from_smelting_honey_block.json` (x6, 520t,
4.0xp) and `sticky_honey_residue/from_smelting_honey_crystal.json` (x4, 420t,
3.7xp). The other 171 recipes name an unported item or tag and are recorded
`blocked(unported-item)` with their missing ids in `tools/recipe_contract.json`
rather than faked.

**Gap line:** the coverage row `structures (33 of 33 carried), recipes, loot,
advancements, songs, custom data` and `Gaps / blocked symbols`; no carried
recipe existed before this slice.

**Artefact re-derivation (the 7.17.3 jar wins):**
- `data/the_bumblezone/recipe/**` has 181 files: 113
  `minecraft:crafting_shaped`, 44 `minecraft:crafting_shapeless`, 6
  `the_bumblezone:container_shapeless_recipe_bz`, 6 `minecraft:stonecutting`,
  4 `minecraft:smelting`, 4 `the_bumblezone:itemstack_smelting_recipe`, 2
  `the_bumblezone:nbt_keeping_shapeless_recipe`, 2
  `the_bumblezone:potion_candle_recipe`.
- Carried block items: the 13 block declarations under
  `data/the_bumblezone/horizon/block/` (beehive_beeswax, carvable_wax,
  filled_porous_honeycomb_block, glistering_honey_crystal, honey_crystal,
  honey_web, pile_of_pollen, pile_of_pollen_suspicious,
  porous_honeycomb_block, redstone_honey_web, sticky_honey_residue,
  sugar_infused_cobblestone, sugar_infused_stone).
- `the_bumblezone:itemstack_smelting_recipe` (`ItemStackSmeltingRecipe.java`
  in the upstream source) extends vanilla `SmeltingRecipe` and reads its
  result as an `ItemStack.CODEC` (`result` with `count`); 26.4.1's
  `minecraft:smelting` reads `ItemStackTemplate` with `count` 1..=99
  (`horizon-client/src/crafting.rs` `Template::parse`/`template_count`, cooking
  parse), so the three carried ones translate faithfully to
  `minecraft:smelting` with the same count, experience and cookingtime.
- Upstream inconsistency recorded: `sticky_honey_residue/from_smelting_honey_crystal_shield.json`
  writes `"Count": 5` where the item-stack codec reads `"count"`; the recipe is
  blocked on the unported `honey_crystal_shield` and is not carried; when the
  shield is carried the port must write `count: 5`.

**Pin:** Horizon `0632bb989214233e82d837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.30**).

**Carry / contract (values only, zero jar bytes):**
- `tools/recipe_contract.py` reads the jar's 181 recipe files, derives the
  carried/blocked split and the authored 26.3 recipe objects, and writes
  `tools/recipe_contract.json` (`--check` -> `OK    181 recipes: 10 carried,
  171 blocked`).
- `tools/gen_recipe_data.py` writes the 10 authored recipe JSONs into both
  data roots (`data/the_bumblezone/recipe/**` and
  `data/the_bumblezone/worldgen_pack/data/the_bumblezone/recipe/**`) and
  compiles `src/recipe_data.rs` (`CarriedRecipe` rows, `TOTAL_RECIPES = 181`,
  `BLOCKED_RECIPES = 171`); `--check` -> `OK    src/recipe_data.rs and 20
  recipe files (10 carried x 2 data roots) match the contract; 171
  blocked(unported-item) of 181` (the e2e also runs this gate).
- `tools/carry.py` allow-lists the 10 carried recipe paths in both roots
  (`--check` -> `OK    snapshot/jar agree on 23 keys; ids in src/runtime.rs;
  blocked families absent`); `tools/check_provenance.py` reports **0**
  jar-derived asset bytes (210 tree candidates, 916,077 B; package 206 entries,
  229,090 B, 0 packaged art files).
- The other contract tools stay green (`feature_contract.py`,
  `gen_feature_data.py`, `gen_biomes.py`, `biome_contract.py`,
  `spawner_contract.py`, `gen_spawner_data.py`, `attribute_contract.py`,
  `gen_attribute_data.py`, `gen_biome_tags.py`, `structure_contract.py`,
  `gen_structure_data.py`, `surface_contract.py`).

**Change (product):**
- `src/runtime.rs` gains `carried_recipes()` (the compiled `CARRIED_RECIPES`
  rows) and `recipes_line()` (header `the_bumblezone recipes: 10 carried of
  181; 171 blocked(unported-item)` plus each carried recipe's path -> result
  xcount (kind [cookingtime t experience xp])).
- `src/lib.rs` registers the `the_bumblezone recipes` usage and answers it in
  `run_command` with `runtime::recipes_line()`.
- `tools/craft_check.py` (new) crafts the four crafting recipes in a real
  crafting table (slots 100-108, result 200) with three pattern/ingredient
  controls, chains the crafted `honey_web` + redstone into
  `redstone_honey_web` in the same menu, and smelts the six smelting recipes
  in a real furnace (slot 0 input, 1 fuel, 2 output) at each jar cookingtime
  (input still there/output empty before the cookingtime, exact result count
  after, stick control empty); the platform floats in the Overworld sky at
  (0..8, 240, 0..8) above terrain and aquifers and the player stays creative
  until it is confirmed, then survival for the crafting. `tools/e2e.sh` adds
  the `gen_recipe_data.py --check` gate, the `/the_bumblezone recipes` readout
  probe, the craft_check leg with `recipe-baseline.png` / `recipe-chat.png` /
  `recipe-inventory.png` frames (the inventory frame asserts the open screen
  carries the crafted `the_bumblezone:redstone_honey_web` stack), the unmodded
  control `give the_bumblezone:sticky_honey_residue` refusal (`unknown item`),
  and the SELFTEST inverted claims. Version **0.1.30** in `horizon-mod.toml`
  and `Cargo.toml`; `README.md` and `PROVENANCE.md` updated.

**Red first:** run **53274273203** (`unit-test-red-030.log`, sengi,
`test/github-actions-the_bumblezone` at `958f50f`): fmt `EXIT:0`; unit
`test result: FAILED. 63 passed; 3 failed` -
`the_carried_recipes_use_only_carried_or_vanilla_items` (left 0, right 10),
`the_recipes_readout_prints_the_jar_lists` (`not implemented: recipes slice`)
and `tests::the_readouts_are_declared_as_plain_usages` (missing
`the_bumblezone recipes`) - `EXIT:101`; e2e skipped by `needs: ladder`.
**Intermediate hosted runs (recorded honestly, not the TDD red or green):**
53275280818 (fmt `EXIT:1`, one rustfmt hunk in `src/lib.rs` joining
`event.commands.push(Command::new("the_bumblezone recipes"));`; e2e skipped);
53275728507 (ladder green: fmt/unit 66 passed/clippy 0 warnings/package
229,090 B sha `e3293d4a3b2dd98b061b074376005f8f2c7f0aee2cce9806971ae6a39bbf275e`/check/fits;
e2e failed at the furnace readback after the readout, all 10 `recipe give`
unlocks, the three controls, carvable_wax, bee_nest and the chained honey_web
-> redstone_honey_web all passed: `ctl container` returns null entries for
empty furnace slots and no `slot` field, so `craft_check.py`'s
`furnace_count`/`furnace_outputs` raised `AttributeError: 'NoneType' object
has no attribute 'get'`; fixed to skip null entries and read the output at
list index 2); 53277060526 (ladder green, default e2e PASS + SELFTEST
`EXIT:1`, frames 44, but `recipe-chat.png` showed a harness summary line
computed with the wrong grep order (`honey-web no ... smelts 7`); superseded by
taking the chat frame right after the `/the_bumblezone recipes` probe and
dropping the summary); 53279262652 (ladder green, default e2e PASS, but the
SELFTEST leg failed early with `FAIL: no menu is open: {"screen": "dead"}` -
the platform fill raced the forceload and the survival player fell; fixed
`prepare_platform` to keep creative until the platform is confirmed);
53281445679 (ladder green, default e2e PASS, SELFTEST `EXIT:1` with the final
inverted-claims failure, but `recipe-inventory.png` showed the death screen
`You Died! Player84708 drowned` because the y=99 platform at chunk (0,0)
flooded during the smelt; superseded after moving the platform to the
Overworld sky y=240 and asserting the open inventory carries the crafted
stack).

**Green:** hosted run **53284001686**, branch
`test/github-actions-the_bumblezone` at
`9eb49283f2fb1bd412f2dada7b76f5b94cf16212` (workflow_dispatch,
`ROUTE_DECISION backend=sengi kind=full run=53284001686
runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit `test result: ok.
66 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**;
package **two builds byte-identical** (`BUILD_CMP=identical`), **229,090 B**,
SHA-256 `e3293d4a3b2dd98b061b074376005f8f2c7f0aee2cce9806971ae6a39bbf275e`;
`package-check.log` reads `the_bumblezone 0.1.30 (native-mod, format
native-1/0632bb989214233e82d837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 229090 bytes, SHA-256 e3293d4a3b2dd98b061b074376005f8f2c7f0aee2cce9806971ae6a39bbf275e,
unsigned` `CHECK_EXIT=0`; `package-fits.log` reads `0632bb9  made for`
`FITS_EXIT=0`; `native-build.log` reads `native-0632bb9-f4f6ff077328 built
and selected for its instance.` `EXIT:0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=44`). E2E
`PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.
`verify-sdk-package.py the_bumblezone` -> **1/1** (package matches the tree;
runtime byte-identical `0b87d0f581af`; 66 tests; 0 clippy warnings).

**In-game lines (mirrored `e2e-human.log` of run 53284001686):**
- `probe /the_bumblezone recipes` -> `the_bumblezone recipes: 10 carried of 181; 171 blocked(unported-item); beehive_beeswax_to_bee_nest.json -> minecraft:bee_nest x1 (minecraft:crafting_shaped); carvable_wax/from_honeycomb.json -> the_bumblezone:carvable_wax x1 (minecraft:crafting_shaped); carvable_wax/from_smelting_beehive_beeswax.json -> the_bumblezone:carvable_wax x1 (minecraft:smelting 160t 0.08xp); cobblestone_smelting_sugar_infused_cobblestone.json -> minecraft:cobblestone x1 (minecraft:smelting 50t 0.05xp); honey_web.json -> the_bumblezone:honey_web x1 (minecraft:crafting_shaped); redstone_honey_web/from_honey_web.json -> the_bumblezone:redstone_honey_web x1 (minecraft:crafting_shapeless); sticky_honey_residue/from_smelting_glistering_honey_crystal.json -> the_bumblezone:sticky_honey_residue x9 (minecraft:smelting 1000t 6.00xp); sticky_honey_residue/from_smelting_honey_block.json -> the_bumblezone:sticky_honey_residue x6 (minecraft:smelting 520t 4.00xp); sticky_honey_residue/from_smelting_honey_crystal.json -> the_bumblezone:sticky_honey_residue x4 (minecraft:smelting 420t 3.70xp); stone_smelting_sugar_infused_stone.json -> minecraft:stone x1 (minecraft:smelting 50t 0.05xp)`.
- all ten `recipe give @s <id>` replies: `Unlocked 1 recipe(s)`; `platform stance: [1.5, 241.0, 4.5] screen 'playing'`.
- controls: `control: 2 sticky_honey_residue in the column (the pattern needs 3): result null`; `control: honey_web + stick (the second ingredient is redstone): result null`; `control: 8 beehive_beeswax around a stick (the centre is honeycomb): result null`.
- crafts: `carvable_wax/from_honeycomb: result {"count": 1, "item": "the_bumblezone:carvable_wax", "slot": 200}` (inventory `{"minecraft:honeycomb": 0, "the_bumblezone:carvable_wax": 1}`); `beehive_beeswax_to_bee_nest: result {"count": 1, "item": "minecraft:bee_nest", "slot": 200}` (`{"the_bumblezone:beehive_beeswax": 0, "minecraft:honeycomb": 0, "minecraft:bee_nest": 1}`); `honey_web: result {"count": 1, "item": "the_bumblezone:honey_web", "slot": 200}` (`{"the_bumblezone:sticky_honey_residue": 0, "the_bumblezone:honey_web": 1}`); `redstone_honey_web/from_honey_web: result {"count": 1, "item": "the_bumblezone:redstone_honey_web", "slot": 200}` (`{"the_bumblezone:honey_web": 0, "minecraft:redstone": 0, "the_bumblezone:redstone_honey_web": 1}`).
- smelts (before-cookingtime checks input 1/output 0, after-cookingtime): `cobblestone_smelting_sugar_infused_cobblestone.json: after 50 ticks output minecraft:cobblestone x1 input 0`; `stone_smelting_sugar_infused_stone.json: after 50 ticks output minecraft:stone x1 input 0`; `carvable_wax/from_smelting_beehive_beeswax.json: after 160 ticks output the_bumblezone:carvable_wax x1 input 0`; `sticky_honey_residue/from_smelting_honey_crystal.json: after 420 ticks output the_bumblezone:sticky_honey_residue x4 input 0`; `sticky_honey_residue/from_smelting_honey_block.json: after 520 ticks output the_bumblezone:sticky_honey_residue x6 input 0`; `sticky_honey_residue/from_smelting_glistering_honey_crystal.json: after 1000 ticks output the_bumblezone:sticky_honey_residue x9 input 0`; `smelt control stick: after 80 ticks input 1 output []`.
- inventory frame: `open-inventory: {"ok":true,"screen":"inventory"}`; `inventory screen: {"screen":"inventory","craft_size":2}`; `inventory crafted stack: [{"slot":8,"item":"the_bumblezone:redstone_honey_web","count":1}]`.
- control: `control give the_bumblezone:sticky_honey_residue: {"error":"unknown item the_bumblezone:sticky_honey_residue"}`; `SELFTEST=1`: `SELFTEST: the recipes readout named 10 carried recipes, not none`; `SELFTEST: the honey_web recipe result was honey_web, not empty`; then `FAIL: SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)` + `EXIT:1`.
- the exported frames `recipe-baseline.png` / `recipe-chat.png` show the tail of the `/the_bumblezone recipes` readout (the three sticky_honey_residue smelting rows and stone -> minecraft:stone) and `recipe-inventory.png` shows the open survival inventory with the crafted stack in hotbar slot 8; the other 41 frames agree with their parsed assertions (the known chat-HUD lag on ship/structure/maze and wax-chat recorded, not hidden).

**Coverage / gaps / upstream defects:** coverage rows `structures (33 of 33 carried), recipes, loot, advancements, songs, custom data` and the new `recipes (181 jar files: 10 carried, 171 blocked(unported-item))` row; `Gaps / blocked symbols` records the 171 `blocked(unported-item)` recipes with their missing ids in `tools/recipe_contract.json` and the `"Count": 5` inconsistency in the blocked `from_smelting_honey_crystal_shield.json`. No new behaviour defect in carried data; recorded translation: `itemstack_smelting_recipe` -> `minecraft:smelting` with the same result count. `check_provenance.py`: 0 jar-derived asset bytes.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 44 frame(s), sha256 9d029c968246b93df0d6fa73132c85979765064df4389c9c5137b99dd2d49dad b3162c2ab6cf10acca3d2607ade1876c48c4af789f3233921902288be7863f7b 9fefada574e422fe1944574cd48cb99806a8296f7d066f692eaea97e4ab83fc7 2cd33c17dde73e056a8a2363530d146fa46485a7c8b3ceb9b0b7845fe6c85756 1f03bb2c1436e6eab002b00d8146be7c336e13469a157555b44b73735436ffd5 05a1e0d5d52ffa4ee8ad30580f8da4d73cc544f543fa4f7d3ca129af8d16e04d 4943018ea36ac78419d32b0f2ac65fddd12bd0e7afd823ee617feff30eebe1fa 95330478588b9637af3971b93737ac60a07dbbc5e8ba34ad07d3a39fc350a8f8 777687279f1957f3d95d0f15198492d25dbd4f4446e2f19631611edd64534dea 1ef707e62c28b46d81886def79dfaff8d0c131636eae1669d7a944861784f089 75d532151e91093c9201a85fd72312fcd5eb6294ba1568fe7d4b6bc7ed8127a4 01fb3880476535fcf1f674502b163a352fc118a65d893ddc9a883a0ea54b1a06 1422ab5c1f782af6b3741f458a7812ed78a72d3e48b130f65605c51413a0991e b599b27b83021f4768ef0214cd9664a9b9ceffff2fddc1d0648692a1c31b932d 89f318ee4f3cd5e2a424f6e27839523fb98a709cf001885f1667db2ca5b282f6 a50a7f6e356b53cb07ed5fd0c20685009b7ec8ece7c870b8cd9176f36e52c0ca 53d54e49fc1119e47f0df46828adddb564c499b91959a2ec5683611ac72a9c0e 92d6d9b9ce9445e505ca021dfb560585636ea70d9cd391b6f55e2f5eefe06e4f 49cb7c98fb46ac6da6cf98632b90c6424cd9bc50fafc45e7b14d7fde8573005f 5c6f53158b680231de8e3ee70d81187883b015df75f4636c97ef2bbe2f1530f7 71ab1c5f487eb41e5a34c12145bfe0992dda28d474cfc3e7153e453045eb097c 428cef3fc745ae7a5a866104095dd90460ef9891df252a6b48ee40f23a24f09e 5bcc96e88120fd1ccfd7a261e90221f9f17785e63352c16adcd260bb001b7504 d3f336746200394578f65b8fd205c8a96ca4490200ad0651b263ca09f59a0a04 843f025ab8bba6f0701f8e9bf42e77cef91091414870bce89bc209c4920ca5fd f0fbc2e4f5f7125aee6c96fc3a8088d01f03e9bec728129c86968228ec74e2e3 c3051520982c3f103501025ae386e4c3af4a40ae2efc57d3decd6753270f102f b5e1176ff8ae63c510bae3a871ea643ebd2dcacc5bcd3a14d0b842922af8f7f4 2aa76bb6471f788045ce1bbf228b6e73c315149675e5ee11658edf03d9340714 e00070a5fd970e7ef1dd8cae004d632dab73fd592a5836562ece12624ef80486 fe23b02ed58cee65df7f6725ca509822ce82e0c09da9b7b460f27c764c43d62e b611d980fd6fe246cb6396b0bf91d09af91603cf97a334ba7893b0f8d02e0ece 32c6ca581e2dc3058ada1dbdaed70d70c12e65a23f6b9402f1816ce367b7adf2 f3339bc511258fb601a9323dd25916ac287e85fa21457b6b07ed272760a89174 99cd629e7e0aae030529c90a3f7bcd8a36b6bf4b336210c5e7b7c258da3aa4c4 0dca23c02a5ec38d21622dd4d65c1159f7a90d2856738b17cd228c2c9b3f2c9d 56d0d66cfa85aac093df30946c35ca996db6e07640d30a8fc3d374cc840f0233 246f56f7ec8e90397948d18550460e89f4fc8926d3de005887d755d84f9d930b dcb3c008bf67944f6c0e4a91d3fb9510bdc9067e163057b0d7ab637fe0c0f9ec e319b2460e698a3b048219dd1b179d15d1adb1abe28298823f7672c6071584b2 cbbec7507dcc5411edb0e73bab22e494e1054e2df85ac20509ad682526028f51 63d6a3f158ff56cf17b4963ca2f16168fe9a820358d9ca686970543eb113d280 d43ae5b27deec3982f31bd35e9d704ddc1e49c7bfc97947fd9d6b6c16b99c6f3 79e80a445a73dd369428e8c9dd97f5a335baf28d52186210fad0a73f06238823, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53284001686.txt and shots-53284001686/shots-manifest.txt; the three new 0.1.30 frames show the recipe readout tail in recipe-chat.png and the open survival inventory with the crafted the_bumblezone:redstone_honey_web stack in hotbar slot 8 in recipe-inventory.png, matching the parsed `inventory crafted stack: [{"slot":8,"item":"the_bumblezone:redstone_honey_web","count":1}]`; the other 41 frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze and wax-chat recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53284001686 runner_label=sengi-basic-4-ubuntu-2404; workflow_dispatch run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at 9eb49283; the TDD red 53274273203 and intermediates 53275280818, 53275728507, 53277060526, 53279262652, 53281445679 were sengi runs on the same branch); single backend: no other backend tried

**Publishing / Cloudflare release validation:** `var/autopilot/changelog-the_bumblezone-0.1.30.txt` names the exact digest and hosted proof; PR 4807 (`Update the_bumblezone 0.1.30`, https://github.com/horizon-rust/horizon-mods/pull/4807, **OPEN**, branch `submit/the_bumblezone-0.1.29`, head `1e47f7b3619f050ba7e3961521f3b2f790c72d86`, fork entry blob `cfe277532b1fa48e895d7e40f067464bf789543a` with versions `['0.1.30', '0.1.29', '0.1.28', ...]` newest-first) was the retained open PR verified OPEN (mergedAt null) before publishing, so 0.1.30 was appended to it (never a merged PR) with its title rewritten to `Update the_bumblezone 0.1.30`, body rewritten, and a comment posted; it supersedes the merged PR 4793 (0.1.28); release tag `the_bumblezone-0.1.30` asset `the_bumblezone.hmod` 229,090 B, digest `sha256:e3293d4a3b2dd98b061b074376005f8f2c7f0aee2cce9806971ae6a39bbf275e` on AdLf0208/the_bumblezone. `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.30` passed (archived at `ports/_shared/evidence/the_bumblezone/cf-validation-0.1.30.txt`):

CF: post-publish release validation via `ports/tools/cf-slice.sh validate-release the_bumblezone 0.1.30` (PR 4807, https://github.com/horizon-rust/horizon-mods/pull/4807):
ROUTE_DECISION backend=cloudflare kind=release_validation_result mod=the_bumblezone version=0.1.30 build=173fd88f-f00d-4600-ba40-783632037123 trigger=push_event outcome=success version_id=d11b3993-dace-4f40-b91d-87c1ad26166c sha256=e3293d4a3b2dd98b061b074376005f8f2c7f0aee2cce9806971ae6a39bbf275e size=229090
BUILD_UUID=173fd88f-f00d-4600-ba40-783632037123
VERSION_ID=d11b3993-dace-4f40-b91d-87c1ad26166c
LIVE_VALIDATION=PASS mod=the_bumblezone version=0.1.30 sha256=e3293d4a3b2dd98b061b074376005f8f2c7f0aee2cce9806971ae6a39bbf275e size_bytes=229090
EXIT:0

## Next slice

**Family:** the carried blocks' loot family: carry the loot tables of the 13 carried blocks whose entries are carried block items or vanilla items (the jar's `loot_table/blocks/<block>.json`: `beehive_beeswax`, `filled_porous_honeycomb_block` with `minecraft:honeycomb` + `the_bumblezone:porous_honeycomb_block`, `porous_honeycomb_block`, `sugar_infused_stone`, `sugar_infused_cobblestone` drop themselves; `honey_web`, `redstone_honey_web`, `sticky_honey_residue` have empty pools; `carvable_wax`, `glistering_honey_crystal`, `honey_crystal`, `pile_of_pollen` name unported items (`carvable_wax_*`, `honey_crystal_shards`, `pollen_puff`) and are recorded `blocked(unported-item)`), authored in the 26.3 loot-table shape (conditions list -> one `condition`, functions -> `modifier`, kinds -> `type`, `block_state_property` -> `match_block`, tool matches -> `minecraft:tool/can_silk_touch`/`can_shear`) in both data roots and checked by a new `tools/loot_contract.py`; `pile_of_pollen_suspicious` has no table and stays `blocked(brushable-block-entity)`.

**Gap line:** the coverage row `structures (33 of 33 carried), recipes, loot, advancements, songs, custom data` ("173 loot tables ... remain later slices; no fake data") and `Gaps / blocked symbols`; no carried loot table exists yet.

**Tier fit:** `deep` (worldgen/dimension port with data-tier content) - carried-over authored data with fail-capable in-game break-and-drop assertions, no new Java algorithm; the same zero-jar-byte contract tools and oracle discipline as 0.1.17-0.1.30.

**Concrete `ctl` assertion:** in a creative world (`tools/e2e.sh`, `--offscreen`), switch to survival on a sky platform, `setblock` each carried block in turn, break it with the right tool (`ctl break` with an iron pickaxe for `sugar_infused_stone`/`sugar_infused_cobblestone`/`porous_honeycomb_block`/`beehive_beeswax`; silk-touch vs plain pickaxe differential for `filled_porous_honeycomb_block` proving the `minecraft:honeycomb` + `porous_honeycomb_block` non-silk drops), and assert the `ctl break` drop record (`drops`/`picked_up` counts: each block drops itself x1, `honey_web`/`redstone_honey_web`/`sticky_honey_residue` drop nothing) and that the broken cell is air; the unmodded control refuses `give the_bumblezone:beehive_beeswax` (`Unknown item`), and `SELFTEST=1` (inverted: `beehive_beeswax` dropped nothing) ends `EXIT:1`; a `SHOT_GATE=PASS` frame shows the dropped item in the inventory.

## Slice 0.1.31 - the carried blocks' loot family

**Family:** the jar's carried-block loot family: of the jar's 13 carried block
declarations (`data/the_bumblezone/horizon/block/*.json`), 12 have a
`loot_table/blocks/<block>.json` in the jar; the 8 whose entries name only
carried block items or vanilla items are authored in the 26.4 loot-table shape
in both data roots — `beehive_beeswax`, `porous_honeycomb_block`,
`sugar_infused_cobblestone` and `sugar_infused_stone` drop themselves x1;
`filled_porous_honeycomb_block` has an `alternatives` entry (silk touch -> itself
x1; otherwise `minecraft:honeycomb` x1 with `apply_bonus` fortune `ore_drops` +
`explosion_decay`) and a second pool guarded by
`all_of[survives_explosion, inverted can_silk_touch]` dropping
`the_bumblezone:porous_honeycomb_block` x1; `honey_web`, `redstone_honey_web` and
`sticky_honey_residue` have empty pools and drop nothing. The jar's three
`data/minecraft/tags/block/mineable/*.json` additions for the carried blocks are
carried too (`mineable/pickaxe`: `sugar_infused_cobblestone` +
`sugar_infused_stone`; `mineable/axe`: `beehive_beeswax`; `mineable/shovel`:
`pile_of_pollen` + `pile_of_pollen_suspicious`). The other 4 carried-block tables
name unported items and are recorded `blocked(unported-item)` with their missing
ids in `tools/loot_contract.json` — `carvable_wax` (`carvable_wax_bricks`,
`carvable_wax_chains`, `carvable_wax_chiseled`, `carvable_wax_diamond`,
`carvable_wax_flower`, `carvable_wax_grate`, `carvable_wax_music`,
`carvable_wax_wavy`), `glistering_honey_crystal` and `honey_crystal`
(`honey_crystal_shards`), `pile_of_pollen` (`pollen_puff`);
`pile_of_pollen_suspicious` has no jar table and stays
`blocked(brushable-block-entity)`.

**Gap line:** the coverage row `structures (33 of 33 carried), recipes, loot,
advancements, songs, custom data` and `Gaps / blocked symbols`; no carried loot
table existed before this slice.

**Artefact re-derivation (the 7.17.3 jar wins):**
- `data/the_bumblezone/loot_table/**` has **157** `.json` files, not 173 (the
  0.1.30 inventory counted the 16 directory entries too): **82** block tables
  (12 for the carried blocks — 8 carried, 4 blocked(unported-item) — and 70 for
  unported blocks), 45 structures, 12 archaeology, 9 gameplay, 7 entities, 1
  advancements, 1 fluids. The other 145 files (70 unported-block tables + 75
  other families) are not carried.
- The 26.4 loot-table shape mirrors the pin's `carry/upgrade.rs::upgrade_loot`:
  a `conditions` list becomes one `condition` (`all_of` for several),
  `functions` becomes `modifier`, conditions and functions name their kind in
  `type`, `block_state_property` becomes `match_block`, a silk-touch `match_tool`
  becomes the named predicate `minecraft:tool/can_silk_touch`, and a bare
  `{min, max}` number provider gets `type: minecraft:uniform`. The 8 authored
  tables are validated against that shape by `tools/loot_contract.py`
  (`validate_26_4`).
- Tool tags: the jar lists `beehive_beeswax` under `mineable/axe` (not pickaxe),
  the two sugar-infused blocks under `mineable/pickaxe` and
  `pile_of_pollen`/`pile_of_pollen_suspicious` under `mineable/shovel`. The
  brief's "iron pickaxe for beehive_beeswax" was a paraphrase; the jar's axe tag
  is carried and the e2e breaks `beehive_beeswax` with both the briefed iron
  pickaxe and the jar's iron axe (8 < 18 ticks differential, proving the tag
  merge).
- No internal defect in the 8 carried tables (recorded).

**Pin:** Horizon `0632bb989214233e82d837950a521c15d97d02` + mixins
`4b21053b491513f3991272cca1898e39889de06c`, launcher 0.2.182, game 26.4.1;
the manifest was already re-cut at 0.1.22 (no re-cut needed; version bumped to
**0.1.31**).

**Carry / contract (values only, zero jar bytes):**
- `tools/loot_contract.py` reads the jar's 13 carried-block tables and the three
  mineable tags, derives the carried/blocked split and the authored 26.4
  tables, and writes `tools/loot_contract.json` (`--check` -> `OK    13 carried
  blocks: 8 loot tables carried, 4 blocked(unported-item), 1 no table
  blocked(brushable-block-entity); 157 jar loot tables (82 block tables); 3
  mineable tags`).
- `tools/gen_loot_data.py` writes the 8 authored loot tables into both data
  roots (`data/the_bumblezone/loot_table/blocks/**` and
  `data/the_bumblezone/worldgen_pack/data/the_bumblezone/loot_table/blocks/**`),
  the three top-level `data/minecraft/tags/block/mineable/{axe,pickaxe,shovel}.json`
  files and `src/loot_data.rs` (`CarriedLoot` rows, `ToolTag` rows,
  `TOTAL_LOOT_TABLES = 157`, `CARRIED_BLOCK_TABLES = 12`, `BLOCKED_LOOT = 4`,
  `NO_TABLE_LOOT = 1`); `--check` -> `OK    src/loot_data.rs and 19 data files
  (8 loot tables x 2 data roots + 3 mineable tags) match the contract; 4
  blocked(unported-item), 1 no table blocked(brushable-block-entity) of 12
  carried-block tables` (the e2e also runs this gate).
- `tools/carry.py` allow-lists the 8 loot-table paths in both roots and the 3
  mineable tags, and still bans any other `data/minecraft` file (`--check` ->
  `OK    snapshot/jar agree on 23 keys; ids in src/runtime.rs; blocked families
  absent`); `tools/check_provenance.py --check` reports **0** jar-derived asset
  bytes (231 tree candidates, 944,236 B; package 226 entries, 239,284 B, 0
  packaged art files).
- The other contract tools stay green (`feature_contract.py`,
  `gen_feature_data.py`, `gen_biomes.py`, `biome_contract.py`,
  `spawner_contract.py`, `gen_spawner_data.py`, `attribute_contract.py`,
  `gen_attribute_data.py`, `gen_biome_tags.py`, `structure_contract.py`,
  `gen_structure_data.py`, `surface_contract.py`, `recipe_contract.py`,
  `gen_recipe_data.py`).

**Change (product):**
- `src/loot_data.rs` (generated) carries the 8 `CarriedLoot` rows, the 3
  `ToolTag` rows and the four counts.
- `src/runtime.rs` gains `carried_loot()` and `loot_line()` (header
  `the_bumblezone loot: 8 carried of 12 carried-block tables of 157 jar loot
  tables; 4 blocked(unported-item); 1 no table blocked(brushable-block-entity)`
  plus each carried block's table path -> drops and the three `tool tag` rows).
- `src/lib.rs` registers the `the_bumblezone loot` usage and answers it in
  `run_command` with `runtime::loot_line()`.
- `tools/loot_check.py` (new) prepares the Overworld sky platform at y 240
  (player at 1.5, 241, 4.5, survival), places each block at (2, 241, 4) and
  breaks it with `ctl break`: A `beehive_beeswax` with an iron pickaxe (18
  ticks) and an iron axe (8 ticks, the `mineable/axe` tag differential); B
  `porous_honeycomb_block` self x1; C `sugar_infused_stone` and
  `sugar_infused_cobblestone` self x1 with an iron pickaxe (only possible with
  the `mineable/pickaxe` tag loaded); D `filled_porous_honeycomb_block` plain
  iron pickaxe -> `minecraft:honeycomb` x1 + `porous_honeycomb_block` x1, silk
  touch -> itself x1; E `honey_web[northsouth=true]` (406 ticks),
  `redstone_honey_web[eastwest=true]` (406 ticks) and
  `sticky_honey_residue[up=true]` (185 ticks, `requires_tool: false`) drop
  nothing; F the blocked `glistering_honey_crystal[facing=down]` drops nothing
  (no fake table packed); G showcase breaks leave `beehive_beeswax` x1 and a
  silk-touch `filled_porous_honeycomb_block` x1 in the inventory. Every break
  asserts `block_before`, `block == minecraft:air`, `drops`, the inventory gain
  (waiting, then `ctl collect 8` when a drop drifts out of the pickup box) and
  the air readback.
- `tools/e2e.sh` adds the `gen_loot_data.py --check` gate, the
  `/the_bumblezone loot` readout probe, the `loot_check.py` leg with
  `loot-baseline.png` / `loot-chat.png` / `loot-inventory.png` frames (the open
  inventory asserts both showcase drops), the unmodded control
  `give the_bumblezone:beehive_beeswax` refusal (`unknown item`), and the
  SELFTEST inverted claims. Version **0.1.31** in `horizon-mod.toml` and
  `Cargo.toml`; `README.md` and `PROVENANCE.md` updated.

**Red first:** the fmt-only intermediate run **53292338465** (`fmt.log` saved as
`unit-test-red-031-fmt-only.log`) ended `EXIT:1` on one rustfmt hunk in
`src/runtime.rs` joining the tool-tag `format!` call; e2e skipped. The TDD red run
**53292809126** (`unit-test-red-031.log`, sengi,
`test/github-actions-the_bumblezone` at `3dbf4bff`): fmt `EXIT:0`; unit
`test result: FAILED. 65 passed; 3 failed` —
`the_carried_loot_tables_use_only_carried_or_vanilla_items` (left 0, right 8),
`the_loot_readout_prints_the_jar_lists` (left 0 carried of 0 tables, right 8
carried of 12 of 157) and `tests::the_readouts_are_declared_as_plain_usages`
(missing `the_bumblezone loot`) — `EXIT:101`; e2e skipped by `needs: ladder`.
**Intermediate hosted runs (recorded honestly, not the TDD red or green):**
- **53294495693** (github, branch `447c4514`): ladder green (fmt `EXIT:0`, unit
  68 passed, clippy 0 warnings, package 239,284 B sha
  `8a906c3dd1f8ae42d8c13abb0b66bd63043bec7157fe2a27fad489d6a6dcec1b`,
  `CHECK_EXIT=0`, `FITS_EXIT=0`); default e2e failed at the loot leg's survival
  check (`the player is not in survival` — `ctl state` reports `gamemode`, not
  `creative`); fixed to read `gamemode`.
- **53296753418** (github, branch `e7139a19`): ladder green; default e2e PASS +
  `EXIT:0` (`SHOT_GATE=PASS frames=47`); SELFTEST leg failed 3 attempts in
  `loot_check.py` on a pickup race (`picked_up {} != ...`, `1 drops left on
  the ground`; a drop drifted out of the player's pickup box or the server
  delivered it after the reply's 20-tick window); fixed to wait and then walk
  over the drops with `ctl collect 8` and reset the stance.
- **53302006870** (sengi, branch `11908cae`): ladder green; default e2e failed
  in `loot_check.py` (`inventory gained {} != ...` for 5 cases, drops drifting
  outside the pickup box); the same `ctl collect 8` fallback fixed it.

**Green:** hosted run **53304094913**, branch
`test/github-actions-the_bumblezone` at
`b36e13af7001dfec9676bb0c10bdd5072f9bd168` (workflow_dispatch,
`ROUTE_DECISION backend=sengi kind=full run=53304094913
runner_label=sengi-basic-4-ubuntu-2404`): fmt `EXIT:0`; unit `test result: ok.
68 passed; 0 failed` `EXIT:0`; clippy `-D warnings` `EXIT:0`, **0 warnings**;
package **two builds byte-identical** (`BUILD_CMP=identical`), **239,284 B**,
SHA-256 `8a906c3dd1f8ae42d8c13abb0b66bd63043bec7157fe2a27fad489d6a6dcec1b`;
`package-check.log` reads `the_bumblezone 0.1.31 (native-mod, format
native-1/0632bb989214233e82d837950a521c15d97d02/4b21053b491513f3991272cca1898e39889de06c,
for 26.4.1) 239284 bytes, SHA-256
8a906c3dd1f8ae42d8c13abb0b66bd63043bec7157fe2a27fad489d6a6dcec1b, unsigned`
`CHECK_EXIT=0`; `package-fits.log` reads `0632bb9  made for` `FITS_EXIT=0`;
`native-build.log` reads `native-0632bb9-69378e933b48 built and selected for its
instance.` `EXIT:0`; mirrored and deployed to
`ports/the_bumblezone/the_bumblezone.hmod` (`SHOT_GATE=PASS frames=47`). E2E
`PASS` + `EXIT:0`; inverted `SELFTEST` `EXIT:1`.
`verify-sdk-package.py the_bumblezone` -> **1/1** (package matches the tree;
runtime byte-identical `8f343e2a665d`; 68 tests; 0 clippy warnings; 226 package
entries).

**In-game lines (mirrored `e2e-human.log` of run 53304094913):**
- `probe /the_bumblezone loot` -> `the_bumblezone loot: 8 carried of 12
  carried-block tables of 157 jar loot tables; 4 blocked(unported-item); 1 no
  table blocked(brushable-block-entity); the_bumblezone:beehive_beeswax
  [blocks/beehive_beeswax.json] -> the_bumblezone:beehive_beeswax x1;
  the_bumblezone:filled_porous_honeycomb_block
  [blocks/filled_porous_honeycomb_block.json] -> silk_touch
  the_bumblezone:filled_porous_honeycomb_block x1 | else minecraft:honeycomb x1
  + the_bumblezone:porous_honeycomb_block x1; the_bumblezone:honey_web
  [blocks/honey_web.json] -> nothing; the_bumblezone:porous_honeycomb_block
  [blocks/porous_honeycomb_block.json] -> the_bumblezone:porous_honeycomb_block
  x1; the_bumblezone:redstone_honey_web [blocks/redstone_honey_web.json] ->
  nothing; the_bumblezone:sticky_honey_residue
  [blocks/sticky_honey_residue.json] -> nothing;
  the_bumblezone:sugar_infused_cobblestone
  [blocks/sugar_infused_cobblestone.json] ->
  the_bumblezone:sugar_infused_cobblestone x1; the_bumblezone:sugar_infused_stone
  [blocks/sugar_infused_stone.json] -> the_bumblezone:sugar_infused_stone x1;
  tool tag minecraft:mineable/axe -> the_bumblezone:beehive_beeswax; tool tag
  minecraft:mineable/pickaxe -> the_bumblezone:sugar_infused_cobblestone,
  the_bumblezone:sugar_infused_stone; tool tag minecraft:mineable/shovel ->
  the_bumblezone:pile_of_pollen, the_bumblezone:pile_of_pollen_suspicious`.
- `platform stance: [1.5, 241.0, 4.5] screen 'playing'`; `beehive_beeswax
  pickaxe: ... ticks 18 drops {"the_bumblezone:beehive_beeswax": 1} picked_up
  {"the_bumblezone:beehive_beeswax": 1} ... left 0`; `beehive_beeswax axe:
  ... ticks 8 drops {"the_bumblezone:beehive_beeswax": 1} picked_up {}
  inventory_gain {"the_bumblezone:beehive_beeswax": 1} waited 20 collected
  {"inventory_change": {"the_bumblezone:beehive_beeswax": 1}, "left": [],
  "ok": true} left 1`; `mineable/axe tag differential: axe 8 ticks < pickaxe 18
  ticks`.
- `porous_honeycomb_block: ... ticks 23 drops {"the_bumblezone:porous_honeycomb_block":
  1} picked_up ... left 0`; `sugar_infused_stone: ... ticks 13 drops
  {"the_bumblezone:sugar_infused_stone": 1} ... left 0`;
  `sugar_infused_cobblestone: ... ticks 15 drops
  {"the_bumblezone:sugar_infused_cobblestone": 1} ... left 0`.
- `filled_porous plain pickaxe: ... ticks 23 drops {"minecraft:honeycomb": 1,
  "the_bumblezone:porous_honeycomb_block": 1} picked_up
  {"the_bumblezone:porous_honeycomb_block": 1} inventory_gain
  {"minecraft:honeycomb": 1, "the_bumblezone:porous_honeycomb_block": 1}
  waited 20 collected {"inventory_change": {"minecraft:honeycomb": 1},
  "left": [], "ok": true} left 1`; `filled_porous silk touch: ... ticks 23
  drops {"the_bumblezone:filled_porous_honeycomb_block": 1} picked_up ... left
  0`.
- `honey_web empty pools: block_before
  'the_bumblezone:honey_web[eastwest=false,northsouth=true,updown=false]' ...
  ticks 406 drops {} picked_up {} ... left 0`; `redstone_honey_web empty
  pools: block_before
  'the_bumblezone:redstone_honey_web[eastwest=true,northsouth=false,power=0,updown=false]'
  ... ticks 406 drops {} ... left 0`; `sticky_honey_residue empty pools:
  block_before
  'the_bumblezone:sticky_honey_residue[down=false,east=false,north=false,south=false,up=true,west=false]'
  ... ticks 185 drops {} ... left 0`; `glistering_honey_crystal blocked table:
  block_before 'the_bumblezone:glistering_honey_crystal[facing=down]' ... ticks
  18 drops {} ... left 0`.
- showcase: `showcase beehive_beeswax: ... ticks 23 drops
  {"the_bumblezone:beehive_beeswax": 1} picked_up ... left 0`; `showcase
  filled_porous silk touch: ... ticks 23 drops
  {"the_bumblezone:filled_porous_honeycomb_block": 1} ... left 0`; `showcase
  inventory: {"the_bumblezone:beehive_beeswax": 1,
  "the_bumblezone:filled_porous_honeycomb_block": 1}`; open inventory:
  `inventory loot stacks: [{"slot":1,"item":"the_bumblezone:beehive_beeswax","count":1},
  {"slot":2,"item":"the_bumblezone:filled_porous_honeycomb_block","count":1}]`.
- control: `control give the_bumblezone:beehive_beeswax: {"error":"unknown item
  the_bumblezone:beehive_beeswax"}`; `SELFTEST=1`: `SELFTEST: the loot readout
  named 8 carried loot tables, not none`; `SELFTEST: the beehive_beeswax break
  dropped beehive_beeswax, not nothing`; `SELFTEST: the silk-touch
  filled_porous_honeycomb_block break gave the block, not the non-silk drops`;
  then `FAIL: SELFTEST: the inverted claims were false; the package answers real
  values (selftest, must fail)` + `EXIT:1`.
- the exported frames `loot-baseline.png` / `loot-chat.png` show the prior
  recipe-leg chat lines and the tail of the `/the_bumblezone loot` readout
  (sugar_infused_cobblestone / sugar_infused_stone rows and the three tool tag
  rows) in the chat HUD; `loot-inventory.png` shows the open survival inventory
  with the iron pickaxe in hotbar slot 1 and the two honeycomb-textured dropped
  blocks in slots 2 and 3; the other 44 frames agree with their parsed assertions
  (the known chat-HUD lag on ship/structure/maze and wax-chat recorded, not
  hidden).

**Coverage / gaps / upstream defects:** coverage rows `structures (33 of 33
carried), recipes, loot, advancements, songs, custom data` and the new `carried
blocks' loot tables + mineable tool tags` row; `Gaps / blocked symbols` records
the 4 `blocked(unported-item)` carried-block tables with their missing ids, the
no-table `pile_of_pollen_suspicious` (`blocked(brushable-block-entity)`), the
157 jar loot tables split (82 block: 12 carried-block + 70 unported; 75 other
families) and the measured mineable-tag correction. No new behaviour defect in
carried data; recorded correction: the jar's 157 loot-table `.json` files (not
173) and the jar's `mineable/axe` tag for `beehive_beeswax`.
`check_provenance.py`: 0 jar-derived asset bytes.

Skills: superpowers/using-superpowers, writing-plans, test-driven-development, systematic-debugging, verification-before-completion; BeautifulRust/rust-best-practices

Visual: screenshots read-open 47 frame(s), sha256 b5474860337f1bc94ef1e7d0c751d9942fe303335fa06717a37ca6eba2c00035 ab9de2a87e060e451bc0b714be2443338559a0d437f8c5d6521b1a2fc72bc5a0 4a7c5b2af85acc9f106528ca5cc24b3e99fe547921d60d26bf0fe6f10ba3a420 35ef4f704271d6b81c91a3dbdd9a7eea5c19e459516dd9ba157823f0eee68eb3 f11c7f216e08da669b37e672b84e81336ea13ad20985923d9e9eb271dae6d5bf 23b461c1191f2ee40c9ec326bc298c03da448fa95877481a9b3d3c935ad63d3a 66d99358bf2667cec625b3f5a1372901148ae376e2e3566e8f8050b987c1826c 1e8efd2c44e0ba50e519eb414fe7093fccd9704af046aee995ac2947bc30dd53 1f9f13ec04a90a2509dfdceb5ca15ce63ffa72abd5c7d2da8bc591f0645f0b46 a618c59eb130bbf09d764b8f7a55fd1467fe61c15927b59a19ddf29916627f08 84ce8fec6c7eebcf879d84b773e036b7f786b1c04340d5c4ba24ea202efb04f8 072119842dacc10860b79adf6618a1758895f4023cadc45594c968656659385f ccf0dcfc2ee6341c912e61165ac48457e0da75010b6fb8678b1a1d219797f499 76992903b34e5460a593933814bdbef72a39b24a1788d7f8c6f12744321e7d3a 3495b7681a69c9ce003dcaed6fdcf366d3e5344df0e9fa711d3ff063e84d79dc 6fbbb7a18a72124b4e193b64188b5425f94e56e289a1d04d7fa3067c88176bb0 6a8707af168659f5dc97a1f59ef6e93d227b0b71478ceed9b5808d865eae2860 1f0af58c9a5fde96c79833c8f650c2d5a05bfe49b62b85ba0f11aecc2b18d571 bc2ee282bc46aa3349a6dea284c4eaecaffc99df4acbafb5d6e3763540a5d73d ae16e06bbceec6ba62d2b157052d647db20ec18aa588a16f0a5726464eb12b5a 30e70dfa0faa43e241e578b4ee4244626fdf61e36005a477e41f1ed822df65d4 6508cabb1c44f20bca242dbf4a95b959164ebf5d5defa7a4471fc44348d07757 3e640a723472008d5722f193ccb282f9f6beb968d069c807dc4f3a6bc6596918 8153e772c5c4f6135e7697a0eebf955a3bae2cf58ec4ad2852bb3289810430a7 ad2677a89e9be6a352684ae11819bbe664adfedc56ba2b6f8d755e4f0cdd05fd e8e41e0cd0dab47e609eba515f97aa1f0888153bf83fe228a446e03de1a3e44f 70d8acaba5649c32f929be0b235b6b285726ef3a014b6f519b4aac43d95d50af 22e13bfccb2e581f9c6d6e66a87059a8b79055e49ba47c838e7a047599021b20 f3b32381b8039b7b9947e05dfeffb0d02d5ef0a424c2e935d5c2bf77cdf3b3d3 79a69629630a2c80e680d2d27b74d1469eda6163f254252eab277bdc749134b8 711b7d493d271227ad06bd7ad969454df545229f18970f541cd2ad29a56ba021 fad37f3109717c64b79f8ae5f138d15531b9645a34242e16fc33c01872cc6412 ab252c07cc02780bebdcac4ac2418c1472357db3e6f4ff7d53c0b1b1e22b516d 5aaebfc4df6946507b42ac6de62d5aa28acc2484389edd41f3d926e0579ed1fa 51f511c07283b0dd240fa7f9e68bea3cfb75c86555a077340449d9804c6732dd 5be35b08a1d04d681ecad2d03835a9b3360379ea2ec0ab1c78945e408c1a5a33 b2ba01b53c95171e82f46db1285ee4d8c76ca29aab1c24d71699f9084f182163 154b86d95324757f700b41af1d05eabc088e7ae80c9928390a38eb00904ac27f 58e8bf2857a2731b455b2e4fc56dafbf562de97e2e1098c5306722c0be6716f2 2f511533c6b58abacca2f73c9d96c903d9c6d193096dceb7039718e329988ff0 b920445b165a9f56bc962e387fdfb36d02c76aff17f8e948ca715e9346fad0e4 85f2a7a7d1f783b94643fd31deebd5b0af08645894cb04729cc46b805a800162 b608c2dcd5fd28795c387075a8558d4fbc7e2ec9c8c9758a2178dd004dbe5287 e818d43bfc52055e5fff507e57754cf4bada4a68661c98acbd905189d2da0c6e 0a2f423dee394ffc5237bf9550e4901ea0771d606b73e045fc14cd83cd6f6d93 2296fecdc4f327cd901994fddfe5a4d0858ec86ed20cd456cff3f8445374943c edb9955226cb5451c99dc363c8dfb3fe654b29ecae588ff2d7cba73183679478, verdict recorded (pass-visual: file ports/_shared/evidence/the_bumblezone/visual-verdict-53304094913.txt and shots-53304094913/shots-manifest.txt; the three new 0.1.31 frames show the prior recipe-leg chat lines in loot-baseline.png, the tail of the /the_bumblezone loot readout (sugar_infused_cobblestone / sugar_infused_stone rows + the three mineable tool tag rows) in loot-chat.png and the open survival inventory with the iron pickaxe in slot 1 and the two dropped blocks in slots 2 and 3 in loot-inventory.png, matching the parsed `inventory loot stacks: [{"slot":1,"item":"the_bumblezone:beehive_beeswax","count":1},{"slot":2,"item":"the_bumblezone:filled_porous_honeycomb_block","count":1}]`; the other 44 frames agree with their parsed assertions, with the known HUD lag on ship/structure/maze and wax-chat recorded, not hidden; no image/parsed discrepancy found), PNGs deleted

CI: backend=sengi (ROUTE_DECISION backend=sengi kind=full run=53304094913 runner_label=sengi-basic-4-ubuntu-2404; workflow_dispatch run on AdLf0208/the_bumblezone test/github-actions-the_bumblezone at b36e13af; the TDD red 53292809126 and the fmt-only intermediate 53292338465 were sengi runs on the same branch; the intermediate green-attempt runs 53294495693 and 53296753418 were github-hosted runs and 53302006870 was a sengi run); single backend: no other backend tried
