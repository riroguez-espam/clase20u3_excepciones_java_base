#!/usr/bin/env python3
"""Hook PreToolUse para validar manejo seguro de excepciones en archivos Java."""

import json
import os
import re
import sys

EMPTY_CATCH_RE = re.compile(r"catch\s*\([^)]+\)\s*\{\s*\}", re.MULTILINE)
GENERIC_CATCH_RE = re.compile(
    r"catch\s*\(\s*(?:java\.lang\.)?(Throwable|Error)\b", re.MULTILINE
)


def extract_path(args: dict) -> str:
    for key in ("Path", "path", "TargetFile", "file_path", "FilePath"):
        val = args.get(key)
        if isinstance(val, str) and val:
            return val
    return ""


def extract_code_fragments(args: dict) -> list[str]:
    fragments: list[str] = []
    for key in ("Content", "content", "Replacement", "replacement"):
        val = args.get(key)
        if isinstance(val, str) and val:
            fragments.append(val)

    edits = args.get("Edits") or args.get("edits")
    if isinstance(edits, list):
        for item in edits:
            if isinstance(item, dict):
                rep = item.get("Replacement") or item.get("replacement")
                if isinstance(rep, str) and rep:
                    fragments.append(rep)
    return fragments


def main() -> None:
    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"decision": "allow"}))
        return

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        print(json.dumps({"decision": "allow"}))
        return

    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    target_path = extract_path(args)

    if not target_path.lower().endswith(".java"):
        print(json.dumps({"decision": "allow"}))
        return

    filename = os.path.basename(target_path)
    fragments = extract_code_fragments(args)
    combined = "\n".join(fragments)

    if EMPTY_CATCH_RE.search(combined):
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "reason": (
                        f"[Hook] Detuve la edicion en {filename}: "
                        "no se permiten bloques catch (...) {} vacios."
                    ),
                }
            )
        )
        return

    match_generic = GENERIC_CATCH_RE.search(combined)
    if match_generic:
        exc_name = match_generic.group(1)
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "reason": (
                        f"[Hook] Detuve la edicion en {filename}: "
                        f"no se permite captura generica catch ({exc_name} ...); "
                        "usa una excepcion especifica."
                    ),
                }
            )
        )
        return

    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
