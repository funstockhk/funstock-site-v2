#!/usr/bin/env python3
"""Exit 1 when a site config is missing a required field from docs/config.schema.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "docs" / "config.schema.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def is_blank(value, schema: dict) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        if int(schema.get("minLength", 1)) == 0:
            return False
        return value.strip() == ""
    if isinstance(value, list):
        return len(value) < int(schema.get("minItems", 0))
    return False


def check(schema: dict, data, path: str = "$") -> list[str]:
    errors = []
    expected = schema.get("type")
    if expected == "object":
        if not isinstance(data, dict):
            return [f"{path} 应为 object"]
        for key in schema.get("required", []):
            if key not in data:
                errors.append(f"缺少必填项 {path}.{key}")
                continue
            sub = schema.get("properties", {}).get(key, {})
            if is_blank(data[key], sub):
                errors.append(f"必填项为空 {path}.{key}")
                continue
            errors.extend(check(sub, data[key], f"{path}.{key}"))
        return errors
    if expected == "array":
        if not isinstance(data, list):
            return [f"{path} 应为 array"]
        minimum = int(schema.get("minItems", 0))
        if len(data) < minimum:
            errors.append(f"{path} 至少需要 {minimum} 项")
        item_schema = schema.get("items")
        if item_schema:
            for index, item in enumerate(data):
                errors.extend(check(item_schema, item, f"{path}[{index}]"))
        return errors
    if expected == "string":
        if not isinstance(data, str):
            return [f"{path} 应为 string"]
        if len(data.strip()) < int(schema.get("minLength", 0)):
            return [f"必填项为空 {path}"]
        return errors
    if expected == "boolean":
        if not isinstance(data, bool):
            return [f"{path} 应为 boolean"]
        return errors
    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python3 scripts/check_config.py config/<name>.json", file=sys.stderr)
        return 2
    target = Path(argv[1])
    if not target.is_file():
        print(f"找不到配置 {target}", file=sys.stderr)
        return 1
    schema = load_json(SCHEMA_PATH)
    data = load_json(target)
    errors = check(schema, data)
    if errors:
        print(f"FAIL {target} {len(errors)}")
        for item in errors:
            print(" -", item)
        return 1
    print(f"PASS {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
