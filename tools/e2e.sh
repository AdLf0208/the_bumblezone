#!/usr/bin/env bash
# In-game proof for The Bumblezone: the dimension, its two Java ids, the nine
# carried biomes, the spawner lists, the biome feature-step contract, the
# climate/effects/spawn-cost contract, the game's own decoded view of it
# (hive_pillar in full, then every one of the nine biomes' own palette and cost
# overlay), the eight carried biome tags' membership as the game's tag tables
# answer it, and the structure types placing their regenerated layouts
# (hive_temple, the tiny_structures ship, the cave room on its own type,
# the cell maze of the full structure carry, and the last three layout
# families: the tower on sempiternal_sanctum_blue, the grove on
# cherry_veteran_tree and the arena on ancient_hoops), and the chunk
# generator's final_density (the y-only gradients moved per column by the two
# octave noises: the floor run's top and the ceiling run's bottom), and the
# carried feature type: beehive_beeswax_boundaries writes the level's bottom
# seven and top six layers through /place feature, runs in worldgen (the
# decoration leg), and its four thinned rows (y 5/6 floor, y 250/251 ceiling)
# follow the jar's per-row chance against the tools/wax_oracle.py oracle at three
# independent hive_pillar decoration origins: chunks (216,264), (232,232) and
# (248,216) (the last on a mixed 3x3 biome neighbourhood). The second carried
# feature type, carvable_wax_roads, runs in a force-loaded floral_meadow chunk
# during decoration: its bricks/flower bands and its untouched differential cell
# come from tools/wax_roads_oracle.py (--selftest and --check-e2e gated). The
# third carried feature type, glistering_honey_crystal_ceiling_bands, runs in a
# force-loaded bumbling_beepartments chunk during decoration: its ceiling band
# of glistering_honey_crystal[facing=down] over the filled porous honeycomb
# ceiling bottom, its fillUpward stop and its plain-honeycomb differential
# come from tools/glister_oracle.py (--selftest and --check-e2e gated). The
# fourth carried feature type, wax_and_stone_surface_bands, runs in a
# force-loaded howling_constructs chunk during decoration: its carvable_wax
# grate/bricks bands, its sugar_infused_stone/cobblestone bands, its fillDownward
# depth and its untouched none-band cell come from tools/wax_stone_oracle.py
# (--selftest and --check-e2e gated). The fifth carried feature type,
# layered_block_surface, runs in a force-loaded pollinated_fields chunk during
# decoration: its pile_of_pollen layers 3..8, its rare
# pile_of_pollen_suspicious[dusted=0] cell, its untouched non-pollinated
# differential column and its step-4 readouts come from
# tools/layered_surface_oracle.py (--selftest and --check-e2e gated). The sixth
# carried feature type, pollinated_caves, runs in a force-loaded pollinated_fields
# chunk (-18,-15) during decoration: its cave_air cell, its
# pile_of_pollen[layers=3] cell, its filled_porous shell cell and its untouched
# base filled_porous_honeycomb_block differential cell come from
# tools/pollinated_caves_oracle.py (--selftest and --check-e2e gated). The
# seventh carried feature type, web_wall, runs in a force-loaded
# pollinated_fields chunk (-63,6) during decoration: its northsouth honey_web
# plane and its sticky_honey_residue cells come from tools/web_wall_oracle.py
# (--selftest and --check-e2e gated). The eighth carried feature type,
# sticky_honey_residue_feature, runs in the pollinated_fields chunk (-63,9)
# step 6 through the first custom placement modifier; its cells come from
# tools/sticky_residue_oracle.py. The ninth carried feature type, web_ceiling,
# runs in the force-loaded bumbling_beepartments chunk (-16,-15) during
# decoration: its redstone_honey_web and honey_web ceiling strip comes from
# tools/web_ceiling_oracle.py (--selftest and --check-e2e gated). The tenth
# carried feature type, web_bridge, runs in the force-loaded floral_meadow
# chunk (-15,0) during decoration (the four web_bridge biomes are present in
# its 3x3 chunk columns): its honey_web bridge span comes from
# tools/web_bridge_oracle.py (--selftest and --check-e2e gated). The eleventh
# carried feature type, honey_crystals_feature, runs in the force-loaded
# pollinated_fields chunk (-63,6) step 6 through the third custom placement
# modifier the_bumblezone:random_3d_underground_chunk_placement (the exposed
# super_common chain is proved by the oracle): its honey_crystal cell comes
# from tools/honey_crystals_oracle.py (--selftest and --check-e2e gated).
# 0.1.30 carries the jar's carried-block recipe family: the ten recipes whose
# ingredients and result are carried block items or vanilla items (seven
# vanilla types plus three the_bumblezone:itemstack_smelting_recipe recipes
# translated to minecraft:smelting with their result count; tools/
# recipe_contract.py and tools/gen_recipe_data.py gate them). The
# /the_bumblezone recipes readout prints the carried/blocked contract;
# tools/craft_check.py crafts the four crafting recipes in a real crafting
# table and smelts the six smelting recipes in a furnace at their jar
# cookingtime, with pattern/ingredient controls; the other 171 recipes are
# recorded blocked(unported-item).
# 0.1.31 carries the jar's carried-block loot family: of the 13 carried blocks
# (data/the_bumblezone/horizon/block/), 8 of the 12 jar block loot tables name
# only carried block items or vanilla items and are authored in the 26.4
# loot-table shape in both data roots (tools/loot_contract.py and
# tools/gen_loot_data.py gate them), 4 are recorded blocked(unported-item) and
# pile_of_pollen_suspicious has no table (blocked(brushable-block-entity));
# the jar's three mineable tool tags for the carried blocks are carried too.
# The /the_bumblezone loot readout prints the carried/blocked contract;
# tools/loot_check.py breaks each carried block in survival on the sky
# platform with the right tool (including the filled_porous_honeycomb_block
# silk-touch vs plain pickaxe differential) and asserts the drop record.
#
# GAME/CTL come from the hosted workflow (gh-slice.sh). CONTROL_GAME is the
# same Nightly without the package, so the control leg differs in the package
# alone.
#
#   tools/e2e.sh                      # modded: readouts + block in level -> PASS EXIT:0
#   GAME=$CONTROL_GAME tools/e2e.sh   # control shell: ids unknown -> FAIL EXIT:1
#   SELFTEST=1 tools/e2e.sh           # inverted claims -> FAIL EXIT:1 (must fail)
#   BLOCK_SELFTEST=1 tools/e2e.sh     # inverted block assertion -> FAIL EXIT:1
#
# The game runs --offscreen (a window-less renderer under the hosted Xvfb), so
# the tag leg also captures a baseline and a post-readout frame into SHOT_DIR;
# the frames are read-open by the agent, hashed, and deleted locally.
#
# When CONTROL_GAME is set, the default leg launches it too and asserts the
# mod commands are unknown there (the differential control), inside this run.
set -uo pipefail
export LC_ALL=C

CAMPAIGN=/home/adlf/Desktop/all_the_mods_10_rust_rewrite
PORT=$CAMPAIGN/ports/the_bumblezone
CTL=${CTL:-}
GAME=${GAME:-}
CONTROL_GAME=${CONTROL_GAME:-}
RES=${RES:-${HORIZON_RES:-/home/adlf/Desktop/horizon/.local/horizon-client/26.3}}
E2E_TMP=${E2E_TMP:-/tmp/opencode}
SHOT_DIR=${SHOT_DIR:-$E2E_TMP/the_bumblezone-shots}
SELFTEST=${SELFTEST:-0}
BLOCK_SELFTEST=${BLOCK_SELFTEST:-0}
DIMENSION=the_bumblezone:the_bumblezone
GENERATOR=the_bumblezone:chunk_generator
BIOME_SOURCE=the_bumblezone:biome_source
PROBE="/the_bumblezone dimension 0 8 0 20261105"
SPAWN_PROBE="/the_bumblezone spawners the_bumblezone:hive_pillar"
FEATURE_PROBE="/the_bumblezone features the_bumblezone:hive_pillar"
# The carried carvable_wax_roads feature (floral_meadow step 0, empty placement
# list, configured biome the_bumblezone:floral_meadow): the force-loaded chunk
# (-15,0) at [-240,0,0] and the cells tools/wax_roads_oracle.py --plan 20261105
# -15 0 derives. The oracle's --check-e2e gate below verifies every one.
FLORAL_X=-240
FLORAL_Z=0
WAXROADS_BRICKS_CELL="-239 42 10"
WAXROADS_FLOWER_CELL="-238 42 9"
WAXROADS_DIFF_CELL="-237 39 1"
WAXROADS_MIDDLE_CELL="-239 100 10"
WAXROADS_BIOME="| biome the_bumblezone:floral_meadow (6)"
WAXROADS_DIFF_BIOME="| biome the_bumblezone:bumbling_beepartments (8)"
WAXROADS_FLORAL_READOUT="the_bumblezone:floral_meadow features: 22 entries in steps 0,3,4,5,6,7,8; carvers 0; 22 placed ids -> 13 types (3 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:carvable_wax_roads (step 0); carried the_bumblezone:web_wall (step 5)"
# The carried glistering_honey_crystal_ceiling_bands feature (bumbling_beepartments
# step 0, empty placement list, configured biome the_bumblezone:bumbling_beepartments):
# the force-loaded chunk (-16,-15) at [-256,0,-240], its readout cell at the
# chunk centre, and the ceiling cells tools/glister_oracle.py --plan 20261105
# -16 -15 derives. The oracle's --check-e2e gate below verifies every one.
GLISTER_X=-256
GLISTER_Z=-240
GLISTER_CENTER_X=-248
GLISTER_CENTER_Z=-232
GLISTER_CELL="-256 125 -228"
GLISTER_TOP_CELL="-256 126 -228"
GLISTER_ABOVE_CELL="-256 127 -228"
GLISTER_BELOW_CELL="-256 124 -228"
GLISTER_DIFF_CELL="-256 115 -229"
GLISTER_BIOME="| biome the_bumblezone:bumbling_beepartments (8)"
GLISTER_BUMBLING_READOUT="the_bumblezone:bumbling_beepartments features: 12 entries in steps 0,3,4,5,6,8; carvers 0; 12 placed ids -> 10 types (5 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_ceiling_middle (step 5); carried the_bumblezone:sticky_honey_residue_feature (step 6)"
# The carried wax_and_stone_surface_bands feature (howling_constructs step 0,
# empty placement list, configured biome the_bumblezone:howling_constructs):
# the force-loaded chunk (-64,-20) at [-1024,0,-320], the chunk-centre readout
# cell, and the surface cells tools/wax_stone_oracle.py --plan 20261105 -64 -20
# derives. The oracle's --check-e2e gate below verifies every one.
WAXSTONE_X=-1024
WAXSTONE_Z=-320
WAXSTONE_CENTER_X=-1016
WAXSTONE_CENTER_Z=-312
WAXSTONE_GRATE_CELL="-1012 33 -312"
WAXSTONE_GRATE_BOTTOM_CELL="-1012 29 -312"
WAXSTONE_GRATE_STOP_CELL="-1012 28 -312"
WAXSTONE_BRICKS_CELL="-1018 33 -309"
WAXSTONE_STONE_CELL="-1024 38 -320"
WAXSTONE_COBBLE_CELL="-1010 32 -320"
WAXSTONE_NONE_CELL="-1024 37 -319"
WAXSTONE_MIDDLE_CELL="-1016 100 -312"
WAXSTONE_BIOME="| biome the_bumblezone:howling_constructs (7)"
WAXSTONE_HOWLING_READOUT="the_bumblezone:howling_constructs features: 27 entries in steps 0,3,4,5,6,7,8; carvers 0; 27 placed ids -> 14 types (7 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:wax_and_stone_surface_bands (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:honey_crystals_rare (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6); carried the_bumblezone:sticky_honey_residue_common_ceiling (step 6); carried the_bumblezone:sticky_honey_residue_common_floor (step 6)"
# The carried layered_block_surface feature (pollinated_fields step 4,
# configured feature the_bumblezone:pollinated_surface_thin, empty placement
# list, configured biome the_bumblezone:pollinated_fields): the force-loaded
# chunk (-3,1) at [-48,0,16], its chunk-centre readout cell, and the surface
# cells tools/layered_surface_oracle.py --plan 20261105 -3 1 derives. The
# oracle's --check-e2e gate below verifies every one.
POLLEN_X=-48
POLLEN_Z=16
POLLEN_CENTER_X=-40
POLLEN_CENTER_Z=24
POLLEN_RARE_CELL="-40 61 18"
POLLEN_LAYER8_CELL="-42 59 17"
POLLEN_LAYER5_CELL="-48 56 16"
POLLEN_LAYER3_CELL="-48 65 25"
POLLEN_LAYER7_CELL="-45 55 16"
POLLEN_DIFF_CELL="-239 43 10"
POLLEN_BIOME="| biome the_bumblezone:pollinated_fields (2)"
POLLEN_FIELDS_READOUT="the_bumblezone:pollinated_fields features: 19 entries in steps 0,3,4,5,6,7,8; carvers 0; 19 placed ids -> 13 types (6 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_caves (step 0); carried the_bumblezone:pollinated_surface_thin (step 4); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:honey_crystals_rare (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6)"
POLLEN_PILLAR_READOUT="the_bumblezone:pollinated_pillar features: 14 entries in steps 0,3,4,5,6,8; carvers 0; 14 placed ids -> 13 types (6 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:pollinated_caves (step 0); carried the_bumblezone:pollinated_surface_thick (step 4); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:honey_crystals_rare (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6)"
# The carried pollinated_caves feature (pollinated_fields / pollinated_pillar
# step 0, configured feature {}, empty placement list, configured biomes
# the_bumblezone:pollinated_fields and :pollinated_pillar): the force-loaded
# pollinated_fields chunk (-18,-15) at [-288,0,-240] whose base surface is
# filled_porous_honeycomb_block, its chunk-centre readout cell, and the cells
# tools/pollinated_caves_oracle.py --plan 20261105 -18 -15 derives. The
# oracle's --check-e2e gate below verifies every one.
POLLEN_CAVE_X=-288
POLLEN_CAVE_Z=-240
POLLEN_CAVE_CENTER_X=-280
POLLEN_CAVE_CENTER_Z=-232
POLLEN_CAVE_CELL="-288 31 -234"
POLLEN_CAVE_PILE_CELL="-288 30 -234"
POLLEN_CAVE_SHELL_CELL="-288 29 -232"
POLLEN_CAVE_DIFF_CELL="-288 36 -240"
POLLEN_CAVE_BIOME="| biome the_bumblezone:pollinated_fields (2)"
# The carried web_wall feature (pollinated_fields step 5, placed feature with
# the vanilla count 5 / height_range above_bottom 48..below_top 16 / biome
# chain): the force-loaded pollinated_fields chunk (-63,6) at [-1008,0,96]
# whose middle (-1000,223,104) is step-0 cave_air; the 4th height draw (y 223)
# grows an X-axis (northsouth) plane of 3 honey_web cells and places 5
# sticky_honey_residue cells. tools/web_wall_oracle.py --plan derives every
# cell and --check-e2e verifies them.
WEB_WALL_X=-1008
WEB_WALL_Z=96
WEB_WALL_CENTER_X=-1000
WEB_WALL_CENTER_Z=104
WEB_WALL_CELL="-1000 223 104"
WEB_WALL_LOW_CELL="-1000 221 104"
WEB_WALL_STICKY_CELL="-1004 226 100"
WEB_WALL_DIFF_CELL="-1000 224 104"
WEB_WALL_BIOME="| biome the_bumblezone:pollinated_fields (2)"
# The carried sticky_honey_residue_feature (pollinated_fields step 6, placed
# feature with rarity_filter 3 / the port's random_3d_cluster_placement count
# 1 allow_underwater false / biome): since 0.1.29 the step-6 order carries the
# honey_crystals placed features before the sticky residue features, so
# sticky_honey_residue_feature is index 4. The pinned chunk is the
# pollinated_fields chunk (-63,9) at [-1008,0,144] (its 3x3 neighbourhood is
# pollinated_fields alone): its rarity roll 0.096 passes, clusters at y 187
# and 179 emit 207 positions and place 22 sticky_honey_residue cells;
# (-1000,197,154) is sticky_honey_residue[up=true,north=true,west=true] and
# (-1000,195,156) is an emitted position that stayed air (no full face).
# tools/sticky_residue_oracle.py --plan derives every cell and --check-e2e
# verifies them.
STICKY_RESIDUE_X=-1008
STICKY_RESIDUE_Z=144
STICKY_RESIDUE_CENTER_X=-1000
STICKY_RESIDUE_CENTER_Z=152
STICKY_RESIDUE_CELL="-1000 197 154"
STICKY_RESIDUE_DIFF_CELL="-1000 195 156"
STICKY_RESIDUE_BIOME="| biome the_bumblezone:pollinated_fields (2)"
# The carried honey_crystals_feature (step 6 index 0 honey_crystals_rare in
# pollinated_fields through the custom random_3d_underground_chunk_placement
# count 1 + biome; the exposed super_common uses the vanilla count 25 +
# count 200 + in_square + height_range 20..245 chain in crystal_canyon). In
# the force-loaded pollinated_fields chunk (-63,6) at [-1008,0,96], after step
# 0's pollinated_caves, step 4's pollinated_surface_thin and step 5's
# web_wall, honey_crystals_rare emits 362 positions (centres y 43, 43) and
# places one honey_crystal[facing=down,waterlogged=false] at (-1004,43,109)
# on the honeycomb block above; the emitted cave_air cell (-1008,44,107) has a
# sturdy west support but the exact minecraft:air cell seven blocks above
# refuses it. tools/honey_crystals_oracle.py --plan derives the cell and
# --check-e2e verifies it.
HONEY_CRYSTAL_CENTER_X=-1000
HONEY_CRYSTAL_CENTER_Z=104
HONEY_CRYSTAL_CELL="-1004 43 109"
HONEY_CRYSTAL_DIFF_CELL="-1008 44 107"
HONEY_CRYSTAL_BIOME="| biome the_bumblezone:pollinated_fields (2)"
# The carried web_ceiling feature (bumbling_beepartments step 5, placed
# feature the_bumblezone:web_ceiling_middle with the vanilla count 90 /
# in_square / height_range absolute 100..136 / environment_scan chain): the
# same force-loaded bumbling_beepartments chunk (-16,-15) at [-256,0,-240]
# the glister leg uses. After 0.1.28 added web_bridge_lower/upper to step 5,
# web_ceiling_middle is step-5 index 3; copy 70 draws in_square (0, 12) and
# height 122, emitting the air cell (-256,124,-228) under the glistering
# crystal at (-256,125,-228), and writes one 5-cell Z strip: redstone_honey_web
# with power=0 at y 124..122 and honey_web at y 121..120. The air differential
# cell (-256,100,-231) stays air. tools/web_ceiling_oracle.py --plan derives
# every cell and --check-e2e verifies them.
WEB_CEILING_X=-256
WEB_CEILING_Z=-240
WEB_CEILING_CENTER_X=-248
WEB_CEILING_CENTER_Z=-232
WEB_CEILING_REDSTONE_CELL="-256 124 -228"
WEB_CEILING_HONEY_CELL="-256 120 -228"
WEB_CEILING_DIFF_CELL="-256 100 -231"
WEB_CEILING_BIOME="| biome the_bumblezone:bumbling_beepartments (8)"
# The carried web_bridge feature (crystal_canyon / hive_pillar / hive_wall /
# sugar_water_floor step 5, placed features the_bumblezone:web_bridge_lower
# and web_bridge_upper with the jar's weighted_list count / fixed_offset
# [8,0,8] / trapezoid height_range / matching_blocks air chain): the same
# force-loaded floral_meadow chunk (-15,0) at [-240,0,0] the wax-roads leg
# uses (its 3x3 chunk columns include the four web_bridge biomes, so the
# decoration runs both placed features). The upper count draw is 1 at y 151,
# origin (-232,151,8); the bridge spans the air between the solid walls at
# x -241 and x -224: start (-241,151,8), end (-224,147,8), absDx 17, dy -4,
# base 4, writing 94 honey_web[eastwest=true] cells (93 in chunk) and 9
# sticky_honey_residue cells. Pinned cells: (-240,151,8), (-232,150,8) and
# (-225,148,8) honey_web[eastwest=true]; the origin (-232,151,8) and
# (-232,147,8) stay air. tools/web_bridge_oracle.py re-derives every cell and
# --check-e2e pinned the cells below before launch.
WEB_BRIDGE_X=-240
WEB_BRIDGE_Z=0
WEB_BRIDGE_CENTER_X=-232
WEB_BRIDGE_CENTER_Z=8
WEB_BRIDGE_CELL="-240 151 8"
WEB_BRIDGE_MID_CELL="-232 150 8"
WEB_BRIDGE_END_CELL="-225 148 8"
WEB_BRIDGE_ORIGIN_CELL="-232 151 8"
WEB_BRIDGE_DIFF_CELL="-232 147 8"
WEB_BRIDGE_BIOME="| biome the_bumblezone:floral_meadow (6)"
WEB_BRIDGE_CRYSTAL_READOUT="the_bumblezone:crystal_canyon features: 22 entries in steps 0,3,4,5,6,7,8; carvers 0; 22 placed ids -> 14 types (8 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_bridge_lower (step 5); carried the_bumblezone:web_bridge_upper (step 5); carried the_bumblezone:honey_crystals_super_common (step 6); carried the_bumblezone:honey_crystals_common (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6); carried the_bumblezone:sticky_honey_residue_common (step 6)"
WEB_BRIDGE_HIVE_PILLAR_READOUT="the_bumblezone:hive_pillar features: 17 entries in steps 0,3,4,5,6,8; carvers 0; 17 placed ids -> 14 types (6 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_bridge_lower (step 5); carried the_bumblezone:web_bridge_upper (step 5); carried the_bumblezone:honey_crystals_uncommon (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6)"
WEB_BRIDGE_HIVE_WALL_READOUT="the_bumblezone:hive_wall features: 17 entries in steps 0,3,4,5,6,8; carvers 0; 17 placed ids -> 14 types (6 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_bridge_lower (step 5); carried the_bumblezone:web_bridge_upper (step 5); carried the_bumblezone:honey_crystals_common (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6)"
WEB_BRIDGE_SUGAR_READOUT="the_bumblezone:sugar_water_floor features: 22 entries in steps 0,3,4,5,6,7,8; carvers 0; 22 placed ids -> 14 types (6 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_bridge_lower (step 5); carried the_bumblezone:web_bridge_upper (step 5); carried the_bumblezone:honey_crystals_rare (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6)"
BIOME_PROBE="/the_bumblezone biome the_bumblezone:hive_pillar"
BIOME_EXPECTED="the_bumblezone:hive_pillar biome: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187"
SD_PROBE="/the_bumblezone spawners-decoded the_bumblezone:hive_pillar"
TAG_PROBE="/the_bumblezone biome-tag the_bumblezone:hive_pillar #the_bumblezone:the_bumblezone"
TAG_FALSE_PROBE="/the_bumblezone biome-tag the_bumblezone:bumbling_beepartments #the_bumblezone:pillars"
TAG_UNKNOWN_PROBE="/the_bumblezone biome-tag the_bumblezone:no_such_biome #the_bumblezone:the_bumblezone"
# The carried recipe contract readout: the jar's 181 recipe files, 10 carried
# (authored 26.3 recipe JSON from tools/recipe_contract.json), 171 recorded
# blocked(unported-item). The in-game crafting/furnace leg below proves the
# carried recipes behave as declared.
RECIPES_PROBE="/the_bumblezone recipes"
RECIPES_EXPECTED="the_bumblezone recipes: 10 carried of 181; 171 blocked(unported-item); beehive_beeswax_to_bee_nest.json -> minecraft:bee_nest x1 (minecraft:crafting_shaped); carvable_wax/from_honeycomb.json -> the_bumblezone:carvable_wax x1 (minecraft:crafting_shaped); carvable_wax/from_smelting_beehive_beeswax.json -> the_bumblezone:carvable_wax x1 (minecraft:smelting 160t 0.08xp); cobblestone_smelting_sugar_infused_cobblestone.json -> minecraft:cobblestone x1 (minecraft:smelting 50t 0.05xp); honey_web.json -> the_bumblezone:honey_web x1 (minecraft:crafting_shaped); redstone_honey_web/from_honey_web.json -> the_bumblezone:redstone_honey_web x1 (minecraft:crafting_shapeless); sticky_honey_residue/from_smelting_glistering_honey_crystal.json -> the_bumblezone:sticky_honey_residue x9 (minecraft:smelting 1000t 6.00xp); sticky_honey_residue/from_smelting_honey_block.json -> the_bumblezone:sticky_honey_residue x6 (minecraft:smelting 520t 4.00xp); sticky_honey_residue/from_smelting_honey_crystal.json -> the_bumblezone:sticky_honey_residue x4 (minecraft:smelting 420t 3.70xp); stone_smelting_sugar_infused_stone.json -> minecraft:stone x1 (minecraft:smelting 50t 0.05xp)"
# The carried block-loot contract readout: the jar's 13 carried blocks, 8 of
# the 12 carried-block tables carried (authored 26.4 loot JSON from
# tools/loot_contract.json), 4 recorded blocked(unported-item), 1 no table
# blocked(brushable-block-entity), and the jar's three mineable tool tags.
LOOT_PROBE="/the_bumblezone loot"
LOOT_EXPECTED="the_bumblezone loot: 8 carried of 12 carried-block tables of 157 jar loot tables; 4 blocked(unported-item); 1 no table blocked(brushable-block-entity); the_bumblezone:beehive_beeswax [blocks/beehive_beeswax.json] -> the_bumblezone:beehive_beeswax x1; the_bumblezone:filled_porous_honeycomb_block [blocks/filled_porous_honeycomb_block.json] -> silk_touch the_bumblezone:filled_porous_honeycomb_block x1 | else minecraft:honeycomb x1 + the_bumblezone:porous_honeycomb_block x1; the_bumblezone:honey_web [blocks/honey_web.json] -> nothing; the_bumblezone:porous_honeycomb_block [blocks/porous_honeycomb_block.json] -> the_bumblezone:porous_honeycomb_block x1; the_bumblezone:redstone_honey_web [blocks/redstone_honey_web.json] -> nothing; the_bumblezone:sticky_honey_residue [blocks/sticky_honey_residue.json] -> nothing; the_bumblezone:sugar_infused_cobblestone [blocks/sugar_infused_cobblestone.json] -> the_bumblezone:sugar_infused_cobblestone x1; the_bumblezone:sugar_infused_stone [blocks/sugar_infused_stone.json] -> the_bumblezone:sugar_infused_stone x1; tool tag minecraft:mineable/axe -> the_bumblezone:beehive_beeswax; tool tag minecraft:mineable/pickaxe -> the_bumblezone:sugar_infused_cobblestone, the_bumblezone:sugar_infused_stone; tool tag minecraft:mineable/shovel -> the_bumblezone:pile_of_pollen, the_bumblezone:pile_of_pollen_suspicious"
# The game's own decode of the authored natural_mob_spawns, category by
# category (the decoder sorts categories by name and keeps every declared one,
# so the five empty ones print too): the jar's hive_pillar values, which the
# compiled contract above also carries. Range counts keep both bounds.
SD_EXPECTED="the_bumblezone:hive_pillar spawns decoded: ambient weight=0 (0 entries) axolotls weight=0 (0 entries) creature weight=80 (4 entries) [minecraft:bee weight=50 count=4..=8; the_bumblezone:honey_slime weight=20 count=1..=3; the_bumblezone:beehemoth weight=5 count=1..=1; the_bumblezone:variant_bee weight=5 count=1..=2] misc weight=0 (0 entries) monster weight=26 (5 entries) [minecraft:slime weight=20 count=1..=1; minecraft:spider weight=2 count=1..=1; minecraft:cave_spider weight=1 count=1..=1; minecraft:enderman weight=2 count=1..=1; minecraft:phantom weight=1 count=1..=1] underground_water_creature weight=0 (0 entries) water_ambient weight=0 (0 entries) water_creature weight=0 (0 entries)"
COSTS_EXPECTED="the_bumblezone:hive_pillar costs: 5 entries; minecraft:cave_spider budget=0.02 charge=8; minecraft:enderman budget=0.02 charge=3; minecraft:phantom budget=0.01 charge=2.5; minecraft:slime budget=0.1 charge=1; minecraft:spider budget=0.03 charge=8"
# Every carried biome's exact readout, independent of the package: values read
# from the jar by tools/attribute_contract.py, formatted as the readout prints
# them (f64 Display: 3.0 -> 3, 0.015 -> 0.015). One row per biome:
#   <biome>|<biome line>|<spawn-cost line>
BIOME_CASES=(
    "hive_pillar|the_bumblezone:hive_pillar biome: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187|the_bumblezone:hive_pillar costs: 5 entries; minecraft:cave_spider budget=0.02 charge=8; minecraft:enderman budget=0.02 charge=3; minecraft:phantom budget=0.01 charge=2.5; minecraft:slime budget=0.1 charge=1; minecraft:spider budget=0.03 charge=8"
    "hive_wall|the_bumblezone:hive_wall biome: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187|the_bumblezone:hive_wall costs: 5 entries; minecraft:cave_spider budget=0.02 charge=8; minecraft:enderman budget=0.02 charge=3; minecraft:phantom budget=0.01 charge=2.5; minecraft:slime budget=0.1 charge=1; minecraft:spider budget=0.03 charge=8"
    "pollinated_fields|the_bumblezone:pollinated_fields biome: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187|the_bumblezone:pollinated_fields costs: 3 entries; minecraft:enderman budget=0.02 charge=3; minecraft:phantom budget=0.015 charge=2; minecraft:slime budget=0.1 charge=1"
    "pollinated_pillar|the_bumblezone:pollinated_pillar biome: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187|the_bumblezone:pollinated_pillar costs: 4 entries; minecraft:cave_spider budget=0.02 charge=8; minecraft:phantom budget=0.01 charge=2.5; minecraft:slime budget=0.1 charge=1; minecraft:spider budget=0.03 charge=8"
    "sugar_water_floor|the_bumblezone:sugar_water_floor biome: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187|the_bumblezone:sugar_water_floor costs: 3 entries; minecraft:enderman budget=0.02 charge=3; minecraft:phantom budget=0.01 charge=2; minecraft:slime budget=0.1 charge=1"
    "crystal_canyon|the_bumblezone:crystal_canyon biome: temperature=1.85 downfall=0.5 sky=16757248 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187|the_bumblezone:crystal_canyon costs: 3 entries; minecraft:enderman budget=0.02 charge=3; minecraft:phantom budget=0.01 charge=2; minecraft:slime budget=0.1 charge=1"
    "floral_meadow|the_bumblezone:floral_meadow biome: temperature=1.85 downfall=0.5 sky=16757248 fog=12638463 water=13429759 water_fog=12351267 foliage=2414649 grass=2883417|the_bumblezone:floral_meadow costs: 4 entries; minecraft:enderman budget=0.02 charge=3; minecraft:phantom budget=0.01 charge=2; minecraft:slime budget=0.1 charge=1; the_bumblezone:rootmin budget=0.1 charge=1"
    "howling_constructs|the_bumblezone:howling_constructs biome: temperature=1.85 downfall=0.5 sky=16757248 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187|the_bumblezone:howling_constructs costs: 3 entries; minecraft:enderman budget=0.01 charge=3; minecraft:phantom budget=0.06 charge=2; minecraft:slime budget=0.1 charge=1"
    "bumbling_beepartments|the_bumblezone:bumbling_beepartments biome: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187|the_bumblezone:bumbling_beepartments costs: 0 entries"
)
# The six-biome majority values, used only by the inverted SELFTEST claim.
MAJORITY_SKY=16759808
MAJORITY_PALETTE="foliage=7593531 grass=7600187"

[ -n "$CTL" ] && [ -n "$GAME" ] || { echo "missing CTL/GAME: eval \"\$(ports/tools/hosted workflow env (gh-slice.sh) the_bumblezone)\"" >&2; exit 1; }
[ -x "$CTL" ] || { echo "missing horizon-ctl: $CTL" >&2; exit 1; }
[ -x "$GAME" ] || { echo "missing horizon-client: $GAME" >&2; exit 1; }
[ -d "$RES/assets" ] || { echo "missing prepared resources: $RES" >&2; exit 1; }

say() { echo "== $* =="; }
fail() { echo "FAIL: $*" >&2; exit 1; }

# The thinned-row masks this harness asserts must agree with the independent
# Python oracle for all three decorated hive_pillar chunks: (216,264),
# (232,232) and (248,232).
python3 "$(dirname "$0")/wax_oracle.py" --check-e2e "$0" \
    || fail "the thinned-row harness masks disagree with tools/wax_oracle.py"
python3 "$(dirname "$0")/wax_roads_oracle.py" --check-e2e "$0" \
    || fail "the wax-roads harness cells disagree with tools/wax_roads_oracle.py"
python3 "$(dirname "$0")/glister_oracle.py" --check-e2e "$0" \
    || fail "the glistering-ceiling harness cells disagree with tools/glister_oracle.py"
python3 "$(dirname "$0")/wax_stone_oracle.py" --check-e2e "$0" \
    || fail "the wax-and-stone harness cells disagree with tools/wax_stone_oracle.py"
python3 "$(dirname "$0")/layered_surface_oracle.py" --check-e2e "$0" \
    || fail "the layered-surface harness cells disagree with tools/layered_surface_oracle.py"
python3 "$(dirname "$0")/pollinated_caves_oracle.py" --check-e2e "$0" \
    || fail "the pollinated-caves harness cells disagree with tools/pollinated_caves_oracle.py"
python3 "$(dirname "$0")/web_wall_oracle.py" --check-e2e "$0" \
    || fail "the web-wall harness cells disagree with tools/web_wall_oracle.py"
python3 "$(dirname "$0")/sticky_residue_oracle.py" --check-e2e "$0" \
    || fail "the sticky-residue harness cells disagree with tools/sticky_residue_oracle.py"
python3 "$(dirname "$0")/web_ceiling_oracle.py" --check-e2e "$0" \
    || fail "the web-ceiling harness cells disagree with tools/web_ceiling_oracle.py"
python3 "$(dirname "$0")/web_bridge_oracle.py" --check-e2e "$0" \
    || fail "the web-bridge harness cells disagree with tools/web_bridge_oracle.py"
python3 "$(dirname "$0")/honey_crystals_oracle.py" --check-e2e "$0" \
    || fail "the honey-crystals harness cells disagree with tools/honey_crystals_oracle.py"
python3 "$(dirname "$0")/gen_recipe_data.py" --check \
    || fail "the authored recipe files disagree with tools/recipe_contract.json"
python3 "$(dirname "$0")/gen_loot_data.py" --check \
    || fail "the authored loot tables and mineable tags disagree with tools/loot_contract.json"

SCRATCH=$(mktemp -d "$E2E_TMP/the_bumblezone-e2e.XXXXXX")
export HORIZON_HOME=$SCRATCH/game
export HORIZON_LAUNCHER_HOME=$SCRATCH/launcher
export XDG_DATA_HOME=$SCRATCH/data
export XDG_CONFIG_HOME=$SCRATCH/config
export HORIZON_NO_AUDIO=1
export HORIZON_LAUNCHER_NO_SELF_UPDATE=1
SOCK=$E2E_TMP/the_bumblezone-e2e-$$.sock
mkdir -p "$SCRATCH" "$(dirname "$SOCK")" "$XDG_CONFIG_HOME" "$SHOT_DIR"
rm -f "$SOCK"
cd "$SCRATCH"

ctl() { "$CTL" --socket "$SOCK" "$@"; }
# <x> <y> <z> <block-substring>: the ctl block read once the client world shows
# it. ctl block reads the client level (agent block_json -> self.world), which
# applies a big /place's block updates over several ticks; the server-side
# `if block` is authoritative immediately, so this bounded wait reconciles the
# two instead of racing them.
settled_block() {
    local x=$1 y=$2 z=$3 want=$4 i state=""
    for i in $(seq 1 60); do
        state=$(ctl block "$x" "$y" "$z" 2>&1 | tr -d '\n')
        if grep -Fq "$want" <<<"$state"; then break; fi
        ctl wait 5 >/dev/null
    done
    echo "$state"
}
# <x> <y> <z>: the ctl block read once the client world shows a loaded, non-air
# block. The surface layer may repaint a run top, so the density legs assert
# solidity here and the surface leg below reads the materials.
settled_solid() {
    local x=$1 y=$2 z=$3 i state=""
    for i in $(seq 1 60); do
        state=$(ctl block "$x" "$y" "$z" 2>&1 | tr -d '\n')
        if grep -Fq '"loaded":true' <<<"$state" && ! grep -Fq '"block":"minecraft:air"' <<<"$state"; then break; fi
        ctl wait 5 >/dev/null
    done
    echo "$state"
}
# <x> <z> <block> <max>: the lowest y of <block> in the column, coarse (step 4)
# then fine (+-3) - the temple/ship scans' pattern as one helper. Prints nothing
# when the block is absent up to <max>.
find_block_y() {
    local x=$1 z=$2 block=$3 max=$4 y fine reply found=""
    for y in $(seq 0 4 "$max"); do
        reply=$(ctl command "execute in minecraft:overworld if block $x $y $z $block run say BZ_SCAN_$y" 2>&1 | tr -d '\n')
        if grep -q "BZ_SCAN_$y" <<<"$reply"; then
            for fine in $(seq $((y - 3)) $((y + 3))); do
                [ "$fine" -ge 0 ] || continue
                reply=$(ctl command "execute in minecraft:overworld if block $x $fine $z $block run say BZ_FINE_$fine" 2>&1 | tr -d '\n')
                if grep -q "BZ_FINE_$fine" <<<"$reply"; then found=$fine; break; fi
            done
            break
        fi
    done
    echo "$found"
}
cleanup() {
    rc=$?
    ctl quit >/dev/null 2>&1 || true
    sleep 1
    rm -rf "$SCRATCH" || true
    rm -f "$SOCK"
    echo "EXIT:$rc"
}
trap cleanup EXIT

say "launch (offscreen, creative, seed 20261105)"
if ! "$CTL" --socket "$SOCK" launch \
    --game "$GAME" --world BumblezoneE2E --seed 20261105 --creative --offscreen --wait \
    --resources "$RES" --game-dir "$SCRATCH/game" \
    > "$SCRATCH/launch.json" 2> "$SCRATCH/launch.err"; then
    echo "launch reply: $(cat "$SCRATCH/launch.json" 2>/dev/null)" >&2
    tail -25 "$SCRATCH/game/logs/latest.log" >&2 || true
    echo "launch log diagnostics:" >&2
    grep -nE "resource packs failed|failed to load|left out|not read|refused|Horizon:" "$SCRATCH/game/logs/latest.log" 2>/dev/null | tail -40 >&2 || true
    fail "the game did not launch"
fi
jq -c '{dimension, creative, ok: .launch.ok}' "$SCRATCH/launch.json" || true
ctl wait-ready 180 >/dev/null || fail "the game did not become ready"
state=$(ctl state)
jq -r '{dimension, screen: .screen, server: .server.dimension}' <<<"$state"
[ "$(jq -r '.screen' <<<"$state")" = "playing" ] || fail "not in the world"
echo "start dimension: $(jq -r '.dimension' <<<"$state")"

say "the registered level takes a block (an id only this package produces)"
reply=$(ctl command "execute in $DIMENSION run forceload add 8 8" 2>&1 | tr -d '\n')
echo "execute in $DIMENSION run forceload: $reply"
if grep -qi "unknown dimension" <<<"$reply"; then
    # Control (unmodded) leg: the mod command must be unknown too, not just the
    # dimension. Prove the readout id is refused before failing the control.
    ctl chat "$PROBE" >/dev/null
    c=""
    for i in $(seq 1 20); do
        c=$(ctl messages 10 | jq -r '.chat[]?')
        if grep -qi "Unknown or incomplete command" <<<"$c"; then break; fi
        ctl wait 1 >/dev/null
    done
    echo "control probe $PROBE: $c"
    grep -qi "Unknown or incomplete command" <<<"$c" \
        || fail "control: the mod command was accepted: $c"
    fail "$DIMENSION is unknown to this game (control command refused as expected): $reply"
fi
ready=0
for i in $(seq 1 60); do
    # y=150 sits inside the solid mass at (8,8) now that the biome term fills
    # the column, so the probe asks whether the chunk is there by reading the
    # terrain block the generator writes.
    reply=$(ctl command "execute in $DIMENSION if block 8 150 8 minecraft:honeycomb_block run say BZ_LOADED_$i" 2>&1 | tr -d '\n')
    if grep -q "BZ_LOADED_$i" <<<"$reply"; then ready=1; break; fi
    ctl wait 5 >/dev/null
done
if [ "$ready" != 1 ]; then
    # The log says why a level did not open (a refused stem, a pack file it
    # left out): print it before failing so the evidence carries the reason.
    echo "--- game log after the $DIMENSION probe ---"
    ctl logs --lines 300 2>&1 | tail -200 || true
    fail "the $DIMENSION chunk at 8,8 never loaded"
fi

# The terrain probes read columns outside the spawn chunks; an unloaded chunk
# answers `if block` false with no message, so those chunks are force-loaded
# first (the same ticket the 8,8 forceload above takes) and given a moment.
ctl command "execute in $DIMENSION run forceload add 52 40" >/dev/null
ctl command "execute in $DIMENSION run forceload add 28 -13" >/dev/null
ctl wait 20 >/dev/null

reply=$(ctl command "execute in $DIMENSION run setblock 8 8 8 minecraft:glass" 2>&1 | tr -d '\n')
echo "execute in $DIMENSION run setblock: $reply"
grep -qi "unknown dimension" <<<"$reply" && fail "$DIMENSION is unknown to this game: $reply"
ctl wait 4 >/dev/null
reply=$(ctl command "execute in $DIMENSION if block 8 8 8 minecraft:glass run say BZ_GLASS_OK" 2>&1 | tr -d '\n')
echo "read back: $reply"
if [ "$BLOCK_SELFTEST" = 1 ]; then
    grep -q "BZ_GLASS_OK" <<<"$reply" \
        && fail "BLOCK_SELFTEST: the glass is present; the inverted assertion expected air (selftest, must fail)"
    echo "BLOCK_SELFTEST: no glass (unexpected)"
else
    grep -q "BZ_GLASS_OK" <<<"$reply" || fail "the glass written in $DIMENSION does not read back: $reply"
fi

say "the biome function and the two noises shape every column (terrain layers)"
# The terrain layers are the jar's final_density (tools/terrain_contract.json
# carries the six density functions, the two noises' octave config and the
# Java biome_function's 5x5 depth table; src/runtime.rs the constants): two
# solid runs per column - the floor run from the bottom and the ceiling run
# from the top - moved per column by the two noises and by the biome term.
# The term is a 5x5 weighted average of biome depths / 60, so it is large where
# one deep biome dominates (hive_pillar 22 -> +2.57) and near zero only where
# the window averages out. Pinned by tools/terrain_noise.py --probe (an
# independent Python sampler), not assumed:
#   (0,0)   term +2.3091: the column is solid except the carried
#           pollinated_caves step-0 carve (pile_of_pollen[layers=3] at y 46,
#           cave_air at 47..52; the 3x3 neighbourhood holds pollinated biomes).
#   (14,0)  term +2.2438: the noise-only slab (41/231) becomes a cave 102..119.
#   (52,40) term -0.3721: the floor drops 40 -> 33 and the ceiling rises 236 -> 240.
#   (28,-13) term -0.0158: both noise-only boundaries 41/232 are kept (with the
#           pollinated_caves pile at 35 and cave_air at 36..37).
#
# The `execute in` probes read the dimension's server world directly. `ctl block`
# reads the client world, which streams chunks around the player - so the leg
# steps into the dimension with a console tp (the path a player takes), reads
# (`simulation blocks` reads the server world of the player's dimension too),
# and steps back to the saved position.
solid_probe=$(ctl command "execute in $DIMENSION if block 0 40 0 minecraft:honeycomb_block run say BZ_MASS_SOLID" 2>&1 | tr -d '\n')
echo "server probe [0,40,0]: $solid_probe"
cave_floor_probe=$(ctl command "execute in $DIMENSION unless block 14 101 0 minecraft:air run say BZ_CAVE_FLOOR" 2>&1 | tr -d '\n')
echo "server probe [14,101,0]: $cave_floor_probe"
cave_air_probe=$(ctl command "execute in $DIMENSION if block 14 102 0 minecraft:air run say BZ_CAVE_AIR" 2>&1 | tr -d '\n')
echo "server probe [14,102,0]: $cave_air_probe"
cave_ceiling_probe=$(ctl command "execute in $DIMENSION if block 14 120 0 minecraft:honeycomb_block run say BZ_CAVE_CEILING" 2>&1 | tr -d '\n')
echo "server probe [14,120,0]: $cave_ceiling_probe"
moved_floor_probe=$(ctl command "execute in $DIMENSION unless block 52 33 40 minecraft:air run say BZ_MOVED_FLOOR" 2>&1 | tr -d '\n')
echo "server probe [52,33,40]: $moved_floor_probe"
moved_air_probe=$(ctl command "execute in $DIMENSION if block 52 34 40 minecraft:air run say BZ_MOVED_AIR" 2>&1 | tr -d '\n')
echo "server probe [52,34,40]: $moved_air_probe"
kept_floor_probe=$(ctl command "execute in $DIMENSION unless block 28 41 -13 minecraft:air run say BZ_KEPT_FLOOR" 2>&1 | tr -d '\n')
echo "server probe [28,41,-13]: $kept_floor_probe"
# The ceiling probes are material-agnostic on purpose: the carried
# beehive_beeswax_boundaries feature now runs during decoration of hive_pillar
# chunks and writes the level's top six layers (250..255), so y 250 may hold wax
# (its per-row chance thins 250 and 251) instead of the terrain's honeycomb.
# What these legs claim is that the ceiling run reaches y 250 and is solid.
ceiling_top_probe=$(ctl command "execute in $DIMENSION unless block 0 250 0 minecraft:air run say BZ_CEILING_TOP_SOLID" 2>&1 | tr -d '\n')
echo "server probe [0,250,0]: $ceiling_top_probe"
cave0_air_probe=$(ctl command "execute in $DIMENSION if block 0 47 0 minecraft:cave_air run say BZ_CAVE0_AIR" 2>&1 | tr -d '\n')
echo "server probe [0,47,0]: $cave0_air_probe"
before=$(ctl state)
home_dim=$(jq -r '.dimension' <<<"$before")
home_pos=$(jq -r '.player.position | join(" ")' <<<"$before")
enter=$(ctl command "execute as @p at @p in $DIMENSION run tp @s 8 100 8" 2>&1 | tr -d '\n')
echo "enter $DIMENSION: $enter"
ctl wait 20 >/dev/null
solid_server=$(ctl simulation blocks 0 30 0 0 60 0 2>&1 | tr -d '\n')
echo "solid column [0,30..60,0] (server): $solid_server"
cave_floor_server=$(ctl simulation blocks 14 95 0 14 105 0 2>&1 | tr -d '\n')
echo "cave floor column [14,95..105,0] (server): $cave_floor_server"
cave_ceiling_server=$(ctl simulation blocks 14 115 0 14 125 0 2>&1 | tr -d '\n')
echo "cave ceiling column [14,115..125,0] (server): $cave_ceiling_server"
moved_floor_server=$(ctl simulation blocks 52 30 40 52 60 40 2>&1 | tr -d '\n')
echo "moved floor column [52,30..60,40] (server): $moved_floor_server"
kept_floor_server=$(ctl simulation blocks 28 30 -13 28 60 -13 2>&1 | tr -d '\n')
echo "kept floor column [28,30..60,-13] (server): $kept_floor_server"
ceiling_top_server=$(ctl simulation blocks 0 254 0 0 255 0 2>&1 | tr -d '\n')
echo "ceiling top [0,254..255,0] (server): $ceiling_top_server"
solid_state=$(settled_block 0 40 0 '"block":"minecraft:honeycomb_block"')
cave_floor_state=$(settled_solid 14 101 0)
cave_air_state=$(ctl block 14 102 0 2>&1 | tr -d '\n')
cave_ceiling_state=$(settled_block 14 120 0 '"block":"minecraft:honeycomb_block"')
moved_floor_state=$(settled_solid 52 33 40)
moved_air_state=$(ctl block 52 34 40 2>&1 | tr -d '\n')
ceiling_state=$(settled_solid 0 250 0)
echo "solid [0,40,0] (client): $solid_state"
echo "cave floor [14,101,0] (client): $cave_floor_state"
echo "cave air [14,102,0] (client): $cave_air_state"
echo "cave ceiling [14,120,0] (client): $cave_ceiling_state"
echo "moved floor [52,33,40] (client): $moved_floor_state"
echo "moved air [52,34,40] (client): $moved_air_state"
echo "ceiling [0,250,0] (client): $ceiling_state"
ctl screenshot "$SHOT_DIR/floor-baseline.png" || fail "ctl screenshot failed (floor baseline)"
ctl command "execute in $DIMENSION run say BZ_BIOME_FUNCTION (0,0) solid (14,0) cave 102..119" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/floor-chat.png" || fail "ctl screenshot failed (floor frame)"
[ -s "$SHOT_DIR/floor-chat.png" ] || fail "the floor frame was not written"
cmp -s "$SHOT_DIR/floor-baseline.png" "$SHOT_DIR/floor-chat.png" \
    && fail "the floor frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/floor-chat.png $(sha256sum "$SHOT_DIR/floor-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/floor-chat.png") B"
ctl screenshot "$SHOT_DIR/ceiling-baseline.png" || fail "ctl screenshot failed (ceiling baseline)"
ctl command "execute in $DIMENSION run say BZ_BIOME_MOVED 52,40 floor 33 noise-only 40 kept 28,-13 floor 41" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/ceiling-chat.png" || fail "ctl screenshot failed (ceiling frame)"
[ -s "$SHOT_DIR/ceiling-chat.png" ] || fail "the ceiling frame was not written"
cmp -s "$SHOT_DIR/ceiling-baseline.png" "$SHOT_DIR/ceiling-chat.png" \
    && fail "the ceiling frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/ceiling-chat.png $(sha256sum "$SHOT_DIR/ceiling-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/ceiling-chat.png") B"
leave=$(ctl command "execute as @p at @p in $home_dim run tp @s $home_pos" 2>&1 | tr -d '\n')
echo "leave to $home_dim: $leave"
ctl wait 20 >/dev/null
# The number of solid blocks a `simulation blocks` reply holds. The surface
# layer repaints run tops, so the runs are counted by total, not by one material.
solid_count() { jq -r '[.counts[]] | add // 0' <<<"$1"; }
if [ "$SELFTEST" != 1 ]; then
    grep -q 'BZ_MASS_SOLID' <<<"$solid_probe" \
        || fail "the server does not read the solid column at [0,40,0]: $solid_probe"
    grep -q 'BZ_CAVE_FLOOR' <<<"$cave_floor_probe" \
        || fail "the server does not read the cave floor at [14,101,0]: $cave_floor_probe"
    grep -q 'BZ_CAVE_AIR' <<<"$cave_air_probe" \
        || fail "the server does not read the cave air at [14,102,0]: $cave_air_probe"
    grep -q 'BZ_CAVE_CEILING' <<<"$cave_ceiling_probe" \
        || fail "the server does not read the cave ceiling at [14,120,0]: $cave_ceiling_probe"
    grep -q 'BZ_MOVED_FLOOR' <<<"$moved_floor_probe" \
        || fail "the server does not read the moved floor at [52,33,40]: $moved_floor_probe"
    grep -q 'BZ_MOVED_AIR' <<<"$moved_air_probe" \
        || fail "the server does not read air above the moved floor at [52,34,40]: $moved_air_probe"
    grep -q 'BZ_KEPT_FLOOR' <<<"$kept_floor_probe" \
        || fail "the server does not read the kept floor at [28,41,-13]: $kept_floor_probe"
    grep -q 'BZ_CEILING_TOP_SOLID' <<<"$ceiling_top_probe" \
        || fail "the server does not read the ceiling block at [0,250,0]: $ceiling_top_probe"
    [ "$(solid_count "$solid_server")" -eq 25 ] \
        || fail "the positive biome term did not fill [0,30..60,0] minus the pollinated_caves carve: $solid_server"
    [ "$(jq -r '.blocks[] | select(.[1] == 46) | .[3]' <<<"$solid_server")" = "the_bumblezone:pile_of_pollen[layers=3]" ] \
        || fail "pollinated_caves wrote no pile_of_pollen[layers=3] at [0,46,0]: $solid_server"
    grep -q 'BZ_CAVE0_AIR' <<<"$cave0_air_probe" \
        || fail "pollinated_caves carved no minecraft:cave_air at [0,47,0]: $cave0_air_probe"
    [ "$(jq -r '[.blocks[][1]] | max' <<<"$cave_floor_server")" = 101 ] \
        || fail "the biome term did not pin the cave floor top at 101 in [14,*,0]: $cave_floor_server"
    [ "$(solid_count "$cave_floor_server")" -eq 7 ] \
        || fail "the cave floor run is not 95..101: $cave_floor_server"
    [ "$(jq -r '[.blocks[][1]] | min' <<<"$cave_ceiling_server")" = 120 ] \
        || fail "the biome term did not pin the cave ceiling bottom at 120 in [14,*,0]: $cave_ceiling_server"
    [ "$(solid_count "$cave_ceiling_server")" -eq 6 ] \
        || fail "the cave ceiling run is not 120..125: $cave_ceiling_server"
    [ "$(jq -r '[.blocks[][1]] | max' <<<"$moved_floor_server")" = 33 ] \
        || fail "the negative biome term did not drop the floor top to 33 in [52,*,40]: $moved_floor_server"
    [ "$(solid_count "$moved_floor_server")" -eq 4 ] \
        || fail "the moved floor run is not 30..33: $moved_floor_server"
    [ "$(jq -r '[.blocks[][1]] | max' <<<"$kept_floor_server")" = 41 ] \
        || fail "the small term moved the kept column [28,*,-13] off the noise-only 41: $kept_floor_server"
    [ "$(solid_count "$kept_floor_server")" -eq 10 ] \
        || fail "the kept floor run is not 30..41 minus the pollinated_caves carve: $kept_floor_server"
    [ "$(jq -r '.blocks[] | select(.[1] == 35) | .[3]' <<<"$kept_floor_server")" = "the_bumblezone:pile_of_pollen[layers=3]" ] \
        || fail "pollinated_caves wrote no pile_of_pollen[layers=3] at [28,35,-13]: $kept_floor_server"
    [ "$(solid_count "$ceiling_top_server")" -eq 2 ] \
        || fail "the ceiling layer did not reach the top y 255: $ceiling_top_server"
    grep -Fq '"block":"minecraft:honeycomb_block"' <<<"$solid_state" \
        || fail "ctl block [0,40,0] did not read the mass block: $solid_state"
    grep -Fq '"block":"minecraft:air"' <<<"$cave_floor_state" \
        && fail "ctl block [14,101,0] read air at the cave floor: $cave_floor_state"
    grep -Fq '"loaded":true' <<<"$cave_floor_state" \
        || fail "ctl block [14,101,0] did not load: $cave_floor_state"
    grep -Fq '"block":"minecraft:air"' <<<"$cave_air_state" \
        || fail "ctl block [14,102,0] did not read cave air: $cave_air_state"
    grep -Fq '"block":"minecraft:honeycomb_block"' <<<"$cave_ceiling_state" \
        || fail "ctl block [14,120,0] did not read the cave ceiling: $cave_ceiling_state"
    grep -Fq '"block":"minecraft:air"' <<<"$moved_floor_state" \
        && fail "ctl block [52,33,40] read air at the moved floor: $moved_floor_state"
    grep -Fq '"loaded":true' <<<"$moved_floor_state" \
        || fail "ctl block [52,33,40] did not load: $moved_floor_state"
    grep -Fq '"block":"minecraft:air"' <<<"$moved_air_state" \
        || fail "ctl block [52,34,40] did not read air above the moved floor: $moved_air_state"
    grep -Fq '"loaded":true' <<<"$ceiling_state" \
        || fail "ctl block [0,250,0] did not load the ceiling block: $ceiling_state"
    grep -Fq '"block":"minecraft:air"' <<<"$ceiling_state" \
        && fail "ctl block [0,250,0] read air at the ceiling: $ceiling_state"
fi

say "the jar's surface rule paints the terrain (surface layer)"
# The package carries the jar's surface_rule as the 26.3 material rule
# `the_bumblezone:bz_surface_rule` (tools/surface_contract.py reads the values)
# and bz_noise_settings names it, so VanillaStages.surface runs the vanilla
# surface stage over this terrain. The materials depend on the biome cell and
# the surface-depth noise, so these legs read the rule's families:
#  - [28,41,-13], the kept floor column (top 41), is in the hive group
#    (pollinated_pillar at y 41): its top is a porous honeycomb block;
#  - the band reaches at most 1 + surface depth (5) + secondary (4) blocks, so
#    ten below the top, [28,31,-13], is the untouched plain fill;
#  - [64,45,76] is a crystal_canyon column (top 45): its top is carvable wax.
ctl command "execute in $DIMENSION run forceload add 64 76" >/dev/null
ctl wait 10 >/dev/null
surface_block() { # <x> <y> <z>: the first the_bumblezone surface block there, or none
    local x=$1 y=$2 z=$3 bid reply
    for bid in porous_honeycomb_block filled_porous_honeycomb_block carvable_wax beehive_beeswax; do
        reply=$(ctl command "execute in $DIMENSION if block $x $y $z the_bumblezone:$bid run say BZ_SURFACE_$bid" 2>&1 | tr -d '\n')
        if grep -q "BZ_SURFACE_$bid" <<<"$reply"; then echo "$bid"; return 0; fi
    done
    echo "none"
}
surf_top=$(surface_block 28 41 -13)
surf_two_below=$(surface_block 28 39 -13)
surf_deep=$(surface_block 28 31 -13)
surf_cc_top=$(surface_block 64 45 76)
surf_cc_deep=$(surface_block 64 35 76)
deep_honey=$(ctl command "execute in $DIMENSION if block 28 31 -13 minecraft:honeycomb_block run say BZ_DEEP_HONEY" 2>&1 | tr -d '\n')
cc_deep_honey=$(ctl command "execute in $DIMENSION if block 64 35 76 minecraft:honeycomb_block run say BZ_CC_DEEP_HONEY" 2>&1 | tr -d '\n')
echo "surface top [28,41,-13]: $surf_top; two below [28,39,-13]: $surf_two_below (diagnostic); ten below [28,31,-13]: $surf_deep honeycomb=$([ -n "$deep_honey" ] && echo yes || echo no)"
echo "surface top [64,45,76] crystal_canyon: $surf_cc_top; ten below [64,35,76]: $surf_cc_deep honeycomb=$([ -n "$cc_deep_honey" ] && echo yes || echo no)"

# The rule's remaining biome branches. The columns are derived independently
# from the carried rule and the terrain sampler (tools/terrain_noise.py, a
# second plain-Python implementation of the density and the seven-layer biome
# source, plus the rule's own evaluator): at seed 20261105 (-144,-20) has floor
# top 44 and its biome cell is floral_meadow at y 41..46, so the rule's floral
# branch paints grass_block on the top and dirt below it; (-320,-199) has
# ceiling bottom 232 with bumbling_beepartments there, so the ceiling run's
# bottom block is filled porous honeycomb (the old (-320,231,-200) ceiling
# bottom is carved to cave_air by the carried pollinated_caves step-0 feature,
# so the probe uses the untouched ceiling bottom (-320,232,-199)). The bounded
# waits cover a freshly force-loaded chunk's generation.
ctl command "execute in $DIMENSION run forceload add -144 -20" >/dev/null
ctl command "execute in $DIMENSION run forceload add -320 -200" >/dev/null
ctl wait 20 >/dev/null
probe_until() { # <x> <y> <z> <block> <marker>: bounded wait for a server-side block
    local i reply=""
    for i in $(seq 1 30); do
        reply=$(ctl command "execute in $DIMENSION if block $1 $2 $3 $4 run say $5" 2>&1 | tr -d '\n')
        if grep -q "$5" <<<"$reply"; then break; fi
        ctl wait 5 >/dev/null
    done
    echo "$reply"
}
floral_top=$(probe_until -144 44 -20 'minecraft:grass_block[snowy=false]' BZ_FLORAL_TOP)
floral_dirt=$(probe_until -144 42 -20 minecraft:dirt BZ_FLORAL_DIRT)
bumble_ceil=$(probe_until -320 232 -199 the_bumblezone:filled_porous_honeycomb_block BZ_BUMBLE_CEIL)
floral_air=$(ctl command "execute in $DIMENSION if block -144 45 -20 minecraft:air run say BZ_FLORAL_AIR" 2>&1 | tr -d '\n')
bumble_air=$(ctl command "execute in $DIMENSION if block -320 231 -199 minecraft:air run say BZ_BUMBLE_AIR" 2>&1 | tr -d '\n')
echo "surface floral top [(-144,44,-20)]: $floral_top; top-2: $floral_dirt; above: $floral_air"
echo "surface bumbling ceiling bottom [(-320,232,-199)]: $bumble_ceil; below: $bumble_air"

# The last two unread materials. Columns derived independently by
# `tools/terrain_noise.py --surface` (a second plain-Python implementation of
# the density, the seven-layer biome source, the block-to-quart biome zoom, the
# two vanilla surface noises and the rule's own evaluator - the same tool that
# re-derives the columns above):
#  - (-256,46): floor top 43, the zoomed biome at y 43 is bumbling_beepartments,
#    surface depth 2, secondary -0.226: the bumbling floor branch's stone_depth
#    (secondary 4) holds (1 <= 1 + 2 + 1), so the top is beehive_beeswax and
#    never the honeycomb fallback;
#  - (-484,292): floor top 86, the zoomed biome is hive_wall, surface depth 0:
#    the hive branch's first condition (not y_above 40 with the depth
#    multiplier) is false at depth 0, so the porous condition paints
#    porous_honeycomb_block - not the filled variant (the old (-484,94,300)
#    depth-0 top is overwritten by a pollinated_caves filled_porous shell cell,
#    so the probe uses the untouched depth-0 column (-484,292));
#  - (-484,300) ceiling face: ceiling bottom 112, the zoomed biome at y 112 is
#    hive_pillar, surface depth 0, secondary -0.282. The hive porous condition
#    is a *floor-type* stone_depth (surface_type floor), so it reads the
#    worker's stone_above counter - and on a ceiling face that counter is the
#    whole solid run above the face (144 blocks here: 112..255), never 0 -
#    while stone_below is 1. 144 <= 1 + 0 + 0 is false, so the face is the
#    plain honeycomb fallback, not the porous variant. Measured in game by
#    run 51231971294: the face answered minecraft:honeycomb_block and neither
#    porous nor filled; that run's assertion wrongly demanded porous and is
#    what this slice corrects.
ctl command "execute in $DIMENSION run forceload add -256 46" >/dev/null
ctl command "execute in $DIMENSION run forceload add -484 300" >/dev/null
ctl wait 20 >/dev/null
wax_floor=$(probe_until -256 43 46 the_bumblezone:beehive_beeswax BZ_BEESWAX_FLOOR)
wax_plain=$(ctl command "execute in $DIMENSION if block -256 43 46 minecraft:honeycomb_block run say BZ_BEESWAX_PLAIN" 2>&1 | tr -d '\n')
porous_top=$(probe_until -484 86 292 the_bumblezone:porous_honeycomb_block BZ_POROUS_DEPTH0)
porous_filled=$(ctl command "execute in $DIMENSION if block -484 86 292 the_bumblezone:filled_porous_honeycomb_block run say BZ_POROUS_FILLED" 2>&1 | tr -d '\n')
porous_plain=$(ctl command "execute in $DIMENSION if block -484 86 292 minecraft:honeycomb_block run say BZ_POROUS_PLAIN" 2>&1 | tr -d '\n')
echo "surface bumbling floor top [(-256,43,46)]: $wax_floor; honeycomb: $wax_plain"
echo "surface hive depth-0 top [(-484,86,292)]: $porous_top; filled: $porous_filled; honeycomb: $porous_plain"
porous_ceil=$(ctl command "execute in $DIMENSION if block -484 112 300 the_bumblezone:porous_honeycomb_block run say BZ_POROUS_CEIL" 2>&1 | tr -d '\n')
porous_ceil_filled=$(ctl command "execute in $DIMENSION if block -484 112 300 the_bumblezone:filled_porous_honeycomb_block run say BZ_POROUS_CEIL_FILLED" 2>&1 | tr -d '\n')
porous_ceil_plain=$(probe_until -484 112 300 minecraft:honeycomb_block BZ_POROUS_CEIL_PLAIN)
echo "surface hive depth-0 ceiling bottom [(-484,112,300)]: $porous_ceil; filled: $porous_ceil_filled; honeycomb: $porous_ceil_plain"
# The carried surface blocks are real registry entries: place them (including
# carvable_wax's wavy state, the one the rule names) and read them back; an
# unknown id is refused.
ctl command "execute in $DIMENSION run setblock 8 60 8 the_bumblezone:porous_honeycomb_block" >/dev/null
ctl command "execute in $DIMENSION run setblock 8 61 8 the_bumblezone:carvable_wax[carving=wavy]" >/dev/null
ctl wait 4 >/dev/null
placed_porous=$(ctl command "execute in $DIMENSION if block 8 60 8 the_bumblezone:porous_honeycomb_block run say BZ_PLACED_POROUS" 2>&1 | tr -d '\n')
placed_wavy=$(ctl command "execute in $DIMENSION if block 8 61 8 the_bumblezone:carvable_wax[carving=wavy] run say BZ_PLACED_WAVY" 2>&1 | tr -d '\n')
unknown_block=$(ctl command "execute in $DIMENSION run setblock 8 62 8 the_bumblezone:no_such_block" 2>&1 | tr -d '\n')
ctl command "execute in $DIMENSION run setblock 8 62 8 the_bumblezone:glistering_honey_crystal[facing=down]" >/dev/null
placed_glister=$(ctl command "execute in $DIMENSION if block 8 62 8 the_bumblezone:glistering_honey_crystal[facing=down] run say BZ_PLACED_GLISTER" 2>&1 | tr -d '\n')
ctl command "execute in $DIMENSION run setblock 8 63 8 the_bumblezone:sugar_infused_stone" >/dev/null
ctl command "execute in $DIMENSION run setblock 8 64 8 the_bumblezone:sugar_infused_cobblestone" >/dev/null
ctl wait 4 >/dev/null
placed_sugar_stone=$(ctl command "execute in $DIMENSION if block 8 63 8 the_bumblezone:sugar_infused_stone run say BZ_PLACED_SUGAR_STONE" 2>&1 | tr -d '\n')
placed_sugar_cobble=$(ctl command "execute in $DIMENSION if block 8 64 8 the_bumblezone:sugar_infused_cobblestone run say BZ_PLACED_SUGAR_COBBLE" 2>&1 | tr -d '\n')
echo "placed porous: $placed_porous"
echo "placed carvable_wax[carving=wavy]: $placed_wavy"
echo "placed glistering_honey_crystal[facing=down]: $placed_glister"
echo "placed sugar_infused_stone: $placed_sugar_stone"
echo "placed sugar_infused_cobblestone: $placed_sugar_cobble"
echo "unknown block: $unknown_block"
# Client reads (ctl block reads the client level): step in, read, step out.
surface_enter=$(ctl command "execute as @p at @p in $DIMENSION run tp @s 8 100 8" 2>&1 | tr -d '\n')
echo "enter $DIMENSION (surface): $surface_enter"
ctl wait 20 >/dev/null
surf_client=$(settled_block 28 41 -13 '"block":"the_bumblezone:')
deep_client=$(ctl block 28 31 -13 2>&1 | tr -d '\n')
echo "surface [28,41,-13] (client): $surf_client"
echo "ten below [28,31,-13] (client): $deep_client"
ctl command "execute as @p at @p in $DIMENSION run tp @s 64 100 76" >/dev/null
ctl wait 20 >/dev/null
cc_client=$(settled_block 64 45 76 '"block":"the_bumblezone:carvable_wax"')
echo "surface [64,45,76] (client): $cc_client"
ctl screenshot "$SHOT_DIR/surface-baseline.png" || fail "ctl screenshot failed (surface baseline)"
ctl command "execute in $DIMENSION run say BZ_SURFACE hive top $surf_top band-end $surf_deep crystal top $surf_cc_top" >/dev/null
# The remaining branches' frame line: the words come from the probes above,
# so the frame shows asserted content, not an echo of the expectation.
floral_top_word=$(grep -q BZ_FLORAL_TOP <<<"$floral_top" && echo grass_block || echo not-grass)
floral_dirt_word=$(grep -q BZ_FLORAL_DIRT <<<"$floral_dirt" && echo dirt || echo not-dirt)
bumble_ceil_word=$(grep -q BZ_BUMBLE_CEIL <<<"$bumble_ceil" && echo filled_porous || echo not-filled)
bumble_floor_word=$(grep -q BZ_BEESWAX_FLOOR <<<"$wax_floor" && echo beeswax || echo not-beeswax)
porous_word=$(grep -q BZ_POROUS_DEPTH0 <<<"$porous_top" && echo porous || echo not-porous)
porous_ceil_word=$(grep -q BZ_POROUS_CEIL_PLAIN <<<"$porous_ceil_plain" && echo plain || echo not-plain)
ctl command "execute in $DIMENSION run say BZ_SURFACE_BRANCHES floral top $floral_top_word top-2 $floral_dirt_word bumble ceiling $bumble_ceil_word bumble floor $bumble_floor_word hive depth0 $porous_word hive ceil0 $porous_ceil_word" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/surface-chat.png" || fail "ctl screenshot failed (surface frame)"
[ -s "$SHOT_DIR/surface-chat.png" ] || fail "the surface frame was not written"
cmp -s "$SHOT_DIR/surface-baseline.png" "$SHOT_DIR/surface-chat.png" \
    && fail "the surface frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/surface-chat.png $(sha256sum "$SHOT_DIR/surface-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/surface-chat.png") B"
surface_leave=$(ctl command "execute as @p at @p in $home_dim run tp @s $home_pos" 2>&1 | tr -d '\n')
echo "leave to $home_dim (surface): $surface_leave"
ctl wait 20 >/dev/null
if [ "$SELFTEST" != 1 ]; then
    case "$surf_top" in
        porous_honeycomb_block|filled_porous_honeycomb_block) ;;
        *) fail "the hive column [28,41,-13] top is not a porous honeycomb block: $surf_top" ;;
    esac
    [ -n "$deep_honey" ] \
        || fail "ten blocks below the top [28,31,-13] was repainted beyond the band: $surf_deep"
    [ "$surf_cc_top" = carvable_wax ] \
        || fail "the crystal_canyon column [64,45,76] top is not carvable_wax: $surf_cc_top"
    [ -n "$cc_deep_honey" ] \
        || fail "ten blocks below the crystal column [64,35,76] was repainted: $surf_cc_deep"
    grep -q BZ_FLORAL_TOP <<<"$floral_top" \
        || fail "the floral_meadow column [(-144,44,-20)] top is not grass_block[snowy=false]: $floral_top"
    grep -q BZ_FLORAL_DIRT <<<"$floral_dirt" \
        || fail "the floral_meadow column [(-144,42,-20)] top-2 is not dirt: $floral_dirt"
    grep -q BZ_FLORAL_AIR <<<"$floral_air" \
        || fail "the floral_meadow floor top has no air above it: $floral_air"
    grep -q BZ_BUMBLE_CEIL <<<"$bumble_ceil" \
        || fail "the bumbling_beepartments ceiling bottom [(-320,232,-199)] is not filled porous honeycomb: $bumble_ceil"
    grep -q BZ_BUMBLE_AIR <<<"$bumble_air" \
        || fail "the bumbling_beepartments ceiling bottom has no cave below it: $bumble_air"
    grep -q BZ_BEESWAX_FLOOR <<<"$wax_floor" \
        || fail "the bumbling_beepartments floor top [(-256,43,46)] is not beehive_beeswax: $wax_floor"
    if grep -q BZ_BEESWAX_PLAIN <<<"$wax_plain"; then
        fail "the bumbling_beepartments floor top is plain honeycomb as well: $wax_plain"
    fi
    grep -q BZ_POROUS_DEPTH0 <<<"$porous_top" \
        || fail "the depth-0 hive column top [(-484,86,292)] is not porous_honeycomb_block: $porous_top"
    if grep -q BZ_POROUS_FILLED <<<"$porous_filled"; then
        fail "the depth-0 hive column top is the filled variant: $porous_filled"
    fi
    if grep -q BZ_POROUS_PLAIN <<<"$porous_plain"; then
        fail "the depth-0 hive column top is plain honeycomb: $porous_plain"
    fi
    grep -q BZ_POROUS_CEIL_PLAIN <<<"$porous_ceil_plain" \
        || fail "the depth-0 hive column ceiling face [(-484,112,300)] is not plain honeycomb: $porous_ceil_plain"
    if grep -q BZ_POROUS_CEIL <<<"$porous_ceil"; then
        fail "the depth-0 hive ceiling face is porous, not the fallback: $porous_ceil"
    fi
    if grep -q BZ_POROUS_CEIL_FILLED <<<"$porous_ceil_filled"; then
        fail "the depth-0 hive ceiling face is the filled variant: $porous_ceil_filled"
    fi
    grep -Fq '"block":"the_bumblezone:' <<<"$surf_client" \
        || fail "ctl block did not read a surface material at [28,41,-13]: $surf_client"
    grep -Fq '"block":"the_bumblezone:carvable_wax"' <<<"$cc_client" \
        || fail "ctl block did not read carvable_wax at [64,45,76]: $cc_client"
    grep -q BZ_PLACED_POROUS <<<"$placed_porous" \
        || fail "the placed porous_honeycomb_block did not read back: $placed_porous"
    grep -q BZ_PLACED_WAVY <<<"$placed_wavy" \
        || fail "the placed carvable_wax[carving=wavy] did not read back: $placed_wavy"
    grep -q BZ_PLACED_GLISTER <<<"$placed_glister" \
        || fail "the placed glistering_honey_crystal[facing=down] did not read back: $placed_glister"
    grep -q BZ_PLACED_SUGAR_STONE <<<"$placed_sugar_stone" \
        || fail "the placed sugar_infused_stone did not read back: $placed_sugar_stone"
    grep -q BZ_PLACED_SUGAR_COBBLE <<<"$placed_sugar_cobble" \
        || fail "the placed sugar_infused_cobblestone did not read back: $placed_sugar_cobble"
    if grep -q 'Changed the block' <<<"$unknown_block"; then
        fail "an unknown block id was accepted: $unknown_block"
    fi
fi
if [ "$SELFTEST" = 1 ]; then
    # Inverted claim: the surface leaves the top plain honeycomb everywhere.
    # It is false for this package (the hive top is a porous honeycomb block).
    if [ "$surf_top" = none ]; then
        fail "SELFTEST: the surface left the top plain honeycomb (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the surface painted the top block, not plain honeycomb"
    # The remaining branches' inverted claims: the floral top is plain
    # honeycomb (not grass) and the bumbling ceiling bottom is plain honeycomb
    # (not filled porous). Both are false for this package.
    if ! grep -q BZ_FLORAL_TOP <<<"$floral_top"; then
        fail "SELFTEST: the floral_meadow top was plain honeycomb (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the floral_meadow top painted grass_block, not plain honeycomb"
    if ! grep -q BZ_FLORAL_DIRT <<<"$floral_dirt"; then
        fail "SELFTEST: the floral_meadow top-2 was not dirt (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the floral_meadow top-2 was dirt, not honeycomb"
    if ! grep -q BZ_BUMBLE_CEIL <<<"$bumble_ceil"; then
        fail "SELFTEST: the bumbling_beepartments ceiling bottom was plain honeycomb (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the bumbling_beepartments ceiling bottom was filled porous honeycomb, not plain"
    # The last two materials' inverted claims: the bumbling floor top is plain
    # honeycomb (not beeswax) and the depth-0 hive top is the filled variant
    # (not porous). Both are false for this package.
    if ! grep -q BZ_BEESWAX_FLOOR <<<"$wax_floor"; then
        fail "SELFTEST: the bumbling floor top was plain honeycomb (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the bumbling floor top was beehive_beeswax, not plain honeycomb"
    if ! grep -q BZ_POROUS_DEPTH0 <<<"$porous_top"; then
        fail "SELFTEST: the depth-0 hive top was the filled variant (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the depth-0 hive top was porous, not the filled variant"
    # The ceiling face's inverted claim: it is porous (not the fallback). It is
    # false for this package (the face is plain honeycomb), so the real value
    # must be present.
    if ! grep -q BZ_POROUS_CEIL_PLAIN <<<"$porous_ceil_plain"; then
        fail "SELFTEST: the depth-0 hive ceiling face was porous (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the depth-0 hive ceiling face was plain honeycomb, not porous"
fi

say "the readout prints all three registered ids"
# `ctl chat` is the player-chat path the mod's command table hears; `ctl command`
# runs the console path and would bypass `run_mod_command`.
ctl chat "/the_bumblezone dimension" >/dev/null
lines=""
for i in $(seq 1 40); do
    lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'biome source the_bumblezone' <<<"$lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "readout: $lines"

say "the probed cell names a mod biome, not a vanilla stand-in"
ctl chat "$PROBE" >/dev/null
biome_lines=""
for i in $(seq 1 40); do
    biome_lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'biome the_bumblezone:' <<<"$biome_lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "biome readout: $biome_lines"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'biome the_bumblezone:' <<<"$biome_lines" \
        || fail "the probed cell did not name a mod biome: $biome_lines"
    if grep -q 'biome minecraft:' <<<"$biome_lines"; then
        fail "the probed cell named a vanilla stand-in: $biome_lines"
    fi
    grep -q "$DIMENSION" <<<"$lines" || fail "the readout did not name the dimension: $lines"
    grep -q "$GENERATOR" <<<"$lines" || fail "the readout did not name the generator: $lines"
    grep -q "$BIOME_SOURCE" <<<"$lines" || fail "the readout did not name the biome source: $lines"
    grep -q 'min_y=0 height=256' <<<"$lines" || fail "the readout did not name the jar's dimension_type: $lines"
fi

say "differential: an unregistered dimension id is refused"
reply=$(ctl command "execute in the_bumblezone:no_such_dimension run setblock 8 8 8 minecraft:glass" 2>&1 | tr -d '\n')
echo "unknown dimension: $reply"
grep -qi "unknown dimension" <<<"$reply" || fail "an unknown dimension id was accepted: $reply"

say "the spawner readout prints the parsed category weights"
ctl chat "$SPAWN_PROBE" >/dev/null
spawn_lines=""
for i in $(seq 1 40); do
    spawn_lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'hive_pillar spawns:' <<<"$spawn_lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "probe $SPAWN_PROBE"
echo "reply: $spawn_lines"
grep -q 'the_bumblezone:hive_pillar spawns:' <<<"$spawn_lines" \
    || fail "the reply did not name the probed biome: $spawn_lines"
grep -q "creature weight=80" <<<"$spawn_lines" \
    || fail "creature weight 80 missing from the readout: $spawn_lines"
grep -q "monster weight=26" <<<"$spawn_lines" \
    || fail "monster weight 26 missing from the readout: $spawn_lines"

say "the feature readout prints the jar's step contract"
ctl chat "$FEATURE_PROBE" >/dev/null
feature_lines=""
for i in $(seq 1 40); do
    feature_lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'hive_pillar features:' <<<"$feature_lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "probe $FEATURE_PROBE"
echo "reply: $feature_lines"
grep -q 'the_bumblezone:hive_pillar features: 17 entries in steps 0,3,4,5,6,8; carvers 0; 17 placed ids -> 14 types (6 carried); carried the_bumblezone:beehive_beeswax_boundaries (step 0); carried the_bumblezone:web_wall (step 5); carried the_bumblezone:web_bridge_lower (step 5); carried the_bumblezone:web_bridge_upper (step 5); carried the_bumblezone:honey_crystals_uncommon (step 6); carried the_bumblezone:sticky_honey_residue_feature (step 6)' <<<"$feature_lines" \
    || fail "the feature readout did not print the jar's hive_pillar counts: $feature_lines"

say "the biome readout prints the climate, effects and spawn-cost contract"
ctl chat "$BIOME_PROBE" >/dev/null
biome_attr_lines=""
for i in $(seq 1 40); do
    biome_attr_lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'hive_pillar biome:' <<<"$biome_attr_lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "probe $BIOME_PROBE"
echo "reply: $biome_attr_lines"
grep -Fq "$BIOME_EXPECTED" <<<"$biome_attr_lines" \
    || fail "the biome readout did not print the jar's climate line: $biome_attr_lines"
grep -Fq "$COSTS_EXPECTED" <<<"$biome_attr_lines" \
    || fail "the biome readout did not print the jar's spawn costs: $biome_attr_lines"

say "every carried biome prints its own palette and cost overlay"
probe_biome() { # <probe> <marker>: send the probe, keep the last chat window
    ctl chat "$1" >/dev/null
    PROBE_LINES=""
    for i in $(seq 1 40); do
        PROBE_LINES=$(ctl messages 10 | jq -r '.chat[]?')
        if grep -q "$2" <<<"$PROBE_LINES"; then break; fi
        ctl wait 2 >/dev/null
    done
}
CC_LINES=""
FM_LINES=""
for row in "${BIOME_CASES[@]}"; do
    IFS='|' read -r bname bwant cwant <<<"$row"
    probe_biome "/the_bumblezone biome the_bumblezone:$bname" "$bname biome:"
    echo "probe the_bumblezone:$bname"
    echo "reply: $PROBE_LINES"
    grep -Fq "$bwant" <<<"$PROBE_LINES" \
        || fail "the_bumblezone:$bname did not print the jar's climate/effects contract: $PROBE_LINES"
    grep -Fq "$cwant" <<<"$PROBE_LINES" \
        || fail "the_bumblezone:$bname did not print the jar's spawn-cost overlay: $PROBE_LINES"
    case "$bname" in
        crystal_canyon) CC_LINES=$PROBE_LINES ;;
        floral_meadow) FM_LINES=$PROBE_LINES ;;
    esac
done

say "differential: an unknown biome is refused by both readouts"
ctl chat "/the_bumblezone spawners the_bumblezone:no_such_biome" >/dev/null
unknown=""
for i in $(seq 1 20); do
    unknown=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'no_such_biome spawns: unknown biome' <<<"$unknown"; then break; fi
    ctl wait 1 >/dev/null
done
echo "unknown-biome reply: $unknown"
grep -q 'no_such_biome spawns: unknown biome' <<<"$unknown" \
    || fail "an unknown biome was not refused by the spawner readout: $unknown"
ctl chat "/the_bumblezone features the_bumblezone:no_such_biome" >/dev/null
unknown_features=""
for i in $(seq 1 20); do
    unknown_features=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'no_such_biome features: unknown biome' <<<"$unknown_features"; then break; fi
    ctl wait 1 >/dev/null
done
echo "unknown-biome feature reply: $unknown_features"
grep -q 'no_such_biome features: unknown biome' <<<"$unknown_features" \
    || fail "an unknown biome was not refused by the feature readout: $unknown_features"
ctl chat "/the_bumblezone biome the_bumblezone:no_such_biome" >/dev/null
unknown_attrs=""
for i in $(seq 1 20); do
    unknown_attrs=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'no_such_biome biome: unknown biome' <<<"$unknown_attrs"; then break; fi
    ctl wait 1 >/dev/null
done
echo "unknown-biome attribute reply: $unknown_attrs"
grep -q 'no_such_biome biome: unknown biome' <<<"$unknown_attrs" \
    || fail "an unknown biome was not refused by the biome readout: $unknown_attrs"

say "the decoded biome view prints the game's own values"
# The same numbers as the contract above, but read from the level's decoded
# biome table through LevelRef::biome_properties/biome_effects: this proves the
# 26.3 decoder itself holds the authored JSON's climate and effect colours
# (the compiled contract proves only what the port believes it wrote).
DECODED_CASES=(
    "floral_meadow|the_bumblezone:floral_meadow decoded: temperature=1.85 downfall=0.5 sky=16757248 fog=12638463 water=13429759 water_fog=12351267 precipitation=false frozen=false"
    "hive_pillar|the_bumblezone:hive_pillar decoded: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 precipitation=false frozen=false"
)
DECODED_LINES=""
for row in "${DECODED_CASES[@]}"; do
    IFS='|' read -r bname bwant <<<"$row"
    probe_biome "/the_bumblezone biome-decoded the_bumblezone:$bname" "$bname decoded:"
    echo "probe the_bumblezone:$bname decoded"
    echo "reply: $PROBE_LINES"
    grep -Fq "$bwant" <<<"$PROBE_LINES" \
        || fail "the_bumblezone:$bname decoded view did not print the game's values: $PROBE_LINES"
    DECODED_LINES+="$PROBE_LINES"$'\n'
done

say "differential: an unknown biome is refused by the decoded readout"
ctl chat "/the_bumblezone biome-decoded the_bumblezone:no_such_biome" >/dev/null
unknown_decoded=""
for i in $(seq 1 20); do
    unknown_decoded=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'no_such_biome decoded: unknown biome' <<<"$unknown_decoded"; then break; fi
    ctl wait 1 >/dev/null
done
echo "unknown-biome decoded reply: $unknown_decoded"
grep -q 'no_such_biome decoded: unknown biome' <<<"$unknown_decoded" \
    || fail "an unknown biome was not refused by the decoded readout: $unknown_decoded"

say "the decoded spawner table prints the game's own spawner view"
# The same numbers as /the_bumblezone spawners, but read from the level's
# decoded biome table through LevelRef::biome_spawners: this proves the 26.3
# decoder holds the authored natural_mob_spawns (the compiled contract proves
# only what the port believes it wrote).
ctl chat "$SD_PROBE" >/dev/null
SD_LINES=""
for i in $(seq 1 40); do
    SD_LINES=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'hive_pillar spawns decoded:' <<<"$SD_LINES"; then break; fi
    ctl wait 2 >/dev/null
done
echo "probe $SD_PROBE"
echo "reply: $SD_LINES"
grep -Fq "$SD_EXPECTED" <<<"$SD_LINES" \
    || fail "the decoded spawner table did not print the game's hive_pillar spawners: $SD_LINES"

say "differential: an unknown biome is refused by the decoded spawner readout"
ctl chat "/the_bumblezone spawners-decoded the_bumblezone:no_such_biome" >/dev/null
unknown_spawners=""
for i in $(seq 1 20); do
    unknown_spawners=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'no_such_biome spawns decoded: unknown biome' <<<"$unknown_spawners"; then break; fi
    ctl wait 1 >/dev/null
done
echo "unknown-biome decoded spawner reply: $unknown_spawners"
grep -q 'no_such_biome spawns decoded: unknown biome' <<<"$unknown_spawners" \
    || fail "an unknown biome was not refused by the decoded spawner readout: $unknown_spawners"

say "the biome-tag readout answers the game's tag tables"
# The eight tag files are carried in the package, but the answer comes from the
# level's tag tables through LevelRef::biome_in_tag, not from this port's
# compiled contract: a member is true, a non-member false, an unknown biome and
# an undefined tag are refused/empty as the game does.
ctl screenshot "$SHOT_DIR/tag-baseline.png" || fail "ctl screenshot failed (baseline)"
[ -s "$SHOT_DIR/tag-baseline.png" ] || fail "the baseline frame was not written"
probe_biome "$TAG_PROBE" "hive_pillar in #the_bumblezone:the_bumblezone: true"
echo "probe $TAG_PROBE"
echo "reply: $PROBE_LINES"
TAG_LINES=$PROBE_LINES
grep -Fq "the_bumblezone:hive_pillar in #the_bumblezone:the_bumblezone: true" <<<"$PROBE_LINES" \
    || fail "the biome-tag readout did not answer the main tag true: $PROBE_LINES"
probe_biome "$TAG_FALSE_PROBE" "bumbling_beepartments in #the_bumblezone:pillars:"
echo "probe $TAG_FALSE_PROBE"
echo "reply: $PROBE_LINES"
grep -Fq "the_bumblezone:bumbling_beepartments in #the_bumblezone:pillars: false" <<<"$PROBE_LINES" \
    || fail "the biome-tag readout did not answer a non-member false: $PROBE_LINES"
probe_biome "$TAG_UNKNOWN_PROBE" "no_such_biome in #the_bumblezone:the_bumblezone: unknown biome"
echo "probe $TAG_UNKNOWN_PROBE"
echo "reply: $PROBE_LINES"
grep -Fq "the_bumblezone:no_such_biome in #the_bumblezone:the_bumblezone: unknown biome" <<<"$PROBE_LINES" \
    || fail "an unknown biome was not refused by the biome-tag readout: $PROBE_LINES"

say "the tag readout is on screen (offscreen frame)"
# The frame is the visual evidence: the agent read-opens it and records what it
# shows (the three reply lines in the chat HUD) against the parsed assertions.
ctl screenshot "$SHOT_DIR/tag-chat.png" || fail "ctl screenshot failed (tag frame)"
[ -s "$SHOT_DIR/tag-chat.png" ] || fail "the tag frame was not written"
cmp -s "$SHOT_DIR/tag-baseline.png" "$SHOT_DIR/tag-chat.png" \
    && fail "the tag frame is identical to the baseline (nothing drawn)"
echo "frame: $SHOT_DIR/tag-chat.png $(sha256sum "$SHOT_DIR/tag-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/tag-chat.png") B"

say "the carried structure is registered and its type places the hive temple"
# The BZ level's generator is a mod terrain with no vanilla stages, so the
# level has no structure locator and /place structure refuses there with
# command.failed: a measured pin limit, recorded, not a port defect.
bz_place=$(ctl command "execute in $DIMENSION run place structure the_bumblezone:hive_temple 8 8 8" 2>&1 | tr -d '\n')
echo "place in $DIMENSION: $bz_place"
# The Overworld has the structure locator, so the same structure places
# there; /place structure sets vanilla's `biome -> true`, so the structure's
# own biomes tag does not restrict a manual placement. The centre column's
# first honeycomb block is the temple floor: the scan finds the start height
# the type computed from the surface instead of assuming it.
place_reply=$(ctl command "execute in minecraft:overworld run place structure the_bumblezone:hive_temple 8 8 8" 2>&1 | tr -d '\n')
echo "place structure: $place_reply"
temple_y=""
if grep -q 'Generated structure' <<<"$place_reply"; then
    for y in $(seq 0 4 160); do
        reply=$(ctl command "execute in minecraft:overworld if block 6 $y 6 minecraft:honeycomb_block run say BZ_TEMPLE_$y" 2>&1 | tr -d '\n')
        if grep -q "BZ_TEMPLE_$y" <<<"$reply"; then
            for fine in $(seq $((y - 3)) $((y + 3))); do
                [ "$fine" -ge 0 ] || continue
                reply=$(ctl command "execute in minecraft:overworld if block 6 $fine 6 minecraft:honeycomb_block run say BZ_FINE_$fine" 2>&1 | tr -d '\n')
                if grep -q "BZ_FINE_$fine" <<<"$reply"; then temple_y=$fine; break; fi
            done
            break
        fi
    done
else
    echo "--- the game log after the failed place ---"
    ctl logs --lines 150 2>&1 | tail -80 || true
fi
echo "temple floor y: ${temple_y:-none}"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'Generated structure' <<<"$place_reply" \
        || fail "the carried structure did not place: $place_reply"
    grep -q 'the_bumblezone:hive_temple' <<<"$place_reply" \
        || fail "the placed structure is not the carried one: $place_reply"
    [ -n "$temple_y" ] || fail "no temple block was found in the placed structure"
    wall_y=$((temple_y + 1))
    roof_y=$((temple_y + 4))
    pillar_y=$((temple_y + 3))
    reply=$(ctl command "execute in minecraft:overworld if block 0 $wall_y 0 minecraft:honey_block run say BZ_WALL_OK" 2>&1 | tr -d '\n')
    echo "temple wall: $reply"
    grep -q BZ_WALL_OK <<<"$reply" || fail "the temple's honey wall is missing at 0 $wall_y 0: $reply"
    reply=$(ctl command "execute in minecraft:overworld if block 0 $roof_y 0 minecraft:honey_block run say BZ_ROOF_OK" 2>&1 | tr -d '\n')
    echo "temple roof: $reply"
    grep -q BZ_ROOF_OK <<<"$reply" || fail "the temple's honey roof is missing at 0 $roof_y 0: $reply"
    reply=$(ctl command "execute in minecraft:overworld if block 6 $pillar_y 6 minecraft:honeycomb_block run say BZ_PILLAR_OK" 2>&1 | tr -d '\n')
    echo "temple pillar: $reply"
    grep -q BZ_PILLAR_OK <<<"$reply" || fail "the temple's red-marker pillar is missing at 6 $pillar_y 6: $reply"
fi

say "the tiny_structures ship places its regenerated layout"
# The mast is the layout's only oak_log column (mast y 7..=28 at rel [6, *, 14]).
# The scan finds that run from below - the first oak_log upward, then down to
# the run's bottom - instead of assuming where the origin landed, and derives
# the origin from it: the mast bottom is rel y 7, so the origin is bottom - 7.
ship_place=$(ctl command "execute in minecraft:overworld run place structure the_bumblezone:pirate_ship 40 8 40" 2>&1 | tr -d '\n')
echo "place ship: $ship_place"
mast_bottom=""
if grep -q 'Generated structure' <<<"$ship_place"; then
    for y in $(seq 0 4 80); do
        reply=$(ctl command "execute in minecraft:overworld if block 38 $y 46 minecraft:oak_log run say BZ_MAST_$y" 2>&1 | tr -d '\n')
        if grep -q "BZ_MAST_$y" <<<"$reply"; then
            mast_bottom=$y
            while [ "$mast_bottom" -gt 0 ]; do
                prev=$((mast_bottom - 1))
                reply=$(ctl command "execute in minecraft:overworld if block 38 $prev 46 minecraft:oak_log run say BZ_MPREV_$prev" 2>&1 | tr -d '\n')
                if grep -q "BZ_MPREV_$prev" <<<"$reply"; then
                    mast_bottom=$prev
                else
                    break
                fi
            done
            break
        fi
    done
else
    echo "--- the game log after the failed ship place ---"
    ctl logs --lines 150 2>&1 | tail -80 || true
fi
echo "ship mast bottom y: ${mast_bottom:-none}"
# Diagnostic only: if the start height were read as 0 (not the jar's absolute
# 34) the mast would sit at y 7..=28 instead, and this probe would hit.
reply=$(ctl command "execute in minecraft:overworld if block 38 20 46 minecraft:oak_log run say BZ_ALT_OK" 2>&1 | tr -d '\n')
echo "ship alt probe at y=20 (origin 0 hypothesis): $reply"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'Generated structure' <<<"$ship_place" \
        || fail "the carried ship did not place: $ship_place"
    grep -q 'the_bumblezone:pirate_ship' <<<"$ship_place" \
        || fail "the placed structure is not the ship: $ship_place"
    [ -n "$mast_bottom" ] || fail "no ship block was found in the placed structure"
    [ "$mast_bottom" = 41 ] \
        || fail "the ship's mast starts at y=$mast_bottom, not 41 (origin 34 + rel 7): the start height was not the jar's absolute 34"
    ship_y=$((mast_bottom - 7))
    reply=$(ctl command "execute in minecraft:overworld if block 38 $((ship_y + 5)) 38 minecraft:honey_block run say BZ_DECK_OK" 2>&1 | tr -d '\n')
    echo "ship deck: $reply"
    grep -q BZ_DECK_OK <<<"$reply" || fail "the ship's deck is missing at 38 $((ship_y + 5)) 38: $reply"
    reply=$(ctl command "execute in minecraft:overworld if block 32 $((ship_y + 1)) 32 minecraft:honeycomb_block run say BZ_HULL_OK" 2>&1 | tr -d '\n')
    echo "ship hull: $reply"
    grep -q BZ_HULL_OK <<<"$reply" || fail "the ship's hull is missing at 32 $((ship_y + 1)) 32: $reply"
fi

say "the cave room's own structure type places its regenerated room"
# Its start height is absolute 0 and its box is 48x29x48: force-load the three
# chunk columns the box spans so /place can write every chunk of it.
cave_forceload=$(ctl command "execute in minecraft:overworld run forceload add 32 32 79 79" 2>&1 | tr -d '\n')
echo "cave forceload: $cave_forceload"
cave_ready=0
for i in $(seq 1 30); do
    reply=$(ctl command "execute in minecraft:overworld if block 40 200 40 minecraft:air run say BZ_CAVE_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_CAVE_READY <<<"$reply"; then cave_ready=1; break; fi
    ctl wait 2 >/dev/null
done
[ "$cave_ready" = 1 ] || fail "the cave room's chunks 32..79 never loaded"
cave_place=$(ctl command "execute in minecraft:overworld run place structure the_bumblezone:honey_cave_room 40 8 40" 2>&1 | tr -d '\n')
echo "place cave room: $cave_place"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'Generated structure' <<<"$cave_place" \
        || fail "the cave room did not place: $cave_place"
    reply=$(ctl command "execute in minecraft:overworld if block 32 15 32 minecraft:honeycomb_block run say BZ_CAVE_WALL_OK" 2>&1 | tr -d '\n')
    echo "cave wall: $reply"
    grep -q BZ_CAVE_WALL_OK <<<"$reply" || fail "the cave room's wall is missing at 32 15 32: $reply"
    reply=$(ctl command "execute in minecraft:overworld if block 40 28 40 minecraft:honeycomb_block run say BZ_CAVE_CEILING_OK" 2>&1 | tr -d '\n')
    echo "cave ceiling: $reply"
    grep -q BZ_CAVE_CEILING_OK <<<"$reply" || fail "the cave room's ceiling is missing at 40 28 40: $reply"
fi

say "the cell maze places its regenerated layout"
# The 18x18 box spans four chunks at chunk (0,0): force-load them, then
# /place writes the start at the declaration's own absolute start height 40,
# so the layout's origin is [0, 40, 0] and its perimeter wall is at rel y 1.
maze_forceload=$(ctl command "execute in minecraft:overworld run forceload add 0 0 31 31" 2>&1 | tr -d '\n')
echo "maze forceload: $maze_forceload"
maze_ready=0
for i in $(seq 1 30); do
    reply=$(ctl command "execute in minecraft:overworld if block 16 200 16 minecraft:air run say BZ_MAZE_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_MAZE_READY <<<"$reply"; then maze_ready=1; break; fi
    ctl wait 2 >/dev/null
done
[ "$maze_ready" = 1 ] || fail "the cell maze's chunks never loaded"
maze_place=$(ctl command "execute in minecraft:overworld run place structure the_bumblezone:cell_maze 8 8 8" 2>&1 | tr -d '\n')
echo "place maze: $maze_place"
maze_wall=""
maze_wall_state=""
if grep -q 'Generated structure' <<<"$maze_place"; then
    for y in $(seq 40 1 50); do
        state=$(ctl block 0 "$y" 0 2>&1 | tr -d '\n')
        if grep -q 'polished_blackstone_bricks' <<<"$state"; then
            maze_wall=$y
            maze_wall_state=$state
            break
        fi
    done
fi
echo "maze wall y: ${maze_wall:-none} state: ${maze_wall_state:-none}"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'Generated structure' <<<"$maze_place" \
        || fail "the cell maze did not place: $maze_place"
    grep -q 'the_bumblezone:cell_maze' <<<"$maze_place" \
        || fail "the placed structure is not the maze: $maze_place"
    [ "$maze_wall" = 41 ] \
        || fail "the maze wall is at y=${maze_wall:-none}, not 41 (origin 40 + rel 1): the start height was not the jar's absolute 40"
fi

say "the tower family places its perimeter shell"
# sempiternal_sanctum_blue: the declaration's start height is absolute 74 and
# its primary template box is [63, 74, 63] (structure_data.rs), so a placement
# at 8 8 8 (chunk 0,0) puts the origin at [0, 74, 0]. The tower shape writes the
# perimeter shell as its primary block on every level, so rel [0, 1, 0] reads
# at [0, 75, 0] as blue_concrete. The 63-wide box spans chunks 0..3 in x and z:
# force-load them so /place can write every chunk of the piece.
sanctum_forceload=$(ctl command "execute in minecraft:overworld run forceload add 0 0 63 63" 2>&1 | tr -d '\n')
echo "sanctum forceload: $sanctum_forceload"
sanctum_ready=0
for i in $(seq 1 30); do
    reply=$(ctl command "execute in minecraft:overworld if block 31 200 31 minecraft:air run say BZ_SANCTUM_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_SANCTUM_READY <<<"$reply"; then sanctum_ready=1; break; fi
    ctl wait 2 >/dev/null
done
[ "$sanctum_ready" = 1 ] || fail "the sanctum's chunks 0..3 never loaded"
sanctum_place=$(ctl command "execute in minecraft:overworld run place structure the_bumblezone:sempiternal_sanctum_blue 8 8 8" 2>&1 | tr -d '\n')
echo "place sanctum: $sanctum_place"
sanctum_state=""
sanctum_shell=""
if grep -q 'Generated structure' <<<"$sanctum_place"; then
    sanctum_state=$(settled_block 0 75 0 '"block":"minecraft:blue_concrete"')
    sanctum_shell=$(find_block_y 0 0 minecraft:blue_concrete 160)
fi
# Diagnostics only: what the floor and the shaft read at the two candidate origins.
echo "sanctum [0,74,0]: $(ctl block 0 74 0 2>&1 | tr -d '\n')"
echo "sanctum [0,1,0]: $(ctl block 0 1 0 2>&1 | tr -d '\n')"
echo "sanctum [31,75,31]: $(ctl block 31 75 31 2>&1 | tr -d '\n')"
echo "sanctum shell at [0,75,0]: ${sanctum_state:-none}; first blue_concrete in column [0,*,0]: ${sanctum_shell:-none}"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'Generated structure' <<<"$sanctum_place" \
        || fail "the tower family did not place: $sanctum_place"
    grep -q 'the_bumblezone:sempiternal_sanctum_blue' <<<"$sanctum_place" \
        || fail "the placed structure is not the blue sanctum: $sanctum_place"
    [ "$sanctum_shell" = 75 ] \
        || fail "the tower's first shell block is at y=${sanctum_shell:-none}, not 75 (origin 74 + rel 1)"
    grep -Fq '"block":"minecraft:blue_concrete"' <<<"$sanctum_state" \
        || fail "the sanctum's perimeter shell is not blue_concrete at [0,75,0] (origin 74 + rel 1): $sanctum_state"
fi

say "the grove family places its trunk"
# cherry_veteran_tree: start height absolute 41, box [25, 22, 25]; the grove
# shape writes its trunk as the primary block at the box centre [12, *, 12],
# so rel y 1 reads at [12, 42, 12] as cherry_log. The 25-wide box spans chunks
# 0..1 (the maze leg loaded them; restated so this leg stands on its own).
tree_forceload=$(ctl command "execute in minecraft:overworld run forceload add 0 0 31 31" 2>&1 | tr -d '\n')
echo "tree forceload: $tree_forceload"
tree_place=$(ctl command "execute in minecraft:overworld run place structure the_bumblezone:cherry_veteran_tree 8 8 8" 2>&1 | tr -d '\n')
echo "place tree: $tree_place"
tree_state=""
tree_trunk=""
if grep -q 'Generated structure' <<<"$tree_place"; then
    tree_state=$(settled_block 12 42 12 '"block":"minecraft:cherry_log"')
    tree_trunk=$(find_block_y 12 12 minecraft:cherry_log 160)
fi
echo "tree trunk at [12,42,12]: ${tree_state:-none}; first cherry_log in column [12,*,12]: ${tree_trunk:-none}"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'Generated structure' <<<"$tree_place" \
        || fail "the grove family did not place: $tree_place"
    grep -q 'the_bumblezone:cherry_veteran_tree' <<<"$tree_place" \
        || fail "the placed structure is not the cherry veteran tree: $tree_place"
    [ "$tree_trunk" = 42 ] \
        || fail "the grove's trunk starts at y=${tree_trunk:-none}, not 42 (origin 41 + rel 1)"
    grep -Fq '"block":"minecraft:cherry_log"' <<<"$tree_state" \
        || fail "the grove's trunk is not cherry_log at [12,42,12] (origin 41 + rel 1): $tree_state"
fi

say "the arena family places its yard wall"
# ancient_hoops: start height absolute 38, box [9, 20, 5] (one chunk); the
# arena shape writes its perimeter wall as the primary block at rel y 1, so
# [1, 1, 0] reads at [1, 39, 0] as polished_blackstone (x=1 is not the gate at
# width/2..width/2+1).
hoops_place=$(ctl command "execute in minecraft:overworld run place structure the_bumblezone:ancient_hoops 8 8 8" 2>&1 | tr -d '\n')
echo "place hoops: $hoops_place"
hoops_state=""
hoops_wall=""
if grep -q 'Generated structure' <<<"$hoops_place"; then
    hoops_state=$(settled_block 1 39 0 '"block":"minecraft:polished_blackstone"')
    hoops_wall=$(find_block_y 1 0 minecraft:polished_blackstone 160)
fi
echo "hoops wall at [1,39,0]: ${hoops_state:-none}; first polished_blackstone in column [1,*,0]: ${hoops_wall:-none}"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'Generated structure' <<<"$hoops_place" \
        || fail "the arena family did not place: $hoops_place"
    grep -q 'the_bumblezone:ancient_hoops' <<<"$hoops_place" \
        || fail "the placed structure is not the ancient hoops: $hoops_place"
    [ "$hoops_wall" = 39 ] \
        || fail "the arena's yard wall starts at y=${hoops_wall:-none}, not 39 (origin 38 + rel 1)"
    grep -Fq '"block":"minecraft:polished_blackstone"' <<<"$hoops_state" \
        || fail "the arena's yard wall is not polished_blackstone at [1,39,0] (origin 38 + rel 1): $hoops_state"
fi

say "the structure readout prints the declaration and the game's tag row"
ctl chat "/the_bumblezone structure the_bumblezone:hive_temple" >/dev/null
structure_lines=""
for i in $(seq 1 40); do
    structure_lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'structure: type the_bumblezone:generic_optimized_structure' <<<"$structure_lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "structure readout: $structure_lines"
STRUCTURE_EXPECTED='the_bumblezone:hive_temple structure: type the_bumblezone:generic_optimized_structure | start_pool the_bumblezone:hive_temple | biomes #the_bumblezone:has_structure/hive_temple | size 6 | step surface_structures | start_height absolute -8'
TAG_ROW_EXPECTED='#the_bumblezone:has_structure/hive_temple: the_bumblezone:hive_pillar=true the_bumblezone:hive_wall=true the_bumblezone:pollinated_fields=true the_bumblezone:pollinated_pillar=true the_bumblezone:sugar_water_floor=true the_bumblezone:crystal_canyon=true the_bumblezone:floral_meadow=true the_bumblezone:howling_constructs=true the_bumblezone:bumbling_beepartments=true (9 of 9)'
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$STRUCTURE_EXPECTED" <<<"$structure_lines" \
        || fail "the structure readout did not print the jar's declaration: $structure_lines"
    grep -Fq "$TAG_ROW_EXPECTED" <<<"$structure_lines" \
        || fail "the structure readout did not print the game's biome tag row: $structure_lines"
fi
ctl chat "/the_bumblezone structure the_bumblezone:no_such_structure" >/dev/null
unknown_structure=""
for i in $(seq 1 20); do
    unknown_structure=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'no_such_structure structure: unknown structure' <<<"$unknown_structure"; then break; fi
    ctl wait 1 >/dev/null
done
echo "unknown-structure reply: $unknown_structure"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'the_bumblezone:no_such_structure structure: unknown structure' <<<"$unknown_structure" \
        || fail "an unknown structure was not refused: $unknown_structure"
fi

say "the ship and cave room readouts print their declarations and the game's tag rows"
ctl chat "/the_bumblezone structure the_bumblezone:pirate_ship" >/dev/null
ship_lines=""
for i in $(seq 1 40); do
    ship_lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'pirate_ship structure: type' <<<"$ship_lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "ship readout: $ship_lines"
SHIP_EXPECTED='the_bumblezone:pirate_ship structure: type the_bumblezone:generic_optimized_structure | start_pool the_bumblezone:pirate_ship/main | biomes #the_bumblezone:has_structure/pirate_ship | size 6 | step surface_structures | start_height absolute 34'
SHIP_TAG_ROW='#the_bumblezone:has_structure/pirate_ship: the_bumblezone:hive_pillar=false the_bumblezone:hive_wall=false the_bumblezone:pollinated_fields=false the_bumblezone:pollinated_pillar=false the_bumblezone:sugar_water_floor=true the_bumblezone:crystal_canyon=false the_bumblezone:floral_meadow=false the_bumblezone:howling_constructs=false the_bumblezone:bumbling_beepartments=false (9 of 9)'
ctl chat "/the_bumblezone structure the_bumblezone:honey_cave_room" >/dev/null
cave_lines=""
for i in $(seq 1 40); do
    cave_lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'honey_cave_room structure: type' <<<"$cave_lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "cave readout: $cave_lines"
CAVE_EXPECTED='the_bumblezone:honey_cave_room structure: type the_bumblezone:honey_cave_room | start_pool the_bumblezone:honey_cave_room | biomes #the_bumblezone:has_structure/honey_cave_room | size 6 | step underground_structures | start_height absolute 0'
CAVE_TAG_ROW='#the_bumblezone:has_structure/honey_cave_room: the_bumblezone:hive_pillar=true the_bumblezone:hive_wall=false the_bumblezone:pollinated_fields=false the_bumblezone:pollinated_pillar=true the_bumblezone:sugar_water_floor=false the_bumblezone:crystal_canyon=false the_bumblezone:floral_meadow=false the_bumblezone:howling_constructs=false the_bumblezone:bumbling_beepartments=false (9 of 9)'
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$SHIP_EXPECTED" <<<"$ship_lines" \
        || fail "the ship readout did not print the jar's declaration: $ship_lines"
    grep -Fq "$SHIP_TAG_ROW" <<<"$ship_lines" \
        || fail "the ship readout did not print the game's tag row: $ship_lines"
    grep -Fq "$CAVE_EXPECTED" <<<"$cave_lines" \
        || fail "the cave room readout did not print the jar's declaration: $cave_lines"
    grep -Fq "$CAVE_TAG_ROW" <<<"$cave_lines" \
        || fail "the cave room readout did not print the game's tag row: $cave_lines"
fi

say "the cell maze readout prints its declaration and the game's tag row"
ctl chat "/the_bumblezone structure the_bumblezone:cell_maze" >/dev/null
maze_lines=""
for i in $(seq 1 40); do
    maze_lines=$(ctl messages 10 | jq -r '.chat[]?')
    if grep -q 'cell_maze structure: type' <<<"$maze_lines" \
        && grep -q 'has_structure/cell_maze:' <<<"$maze_lines"; then break; fi
    ctl wait 2 >/dev/null
done
echo "maze readout: $maze_lines"
MAZE_EXPECTED='the_bumblezone:cell_maze structure: type the_bumblezone:generic_optimized_structure | start_pool the_bumblezone:cell_maze/start_pool | biomes #the_bumblezone:has_structure/cell_maze | size 7 | step surface_structures | start_height absolute 40'
MAZE_TAG_ROW='#the_bumblezone:has_structure/cell_maze: the_bumblezone:hive_pillar=true the_bumblezone:hive_wall=true the_bumblezone:pollinated_fields=true the_bumblezone:pollinated_pillar=true the_bumblezone:sugar_water_floor=false the_bumblezone:crystal_canyon=false the_bumblezone:floral_meadow=true the_bumblezone:howling_constructs=false the_bumblezone:bumbling_beepartments=false (9 of 9)'
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$MAZE_EXPECTED" <<<"$maze_lines" \
        || fail "the maze readout did not print the jar's declaration: $maze_lines"
    grep -Fq "$MAZE_TAG_ROW" <<<"$maze_lines" \
        || fail "the maze readout did not print the game's tag row: $maze_lines"
fi

say "the ship readout is on screen (offscreen frame)"
ctl screenshot "$SHOT_DIR/ship-chat.png" || fail "ctl screenshot failed (ship frame)"
[ -s "$SHOT_DIR/ship-chat.png" ] || fail "the ship frame was not written"
cmp -s "$SHOT_DIR/tag-chat.png" "$SHOT_DIR/ship-chat.png" \
    && fail "the ship frame is identical to the tag frame (nothing drawn)"
echo "frame: $SHOT_DIR/ship-chat.png $(sha256sum "$SHOT_DIR/ship-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/ship-chat.png") B"

say "the structure readout is on screen (offscreen frame)"
ctl screenshot "$SHOT_DIR/structure-chat.png" || fail "ctl screenshot failed (structure frame)"
[ -s "$SHOT_DIR/structure-chat.png" ] || fail "the structure frame was not written"
cmp -s "$SHOT_DIR/tag-chat.png" "$SHOT_DIR/structure-chat.png" \
    && fail "the structure frame is identical to the tag frame (nothing drawn)"
echo "frame: $SHOT_DIR/structure-chat.png $(sha256sum "$SHOT_DIR/structure-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/structure-chat.png") B"

say "the maze readout is on screen (offscreen frame)"
ctl screenshot "$SHOT_DIR/maze-chat.png" || fail "ctl screenshot failed (maze frame)"
[ -s "$SHOT_DIR/maze-chat.png" ] || fail "the maze frame was not written"
cmp -s "$SHOT_DIR/structure-chat.png" "$SHOT_DIR/maze-chat.png" \
    && fail "the maze frame is identical to the structure frame (nothing drawn)"
echo "frame: $SHOT_DIR/maze-chat.png $(sha256sum "$SHOT_DIR/maze-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/maze-chat.png") B"

say "the new layout families' declarations read out"
# Each readout prints the declaration line and the game's tag row; the
# declaration is asserted here so the frame below shows asserted content.
# This runs after every older readout leg: those legs' readiness markers are
# chat-window greps, and these lines would satisfy a generic one early.
SANCTUM_DECL='the_bumblezone:sempiternal_sanctum_blue structure: type the_bumblezone:generic_optimized_structure | start_pool the_bumblezone:sempiternal_sanctum/blue/start_pool | biomes #the_bumblezone:has_structure/sempiternal_sanctums | size 10 | step surface_structures | start_height absolute 74'
TREE_DECL='the_bumblezone:cherry_veteran_tree structure: type the_bumblezone:generic_optimized_structure | start_pool the_bumblezone:cherry_veteran_tree/main | biomes #the_bumblezone:has_structure/cherry_veteran_tree | size 7 | step local_modifications | start_height absolute 41'
HOOPS_DECL='the_bumblezone:ancient_hoops structure: type the_bumblezone:generic_optimized_structure | start_pool the_bumblezone:ancient_hoops/start_pool | biomes #the_bumblezone:has_structure/ancient_hoops | size 6 | step surface_structures | start_height absolute 38'
for row in "sempiternal_sanctum_blue|$SANCTUM_DECL" "cherry_veteran_tree|$TREE_DECL" "ancient_hoops|$HOOPS_DECL"; do
    IFS='|' read -r sname swant <<<"$row"
    probe_biome "/the_bumblezone structure the_bumblezone:$sname" "$sname structure: type"
    echo "probe the_bumblezone:$sname"
    echo "reply: $PROBE_LINES"
    if [ "$SELFTEST" != 1 ]; then
        grep -Fq "$swant" <<<"$PROBE_LINES" \
            || fail "the_bumblezone:$sname did not print the jar's declaration: $PROBE_LINES"
    fi
done

say "the new layout families are on screen (offscreen frame)"
ctl screenshot "$SHOT_DIR/layouts-chat.png" || fail "ctl screenshot failed (layouts frame)"
[ -s "$SHOT_DIR/layouts-chat.png" ] || fail "the layouts frame was not written"
cmp -s "$SHOT_DIR/tag-chat.png" "$SHOT_DIR/layouts-chat.png" \
    && fail "the layouts frame is identical to the tag frame (nothing drawn)"
echo "frame: $SHOT_DIR/layouts-chat.png $(sha256sum "$SHOT_DIR/layouts-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/layouts-chat.png") B"

say "the decoration path runs the carried placed feature during chunk generation"
# The placed feature sits in hive_pillar's step 0. The FEATURES status runs only
# when the generator asks for it (VanillaStages.features; the unit test asserts
# the port's answer), and this leg proves the game side: pick a chunk whose y=0
# quart is hive_pillar from the registered source's own readout, force-load it
# (so chunk generation, not a command, produces it), then read the level's
# bottom layer BEFORE any /place feature. The jar's feature writes its diff-0
# row (y = min_y) unconditionally, so y 0 is the deterministic read.
# The chunk search reads only the reply to the probe it just sent (the newest
# chat line): a whole-window grep once matched a stale `hive_pillar` reply
# from an earlier probe (the 0.1.18 run landed on a pollinated_fields chunk
# whose 3x3 neighbourhood happened to hold a hive_pillar chunk). This leg
# requires the chunk's own quart to be hive_pillar.
dimension_biome_at_y() { # <x> <y> <z>: the biome the registered source answers there
    # Anchor to a unique /say marker emitted just before this probe in the
    # ordered chat window, then read the first biome reply after it. The old
    # before/after multiset diff (jq array subtraction) removed ALL copies of
    # a repeated identical reply once the 20-line window slid, so consecutive
    # probes in the same biome lost their reply; slash-command echoes are not
    # recorded in .chat[] either. A unique say marker is always recorded.
    local marker="BZQ_${1}_${2}_${3}"
    local lines reply="" i idx
    ctl command "say $marker" >/dev/null
    ctl chat "/the_bumblezone dimension $1 $2 $3 20261105" >/dev/null
    for i in $(seq 1 40); do
        lines=$(ctl messages 20 | jq -r '.chat[]?' 2>/dev/null)
        idx=$(grep -n -F "$marker" <<<"$lines" | tail -1 | cut -d: -f1)
        if [ -n "$idx" ]; then
            # `.chat[]` is newest-first: this probe's reply (sent after the
            # marker) sits ABOVE the marker (smaller line numbers).
            reply=$(head -n "$((idx - 1))" <<<"$lines" | grep '| biome the_bumblezone:' | tail -1)
            [ -n "$reply" ] && break
        fi
        ctl wait 2 >/dev/null
    done
    echo "$reply"
}
dimension_biome_at() { dimension_biome_at_y "$1" 0 "$2"; }
DECO_X=""
DECO_Z=""
for cx in 200 216 232 248 264; do
    for cz in 200 216 232 248 264; do
        deco_reply=$(dimension_biome_at $((cx * 16)) $((cz * 16)))
        if grep -q '| biome the_bumblezone:hive_pillar (' <<<"$deco_reply"; then
            DECO_X=$((cx * 16))
            DECO_Z=$((cz * 16))
            echo "search reply [$((cx * 16)),0,$((cz * 16))]: $deco_reply"
            break 2
        fi
    done
done
[ -n "$DECO_X" ] || fail "no hive_pillar chunk was found in the probed grid"
echo "decoration chunk [$DECO_X,0,$DECO_Z] is hive_pillar (the source's own readout)"
ctl command "execute in $DIMENSION run forceload add $DECO_X $DECO_Z" >/dev/null
deco_ready=""
for i in $(seq 1 40); do
    deco_ready=$(ctl command "execute in $DIMENSION unless block $DECO_X 0 $DECO_Z minecraft:air run say BZ_DECO_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_DECO_READY <<<"$deco_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$DECO_X,0,$DECO_Z]: $deco_ready"
deco_wax=$(ctl command "execute in $DIMENSION if block $DECO_X 0 $DECO_Z the_bumblezone:beehive_beeswax run say BZ_WAX_DECORATED" 2>&1 | tr -d '\n')
echo "decorated floor [$DECO_X,0,$DECO_Z]: $deco_wax"
deco_plain=$(ctl command "execute in $DIMENSION if block $DECO_X 0 $DECO_Z minecraft:honeycomb_block run say BZ_WAX_PLAIN" 2>&1 | tr -d '\n')
echo "decorated floor plain honeycomb [$DECO_X,0,$DECO_Z]: $deco_plain"
if [ "$SELFTEST" != 1 ]; then
    grep -q BZ_WAX_DECORATED <<<"$deco_wax" \
        || fail "the carried placed feature did not run from the biome step during chunk generation: $deco_wax"
fi
ctl screenshot "$SHOT_DIR/decoration-baseline.png" || fail "ctl screenshot failed (decoration baseline)"
ctl command "execute in $DIMENSION run say BZ_DECORATION hive chunk $((DECO_X / 16)),$((DECO_Z / 16)) wax $(grep -q BZ_WAX_DECORATED <<<"$deco_wax" && echo yes || echo no) plain $(grep -q BZ_WAX_PLAIN <<<"$deco_plain" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/decoration-chat.png" || fail "ctl screenshot failed (decoration frame)"
[ -s "$SHOT_DIR/decoration-chat.png" ] || fail "the decoration frame was not written"
cmp -s "$SHOT_DIR/decoration-baseline.png" "$SHOT_DIR/decoration-chat.png" \
    && fail "the decoration frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/decoration-chat.png $(sha256sum "$SHOT_DIR/decoration-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/decoration-chat.png") B"

say "the thinned boundary rows follow the jar's per-row chance (decoration oracle)"
# The four thinned rows of beehive_beeswax_boundaries: y 5 and y 6 on the floor
# (diff 5 and 6 from min_y 0), y 250 and y 251 on the ceiling (diff 6 and 5
# from max_y 255). wax_layer_threshold(diff) = (diff - 4) / 3: 1/3 at diff 5
# and 2/3 at diff 6; a cell is written only when the threshold is below the
# nextFloat() draw. The draws come from the game's placed-feature random,
# seeded set_decoration_seed(seed, chunk.x*16, chunk.z*16) then
# set_feature_seed(feature_seed, 0, 0) (the carried feature is the first entry
# of hive_pillar's step 0). tools/wax_oracle.py re-derives them in plain
# Python -- its --selftest replays the pin's XoroshiroRandom next_gaussian
# bit vectors -- and its --plan 20261105 216 264 prints the masks below for
# the decorated chunk (216,264): z=8 -> cells (x=0..15, z=8), x=8 -> cells
# (x=8, z=0..15). Every cell is a server-side `if block` probe of
# the_bumblezone:beehive_beeswax, so each bit is a fail-capable assertion.
THIN_Z8_5="1101111001001110"
THIN_Z8_6="1010000011011101"
THIN_Z8_250="1000101000100000"
THIN_Z8_251="1010011001101101"
THIN_X8_5="1011111000011110"
THIN_X8_6="1000011111000000"
THIN_X8_250="0000000101000010"
THIN_X8_251="1111101001101110"
# The second hive_pillar decoration origin, chunk (232,232) at [3712,0,3712],
# has its own decoration seed and therefore its own eight masks:
# tools/wax_oracle.py --plan 20261105 232 232 (verified by --check-e2e).
CHUNK2_Z8_5="1001110001111011"
CHUNK2_Z8_6="1101000000000011"
CHUNK2_Z8_250="0000010011000100"
CHUNK2_Z8_251="0110110011111111"
CHUNK2_X8_5="1111111100110001"
CHUNK2_X8_6="0001010100011000"
CHUNK2_X8_250="1101000010001010"
CHUNK2_X8_251="0011111010010111"
# The third hive_pillar decoration origin, chunk (248,216) at [3968,0,3456],
# whose 3x3 quart neighbourhood is mixed (six non-hive_pillar neighbours).
# Its eight masks come from tools/wax_oracle.py --plan 20261105 248 216
# (verified by --check-e2e).
CHUNK3_Z8_5="1111111111111111"
CHUNK3_Z8_6="0110111010000100"
CHUNK3_Z8_250="0010000000000110"
CHUNK3_Z8_251="1011111111011111"
CHUNK3_X8_5="1111101011101001"
CHUNK3_X8_6="0101001010111110"
CHUNK3_X8_250="1010010000000000"
CHUNK3_X8_251="0110011110111011"
thin_mask_z_at() { # <origin_x> <origin_z> <y> <fixed_z> <marker>: cells x=0..15 -> 16-char mask
    local ox=$1 oz=$2 y=$3 fz=$4 marker=$5 x reply mask=""
    for x in $(seq 0 15); do
        reply=$(ctl command "execute in $DIMENSION if block $((ox + x)) $y $((oz + fz)) the_bumblezone:beehive_beeswax run say ${marker}_${x}" 2>&1 | tr -d '\n')
        if grep -Fq "${marker}_${x}\"" <<<"$reply"; then mask="${mask}1"; else mask="${mask}0"; fi
    done
    echo "$mask"
}
thin_mask_x_at() { # <origin_x> <origin_z> <y> <fixed_x> <marker>: cells z=0..15 -> 16-char mask
    local ox=$1 oz=$2 y=$3 fx=$4 marker=$5 z reply mask=""
    for z in $(seq 0 15); do
        reply=$(ctl command "execute in $DIMENSION if block $((ox + fx)) $y $((oz + z)) the_bumblezone:beehive_beeswax run say ${marker}_${z}" 2>&1 | tr -d '\n')
        if grep -Fq "${marker}_${z}\"" <<<"$reply"; then mask="${mask}1"; else mask="${mask}0"; fi
    done
    echo "$mask"
}
thin_mask_z() { thin_mask_z_at "$DECO_X" "$DECO_Z" "$1" "$2" "$3"; }
thin_mask_x() { thin_mask_x_at "$DECO_X" "$DECO_Z" "$1" "$2" "$3"; }
# The rows the jar always fills (diff <= 4) and an interior cell: the wax is
# only on the boundary layers, so the thinning is not a whole-column artifact.
THIN_FULL_Z4=$(thin_mask_z 4 8 BZ_THINZ4)
THIN_FULL_Z252=$(thin_mask_z 252 8 BZ_THINZ252)
THIN_MIDDLE=$(ctl command "execute in $DIMENSION if block $((DECO_X + 8)) 100 $((DECO_Z + 8)) the_bumblezone:beehive_beeswax run say BZ_THIN_MIDDLE" 2>&1 | tr -d '\n')
THIN_Z8_5_GOT=$(thin_mask_z 5 8 BZ_THINZ5)
THIN_Z8_6_GOT=$(thin_mask_z 6 8 BZ_THINZ6)
THIN_Z8_250_GOT=$(thin_mask_z 250 8 BZ_THINZ250)
THIN_Z8_251_GOT=$(thin_mask_z 251 8 BZ_THINZ251)
THIN_X8_5_GOT=$(thin_mask_x 5 8 BZ_THINX5)
THIN_X8_6_GOT=$(thin_mask_x 6 8 BZ_THINX6)
THIN_X8_250_GOT=$(thin_mask_x 250 8 BZ_THINX250)
THIN_X8_251_GOT=$(thin_mask_x 251 8 BZ_THINX251)
echo "thinned rows chunk [$((DECO_X / 16)),$((DECO_Z / 16))]:"
echo "  y 4   (z=8, full):     got $THIN_FULL_Z4"
echo "  y 252 (z=8, full):     got $THIN_FULL_Z252"
echo "  y 5   (z=8, 1/3):      got $THIN_Z8_5_GOT want $THIN_Z8_5"
echo "  y 6   (z=8, 2/3):      got $THIN_Z8_6_GOT want $THIN_Z8_6"
echo "  y 250 (z=8, 2/3):      got $THIN_Z8_250_GOT want $THIN_Z8_250"
echo "  y 251 (z=8, 1/3):      got $THIN_Z8_251_GOT want $THIN_Z8_251"
echo "  y 5   (x=8, 1/3):      got $THIN_X8_5_GOT want $THIN_X8_5"
echo "  y 6   (x=8, 2/3):      got $THIN_X8_6_GOT want $THIN_X8_6"
echo "  y 250 (x=8, 2/3):      got $THIN_X8_250_GOT want $THIN_X8_250"
echo "  y 251 (x=8, 1/3):      got $THIN_X8_251_GOT want $THIN_X8_251"
echo "  middle [$(($DECO_X + 8)),100,$((DECO_Z + 8))]: $THIN_MIDDLE"
if [ "$SELFTEST" != 1 ]; then
    [ "$THIN_FULL_Z4" = "1111111111111111" ] \
        || fail "the always-filled row y 4 is not all wax at z=8: $THIN_FULL_Z4"
    [ "$THIN_FULL_Z252" = "1111111111111111" ] \
        || fail "the always-filled row y 252 is not all wax at z=8: $THIN_FULL_Z252"
    if grep -Fq '] BZ_THIN_MIDDLE' <<<"$THIN_MIDDLE"; then
        fail "the feature wrote wax at the interior cell [$(($DECO_X + 8)),100,$((DECO_Z + 8))]: $THIN_MIDDLE"
    fi
    [ "$THIN_Z8_5_GOT" = "$THIN_Z8_5" ] \
        || fail "y 5 (diff 5, 1/3) at z=8 is $THIN_Z8_5_GOT, the oracle says $THIN_Z8_5"
    [ "$THIN_Z8_6_GOT" = "$THIN_Z8_6" ] \
        || fail "y 6 (diff 6, 2/3) at z=8 is $THIN_Z8_6_GOT, the oracle says $THIN_Z8_6"
    [ "$THIN_Z8_250_GOT" = "$THIN_Z8_250" ] \
        || fail "y 250 (diff 6, 2/3) at z=8 is $THIN_Z8_250_GOT, the oracle says $THIN_Z8_250"
    [ "$THIN_Z8_251_GOT" = "$THIN_Z8_251" ] \
        || fail "y 251 (diff 5, 1/3) at z=8 is $THIN_Z8_251_GOT, the oracle says $THIN_Z8_251"
    [ "$THIN_X8_5_GOT" = "$THIN_X8_5" ] \
        || fail "y 5 (diff 5, 1/3) at x=8 is $THIN_X8_5_GOT, the oracle says $THIN_X8_5"
    [ "$THIN_X8_6_GOT" = "$THIN_X8_6" ] \
        || fail "y 6 (diff 6, 2/3) at x=8 is $THIN_X8_6_GOT, the oracle says $THIN_X8_6"
    [ "$THIN_X8_250_GOT" = "$THIN_X8_250" ] \
        || fail "y 250 (diff 6, 2/3) at x=8 is $THIN_X8_250_GOT, the oracle says $THIN_X8_250"
    [ "$THIN_X8_251_GOT" = "$THIN_X8_251" ] \
        || fail "y 251 (diff 5, 1/3) at x=8 is $THIN_X8_251_GOT, the oracle says $THIN_X8_251"
fi
ctl screenshot "$SHOT_DIR/thinned-baseline.png" || fail "ctl screenshot failed (thinned baseline)"
ctl command "execute in $DIMENSION run say BZ_WAX_THINNED chunk $((DECO_X / 16)),$((DECO_Z / 16)) y5 $(grep -o '1' <<<"$THIN_Z8_5_GOT" | wc -l) y6 $(grep -o '1' <<<"$THIN_Z8_6_GOT" | wc -l) y250 $(grep -o '1' <<<"$THIN_Z8_250_GOT" | wc -l) y251 $(grep -o '1' <<<"$THIN_Z8_251_GOT" | wc -l) of 16" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/thinned-chat.png" || fail "ctl screenshot failed (thinned frame)"
[ -s "$SHOT_DIR/thinned-chat.png" ] || fail "the thinned frame was not written"
cmp -s "$SHOT_DIR/thinned-baseline.png" "$SHOT_DIR/thinned-chat.png" \
    && fail "the thinned frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/thinned-chat.png $(sha256sum "$SHOT_DIR/thinned-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/thinned-chat.png") B"

say "the decoration oracle holds at a second hive_pillar chunk (232,232)"
# A second, independent hive_pillar decoration origin at the same seed: chunk
# (232,232) [3712,0,3712], whose set_decoration_seed differs from (216,264),
# so every thinned mask must differ and match tools/wax_oracle.py --plan
# 20261105 232 232. The source's own readout proves the chunk's biome.
SECOND_X=3712
SECOND_Z=3712
CHUNK2_REPLY=$(dimension_biome_at "$SECOND_X" "$SECOND_Z")
echo "chunk2 search reply [$SECOND_X,0,$SECOND_Z]: $CHUNK2_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -q '| biome the_bumblezone:hive_pillar (' <<<"$CHUNK2_REPLY" \
        || fail "chunk (232,232) is not hive_pillar: $CHUNK2_REPLY"
fi
ctl command "execute in $DIMENSION run forceload add $SECOND_X $SECOND_Z" >/dev/null
deco2_ready=""
for i in $(seq 1 40); do
    deco2_ready=$(ctl command "execute in $DIMENSION unless block $SECOND_X 0 $SECOND_Z minecraft:air run say BZ_DECO2_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_DECO2_READY <<<"$deco2_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$SECOND_X,0,$SECOND_Z]: $deco2_ready"
deco2_wax=$(ctl command "execute in $DIMENSION if block $SECOND_X 0 $SECOND_Z the_bumblezone:beehive_beeswax run say BZ_DECO2_WAX" 2>&1 | tr -d '\n')
echo "decorated floor [$SECOND_X,0,$SECOND_Z]: $deco2_wax"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_DECO2_WAX' <<<"$deco2_wax" \
        || fail "the carried placed feature did not run in chunk (232,232): $deco2_wax"
fi
CHUNK2_FULL_Z4=$(thin_mask_z_at "$SECOND_X" "$SECOND_Z" 4 8 BZ_C2Z4)
CHUNK2_FULL_Z252=$(thin_mask_z_at "$SECOND_X" "$SECOND_Z" 252 8 BZ_C2Z252)
CHUNK2_MIDDLE=$(ctl command "execute in $DIMENSION if block $((SECOND_X + 8)) 100 $((SECOND_Z + 8)) the_bumblezone:beehive_beeswax run say BZ_C2_MIDDLE" 2>&1 | tr -d '\n')
CHUNK2_Z8_5_GOT=$(thin_mask_z_at "$SECOND_X" "$SECOND_Z" 5 8 BZ_C2Z5)
CHUNK2_Z8_6_GOT=$(thin_mask_z_at "$SECOND_X" "$SECOND_Z" 6 8 BZ_C2Z6)
CHUNK2_Z8_250_GOT=$(thin_mask_z_at "$SECOND_X" "$SECOND_Z" 250 8 BZ_C2Z250)
CHUNK2_Z8_251_GOT=$(thin_mask_z_at "$SECOND_X" "$SECOND_Z" 251 8 BZ_C2Z251)
CHUNK2_X8_5_GOT=$(thin_mask_x_at "$SECOND_X" "$SECOND_Z" 5 8 BZ_C2X5)
CHUNK2_X8_6_GOT=$(thin_mask_x_at "$SECOND_X" "$SECOND_Z" 6 8 BZ_C2X6)
CHUNK2_X8_250_GOT=$(thin_mask_x_at "$SECOND_X" "$SECOND_Z" 250 8 BZ_C2X250)
CHUNK2_X8_251_GOT=$(thin_mask_x_at "$SECOND_X" "$SECOND_Z" 251 8 BZ_C2X251)
echo "thinned rows chunk [232,232]:"
echo "  y 4   (z=8, full):     got $CHUNK2_FULL_Z4"
echo "  y 252 (z=8, full):     got $CHUNK2_FULL_Z252"
echo "  y 5   (z=8, 1/3):      got $CHUNK2_Z8_5_GOT want $CHUNK2_Z8_5"
echo "  y 6   (z=8, 2/3):      got $CHUNK2_Z8_6_GOT want $CHUNK2_Z8_6"
echo "  y 250 (z=8, 2/3):      got $CHUNK2_Z8_250_GOT want $CHUNK2_Z8_250"
echo "  y 251 (z=8, 1/3):      got $CHUNK2_Z8_251_GOT want $CHUNK2_Z8_251"
echo "  y 5   (x=8, 1/3):      got $CHUNK2_X8_5_GOT want $CHUNK2_X8_5"
echo "  y 6   (x=8, 2/3):      got $CHUNK2_X8_6_GOT want $CHUNK2_X8_6"
echo "  y 250 (x=8, 2/3):      got $CHUNK2_X8_250_GOT want $CHUNK2_X8_250"
echo "  y 251 (x=8, 1/3):      got $CHUNK2_X8_251_GOT want $CHUNK2_X8_251"
echo "  middle [$(($SECOND_X + 8)),100,$(($SECOND_Z + 8))]: $CHUNK2_MIDDLE"
if [ "$SELFTEST" != 1 ]; then
    [ "$CHUNK2_FULL_Z4" = "1111111111111111" ] \
        || fail "chunk2 always-filled row y 4 is not all wax at z=8: $CHUNK2_FULL_Z4"
    [ "$CHUNK2_FULL_Z252" = "1111111111111111" ] \
        || fail "chunk2 always-filled row y 252 is not all wax at z=8: $CHUNK2_FULL_Z252"
    if grep -Fq '] BZ_C2_MIDDLE' <<<"$CHUNK2_MIDDLE"; then
        fail "chunk2 feature wrote wax at the interior cell: $CHUNK2_MIDDLE"
    fi
    [ "$CHUNK2_Z8_5_GOT" = "$CHUNK2_Z8_5" ] \
        || fail "chunk2 y 5 (z=8) is $CHUNK2_Z8_5_GOT, the oracle says $CHUNK2_Z8_5"
    [ "$CHUNK2_Z8_6_GOT" = "$CHUNK2_Z8_6" ] \
        || fail "chunk2 y 6 (z=8) is $CHUNK2_Z8_6_GOT, the oracle says $CHUNK2_Z8_6"
    [ "$CHUNK2_Z8_250_GOT" = "$CHUNK2_Z8_250" ] \
        || fail "chunk2 y 250 (z=8) is $CHUNK2_Z8_250_GOT, the oracle says $CHUNK2_Z8_250"
    [ "$CHUNK2_Z8_251_GOT" = "$CHUNK2_Z8_251" ] \
        || fail "chunk2 y 251 (z=8) is $CHUNK2_Z8_251_GOT, the oracle says $CHUNK2_Z8_251"
    [ "$CHUNK2_X8_5_GOT" = "$CHUNK2_X8_5" ] \
        || fail "chunk2 y 5 (x=8) is $CHUNK2_X8_5_GOT, the oracle says $CHUNK2_X8_5"
    [ "$CHUNK2_X8_6_GOT" = "$CHUNK2_X8_6" ] \
        || fail "chunk2 y 6 (x=8) is $CHUNK2_X8_6_GOT, the oracle says $CHUNK2_X8_6"
    [ "$CHUNK2_X8_250_GOT" = "$CHUNK2_X8_250" ] \
        || fail "chunk2 y 250 (x=8) is $CHUNK2_X8_250_GOT, the oracle says $CHUNK2_X8_250"
    [ "$CHUNK2_X8_251_GOT" = "$CHUNK2_X8_251" ] \
        || fail "chunk2 y 251 (x=8) is $CHUNK2_X8_251_GOT, the oracle says $CHUNK2_X8_251"
fi
ctl screenshot "$SHOT_DIR/chunk2-baseline.png" || fail "ctl screenshot failed (chunk2 baseline)"
ctl command "execute in $DIMENSION run say BZ_WAX_CHUNK2 chunk 232,232 y5 $(grep -o '1' <<<"$CHUNK2_Z8_5_GOT" | wc -l) y6 $(grep -o '1' <<<"$CHUNK2_Z8_6_GOT" | wc -l) y250 $(grep -o '1' <<<"$CHUNK2_Z8_250_GOT" | wc -l) y251 $(grep -o '1' <<<"$CHUNK2_Z8_251_GOT" | wc -l) of 16" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/chunk2-chat.png" || fail "ctl screenshot failed (chunk2 frame)"
[ -s "$SHOT_DIR/chunk2-chat.png" ] || fail "the chunk2 frame was not written"
cmp -s "$SHOT_DIR/chunk2-baseline.png" "$SHOT_DIR/chunk2-chat.png" \
    && fail "the chunk2 frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/chunk2-chat.png $(sha256sum "$SHOT_DIR/chunk2-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/chunk2-chat.png") B"

say "the decoration oracle holds at a third hive_pillar chunk on a mixed 3x3 neighbourhood"
# The third origin, chunk (248,216) [3968,0,3456]: a hive_pillar quart whose
# 3x3 neighbourhood holds non-hive_pillar quarts (the decoration path selects
# features over that 3x3 biome step). The source's own readout proves both the
# centre quart and the mixed neighbourhood; the eight thinned masks must equal
# tools/wax_oracle.py --plan 20261105 248 216, which re-derives the game's
# placed-feature random for this origin.
THIRD_X=3968
THIRD_Z=3456
CHUNK3_NEIGHBOURS=""
CHUNK3_MIXED=0
for dx in -1 0 1; do
    for dz in -1 0 1; do
        nx=$((THIRD_X + dx * 16))
        nz=$((THIRD_Z + dz * 16))
        nb_reply=$(dimension_biome_at "$nx" "$nz")
        echo "chunk3 3x3 [$nx,0,$nz]: $nb_reply"
        CHUNK3_NEIGHBOURS="$CHUNK3_NEIGHBOURS$nb_reply"$'\n'
        if [ "$dx" = 0 ] && [ "$dz" = 0 ]; then
            if [ "$SELFTEST" != 1 ]; then
                grep -q '| biome the_bumblezone:hive_pillar (' <<<"$nb_reply" \
                    || fail "chunk (248,216) is not hive_pillar: $nb_reply"
            fi
        elif ! grep -q '| biome the_bumblezone:hive_pillar (' <<<"$nb_reply"; then
            CHUNK3_MIXED=$((CHUNK3_MIXED + 1))
        fi
    done
done
echo "chunk3 3x3 mixed non-hive_pillar neighbours: $CHUNK3_MIXED of 8"
if [ "$SELFTEST" != 1 ] && [ "$CHUNK3_MIXED" -lt 1 ]; then
    fail "chunk (248,216)'s 3x3 neighbourhood is uniform hive_pillar, not mixed"
fi
ctl command "execute in $DIMENSION run forceload add $THIRD_X $THIRD_Z" >/dev/null
deco3_ready=""
for i in $(seq 1 40); do
    deco3_ready=$(ctl command "execute in $DIMENSION unless block $THIRD_X 0 $THIRD_Z minecraft:air run say BZ_DECO3_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_DECO3_READY <<<"$deco3_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$THIRD_X,0,$THIRD_Z]: $deco3_ready"
deco3_wax=$(ctl command "execute in $DIMENSION if block $THIRD_X 0 $THIRD_Z the_bumblezone:beehive_beeswax run say BZ_DECO3_WAX" 2>&1 | tr -d '\n')
echo "decorated floor [$THIRD_X,0,$THIRD_Z]: $deco3_wax"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_DECO3_READY' <<<"$deco3_ready" \
        || fail "chunk (248,232) did not generate a solid floor: $deco3_ready"
    grep -q '] BZ_DECO3_WAX' <<<"$deco3_wax" \
        || fail "the carried placed feature did not run in chunk (248,232): $deco3_wax"
fi
CHUNK3_FULL_Z4=$(thin_mask_z_at "$THIRD_X" "$THIRD_Z" 4 8 BZ_C3Z4)
CHUNK3_FULL_Z252=$(thin_mask_z_at "$THIRD_X" "$THIRD_Z" 252 8 BZ_C3Z252)
CHUNK3_MIDDLE=$(ctl command "execute in $DIMENSION if block $((THIRD_X + 8)) 100 $((THIRD_Z + 8)) the_bumblezone:beehive_beeswax run say BZ_C3_MIDDLE" 2>&1 | tr -d '\n')
CHUNK3_Z8_5_GOT=$(thin_mask_z_at "$THIRD_X" "$THIRD_Z" 5 8 BZ_C3Z5)
CHUNK3_Z8_6_GOT=$(thin_mask_z_at "$THIRD_X" "$THIRD_Z" 6 8 BZ_C3Z6)
CHUNK3_Z8_250_GOT=$(thin_mask_z_at "$THIRD_X" "$THIRD_Z" 250 8 BZ_C3Z250)
CHUNK3_Z8_251_GOT=$(thin_mask_z_at "$THIRD_X" "$THIRD_Z" 251 8 BZ_C3Z251)
CHUNK3_X8_5_GOT=$(thin_mask_x_at "$THIRD_X" "$THIRD_Z" 5 8 BZ_C3X5)
CHUNK3_X8_6_GOT=$(thin_mask_x_at "$THIRD_X" "$THIRD_Z" 6 8 BZ_C3X6)
CHUNK3_X8_250_GOT=$(thin_mask_x_at "$THIRD_X" "$THIRD_Z" 250 8 BZ_C3X250)
CHUNK3_X8_251_GOT=$(thin_mask_x_at "$THIRD_X" "$THIRD_Z" 251 8 BZ_C3X251)
echo "thinned rows chunk [248,216]:"
echo "  y 4   (z=8, full):     got $CHUNK3_FULL_Z4"
echo "  y 252 (z=8, full):     got $CHUNK3_FULL_Z252"
echo "  y 5   (z=8, 1/3):      got $CHUNK3_Z8_5_GOT want $CHUNK3_Z8_5"
echo "  y 6   (z=8, 2/3):      got $CHUNK3_Z8_6_GOT want $CHUNK3_Z8_6"
echo "  y 250 (z=8, 2/3):      got $CHUNK3_Z8_250_GOT want $CHUNK3_Z8_250"
echo "  y 251 (z=8, 1/3):      got $CHUNK3_Z8_251_GOT want $CHUNK3_Z8_251"
echo "  y 5   (x=8, 1/3):      got $CHUNK3_X8_5_GOT want $CHUNK3_X8_5"
echo "  y 6   (x=8, 2/3):      got $CHUNK3_X8_6_GOT want $CHUNK3_X8_6"
echo "  y 250 (x=8, 2/3):      got $CHUNK3_X8_250_GOT want $CHUNK3_X8_250"
echo "  y 251 (x=8, 1/3):      got $CHUNK3_X8_251_GOT want $CHUNK3_X8_251"
echo "  middle [$(($THIRD_X + 8)),100,$(($THIRD_Z + 8))]: $CHUNK3_MIDDLE"
if [ "$SELFTEST" != 1 ]; then
    [ "$CHUNK3_FULL_Z4" = "1111111111111111" ] \
        || fail "chunk3 always-filled row y 4 is not all wax at z=8: $CHUNK3_FULL_Z4"
    [ "$CHUNK3_FULL_Z252" = "1111111111111111" ] \
        || fail "chunk3 always-filled row y 252 is not all wax at z=8: $CHUNK3_FULL_Z252"
    if grep -Fq '] BZ_C3_MIDDLE' <<<"$CHUNK3_MIDDLE"; then
        fail "chunk3 feature wrote wax at the interior cell: $CHUNK3_MIDDLE"
    fi
    [ "$CHUNK3_Z8_5_GOT" = "$CHUNK3_Z8_5" ] \
        || fail "chunk3 y 5 (z=8) is $CHUNK3_Z8_5_GOT, the oracle says $CHUNK3_Z8_5"
    [ "$CHUNK3_Z8_6_GOT" = "$CHUNK3_Z8_6" ] \
        || fail "chunk3 y 6 (z=8) is $CHUNK3_Z8_6_GOT, the oracle says $CHUNK3_Z8_6"
    [ "$CHUNK3_Z8_250_GOT" = "$CHUNK3_Z8_250" ] \
        || fail "chunk3 y 250 (z=8) is $CHUNK3_Z8_250_GOT, the oracle says $CHUNK3_Z8_250"
    [ "$CHUNK3_Z8_251_GOT" = "$CHUNK3_Z8_251" ] \
        || fail "chunk3 y 251 (z=8) is $CHUNK3_Z8_251_GOT, the oracle says $CHUNK3_Z8_251"
    [ "$CHUNK3_X8_5_GOT" = "$CHUNK3_X8_5" ] \
        || fail "chunk3 y 5 (x=8) is $CHUNK3_X8_5_GOT, the oracle says $CHUNK3_X8_5"
    [ "$CHUNK3_X8_6_GOT" = "$CHUNK3_X8_6" ] \
        || fail "chunk3 y 6 (x=8) is $CHUNK3_X8_6_GOT, the oracle says $CHUNK3_X8_6"
    [ "$CHUNK3_X8_250_GOT" = "$CHUNK3_X8_250" ] \
        || fail "chunk3 y 250 (x=8) is $CHUNK3_X8_250_GOT, the oracle says $CHUNK3_X8_250"
    [ "$CHUNK3_X8_251_GOT" = "$CHUNK3_X8_251" ] \
        || fail "chunk3 y 251 (x=8) is $CHUNK3_X8_251_GOT, the oracle says $CHUNK3_X8_251"
fi
ctl screenshot "$SHOT_DIR/chunk3-baseline.png" || fail "ctl screenshot failed (chunk3 baseline)"
ctl command "execute in $DIMENSION run say BZ_WAX_CHUNK3 chunk 248,216 y5 $(grep -o '1' <<<"$CHUNK3_Z8_5_GOT" | wc -l) y6 $(grep -o '1' <<<"$CHUNK3_Z8_6_GOT" | wc -l) y250 $(grep -o '1' <<<"$CHUNK3_Z8_250_GOT" | wc -l) y251 $(grep -o '1' <<<"$CHUNK3_Z8_251_GOT" | wc -l) of 16" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/chunk3-chat.png" || fail "ctl screenshot failed (chunk3 frame)"
[ -s "$SHOT_DIR/chunk3-chat.png" ] || fail "the chunk3 frame was not written"
cmp -s "$SHOT_DIR/chunk3-baseline.png" "$SHOT_DIR/chunk3-chat.png" \
    && fail "the chunk3 frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/chunk3-chat.png $(sha256sum "$SHOT_DIR/chunk3-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/chunk3-chat.png") B"

say "the carried carvable_wax_roads feature runs during floral_meadow decoration"
# The jar's carvable_wax_roads placed feature sits in floral_meadow step 0 with
# an empty placement list, so during decoration the feature origin is the chunk
# origin. In the force-loaded floral_meadow chunk (-15,0) at [-240,0,0] it
# checks the zoomed biome at y 70 (floral_meadow), scans each column for its
# dirt-family surface and writes carvable_wax[carving=bricks|flower] in the two
# OpenSimplex2 bands; tools/wax_roads_oracle.py re-derives every cell and
# --check-e2e pinned the cells below before launch. No /place feature ran.
FLORAL_BIOME_REPLY=$(dimension_biome_at_y "$FLORAL_X" 70 "$((FLORAL_Z + 10))")
echo "floral search reply [$FLORAL_X,70,$((FLORAL_Z + 10))]: $FLORAL_BIOME_REPLY"
FLORAL_DIFF_BIOME_REPLY=$(dimension_biome_at_y "$((FLORAL_X + 3))" 70 "$((FLORAL_Z + 1))")
echo "floral differential reply [$((FLORAL_X + 3)),70,$((FLORAL_Z + 1))]: $FLORAL_DIFF_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WAXROADS_BIOME" <<<"$FLORAL_BIOME_REPLY" \
        || fail "the floral_meadow cell's y=70 biome is not floral_meadow: $FLORAL_BIOME_REPLY"
    grep -Fq "$WAXROADS_DIFF_BIOME" <<<"$FLORAL_DIFF_BIOME_REPLY" \
        || fail "the differential cell's y=70 biome is not bumbling_beepartments: $FLORAL_DIFF_BIOME_REPLY"
fi
ctl command "execute in $DIMENSION run forceload add $FLORAL_X $FLORAL_Z" >/dev/null
floral_ready=""
for i in $(seq 1 40); do
    floral_ready=$(ctl command "execute in $DIMENSION unless block $FLORAL_X 0 $FLORAL_Z minecraft:air run say BZ_WAXROADS_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_WAXROADS_READY <<<"$floral_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$FLORAL_X,0,$FLORAL_Z]: $floral_ready"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_WAXROADS_READY' <<<"$floral_ready" \
        || fail "the floral_meadow chunk did not generate: $floral_ready"
fi
read -r WAXROADS_BX WAXROADS_BY WAXROADS_BZ <<<"$WAXROADS_BRICKS_CELL"
read -r WAXROADS_FX WAXROADS_FY WAXROADS_FZ <<<"$WAXROADS_FLOWER_CELL"
read -r WAXROADS_DX WAXROADS_DY WAXROADS_DZ <<<"$WAXROADS_DIFF_CELL"
read -r WAXROADS_MX WAXROADS_MY WAXROADS_MZ <<<"$WAXROADS_MIDDLE_CELL"
waxroads_bricks=$(ctl command "execute in $DIMENSION if block $WAXROADS_BX $WAXROADS_BY $WAXROADS_BZ the_bumblezone:carvable_wax[carving=bricks] run say BZ_WAXROADS_BRICKS" 2>&1 | tr -d '\n')
echo "wax roads bricks [$WAXROADS_BRICKS_CELL]: $waxroads_bricks"
waxroads_flower=$(ctl command "execute in $DIMENSION if block $WAXROADS_FX $WAXROADS_FY $WAXROADS_FZ the_bumblezone:carvable_wax[carving=flower] run say BZ_WAXROADS_FLOWER" 2>&1 | tr -d '\n')
echo "wax roads flower [$WAXROADS_FLOWER_CELL]: $waxroads_flower"
waxroads_air=$(ctl command "execute in $DIMENSION if block $WAXROADS_BX $WAXROADS_BY $WAXROADS_BZ minecraft:air run say BZ_WAXROADS_AIR" 2>&1 | tr -d '\n')
echo "wax roads bricks cell air probe [$WAXROADS_BRICKS_CELL]: $waxroads_air"
waxroads_diff_grass=$(ctl command "execute in $DIMENSION if block $WAXROADS_DX $WAXROADS_DY $WAXROADS_DZ minecraft:grass_block run say BZ_WAXROADS_DIFF_GRASS" 2>&1 | tr -d '\n')
echo "wax roads differential grass [$WAXROADS_DIFF_CELL]: $waxroads_diff_grass"
waxroads_diff_wax=$(ctl command "execute in $DIMENSION if block $WAXROADS_DX $WAXROADS_DY $WAXROADS_DZ the_bumblezone:carvable_wax run say BZ_WAXROADS_DIFF_WAX" 2>&1 | tr -d '\n')
echo "wax roads differential wax probe [$WAXROADS_DIFF_CELL]: $waxroads_diff_wax"
waxroads_middle=$(ctl command "execute in $DIMENSION if block $WAXROADS_MX $WAXROADS_MY $WAXROADS_MZ the_bumblezone:carvable_wax run say BZ_WAXROADS_MIDDLE" 2>&1 | tr -d '\n')
echo "wax roads middle [$WAXROADS_MIDDLE_CELL]: $waxroads_middle"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_WAXROADS_BRICKS' <<<"$waxroads_bricks" \
        || fail "carvable_wax_roads wrote no carving=bricks at [$WAXROADS_BRICKS_CELL]: $waxroads_bricks"
    grep -q '] BZ_WAXROADS_FLOWER' <<<"$waxroads_flower" \
        || fail "carvable_wax_roads wrote no carving=flower at [$WAXROADS_FLOWER_CELL]: $waxroads_flower"
    if grep -q '] BZ_WAXROADS_DIFF_WAX' <<<"$waxroads_diff_wax"; then
        fail "carvable_wax_roads touched the differential cell [$WAXROADS_DIFF_CELL] whose y=70 biome is not floral_meadow: $waxroads_diff_wax"
    fi
    grep -q '] BZ_WAXROADS_DIFF_GRASS' <<<"$waxroads_diff_grass" \
        || fail "the differential cell [$WAXROADS_DIFF_CELL] is not the untouched grass_block: $waxroads_diff_grass"
    if grep -q '] BZ_WAXROADS_MIDDLE' <<<"$waxroads_middle"; then
        fail "carvable_wax_roads wrote at the interior cell [$WAXROADS_MIDDLE_CELL]: $waxroads_middle"
    fi
fi
probe_biome "/the_bumblezone features the_bumblezone:floral_meadow" "carried the_bumblezone:carvable_wax_roads (step 0)"
echo "probe /the_bumblezone features the_bumblezone:floral_meadow"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WAXROADS_FLORAL_READOUT" <<<"$PROBE_LINES" \
        || fail "the floral_meadow feature readout did not name the carried carvable_wax_roads in step 0: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/waxroads-baseline.png" || fail "ctl screenshot failed (waxroads baseline)"
ctl command "execute in $DIMENSION run say BZ_WAX_ROADS chunk $((FLORAL_X / 16)),$((FLORAL_Z / 16)) bricks $(grep -q '] BZ_WAXROADS_BRICKS' <<<"$waxroads_bricks" && echo yes || echo no) flower $(grep -q '] BZ_WAXROADS_FLOWER' <<<"$waxroads_flower" && echo yes || echo no) diff-grass $(grep -q '] BZ_WAXROADS_DIFF_GRASS' <<<"$waxroads_diff_grass" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/waxroads-chat.png" || fail "ctl screenshot failed (waxroads frame)"
[ -s "$SHOT_DIR/waxroads-chat.png" ] || fail "the waxroads frame was not written"
cmp -s "$SHOT_DIR/waxroads-baseline.png" "$SHOT_DIR/waxroads-chat.png" \
    && fail "the waxroads frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/waxroads-chat.png $(sha256sum "$SHOT_DIR/waxroads-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/waxroads-chat.png") B"

say "the carried web_bridge feature runs during floral_meadow decoration"
# The jar's web_bridge_lower and web_bridge_upper placed features sit in step 5
# of crystal_canyon, hive_pillar, hive_wall and sugar_water_floor with the
# weighted_list count / fixed_offset [8,0,8] / trapezoid height_range /
# matching_blocks air chain. In the force-loaded floral_meadow chunk (-15,0) at
# [-240,0,0] (the wax-roads chunk; its 3x3 chunk columns include the four
# web_bridge biomes, so the decoration runs both placed features) the lower
# count draw is 0 and the upper count draw is 1 at y 151, origin (-232,151,8).
# The bridge spans the air between the solid walls at x -241 and x -224: start
# (-241,151,8), end (-224,147,8), absDx 17, dy -4, base 4, writing 94
# honey_web[eastwest=true] cells (93 in chunk) and 9 sticky_honey_residue cells.
# The pinned cells (-240,151,8), (-232,150,8) and (-225,148,8) read honey_web
# eastwest=true; the origin (-232,151,8) and (-232,147,8) stay air.
# tools/web_bridge_oracle.py re-derives every cell and --check-e2e pinned the
# cells below before launch. No /place feature ran before this leg.
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WEB_BRIDGE_BIOME" <<<"$FLORAL_BIOME_REPLY" \
        || fail "the web_bridge chunk's y=70 biome is not floral_meadow: $FLORAL_BIOME_REPLY"
fi
read -r WEB_BRIDGE_BX WEB_BRIDGE_BY WEB_BRIDGE_BZ <<<"$WEB_BRIDGE_CELL"
read -r WEB_BRIDGE_MX WEB_BRIDGE_MY WEB_BRIDGE_MZ <<<"$WEB_BRIDGE_MID_CELL"
read -r WEB_BRIDGE_EX WEB_BRIDGE_EY WEB_BRIDGE_EZ <<<"$WEB_BRIDGE_END_CELL"
read -r WEB_BRIDGE_OX WEB_BRIDGE_OY WEB_BRIDGE_OZ <<<"$WEB_BRIDGE_ORIGIN_CELL"
read -r WEB_BRIDGE_DX WEB_BRIDGE_DY WEB_BRIDGE_DZ <<<"$WEB_BRIDGE_DIFF_CELL"
web_bridge_cell=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_BX $WEB_BRIDGE_BY $WEB_BRIDGE_BZ the_bumblezone:honey_web[eastwest=true] run say BZ_WEB_BRIDGE" 2>&1 | tr -d '\n')
echo "web bridge cell [$WEB_BRIDGE_CELL]: $web_bridge_cell"
web_bridge_axis_neg=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_BX $WEB_BRIDGE_BY $WEB_BRIDGE_BZ the_bumblezone:honey_web[northsouth=true] run say BZ_WEB_BRIDGE_AXIS_NEG" 2>&1 | tr -d '\n')
echo "web bridge axis negative probe [$WEB_BRIDGE_CELL]: $web_bridge_axis_neg"
web_bridge_mid=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_MX $WEB_BRIDGE_MY $WEB_BRIDGE_MZ the_bumblezone:honey_web[eastwest=true] run say BZ_WEB_BRIDGE_MID" 2>&1 | tr -d '\n')
echo "web bridge mid cell [$WEB_BRIDGE_MID_CELL]: $web_bridge_mid"
web_bridge_end=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_EX $WEB_BRIDGE_EY $WEB_BRIDGE_EZ the_bumblezone:honey_web[eastwest=true] run say BZ_WEB_BRIDGE_END" 2>&1 | tr -d '\n')
echo "web bridge end cell [$WEB_BRIDGE_END_CELL]: $web_bridge_end"
web_bridge_origin_air=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_OX $WEB_BRIDGE_OY $WEB_BRIDGE_OZ minecraft:air run say BZ_WEB_BRIDGE_ORIGIN_AIR" 2>&1 | tr -d '\n')
echo "web bridge origin air cell [$WEB_BRIDGE_ORIGIN_CELL]: $web_bridge_origin_air"
web_bridge_origin_web=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_OX $WEB_BRIDGE_OY $WEB_BRIDGE_OZ the_bumblezone:honey_web run say BZ_WEB_BRIDGE_ORIGIN_WEB" 2>&1 | tr -d '\n')
echo "web bridge origin web probe [$WEB_BRIDGE_ORIGIN_CELL]: $web_bridge_origin_web"
web_bridge_diff=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_DX $WEB_BRIDGE_DY $WEB_BRIDGE_DZ the_bumblezone:honey_web run say BZ_WEB_BRIDGE_DIFF" 2>&1 | tr -d '\n')
echo "web bridge differential cell [$WEB_BRIDGE_DIFF_CELL]: $web_bridge_diff"
web_bridge_diff_air=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_DX $WEB_BRIDGE_DY $WEB_BRIDGE_DZ minecraft:air run say BZ_WEB_BRIDGE_DIFF_AIR" 2>&1 | tr -d '\n')
echo "web bridge differential air cell [$WEB_BRIDGE_DIFF_CELL]: $web_bridge_diff_air"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_WEB_BRIDGE' <<<"$web_bridge_cell" \
        || fail "web_bridge wrote no honey_web[eastwest=true] at [$WEB_BRIDGE_CELL]: $web_bridge_cell"
    if grep -q '] BZ_WEB_BRIDGE_AXIS_NEG' <<<"$web_bridge_axis_neg"; then
        fail "the web bridge cell matched northsouth=true: $web_bridge_axis_neg"
    fi
    grep -q '] BZ_WEB_BRIDGE_MID' <<<"$web_bridge_mid" \
        || fail "web_bridge wrote no honey_web[eastwest=true] at the span middle [$WEB_BRIDGE_MID_CELL]: $web_bridge_mid"
    grep -q '] BZ_WEB_BRIDGE_END' <<<"$web_bridge_end" \
        || fail "web_bridge wrote no honey_web[eastwest=true] at the span end [$WEB_BRIDGE_END_CELL]: $web_bridge_end"
    grep -q '] BZ_WEB_BRIDGE_ORIGIN_AIR' <<<"$web_bridge_origin_air" \
        || fail "the web bridge origin [$WEB_BRIDGE_ORIGIN_CELL] is not air: $web_bridge_origin_air"
    if grep -q '] BZ_WEB_BRIDGE_ORIGIN_WEB' <<<"$web_bridge_origin_web"; then
        fail "the web bridge origin [$WEB_BRIDGE_ORIGIN_CELL] was written as honey_web: $web_bridge_origin_web"
    fi
    if grep -q '] BZ_WEB_BRIDGE_DIFF' <<<"$web_bridge_diff"; then
        fail "the differential cell [$WEB_BRIDGE_DIFF_CELL] was written as honey_web: $web_bridge_diff"
    fi
    grep -q '] BZ_WEB_BRIDGE_DIFF_AIR' <<<"$web_bridge_diff_air" \
        || fail "the differential cell [$WEB_BRIDGE_DIFF_CELL] is not air: $web_bridge_diff_air"
fi
probe_biome "/the_bumblezone features the_bumblezone:crystal_canyon" "crystal_canyon features:"
echo "probe /the_bumblezone features the_bumblezone:crystal_canyon"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WEB_BRIDGE_CRYSTAL_READOUT" <<<"$PROBE_LINES" \
        || fail "the crystal_canyon feature readout did not name web_bridge_lower/upper in step 5: $PROBE_LINES"
fi
probe_biome "/the_bumblezone features the_bumblezone:hive_pillar" "the_bumblezone:hive_pillar features:"
echo "probe /the_bumblezone features the_bumblezone:hive_pillar (web bridge)"
echo "reply: $PROBE_LINES"
WEB_BRIDGE_HIVE_PILLAR_REPLY=$PROBE_LINES
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WEB_BRIDGE_HIVE_PILLAR_READOUT" <<<"$PROBE_LINES" \
        || fail "the hive_pillar feature readout did not name web_bridge_lower/upper in step 5: $PROBE_LINES"
fi
probe_biome "/the_bumblezone features the_bumblezone:hive_wall" "hive_wall features:"
echo "probe /the_bumblezone features the_bumblezone:hive_wall"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WEB_BRIDGE_HIVE_WALL_READOUT" <<<"$PROBE_LINES" \
        || fail "the hive_wall feature readout did not name web_bridge_lower/upper in step 5: $PROBE_LINES"
fi
probe_biome "/the_bumblezone features the_bumblezone:sugar_water_floor" "sugar_water_floor features:"
echo "probe /the_bumblezone features the_bumblezone:sugar_water_floor"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WEB_BRIDGE_SUGAR_READOUT" <<<"$PROBE_LINES" \
        || fail "the sugar_water_floor feature readout did not name web_bridge_lower/upper in step 5: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/web-bridge-baseline.png" || fail "ctl screenshot failed (web bridge baseline)"
ctl command "execute in $DIMENSION run say BZ_WEB_BRIDGE_SUMMARY chunk $((WEB_BRIDGE_X / 16)),$((WEB_BRIDGE_Z / 16)) cell $(grep -q '] BZ_WEB_BRIDGE' <<<"$web_bridge_cell" && echo yes || echo no) mid $(grep -q '] BZ_WEB_BRIDGE_MID' <<<"$web_bridge_mid" && echo yes || echo no) end $(grep -q '] BZ_WEB_BRIDGE_END' <<<"$web_bridge_end" && echo yes || echo no) axis-neg-empty $([ -z "$(grep -o '] BZ_WEB_BRIDGE_AXIS_NEG' <<<"$web_bridge_axis_neg")" ] && echo yes || echo no) origin-air $(grep -q '] BZ_WEB_BRIDGE_ORIGIN_AIR' <<<"$web_bridge_origin_air" && echo yes || echo no) diff-air $(grep -q '] BZ_WEB_BRIDGE_DIFF_AIR' <<<"$web_bridge_diff_air" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/web-bridge-chat.png" || fail "ctl screenshot failed (web bridge frame)"
[ -s "$SHOT_DIR/web-bridge-chat.png" ] || fail "the web bridge frame was not written"
cmp -s "$SHOT_DIR/web-bridge-baseline.png" "$SHOT_DIR/web-bridge-chat.png" \
    && fail "the web bridge frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/web-bridge-chat.png $(sha256sum "$SHOT_DIR/web-bridge-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/web-bridge-chat.png") B"

say "the carried glistering_honey_crystal_ceiling_bands feature runs during bumbling_beepartments decoration"
# The jar's glistering_honey_crystal_ceiling_bands placed feature sits in
# bumbling_beepartments step 0 with an empty placement list, so during
# decoration the feature origin is the chunk origin. In the force-loaded
# bumbling_beepartments chunk (-16,-15) at [-256,0,-240] it checks the zoomed
# biome at y 100, scans each column y 100..220 for a filled porous honeycomb
# block directly above air (the ceiling bottom), draws OpenSimplex2 at
# (x * 0.015, 0, z * 0.015), skips z columns in its zSkipping band and writes
# glistering_honey_crystal[facing=down] upward from the ceiling bottom for at
# most seven filled porous blocks. tools/glister_oracle.py re-derives the
# placement and --check-e2e pinned the cells below before launch. No
# /place feature ran. The differential cell is a plain honeycomb ceiling block
# whose column is bumbling_beepartments at y 100 and whose noise is in the
# same fill band, so only the jar's filled-porous material test keeps it clean.
# Since 0.1.28 the cell below the band (-256,124,-228) is written by the step-5
# web_ceiling strip (step-5 index 3), so the leg asserts the glister band stops
# at y 125 (no glistering_honey_crystal at y 124) instead of air.
GLISTER_BIOME_REPLY=$(dimension_biome_at "$GLISTER_CENTER_X" "$GLISTER_CENTER_Z")
echo "glister search reply [$GLISTER_CENTER_X,0,$GLISTER_CENTER_Z]: $GLISTER_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$GLISTER_BIOME" <<<"$GLISTER_BIOME_REPLY" \
        || fail "the bumbling_beepartments chunk's y=0 readout is not bumbling_beepartments: $GLISTER_BIOME_REPLY"
fi
ctl command "execute in $DIMENSION run forceload add $GLISTER_X $GLISTER_Z" >/dev/null
glister_ready=""
for i in $(seq 1 40); do
    glister_ready=$(ctl command "execute in $DIMENSION unless block $GLISTER_X 0 $GLISTER_Z minecraft:air run say BZ_GLISTER_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_GLISTER_READY <<<"$glister_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$GLISTER_X,0,$GLISTER_Z]: $glister_ready"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_GLISTER_READY' <<<"$glister_ready" \
        || fail "the bumbling_beepartments chunk did not generate: $glister_ready"
fi
read -r GLISTER_BX GLISTER_BY GLISTER_BZ <<<"$GLISTER_CELL"
read -r GLISTER_TX GLISTER_TY GLISTER_TZ <<<"$GLISTER_TOP_CELL"
read -r GLISTER_AX GLISTER_AY GLISTER_AZ <<<"$GLISTER_ABOVE_CELL"
read -r GLISTER_LX GLISTER_LY GLISTER_LZ <<<"$GLISTER_BELOW_CELL"
read -r GLISTER_DX GLISTER_DY GLISTER_DZ <<<"$GLISTER_DIFF_CELL"
glister_cell=$(ctl command "execute in $DIMENSION if block $GLISTER_BX $GLISTER_BY $GLISTER_BZ the_bumblezone:glistering_honey_crystal run say BZ_GLISTER_CEILING" 2>&1 | tr -d '\n')
echo "glister ceiling cell [$GLISTER_CELL]: $glister_cell"
glister_facing=$(ctl command "execute in $DIMENSION if block $GLISTER_BX $GLISTER_BY $GLISTER_BZ the_bumblezone:glistering_honey_crystal[facing=down] run say BZ_GLISTER_FACING" 2>&1 | tr -d '\n')
echo "glister ceiling cell facing=down [$GLISTER_CELL]: $glister_facing"
glister_top=$(ctl command "execute in $DIMENSION if block $GLISTER_TX $GLISTER_TY $GLISTER_TZ the_bumblezone:glistering_honey_crystal[facing=down] run say BZ_GLISTER_TOP" 2>&1 | tr -d '\n')
echo "glister band top [$GLISTER_TOP_CELL]: $glister_top"
glister_below_crystal=$(ctl command "execute in $DIMENSION if block $GLISTER_LX $GLISTER_LY $GLISTER_LZ the_bumblezone:glistering_honey_crystal run say BZ_GLISTER_BELOW_X" 2>&1 | tr -d '\n')
echo "glister cell below band crystal probe [$GLISTER_BELOW_CELL]: $glister_below_crystal"
glister_above_honey=$(ctl command "execute in $DIMENSION if block $GLISTER_AX $GLISTER_AY $GLISTER_AZ minecraft:honeycomb_block run say BZ_GLISTER_ABOVE" 2>&1 | tr -d '\n')
echo "glister cell above band honeycomb [$GLISTER_ABOVE_CELL]: $glister_above_honey"
glister_above_crystal=$(ctl command "execute in $DIMENSION if block $GLISTER_AX $GLISTER_AY $GLISTER_AZ the_bumblezone:glistering_honey_crystal run say BZ_GLISTER_ABOVE_X" 2>&1 | tr -d '\n')
echo "glister cell above band crystal probe [$GLISTER_ABOVE_CELL]: $glister_above_crystal"
glister_diff_honey=$(ctl command "execute in $DIMENSION if block $GLISTER_DX $GLISTER_DY $GLISTER_DZ minecraft:honeycomb_block run say BZ_GLISTER_DIFF_HONEY" 2>&1 | tr -d '\n')
echo "glister differential honeycomb cell [$GLISTER_DIFF_CELL]: $glister_diff_honey"
glister_diff_crystal=$(ctl command "execute in $DIMENSION if block $GLISTER_DX $GLISTER_DY $GLISTER_DZ the_bumblezone:glistering_honey_crystal run say BZ_GLISTER_DIFF_X" 2>&1 | tr -d '\n')
echo "glister differential crystal probe [$GLISTER_DIFF_CELL]: $glister_diff_crystal"
glister_cell_air=$(ctl command "execute in $DIMENSION if block $GLISTER_BX $GLISTER_BY $GLISTER_BZ minecraft:air run say BZ_GLISTER_CELL_AIR" 2>&1 | tr -d '\n')
echo "glister ceiling cell air probe [$GLISTER_CELL]: $glister_cell_air"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_GLISTER_CEILING' <<<"$glister_cell" \
        || fail "glistering_honey_crystal_ceiling_bands wrote no glistering_honey_crystal at [$GLISTER_CELL]: $glister_cell"
    grep -q '] BZ_GLISTER_FACING' <<<"$glister_facing" \
        || fail "the glistering_honey_crystal at [$GLISTER_CELL] is not facing=down: $glister_facing"
    grep -q '] BZ_GLISTER_TOP' <<<"$glister_top" \
        || fail "the band top [$GLISTER_TOP_CELL] is not glistering_honey_crystal[facing=down]: $glister_top"
    if grep -q '] BZ_GLISTER_BELOW_X' <<<"$glister_below_crystal"; then
        fail "glistering_honey_crystal_ceiling_bands wrote below its band at [$GLISTER_BELOW_CELL]: $glister_below_crystal"
    fi
    grep -q '] BZ_GLISTER_ABOVE' <<<"$glister_above_honey" \
        || fail "the fillUpward stop [$GLISTER_ABOVE_CELL] is not minecraft:honeycomb_block: $glister_above_honey"
    if grep -q '] BZ_GLISTER_ABOVE_X' <<<"$glister_above_crystal"; then
        fail "glistering_honey_crystal_ceiling_bands wrote past its 7-block band at [$GLISTER_ABOVE_CELL]: $glister_above_crystal"
    fi
    grep -q '] BZ_GLISTER_DIFF_HONEY' <<<"$glister_diff_honey" \
        || fail "the differential ceiling cell [$GLISTER_DIFF_CELL] is not minecraft:honeycomb_block: $glister_diff_honey"
    if grep -q '] BZ_GLISTER_DIFF_X' <<<"$glister_diff_crystal"; then
        fail "glistering_honey_crystal_ceiling_bands wrote on plain honeycomb at [$GLISTER_DIFF_CELL]: $glister_diff_crystal"
    fi
fi
probe_biome "/the_bumblezone features the_bumblezone:bumbling_beepartments" "carried the_bumblezone:glistering_honey_crystal_ceiling_bands (step 0)"
echo "probe /the_bumblezone features the_bumblezone:bumbling_beepartments"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$GLISTER_BUMBLING_READOUT" <<<"$PROBE_LINES" \
        || fail "the bumbling_beepartments feature readout did not name the carried glistering_honey_crystal_ceiling_bands in step 0: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/glister-baseline.png" || fail "ctl screenshot failed (glister baseline)"
ctl command "execute in $DIMENSION run say BZ_GLISTER_BANDS chunk $((GLISTER_X / 16)),$((GLISTER_Z / 16)) ceiling $GLISTER_BY glister $(grep -q '] BZ_GLISTER_CEILING' <<<"$glister_cell" && echo yes || echo no) top $(grep -q '] BZ_GLISTER_TOP' <<<"$glister_top" && echo yes || echo no) diff-honey $(grep -q '] BZ_GLISTER_DIFF_HONEY' <<<"$glister_diff_honey" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/glister-chat.png" || fail "ctl screenshot failed (glister frame)"
[ -s "$SHOT_DIR/glister-chat.png" ] || fail "the glister frame was not written"
cmp -s "$SHOT_DIR/glister-baseline.png" "$SHOT_DIR/glister-chat.png" \
    && fail "the glister frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/glister-chat.png $(sha256sum "$SHOT_DIR/glister-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/glister-chat.png") B"

say "the carried web_ceiling feature runs during bumbling_beepartments decoration"
# The jar's web_ceiling_middle placed feature sits in bumbling_beepartments
# step 5 (after web_wall, web_bridge_lower and web_bridge_upper: step-5 index
# 3) with the vanilla chain count 90 / in_square / height_range (absolute
# 100..136) / environment_scan (up, max_steps 32, allowed minecraft:air, target
# glistering_honey_crystal or filled_porous_honeycomb_block one above). In the
# same force-loaded bumbling_beepartments chunk (-16,-15) at [-256,0,-240] copy
# 70 emits the air cell (-256,124,-228) under the glistering crystal and
# writes one 5-cell Z strip: redstone_honey_web[eastwest=true,power=0] at
# (-256,124..122,-228) and honey_web[eastwest=true] at (-256,121..120,-228);
# the air differential cell (-256,100,-231) stays air.
# tools/web_ceiling_oracle.py re-derives every cell and --check-e2e pinned the
# cells below before launch. No /place feature ran before this leg.
WEB_CEILING_BIOME_REPLY=$(dimension_biome_at "$WEB_CEILING_CENTER_X" "$WEB_CEILING_CENTER_Z")
echo "web ceiling search reply [$WEB_CEILING_CENTER_X,0,$WEB_CEILING_CENTER_Z]: $WEB_CEILING_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WEB_CEILING_BIOME" <<<"$WEB_CEILING_BIOME_REPLY" \
        || fail "the web_ceiling chunk's y=0 readout is not bumbling_beepartments: $WEB_CEILING_BIOME_REPLY"
fi
read -r WEB_CEILING_RX WEB_CEILING_RY WEB_CEILING_RZ <<<"$WEB_CEILING_REDSTONE_CELL"
read -r WEB_CEILING_HX WEB_CEILING_HY WEB_CEILING_HZ <<<"$WEB_CEILING_HONEY_CELL"
read -r WEB_CEILING_DX WEB_CEILING_DY WEB_CEILING_DZ <<<"$WEB_CEILING_DIFF_CELL"
web_ceiling_cell=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_RX $WEB_CEILING_RY $WEB_CEILING_RZ the_bumblezone:redstone_honey_web[eastwest=true] run say BZ_WEB_CEILING" 2>&1 | tr -d '\n')
echo "web ceiling redstone cell [$WEB_CEILING_REDSTONE_CELL]: $web_ceiling_cell"
web_ceiling_power=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_RX $WEB_CEILING_RY $WEB_CEILING_RZ the_bumblezone:redstone_honey_web[eastwest=true,power=0,northsouth=false,updown=false] run say BZ_WEB_CEILING_POWER" 2>&1 | tr -d '\n')
echo "web ceiling power cell [$WEB_CEILING_REDSTONE_CELL]: $web_ceiling_power"
web_ceiling_axis_neg=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_RX $WEB_CEILING_RY $WEB_CEILING_RZ the_bumblezone:redstone_honey_web[northsouth=true] run say BZ_WEB_CEILING_AXIS_NEG" 2>&1 | tr -d '\n')
echo "web ceiling axis negative probe [$WEB_CEILING_REDSTONE_CELL]: $web_ceiling_axis_neg"
web_ceiling_mid=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_RX $((WEB_CEILING_RY - 2)) $WEB_CEILING_RZ the_bumblezone:redstone_honey_web[eastwest=true] run say BZ_WEB_CEILING_MID" 2>&1 | tr -d '\n')
echo "web ceiling mid redstone cell [$WEB_CEILING_RX $((WEB_CEILING_RY - 2)) $WEB_CEILING_RZ]: $web_ceiling_mid"
web_ceiling_honey=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_HX $WEB_CEILING_HY $WEB_CEILING_HZ the_bumblezone:honey_web[eastwest=true] run say BZ_WEB_CEILING_HONEY" 2>&1 | tr -d '\n')
echo "web ceiling honey cell [$WEB_CEILING_HONEY_CELL]: $web_ceiling_honey"
web_ceiling_honey_redstone=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_HX $WEB_CEILING_HY $WEB_CEILING_HZ the_bumblezone:redstone_honey_web run say BZ_WEB_CEILING_HONEY_REDSTONE" 2>&1 | tr -d '\n')
echo "web ceiling honey redstone negative probe [$WEB_CEILING_HONEY_CELL]: $web_ceiling_honey_redstone"
web_ceiling_diff=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_DX $WEB_CEILING_DY $WEB_CEILING_DZ the_bumblezone:redstone_honey_web run say BZ_WEB_CEILING_DIFF" 2>&1 | tr -d '\n')
echo "web ceiling differential cell [$WEB_CEILING_DIFF_CELL]: $web_ceiling_diff"
web_ceiling_diff_air=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_DX $WEB_CEILING_DY $WEB_CEILING_DZ minecraft:air run say BZ_WEB_CEILING_DIFF_AIR" 2>&1 | tr -d '\n')
echo "web ceiling differential air cell [$WEB_CEILING_DIFF_CELL]: $web_ceiling_diff_air"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_WEB_CEILING' <<<"$web_ceiling_cell" \
        || fail "web_ceiling wrote no redstone_honey_web[eastwest=true] at [$WEB_CEILING_REDSTONE_CELL]: $web_ceiling_cell"
    grep -q '] BZ_WEB_CEILING_POWER' <<<"$web_ceiling_power" \
        || fail "the redstone web cell did not carry eastwest=true,power=0,northsouth=false,updown=false: $web_ceiling_power"
    if grep -q '] BZ_WEB_CEILING_AXIS_NEG' <<<"$web_ceiling_axis_neg"; then
        fail "the redstone web cell matched northsouth=true: $web_ceiling_axis_neg"
    fi
    grep -q '] BZ_WEB_CEILING_MID' <<<"$web_ceiling_mid" \
        || fail "web_ceiling wrote no redstone_honey_web[eastwest=true] at the strip middle [$WEB_CEILING_RX $((WEB_CEILING_RY - 2)) $WEB_CEILING_RZ]: $web_ceiling_mid"
    grep -q '] BZ_WEB_CEILING_HONEY' <<<"$web_ceiling_honey" \
        || fail "web_ceiling wrote no honey_web[eastwest=true] at [$WEB_CEILING_HONEY_CELL]: $web_ceiling_honey"
    if grep -q '] BZ_WEB_CEILING_HONEY_REDSTONE' <<<"$web_ceiling_honey_redstone"; then
        fail "the honey web tail cell was redstone_honey_web: $web_ceiling_honey_redstone"
    fi
    if grep -q '] BZ_WEB_CEILING_DIFF' <<<"$web_ceiling_diff"; then
        fail "the differential cell [$WEB_CEILING_DIFF_CELL] was written as redstone_honey_web: $web_ceiling_diff"
    fi
    grep -q '] BZ_WEB_CEILING_DIFF_AIR' <<<"$web_ceiling_diff_air" \
        || fail "the differential cell [$WEB_CEILING_DIFF_CELL] is not air: $web_ceiling_diff_air"
fi
probe_biome "/the_bumblezone features the_bumblezone:bumbling_beepartments" "carried the_bumblezone:web_ceiling_middle (step 5)"
echo "probe /the_bumblezone features the_bumblezone:bumbling_beepartments (web ceiling)"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$GLISTER_BUMBLING_READOUT" <<<"$PROBE_LINES" \
        || fail "the bumbling_beepartments feature readout did not name the carried web_ceiling_middle in step 5: $PROBE_LINES"
    grep -Fq "carried the_bumblezone:web_ceiling_middle (step 5)" <<<"$PROBE_LINES" \
        || fail "the bumbling_beepartments feature readout lacks the web_ceiling_middle step-5 line: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/web-ceiling-baseline.png" || fail "ctl screenshot failed (web ceiling baseline)"
ctl command "execute in $DIMENSION run say BZ_WEB_CEILING_SUMMARY chunk $((WEB_CEILING_X / 16)),$((WEB_CEILING_Z / 16)) redstone $(grep -q '] BZ_WEB_CEILING' <<<"$web_ceiling_cell" && echo yes || echo no) power $(grep -q '] BZ_WEB_CEILING_POWER' <<<"$web_ceiling_power" && echo yes || echo no) mid $(grep -q '] BZ_WEB_CEILING_MID' <<<"$web_ceiling_mid" && echo yes || echo no) honey $(grep -q '] BZ_WEB_CEILING_HONEY' <<<"$web_ceiling_honey" && echo yes || echo no) diff-air $(grep -q '] BZ_WEB_CEILING_DIFF_AIR' <<<"$web_ceiling_diff_air" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/web-ceiling-chat.png" || fail "ctl screenshot failed (web ceiling frame)"
[ -s "$SHOT_DIR/web-ceiling-chat.png" ] || fail "the web ceiling frame was not written"
cmp -s "$SHOT_DIR/web-ceiling-baseline.png" "$SHOT_DIR/web-ceiling-chat.png" \
    && fail "the web ceiling frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/web-ceiling-chat.png $(sha256sum "$SHOT_DIR/web-ceiling-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/web-ceiling-chat.png") B"

say "the carried wax_and_stone_surface_bands feature runs during howling_constructs decoration"
# The jar's wax_and_stone_surface_bands placed feature sits in howling_constructs
# step 0 with an empty placement list, so during decoration the feature origin
# is the chunk origin. In the force-loaded howling_constructs chunk (-64,-20)
# at [-1024,0,-320] it checks the chunk section's stored noise biome at y 60
# (quart [x>>2,15,z>>2]), scans each column y 60..20 for the floor surface,
# draws OpenSimplex2F noise3_Classic at (x * 0.01, z * 0.01) and
# (x * -0.011, z * -0.011), and fills the surface down for nextInt(3)+4 blocks
# with carvable_wax[carving=grate|bricks] or sugar_infused_stone|cobblestone.
# tools/wax_stone_oracle.py re-derives every cell and --check-e2e pinned the
# cells below before launch. No /place feature ran.
WAXSTONE_BIOME_REPLY=$(dimension_biome_at "$WAXSTONE_CENTER_X" "$WAXSTONE_CENTER_Z")
echo "waxstone search reply [$WAXSTONE_CENTER_X,0,$WAXSTONE_CENTER_Z]: $WAXSTONE_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WAXSTONE_BIOME" <<<"$WAXSTONE_BIOME_REPLY" \
        || fail "the howling_constructs chunk's y=0 readout is not howling_constructs: $WAXSTONE_BIOME_REPLY"
fi
ctl command "execute in $DIMENSION run forceload add $WAXSTONE_X $WAXSTONE_Z" >/dev/null
waxstone_ready=""
for i in $(seq 1 40); do
    waxstone_ready=$(ctl command "execute in $DIMENSION unless block $WAXSTONE_X 0 $WAXSTONE_Z minecraft:air run say BZ_WAXSTONE_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_WAXSTONE_READY <<<"$waxstone_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$WAXSTONE_X,0,$WAXSTONE_Z]: $waxstone_ready"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_WAXSTONE_READY' <<<"$waxstone_ready" \
        || fail "the howling_constructs chunk did not generate: $waxstone_ready"
fi
read -r WAXSTONE_GX WAXSTONE_GY WAXSTONE_GZ <<<"$WAXSTONE_GRATE_CELL"
read -r WAXSTONE_GBX WAXSTONE_GBY WAXSTONE_GBZ <<<"$WAXSTONE_GRATE_BOTTOM_CELL"
read -r WAXSTONE_GSX WAXSTONE_GSY WAXSTONE_GSZ <<<"$WAXSTONE_GRATE_STOP_CELL"
read -r WAXSTONE_BX WAXSTONE_BY WAXSTONE_BZ <<<"$WAXSTONE_BRICKS_CELL"
read -r WAXSTONE_SX WAXSTONE_SY WAXSTONE_SZ <<<"$WAXSTONE_STONE_CELL"
read -r WAXSTONE_CX WAXSTONE_CY WAXSTONE_CZ <<<"$WAXSTONE_COBBLE_CELL"
read -r WAXSTONE_NX WAXSTONE_NY WAXSTONE_NZ <<<"$WAXSTONE_NONE_CELL"
read -r WAXSTONE_MX WAXSTONE_MY WAXSTONE_MZ <<<"$WAXSTONE_MIDDLE_CELL"
waxstone_grate=$(ctl command "execute in $DIMENSION if block $WAXSTONE_GX $WAXSTONE_GY $WAXSTONE_GZ the_bumblezone:carvable_wax[carving=grate] run say BZ_WAXSTONE_GRATE" 2>&1 | tr -d '\n')
echo "waxstone grate cell [$WAXSTONE_GRATE_CELL]: $waxstone_grate"
waxstone_bricks=$(ctl command "execute in $DIMENSION if block $WAXSTONE_BX $WAXSTONE_BY $WAXSTONE_BZ the_bumblezone:carvable_wax[carving=bricks] run say BZ_WAXSTONE_BRICKS" 2>&1 | tr -d '\n')
echo "waxstone bricks cell [$WAXSTONE_BRICKS_CELL]: $waxstone_bricks"
waxstone_stone=$(ctl command "execute in $DIMENSION if block $WAXSTONE_SX $WAXSTONE_SY $WAXSTONE_SZ the_bumblezone:sugar_infused_stone run say BZ_WAXSTONE_STONE" 2>&1 | tr -d '\n')
echo "waxstone sugar stone cell [$WAXSTONE_STONE_CELL]: $waxstone_stone"
waxstone_cobble=$(ctl command "execute in $DIMENSION if block $WAXSTONE_CX $WAXSTONE_CY $WAXSTONE_CZ the_bumblezone:sugar_infused_cobblestone run say BZ_WAXSTONE_COBBLE" 2>&1 | tr -d '\n')
echo "waxstone sugar cobble cell [$WAXSTONE_COBBLE_CELL]: $waxstone_cobble"
waxstone_bottom=$(ctl command "execute in $DIMENSION if block $WAXSTONE_GBX $WAXSTONE_GBY $WAXSTONE_GBZ the_bumblezone:carvable_wax[carving=grate] run say BZ_WAXSTONE_BOTTOM" 2>&1 | tr -d '\n')
echo "waxstone grate depth bottom [$WAXSTONE_GRATE_BOTTOM_CELL]: $waxstone_bottom"
waxstone_stop=$(ctl command "execute in $DIMENSION if block $WAXSTONE_GSX $WAXSTONE_GSY $WAXSTONE_GSZ the_bumblezone:carvable_wax run say BZ_WAXSTONE_STOP" 2>&1 | tr -d '\n')
echo "waxstone grate depth stop [$WAXSTONE_GRATE_STOP_CELL]: $waxstone_stop"
waxstone_none_orig=$(ctl command "execute in $DIMENSION if block $WAXSTONE_NX $WAXSTONE_NY $WAXSTONE_NZ the_bumblezone:filled_porous_honeycomb_block run say BZ_WAXSTONE_NONE_ORIG" 2>&1 | tr -d '\n')
echo "waxstone none-band cell [$WAXSTONE_NONE_CELL]: $waxstone_none_orig"
waxstone_none_wax=$(ctl command "execute in $DIMENSION if block $WAXSTONE_NX $WAXSTONE_NY $WAXSTONE_NZ the_bumblezone:carvable_wax run say BZ_WAXSTONE_NONE_WAX" 2>&1 | tr -d '\n')
echo "waxstone none-band wax probe [$WAXSTONE_NONE_CELL]: $waxstone_none_wax"
waxstone_none_stone=$(ctl command "execute in $DIMENSION if block $WAXSTONE_NX $WAXSTONE_NY $WAXSTONE_NZ the_bumblezone:sugar_infused_stone run say BZ_WAXSTONE_NONE_STONE" 2>&1 | tr -d '\n')
echo "waxstone none-band stone probe [$WAXSTONE_NONE_CELL]: $waxstone_none_stone"
waxstone_middle=$(ctl command "execute in $DIMENSION if block $WAXSTONE_MX $WAXSTONE_MY $WAXSTONE_MZ minecraft:air run say BZ_WAXSTONE_MIDDLE" 2>&1 | tr -d '\n')
echo "waxstone interior air cell [$WAXSTONE_MIDDLE_CELL]: $waxstone_middle"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_WAXSTONE_GRATE' <<<"$waxstone_grate" \
        || fail "wax_and_stone_surface_bands wrote no carvable_wax[carving=grate] at [$WAXSTONE_GRATE_CELL]: $waxstone_grate"
    grep -q '] BZ_WAXSTONE_BRICKS' <<<"$waxstone_bricks" \
        || fail "wax_and_stone_surface_bands wrote no carvable_wax[carving=bricks] at [$WAXSTONE_BRICKS_CELL]: $waxstone_bricks"
    grep -q '] BZ_WAXSTONE_STONE' <<<"$waxstone_stone" \
        || fail "wax_and_stone_surface_bands wrote no sugar_infused_stone at [$WAXSTONE_STONE_CELL]: $waxstone_stone"
    grep -q '] BZ_WAXSTONE_COBBLE' <<<"$waxstone_cobble" \
        || fail "wax_and_stone_surface_bands wrote no sugar_infused_cobblestone at [$WAXSTONE_COBBLE_CELL]: $waxstone_cobble"
    grep -q '] BZ_WAXSTONE_BOTTOM' <<<"$waxstone_bottom" \
        || fail "the grate fill did not reach its 5th block down at [$WAXSTONE_GRATE_BOTTOM_CELL]: $waxstone_bottom"
    if grep -q '] BZ_WAXSTONE_STOP' <<<"$waxstone_stop"; then
        fail "the grate fill went past its depth at [$WAXSTONE_GRATE_STOP_CELL]: $waxstone_stop"
    fi
    grep -q '] BZ_WAXSTONE_NONE_ORIG' <<<"$waxstone_none_orig" \
        || fail "the none-band surface cell [$WAXSTONE_NONE_CELL] is not the untouched filled_porous_honeycomb_block: $waxstone_none_orig"
    if grep -q '] BZ_WAXSTONE_NONE_WAX' <<<"$waxstone_none_wax"; then
        fail "wax_and_stone_surface_bands wrote carvable_wax on the none-band cell [$WAXSTONE_NONE_CELL]: $waxstone_none_wax"
    fi
    if grep -q '] BZ_WAXSTONE_NONE_STONE' <<<"$waxstone_none_stone"; then
        fail "wax_and_stone_surface_bands wrote sugar_infused_stone on the none-band cell [$WAXSTONE_NONE_CELL]: $waxstone_none_stone"
    fi
    grep -q '] BZ_WAXSTONE_MIDDLE' <<<"$waxstone_middle" \
        || fail "the interior air cell [$WAXSTONE_MIDDLE_CELL] is not air: $waxstone_middle"
fi
probe_biome "/the_bumblezone features the_bumblezone:howling_constructs" "carried the_bumblezone:wax_and_stone_surface_bands (step 0)"
echo "probe /the_bumblezone features the_bumblezone:howling_constructs"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WAXSTONE_HOWLING_READOUT" <<<"$PROBE_LINES" \
        || fail "the howling_constructs feature readout did not name the carried wax_and_stone_surface_bands in step 0: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/waxstone-baseline.png" || fail "ctl screenshot failed (waxstone baseline)"
ctl command "execute in $DIMENSION run say BZ_WAX_STONE chunk $((WAXSTONE_X / 16)),$((WAXSTONE_Z / 16)) grate $(grep -q '] BZ_WAXSTONE_GRATE' <<<"$waxstone_grate" && echo yes || echo no) bricks $(grep -q '] BZ_WAXSTONE_BRICKS' <<<"$waxstone_bricks" && echo yes || echo no) stone $(grep -q '] BZ_WAXSTONE_STONE' <<<"$waxstone_stone" && echo yes || echo no) cobble $(grep -q '] BZ_WAXSTONE_COBBLE' <<<"$waxstone_cobble" && echo yes || echo no) none-orig $(grep -q '] BZ_WAXSTONE_NONE_ORIG' <<<"$waxstone_none_orig" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/waxstone-chat.png" || fail "ctl screenshot failed (waxstone frame)"
[ -s "$SHOT_DIR/waxstone-chat.png" ] || fail "the waxstone frame was not written"
cmp -s "$SHOT_DIR/waxstone-baseline.png" "$SHOT_DIR/waxstone-chat.png" \
    && fail "the waxstone frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/waxstone-chat.png $(sha256sum "$SHOT_DIR/waxstone-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/waxstone-chat.png") B"

say "the carried layered_block_surface feature runs during pollinated_fields decoration"
# The jar's layered_block_surface placed feature sits in pollinated_fields
# step 4 (pollinated_surface_thin) with an empty placement list, so during
# decoration the feature origin is the chunk origin. In the force-loaded
# pollinated_fields chunk (-3,1) at [-48,0,16] it reads the chunk section's
# stored noise biome at y 255 (quart [x>>2,63,z>>2]), scans down to sea level
# (y 39) for the sturdy floor top, writes pile_of_pollen[layers=3..8] upward
# with the OpenSimplex2F layer height, and draws the rare
# pile_of_pollen_suspicious[dusted=0] state (0.1 chance) at the 9 layer-8
# columns. tools/layered_surface_oracle.py re-derives every cell and
# --check-e2e pinned the cells below before launch. No /place feature ran.
POLLEN_BIOME_REPLY=$(dimension_biome_at "$POLLEN_CENTER_X" "$POLLEN_CENTER_Z")
echo "pollen search reply [$POLLEN_CENTER_X,0,$POLLEN_CENTER_Z]: $POLLEN_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_BIOME" <<<"$POLLEN_BIOME_REPLY" \
        || fail "the pollinated_fields chunk's y=0 readout is not pollinated_fields: $POLLEN_BIOME_REPLY"
fi
POLLEN_TOP_BIOME_REPLY=$(dimension_biome_at_y -40 255 18)
echo "pollen top quart reply [-40,255,18]: $POLLEN_TOP_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_BIOME" <<<"$POLLEN_TOP_BIOME_REPLY" \
        || fail "the pollen column's y=255 stored biome is not pollinated_fields: $POLLEN_TOP_BIOME_REPLY"
fi
ctl command "execute in $DIMENSION run forceload add $POLLEN_X $POLLEN_Z" >/dev/null
pollen_ready=""
for i in $(seq 1 40); do
    pollen_ready=$(ctl command "execute in $DIMENSION unless block $POLLEN_X 0 $POLLEN_Z minecraft:air run say BZ_POLLEN_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_POLLEN_READY <<<"$pollen_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$POLLEN_X,0,$POLLEN_Z]: $pollen_ready"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_POLLEN_READY' <<<"$pollen_ready" \
        || fail "the pollinated_fields chunk did not generate: $pollen_ready"
fi
read -r POLLEN_RX POLLEN_RY POLLEN_RZ <<<"$POLLEN_RARE_CELL"
read -r POLLEN_8X POLLEN_8Y POLLEN_8Z <<<"$POLLEN_LAYER8_CELL"
read -r POLLEN_5X POLLEN_5Y POLLEN_5Z <<<"$POLLEN_LAYER5_CELL"
read -r POLLEN_3X POLLEN_3Y POLLEN_3Z <<<"$POLLEN_LAYER3_CELL"
read -r POLLEN_7X POLLEN_7Y POLLEN_7Z <<<"$POLLEN_LAYER7_CELL"
read -r POLLEN_DX POLLEN_DY POLLEN_DZ <<<"$POLLEN_DIFF_CELL"
pollen_surface=$(ctl command "execute in $DIMENSION if block $POLLEN_8X $POLLEN_8Y $POLLEN_8Z the_bumblezone:pile_of_pollen[layers=8] run say BZ_POLLEN_SURFACE" 2>&1 | tr -d '\n')
echo "pollen surface cell [$POLLEN_LAYER8_CELL]: $pollen_surface"
pollen_layer5=$(ctl command "execute in $DIMENSION if block $POLLEN_5X $POLLEN_5Y $POLLEN_5Z the_bumblezone:pile_of_pollen[layers=5] run say BZ_POLLEN_LAYER5" 2>&1 | tr -d '\n')
echo "pollen layer 5 cell [$POLLEN_LAYER5_CELL]: $pollen_layer5"
pollen_layer3=$(ctl command "execute in $DIMENSION if block $POLLEN_3X $POLLEN_3Y $POLLEN_3Z the_bumblezone:pile_of_pollen[layers=3] run say BZ_POLLEN_LAYER3" 2>&1 | tr -d '\n')
echo "pollen layer 3 cell [$POLLEN_LAYER3_CELL]: $pollen_layer3"
pollen_layer7=$(ctl command "execute in $DIMENSION if block $POLLEN_7X $POLLEN_7Y $POLLEN_7Z the_bumblezone:pile_of_pollen[layers=7] run say BZ_POLLEN_LAYER7" 2>&1 | tr -d '\n')
echo "pollen layer 7 cell [$POLLEN_LAYER7_CELL]: $pollen_layer7"
pollen_rare=$(ctl command "execute in $DIMENSION if block $POLLEN_RX $POLLEN_RY $POLLEN_RZ the_bumblezone:pile_of_pollen_suspicious[dusted=0] run say BZ_POLLEN_RARE" 2>&1 | tr -d '\n')
echo "pollen rare cell [$POLLEN_RARE_CELL]: $pollen_rare"
pollen_cell_air=$(ctl command "execute in $DIMENSION if block $POLLEN_8X $POLLEN_8Y $POLLEN_8Z minecraft:air run say BZ_POLLEN_CELL_AIR" 2>&1 | tr -d '\n')
echo "pollen surface cell air probe [$POLLEN_LAYER8_CELL]: $pollen_cell_air"
pollen_diff_air=$(ctl command "execute in $DIMENSION if block $POLLEN_DX $POLLEN_DY $POLLEN_DZ minecraft:air run say BZ_POLLEN_DIFF_AIR" 2>&1 | tr -d '\n')
echo "pollen differential air cell [$POLLEN_DIFF_CELL]: $pollen_diff_air"
pollen_diff_pile=$(ctl command "execute in $DIMENSION if block $POLLEN_DX $POLLEN_DY $POLLEN_DZ the_bumblezone:pile_of_pollen run say BZ_POLLEN_DIFF_PILE" 2>&1 | tr -d '\n')
echo "pollen differential pile probe [$POLLEN_DIFF_CELL]: $pollen_diff_pile"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_POLLEN_SURFACE' <<<"$pollen_surface" \
        || fail "layered_block_surface wrote no pile_of_pollen[layers=8] at [$POLLEN_LAYER8_CELL]: $pollen_surface"
    grep -q '] BZ_POLLEN_LAYER5' <<<"$pollen_layer5" \
        || fail "layered_block_surface wrote no pile_of_pollen[layers=5] at [$POLLEN_LAYER5_CELL]: $pollen_layer5"
    grep -q '] BZ_POLLEN_LAYER3' <<<"$pollen_layer3" \
        || fail "layered_block_surface wrote no pile_of_pollen[layers=3] at [$POLLEN_LAYER3_CELL]: $pollen_layer3"
    grep -q '] BZ_POLLEN_LAYER7' <<<"$pollen_layer7" \
        || fail "layered_block_surface wrote no pile_of_pollen[layers=7] at [$POLLEN_LAYER7_CELL]: $pollen_layer7"
    grep -q '] BZ_POLLEN_RARE' <<<"$pollen_rare" \
        || fail "layered_block_surface wrote no pile_of_pollen_suspicious[dusted=0] at [$POLLEN_RARE_CELL]: $pollen_rare"
    if grep -q '] BZ_POLLEN_CELL_AIR' <<<"$pollen_cell_air"; then
        fail "the pollen surface cell [$POLLEN_LAYER8_CELL] is air: $pollen_cell_air"
    fi
    grep -q '] BZ_POLLEN_DIFF_AIR' <<<"$pollen_diff_air" \
        || fail "the differential non-pollinated column [$POLLEN_DIFF_CELL] is not air: $pollen_diff_air"
    if grep -q '] BZ_POLLEN_DIFF_PILE' <<<"$pollen_diff_pile"; then
        fail "layered_block_surface wrote pile_of_pollen on the differential column [$POLLEN_DIFF_CELL]: $pollen_diff_pile"
    fi
fi
probe_biome "/the_bumblezone features the_bumblezone:pollinated_fields" "carried the_bumblezone:pollinated_surface_thin (step 4)"
echo "probe /the_bumblezone features the_bumblezone:pollinated_fields"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_FIELDS_READOUT" <<<"$PROBE_LINES" \
        || fail "the pollinated_fields feature readout did not name the carried pollinated_surface_thin in step 4: $PROBE_LINES"
fi
probe_biome "/the_bumblezone features the_bumblezone:pollinated_pillar" "carried the_bumblezone:pollinated_surface_thick (step 4)"
echo "probe /the_bumblezone features the_bumblezone:pollinated_pillar"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_PILLAR_READOUT" <<<"$PROBE_LINES" \
        || fail "the pollinated_pillar feature readout did not name the carried pollinated_surface_thick in step 4: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/pollen-baseline.png" || fail "ctl screenshot failed (pollen baseline)"
ctl command "execute in $DIMENSION run say BZ_POLLEN_SUMMARY chunk $((POLLEN_X / 16)),$((POLLEN_Z / 16)) layer8 $(grep -q '] BZ_POLLEN_SURFACE' <<<"$pollen_surface" && echo yes || echo no) layer5 $(grep -q '] BZ_POLLEN_LAYER5' <<<"$pollen_layer5" && echo yes || echo no) layer3 $(grep -q '] BZ_POLLEN_LAYER3' <<<"$pollen_layer3" && echo yes || echo no) layer7 $(grep -q '] BZ_POLLEN_LAYER7' <<<"$pollen_layer7" && echo yes || echo no) rare $(grep -q '] BZ_POLLEN_RARE' <<<"$pollen_rare" && echo yes || echo no) diff-air $(grep -q '] BZ_POLLEN_DIFF_AIR' <<<"$pollen_diff_air" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/pollen-chat.png" || fail "ctl screenshot failed (pollen frame)"
[ -s "$SHOT_DIR/pollen-chat.png" ] || fail "the pollen frame was not written"
cmp -s "$SHOT_DIR/pollen-baseline.png" "$SHOT_DIR/pollen-chat.png" \
    && fail "the pollen frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/pollen-chat.png $(sha256sum "$SHOT_DIR/pollen-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/pollen-chat.png") B"

say "the carried pollinated_caves feature runs during pollinated_fields decoration"
# The jar's pollinated_caves placed feature sits in pollinated_fields step 0
# (and pollinated_pillar step 0) with an empty placement list, so during
# decoration the feature origin is the chunk origin. In the force-loaded
# pollinated_fields chunk (-18,-15) at [-288,0,-240] it draws OpenSimplex2F
# noises (seed and seed + 3451) at (x * 0.01, z * 0.01, y * 0.0325), carves
# minecraft:cave_air and writes pile_of_pollen[layers=3] and
# filled_porous_honeycomb_block shell cells. tools/pollinated_caves_oracle.py
# re-derives every cell and --check-e2e pinned the cells below before launch.
# No /place feature ran.
POLLEN_CAVE_BIOME_REPLY=$(dimension_biome_at "$POLLEN_CAVE_CENTER_X" "$POLLEN_CAVE_CENTER_Z")
echo "pollen caves search reply [$POLLEN_CAVE_CENTER_X,0,$POLLEN_CAVE_CENTER_Z]: $POLLEN_CAVE_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_CAVE_BIOME" <<<"$POLLEN_CAVE_BIOME_REPLY" \
        || fail "the pollinated_caves chunk's y=0 readout is not pollinated_fields: $POLLEN_CAVE_BIOME_REPLY"
fi
ctl command "execute in $DIMENSION run forceload add $POLLEN_CAVE_X $POLLEN_CAVE_Z" >/dev/null
pollen_cave_ready=""
for i in $(seq 1 40); do
    pollen_cave_ready=$(ctl command "execute in $DIMENSION unless block $POLLEN_CAVE_X 0 $POLLEN_CAVE_Z minecraft:air run say BZ_POLLEN_CAVE_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_POLLEN_CAVE_READY <<<"$pollen_cave_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$POLLEN_CAVE_X,0,$POLLEN_CAVE_Z]: $pollen_cave_ready"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_POLLEN_CAVE_READY' <<<"$pollen_cave_ready" \
        || fail "the pollinated_fields chunk (-18,-15) did not generate: $pollen_cave_ready"
fi
read -r POLLEN_CAVE_CX POLLEN_CAVE_CY POLLEN_CAVE_CZ <<<"$POLLEN_CAVE_CELL"
read -r POLLEN_CAVE_PX POLLEN_CAVE_PY POLLEN_CAVE_PZ <<<"$POLLEN_CAVE_PILE_CELL"
read -r POLLEN_CAVE_SX POLLEN_CAVE_SY POLLEN_CAVE_SZ <<<"$POLLEN_CAVE_SHELL_CELL"
read -r POLLEN_CAVE_DX POLLEN_CAVE_DY POLLEN_CAVE_DZ <<<"$POLLEN_CAVE_DIFF_CELL"
pollen_cave=$(ctl command "execute in $DIMENSION if block $POLLEN_CAVE_CX $POLLEN_CAVE_CY $POLLEN_CAVE_CZ minecraft:cave_air run say BZ_POLLEN_CAVE" 2>&1 | tr -d '\n')
echo "pollen cave cell [$POLLEN_CAVE_CELL]: $pollen_cave"
pollen_cave_pile=$(ctl command "execute in $DIMENSION if block $POLLEN_CAVE_PX $POLLEN_CAVE_PY $POLLEN_CAVE_PZ the_bumblezone:pile_of_pollen[layers=3] run say BZ_POLLEN_CAVE_PILE" 2>&1 | tr -d '\n')
echo "pollen cave pile cell [$POLLEN_CAVE_PILE_CELL]: $pollen_cave_pile"
pollen_cave_shell=$(ctl command "execute in $DIMENSION if block $POLLEN_CAVE_SX $POLLEN_CAVE_SY $POLLEN_CAVE_SZ the_bumblezone:filled_porous_honeycomb_block run say BZ_POLLEN_CAVE_SHELL" 2>&1 | tr -d '\n')
echo "pollen cave shell cell [$POLLEN_CAVE_SHELL_CELL]: $pollen_cave_shell"
pollen_cave_diff=$(ctl command "execute in $DIMENSION if block $POLLEN_CAVE_DX $POLLEN_CAVE_DY $POLLEN_CAVE_DZ the_bumblezone:filled_porous_honeycomb_block run say BZ_POLLEN_CAVE_DIFF" 2>&1 | tr -d '\n')
echo "pollen cave differential untouched cell [$POLLEN_CAVE_DIFF_CELL]: $pollen_cave_diff"
pollen_cave_diff_air=$(ctl command "execute in $DIMENSION if block $POLLEN_CAVE_DX $POLLEN_CAVE_DY $POLLEN_CAVE_DZ minecraft:cave_air run say BZ_POLLEN_CAVE_DIFF_CAVE" 2>&1 | tr -d '\n')
echo "pollen cave differential cave probe [$POLLEN_CAVE_DIFF_CELL]: $pollen_cave_diff_air"
pollen_cave_diff_pile=$(ctl command "execute in $DIMENSION if block $POLLEN_CAVE_DX $POLLEN_CAVE_DY $POLLEN_CAVE_DZ the_bumblezone:pile_of_pollen run say BZ_POLLEN_CAVE_DIFF_PILE" 2>&1 | tr -d '\n')
echo "pollen cave differential pile probe [$POLLEN_CAVE_DIFF_CELL]: $pollen_cave_diff_pile"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_POLLEN_CAVE' <<<"$pollen_cave" \
        || fail "pollinated_caves wrote no minecraft:cave_air at [$POLLEN_CAVE_CELL]: $pollen_cave"
    grep -q '] BZ_POLLEN_CAVE_PILE' <<<"$pollen_cave_pile" \
        || fail "pollinated_caves wrote no pile_of_pollen[layers=3] at [$POLLEN_CAVE_PILE_CELL]: $pollen_cave_pile"
    grep -q '] BZ_POLLEN_CAVE_SHELL' <<<"$pollen_cave_shell" \
        || fail "pollinated_caves wrote no filled_porous_honeycomb_block shell at [$POLLEN_CAVE_SHELL_CELL]: $pollen_cave_shell"
    grep -q '] BZ_POLLEN_CAVE_DIFF' <<<"$pollen_cave_diff" \
        || fail "the differential cell [$POLLEN_CAVE_DIFF_CELL] is not the untouched filled_porous_honeycomb_block: $pollen_cave_diff"
    if grep -q '] BZ_POLLEN_CAVE_DIFF_CAVE' <<<"$pollen_cave_diff_air"; then
        fail "pollinated_caves carved the differential cell [$POLLEN_CAVE_DIFF_CELL] to cave_air: $pollen_cave_diff_air"
    fi
    if grep -q '] BZ_POLLEN_CAVE_DIFF_PILE' <<<"$pollen_cave_diff_pile"; then
        fail "pollinated_caves wrote pile_of_pollen on the differential cell [$POLLEN_CAVE_DIFF_CELL]: $pollen_cave_diff_pile"
    fi
fi
probe_biome "/the_bumblezone features the_bumblezone:pollinated_fields" "the_bumblezone:pollinated_fields features: 19 entries"
echo "probe /the_bumblezone features the_bumblezone:pollinated_fields (caves)"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_FIELDS_READOUT" <<<"$PROBE_LINES" \
        || fail "the pollinated_fields feature readout did not name the carried pollinated_caves in step 0: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/pollen-caves-baseline.png" || fail "ctl screenshot failed (pollen caves baseline)"
ctl command "execute in $DIMENSION run say BZ_POLLEN_CAVE_SUMMARY chunk $((POLLEN_CAVE_X / 16)),$((POLLEN_CAVE_Z / 16)) cave $(grep -q '] BZ_POLLEN_CAVE' <<<"$pollen_cave" && echo yes || echo no) pile $(grep -q '] BZ_POLLEN_CAVE_PILE' <<<"$pollen_cave_pile" && echo yes || echo no) shell $(grep -q '] BZ_POLLEN_CAVE_SHELL' <<<"$pollen_cave_shell" && echo yes || echo no) diff $(grep -q '] BZ_POLLEN_CAVE_DIFF' <<<"$pollen_cave_diff" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/pollen-caves-chat.png" || fail "ctl screenshot failed (pollen caves frame)"
[ -s "$SHOT_DIR/pollen-caves-chat.png" ] || fail "the pollen caves frame was not written"
cmp -s "$SHOT_DIR/pollen-caves-baseline.png" "$SHOT_DIR/pollen-caves-chat.png" \
    && fail "the pollen caves frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/pollen-caves-chat.png $(sha256sum "$SHOT_DIR/pollen-caves-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/pollen-caves-chat.png") B"

say "the carried web_wall feature runs during pollinated_fields decoration"
# The jar's web_wall placed feature sits in step 5 of all nine biomes with
# the vanilla placement chain count 5, height_range (above_bottom 48 ..
# below_top 16) and biome. In the force-loaded pollinated_fields chunk (-63,6)
# at [-1008,0,96] the chunk middle (-1000,223,104) is the cave_air carved by
# step-0 pollinated_caves; the 4th height draw (y 223) grows an X-axis
# (northsouth) plane of 3 honey_web cells and places 5 sticky_honey_residue
# cells. tools/web_wall_oracle.py re-derives every cell and --check-e2e
# pinned the cells below before launch. No /place feature ran.
WEB_WALL_BIOME_REPLY=$(dimension_biome_at "$WEB_WALL_CENTER_X" "$WEB_WALL_CENTER_Z")
echo "web wall search reply [$WEB_WALL_CENTER_X,0,$WEB_WALL_CENTER_Z]: $WEB_WALL_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WEB_WALL_BIOME" <<<"$WEB_WALL_BIOME_REPLY" \
        || fail "the web_wall chunk's y=0 readout is not pollinated_fields: $WEB_WALL_BIOME_REPLY"
fi
ctl command "execute in $DIMENSION run forceload add $WEB_WALL_X $WEB_WALL_Z" >/dev/null
web_wall_ready=""
for i in $(seq 1 40); do
    web_wall_ready=$(ctl command "execute in $DIMENSION unless block $WEB_WALL_X 0 $WEB_WALL_Z minecraft:air run say BZ_WEB_WALL_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_WEB_WALL_READY <<<"$web_wall_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$WEB_WALL_X,0,$WEB_WALL_Z]: $web_wall_ready"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_WEB_WALL_READY' <<<"$web_wall_ready" \
        || fail "the pollinated_fields chunk (-63,6) did not generate: $web_wall_ready"
fi
read -r WEB_WALL_CX WEB_WALL_CY WEB_WALL_CZ <<<"$WEB_WALL_CELL"
read -r WEB_WALL_LX WEB_WALL_LY WEB_WALL_LZ <<<"$WEB_WALL_LOW_CELL"
read -r WEB_WALL_SX WEB_WALL_SY WEB_WALL_SZ <<<"$WEB_WALL_STICKY_CELL"
read -r WEB_WALL_DX WEB_WALL_DY WEB_WALL_DZ <<<"$WEB_WALL_DIFF_CELL"
web_wall_cell=$(ctl command "execute in $DIMENSION if block $WEB_WALL_CX $WEB_WALL_CY $WEB_WALL_CZ the_bumblezone:honey_web[northsouth=true] run say BZ_WEB_WALL" 2>&1 | tr -d '\n')
echo "web wall honey cell [$WEB_WALL_CELL]: $web_wall_cell"
web_wall_low=$(ctl command "execute in $DIMENSION if block $WEB_WALL_LX $WEB_WALL_LY $WEB_WALL_LZ the_bumblezone:honey_web[northsouth=true] run say BZ_WEB_WALL_LOW" 2>&1 | tr -d '\n')
echo "web wall low honey cell [$WEB_WALL_LOW_CELL]: $web_wall_low"
web_wall_axis=$(ctl command "execute in $DIMENSION if block $WEB_WALL_CX $WEB_WALL_CY $WEB_WALL_CZ the_bumblezone:honey_web[northsouth=true,eastwest=false,updown=false] run say BZ_WEB_WALL_AXIS" 2>&1 | tr -d '\n')
echo "web wall axis cell [$WEB_WALL_CELL]: $web_wall_axis"
web_wall_axis_neg=$(ctl command "execute in $DIMENSION if block $WEB_WALL_CX $WEB_WALL_CY $WEB_WALL_CZ the_bumblezone:honey_web[eastwest=true] run say BZ_WEB_WALL_AXIS_NEG" 2>&1 | tr -d '\n')
echo "web wall eastwest probe [$WEB_WALL_CELL]: $web_wall_axis_neg"
web_wall_sticky=$(ctl command "execute in $DIMENSION if block $WEB_WALL_SX $WEB_WALL_SY $WEB_WALL_SZ the_bumblezone:sticky_honey_residue[up=true] run say BZ_WEB_WALL_STICKY" 2>&1 | tr -d '\n')
echo "web wall sticky cell [$WEB_WALL_STICKY_CELL]: $web_wall_sticky"
web_wall_sticky_up=$(ctl command "execute in $DIMENSION if block $WEB_WALL_SX $WEB_WALL_SY $WEB_WALL_SZ the_bumblezone:sticky_honey_residue[up=true,down=false] run say BZ_WEB_WALL_STICKY_UP" 2>&1 | tr -d '\n')
echo "web wall sticky up cell [$WEB_WALL_STICKY_CELL]: $web_wall_sticky_up"
web_wall_diff=$(ctl command "execute in $DIMENSION unless block $WEB_WALL_DX $WEB_WALL_DY $WEB_WALL_DZ the_bumblezone:honey_web run say BZ_WEB_WALL_DIFF" 2>&1 | tr -d '\n')
echo "web wall differential cell [$WEB_WALL_DIFF_CELL]: $web_wall_diff"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_WEB_WALL' <<<"$web_wall_cell" \
        || fail "web_wall wrote no honey_web[northsouth=true] at [$WEB_WALL_CELL]: $web_wall_cell"
    grep -q '] BZ_WEB_WALL_LOW' <<<"$web_wall_low" \
        || fail "web_wall wrote no honey_web[northsouth=true] at the pile cell [$WEB_WALL_LOW_CELL]: $web_wall_low"
    grep -q '] BZ_WEB_WALL_AXIS' <<<"$web_wall_axis" \
        || fail "the web wall cell did not carry northsouth=true,eastwest=false,updown=false: $web_wall_axis"
    if grep -q '] BZ_WEB_WALL_AXIS_NEG' <<<"$web_wall_axis_neg"; then
        fail "the web wall cell matched honey_web[eastwest=true]: $web_wall_axis_neg"
    fi
    grep -q '] BZ_WEB_WALL_STICKY' <<<"$web_wall_sticky" \
        || fail "web_wall wrote no sticky_honey_residue[up=true] at [$WEB_WALL_STICKY_CELL]: $web_wall_sticky"
    grep -q '] BZ_WEB_WALL_STICKY_UP' <<<"$web_wall_sticky_up" \
        || fail "the sticky cell did not carry up=true,down=false: $web_wall_sticky_up"
    grep -q '] BZ_WEB_WALL_DIFF' <<<"$web_wall_diff" \
        || fail "the differential cell [$WEB_WALL_DIFF_CELL] was written as honey_web: $web_wall_diff"
fi
probe_biome "/the_bumblezone features the_bumblezone:pollinated_fields" "the_bumblezone:pollinated_fields features: 19 entries"
echo "probe /the_bumblezone features the_bumblezone:pollinated_fields (web wall)"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_FIELDS_READOUT" <<<"$PROBE_LINES" \
        || fail "the pollinated_fields feature readout did not name the carried web_wall in step 5: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/web-wall-baseline.png" || fail "ctl screenshot failed (web wall baseline)"
ctl command "execute in $DIMENSION run say BZ_WEB_WALL_SUMMARY chunk $((WEB_WALL_X / 16)),$((WEB_WALL_Z / 16)) honey $(grep -q '] BZ_WEB_WALL' <<<"$web_wall_cell" && echo yes || echo no) low $(grep -q '] BZ_WEB_WALL_LOW' <<<"$web_wall_low" && echo yes || echo no) axis $(grep -q '] BZ_WEB_WALL_AXIS' <<<"$web_wall_axis" && echo yes || echo no) sticky $(grep -q '] BZ_WEB_WALL_STICKY' <<<"$web_wall_sticky" && echo yes || echo no) diff $(grep -q '] BZ_WEB_WALL_DIFF' <<<"$web_wall_diff" && echo yes || echo no)" >/dev/null
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/web-wall-chat.png" || fail "ctl screenshot failed (web wall frame)"
[ -s "$SHOT_DIR/web-wall-chat.png" ] || fail "the web wall frame was not written"
cmp -s "$SHOT_DIR/web-wall-baseline.png" "$SHOT_DIR/web-wall-chat.png" \
    && fail "the web wall frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/web-wall-chat.png $(sha256sum "$SHOT_DIR/web-wall-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/web-wall-chat.png") B"

say "the carried honey_crystals_feature runs during pollinated_fields step 6 decoration"
# The jar's honey_crystals_feature configured features are honey_crystals_feature
# ({"exposed": false}) and honey_crystals_exposed_feature ({"exposed": true});
# its placed features sit in step 6 of seven biomes: honey_crystals_rare (count
# 1), _uncommon (count 2) and _common (count 4) run the port's third custom
# placement modifier the_bumblezone:random_3d_underground_chunk_placement +
# minecraft:biome, and _super_common runs the jar's vanilla count 25 / count
# 200 / in_square / height_range 20..245 chain naming the exposed variant. In
# the force-loaded pollinated_fields chunk (-63,6) at [-1008,0,96], after step
# 0's pollinated_caves, step 4's pollinated_surface_thin and step 5's web_wall,
# honey_crystals_rare (step-6 index 0) emits 362 positions (centres y 43, 43)
# and places one honey_crystal[facing=down,waterlogged=false] at (-1004,43,109)
# on the honeycomb block above; the emitted cave_air cell (-1008,44,107) has a
# sturdy west support but the exact minecraft:air cell seven blocks above
# refuses it. tools/honey_crystals_oracle.py re-derives every cell and
# --check-e2e pinned the cells below before launch. No /place feature ran
# before this leg.
HONEY_CRYSTAL_BIOME_REPLY=$(dimension_biome_at "$HONEY_CRYSTAL_CENTER_X" "$HONEY_CRYSTAL_CENTER_Z")
echo "honey crystal search reply [$HONEY_CRYSTAL_CENTER_X,0,$HONEY_CRYSTAL_CENTER_Z]: $HONEY_CRYSTAL_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$HONEY_CRYSTAL_BIOME" <<<"$HONEY_CRYSTAL_BIOME_REPLY" \
        || fail "the honey crystal chunk's y=0 readout is not pollinated_fields: $HONEY_CRYSTAL_BIOME_REPLY"
fi
read -r HONEY_CRYSTAL_X HONEY_CRYSTAL_Y HONEY_CRYSTAL_Z <<<"$HONEY_CRYSTAL_CELL"
read -r HONEY_CRYSTAL_DX HONEY_CRYSTAL_DY HONEY_CRYSTAL_DZ <<<"$HONEY_CRYSTAL_DIFF_CELL"
honey_crystal_cell=$(ctl command "execute in $DIMENSION if block $HONEY_CRYSTAL_X $HONEY_CRYSTAL_Y $HONEY_CRYSTAL_Z the_bumblezone:honey_crystal[facing=down,waterlogged=false] run say BZ_HONEY_CRYSTAL" 2>&1 | tr -d '\n')
echo "honey crystal cell [$HONEY_CRYSTAL_CELL]: $honey_crystal_cell"
honey_crystal_face=$(ctl command "execute in $DIMENSION if block $HONEY_CRYSTAL_X $HONEY_CRYSTAL_Y $HONEY_CRYSTAL_Z the_bumblezone:honey_crystal[facing=down] run say BZ_HONEY_CRYSTAL_FACE" 2>&1 | tr -d '\n')
echo "honey crystal facing cell [$HONEY_CRYSTAL_CELL]: $honey_crystal_face"
honey_crystal_face_neg=$(ctl command "execute in $DIMENSION if block $HONEY_CRYSTAL_X $HONEY_CRYSTAL_Y $HONEY_CRYSTAL_Z the_bumblezone:honey_crystal[facing=up] run say BZ_HONEY_CRYSTAL_FACE_NEG" 2>&1 | tr -d '\n')
echo "honey crystal facing negative probe [$HONEY_CRYSTAL_CELL]: $honey_crystal_face_neg"
honey_crystal_cave=$(ctl command "execute in $DIMENSION if block $HONEY_CRYSTAL_X $HONEY_CRYSTAL_Y $HONEY_CRYSTAL_Z minecraft:cave_air run say BZ_HONEY_CRYSTAL_CAVE" 2>&1 | tr -d '\n')
echo "honey crystal cave_air probe [$HONEY_CRYSTAL_CELL]: $honey_crystal_cave"
honey_crystal_diff=$(ctl command "execute in $DIMENSION if block $HONEY_CRYSTAL_DX $HONEY_CRYSTAL_DY $HONEY_CRYSTAL_DZ the_bumblezone:honey_crystal run say BZ_HONEY_CRYSTAL_DIFF" 2>&1 | tr -d '\n')
echo "honey crystal differential cell [$HONEY_CRYSTAL_DIFF_CELL]: $honey_crystal_diff"
honey_crystal_diff_air=$(ctl command "execute in $DIMENSION if block $HONEY_CRYSTAL_DX $HONEY_CRYSTAL_DY $HONEY_CRYSTAL_DZ minecraft:cave_air run say BZ_HONEY_CRYSTAL_DIFF_AIR" 2>&1 | tr -d '\n')
echo "honey crystal differential air cell [$HONEY_CRYSTAL_DIFF_CELL]: $honey_crystal_diff_air"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_HONEY_CRYSTAL' <<<"$honey_crystal_cell" \
        || fail "honey_crystals_feature wrote no honey_crystal[facing=down,waterlogged=false] at [$HONEY_CRYSTAL_CELL]: $honey_crystal_cell"
    grep -q '] BZ_HONEY_CRYSTAL_FACE' <<<"$honey_crystal_face" \
        || fail "the honey crystal at [$HONEY_CRYSTAL_CELL] is not facing=down: $honey_crystal_face"
    if grep -q '] BZ_HONEY_CRYSTAL_FACE_NEG' <<<"$honey_crystal_face_neg"; then
        fail "the honey crystal cell matched facing=up: $honey_crystal_face_neg"
    fi
    if grep -q '] BZ_HONEY_CRYSTAL_CAVE' <<<"$honey_crystal_cave"; then
        fail "the honey crystal cell [$HONEY_CRYSTAL_CELL] stayed cave_air: $honey_crystal_cave"
    fi
    if grep -q '] BZ_HONEY_CRYSTAL_DIFF' <<<"$honey_crystal_diff"; then
        fail "the differential cell [$HONEY_CRYSTAL_DIFF_CELL] was written as honey_crystal: $honey_crystal_diff"
    fi
    grep -q '] BZ_HONEY_CRYSTAL_DIFF_AIR' <<<"$honey_crystal_diff_air" \
        || fail "the differential cell [$HONEY_CRYSTAL_DIFF_CELL] is not cave_air: $honey_crystal_diff_air"
fi
probe_biome "/the_bumblezone features the_bumblezone:pollinated_fields" "the_bumblezone:pollinated_fields features:"
echo "probe /the_bumblezone features the_bumblezone:pollinated_fields (honey crystals)"
echo "reply: $PROBE_LINES"
HONEY_POLLEN_REPLY=$PROBE_LINES
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_FIELDS_READOUT" <<<"$PROBE_LINES" \
        || fail "the pollinated_fields feature readout did not name honey_crystals_rare in step 6: $PROBE_LINES"
    grep -Fq 'carried the_bumblezone:honey_crystals_rare (step 6)' <<<"$PROBE_LINES" \
        || fail "the pollinated_fields feature readout did not name honey_crystals_rare in step 6: $PROBE_LINES"
fi
probe_biome "/the_bumblezone features the_bumblezone:crystal_canyon" "the_bumblezone:crystal_canyon features:"
echo "probe /the_bumblezone features the_bumblezone:crystal_canyon (honey crystals)"
echo "reply: $PROBE_LINES"
HONEY_CRYSTAL_CRYSTAL_REPLY=$PROBE_LINES
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$WEB_BRIDGE_CRYSTAL_READOUT" <<<"$PROBE_LINES" \
        || fail "the crystal_canyon feature readout did not name honey_crystals_super_common/common in step 6: $PROBE_LINES"
    grep -Fq 'carried the_bumblezone:honey_crystals_super_common (step 6)' <<<"$PROBE_LINES" \
        || fail "the crystal_canyon feature readout did not name honey_crystals_super_common in step 6: $PROBE_LINES"
    grep -Fq 'carried the_bumblezone:honey_crystals_common (step 6)' <<<"$PROBE_LINES" \
        || fail "the crystal_canyon feature readout did not name honey_crystals_common in step 6: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/honey-crystal-baseline.png" || fail "ctl screenshot failed (honey crystal baseline)"
ctl command "execute in $DIMENSION run say BZ_HONEY_CRYSTAL_SUMMARY chunk $((HONEY_CRYSTAL_X >> 4)),$((HONEY_CRYSTAL_Z >> 4)) cell $(grep -q '] BZ_HONEY_CRYSTAL' <<<"$honey_crystal_cell" && echo yes || echo no) face $(grep -q '] BZ_HONEY_CRYSTAL_FACE' <<<"$honey_crystal_face" && echo yes || echo no) diff-air $(grep -q '] BZ_HONEY_CRYSTAL_DIFF_AIR' <<<"$honey_crystal_diff_air" && echo yes || echo no)" >/dev/null
ctl wait 5 >/dev/null
ctl screenshot "$SHOT_DIR/honey-crystal-chat.png" || fail "ctl screenshot failed (honey crystal frame)"
[ -s "$SHOT_DIR/honey-crystal-chat.png" ] || fail "the honey crystal frame was not written"
cmp -s "$SHOT_DIR/honey-crystal-baseline.png" "$SHOT_DIR/honey-crystal-chat.png" \
    && fail "the honey crystal frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/honey-crystal-chat.png $(sha256sum "$SHOT_DIR/honey-crystal-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/honey-crystal-chat.png") B"

say "the carried sticky_honey_residue_feature runs during pollinated_fields step 6 decoration"
# The jar's sticky_honey_residue_feature placed feature sits in step 6 of
# eight biomes with the chain rarity_filter 3 / the port's
# the_bumblezone:random_3d_cluster_placement (count 1, allow_underwater false,
# no height_range) / biome. Since 0.1.29 the step-6 order carries the
# honey_crystals placed features before the sticky residue features, so
# sticky_honey_residue_feature is index 4. In the pollinated_fields chunk
# (-63,9) at [-1008,0,144] (its 3x3 neighbourhood is pollinated_fields alone),
# after step 0's pollinated_caves, step 4's pollinated_surface_thin and step
# 5's web_wall, the step-6 rarity draw passes (0.096) and the clusters centre
# on y 187 and 179, emitting 207 positions and placing 22 sticky_honey_residue
# cells; (-1000,197,154) is sticky_honey_residue[up=true,north=true,west=true]
# and the emitted position (-1000,195,156) stayed air. tools/
# sticky_residue_oracle.py re-derives every cell and --check-e2e pinned the
# cells below before launch. No /place feature ran before this leg.
STICKY_RESIDUE_BIOME_REPLY=$(dimension_biome_at "$STICKY_RESIDUE_CENTER_X" "$STICKY_RESIDUE_CENTER_Z")
echo "sticky residue search reply [$STICKY_RESIDUE_CENTER_X,0,$STICKY_RESIDUE_CENTER_Z]: $STICKY_RESIDUE_BIOME_REPLY"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$STICKY_RESIDUE_BIOME" <<<"$STICKY_RESIDUE_BIOME_REPLY" \
        || fail "the sticky residue chunk's y=0 readout is not pollinated_fields: $STICKY_RESIDUE_BIOME_REPLY"
fi
ctl command "execute in $DIMENSION run forceload add $STICKY_RESIDUE_X $STICKY_RESIDUE_Z" >/dev/null
sticky_ready=""
for i in $(seq 1 40); do
    sticky_ready=$(ctl command "execute in $DIMENSION unless block $STICKY_RESIDUE_X 0 $STICKY_RESIDUE_Z minecraft:air run say BZ_STICKY_READY" 2>&1 | tr -d '\n')
    if grep -q BZ_STICKY_READY <<<"$sticky_ready"; then break; fi
    ctl wait 5 >/dev/null
done
echo "generated floor [$STICKY_RESIDUE_X,0,$STICKY_RESIDUE_Z]: $sticky_ready"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_STICKY_READY' <<<"$sticky_ready" \
        || fail "the pollinated_fields chunk (-63,9) did not generate: $sticky_ready"
fi
read -r STICKY_RESIDUE_SX STICKY_RESIDUE_SY STICKY_RESIDUE_SZ <<<"$STICKY_RESIDUE_CELL"
read -r STICKY_RESIDUE_DX STICKY_RESIDUE_DY STICKY_RESIDUE_DZ <<<"$STICKY_RESIDUE_DIFF_CELL"
sticky_residue_cell=$(ctl command "execute in $DIMENSION if block $STICKY_RESIDUE_SX $STICKY_RESIDUE_SY $STICKY_RESIDUE_SZ the_bumblezone:sticky_honey_residue[up=true] run say BZ_STICKY_RESIDUE" 2>&1 | tr -d '\n')
echo "sticky residue cell [$STICKY_RESIDUE_CELL]: $sticky_residue_cell"
sticky_residue_face=$(ctl command "execute in $DIMENSION if block $STICKY_RESIDUE_SX $STICKY_RESIDUE_SY $STICKY_RESIDUE_SZ the_bumblezone:sticky_honey_residue[up=true,north=true,west=true] run say BZ_STICKY_RESIDUE_FACE" 2>&1 | tr -d '\n')
echo "sticky residue face cell [$STICKY_RESIDUE_CELL]: $sticky_residue_face"
sticky_residue_face_neg=$(ctl command "execute in $DIMENSION if block $STICKY_RESIDUE_SX $STICKY_RESIDUE_SY $STICKY_RESIDUE_SZ the_bumblezone:sticky_honey_residue[up=false] run say BZ_STICKY_RESIDUE_FACE_NEG" 2>&1 | tr -d '\n')
echo "sticky residue face negative probe [$STICKY_RESIDUE_CELL]: $sticky_residue_face_neg"
sticky_residue_diff=$(ctl command "execute in $DIMENSION if block $STICKY_RESIDUE_DX $STICKY_RESIDUE_DY $STICKY_RESIDUE_DZ the_bumblezone:sticky_honey_residue run say BZ_STICKY_RESIDUE_DIFF" 2>&1 | tr -d '\n')
echo "sticky residue differential cell [$STICKY_RESIDUE_DIFF_CELL]: $sticky_residue_diff"
sticky_residue_diff_air=$(ctl command "execute in $DIMENSION if block $STICKY_RESIDUE_DX $STICKY_RESIDUE_DY $STICKY_RESIDUE_DZ minecraft:air run say BZ_STICKY_RESIDUE_DIFF_AIR" 2>&1 | tr -d '\n')
echo "sticky residue differential air cell [$STICKY_RESIDUE_DIFF_CELL]: $sticky_residue_diff_air"
if [ "$SELFTEST" != 1 ]; then
    grep -q '] BZ_STICKY_RESIDUE' <<<"$sticky_residue_cell" \
        || fail "sticky_honey_residue_feature wrote no sticky_honey_residue[up=true] at [$STICKY_RESIDUE_CELL]: $sticky_residue_cell"
    grep -q '] BZ_STICKY_RESIDUE_FACE' <<<"$sticky_residue_face" \
        || fail "the sticky residue cell did not carry up=true,north=true,west=true: $sticky_residue_face"
    if grep -q '] BZ_STICKY_RESIDUE_FACE_NEG' <<<"$sticky_residue_face_neg"; then
        fail "the sticky residue cell matched up=false: $sticky_residue_face_neg"
    fi
    if grep -q '] BZ_STICKY_RESIDUE_DIFF' <<<"$sticky_residue_diff"; then
        fail "the differential cell [$STICKY_RESIDUE_DIFF_CELL] was written as sticky_honey_residue: $sticky_residue_diff"
    fi
    grep -q '] BZ_STICKY_RESIDUE_DIFF_AIR' <<<"$sticky_residue_diff_air" \
        || fail "the differential cell [$STICKY_RESIDUE_DIFF_CELL] is not air: $sticky_residue_diff_air"
fi
probe_biome "/the_bumblezone features the_bumblezone:pollinated_fields" "carried the_bumblezone:sticky_honey_residue_feature (step 6)"
echo "probe /the_bumblezone features the_bumblezone:pollinated_fields (sticky residue)"
echo "reply: $PROBE_LINES"
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$POLLEN_FIELDS_READOUT" <<<"$PROBE_LINES" \
        || fail "the pollinated_fields feature readout did not name the carried sticky_honey_residue_feature in step 6: $PROBE_LINES"
fi
ctl screenshot "$SHOT_DIR/sticky-residue-baseline.png" || fail "ctl screenshot failed (sticky residue baseline)"
ctl command "execute in $DIMENSION run say BZ_STICKY_RESIDUE_SUMMARY chunk $((STICKY_RESIDUE_X / 16)),$((STICKY_RESIDUE_Z / 16)) cell $(grep -q '] BZ_STICKY_RESIDUE' <<<"$sticky_residue_cell" && echo yes || echo no) face $(grep -q '] BZ_STICKY_RESIDUE_FACE' <<<"$sticky_residue_face" && echo yes || echo no) diff-air $(grep -q '] BZ_STICKY_RESIDUE_DIFF_AIR' <<<"$sticky_residue_diff_air" && echo yes || echo no)" >/dev/null
ctl wait 5 >/dev/null
ctl screenshot "$SHOT_DIR/sticky-residue-chat.png" || fail "ctl screenshot failed (sticky residue frame)"
[ -s "$SHOT_DIR/sticky-residue-chat.png" ] || fail "the sticky residue frame was not written"
cmp -s "$SHOT_DIR/sticky-residue-baseline.png" "$SHOT_DIR/sticky-residue-chat.png" \
    && fail "the sticky residue frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/sticky-residue-chat.png $(sha256sum "$SHOT_DIR/sticky-residue-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/sticky-residue-chat.png") B"

say "the carried feature type writes the jar's boundary layers"
# /place feature runs a configured feature through LevelRef::place_feature at
# this pin; the jar's beehive_beeswax_boundaries writes the level's bottom
# seven and top six layers as beehive beeswax over the 16x16 area of the
# origin. The server-side probes are authoritative; the wax is the port's own
# registered block.
ctl command "execute in $DIMENSION run forceload add -16 -16 31 31" >/dev/null
wax_place=$(ctl command "execute in $DIMENSION run place feature the_bumblezone:beehive_beeswax_boundaries 8 0 8" 2>&1 | tr -d '\n')
echo "place feature: $wax_place"
wax_floor_probe=$(ctl command "execute in $DIMENSION if block 8 0 8 the_bumblezone:beehive_beeswax run say BZ_WAX_FLOOR" 2>&1 | tr -d '\n')
echo "server floor [8,0,8]: $wax_floor_probe"
grep -q 'BZ_WAX_FLOOR' <<<"$wax_floor_probe" || fail "the feature wrote no wax at the floor: $wax_floor_probe"
wax_ceiling_probe=$(ctl command "execute in $DIMENSION if block 8 255 8 the_bumblezone:beehive_beeswax run say BZ_WAX_CEILING" 2>&1 | tr -d '\n')
echo "server ceiling [8,255,8]: $wax_ceiling_probe"
grep -q 'BZ_WAX_CEILING' <<<"$wax_ceiling_probe" || fail "the feature wrote no wax at the ceiling: $wax_ceiling_probe"
wax_middle_probe=$(ctl command "execute in $DIMENSION if block 8 100 8 the_bumblezone:beehive_beeswax run say BZ_WAX_MIDDLE" 2>&1 | tr -d '\n')
echo "server middle [8,100,8]: $wax_middle_probe"
if grep -q 'BZ_WAX_MIDDLE' <<<"$wax_middle_probe"; then
    fail "the feature wrote outside its layers: $wax_middle_probe"
fi
ctl command "execute in $DIMENSION run say BZ_WAX_BOUNDARIES floor wax ceiling wax middle not-wax" >/dev/null

say "the carried feature is on screen (offscreen frame)"
ctl screenshot "$SHOT_DIR/wax-chat.png" || fail "ctl screenshot failed (wax frame)"
[ -s "$SHOT_DIR/wax-chat.png" ] || fail "the wax frame was not written"
cmp -s "$SHOT_DIR/layouts-chat.png" "$SHOT_DIR/wax-chat.png" \
    && fail "the wax frame is identical to the layouts frame (nothing drawn)"
echo "frame: $SHOT_DIR/wax-chat.png $(sha256sum "$SHOT_DIR/wax-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/wax-chat.png") B"

say "the carried recipe family: the readout, the crafting table and the furnace"
# The jar's 181 recipe files: 10 name only carried block items or vanilla items
# (authored 26.3 recipe JSON in both data roots by tools/gen_recipe_data.py),
# 171 are recorded blocked(unported-item). The readout prints the compiled
# contract; tools/craft_check.py then crafts the four crafting recipes in a
# real crafting table (with pattern/ingredient controls) and smelts the six
# smelting recipes in a furnace at their jar cookingtime (with a stick
# control), leaving the crafted items in the inventory for the frame below.
ctl screenshot "$SHOT_DIR/recipe-baseline.png" || fail "ctl screenshot failed (recipe baseline)"
[ -s "$SHOT_DIR/recipe-baseline.png" ] || fail "the recipe baseline frame was not written"
probe_biome "$RECIPES_PROBE" "the_bumblezone recipes: 10 carried of 181"
echo "probe $RECIPES_PROBE"
echo "reply: $PROBE_LINES"
RECIPE_LINES=$PROBE_LINES
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$RECIPES_EXPECTED" <<<"$PROBE_LINES" \
        || fail "the recipes readout did not print the carried recipe contract: $PROBE_LINES"
fi
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/recipe-chat.png" || fail "ctl screenshot failed (recipe frame)"
[ -s "$SHOT_DIR/recipe-chat.png" ] || fail "the recipe frame was not written"
cmp -s "$SHOT_DIR/recipe-baseline.png" "$SHOT_DIR/recipe-chat.png" \
    && fail "the recipe frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/recipe-chat.png $(sha256sum "$SHOT_DIR/recipe-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/recipe-chat.png") B"
RECIPE_CHECK_OUTPUT=$(python3 "$PORT/tools/craft_check.py" "$SOCK" "$CTL" 2>&1) \
    || { echo "$RECIPE_CHECK_OUTPUT"; fail "recipe crafting/smelting failed"; }
echo "$RECIPE_CHECK_OUTPUT"
# The crafted redstone_honey_web (the chained honey_web recipe's result) sits
# in the inventory: open it for the frame the brief asks for and assert the
# open screen carries the crafted stack (a dead/other screen is a failure).
inv_open=$(ctl open-inventory 2>&1 | tr -d '\n')
echo "open-inventory: $inv_open"
ctl wait 5 >/dev/null
inv_screen=$(ctl screen 2>&1 | tr -d '\n')
inv_item=$(jq -c '[.slots[]? | select(.item == "the_bumblezone:redstone_honey_web") | {slot, item, count}]' <<<"$inv_screen" 2>/dev/null || echo "[]")
echo "inventory screen: $(jq -c '{screen, craft_size}' <<<"$inv_screen" 2>/dev/null || echo "$inv_screen")"
echo "inventory crafted stack: $inv_item"
[ "$inv_item" != "[]" ] \
    || fail "the crafted redstone_honey_web is not in the open inventory screen: $inv_screen"
ctl screenshot "$SHOT_DIR/recipe-inventory.png" || fail "ctl screenshot failed (recipe inventory frame)"
[ -s "$SHOT_DIR/recipe-inventory.png" ] || fail "the recipe inventory frame was not written"
cmp -s "$SHOT_DIR/recipe-baseline.png" "$SHOT_DIR/recipe-inventory.png" \
    && fail "the recipe inventory frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/recipe-inventory.png $(sha256sum "$SHOT_DIR/recipe-inventory.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/recipe-inventory.png") B"
ctl close >/dev/null 2>&1 || true
ctl wait 2 >/dev/null

say "the carried block-loot family: the readout and the break-and-drop checks"
# Of the jar's 13 carried blocks, 12 have a block loot table: 8 name only
# carried block items or vanilla items (authored 26.4 loot JSON in both data
# roots by tools/gen_loot_data.py), 4 name unported items and are recorded
# blocked(unported-item); pile_of_pollen_suspicious has no table and stays
# blocked(brushable-block-entity). The readout prints the compiled contract
# and the jar's three mineable tool tags; tools/loot_check.py then breaks each
# carried block in survival on the sky platform with the right tool and
# asserts the drop record, leaving the showcase drops in the inventory for the
# frame below.
ctl screenshot "$SHOT_DIR/loot-baseline.png" || fail "ctl screenshot failed (loot baseline)"
[ -s "$SHOT_DIR/loot-baseline.png" ] || fail "the loot baseline frame was not written"
probe_biome "$LOOT_PROBE" "the_bumblezone loot: 8 carried of 12 carried-block tables"
echo "probe $LOOT_PROBE"
echo "reply: $PROBE_LINES"
LOOT_LINES=$PROBE_LINES
if [ "$SELFTEST" != 1 ]; then
    grep -Fq "$LOOT_EXPECTED" <<<"$PROBE_LINES" \
        || fail "the loot readout did not print the carried loot contract: $PROBE_LINES"
fi
ctl wait 2 >/dev/null
ctl screenshot "$SHOT_DIR/loot-chat.png" || fail "ctl screenshot failed (loot frame)"
[ -s "$SHOT_DIR/loot-chat.png" ] || fail "the loot frame was not written"
cmp -s "$SHOT_DIR/loot-baseline.png" "$SHOT_DIR/loot-chat.png" \
    && fail "the loot frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/loot-chat.png $(sha256sum "$SHOT_DIR/loot-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/loot-chat.png") B"
LOOT_CHECK_OUTPUT=$(python3 "$PORT/tools/loot_check.py" "$SOCK" "$CTL" 2>&1) \
    || { echo "$LOOT_CHECK_OUTPUT"; fail "loot break-and-drop checks failed"; }
echo "$LOOT_CHECK_OUTPUT"
# The showcase breaks (beehive_beeswax and a silk-touch
# filled_porous_honeycomb_block) sit in the inventory: open it for the frame
# the brief asks for and assert the open screen carries both stacks.
inv_open=$(ctl open-inventory 2>&1 | tr -d '\n')
echo "open-inventory: $inv_open"
ctl wait 5 >/dev/null
inv_screen=$(ctl screen 2>&1 | tr -d '\n')
inv_item=$(jq -c '[.slots[]? | select(.item == "the_bumblezone:beehive_beeswax" or .item == "the_bumblezone:filled_porous_honeycomb_block") | {slot, item, count}]' <<<"$inv_screen" 2>/dev/null || echo "[]")
echo "inventory screen: $(jq -c '{screen, craft_size}' <<<"$inv_screen" 2>/dev/null || echo "$inv_screen")"
echo "inventory loot stacks: $inv_item"
if ! grep -q 'the_bumblezone:beehive_beeswax' <<<"$inv_item" \
    || ! grep -q 'the_bumblezone:filled_porous_honeycomb_block' <<<"$inv_item"; then
    fail "the dropped loot stacks are not in the open inventory screen: $inv_screen"
fi
ctl screenshot "$SHOT_DIR/loot-inventory.png" || fail "ctl screenshot failed (loot inventory frame)"
[ -s "$SHOT_DIR/loot-inventory.png" ] || fail "the loot inventory frame was not written"
cmp -s "$SHOT_DIR/loot-baseline.png" "$SHOT_DIR/loot-inventory.png" \
    && fail "the loot inventory frame is identical to its baseline (nothing drawn)"
echo "frame: $SHOT_DIR/loot-inventory.png $(sha256sum "$SHOT_DIR/loot-inventory.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/loot-inventory.png") B"
ctl close >/dev/null 2>&1 || true
ctl wait 2 >/dev/null

# Differential control, inside this run: the same probes on the Nightly
# without the package. It must answer Unknown or incomplete command.
if [ "$SELFTEST" != 1 ] && [ -n "$CONTROL_GAME" ] && [ -x "$CONTROL_GAME" ]; then
    say "control: the unmodded game refuses the mod readouts"
    MOD_SOCK=$SOCK
    CSCRATCH=$(mktemp -d "$E2E_TMP/the_bumblezone-control.XXXXXX")
    export HORIZON_HOME=$CSCRATCH/game
    export HORIZON_LAUNCHER_HOME=$CSCRATCH/launcher
    export XDG_DATA_HOME=$CSCRATCH/data
    export XDG_CONFIG_HOME=$CSCRATCH/config
    SOCK=$E2E_TMP/the_bumblezone-control-$$.sock
    mkdir -p "$CSCRATCH" "$XDG_CONFIG_HOME"
    rm -f "$SOCK"
    if ! "$CTL" --socket "$SOCK" launch \
        --game "$CONTROL_GAME" --world BumblezoneControlE2E --seed 20261105 --creative --offscreen --wait \
        --resources "$RES" --game-dir "$CSCRATCH/game" \
        > "$CSCRATCH/launch.json" 2> "$CSCRATCH/launch.err"; then
        echo "control launch reply: $(cat "$CSCRATCH/launch.json" 2>/dev/null)" >&2
        tail -25 "$CSCRATCH/game/logs/latest.log" >&2 || true
        fail "the control game did not launch"
    fi
    ctl wait-ready 180 >/dev/null || fail "the control game did not become ready"
    control_dim=$(ctl command "execute in $DIMENSION run say BZ_CONTROL" 2>&1 | tr -d '\n')
    echo "control dimension: $control_dim"
    grep -qi "unknown dimension" <<<"$control_dim" \
        || fail "control: the unmodded game accepted the BZ dimension: $control_dim"
    control_wax=$(ctl command "execute in $DIMENSION if block $DECO_X 0 $DECO_Z the_bumblezone:beehive_beeswax run say BZ_WAX_CONTROL" 2>&1 | tr -d '\n')
    echo "control decoration floor: $control_wax"
    # The unmodded game refuses the probe on its unknown block id (the argument
    # is parsed before the dimension), so either refusal proves the control.
    grep -Eqi "unknown dimension|unknown block type" <<<"$control_wax" \
        || fail "control: the unmodded game accepted the BZ wax probe: $control_wax"
    # The reply echoes the refused command (it contains the marker text), so the
    # executed-say form `] BZ_WAX_CONTROL` is what must be absent.
    if grep -q '] BZ_WAX_CONTROL' <<<"$control_wax"; then
        fail "control: the unmodded game ran the BZ wax probe: $control_wax"
    fi
    control_carvable=$(ctl command "execute in $DIMENSION if block $WAXROADS_BX $WAXROADS_BY $WAXROADS_BZ the_bumblezone:carvable_wax[carving=bricks] run say BZ_WAXROADS_CONTROL" 2>&1 | tr -d '\n')
    echo "control carvable wax probe: $control_carvable"
    grep -Eqi "unknown dimension|unknown block type" <<<"$control_carvable" \
        || fail "control: the unmodded game accepted the carvable_wax probe: $control_carvable"
    if grep -q '] BZ_WAXROADS_CONTROL' <<<"$control_carvable"; then
        fail "control: the unmodded game ran the carvable_wax probe: $control_carvable"
    fi
    control_glister=$(ctl command "execute in $DIMENSION if block $GLISTER_BX $GLISTER_BY $GLISTER_BZ the_bumblezone:glistering_honey_crystal run say BZ_GLISTER_CONTROL" 2>&1 | tr -d '\n')
    echo "control glistering probe: $control_glister"
    grep -Eqi "unknown dimension|unknown block type" <<<"$control_glister" \
        || fail "control: the unmodded game accepted the glistering_honey_crystal probe: $control_glister"
    if grep -q '] BZ_GLISTER_CONTROL' <<<"$control_glister"; then
        fail "control: the unmodded game ran the glistering_honey_crystal probe: $control_glister"
    fi
    control_waxstone=$(ctl command "execute in $DIMENSION if block $WAXSTONE_SX $WAXSTONE_SY $WAXSTONE_SZ the_bumblezone:sugar_infused_stone run say BZ_WAXSTONE_CONTROL" 2>&1 | tr -d '\n')
    echo "control sugar stone probe: $control_waxstone"
    grep -Fq "Unknown block type 'the_bumblezone:sugar_infused_stone'" <<<"$control_waxstone" \
        || fail "control: the unmodded game accepted the sugar_infused_stone probe: $control_waxstone"
    if grep -q '] BZ_WAXSTONE_CONTROL' <<<"$control_waxstone"; then
        fail "control: the unmodded game ran the sugar_infused_stone probe: $control_waxstone"
    fi
    control_pollen=$(ctl command "execute in $DIMENSION if block $POLLEN_8X $POLLEN_8Y $POLLEN_8Z the_bumblezone:pile_of_pollen[layers=8] run say BZ_POLLEN_CONTROL" 2>&1 | tr -d '\n')
    echo "control pollen probe: $control_pollen"
    grep -Fq "Unknown block type 'the_bumblezone:pile_of_pollen'" <<<"$control_pollen" \
        || fail "control: the unmodded game accepted the pile_of_pollen probe: $control_pollen"
    if grep -q '] BZ_POLLEN_CONTROL' <<<"$control_pollen"; then
        fail "control: the unmodded game ran the pile_of_pollen probe: $control_pollen"
    fi
    control_cave=$(ctl command "execute in $DIMENSION if block $POLLEN_CAVE_CX $POLLEN_CAVE_CY $POLLEN_CAVE_CZ minecraft:cave_air run say BZ_POLLEN_CAVE_CONTROL" 2>&1 | tr -d '\n')
    echo "control pollen cave probe: $control_cave"
    grep -qi "unknown dimension" <<<"$control_cave" \
        || fail "control: the unmodded game accepted the BZ dimension for the cave probe: $control_cave"
    if grep -q '] BZ_POLLEN_CAVE_CONTROL' <<<"$control_cave"; then
        fail "control: the unmodded game ran the cave probe: $control_cave"
    fi
    control_web=$(ctl command "execute in $DIMENSION if block $WEB_WALL_CX $WEB_WALL_CY $WEB_WALL_CZ the_bumblezone:honey_web[northsouth=true] run say BZ_WEB_WALL_CONTROL" 2>&1 | tr -d '\n')
    echo "control web wall probe: $control_web"
    grep -Eqi "unknown dimension|unknown block type" <<<"$control_web" \
        || fail "control: the unmodded game accepted the honey_web probe: $control_web"
    if grep -q '] BZ_WEB_WALL_CONTROL' <<<"$control_web"; then
        fail "control: the unmodded game ran the honey_web probe: $control_web"
    fi
    control_sticky=$(ctl command "execute in $DIMENSION if block $STICKY_RESIDUE_SX $STICKY_RESIDUE_SY $STICKY_RESIDUE_SZ the_bumblezone:sticky_honey_residue[up=true] run say BZ_STICKY_RESIDUE_CONTROL" 2>&1 | tr -d '\n')
    echo "control sticky residue probe: $control_sticky"
    grep -Eqi "unknown dimension|unknown block type" <<<"$control_sticky" \
        || fail "control: the unmodded game accepted the sticky_honey_residue probe: $control_sticky"
    if grep -q '] BZ_STICKY_RESIDUE_CONTROL' <<<"$control_sticky"; then
        fail "control: the unmodded game ran the sticky_honey_residue probe: $control_sticky"
    fi
    control_web_ceiling=$(ctl command "execute in $DIMENSION if block $WEB_CEILING_RX $WEB_CEILING_RY $WEB_CEILING_RZ the_bumblezone:redstone_honey_web[eastwest=true] run say BZ_WEB_CEILING_CONTROL" 2>&1 | tr -d '\n')
    echo "control web ceiling probe: $control_web_ceiling"
    grep -Eqi "unknown dimension|unknown block type" <<<"$control_web_ceiling" \
        || fail "control: the unmodded game accepted the redstone_honey_web probe: $control_web_ceiling"
    if grep -q '] BZ_WEB_CEILING_CONTROL' <<<"$control_web_ceiling"; then
        fail "control: the unmodded game ran the redstone_honey_web probe: $control_web_ceiling"
    fi
    control_web_bridge=$(ctl command "execute in $DIMENSION if block $WEB_BRIDGE_BX $WEB_BRIDGE_BY $WEB_BRIDGE_BZ the_bumblezone:honey_web[eastwest=true] run say BZ_WEB_BRIDGE_CONTROL" 2>&1 | tr -d '\n')
    echo "control web bridge probe: $control_web_bridge"
    grep -Eqi "unknown dimension|unknown block type" <<<"$control_web_bridge" \
        || fail "control: the unmodded game accepted the honey_web bridge probe: $control_web_bridge"
    if grep -q '] BZ_WEB_BRIDGE_CONTROL' <<<"$control_web_bridge"; then
        fail "control: the unmodded game ran the honey_web bridge probe: $control_web_bridge"
    fi
    control_honey_crystal=$(ctl command "execute in $DIMENSION if block $HONEY_CRYSTAL_X $HONEY_CRYSTAL_Y $HONEY_CRYSTAL_Z the_bumblezone:honey_crystal[facing=down] run say BZ_HONEY_CRYSTAL_CONTROL" 2>&1 | tr -d '\n')
    echo "control honey crystal probe: $control_honey_crystal"
    grep -Eqi "unknown dimension|unknown block type" <<<"$control_honey_crystal" \
        || fail "control: the unmodded game accepted the honey_crystal probe: $control_honey_crystal"
    if grep -q '] BZ_HONEY_CRYSTAL_CONTROL' <<<"$control_honey_crystal"; then
        fail "control: the unmodded game ran the honey_crystal probe: $control_honey_crystal"
    fi
    control_give=$(ctl give the_bumblezone:sticky_honey_residue 1 2>&1 | tr -d '\n')
    echo "control give the_bumblezone:sticky_honey_residue: $control_give"
    grep -qi "unknown item" <<<"$control_give" \
        || fail "control: the unmodded game gave the_bumblezone:sticky_honey_residue: $control_give"
    control_give_beeswax=$(ctl give the_bumblezone:beehive_beeswax 1 2>&1 | tr -d '\n')
    echo "control give the_bumblezone:beehive_beeswax: $control_give_beeswax"
    grep -qi "unknown item" <<<"$control_give_beeswax" \
        || fail "control: the unmodded game gave the_bumblezone:beehive_beeswax: $control_give_beeswax"
    ctl chat "$BIOME_PROBE" >/dev/null
    ctl chat "/the_bumblezone biome-decoded the_bumblezone:floral_meadow" >/dev/null
    ctl chat "$SD_PROBE" >/dev/null
    ctl chat "$TAG_PROBE" >/dev/null
    ctl chat "/the_bumblezone structure the_bumblezone:hive_temple" >/dev/null
    # Five chat probes: each refusal is two chat lines ("Unknown or incomplete
    # command. See below for error" + the underlined echo), so ten lines is the
    # whole window `ctl messages 10` returns; a sixth probe would push the first
    # refusal out. The ship is covered by the place refusal below.
    control_lines=""
    for i in $(seq 1 40); do
        control_lines=$(ctl messages 10 | jq -r '.chat[]?')
        if [ "$(grep -ci 'Unknown or incomplete command' <<<"$control_lines")" -ge 5 ]; then break; fi
        ctl wait 2 >/dev/null
    done
    echo "control reply: $control_lines"
    control_place=$(ctl command "place structure the_bumblezone:hive_temple 8 8 8" 2>&1 | tr -d '\n')
    echo "control place structure: $control_place"
    # ee172b7 (26.4.1) says "Can't find element '...' of type
    # 'minecraft:worldgen/structure'" where 26.3 said "There is no structure
    # with type"; accept either refusal spelling, and never a `] ...` say echo.
    control_refused_structure() { # <reply> <label>
        grep -Eq "There is no structure with type|Can't find element .* of type 'minecraft:worldgen/structure'" <<<"$1" \
            || fail "control: the unmodded game accepted the mod $2: $1"
        if grep -q '] BZ_CONTROL_' <<<"$1"; then
            fail "control: the unmodded game ran the mod $2 probe: $1"
        fi
    }
    control_refused_structure "$control_place" "structure"
    control_ship=$(ctl command "place structure the_bumblezone:pirate_ship 40 8 40" 2>&1 | tr -d '\n')
    echo "control place ship: $control_ship"
    control_refused_structure "$control_ship" "ship"
    control_maze=$(ctl command "place structure the_bumblezone:cell_maze 8 8 8" 2>&1 | tr -d '\n')
    echo "control place maze: $control_maze"
    control_refused_structure "$control_maze" "maze"
    control_sanctum=$(ctl command "place structure the_bumblezone:sempiternal_sanctum_blue 8 8 8" 2>&1 | tr -d '\n')
    echo "control place sanctum: $control_sanctum"
    control_refused_structure "$control_sanctum" "sanctum"
    control_tree=$(ctl command "place structure the_bumblezone:cherry_veteran_tree 8 8 8" 2>&1 | tr -d '\n')
    echo "control place tree: $control_tree"
    control_refused_structure "$control_tree" "tree"
    control_hoops=$(ctl command "place structure the_bumblezone:ancient_hoops 8 8 8" 2>&1 | tr -d '\n')
    echo "control place hoops: $control_hoops"
    control_refused_structure "$control_hoops" "hoops"
    control_wax=$(ctl command "place feature the_bumblezone:beehive_beeswax_boundaries 8 0 8" 2>&1 | tr -d '\n')
    echo "control place feature: $control_wax"
    grep -Eqi "unknown|can't find element" <<<"$control_wax" \
        || fail "control: the unmodded game accepted the mod feature: $control_wax"
    ctl quit >/dev/null 2>&1 || true
    rm -rf "$CSCRATCH" || true
    rm -f "$SOCK"
    SOCK=$MOD_SOCK
    [ "$(grep -ci 'Unknown or incomplete command' <<<"$control_lines")" -ge 5 ] \
        || fail "control: the unmodded game accepted a mod readout: $control_lines"
else
    [ "$SELFTEST" != 1 ] && echo "control: CONTROL_GAME not set; control leg skipped"
fi

if [ "$SELFTEST" = 1 ]; then
    # Inverted claims: the probed cell is a vanilla stand-in and the feature
    # list is empty. Both are false for this package, so this leg must fail.
    if grep -q 'biome minecraft:plains' <<<"$biome_lines"; then
        fail "SELFTEST: the probed cell named minecraft:plains (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the probed cell named a mod biome, not minecraft:plains"
    if grep -q 'features: 0 entries' <<<"$feature_lines"; then
        fail "SELFTEST: the feature readout was empty (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the feature readout named entries, not an empty list"
    # The carried-feature leg's inverted claims: nothing was carried and the
    # placed feature wrote nothing. Both are false for this package.
    if ! grep -q 'carried the_bumblezone:beehive_beeswax_boundaries' <<<"$feature_lines"; then
        fail "SELFTEST: the feature readout carried nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the readout carried a placed id, not an empty list"
    if grep -q 'BZ_WAX_FLOOR' <<<"$wax_floor_probe"; then
        echo "SELFTEST: the placed feature wrote its wax, not nothing"
    else
        fail "SELFTEST: the placed feature wrote nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The decoration leg's inverted claim: the decorated cell is plain honeycomb
    # (the placed feature never ran during generation). False for this package.
    if grep -q BZ_WAX_PLAIN <<<"$deco_plain"; then
        fail "SELFTEST: the decorated cell was plain honeycomb (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the decorated cell was wax, not plain honeycomb"
    # The thinned-rows leg's inverted claim: every thinned row is all wax (no
    # per-row thinning). False for this package: the four rows are thinned
    # (0/1 masks, never all 1s), so this leg must fail.
    if [ "$THIN_Z8_5_GOT" = "1111111111111111" ] || [ "$THIN_Z8_6_GOT" = "1111111111111111" ] \
        || [ "$THIN_Z8_250_GOT" = "1111111111111111" ] || [ "$THIN_Z8_251_GOT" = "1111111111111111" ]; then
        fail "SELFTEST: the thinned rows were all wax (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the thinned rows were thinned, not all wax (y5 $THIN_Z8_5_GOT y6 $THIN_Z8_6_GOT y250 $THIN_Z8_250_GOT y251 $THIN_Z8_251_GOT)"
    # The second origin's inverted claim: all four thinned rows at chunk
    # (232,232) are all wax (no thinning). False for this package.
    if [ "$CHUNK2_Z8_5_GOT" = "1111111111111111" ] || [ "$CHUNK2_Z8_6_GOT" = "1111111111111111" ] \
        || [ "$CHUNK2_Z8_250_GOT" = "1111111111111111" ] || [ "$CHUNK2_Z8_251_GOT" = "1111111111111111" ]; then
        fail "SELFTEST: the chunk2 thinned rows were all wax (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the chunk2 thinned rows were thinned, not all wax (y5 $CHUNK2_Z8_5_GOT y6 $CHUNK2_Z8_6_GOT y250 $CHUNK2_Z8_250_GOT y251 $CHUNK2_Z8_251_GOT)"
    # The third origin's inverted claim: all four thinned rows at chunk
    # (248,216) are all wax (no thinning). False for this package: y 6, 250
    # and 251 are thinned (y 5 happens to be all wax under the 0.1.24 seed).
    if [ "$CHUNK3_Z8_5_GOT" = "1111111111111111" ] && [ "$CHUNK3_Z8_6_GOT" = "1111111111111111" ] \
        && [ "$CHUNK3_Z8_250_GOT" = "1111111111111111" ] && [ "$CHUNK3_Z8_251_GOT" = "1111111111111111" ]; then
        fail "SELFTEST: the chunk3 thinned rows were all wax (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the chunk3 thinned rows were thinned, not all wax (y5 $CHUNK3_Z8_5_GOT y6 $CHUNK3_Z8_6_GOT y250 $CHUNK3_Z8_250_GOT y251 $CHUNK3_Z8_251_GOT)"
    if grep -q 'biome: temperature=0.5 downfall=0.5' <<<"$biome_attr_lines"; then
        fail "SELFTEST: the biome readout printed the decoder defaults (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the biome readout named the jar's climate, not the decoder defaults"
    # The per-biome leg's inverted claim: every biome uses the majority palette
    # (sky 16759808, foliage 7593531 / grass 7600187). It is false for
    # crystal_canyon and floral_meadow, so this leg must fail.
    if grep -q "crystal_canyon biome: .*sky=$MAJORITY_SKY" <<<"$CC_LINES"; then
        fail "SELFTEST: crystal_canyon printed the majority sky (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: crystal_canyon printed its own sky, not the majority one"
    if grep -q "floral_meadow biome: .*$MAJORITY_PALETTE" <<<"$FM_LINES"; then
        fail "SELFTEST: floral_meadow printed the majority palette (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: floral_meadow printed its own foliage/grass, not the majority palette"
    # The decoded-view leg's inverted claim: the game's decoder printed its
    # defaults (temperature 0.5) instead of the authored JSON. It is false for
    # this package, so this leg must fail.
    if grep -q 'decoded: temperature=0.5 downfall=0.5' <<<"$DECODED_LINES"; then
        fail "SELFTEST: the decoded readout printed the decoder defaults (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the decoded readout named the game's decoded values, not the decoder defaults"
    # The decoded-spawner leg's inverted claim: the decoded table is empty (a
    # vanilla list with no spawns). It is false for this package, so this leg
    # must fail.
    if ! grep -q 'weight=[1-9]' <<<"$SD_LINES"; then
        fail "SELFTEST: the decoded spawner table was empty (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the decoded spawner table named entries, not an empty vanilla list"
    # The biome-tag leg's inverted claim: every membership is false (the tags
    # are empty). It is false for #the_bumblezone:the_bumblezone, so this leg
    # must fail.
    if ! grep -q ': true' <<<"$TAG_LINES"; then
        fail "SELFTEST: every tag membership was false (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the tag readout named a membership, not an empty tag"
    # The structure leg's inverted claims: the carried structure id is unknown
    # and the temple places nothing. Both are false for this package.
    if grep -q 'Generated structure' <<<"$place_reply"; then
        echo "SELFTEST: the structure id was registered, not unknown"
    else
        fail "SELFTEST: the structure id was unknown (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if [ -n "$temple_y" ]; then
        echo "SELFTEST: the temple placed blocks, not nothing"
    else
        fail "SELFTEST: the temple placed nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The ship leg's inverted claim: the ship id is unknown. It is false for
    # this package (the ship leg above already checks the placed blocks).
    if grep -q 'Generated structure' <<<"$ship_place"; then
        echo "SELFTEST: the ship id was registered, not unknown"
    else
        fail "SELFTEST: the ship id was unknown (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The cell-maze leg's inverted claims: the maze id is unknown and it placed
    # nothing. Both are false for this package.
    if grep -q 'Generated structure' <<<"$maze_place"; then
        echo "SELFTEST: the maze id was registered, not unknown"
    else
        fail "SELFTEST: the maze id was unknown (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if [ -n "$maze_wall" ]; then
        echo "SELFTEST: the maze placed blocks, not nothing"
    else
        fail "SELFTEST: the maze placed nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The three new layout families' inverted claims: each id is unknown and
    # placed nothing. Both are false for this package.
    if grep -q 'Generated structure' <<<"$sanctum_place"; then
        echo "SELFTEST: the tower id was registered, not unknown"
    else
        fail "SELFTEST: the tower id was unknown (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if [ -n "$sanctum_state" ]; then
        echo "SELFTEST: the tower placed blocks, not nothing"
    else
        fail "SELFTEST: the tower placed nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q 'Generated structure' <<<"$tree_place"; then
        echo "SELFTEST: the grove id was registered, not unknown"
    else
        fail "SELFTEST: the grove id was unknown (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if [ -n "$tree_state" ]; then
        echo "SELFTEST: the grove placed blocks, not nothing"
    else
        fail "SELFTEST: the grove placed nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q 'Generated structure' <<<"$hoops_place"; then
        echo "SELFTEST: the arena id was registered, not unknown"
    else
        fail "SELFTEST: the arena id was unknown (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if [ -n "$hoops_state" ]; then
        echo "SELFTEST: the arena placed blocks, not nothing"
    else
        fail "SELFTEST: the arena placed nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The carvable_wax_roads leg's inverted claims: the feature's cell is air
    # and the differential cell was written as carvable_wax. Both are false
    # for this package (the feature wrote the bricks cell; the differential
    # grass_block stayed untouched).
    if grep -q '] BZ_WAXROADS_AIR' <<<"$waxroads_air"; then
        fail "SELFTEST: the wax roads cell was air (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the wax roads cell was carvable_wax, not air"
    if grep -q '] BZ_WAXROADS_DIFF_WAX' <<<"$waxroads_diff_wax"; then
        fail "SELFTEST: the differential cell was carvable_wax (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the differential cell stayed grass_block, not carvable_wax"
    # The glistering_honey_crystal_ceiling_bands leg's inverted claims: the
    # glistering cell is air and the differential porous ceiling cell was
    # written as glistering_honey_crystal. Both are false for this package.
    if grep -q '] BZ_GLISTER_CELL_AIR' <<<"$glister_cell_air"; then
        fail "SELFTEST: the glistering ceiling cell was air (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the glistering ceiling cell was glistering_honey_crystal, not air"
    if grep -q '] BZ_GLISTER_DIFF_X' <<<"$glister_diff_crystal"; then
        fail "SELFTEST: the differential ceiling cell was glistering_honey_crystal (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the differential plain honeycomb ceiling cell stayed honeycomb_block, not glistering_honey_crystal"
    # The wax_and_stone_surface_bands leg's inverted claims: the grate cell
    # was air and the none-band cell was written as carvable_wax. Both are
    # false for this package (the feature wrote the surface bands; the
    # none-band filled_porous cell stayed untouched).
    if ! grep -q '] BZ_WAXSTONE_GRATE' <<<"$waxstone_grate"; then
        fail "SELFTEST: the wax and stone grate cell was not carvable_wax (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the wax and stone grate cell was carvable_wax, not air"
    if grep -q '] BZ_WAXSTONE_NONE_WAX' <<<"$waxstone_none_wax"; then
        fail "SELFTEST: the none-band cell was carvable_wax (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the none-band filled_porous cell stayed untouched, not carvable_wax"
    # The layered_block_surface leg's inverted claims: the layer-8 cell is air
    # and the differential non-pollinated column was written as pile_of_pollen.
    # Both are false for this package (the feature wrote the pollen surface;
    # the differential column stayed air).
    if grep -q '] BZ_POLLEN_CELL_AIR' <<<"$pollen_cell_air"; then
        fail "SELFTEST: the pollen surface cell was air (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the pollen surface cell was pile_of_pollen, not air"
    if grep -q '] BZ_POLLEN_DIFF_PILE' <<<"$pollen_diff_pile"; then
        fail "SELFTEST: the differential column was pile_of_pollen (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the differential column stayed air, not pile_of_pollen"
    # The pollinated_caves leg's inverted claims: the carved cell is solid (not
    # cave_air) and the pile cell is not pile_of_pollen. Both are false for
    # this package (the feature carved cave_air and wrote pile_of_pollen).
    if grep -q '] BZ_POLLEN_CAVE' <<<"$pollen_cave"; then
        echo "SELFTEST: the carved cell was cave_air, not solid"
    else
        fail "SELFTEST: the carved cell was solid (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q '] BZ_POLLEN_CAVE_PILE' <<<"$pollen_cave_pile"; then
        echo "SELFTEST: the pile cell was pile_of_pollen, not solid"
    else
        fail "SELFTEST: the pile cell was not pile_of_pollen (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The web_wall leg's inverted claims: the honey cell is not honey_web and
    # the sticky cell is not sticky_honey_residue. Both are false for this
    # package (the feature wrote the honey web plane and the sticky residues).
    if grep -q '] BZ_WEB_WALL' <<<"$web_wall_cell"; then
        echo "SELFTEST: the web wall cell was honey_web, not air"
    else
        fail "SELFTEST: the web wall cell was not honey_web (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q '] BZ_WEB_WALL_STICKY' <<<"$web_wall_sticky"; then
        echo "SELFTEST: the sticky cell was sticky_honey_residue, not air"
    else
        fail "SELFTEST: the sticky cell was not sticky_honey_residue (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The sticky_honey_residue_feature leg's inverted claims: the step-6 cell
    # is not sticky_honey_residue and the differential cell was written as
    # sticky_honey_residue. Both are false for this package (the feature wrote
    # the sticky cell; the differential cell stayed air).
    if grep -q '] BZ_STICKY_RESIDUE' <<<"$sticky_residue_cell"; then
        echo "SELFTEST: the sticky residue cell was sticky_honey_residue, not air"
    else
        fail "SELFTEST: the sticky residue cell was not sticky_honey_residue (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q '] BZ_STICKY_RESIDUE_DIFF' <<<"$sticky_residue_diff"; then
        fail "SELFTEST: the differential cell was sticky_honey_residue (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the differential cell stayed air, not sticky_honey_residue"
    # The web_ceiling leg's inverted claims: the redstone cell is not
    # redstone_honey_web, the honey tail is not honey_web and the differential
    # cell was written as redstone_honey_web. All false for this package.
    if grep -q '] BZ_WEB_CEILING' <<<"$web_ceiling_cell"; then
        echo "SELFTEST: the web ceiling cell was redstone_honey_web, not air"
    else
        fail "SELFTEST: the web ceiling cell was not redstone_honey_web (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q '] BZ_WEB_CEILING_HONEY' <<<"$web_ceiling_honey"; then
        echo "SELFTEST: the web ceiling tail cell was honey_web, not air"
    else
        fail "SELFTEST: the web ceiling tail cell was not honey_web (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q '] BZ_WEB_CEILING_DIFF' <<<"$web_ceiling_diff"; then
        fail "SELFTEST: the differential cell was redstone_honey_web (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the differential cell stayed air, not redstone_honey_web"
    # The web_bridge leg's inverted claims: the bridge cell is not honey_web,
    # the origin was written as honey_web and the differential cell was
    # written as honey_web. All false for this package (the feature wrote the
    # bridge cells; the origin and differential cell stayed air).
    if grep -q '] BZ_WEB_BRIDGE' <<<"$web_bridge_cell"; then
        echo "SELFTEST: the web bridge cell was honey_web, not air"
    else
        fail "SELFTEST: the web bridge cell was not honey_web (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q '] BZ_WEB_BRIDGE_ORIGIN_WEB' <<<"$web_bridge_origin_web"; then
        fail "SELFTEST: the web bridge origin was honey_web (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the web bridge origin stayed air, not honey_web"
    if grep -q '] BZ_WEB_BRIDGE_DIFF' <<<"$web_bridge_diff"; then
        fail "SELFTEST: the differential cell was honey_web (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the differential cell stayed air, not honey_web"
    if grep -q 'carried the_bumblezone:web_bridge_lower (step 5)' <<<"$WEB_BRIDGE_HIVE_PILLAR_REPLY"; then
        echo "SELFTEST: the hive_pillar readout carried web_bridge_lower in step 5"
    else
        fail "SELFTEST: the hive_pillar readout lacked web_bridge_lower (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The honey_crystals_feature leg's inverted claims: the crystal cell is not
    # honey_crystal, the differential cell was written as honey_crystal and the
    # crystal_canyon readout lacked honey_crystals_super_common. All false for
    # this package (the feature placed the crystal; the differential cell stayed
    # cave_air; the readout names both crystal_canyon variants).
    if grep -q '] BZ_HONEY_CRYSTAL' <<<"$honey_crystal_cell"; then
        echo "SELFTEST: the honey crystal cell was honey_crystal, not air"
    else
        fail "SELFTEST: the honey crystal cell was not honey_crystal (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q '] BZ_HONEY_CRYSTAL_DIFF' <<<"$honey_crystal_diff"; then
        fail "SELFTEST: the differential cell was honey_crystal (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the differential cell stayed cave_air, not honey_crystal"
    if grep -q 'carried the_bumblezone:honey_crystals_super_common (step 6)' <<<"$HONEY_CRYSTAL_CRYSTAL_REPLY"; then
        echo "SELFTEST: the crystal_canyon readout carried honey_crystals_super_common in step 6"
    else
        fail "SELFTEST: the crystal_canyon readout lacked honey_crystals_super_common (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The carried recipe family's inverted claims: the recipes readout names
    # no carried recipe, and the crafting table's honey_web result was not
    # honey_web. Both are false for this package (the readout prints 10
    # carried of 181; the table returned the_bumblezone:honey_web x1).
    if grep -q 'the_bumblezone recipes: 10 carried of 181' <<<"$RECIPE_LINES"; then
        echo "SELFTEST: the recipes readout named 10 carried recipes, not none"
    else
        fail "SELFTEST: the recipes readout named no carried recipe (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q 'honey_web: result .*"item": "the_bumblezone:honey_web"' <<<"$RECIPE_CHECK_OUTPUT"; then
        echo "SELFTEST: the honey_web recipe result was honey_web, not empty"
    else
        fail "SELFTEST: the honey_web recipe result was not honey_web (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The carried block-loot family's inverted claims: the loot readout names
    # no carried table, the beehive_beeswax break dropped nothing, and the
    # filled_porous_honeycomb_block silk-touch break did not give its own
    # block. All false for this package (the readout prints 8 carried of 12;
    # the break dropped beehive_beeswax x1; silk touch gave
    # filled_porous_honeycomb_block x1).
    if grep -q 'the_bumblezone loot: 8 carried of 12 carried-block tables' <<<"$LOOT_LINES"; then
        echo "SELFTEST: the loot readout named 8 carried loot tables, not none"
    else
        fail "SELFTEST: the loot readout named no carried loot table (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q 'beehive_beeswax pickaxe: .*drops {"the_bumblezone:beehive_beeswax": 1}' <<<"$LOOT_CHECK_OUTPUT"; then
        echo "SELFTEST: the beehive_beeswax break dropped beehive_beeswax, not nothing"
    else
        fail "SELFTEST: the beehive_beeswax break dropped nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if grep -q 'filled_porous silk touch: .*drops {"the_bumblezone:filled_porous_honeycomb_block": 1}' <<<"$LOOT_CHECK_OUTPUT"; then
        echo "SELFTEST: the silk-touch filled_porous_honeycomb_block break gave the block, not the non-silk drops"
    else
        fail "SELFTEST: the silk-touch filled_porous_honeycomb_block break gave no block (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The biome function's inverted claim: the term is zero, so the moved
    # column keeps the noise-only floor top 40. It is false for this package.
    if [ "$(jq -r '[.blocks[][1]] | max' <<<"$moved_floor_server")" = 40 ]; then
        fail "SELFTEST: the biome term left the floor at the noise-only 40 (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the biome term moved the floor off the noise-only 40"
    # The solid column's inverted claim: the positive term still leaves air.
    # It is false for this package.
    if [ "$(jq -r '.counts["minecraft:honeycomb_block"] // 0' <<<"$solid_server")" -eq 0 ]; then
        fail "SELFTEST: the positive biome term left the column air (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the positive biome term filled the column, not air"
    # The [0,30..60,0] column's inverted claim: pollinated_caves left it
    # untouched (no cave_air carve). False for this package.
    if grep -q '] BZ_CAVE0_AIR' <<<"$cave0_air_probe"; then
        echo "SELFTEST: the [0,30..60,0] column carried the pollinated_caves carve, not an untouched fill"
    else
        fail "SELFTEST: the [0,30..60,0] column was untouched by pollinated_caves (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    # The kept column's inverted claim: the small term moves it anyway. It is
    # false for this package.
    if [ "$(jq -r '[.blocks[][1]] | max' <<<"$kept_floor_server")" != 41 ]; then
        fail "SELFTEST: the small term moved the kept column (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    echo "SELFTEST: the small term left the kept column at the noise-only 41"
    fail "SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)"
fi

echo "PASS: the modded game registers $DIMENSION, $GENERATOR, $BIOME_SOURCE, the probed cell names a mod biome, the spawner/feature/biome/decoded/tag readouts print the jar's values, the structure types place their regenerated layouts (temple, ship, cave room, maze, tower, grove, arena), the decorated hive_pillar chunk's thinned boundary rows match the wax oracle, the decorated floral_meadow chunk's carvable_wax_roads bands match the wax-roads oracle, the decorated floral_meadow chunk's web_bridge honey_web span matches the web-bridge oracle, the decorated bumbling_beepartments chunk's glistering_honey_crystal ceiling band matches the glister oracle, the decorated howling_constructs chunk's wax_and_stone_surface_bands surface bands match the wax-stone oracle, the decorated pollinated_fields chunk's layered_block_surface pollen piles match the layered-surface oracle, the decorated pollinated_fields chunk's pollinated_caves carved and shell cells match the pollinated-caves oracle, the decorated pollinated_fields chunk's web_wall honey web plane and sticky honey residues match the web-wall oracle, the decorated bumbling_beepartments chunk's web_ceiling redstone and honey web strip matches the web-ceiling oracle, the decorated pollinated_fields chunk's step-6 sticky_honey_residue_feature residues match the sticky-residue oracle, the decorated pollinated_fields chunk's step-6 honey_crystals_rare honey_crystal matches the honey-crystals oracle, the carried recipe family's readout names 10 carried of 181 with the four crafting recipes and six smelting recipes proved in a real crafting table and furnace, and the carried block-loot family's readout names 8 carried of 12 carried-block tables of 157 jar loot tables with the break-and-drop checks (self drops with the right tools, the filled_porous_honeycomb_block silk-touch differential, the empty pools, the blocked table not packed, and the dropped stacks in the open inventory)"
