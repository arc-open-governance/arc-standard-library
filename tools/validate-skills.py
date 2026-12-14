#!/usr/bin/env python3
"""Strict validator for ARC Standard Library skills (Skills.sh, ClawHub, Claude Code, Codex, Cursor).

Checks every skills/<slug>/SKILL.md for:
  1. Valid YAML frontmatter delimiters (--- ... ---)
  2. Required fields: name (matches directory slug), description, version
  3. Strict Skills.sh YAML compatibility (no unquoted ': ' inside single-line description)
  4. Zero duplicate slugs and exact catalog.json parity
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
CATALOG_PATH = ROOT / "catalog.json"


def validate() -> int:
    errors: list[str] = []
    dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not dirs:
        print("FAIL: no skill directories found", file=sys.stderr)
        return 1

    slugs: set[str] = set()
    for sd in dirs:
        slug = sd.name
        slugs.add(slug)
        sf = sd / "SKILL.md"
        if not sf.exists():
            errors.append(f"{slug}: missing SKILL.md")
            continue
        txt = sf.read_text(encoding="utf-8")
        if not txt.startswith("---"):
            errors.append(f"{slug}: missing YAML frontmatter")
            continue
        parts = txt.split("---", 2)
        if len(parts) < 3:
            errors.append(f"{slug}: unclosed YAML frontmatter")
            continue
        fm = parts[1]
        name_m = re.search(r"^name:\s*([^\s#]+)", fm, re.M)
        if not name_m:
            errors.append(f"{slug}: missing frontmatter name")
        elif name_m.group(1).strip('"').strip("'") != slug:
            errors.append(f"{slug}: frontmatter name '{name_m.group(1)}' != directory '{slug}'")

        desc_m = re.search(r"^description:\s*(.+)$", fm, re.M)
        if not desc_m:
            errors.append(f"{slug}: missing frontmatter description")
        else:
            dv = desc_m.group(1).strip()
            if dv not in (">", ">-", "|", "|-"):
                quoted = (dv.startswith('"') and dv.endswith('"')) or (dv.startswith("'") and dv.endswith("'"))
                if not quoted and (": " in dv or "#" in dv):
                    errors.append(f"{slug}: unquoted colon/hash in single-line YAML description (breaks strict Skills.sh parser)")

        ver_m = re.search(r"^version:\s*([^\s#]+)", fm, re.M)
        if not ver_m:
            errors.append(f"{slug}: missing frontmatter version")

    if not CATALOG_PATH.exists():
        errors.append("catalog.json: missing")
    else:
        cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        cat_slugs = {s["slug"] for s in (cat.get("skills") or []) if isinstance(s, dict) and s.get("slug")}
        if cat_slugs != slugs:
            errors.append(f"catalog.json mismatch: missing={sorted(slugs - cat_slugs)} extra={sorted(cat_slugs - slugs)}")
        if cat.get("total_skills") != len(slugs):
            errors.append(f"catalog.json total_skills={cat.get('total_skills')} != {len(slugs)}")
        if cat.get("domains_covered") != 10:
            errors.append(f"catalog.json domains_covered={cat.get('domains_covered')} != 10")

    if errors:
        for e in errors:
            print("FAIL:", e, file=sys.stderr)
        return 1

    print(f"PASS: {len(slugs)}/{len(slugs)} skills validated cleanly (strict YAML + catalog.json parity + 10/10 domains)")
    return 0


if __name__ == "__main__":
    raise SystemExit(validate())
