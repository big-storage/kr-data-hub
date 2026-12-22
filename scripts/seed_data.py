#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""초기 데이터 적재: data/seeds/*.py -> data/datasets/*.json

각 seed 모듈은 DATASET dict 를 정의한다. 공통 필드 누락·중복 id·개인정보 패턴을 검사한다.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMON = ["id", "title", "category", "region", "summary", "deadline_or_schedule",
          "benefit_or_price", "conditions", "source_url", "verified_at"]
PII_PATTERNS = [
    re.compile(r"(?<!\d)01[016789][-\s]\d{3,4}[-\s]\d{4}(?!\d)"),
    re.compile(r"(?<!\d)\d{6}-[1-4]\d{6}(?!\d)"),
    re.compile(r"장대현|김다영|jangdaehyeon|@jangdaehyeon"),
]


def load_seed(path: Path):
    spec = importlib.util.spec_from_file_location("seed_" + path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.DATASET


def main():
    seeds = sorted((ROOT / "data" / "seeds").glob("*.py"))
    out_dir = ROOT / "data" / "datasets"
    out_dir.mkdir(parents=True, exist_ok=True)
    errors = []
    for p in seeds:
        ds = load_seed(p)
        slug = ds["dataset"]
        ids = set()
        for it in ds["items"]:
            for k in COMMON:
                if not str(it.get(k, "")).strip():
                    errors.append(f"{slug}:{it.get('id')} missing {k}")
            if it["id"] in ids:
                errors.append(f"{slug}: duplicate id {it['id']}")
            ids.add(it["id"])
            blob = json.dumps(it, ensure_ascii=False)
            for pat in PII_PATTERNS:
                if pat.search(blob):
                    errors.append(f"{slug}:{it['id']} PII pattern {pat.pattern}")
        ds["item_count"] = len(ds["items"])
        with (out_dir / f"{slug}.json").open("w", encoding="utf-8") as f:
            json.dump(ds, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"{slug}: {len(ds['items'])} items")
    if errors:
        print("VALIDATION ERRORS:", file=sys.stderr)
        for e in errors:
            print(" -", e, file=sys.stderr)
        return 1
    print(f"seeded {len(seeds)} datasets -> {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
