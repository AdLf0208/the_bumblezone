#!/usr/bin/env bash
# In-game proof for The Bumblezone: the dimension, its two Java ids, the nine
# carried biomes, the spawner lists, the biome feature-step contract, the
# climate/effects/spawn-cost contract, the game's own decoded view of it
# (hive_pillar in full, then every one of the nine biomes' own palette and cost
# overlay) and the eight carried biome tags' membership as the game's tag
# tables answer it.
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

CAMPAIGN=${CAMPAIGN:-$PWD}
PORT=${PORT:-$CAMPAIGN}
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
BIOME_PROBE="/the_bumblezone biome the_bumblezone:hive_pillar"
BIOME_EXPECTED="the_bumblezone:hive_pillar biome: temperature=1.85 downfall=0.5 sky=16759808 fog=12638463 water=13429759 water_fog=12351267 foliage=7593531 grass=7600187"
SD_PROBE="/the_bumblezone spawners-decoded the_bumblezone:hive_pillar"
TAG_PROBE="/the_bumblezone biome-tag the_bumblezone:hive_pillar #the_bumblezone:the_bumblezone"
TAG_FALSE_PROBE="/the_bumblezone biome-tag the_bumblezone:bumbling_beepartments #the_bumblezone:pillars"
TAG_UNKNOWN_PROBE="/the_bumblezone biome-tag the_bumblezone:no_such_biome #the_bumblezone:the_bumblezone"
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
    reply=$(ctl command "execute in $DIMENSION if block 8 8 8 minecraft:air run say BZ_LOADED_$i" 2>&1 | tr -d '\n')
    if grep -q "BZ_LOADED_$i" <<<"$reply"; then ready=1; break; fi
    ctl wait 5 >/dev/null
done
[ "$ready" = 1 ] || fail "the $DIMENSION chunk at 8,8 never loaded"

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
grep -q 'the_bumblezone:hive_pillar features: 17 entries in steps 0,3,4,5,6,8; carvers 0; 17 placed ids -> 14 types (0 carried)' <<<"$feature_lines" \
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

say "the carried structure is registered and places its hive temple"
# The declaration joins the level's structure registry only if its JSON decoded
# and the registered Rust type answered it; the chunk of the start (0,0) is the
# one forceloaded above. `place structure` is vanilla's command path.
place_reply=$(ctl command "execute in $DIMENSION run place structure the_bumblezone:hive_temple 8 8 8" 2>&1 | tr -d '\n')
echo "place structure: $place_reply"
# The regenerated temple's first honeycomb block in the centre column is its
# floor; the scan finds the start height the type computed rather than assuming
# it (the air dimension clamps the jar's -8 start height to the level floor).
temple_y=""
for y in $(seq 0 80); do
    reply=$(ctl command "execute in $DIMENSION if block 6 $y 6 minecraft:honeycomb_block run say BZ_TEMPLE_$y" 2>&1 | tr -d '\n')
    if grep -q "BZ_TEMPLE_$y" <<<"$reply"; then temple_y=$y; break; fi
done
echo "temple floor y: ${temple_y:-none}"
if [ "$SELFTEST" != 1 ]; then
    grep -q 'Generated structure "the_bumblezone:hive_temple" at' <<<"$place_reply" \
        || fail "the carried structure did not place: $place_reply"
    [ -n "$temple_y" ] || fail "no temple block was found in the placed structure"
    wall_y=$((temple_y + 1))
    roof_y=$((temple_y + 4))
    reply=$(ctl command "execute in $DIMENSION if block 0 $wall_y 0 minecraft:honey_block run say BZ_WALL_OK" 2>&1 | tr -d '\n')
    echo "temple wall: $reply"
    grep -q BZ_WALL_OK <<<"$reply" || fail "the temple's honey wall is missing at 0 $wall_y 0: $reply"
    reply=$(ctl command "execute in $DIMENSION if block 0 $roof_y 0 minecraft:honey_block run say BZ_ROOF_OK" 2>&1 | tr -d '\n')
    echo "temple roof: $reply"
    grep -q BZ_ROOF_OK <<<"$reply" || fail "the temple's honey roof is missing at 0 $roof_y 0: $reply"
    reply=$(ctl command "execute in $DIMENSION if block 6 $wall_y 0 minecraft:air run say BZ_DOOR_OK" 2>&1 | tr -d '\n')
    echo "temple doorway: $reply"
    grep -q BZ_DOOR_OK <<<"$reply" || fail "the temple's doorway is not open at 6 $wall_y 0: $reply"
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

say "the structure readout is on screen (offscreen frame)"
ctl screenshot "$SHOT_DIR/structure-chat.png" || fail "ctl screenshot failed (structure frame)"
[ -s "$SHOT_DIR/structure-chat.png" ] || fail "the structure frame was not written"
cmp -s "$SHOT_DIR/tag-chat.png" "$SHOT_DIR/structure-chat.png" \
    && fail "the structure frame is identical to the tag frame (nothing drawn)"
echo "frame: $SHOT_DIR/structure-chat.png $(sha256sum "$SHOT_DIR/structure-chat.png" | cut -d' ' -f1) $(stat -c %s "$SHOT_DIR/structure-chat.png") B"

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
    ctl chat "$BIOME_PROBE" >/dev/null
    ctl chat "/the_bumblezone biome-decoded the_bumblezone:floral_meadow" >/dev/null
    ctl chat "$SD_PROBE" >/dev/null
    ctl chat "$TAG_PROBE" >/dev/null
    ctl chat "/the_bumblezone structure the_bumblezone:hive_temple" >/dev/null
    control_lines=""
    for i in $(seq 1 40); do
        control_lines=$(ctl messages 10 | jq -r '.chat[]?')
        if [ "$(grep -ci 'Unknown or incomplete command' <<<"$control_lines")" -ge 5 ]; then break; fi
        ctl wait 2 >/dev/null
    done
    echo "control reply: $control_lines"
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
    if grep -q 'Generated structure "the_bumblezone:hive_temple"' <<<"$place_reply"; then
        echo "SELFTEST: the structure id was registered, not unknown"
    else
        fail "SELFTEST: the structure id was unknown (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    if [ -n "$temple_y" ]; then
        echo "SELFTEST: the temple placed blocks, not nothing"
    else
        fail "SELFTEST: the temple placed nothing (the inverted claim held; unexpected) (selftest, must fail)"
    fi
    fail "SELFTEST: the inverted claims were false; the package answers real values (selftest, must fail)"
fi

echo "PASS: the modded game registers $DIMENSION, $GENERATOR, $BIOME_SOURCE, the probed cell names a mod biome, and the spawner/feature/biome/decoded/tag readouts print the jar's values"
