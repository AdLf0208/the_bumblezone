#!/usr/bin/env python3
"""Read the jar's carried-block loot tables into a value contract.

The upstream loot tables are ARR (`LICENSE_ASSETS.txt`), so no jar byte is
carried. This tool reads only *values* from
`data/the_bumblezone/loot_table/blocks/<block>.json` for the 13 block
declarations under `data/the_bumblezone/horizon/block/` and writes
`tools/loot_contract.json`:

    {"jar_sha256": ...,
     "total_loot_tables": 157,
     "carried_block_tables": 12,
     "carried": {<block>: {"path": "blocks/<block>.json",
                           "drops": <canonical drop summary>,
                           "table": <authored 26.4 loot table>}},
     "blocked": {<block>: {"path": ..., "reason": "blocked(unported-item)",
                           "missing": [...]}},
     "no_table": {"pile_of_pollen_suspicious":
                  {"reason": "blocked(brushable-block-entity)"}},
     "tool_tags": {"minecraft:mineable/axe": [...], ...}}

A table is carried when every item it names is a vanilla item (`minecraft:*`)
or one of this port's carried block items. The authored table is 26.4.1's
loot-table shape (the one the pin's `carry/upgrade.rs::upgrade_loot` produces
from 1.21.1 data): `conditions` lists become one `condition` (`all_of` for
several), `functions` become `modifier`, conditions and functions name their
kind in `type`, `block_state_property` becomes `match_block`, and a silk-touch
`match_tool` becomes the named predicate `minecraft:tool/can_silk_touch`.
The jar's three `data/minecraft/tags/block/mineable/*.json` additions for the
carried blocks are read too (the tool tags `correct_for_drops` reads).

`gen_loot_data.py` turns the contract into the two data roots' authored loot
tables, the mineable tags and `src/loot_data.rs`.

    python3 tools/loot_contract.py            # write the contract
    python3 tools/loot_contract.py --check    # assert the contract matches the jar
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "tools/loot_contract.json"
DEFAULT_JAR = (
    ROOT.parent / "_shared/licence-cache/the_bumblezone-7.17.3+1.21.1-neoforge.jar"
)
LOOT_ROOT = "data/the_bumblezone/loot_table/"
BLOCK_TABLES = LOOT_ROOT + "blocks/"
MINEABLE_TAGS = (
    "axe",
    "pickaxe",
    "shovel",
)
SILK = "minecraft:tool/can_silk_touch"


def carried_blocks() -> set[str]:
    """The block items this port declares in data/the_bumblezone/horizon/block."""
    block_dir = ROOT / "data/the_bumblezone/horizon/block"
    return {f"the_bumblezone:{path.stem}" for path in sorted(block_dir.glob("*.json"))}


def load(z: zipfile.ZipFile, name: str) -> dict:
    return json.loads(z.read(name).decode("utf-8"))


def named_tool_condition(predicate) -> str | None:
    """26.4's named tool condition for the 1.21.1 `match_tool` predicate it replaces."""
    if not isinstance(predicate, dict):
        return None
    keys = sorted(predicate)
    if keys == ["predicates"]:
        predicates = predicate["predicates"]
        if not isinstance(predicates, dict) or sorted(predicates) != [
            "minecraft:enchantments"
        ]:
            return None
        entries = predicates["minecraft:enchantments"]
        if not isinstance(entries, list) or len(entries) != 1:
            return None
        entry = entries[0]
        levels = entry.get("levels", {})
        if (
            entry.get("enchantments") == "minecraft:silk_touch"
            and levels.get("min", 1) <= 1
            and "max" not in levels
        ):
            return SILK
    if keys == ["items"]:
        items = predicate["items"]
        if items == "minecraft:shears" or items == ["minecraft:shears"]:
            return "minecraft:tool/can_shear"
    return None


def upgrade_condition(c):
    """One 1.21.1 loot condition in 26.4's shape (returns the replacement)."""
    if not isinstance(c, dict):
        return c
    if "condition" in c and "type" not in c:
        kind = c.pop("condition")
        c["type"] = kind if ":" in kind else f"minecraft:{kind}"
    if c.get("type") == "minecraft:match_tool":
        named = named_tool_condition(c.get("predicate"))
        if named:
            return named
    if c.get("type") == "minecraft:block_state_property":
        c["type"] = "minecraft:match_block"
        for old, new in (("block", "blocks"), ("properties", "state")):
            if old in c:
                c[new] = c.pop(old)
    if "term" in c:
        c["term"] = upgrade_condition(c["term"])
    if isinstance(c.get("terms"), list):
        c["terms"] = [upgrade_condition(term) for term in c["terms"]]
    return c


def type_number(value) -> None:
    """A bare `{min, max}` number provider becomes `minecraft:uniform`."""
    if not isinstance(value, dict):
        return
    if "type" not in value and "min" in value and "max" in value:
        value["type"] = "minecraft:uniform"


def upgrade_function(f: dict) -> None:
    """One 1.21.1 loot function in 26.4's shape."""
    if "function" in f and "type" not in f:
        kind = f.pop("function")
        f["type"] = kind if ":" in kind else f"minecraft:{kind}"
    if f.get("type") in ("minecraft:set_count", "minecraft:enchanted_count_increase"):
        type_number(f.get("count"))
    upgrade_loot(f)


def upgrade_loot(value) -> None:
    """A 1.21.1 loot table in 26.4's shape, in place (the pin's upgrade_loot rules)."""
    if isinstance(value, list):
        for item in value:
            upgrade_loot(item)
        return
    if not isinstance(value, dict):
        return
    if isinstance(value.get("pools"), list):
        for pool in value["pools"]:
            for key in ("rolls", "bonus_rolls"):
                if key in pool:
                    type_number(pool[key])
    if isinstance(value.get("conditions"), list):
        conditions = value.pop("conditions")
        upgraded = [upgrade_condition(c) for c in conditions]
        if len(upgraded) == 1:
            value["condition"] = upgraded[0]
        else:
            value["condition"] = {"type": "minecraft:all_of", "terms": upgraded}
    if isinstance(value.get("functions"), list):
        functions = value.pop("functions")
        for f in functions:
            upgrade_function(f)
        value["modifier"] = functions
    for key, child in list(value.items()):
        if key not in ("condition", "modifier", "components", "tag", "item_filter"):
            upgrade_loot(child)


def validate_26_4(table: dict, block: str) -> None:
    """Refuse an authored table that still carries a 1.21.1 shape."""
    problems: list[str] = []

    def walk(v, path: str) -> None:
        if isinstance(v, list):
            for i, item in enumerate(v):
                walk(item, f"{path}[{i}]")
            return
        if not isinstance(v, dict):
            return
        for key in ("conditions", "functions", "function"):
            if key in v:
                problems.append(f"{path}: old key {key!r}")
        if "condition" in v and not isinstance(v["condition"], (dict, str)):
            problems.append(f"{path}: condition is not an object or predicate id")
        if isinstance(v.get("condition"), dict) and "type" not in v["condition"]:
            problems.append(f"{path}: condition has no type")
        if v.get("type") in (
            "minecraft:block_state_property",
            "minecraft:match_tool",
        ):
            problems.append(f"{path}: old condition type {v['type']!r}")
        if "min" in v and "max" in v and "type" not in v:
            problems.append(f"{path}: bare min/max number provider")
        for key, child in v.items():
            walk(child, f"{path}.{key}")

    walk(table, block)
    if table.get("type") != "minecraft:block":
        problems.append(f"{block}: table type is {table.get('type')!r}")
    if problems:
        raise SystemExit("FAIL authored table: " + "; ".join(problems))


def collect_item_names(value, out: set[str]) -> None:
    if isinstance(value, list):
        for child in value:
            collect_item_names(child, out)
    elif isinstance(value, dict):
        if value.get("type") == "minecraft:item" and isinstance(value.get("name"), str):
            out.add(value["name"])
        for child in value.values():
            collect_item_names(child, out)


def pool_branch(pool: dict) -> str:
    cond = pool.get("condition")
    if isinstance(cond, dict) and cond.get("type") == "minecraft:survives_explosion":
        return "plain"
    if isinstance(cond, dict) and cond.get("type") == "minecraft:all_of":
        terms = cond.get("terms", [])
        survives = any(
            isinstance(t, dict) and t.get("type") == "minecraft:survives_explosion"
            for t in terms
        )
        inverted_silk = any(
            isinstance(t, dict)
            and t.get("type") == "minecraft:inverted"
            and t.get("term") == SILK
            for t in terms
        )
        if survives and inverted_silk:
            return "else"
    raise SystemExit(f"FAIL unsupported pool condition: {cond!r}")


def entry_drops(entry: dict, branch: str, out: list[tuple[str, str, int]]) -> None:
    kind = entry.get("type")
    if kind == "minecraft:item":
        name = entry.get("name")
        if not isinstance(name, str):
            raise SystemExit(f"FAIL item entry without name: {entry!r}")
        modifier = entry.get("modifier", [])
        for f in modifier:
            if f.get("type") not in (
                "minecraft:apply_bonus",
                "minecraft:explosion_decay",
            ):
                raise SystemExit(f"FAIL unsupported item modifier: {f!r}")
        condition = entry.get("condition")
        if condition == SILK:
            out.append(("silk", name, 1))
        elif condition is None:
            out.append((branch, name, 1))
        else:
            raise SystemExit(f"FAIL unsupported entry condition: {condition!r}")
        return
    if kind == "minecraft:alternatives":
        seen_silk = False
        for child in entry.get("children", []):
            condition = child.get("condition")
            if condition == SILK:
                out.append(("silk", child["name"], 1))
                seen_silk = True
            elif condition is None and seen_silk:
                out.append(("else", child["name"], 1))
            elif condition is None:
                out.append((branch, child["name"], 1))
            else:
                raise SystemExit(f"FAIL unsupported alternatives child: {child!r}")
        return
    raise SystemExit(f"FAIL unsupported loot entry type: {kind!r}")


def summarize(table: dict) -> str:
    """The canonical drop summary of one authored carried table."""
    pools = table.get("pools", [])
    if not pools:
        return "nothing"
    rows: list[tuple[str, str, int]] = []
    for pool in pools:
        branch = pool_branch(pool)
        if pool.get("rolls") != 1:
            raise SystemExit(f"FAIL unsupported pool rolls: {pool.get('rolls')!r}")
        for entry in pool.get("entries", []):
            entry_drops(entry, branch, rows)
    if not rows:
        return "nothing"
    silk = [r for r in rows if r[0] == "silk"]
    other = [r for r in rows if r[0] == "else"]
    plain = [r for r in rows if r[0] == "plain"]

    def fmt(group: list[tuple[str, str, int]]) -> str:
        return " + ".join(f"{name} x{count}" for _branch, name, count in group)

    if silk:
        if plain or not other:
            raise SystemExit(f"FAIL silk table without else branch: {rows!r}")
        return f"silk_touch {fmt(silk)} | else {fmt(other)}"
    if other:
        if plain:
            raise SystemExit(f"FAIL mixed else and plain branches: {rows!r}")
        return f"else {fmt(other)}"
    return fmt(plain)


def read(jar: Path) -> dict:
    blocks = carried_blocks()
    if not blocks:
        raise SystemExit("FAIL no carried block declarations found")
    carried: dict[str, dict] = {}
    blocked: dict[str, dict] = {}
    no_table: dict[str, dict] = {}
    with zipfile.ZipFile(jar) as z:
        names = sorted(z.namelist())
        loot_tables = [
            name
            for name in names
            if name.startswith(LOOT_ROOT) and name.endswith(".json")
        ]
        for block in sorted(blocks):
            name = f"{BLOCK_TABLES}{block.split(':', 1)[1]}.json"
            if name not in loot_tables:
                no_table[block] = {"reason": "blocked(brushable-block-entity)"}
                continue
            raw = load(z, name)
            if raw.get("type") != "minecraft:block":
                raise SystemExit(f"FAIL {name}: table type is {raw.get('type')!r}")
            item_names: set[str] = set()
            collect_item_names(raw, item_names)
            missing = sorted(
                item
                for item in item_names
                if not item.startswith("minecraft:") and item not in blocks
            )
            path = f"blocks/{block.split(':', 1)[1]}.json"
            if missing:
                blocked[block] = {
                    "path": path,
                    "reason": "blocked(unported-item)",
                    "missing": missing,
                }
                continue
            table = copy.deepcopy(raw)
            upgrade_loot(table)
            validate_26_4(table, block)
            carried[block] = {
                "path": path,
                "drops": summarize(table),
                "table": table,
            }
        tool_tags: dict[str, list[str]] = {}
        for tag in MINEABLE_TAGS:
            name = f"data/minecraft/tags/block/mineable/{tag}.json"
            if name not in names:
                raise SystemExit(f"FAIL jar is missing {name}")
            raw = load(z, name)
            values = raw.get("values", [])
            if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                raise SystemExit(f"FAIL {name}: unsupported values {values!r}")
            for value in values:
                if not value.startswith("minecraft:") and value not in blocks:
                    raise SystemExit(f"FAIL {name}: unported block {value!r}")
            tool_tags[f"minecraft:mineable/{tag}"] = sorted(values)
    if len(carried) != 8 or len(blocked) != 4 or len(no_table) != 1:
        raise SystemExit(
            f"FAIL derived split {len(carried)} carried / {len(blocked)} blocked / "
            f"{len(no_table)} no table"
        )
    if sorted(no_table) != ["the_bumblezone:pile_of_pollen_suspicious"]:
        raise SystemExit(f"FAIL unexpected no-table blocks: {sorted(no_table)}")
    block_table_count = sum(
        1 for name in loot_tables if name.startswith(BLOCK_TABLES)
    )
    return {
        "jar_sha256": hashlib.sha256(jar.read_bytes()).hexdigest(),
        "total_loot_tables": len(loot_tables),
        "block_tables": block_table_count,
        "carried_blocks": len(blocks),
        "carried_block_tables": len(carried) + len(blocked),
        "carried": dict(sorted(carried.items())),
        "blocked": dict(sorted(blocked.items())),
        "no_table": dict(sorted(no_table.items())),
        "tool_tags": dict(sorted(tool_tags.items())),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, default=DEFAULT_JAR)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.jar.is_file():
        print(f"FAIL jar not found: {args.jar}", file=sys.stderr)
        return 1
    want = read(args.jar)
    text = json.dumps(want, indent=2, sort_keys=True) + "\n"
    summary = (
        f"{want['carried_blocks']} carried blocks: {len(want['carried'])} loot tables carried, "
        f"{len(want['blocked'])} blocked(unported-item), {len(want['no_table'])} no table "
        f"blocked(brushable-block-entity); {want['total_loot_tables']} jar loot tables "
        f"({want['block_tables']} block tables); {len(want['tool_tags'])} mineable tags"
    )
    if args.check:
        if not CONTRACT.is_file() or CONTRACT.read_text() != text:
            print(
                f"FAIL {CONTRACT.relative_to(ROOT)} differs from the jar",
                file=sys.stderr,
            )
            return 1
        print(f"OK    {summary}")
        return 0
    CONTRACT.write_text(text)
    print(f"wrote {CONTRACT.relative_to(ROOT)}: {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
