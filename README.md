# The Bumblezone — a Horizon 26.3 port

A clean-room Rust rewrite of *The Bumblezone* by **TelepathicGrunt**
(<https://github.com/TelepathicGrunt/Bumblezone>) for Horizon at pin
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` (mixins `e59da9094f0c2fdda6c627fe9eff22dec6a906f0`).

**Licence:** code LGPL-3.0-only (the jar's `LICENSE.txt` beats its `mods.toml` MIT
claim); assets All Rights Reserved. No upstream art is carried — every visual is
regenerated, and `tools/check_provenance.py` proves zero jar-derived bytes. The code
is published with its complete corresponding source under LGPL-3.0. See
[`LICENSE-NOTICE.md`](LICENSE-NOTICE.md).

## What this slice does (0.1.8)

Registers the jar's structure type and carries its `hive_temple` declaration.
`data/the_bumblezone/worldgen/structure/hive_temple.json` is authored from
`tools/structure_contract.json` values and keeps the jar's Java `type`
`the_bumblezone:generic_optimized_structure`: `src/lib.rs` registers a Rust
`StructureType` under the same id, and `data/the_bumblezone/tags/worldgen/biome/has_structure/hive_temple.json`
is the carried biome tag. `/the_bumblezone structure hive_temple` prints the
declaration and the game's tag row for the nine carried biomes.

The jar's 37x33x21 `.nbt` template is ARR art and is not carried (the port's
provenance gate forbids any jar byte), so the type builds this port's own 13x13
honey temple from the template's measured census: a honeycomb floor, honey
walls with a doorway, a honey roof, and one downward pillar under each
stained-glass marker with the jar's `pillar_processor` length ranges (16..=20
red, 4..=8 orange, 1..=2 yellow). The layout is pure Rust
(`runtime::hive_temple`), seeded from the start's random and saved with the
piece, and is proved in game by placing the structure and reading its blocks
back; the unmodded control knows no such structure, and an inverted
`SELFTEST=1` leg exits one.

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
still builds air, so decorated worldgen cannot be censused in this dimension
until the terrain-generator slice.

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
python3 tools/structure_contract.py --check  # structure declaration + template census + tag vs jar
python3 tools/gen_structure_data.py --check   # shipped structure_data.rs matches the contract
python3 tools/check_provenance.py --check  # zero jar-derived asset bytes
bash ports/tools/gh-slice.sh prepare the_bumblezone   # test branch + workflow
bash ports/tools/gh-slice.sh dispatch the_bumblezone  # hosted ladder + e2e
bash ports/tools/gh-slice.sh await the_bumblezone <run-id>
bash ports/tools/gh-slice.sh mirror the_bumblezone <run-id>  # logs + deployed .hmod
```
