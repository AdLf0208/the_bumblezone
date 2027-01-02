# The Bumblezone — a Horizon 26.3 port

A clean-room Rust rewrite of *The Bumblezone* by **TelepathicGrunt**
(<https://github.com/TelepathicGrunt/Bumblezone>) for Horizon at pin
`0632bb989214233e82dcd837950a521c15d97d02` (mixins `4b21053b491513f3991272cca1898e39889de06c`,
launcher 0.2.182, game 26.4.1).

**Licence:** code LGPL-3.0-only (the jar's `LICENSE.txt` beats its `mods.toml` MIT
claim); assets All Rights Reserved. No upstream art is carried — every visual is
regenerated, and `tools/check_provenance.py` proves zero jar-derived bytes. The code
is published with its complete corresponding source under LGPL-3.0. See
[`LICENSE-NOTICE.md`](LICENSE-NOTICE.md).

## What this slice does (0.1.31)

Carries the jar's carried-block loot family: of the 13 carried block
declarations, 12 have a jar block loot table. The 8 whose entries name only
carried block items or vanilla items are authored in the 26.4 loot-table shape
in both data roots — `beehive_beeswax`, `porous_honeycomb_block`,
`sugar_infused_cobblestone` and `sugar_infused_stone` drop themselves x1;
`filled_porous_honeycomb_block` drops `minecraft:honeycomb` x1 plus
`the_bumblezone:porous_honeycomb_block` x1 with a plain pickaxe and itself x1
with silk touch; `honey_web`, `redstone_honey_web` and `sticky_honey_residue`
have empty pools and drop nothing. The jar's three `data/minecraft/tags/block/
mineable/{axe,pickaxe,shovel}.json` additions for the carried blocks are
carried too (`correct_for_drops` needs `mineable/pickaxe` for the two
`requires_tool` sugar-infused blocks). The other 4 carried-block tables name
unported items (`carvable_wax_*`, `honey_crystal_shards`, `pollen_puff`) and
are recorded `blocked(unported-item)` in `tools/loot_contract.json`;
`pile_of_pollen_suspicious` has no table and stays
`blocked(brushable-block-entity)`. `/the_bumblezone loot` prints the compiled
contract, and `tools/loot_check.py` breaks each carried block in survival on
the sky platform with the right tool (including the silk-touch vs plain
pickaxe differential and the `mineable/axe` speed differential), asserting the
`ctl break` drop record and that every broken cell is air; the unmodded control
refuses `give the_bumblezone:beehive_beeswax` and the inverted `SELFTEST=1`
run ends `EXIT:1`.

## What this slice does (0.1.30)

Carries the jar's carried-block recipe family: of the jar's 181
`data/the_bumblezone/recipe/**` files, the ten whose ingredients and result
are carried block items or vanilla items are authored as 26.3 recipe JSON in
both data roots — `honey_web` (shaped 3 `sticky_honey_residue`),
`redstone_honey_web/from_honey_web` (shapeless `honey_web` + `minecraft:redstone`),
`carvable_wax/from_honeycomb` (9 honeycomb) and `carvable_wax/from_smelting_beehive_beeswax`
(smelting `beehive_beeswax` in 160 ticks), `beehive_beeswax_to_bee_nest` (8
`beehive_beeswax` around honeycomb), the two sugar-infused smelting recipes
(`sugar_infused_stone` -> stone, `sugar_infused_cobblestone` -> cobblestone, 50
ticks each) and the three `the_bumblezone:itemstack_smelting_recipe` recipes
translated to `minecraft:smelting` with their result count (`sticky_honey_residue`
x9 from `glistering_honey_crystal` in 1000 ticks, x6 from `minecraft:honey_block`
in 520, x4 from `honey_crystal` in 420). The other 171 recipes name unported
items/tags and are recorded `blocked(unported-item)` in
`tools/recipe_contract.json` rather than faked. `/the_bumblezone recipes` prints
the compiled contract, and `tools/craft_check.py` crafts the four crafting
recipes in a real crafting table and smelts the six smelting recipes in a
furnace at their jar cookingtime (with pattern/ingredient and stick controls),
proved in game; the unmodded control refuses `give the_bumblezone:sticky_honey_residue`
and the inverted `SELFTEST=1` run ends `EXIT:1`.

## What this slice does (0.1.29)

Carries the jar's eleventh custom feature type, `the_bumblezone:honey_crystals_feature`:
two configured features (`honey_crystals_feature` with `{"exposed": false}` and
`honey_crystals_exposed_feature` with `{"exposed": true}`) and four placed
features in step 6 of seven biomes — `honey_crystals_common` (count 4),
`honey_crystals_uncommon` (count 2) and `honey_crystals_rare` (count 1) through
the port's third custom placement modifier
`the_bumblezone:random_3d_underground_chunk_placement` (`count + 1` clusters of
8 centre attempts at `minecraft:cave_air`/water, then 181 positions from three
`nextInt(16)` draws in the jar's swapped `(x, z, y)` offset order) + `minecraft:biome`,
and `honey_crystals_super_common` through the jar's vanilla `count` 25 / `count`
200 / `in_square` / `height_range` uniform `above_bottom 20 .. below_top 10` /
`biome` chain. It registers the data-only `the_bumblezone:honey_crystal` block
(facing and waterlogged states, light 1, the jar's six facing shapes, push
reaction POPPED). The placer admits `cave_air`, exposed air or water origins,
requires all six cells seven blocks away to be non-air when not exposed, and
hangs `honey_crystal[facing=…,waterlogged=…]` on the first of DOWN, UP, NORTH,
SOUTH, WEST, EAST whose support offers a full sturdy face inside the chunk. In
the force-loaded `pollinated_fields` chunk (-63,6) at seed 20261105,
`honey_crystals_rare` (step-6 index 0) emits 362 positions and places one
`honey_crystal[facing=down,waterlogged=false]` at `(-1004,43,109)` on the
honeycomb block above; the emitted `cave_air` cell `(-1008,44,107)` has a sturdy
west support but the exact `minecraft:air` cell seven blocks above refuses it.
The `/the_bumblezone features` readouts name the `honey_crystals_*` placed ids
in step 6 of all seven biomes, the unmodded control refuses the block type, and
the inverted `SELFTEST=1` run ends `EXIT:1`. `tools/honey_crystals_oracle.py`
re-derives the placements (`--selftest`, `--check-e2e tools/e2e.sh`).

## What this slice does (0.1.28)

Carries the jar's tenth custom feature type, `the_bumblezone:web_bridge`
(configured feature `{}`; placed features `the_bumblezone:web_bridge_lower` and
`the_bumblezone:web_bridge_upper` with the jar's `minecraft:count`
`weighted_list` IntProvider 0/9:1 and 0/7:1, the port's first carried custom
offset modifier `the_bumblezone:fixed_offset` offset `[8, 0, 8]`,
`minecraft:height_range` trapezoid plateau 75 absolute 50..90 / 140..210, and
`minecraft:block_predicate_filter` `matching_blocks` `minecraft:air`),
installed in step 5 of `crystal_canyon`, `hive_pillar`, `hive_wall` and
`sugar_water_floor` after `web_wall`, and it authors the jar's
`the_bumblezone:web_bridge/valid_surfaces` block tag. Its placer scans west up
to 20 blocks for a valid surface, walks east with the f32 slope
`(nextFloat() - 0.5) * 2 * 30` and per-block offset `0.36397022 * (slope / 30)`,
refuses spans shorter than 7 blocks, writes `honey_web[eastwest=true]` in the
two three-ring end arches and the main span (`base = 3 + absDx / 10`,
half-width `(int)(base * min(max(pow(|half - i| / half, 0.75), 0.4f), 1.0))`)
and runs 25 sticky honey residue attempts with `nextInt(5) - 2` offsets on the
end columns and non-space cells. In the force-loaded `floral_meadow` chunk
(-15,0) at seed 20261105 (its 3x3 chunk columns include the four web_bridge
biomes) the lower count draw is 0 and the upper count draw is 1 at y 151,
origin `(-232,151,8)`, spanning start `(-241,151,8)` to end `(-224,147,8)`:
the pinned cells `(-240,151,8)`, `(-232,150,8)` and `(-225,148,8)` read
`honey_web[eastwest=true]` before any `/place feature`, the origin
`(-232,151,8)` and `(-232,147,8)` stay air, the `/the_bumblezone features`
readouts name `the_bumblezone:web_bridge_lower (step 5)` and
`the_bumblezone:web_bridge_upper (step 5)` in all four biomes, the unmodded
control refuses the dimension and block, and an inverted `SELFTEST=1` leg
exits one. `tools/web_bridge_oracle.py` re-derives the placements
independently (`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.27)

Carries the jar's ninth custom feature type, `the_bumblezone:web_ceiling`
(configured feature `{}`, placed in `bumbling_beepartments` step 5 after
`web_wall` as `the_bumblezone:web_ceiling_middle` with the vanilla chain
`minecraft:count 90`, `minecraft:in_square`, `minecraft:height_range`
(absolute 100..136) and `minecraft:environment_scan` up with `max_steps` 32,
allowed `minecraft:air` and target `the_bumblezone:glistering_honey_crystal`
or `the_bumblezone:filled_porous_honeycomb_block` one block above), and
registers the data-only block `the_bumblezone:redstone_honey_web` (`northsouth`/
`eastwest`/`updown` booleans plus `power` 0..15, per-power `state_light`
`(power + 9) / 10`, the jar's three bar shapes, empty collision, no occlusion
change). Its placer checks the block above the emitted air cell is non-air
and the cell is `minecraft:air`, draws `nextBoolean()` (X or Z) and
`5 + nextInt(4)`, then writes downward while cells are air:
`redstone_honey_web` while `i <= length / 2` and `honey_web` after, with the
chosen axis property set and no block updates. In the force-loaded
`bumbling_beepartments` chunk (-16,-15) at seed 20261105 three emissions write
17 cells (10 `redstone_honey_web` with `power=0`, 7 `honey_web`): the pinned Z
strip `(-255,116,-231)` `redstone_honey_web[eastwest=true,power=0]` with
`(-255,111,-231)` `honey_web[eastwest=true]`, the X strip `(-255,116,-232)`
`redstone_honey_web[northsouth=true,power=0]` with `(-255,113,-232)`
`honey_web[northsouth=true]`, and copy 0's kept first X strip
`(-256,115,-231)` `redstone_honey_web[northsouth=true,power=0]` with
`(-256,111,-231)` `honey_web[northsouth=true]` (copy 40's scan hits that
honey_web, so it emits nothing). They read back before any `/place feature`,
the air cell `(-256,100,-231)` stays air, the `/the_bumblezone features`
readout names `the_bumblezone:web_ceiling_middle (step 5)`, the unmodded
control refuses the dimension and block, and an inverted `SELFTEST=1` leg
exits one. `tools/web_ceiling_oracle.py` re-derives the placements
independently (`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.26)

Carries the jar's eighth custom feature type, `the_bumblezone:sticky_honey_residue_feature`
(configured feature `{}`, placed in step 6 of eight biomes as
`sticky_honey_residue_feature` with `minecraft:rarity_filter` chance 3, the
port's `the_bumblezone:random_3d_cluster_placement` count 1 and
`minecraft:biome`; `sticky_honey_residue_common` with `minecraft:count` 50;
`sticky_honey_residue_common_ceiling` / `_floor` with `minecraft:count` 6 and a
uniform `height_range` 205..240 / 40..60; `structure_spawned/sticky_honey_residue`
with `minecraft:count` 80 and `minecraft:random_offset` is authored too). It
registers the first custom `PlacementModifierType` through
`register_placement_modifier_type`: the jar's repeating modifier runs
`count + 1` clusters, each with 8 centre attempts of `nextInt(4) + 8` on x/z
and y `nextInt(253) + 1` (or the uniform height range) reading an air block,
then the 0..=8 offset cube accepted at Manhattan distance `<= 12` by the f32
chance `(8 - distance / 1.5) / 8` (drawing `nextFloat` only inside the gate).
Its feature type reuses the `sticky_honey_residue` placer shared with
`web_wall`. In the force-loaded `pollinated_fields` chunk (-63,6) at seed
20261105 the step-6 feature places 24 `sticky_honey_residue` cells at y
198..203; the pinned cell `(-1000,202,105)` reads back
`sticky_honey_residue[up=true,south=true,west=true]`, the emitted air cell
`(-999,202,105)` stays air, the `/the_bumblezone features` readout names
`the_bumblezone:sticky_honey_residue_feature (step 6)`, the unmodded control
refuses the dimension and block, and an inverted `SELFTEST=1` leg exits one.
`tools/sticky_residue_oracle.py` re-derives the placements independently
(`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.25)

Carries the jar's seventh custom feature type, `the_bumblezone:web_wall`
(configured feature `{}`, placed feature with the jar's vanilla placement chain
`minecraft:count 5`, `minecraft:height_range` `above_bottom 48 .. below_top 16`
and `minecraft:biome`, installed in step 5 of all nine biomes), and registers
the two data-only blocks `the_bumblezone:honey_web` (`northsouth`/`eastwest`/
`updown` axis booleans, three bar shapes, no collision) and
`the_bumblezone:sticky_honey_residue` (`up`/`down`/`north`/`south`/`west`/`east`
face booleans, six face plates, no collision, replaceable). Its placer reads
the chunk middle block at each drawn y in 48..239; when that block is
`minecraft:cave_air` it grows the connected air space in the X, Y then Z axis
plane through air, `pile_of_pollen` and `honey_web` up to 14 blocks from the
middle, visits the first valid plane's cells in the jar's Java `HashSet<BlockPos>`
iteration order, makes 12 `sticky_honey_residue` attempts per cell with
`nextInt(9) - 4` offsets (keeping only faces whose neighbour has a full face
and clearing horizontal faces that leave the sticky block's chunk) and writes
`honey_web` with the axis property set (`X` northsouth, `Y` updown, `Z`
eastwest). In a force-loaded `pollinated_fields` chunk at seed 20261105 the
northsouth `honey_web` plane cells (including one over a `pile_of_pollen`
cell) and the `sticky_honey_residue` cell read back before any `/place
feature`, a solid cell one block above the plane stays untouched, the
`/the_bumblezone features` readout names `the_bumblezone:web_wall (step 5)`,
the unmodded control refuses the dimension and block, and an inverted
`SELFTEST=1` leg exits one. `tools/web_wall_oracle.py` re-derives the
placements independently (`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.24)

Carries the jar's sixth custom feature type, `the_bumblezone:pollinated_caves`
(configured feature `{}`, placed feature with the jar's empty placement list,
installed in `pollinated_fields` step 0 and `pollinated_pillar` step 0) and the
jar's `force_cave_to_not_carve` block tag as our own authored tag file. Its
placer walks the chunk's 16x16 columns at y offsets 15..genDepth-15 with the
jar's all-air section skip, draws two `OpenSimplex2F` noises (the level seed
and seed + 3451) at `(x * 0.01, z * 0.01, y * 0.0325)`, skips z columns on the
0.2/0.4/0.6 bands, carves `minecraft:cave_air` inside the `noise1^2 + noise2^2
+ max((30f - yOffset) / 90f, 0) < 0.015f` radius, writes
`pile_of_pollen[layers=3]` on a motion-blocking block with two `cave_air`
blocks above it, and writes `filled_porous_honeycomb_block` in the
0.0105f..0.015f shell band when `(noise1 * 3) % 2 < 0.35`. In a force-loaded
`pollinated_fields` chunk at seed 20261105 the carved `cave_air` cell, the
`pile_of_pollen[layers=3]` cell and the shell cell read back before any
`/place feature`, an untouched `filled_porous_honeycomb_block` surface cell
stays unchanged, the `/the_bumblezone features` readouts name the carried
placed id in step 0, the unmodded control refuses the dimension and block, and
an inverted `SELFTEST=1` leg exits one. `tools/pollinated_caves_oracle.py`
re-derives the placements independently (`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.23)

Carries the jar's fifth custom feature type,
`the_bumblezone:layered_block_surface`, with its two configured features
(`pollinated_surface_thin` in `pollinated_fields` step 4, height 1, and
`pollinated_surface_thick` in `pollinated_pillar` step 4, height 3; both
placed features have the jar's empty placement list) and registers the two
data-only blocks `the_bumblezone:pile_of_pollen` (`layers` 1..8, layered
shapes, no collision) and `the_bumblezone:pile_of_pollen_suspicious` (`dusted`
0..3). Its placer reads each column's stored noise biome at the level top
(quart `[x >> 2, 63, z >> 2]`), skips the `the_bumblezone:pollinated` tag and
halves a pile that fuzzes into a neighbouring target biome, scans down to sea
level (y 39) for a sturdy floor top, writes `pile_of_pollen[layers=3..8]`
upward with K.jpg's `OpenSimplex2F(seed).noise3_Classic(x * 0.035, y * 0.015
+ height, z * 0.035)` layer height, and draws
`pile_of_pollen_suspicious[dusted=0]` with the jar's rare-state chance. In a
force-loaded `pollinated_fields` chunk at seed 20261105 the layer-8/7/5/3 and
rare suspicious cells read back before any `/place feature`, a
non-pollinated column stays air, the `/the_bumblezone features` readouts name
the carried placed ids in step 4, the unmodded control refuses the block, and
an inverted `SELFTEST=1` leg exits one. `tools/layered_surface_oracle.py`
re-derives the placements independently (`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.22)

Carries the jar's fourth custom feature type,
`the_bumblezone:wax_and_stone_surface_bands`, in the biome the jar places it in
(`howling_constructs` step 0, empty placement list, configured biome
`the_bumblezone:howling_constructs`) and registers the two data-only blocks
`the_bumblezone:sugar_infused_stone` and
`the_bumblezone:sugar_infused_cobblestone` (on the vanilla stone and cobblestone
templates: hardness 1.5/2.0, explosion resistance 6.0, map color 11, BASEDRUM
instrument, requires tool). Its placer checks each column's stored noise biome
at y 60 (quart `[x >> 2, 15, z >> 2]`), scans y 60 down to 20 for an occluding
floor surface with a non-occluding block above, draws K.jpg's
`OpenSimplex2F(seed).noise3_Classic(x * 0.01, z * 0.01, 0)` and
`(x * -0.011, z * -0.011)` and applies the jar's two band stages to fill
`carvable_wax[carving=grate|bricks]` or `sugar_infused_stone|cobblestone`
downward for `nextInt(3) + 4` occluding blocks. In a force-loaded
`howling_constructs` chunk at seed 20261105 the grate, bricks, sugar stone and
sugar cobblestone cells read back before any `/place feature`, the depth-6
grate fill stops at its sixth block, a none-band column stays untouched
`filled_porous_honeycomb_block`, the
`/the_bumblezone features the_bumblezone:howling_constructs` readout names the
carried placed id in step 0, the unmodded control refuses the probe, and an
inverted `SELFTEST=1` leg exits one. `tools/wax_stone_oracle.py` re-derives the
placements independently (`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.21)

Carries the jar's third custom feature type,
`the_bumblezone:glistering_honey_crystal_ceiling_bands`, in the biome the jar
places it in (`bumbling_beepartments` step 0, empty placement list, configured
biome `the_bumblezone:bumbling_beepartments`) and registers the data-only
`the_bumblezone:glistering_honey_crystal` block (the `facing` state, light 11,
no occlusion, on the honeycomb template). Its placer checks the zoomed biome at
y 100, scans each column from y 100 up to 220 for a
`filled_porous_honeycomb_block` directly above air (the ceiling bottom), draws
OpenSimplex2 `noise3_ImproveXZ` at `(x * 0.015, 0, z * 0.015)`, skips z columns
in the jar's `zSkipping` band and writes `glistering_honey_crystal[facing=down]`
upward from the ceiling bottom for at most seven filled porous honeycomb blocks
in its fill band (`noise^2 < 0.0175f`). In a force-loaded
`bumbling_beepartments` chunk at seed 20261105 the ceiling band at `(-256,
125..126, -228)` reads back glistering honey crystal facing down, a plain
honeycomb ceiling cell whose noise is in the same fill band stays untouched,
the `/the_bumblezone features the_bumblezone:bumbling_beepartments`
readout names the carried placed id in step 0, the unmodded control refuses the
probe, and an inverted `SELFTEST=1` leg exits one. `tools/glister_oracle.py`
re-derives the placement independently (`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.20)

Carries the jar's second custom feature type, `the_bumblezone:carvable_wax_roads`,
in the biome the jar places it in (`floral_meadow` step 0, empty placement list,
configured biome `the_bumblezone:floral_meadow`). Its placer scans each of the
chunk's 16x16 columns from y 70 down to y 20 for the topmost dirt-family block
with an empty-collision block above it, checks the zoomed biome at y 70, and
draws OpenSimplex2 `noise3_ImproveXZ` to write `carvable_wax` with
`carving=bricks` or `carving=flower` in the jar's two bands (with its z-skip).
The port tests the 26.4.1 `minecraft:substrate_overworld` tag, the merge of the
split 1.21.1 `#minecraft:dirt` family, and derives the jar's biome zoom in pure
Rust. In a force-loaded `floral_meadow` chunk at seed 20261105 the decorated
cells read back `carving=bricks` and `carving=flower`, a grass-block column
whose y 70 biome is not floral_meadow stays untouched, the
`/the_bumblezone features the_bumblezone:floral_meadow` readout names the
carried placed id in step 0, the unmodded control refuses the probe, and an
inverted `SELFTEST=1` leg exits one. `tools/wax_roads_oracle.py` re-derives the
cells independently (`--selftest`, `--plan`, `--check-e2e`).

## What this slice does (0.1.17)

Registers the jar's `beehive_beeswax_boundaries` feature type and carries that
one placed feature into `hive_pillar`'s first decoration step. The pin has a
feature-type registrar (`Registrar::register_feature_type` with a config
schema and a Rust `FeatureType` placer) and a handle that places an installed
feature (`LevelRef::place_feature`), so the port's own configured feature is
our authored 26.3 `worldgen/feature` JSON naming the registered type, with a
`worldgen/placed_feature` file whose placement list uses only the game's
modifiers (the jar's is empty) and a step entry in the biome. The placer writes
`the_bumblezone:beehive_beeswax` across the level's bottom seven and top six
layers over the origin's 16x16 area, thinning rows away from the edge with the
jar's own per-row chance; in game `/place feature` writes the wax at both
boundaries, a middle cell stays untouched, and the `/the_bumblezone features`
readout names the carried placed id in its step. An unmodded control answers
unknown for both, and an inverted `SELFTEST=1` leg exits one.

## What this slice does (0.1.16)

Re-cuts the package at the campaign pin Horizon `c666da0` + mixins `4b21053b`
(launcher 0.2.114, game 26.3) and completes the surface-rule coverage: the
ceiling face of the depth-0 hive column `[-484,112,300]` is proved in game to
be the plain `honeycomb_block` fallback, not the porous variant - the hive
porous condition is a floor-type `stone_depth`, and on a ceiling face its
`stone_above` counter is the whole solid run above the face (144 blocks),
never 0. The porous and filled variants are asserted absent at the same
position, and an inverted `SELFTEST=1` leg exits one.

## What this slice does (0.1.15)

Carries the jar's `surface_rule` - the material rule the Bumblezone's noise
settings apply over the generated terrain - as our own 26.3 data, and asks the
level's surface stage for it (`VanillaStages.surface`). The rule is a vanilla
material-rule tree (`sequence` / `condition` / `block`) over `biome`,
`y_above`, `stone_depth` and `not` conditions, converted to 26.3 shape
(`{"id", "properties"}` block results; a `stone_depth` whose 1.21.1
`add_surface_secondary_depth` is false carries `secondary_depth_range` 0, the
26.3 codec having no such flag). It paints `filled_porous_honeycomb_block` /
`porous_honeycomb_block` over the hive biomes, `beehive_beeswax` in
bumbling_beepartments, `carvable_wax` in crystal_canyon, dirt/grass in
floral_meadow and keeps `honeycomb_block` as the fallback.

The package also registers the four mod blocks the rule names (the three plain
ones on the honeycomb template, `carvable_wax` with its `carving` and `facing`
state properties) and carries a minimal 26.3 noise settings file that names the
rule. `tools/surface_contract.py` reads the jar's rule as values and checks the
authored rule, the noise settings and the Rust mirror; `tools/gen_surface_data.py`
writes them.

In game, `[28,41,-13]` (a hive-group column, floor top 41) reads a porous
honeycomb block on top where the previous package read `honeycomb_block`, the
crystal_canyon column `[64,45,76]` reads `carvable_wax` on top, ten blocks below
each top is still plain `honeycomb_block` (the rule's band ends), and the
unmodded control refuses the dimension; an inverted `SELFTEST=1` leg ("the top
is plain honeycomb everywhere") exits one.

## What this slice does (0.1.14)

Adds the last deferred term of `final_density`: the Java density function
`the_bumblezone:biome_function`, a `BiomeInfluencedNoiseSampler`. It averages a
5x5 window of biome depths around the column's quart cell - each neighbour
weighted by the Java table's `10 / sqrt(x² + z² + 0.2) / 22` (which sums to
7.0187, not 1) and blended toward the centre biome by its weight modifier -
and divides by 60. The per-biome depths come from the upstream
`BzBiomeHeightRegistry` (the jar's biome JSONs carry no depth at 1.21; its
class constant pool carries the same float constants): hive_pillar 22,
hive_wall 19, pollinated_fields 5.4, pollinated_pillar 22.5, sugar_water_floor
-3.7, crystal_canyon 0, floral_meadow 0.2, howling_constructs 0.18,
bumbling_beepartments 18.5, default 4 - with modifiers 0.35, 0.25, 0.9, 0.05,
0.75, 0.75, 0.75, 0.78, 0.225 and default 1.

The term is added to the density sum before the clamp, so a column whose
neighbourhood is dominated by hive_pillar fills solid, a column that averages
negative moves both runs outward, and a column whose weighted depth cancels
keeps the noise-only boundaries. The port's own `biome_index` answers the
biome at each quart, so the term follows the carried biome model.
`tools/terrain_noise.py --probe <x> <z>` re-derives every boundary with and
without the term: at seed 20261105 (0,0) is solid throughout, (14,0) becomes a
cave band 102..119 (floor top 101, ceiling bottom 120), (52,40) moves 40 -> 33
and (28,-13) keeps 41 / 232. In game the server columns read exactly those
boundaries, `ctl block` reads honeycomb at [0,40,0] and air at [52,34,40], and
the inverted `SELFTEST=1` leg ("the biome term is zero") exits one.

## What this slice does (0.1.13)

Adds the two **noise terms** of `final_density`, `the_bumblezone:floor` and
`the_bumblezone:ceiling`, so both solid-run boundaries move **per column**
instead of sitting at the y-only 41 / 231. Each noise is vanilla's
`NormalNoise`: six octaves (firstOctave -5, the jar's amplitudes) of
improved-noise lattices, seeded from the level seed through Xoroshiro128++ and
the noise id's MD5 hash, summed at each octave's frequency and normalised as
vanilla normalises it. `src/runtime.rs` implements the sampler in pure Rust
(no dependency beyond the SDK), and `final_density(x, y, z, &noise)` is the
jar's `final_density` with both noises in the sum; `ColumnTerrain` scans the
floor run up from the bottom and the ceiling run down from the top of every
column.

The boundaries are pinned from an **independent** derivation, not from the
code: `tools/terrain_noise.py --probe <x> <z>` re-implements the same octave
config in Python (from `tools/terrain_contract.json`) and prints each column's
two boundaries. At seed 20261105 column (0,0) is floor top **46** / ceiling
bottom **213**, while column (14,0) keeps 41 / 231. In game the server column
[0, 34..48, 0] reads its topmost honeycomb block at 46 and [14, 34..48, 0] at
41, [0, 212..215, 0] starts at 213, `ctl block 0 250 0` still reads
`honeycomb_block`, and the unmodded control refuses the dimension; an inverted
`SELFTEST=1` leg ("both boundaries are the y-only values") exits one.

## What this slice does (0.1.12)

Completes the y-only skeleton's second solid run: the **ceiling slab**. The
same `final_density` sum that ends the floor at y 41 turns positive again at
y 231 (`ceiling_final` climbs from -0.35 at y 230 toward 1.0 at y 248) and
stays positive to the top of the noise block, so the generator writes
`minecraft:honeycomb_block` from y 231 through y 255 too - two runs, with the
middle of the column still open air. The boundary is the density's, not
assumed: `final_density_y_only(230)` is negative and `231` positive, and the
port's `ceiling_bottom` / `ceiling_solid` / `terrain_solid` are unit-tested
against those exact values. `build_terrain` writes every solid y of the chunk
column instead of stopping at the first run.

The slab is proved in game in `the_bumblezone:the_bumblezone`: the server
column at [0, 229..232, 0] holds exactly the two blocks at 231 and 232, the
server column at [0, 254..255, 0] reaches the top, `ctl block 0 250 0` reads
`honeycomb_block` and `0 230 0` reads air (the leg steps the player in for the
client read and back). The unmodded control refuses the dimension, and an
inverted `SELFTEST=1` leg ("the ceiling column is air") exits one.

## What the 0.1.11 slice does

Starts the chunk generator's terrain - the deep-slice gap the port has carried
since 0.1.0. The first layer is the **y-only skeleton of the jar's
`final_density`**: every pure-y density term (`floor_final`, `ceiling_final`,
`coast`, and the `max` of the floor and ceiling gradients) summed and clamped
exactly as the jar declares, with the two noises and the Java biome function
deferred to their own layers. The generator writes the noise settings' default
block (`minecraft:honeycomb_block`) from the dimension's bottom to the last
solid y, **41**; y 42 is the first air. The values are the jar's
(`tools/terrain_contract.json`, re-read from the jar by
`tools/terrain_contract.py --check`), never copied bytes.

The layer is proved in game in `the_bumblezone:the_bumblezone`: the server
column at [0, 40..43, 0] reads two `honeycomb_block` and two air, and `ctl
block 0 41 0` / `0 42 0` read the floor block and the air above it (the leg
steps the player into the dimension for the client read and back). The
unmodded control refuses the dimension, and an inverted `SELFTEST=1` leg
("the column is air") exits one.

## What the 0.1.10 slice does

Completes the structure carry: the remaining 22 declarations of the jar's 33
(`ancient_hoops`, `ancient_shrine`, `battle_cubes`, `bumbling_beepartments`,
`cell_maze`, `cherry_veteran_tree`, `gazebuzz_cluster`, `goliath_honey_fountain`,
`hanging_garden`, `honitel`, `mite_fortress`, `overgrown_flower`,
`phantasm_aviary`, `pollinated_stream`, the six `sempiternal_sanctum_*`, `subway`,
`throne_pillar`) and the remaining 17 unique `has_structure` biome tags - 33
declarations on 28 tags, because the six sanctums share one. `pollinated_stream`
is the one declaration whose `start_height` is a uniform range (52..=65): both
bounds are kept in the contract and the readout, and the type samples them with
the start's own random. Each new declaration gets a regenerated layout in
`runtime::regenerated` (four new shape families: tower, maze, grove, arena)
inside its primary template's measured census box.

Every `.nbt` template stays uncarried (ARR art). The new family is proved in
game by placing `cell_maze`, reading one of its wall blocks back with `ctl
block` at the declaration's absolute start height 40, and by the
`/the_bumblezone structure the_bumblezone:cell_maze` readout printing its
declaration and `#the_bumblezone:has_structure/cell_maze` row; the unmodded
control refuses the id with `There is no structure with type`, and an inverted
`SELFTEST=1` leg exits one.

## What the 0.1.9 slice does

Carries the other ten structures of the jar's `tiny_structures` set - the nine
besides `hive_temple` (`pirate_ship`, `bee_house`, `cannon_range`, `dance_floor`,
`honey_fountain`, `honey_slime_ranch`, `ice_monolith`, `stinger_spear_shrine`,
`candle_parkour`) - plus `honey_cave_room`, the one structure on a second Java
type (`the_bumblezone:honey_cave_room`). For each: its authored 26.3 declaration
(`data/the_bumblezone/worldgen/structure/<id>.json`, values from
`tools/structure_contract.json`), its `has_structure/<id>` biome tag, and a
regenerated layout in `runtime::regenerated` keyed by its measured template
census. `/the_bumblezone structure <id>` prints any carried declaration and the
game's tag row; `src/lib.rs` registers both Java type ids and places the layout
that matches each declaration's `start_pool`.

Every `.nbt` template stays uncarried (ARR art): each layout is the port's own
clean-room design inside the primary template's measured box, and is proved in
game by placing `pirate_ship` (generic type) and `honey_cave_room` (its own
type) and reading their blocks back; the unmodded control knows neither, and an
inverted `SELFTEST=1` leg exits one.

The 0.1.8 family is unchanged: the hive temple's declaration, its
`has_structure` tag and the regenerated 13x13 honey temple with the jar's
`pillar_processor` length ranges (16..=20 red, 4..=8 orange, 1..=2 yellow) under
its stained-glass markers.

The 0.1.7 family is unchanged: the jar's eight **biome tags**
(`data/the_bumblezone/tags/worldgen/biome/*.json`,
generated from `tools/biome_contract.json` values by `tools/gen_biome_tags.py`, zero jar
bytes) and `/the_bumblezone biome-tag <biome:id> <tag>`: whether the level's live tag
tables put that biome in that tag, read through `LevelRef::biome_in_tag`. The answer is
the game's - vanilla tags, every data pack and this package merged:
`the_bumblezone:hive_pillar in #the_bumblezone:the_bumblezone: true`,
`the_bumblezone:bumbling_beepartments in #the_bumblezone:pillars: false`; an unknown
biome is refused with `unknown biome`.

The 0.1.6 family is unchanged: `/the_bumblezone spawners-decoded <biome:id>` reads the
**game's own decoded spawner table** from the Bumblezone level's biome table through
`LevelRef::biome_spawners` (each category's entries with entity, weight and count range,
plus the decoder's `constant` flag). Unlike `/the_bumblezone spawners`, which prints this
port's compiled contract from the jar, this readout proves the 26.3 decoder
(`BiomeInfo::from_json`) actually holds the authored `natural_mob_spawns`:
`the_bumblezone:hive_pillar spawns decoded: ambient weight=0 (0 entries) axolotls
weight=0 (0 entries) creature weight=80 (4 entries) [minecraft:bee weight=50
count=4..=8; ...] monster weight=26 (5 entries) ...` - all eight declared categories,
empty ones included, sorted by the game as the table does. An unknown biome is refused
with `spawns decoded: unknown biome`.

The 0.1.5 family is unchanged: `/the_bumblezone biome-decoded <biome:id>` reads the same
decoded table's climate and effect colours through `LevelRef::biome_properties`
(temperature, downfall, has precipitation, frozen) and `LevelRef::biome_effects`
(sky, fog, water, water fog): `floral_meadow decoded: temperature=1.85 downfall=0.5
sky=16757248 fog=12638463 water=13429759 water_fog=12351267 precipitation=false
frozen=false`. The grass/foliage palette is not in `BiomeEffects`, so it stays
`blocked(no-headless-client-meshing)`; an unknown biome is refused with `decoded:
unknown biome`.

The 0.1.4 family is unchanged: the nine biome files' **climate, effects and
spawn-cost contract** (`tools/attribute_contract.py` reads the jar's `temperature`,
`downfall`, `has_precipitation`, the six effect colours the 26.3 decoder reads
(`effects.{water,foliage,grass}_color` and the
`minecraft:visual/{sky,fog,water_fog}_color` attributes) and each biome's
`spawn_costs` overlay; `tools/gen_attribute_data.py` compiles them into
`src/attribute_data.rs` and `tools/gen_biomes.py` emits the same values into the
authored biome JSON (spawn costs inside the `natural_mob_spawns` argument, where
26.3 reads them)). `/the_bumblezone biome <biome:id>` prints the parsed contract
in game: `hive_pillar biome: temperature=1.85 downfall=0.5 sky=16759808
fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187`,
plus the `spawn_costs` overlay (`5 entries; minecraft:cave_spider budget=0.02
charge=8; ...`). The jar also names music, a particle and an ambient sound per
biome; no SDK surface registers them, so they stay recorded gaps.

Nothing is packed as stand-in worldgen data. The 172 step entries reference 49
placed ids over 23 configured types: 21 are custom `the_bumblezone:*` types whose
Java bodies place the mod's own blocks, fluids, entities or NBT templates, none
of which this port registers yet; the two vanilla types (`minecraft:tree`,
`minecraft:spring_feature`) still need either the mod's
`roofed_dimension_surface_placement` (no `PlacementModifier` registrar exists) or
the mod's sugar-water fluid. The feature-**type** registrar does exist at this
pin (`Registrar::register_feature_type`), so the family is no longer API-blocked;
each type still needs its Rust implementation and its mod content first, and
`0 carried` in the readout is the honest count until then. The chunk generator
builds only the y-only floor skeleton so far, so decorated worldgen cannot be
censused in this dimension until the noise, biome and ceiling layers land.

Earlier slices: 0.1.5 reads the game's **decoded biome view** through
`LevelRef::biome_properties`/`biome_effects` (`/the_bumblezone biome-decoded <biome:id>`).
0.1.3 re-cuts at pin `7ec3f5b` and adds the **feature-step
contract** (`/the_bumblezone features <biome:id>`: `17 entries in steps
0,3,4,5,6,8; carvers 0; 17 placed ids -> 14 types (0 carried)`; the jar declares
no carvers). 0.1.1 carries the jar's **nine** `worldgen/biome` definitions as
authored 26.3-shape JSON (`tools/biome_contract.json` values →
`tools/gen_biomes.py`) and composes the **seven** `BzBiomeSource` layer families
(base, pillar, scale, blob, pollinated pillar, pollinated fields, merge);
0.1.2 transcribes the nine biome files' **mob spawner lists** (65 entries) as
26.3 `minecraft:gameplay/natural_mob_spawns` values, and
`/the_bumblezone spawners <biome:id>` prints the parsed category weights in
game.

The dimension slice from 0.1.0 is unchanged: it registers the three ids the jar declares:

- `the_bumblezone:the_bumblezone` — the dimension,
- `the_bumblezone:chunk_generator` — its generator,
- `the_bumblezone:biome_source` — its biome source,

using the exact values of the jar's `dimension_type` (`min_y` 0, `height` 256,
`logical_height` 256, `coordinate_scale` 4.0, `ambient_light` 0.15, no skylight, a
ceiling, monster light 11..=11 / block limit 12, no raids, no respawn anchors,
piglins safe, beds work, fixed time 6000).

`/the_bumblezone dimension` is a fail-capable readout: it prints the three ids and
the numbers, and is asserted in game on the modded build, the unmodded control and
an inverted `SELFTEST=1` leg.

The Java terrain shape, configured features, carvers and the client dimension
effects are recorded as gaps in [`notes.md`](notes.md); nothing is faked to fill
them. Note: the original brief said "ten" biomes / "nine" layers, but the artefact
carries **nine** biome files and **seven** `BzBiome*Layer` classes — the artefact
is the authority. The spawner decoder was measured before the carry
(`spawner-decoder-gate.log`): `BiomeInfo::from_json` reads the section for a mod
biome, so this family is carried rather than left blocked.

## Build and verify

Hosted only (Tier G primary, no local cargo on the dev host):

```sh
python3 tools/carry.py --check             # dimension snapshot vs jar vs Rust
python3 tools/biome_contract.py --check    # nine biome ids/tags/families vs jar + Rust
python3 tools/spawner_contract.py --check  # 65 spawner entries vs jar (values only)
python3 tools/gen_spawner_data.py --check  # shipped spawner_data.rs matches the contract
python3 tools/feature_contract.py --check  # carvers + feature steps vs jar (values only)
python3 tools/gen_feature_data.py --check  # shipped feature_data.rs matches the contract
python3 tools/attribute_contract.py --check  # climate + effects + spawn costs vs jar (values only)
python3 tools/gen_attribute_data.py --check  # shipped attribute_data.rs matches the contract
python3 tools/gen_biomes.py --check        # shipped JSON matches every generator
python3 tools/gen_biome_tags.py --check    # shipped tag JSON + tag_data.rs match the contract
python3 tools/structure_contract.py --check  # 11 structure declarations + template censuses + tags vs jar
python3 tools/gen_structure_data.py --check   # shipped structure_data.rs + authored data files match the contract
python3 tools/recipe_contract.py --check   # 181 recipes vs jar: 10 carried, 171 blocked(unported-item)
python3 tools/gen_recipe_data.py --check   # shipped recipe_data.rs + 20 authored recipe files match the contract
python3 tools/check_provenance.py --check  # zero jar-derived asset bytes
bash ports/tools/gh-slice.sh prepare the_bumblezone   # test branch + workflow
bash ports/tools/gh-slice.sh dispatch the_bumblezone  # hosted ladder + e2e
bash ports/tools/gh-slice.sh await the_bumblezone <run-id>
bash ports/tools/gh-slice.sh mirror the_bumblezone <run-id>  # logs + deployed .hmod
```
