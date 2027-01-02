#!/usr/bin/env python3
"""Craft and smelt this package's carried recipes in a real game.

Called by `tools/e2e.sh` with the open game's control socket. The crafting
table exposes the 3x3 grid as slots 100-108 (row-major) and the result as 200
(`ctl screen` `craft_size` 3); a slot click needs the rendered screen layout,
which is why the e2e launches `--offscreen`.

Phases (the ten carried recipes of `tools/recipe_contract.json`):

  A  `recipe give @s <id>` unlocks each of the ten recipe ids (the recipe
     manager loaded both data roots' authored 26.3 files);
  B  controls: 2 `the_bumblezone:sticky_honey_residue` in the honey_web
     column, `the_bumblezone:honey_web` + a stick (not redstone) and 8
     `the_bumblezone:beehive_beeswax` around a stick all leave the result
     empty (the pattern/ingredient assertions are live);
  C  `carvable_wax/from_honeycomb.json`: 9 `minecraft:honeycomb` craft 1
     `the_bumblezone:carvable_wax` (all consumed);
  D  `beehive_beeswax_to_bee_nest.json`: 8 `the_bumblezone:beehive_beeswax`
     around 1 `minecraft:honeycomb` craft 1 `minecraft:bee_nest` (all
     consumed);
  E  `honey_web.json` then `redstone_honey_web/from_honey_web.json` in the
     same open crafting table menu: 3 `the_bumblezone:sticky_honey_residue` in
     a vertical column craft 1 `the_bumblezone:honey_web` (all 3 consumed, grid
     empty, the crafted honey_web reaches the inventory), which with one
     `minecraft:redstone` shapeless crafts 1
     `the_bumblezone:redstone_honey_web` (both consumed); the crafted
     redstone_honey_web stays in the inventory for the e2e inventory frame;
  F  the six carried smelting recipes in a real furnace (slot 0 input, 1
     fuel, 2 output), each at its jar cookingtime: the input is still there
     and the output empty before the cookingtime, and the output stack has
     the exact count after it (`carvable_wax` from `beehive_beeswax` 160t,
     `minecraft:cobblestone` from `sugar_infused_cobblestone` 50t,
     `minecraft:stone` from `sugar_infused_stone` 50t,
     `sticky_honey_residue` x9 from `glistering_honey_crystal` 1000t, x6 from
     `minecraft:honey_block` 520t, x4 from `honey_crystal` 420t); a stick in
     the furnace produces nothing after 80 ticks (the control: the output
     assertion reads the recipe, not the clock).

The player is switched to survival for the crafting/furnace checks (a
creative shift-click on the result does not consume ingredients) on a fresh
stone platform in the Overworld sky at (0..8, 240, 0..8), above any terrain or
aquifer. Exits 1 with the observed result on the first mismatch.
"""

import json
import subprocess
import sys

GRID = {
    "tl": 100, "tm": 101, "tr": 102,
    "ml": 103, "mm": 104, "mr": 105,
    "bl": 106, "bm": 107, "br": 108,
}
ALL_NINE = [GRID[k] for k in ("tl", "tm", "tr", "ml", "mm", "mr", "bl", "bm", "br")]
RING = [cell for cell in ALL_NINE if cell != GRID["mm"]]
RESULT = 200
# The platform floats in the Overworld sky (floor y 240, air 241..245), above
# any terrain or aquifer: the first attempt at y 99 in chunk (0,0) flooded
# from the surrounding water and the survival player drowned mid-smelt.
PLATFORM_Y = 240
TABLE = (4, 241, 4)
FURNACE = (6, 241, 4)

RECIPE_IDS = [
    "the_bumblezone:beehive_beeswax_to_bee_nest",
    "the_bumblezone:carvable_wax/from_honeycomb",
    "the_bumblezone:carvable_wax/from_smelting_beehive_beeswax",
    "the_bumblezone:cobblestone_smelting_sugar_infused_cobblestone",
    "the_bumblezone:honey_web",
    "the_bumblezone:redstone_honey_web/from_honey_web",
    "the_bumblezone:sticky_honey_residue/from_smelting_glistering_honey_crystal",
    "the_bumblezone:sticky_honey_residue/from_smelting_honey_block",
    "the_bumblezone:sticky_honey_residue/from_smelting_honey_crystal",
    "the_bumblezone:stone_smelting_sugar_infused_stone",
]

# (jar path, input, output, output count, cookingtime)
SMELTS = [
    ("cobblestone_smelting_sugar_infused_cobblestone.json",
     "the_bumblezone:sugar_infused_cobblestone", "minecraft:cobblestone", 1, 50),
    ("stone_smelting_sugar_infused_stone.json",
     "the_bumblezone:sugar_infused_stone", "minecraft:stone", 1, 50),
    ("carvable_wax/from_smelting_beehive_beeswax.json",
     "the_bumblezone:beehive_beeswax", "the_bumblezone:carvable_wax", 1, 160),
    ("sticky_honey_residue/from_smelting_honey_crystal.json",
     "the_bumblezone:honey_crystal", "the_bumblezone:sticky_honey_residue", 4, 420),
    ("sticky_honey_residue/from_smelting_honey_block.json",
     "minecraft:honey_block", "the_bumblezone:sticky_honey_residue", 6, 520),
    ("sticky_honey_residue/from_smelting_glistering_honey_crystal.json",
     "the_bumblezone:glistering_honey_crystal", "the_bumblezone:sticky_honey_residue", 9, 1000),
]


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sock, ctl = sys.argv[1], sys.argv[2]

    def run(*args):
        out = subprocess.run([ctl, "--socket", sock, *args], text=True, capture_output=True)
        try:
            return json.loads(out.stdout)
        except json.JSONDecodeError:
            raise SystemExit(f"ctl {' '.join(args)}: {out.stdout}{out.stderr}")

    def wait(ticks: int = 4) -> None:
        run("wait", str(ticks))

    def slots() -> list:
        screen = run("screen")
        if "slots" not in screen:
            raise SystemExit(f"FAIL: no menu is open: {json.dumps(screen)[:300]}")
        return screen["slots"]

    def find(item: str) -> int:
        for slot in slots():
            if slot.get("item") == item and slot.get("count", 0) > 0:
                return slot["slot"]
        raise SystemExit(f"FAIL: the inventory holds no {item} for the grid")

    def result():
        for slot in slots():
            if slot["slot"] == RESULT and slot.get("item"):
                return slot
        return None

    def grid_empty() -> bool:
        return all(not s.get("item") for s in slots() if 100 <= s["slot"] <= 108)

    def count(item: str) -> int:
        return run("inventory").get("counts", {}).get(item, 0)

    def say(*lines: str) -> None:
        for line in lines:
            print(line)

    failures: list[str] = []

    def give(item: str, n: int) -> None:
        reply = run("give", item, str(n))
        if "unknown item" in json.dumps(reply).lower():
            raise SystemExit(f"FAIL: give {item} was refused: {json.dumps(reply)}")

    def prepare_platform() -> None:
        # The player stays creative until the platform is confirmed: a fill
        # racing the forceload leaves air and a survival player falls to their
        # death (measured in the 53279262652 SELFTEST leg).
        run("command", "gamemode creative @s")
        run("command", "execute in minecraft:overworld run forceload add 0 0")
        wait(10)
        ready = False
        for _ in range(20):
            run("command",
                f"execute in minecraft:overworld run fill 0 {PLATFORM_Y} 0 8 {PLATFORM_Y} 8 minecraft:stone")
            run("command",
                f"execute in minecraft:overworld run fill 0 {PLATFORM_Y + 1} 0 8 {PLATFORM_Y + 5} 8 minecraft:air")
            probe = run(
                "command",
                f"execute in minecraft:overworld if block 1 {PLATFORM_Y} 4 minecraft:stone "
                "run say BZ_PLATFORM_READY",
            )
            if "BZ_PLATFORM_READY" in json.dumps(probe):
                ready = True
                break
            wait(5)
        if not ready:
            raise SystemExit(
                f"FAIL: the overworld platform at (0..8,{PLATFORM_Y},0..8) never loaded"
            )
        run("command",
            f"execute in minecraft:overworld run tp @s 1.5 {PLATFORM_Y + 1} 4.5")
        wait(5)
        state = run("state")
        pos = (state.get("player") or {}).get("position") or [0, 0, 0]
        say(f"  platform stance: {json.dumps(pos)} screen {state.get('screen')!r}")
        if abs(pos[1] - (PLATFORM_Y + 1)) > 2 or state.get("screen") == "dead":
            raise SystemExit(f"FAIL: the player is not on the platform: {json.dumps(state)[:300]}")
        run("command", "gamemode survival @s")
        wait(2)

    def setup_craft(ingredients: list[tuple[str, int]]) -> None:
        tx, ty, tz = TABLE
        try:
            run("close")
        except SystemExit:
            pass
        wait(3)
        run("command", f"setblock {tx} {ty} {tz} minecraft:air")
        run("command", f"setblock {tx} {ty} {tz} minecraft:crafting_table")
        wait(2)
        run("command",
            f"execute in minecraft:overworld run tp @s 1.5 {PLATFORM_Y + 1} 4.5")
        wait(2)
        run("command", "clear @s")
        for item, n in ingredients:
            give(item, n)
        wait(3)
        run("look-at-block", str(tx), str(ty), str(tz), "up")
        wait(1)
        clicked = run("interact", str(tx), str(ty), str(tz))
        say(f"  interact {tx},{ty},{tz}: {json.dumps(clicked)}")
        wait(4)
        screen = run("screen")
        if screen.get("craft_size") != 3:
            raise SystemExit(
                "FAIL: the crafting table did not open a 3x3 grid "
                f"(screen {screen.get('screen')!r}): {json.dumps(screen)[:300]}"
            )

    def place(item: str, targets: list[int]) -> None:
        for target in targets:
            origin = find(item)
            run("click-slot", str(origin))
            wait(1)
            run("click-slot", str(target), "right")
            wait(1)
            run("click-slot", str(origin))
            wait(1)

    def craft(label: str, ingredients, placements, result_item: str,
              result_count: int = 1) -> None:
        setup_craft(ingredients)
        for item, cells in placements:
            place(item, cells)
        got = result()
        say(f"  {label}: result {json.dumps(got)}")
        if not got or got.get("item") != result_item or got.get("count") != result_count:
            grid = [s for s in slots() if 100 <= s["slot"] <= 108]
            failures.append(
                f"{label}: expected {result_count} {result_item}, got {got} "
                f"(grid {json.dumps(grid)})"
            )
            return
        run("click-slot", str(RESULT), "shift")
        wait(5)
        made = count(result_item)
        left = {item: count(item) for item, _ in ingredients}
        say(f"  {label}: inventory after the craft {json.dumps({**left, result_item: made})}")
        if not grid_empty():
            failures.append(f"{label}: the grid still holds ingredients after the craft")
        if made != result_count:
            failures.append(
                f"{label}: the crafted stack reached the inventory as {made}, "
                f"not {result_count}"
            )
        for item, _ in ingredients:
            if count(item) != 0:
                failures.append(
                    f"{label}: {item} is {count(item)} after the craft (ingredients "
                    "must be consumed)"
                )

    def empty_control(label: str, ingredients, placements) -> None:
        setup_craft(ingredients)
        for item, cells in placements:
            place(item, cells)
        got = result()
        say(f"  {label}: result {json.dumps(got)}")
        if got is not None:
            failures.append(f"{label}: the control crafted {got.get('item')} x{got.get('count')}")

    def furnace_at() -> None:
        fx, fy, fz = FURNACE
        run("command", f"setblock {fx} {fy} {fz} minecraft:air")
        run("command", f"setblock {fx} {fy} {fz} minecraft:furnace")
        wait(3)

    def furnace_put(slot: int, item: str, n: int) -> None:
        fx, fy, fz = FURNACE
        run("command",
            f"execute in minecraft:overworld run item replace block {fx} {fy} {fz} "
            f"container.{slot} with {item} {n}")
        wait(2)

    def furnace_count(item: str) -> int:
        # `ctl container` returns one entry per slot, null when empty (no slot
        # number field; the list index is the slot).
        fx, fy, fz = FURNACE
        reply = run("container", str(fx), str(fy), str(fz))
        return sum(
            s.get("count", 0)
            for s in reply.get("slots", [])
            if isinstance(s, dict) and s.get("item") == item
        )

    def furnace_outputs() -> list:
        # The furnace's slot 2 is the output slot (list index 2).
        fx, fy, fz = FURNACE
        reply = run("container", str(fx), str(fy), str(fz))
        slots = reply.get("slots", [])
        if len(slots) > 2 and isinstance(slots[2], dict) and slots[2].get("item"):
            return [slots[2]["item"]]
        return []

    prepare_platform()

    # A: every carried recipe id is in the recipe manager.
    for recipe_id in RECIPE_IDS:
        reply = run("command", f"recipe give @s {recipe_id}")
        text = " ".join(reply.get("chat", []))
        say(f"  recipe give {recipe_id} -> {json.dumps(reply)}")
        if "Unlocked 1 recipe" not in text:
            failures.append(f"{recipe_id} is not in the recipe book: {json.dumps(reply)}")

    honey = "the_bumblezone:sticky_honey_residue"
    column = [GRID["tm"], GRID["mm"], GRID["bm"]]

    # Controls first: the shaped honey_web pattern needs three residues, the
    # shapeless redstone recipe needs redstone (not a stick), and the bee nest
    # pattern needs honeycomb in the centre.
    empty_control(
        "control: 2 sticky_honey_residue in the column (the pattern needs 3)",
        [(honey, 2)],
        [(honey, [GRID["tm"], GRID["mm"]])],
    )
    empty_control(
        "control: honey_web + stick (the second ingredient is redstone)",
        [("the_bumblezone:honey_web", 1), ("minecraft:stick", 1)],
        [("the_bumblezone:honey_web", [GRID["tl"]]), ("minecraft:stick", [GRID["tm"]])],
    )
    empty_control(
        "control: 8 beehive_beeswax around a stick (the centre is honeycomb)",
        [("the_bumblezone:beehive_beeswax", 8), ("minecraft:stick", 1)],
        [("the_bumblezone:beehive_beeswax", RING), ("minecraft:stick", [GRID["mm"]])],
    )

    # D: carvable_wax/from_honeycomb.json, 9 honeycomb in the full grid.
    craft(
        "carvable_wax/from_honeycomb",
        [("minecraft:honeycomb", 9)],
        [("minecraft:honeycomb", ALL_NINE)],
        "the_bumblezone:carvable_wax",
    )

    # E: beehive_beeswax_to_bee_nest.json, 8 wax around a honeycomb.
    craft(
        "beehive_beeswax_to_bee_nest",
        [("the_bumblezone:beehive_beeswax", 8), ("minecraft:honeycomb", 1)],
        [("the_bumblezone:beehive_beeswax", RING), ("minecraft:honeycomb", [GRID["mm"]])],
        "minecraft:bee_nest",
    )

    # B+C: honey_web.json then redstone_honey_web/from_honey_web.json in the
    # same open crafting table menu: 3 sticky_honey_residue in a column craft
    # one honey_web, which (taken to the inventory) with one redstone crafts
    # one redstone_honey_web. The crafted redstone_honey_web stays in the
    # inventory for the inventory frame.
    setup_craft([(honey, 3), ("minecraft:redstone", 1)])
    place(honey, column)
    got = result()
    say(f"  honey_web: result {json.dumps(got)}")
    if not got or got.get("item") != "the_bumblezone:honey_web" or got.get("count") != 1:
        failures.append(f"honey_web: expected 1 the_bumblezone:honey_web, got {got}")
    else:
        run("click-slot", str(RESULT), "shift")
        wait(5)
        after = {
            honey: count(honey),
            "the_bumblezone:honey_web": count("the_bumblezone:honey_web"),
        }
        say(f"  honey_web: inventory after the craft {json.dumps(after)}")
        if not grid_empty():
            failures.append("honey_web: the grid still holds ingredients after the craft")
        if after[honey] != 0:
            failures.append(f"honey_web: sticky_honey_residue is {after[honey]} after the craft")
        if after["the_bumblezone:honey_web"] != 1:
            failures.append(
                "honey_web: the crafted stack reached the inventory as "
                f"{after['the_bumblezone:honey_web']}, not 1"
            )
        place("the_bumblezone:honey_web", [GRID["tl"]])
        place("minecraft:redstone", [GRID["tm"]])
        got = result()
        say(f"  redstone_honey_web/from_honey_web: result {json.dumps(got)}")
        if (
            not got
            or got.get("item") != "the_bumblezone:redstone_honey_web"
            or got.get("count") != 1
        ):
            failures.append(
                "redstone_honey_web/from_honey_web: expected 1 "
                f"the_bumblezone:redstone_honey_web, got {got}"
            )
        else:
            run("click-slot", str(RESULT), "shift")
            wait(5)
            after = {
                "the_bumblezone:honey_web": count("the_bumblezone:honey_web"),
                "minecraft:redstone": count("minecraft:redstone"),
                "the_bumblezone:redstone_honey_web": count("the_bumblezone:redstone_honey_web"),
            }
            say(
                "  redstone_honey_web/from_honey_web: inventory after the craft "
                f"{json.dumps(after)}"
            )
            if not grid_empty():
                failures.append(
                    "redstone_honey_web/from_honey_web: the grid still holds ingredients"
                )
            if after["the_bumblezone:honey_web"] != 0:
                failures.append("redstone_honey_web/from_honey_web: honey_web was not consumed")
            if after["minecraft:redstone"] != 0:
                failures.append("redstone_honey_web/from_honey_web: redstone was not consumed")
            if after["the_bumblezone:redstone_honey_web"] != 1:
                failures.append(
                    "redstone_honey_web/from_honey_web: the crafted stack reached the "
                    f"inventory as {after['the_bumblezone:redstone_honey_web']}, not 1"
                )

    try:
        run("close")
    except SystemExit:
        pass
    wait(3)

    # F: the six carried smelting recipes, each at its own cookingtime.
    for path, source, output, want_count, ticks in SMELTS:
        furnace_at()
        furnace_put(0, source, 1)
        furnace_put(1, "minecraft:coal", 1)
        still = furnace_count(source)
        early = furnace_count(output)
        if still != 1 or early != 0:
            failures.append(
                f"smelt {path}: furnace not primed with one {source} "
                f"(input {still}, output {early})"
            )
            continue
        wait(max(ticks - 20, 10))
        still = furnace_count(source)
        early = furnace_count(output)
        say(f"  smelt {path}: before {ticks} ticks input {still} output {early}")
        if still != 1 or early != 0:
            failures.append(
                f"smelt {path}: finished before its {ticks}-tick cookingtime "
                f"(input {still}, output {early})"
            )
            continue
        wait(40)
        late = furnace_count(output)
        still = furnace_count(source)
        say(f"  smelt {path}: after {ticks} ticks output {output} x{late} input {still}")
        if late != want_count:
            failures.append(
                f"smelt {path}: made {late} {output}, expected {want_count}"
            )
        if still != 0:
            failures.append(f"smelt {path}: the smelted {source} was not consumed ({still} left)")

    furnace_at()
    furnace_put(0, "minecraft:stick", 1)
    furnace_put(1, "minecraft:coal", 1)
    wait(80)
    stick_in = furnace_count("minecraft:stick")
    stick_out = furnace_outputs()
    say(f"  smelt control stick: after 80 ticks input {stick_in} output {stick_out}")
    if stick_in != 1:
        failures.append(f"smelt control: the stick was consumed ({stick_in} left)")
    if stick_out:
        failures.append(f"smelt control: a stick smelted into {stick_out}")

    for failure in failures:
        print(f"FAIL: {failure}", file=sys.stderr)
    if failures:
        return 1
    print(
        "PASS: the ten carried recipes unlock, the four crafting recipes craft "
        "their exact result and consume every ingredient (with the pattern "
        "controls empty), and the six smelting recipes finish at their jar "
        "cookingtime with their exact result count (stick control empty)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
