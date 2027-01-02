#!/usr/bin/env python3
"""Break each carried block in a real game and assert its authored loot table.

Called by `tools/e2e.sh` with the open game's control socket. The player is
switched to survival on a fresh stone platform in the Overworld sky at
(0..8, 240, 0..8) (above any terrain or aquifer), stands at (1.5, 241, 4.5) and
breaks a block in the adjacent cell (2, 241, 4) with `ctl break`, reading the
reply's `block_before`, `block`, `drops` and `picked_up`; when a drop drifts
out of the pickup box or the reply's 20-tick collection window ends before a
lagging server delivers it, it waits and then walks over the drops with
`ctl collect` until the inventory gain matches the drops.

Phases (the eight carried loot tables of `tools/loot_contract.json` and the
four `blocked(unported-item)` / one `blocked(brushable-block-entity)` rows):

  A  the jar's mineable tool tags: `the_bumblezone:beehive_beeswax` drops itself
     x1 with an iron pickaxe (the briefed tool) and again with an iron axe (the
     jar's `minecraft:mineable/axe` tag), the axe break measurably faster than
     the pickaxe break (the tag merge the game's `correct_for_drops` and speed
     read);
  B  `the_bumblezone:porous_honeycomb_block` drops itself x1;
  C  `the_bumblezone:sugar_infused_stone` and `:sugar_infused_cobblestone`
     (both `requires_tool: true`) drop themselves x1 with an iron pickaxe —
     only possible when the jar's `minecraft:mineable/pickaxe` tag addition is
     loaded by the game;
  D  the silk-touch differential on `the_bumblezone:filled_porous_honeycomb_block`:
     a plain iron pickaxe drops `minecraft:honeycomb` x1 + the_bumblezone:
     porous_honeycomb_block x1 (pool1 honeycomb with fortune/explosion decay +
     pool2 inverted silk touch), a silk-touch iron pickaxe drops the block
     itself x1 (pool1 alternatives' silk child; pool2's inverted term is false);
  E  the empty-pool tables: `the_bumblezone:honey_web[northsouth=true]`,
     `the_bumblezone:redstone_honey_web[eastwest=true]` and
     `the_bumblezone:sticky_honey_residue[up=true]` drop nothing (sticky honey
     residue has `requires_tool: false`, so its break harvests and the empty
     pools are what yields nothing);
  F  the blocked table: `the_bumblezone:glistering_honey_crystal[facing=down]`
     (its jar table names the unported `honey_crystal_shards`) drops nothing —
     no fake table is packed;
  G  the showcase: `the_bumblezone:beehive_beeswax` and a silk-touch
     `the_bumblezone:filled_porous_honeycomb_block` stay in the inventory for
     the open-inventory frame.

Every break asserts the block cell is air afterwards. Exits 1 with the observed
reply on the first mismatch.
"""

import json
import subprocess
import sys

PLATFORM_Y = 240
CELL = (2, 241, 4)
PLAYER = "1.5 241 4.5"

IRON_PICK = "minecraft:iron_pickaxe"
IRON_AXE = "minecraft:iron_axe"
SILK = "minecraft:silk_touch"

BEEHIVE = "the_bumblezone:beehive_beeswax"
FILLED = "the_bumblezone:filled_porous_honeycomb_block"
POROUS = "the_bumblezone:porous_honeycomb_block"
SUGAR_STONE = "the_bumblezone:sugar_infused_stone"
SUGAR_COBBLE = "the_bumblezone:sugar_infused_cobblestone"
HONEY_WEB = "the_bumblezone:honey_web"
REDSTONE_WEB = "the_bumblezone:redstone_honey_web"
STICKY = "the_bumblezone:sticky_honey_residue"
GLISTER = "the_bumblezone:glistering_honey_crystal"

# (label, block state, tool, enchant, expected drops, timeout seconds)
CASES = [
    ("beehive_beeswax pickaxe", BEEHIVE, IRON_PICK, None,
     {BEEHIVE: 1}, 30),
    ("beehive_beeswax axe", BEEHIVE, IRON_AXE, None,
     {BEEHIVE: 1}, 30),
    ("porous_honeycomb_block", POROUS, IRON_PICK, None,
     {POROUS: 1}, 30),
    ("sugar_infused_stone", SUGAR_STONE, IRON_PICK, None,
     {SUGAR_STONE: 1}, 30),
    ("sugar_infused_cobblestone", SUGAR_COBBLE, IRON_PICK, None,
     {SUGAR_COBBLE: 1}, 30),
    ("filled_porous plain pickaxe", FILLED, IRON_PICK, None,
     {"minecraft:honeycomb": 1, POROUS: 1}, 30),
    ("filled_porous silk touch", FILLED, IRON_PICK, SILK,
     {FILLED: 1}, 30),
    ("honey_web empty pools", HONEY_WEB + "[northsouth=true]", IRON_PICK, None,
     {}, 60),
    ("redstone_honey_web empty pools", REDSTONE_WEB + "[eastwest=true]", IRON_PICK, None,
     {}, 60),
    ("sticky_honey_residue empty pools", STICKY + "[up=true]", IRON_PICK, None,
     {}, 60),
    ("glistering_honey_crystal blocked table", GLISTER + "[facing=down]", IRON_PICK, None,
     {}, 60),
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

    def say(line: str) -> None:
        print(line)

    failures: list[str] = []

    def prepare_platform() -> None:
        # The player stays creative until the platform is confirmed: a fill
        # racing the forceload leaves air and a survival player falls.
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
                "run say BZ_LOOT_PLATFORM_READY",
            )
            if "BZ_LOOT_PLATFORM_READY" in json.dumps(probe):
                ready = True
                break
            wait(5)
        if not ready:
            raise SystemExit(
                f"FAIL: the overworld platform at (0..8,{PLATFORM_Y},0..8) never loaded"
            )
        run("command",
            f"execute in minecraft:overworld run tp @s {PLAYER}")
        wait(5)
        state = run("state")
        pos = (state.get("player") or {}).get("position") or [0, 0, 0]
        say(f"  platform stance: {json.dumps(pos)} screen {state.get('screen')!r}")
        if abs(pos[1] - (PLATFORM_Y + 1)) > 2 or state.get("screen") == "dead":
            raise SystemExit(f"FAIL: the player is not on the platform: {json.dumps(state)[:300]}")
        run("command", "gamemode survival @s")
        wait(5)
        state = run("state")
        if state.get("gamemode") != "survival":
            raise SystemExit(f"FAIL: the player is not in survival: {json.dumps(state)[:300]}")

    def hold(tool: str, enchant: str | None = None) -> None:
        run("command", "clear @s")
        wait(2)
        reply = run("give", tool, "1")
        if "unknown item" in json.dumps(reply).lower():
            raise SystemExit(f"FAIL: give {tool} was refused: {json.dumps(reply)}")
        wait(2)
        sel = run("select", tool)
        if not sel.get("ok"):
            raise SystemExit(f"FAIL: select {tool}: {json.dumps(sel)}")
        if enchant:
            en = run("enchant", enchant, "1")
            if not en.get("ok"):
                raise SystemExit(f"FAIL: enchant {enchant}: {json.dumps(en)}")
        wait(2)

    def inventory_counts() -> dict:
        return run("inventory").get("counts", {})

    def inventory_delta(before: dict, after: dict) -> dict:
        out = {}
        for item in sorted(set(before) | set(after)):
            change = after.get(item, 0) - before.get(item, 0)
            if change:
                out[item] = change
        return out

    def place(state: str) -> str:
        x, y, z = CELL
        run("setblock", str(x), str(y), str(z), "minecraft:air")
        reply = run("setblock", str(x), str(y), str(z), state)
        block_id = state.split("[", 1)[0]
        for _ in range(10):
            wait(2)
            got = run("block", str(x), str(y), str(z))
            if got.get("loaded") and got.get("block") == block_id:
                return block_id
        raise SystemExit(
            f"FAIL: setblock {state} did not place {block_id}: "
            f"{json.dumps(reply)} read back {json.dumps(got)}"
        )

    def break_case(label: str, state: str, tool: str, enchant: str | None,
                   expected: dict, timeout: int, clear: bool = True) -> dict:
        if clear:
            hold(tool, enchant)
        block_id = place(state)
        x, y, z = CELL
        before_counts = inventory_counts()
        reply = run("break", str(x), str(y), str(z), "--timeout", str(timeout))
        drops = reply.get("drops")
        picked = reply.get("picked_up")
        if "error" in reply or reply.get("ok") is not True:
            say(f"  {label}: break failed {json.dumps(reply)[:300]}")
            failures.append(f"{label}: break failed: {json.dumps(reply)[:300]}")
            return reply
        # The break reply's `picked_up` is the inventory delta when its 20-tick
        # collection window ends. A drop can land outside the player's pickup
        # box (the block is beside the player and the item drifts), and a
        # lagging server can deliver it later: wait, then walk over the drops
        # with `collect` and reset the stance before the next case.
        gain = inventory_delta(before_counts, inventory_counts())
        waited = 0
        while gain != expected and waited < 20:
            wait(5)
            waited += 5
            gain = inventory_delta(before_counts, inventory_counts())
        collected = None
        if gain != expected:
            collected = run("collect", "8")
            wait(5)
            gain = inventory_delta(before_counts, inventory_counts())
        run("command", f"execute in minecraft:overworld run tp @s {PLAYER}")
        wait(3)
        say(
            f"  {label}: block_before {reply.get('block_before')!r} block {reply.get('block')!r} "
            f"ticks {reply.get('ticks')} drops {json.dumps(drops, sort_keys=True)} "
            f"picked_up {json.dumps(picked, sort_keys=True)} "
            f"inventory_gain {json.dumps(gain, sort_keys=True)} waited {waited} "
            f"collected {json.dumps(collected, sort_keys=True) if collected is not None else 'no'} "
            f"left {reply.get('items_left_on_ground')}"
        )
        before = str(reply.get("block_before", "")).split("[", 1)[0]
        if before != block_id:
            failures.append(f"{label}: block_before {reply.get('block_before')!r} is not {block_id}")
        if reply.get("block") != "minecraft:air":
            failures.append(f"{label}: broken cell is {reply.get('block')!r}, not air")
        if drops != expected:
            failures.append(f"{label}: drops {json.dumps(drops, sort_keys=True)} != {json.dumps(expected, sort_keys=True)}")
        if gain != expected:
            failures.append(
                f"{label}: inventory gained {json.dumps(gain, sort_keys=True)} != "
                f"{json.dumps(expected, sort_keys=True)}"
            )
        after = run("block", str(x), str(y), str(z))
        if after.get("block") != "minecraft:air":
            wait(3)
            after = run("block", str(x), str(y), str(z))
        if after.get("block") != "minecraft:air":
            failures.append(f"{label}: block readback is {after.get('block')!r}, not air")
        return reply

    prepare_platform()

    ticks: dict[str, int] = {}
    for label, state, tool, enchant, expected, timeout in CASES:
        reply = break_case(label, state, tool, enchant, expected, timeout)
        if isinstance(reply.get("ticks"), int):
            ticks[label] = reply["ticks"]
    pick_ticks = ticks.get("beehive_beeswax pickaxe")
    axe_ticks = ticks.get("beehive_beeswax axe")
    if pick_ticks is None or axe_ticks is None:
        failures.append("the beehive_beeswax tool-tag differential did not record both ticks")
    elif axe_ticks >= pick_ticks:
        failures.append(
            f"the jar's mineable/axe tag did not speed the axe break: "
            f"axe {axe_ticks} ticks vs pickaxe {pick_ticks} ticks"
        )
    else:
        say(
            f"  mineable/axe tag differential: axe {axe_ticks} ticks < "
            f"pickaxe {pick_ticks} ticks"
        )

    # G: the showcase inventory for the open-inventory frame.
    hold(IRON_PICK)
    break_case("showcase beehive_beeswax", BEEHIVE, IRON_PICK, None,
               {BEEHIVE: 1}, 30, clear=False)
    enchanted = run("enchant", SILK, "1")
    if not enchanted.get("ok"):
        raise SystemExit(f"FAIL: enchant {SILK}: {json.dumps(enchanted)}")
    wait(2)
    break_case("showcase filled_porous silk touch", FILLED, IRON_PICK, SILK,
               {FILLED: 1}, 30, clear=False)
    counts = run("inventory").get("counts", {})
    say(
        "  showcase inventory: "
        + json.dumps({BEEHIVE: counts.get(BEEHIVE, 0), FILLED: counts.get(FILLED, 0)}, sort_keys=True)
    )
    if counts.get(BEEHIVE, 0) != 1:
        failures.append(f"showcase: beehive_beeswax count is {counts.get(BEEHIVE, 0)}, not 1")
    if counts.get(FILLED, 0) != 1:
        failures.append(f"showcase: filled_porous_honeycomb_block count is {counts.get(FILLED, 0)}, not 1")

    for failure in failures:
        print(f"FAIL: {failure}", file=sys.stderr)
    if failures:
        return 1
    print(
        "PASS: the eight carried block loot tables break as authored — beehive_beeswax, "
        "porous_honeycomb_block, sugar_infused_stone and sugar_infused_cobblestone drop "
        "themselves x1 with the right tool (the jar's mineable tags loaded), "
        "filled_porous_honeycomb_block drops minecraft:honeycomb + porous_honeycomb_block "
        "plain and itself with silk touch, honey_web/redstone_honey_web/sticky_honey_residue "
        "drop nothing, the blocked glistering_honey_crystal table is not packed, and every "
        "broken cell reads air"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
