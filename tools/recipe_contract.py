#!/usr/bin/env python3
"""Read the jar's 181 recipe files into a value contract.

The upstream recipe files are ARR (`LICENSE_ASSETS.txt`), so no jar byte is
carried. This tool reads only *values* from `data/the_bumblezone/recipe/**`
and writes `tools/recipe_contract.json`:

    {"jar_sha256": ...,
     "total": 181,
     "carried": {<path>: {"source_type": <jar type>, "recipe": <authored 26.3 recipe>}},
     "blocked": {<path>: {"type": <jar type>, "reason": "blocked(unported-item)",
                          "missing": [...]}}}

A recipe is carried when every ingredient and its result name a vanilla item
(`minecraft:*`) or one of this port's carried block items (the declarations
under `data/the_bumblezone/horizon/block/*.json`), and its serializer is a
vanilla 26.3 recipe type — or the jar's `the_bumblezone:itemstack_smelting_recipe`,
which is a vanilla `SmeltingRecipe` whose only addition is an `ItemStack`
result with a count; 26.4.1's `minecraft:smelting` `ItemStackTemplate` carries
`count` 1..=99, so the three carried ones translate faithfully to
`minecraft:smelting`. Everything else is recorded as `blocked(unported-item)`
with the missing ids, never faked.

The authored 26.3 recipe object uses the current ingredient codec (plain item
id strings and `#tag` strings, not 1.21.1 `{"item": ...}`/`{"tag": ...}`
objects) and the jar's category, group, pattern, ingredients, result,
experience and cookingtime values.

`gen_recipe_data.py` turns the contract into the two data roots' authored recipe
JSONs and `src/recipe_data.rs`.

    python3 tools/recipe_contract.py            # write the contract
    python3 tools/recipe_contract.py --check    # assert the contract matches the jar
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "tools/recipe_contract.json"
DEFAULT_JAR = (
    ROOT.parent / "_shared/licence-cache/the_bumblezone-7.17.3+1.21.1-neoforge.jar"
)
RECIPE_ROOT = "data/the_bumblezone/recipe/"
VANILLA_TYPES = {
    "minecraft:crafting_shaped",
    "minecraft:crafting_shapeless",
    "minecraft:smelting",
    "minecraft:stonecutting",
    "minecraft:blasting",
    "minecraft:smoking",
    "minecraft:campfire_cooking",
}
# The jar's counted smelt result serializer: a vanilla SmeltingRecipe subclass
# whose only addition is an ItemStack result (count). 26.4.1's vanilla
# minecraft:smelting reads ItemStackTemplate count 1..=99, so it translates to
# minecraft:smelting with the same result count, experience and cookingtime.
SMELTING_TRANSLATIONS = {"the_bumblezone:itemstack_smelting_recipe": "minecraft:smelting"}


def carried_blocks() -> set[str]:
    """The block items this port declares in data/the_bumblezone/horizon/block."""
    block_dir = ROOT / "data/the_bumblezone/horizon/block"
    return {f"the_bumblezone:{path.stem}" for path in sorted(block_dir.glob("*.json"))}


def load(z: zipfile.ZipFile, name: str) -> dict:
    return json.loads(z.read(name).decode("utf-8"))


def collect_ingredients(value, out: list[tuple[str, str]]) -> None:
    if isinstance(value, dict):
        if "item" in value and isinstance(value["item"], str):
            out.append(("item", value["item"]))
        elif "tag" in value and isinstance(value["tag"], str):
            out.append(("tag", value["tag"]))
        else:
            for child in value.values():
                collect_ingredients(child, out)
    elif isinstance(value, list):
        for child in value:
            collect_ingredients(child, out)


def ingredient_slots(raw: dict) -> list:
    slots: list = []
    if isinstance(raw.get("key"), dict):
        slots.extend(raw["key"].values())
    if isinstance(raw.get("shapedKey"), dict):
        slots.extend(raw["shapedKey"].values())
    for key in ("ingredients", "shapelessExtraIngredients"):
        if key in raw:
            slots.append(raw[key])
    if "ingredient" in raw:
        slots.append(raw["ingredient"])
    return slots


def references(raw: dict) -> tuple[list[tuple[str, str]], str | None, int]:
    refs: list[tuple[str, str]] = []
    for slot in ingredient_slots(raw):
        collect_ingredients(slot, refs)
    result = raw.get("result")
    if result is None:
        # The custom potion candle serializer takes a potion input instead of
        # a fixed result; it is blocked on its unported ingredients anyway.
        return refs, None, 1
    if not isinstance(result, dict):
        raise SystemExit(f"FAIL recipe result is not an object: {raw!r}")
    result_id = result.get("id") or result.get("item")
    if not isinstance(result_id, str):
        raise SystemExit(f"FAIL recipe result has no id: {result!r}")
    count = result.get("count", 1)
    if not isinstance(count, int) or count < 1:
        raise SystemExit(f"FAIL recipe result count is not a positive int: {result!r}")
    return refs, result_id, count


def norm_ingredient(value) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        if isinstance(value.get("item"), str):
            return value["item"]
        if isinstance(value.get("tag"), str):
            return f"#{value['tag']}"
    raise SystemExit(f"FAIL unsupported ingredient shape: {value!r}")


def norm_result(result: dict) -> dict:
    out = {"id": result.get("id") or result.get("item")}
    count = result.get("count", 1)
    if count != 1:
        out["count"] = count
    return out


def author(source_type: str, raw: dict) -> dict:
    """The recipe's values in 26.3's recipe JSON shape (string ingredients)."""
    kind = SMELTING_TRANSLATIONS.get(source_type, source_type)
    authored: dict = {"type": kind}
    for key in ("category", "group"):
        if key in raw:
            authored[key] = raw[key]
    if kind == "minecraft:crafting_shaped":
        authored["pattern"] = list(raw["pattern"])
        authored["key"] = {
            symbol: norm_ingredient(value)
            for symbol, value in sorted(raw["key"].items())
        }
        authored["result"] = norm_result(raw["result"])
    elif kind == "minecraft:crafting_shapeless":
        authored["ingredients"] = [norm_ingredient(value) for value in raw["ingredients"]]
        authored["result"] = norm_result(raw["result"])
    elif kind == "minecraft:smelting":
        authored["ingredient"] = norm_ingredient(raw["ingredient"])
        authored["result"] = norm_result(raw["result"])
        authored["experience"] = float(raw.get("experience", 0.0))
        authored["cookingtime"] = int(raw.get("cookingtime", 200))
    else:
        raise SystemExit(f"FAIL no 26.3 authoring rule for {source_type}")
    return authored


def read(jar: Path) -> dict:
    blocks = carried_blocks()
    if not blocks:
        raise SystemExit("FAIL no carried block declarations found")
    carried: dict[str, dict] = {}
    blocked: dict[str, dict] = {}
    with zipfile.ZipFile(jar) as z:
        names = sorted(
            name
            for name in z.namelist()
            if name.startswith(RECIPE_ROOT) and name.endswith(".json")
        )
        for name in names:
            path = name[len(RECIPE_ROOT):]
            raw = load(z, name)
            source_type = raw.get("type")
            if not isinstance(source_type, str):
                raise SystemExit(f"FAIL {path}: recipe has no type")
            refs, result_id, _count = references(raw)
            missing: set[str] = set()
            for kind, value in refs:
                if kind == "item":
                    if not value.startswith("minecraft:") and value not in blocks:
                        missing.add(value)
                elif not value.startswith("minecraft:"):
                    missing.add(f"#{value}")
            if (
                result_id is not None
                and not result_id.startswith("minecraft:")
                and result_id not in blocks
            ):
                missing.add(result_id)
            if not missing and source_type in VANILLA_TYPES | set(SMELTING_TRANSLATIONS):
                carried[path] = {
                    "source_type": source_type,
                    "recipe": author(source_type, raw),
                }
            else:
                reason = (
                    "blocked(unported-item)"
                    if missing
                    else f"blocked(recipe-type:{source_type})"
                )
                blocked[path] = {
                    "type": source_type,
                    "reason": reason,
                    "missing": sorted(missing),
                }
    if not carried:
        raise SystemExit("FAIL no carried recipes derived from the jar")
    return {
        "jar_sha256": hashlib.sha256(jar.read_bytes()).hexdigest(),
        "total": len(carried) + len(blocked),
        "carried": dict(sorted(carried.items())),
        "blocked": dict(sorted(blocked.items())),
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
        f"{want['total']} recipes: {len(want['carried'])} carried, "
        f"{len(want['blocked'])} blocked"
    )
    if args.check:
        if not CONTRACT.is_file() or CONTRACT.read_text() != text:
            print(f"FAIL {CONTRACT.relative_to(ROOT)} differs from the jar", file=sys.stderr)
            return 1
        print(f"OK    {summary}")
        return 0
    CONTRACT.write_text(text)
    print(f"wrote {CONTRACT.relative_to(ROOT)}: {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
