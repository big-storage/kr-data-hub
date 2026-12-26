#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""크레딧 최소화 일일 갱신 스크립트 (브라우저 미사용, 30개 데이터셋 기준).

하는 일
  1. config/sources.json 에 등록된 공개 페이지(기존 4개 + 2026-12-22 추가 10개 + 2026-12-23 추가 10개 감시원)를
     가벼운 HTTP GET(urllib)으로 점검하고 해시 변화만 기록한다(data/state/watch_state.json).
  2. 파서가 지정된 출처(소비자24 리콜뉴스)는 새 공고를 추출해
     data/datasets/consumer-recalls-safety.json 에 병합한다.
  3. 로컬 워크스페이스의 검증된 기록
       - scheduled-actions/📋-오늘의-이벤트-리스트업/notes-YYYY-MM-DD.md  (§1 로그인 없이 응모 가능 표)
       - scheduled-actions/🎁-공공기관-퀴즈-자동-응모/notes.md          (최근 응모 기록 줄)
     에서 새 이벤트를 추출해 data/datasets/public-events-quizzes.json 에 병합한다.
     개인정보(전화번호·이름 등)가 감지된 줄은 건너뛴다.
  4. scripts/build_site.py 를 호출해 정적 사이트 전체(30개 데이터셋의 API·CSV·HTML·history 스냅샷)를 재생성한다.
  5. 변경이 있으면 git add/commit/push. 변경이 없으면 아무것도 커밋하지 않는다.

사용:  python3 scripts/daily_update.py [--dry-run] [--no-push] [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html as htmlmod
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

KST = dt.timezone(dt.timedelta(hours=9))
ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (compatible; KRDataHubBot/1.0; +https://big-storage.github.io/kr-data-hub/)"
PII = [
    re.compile(r"(?<!\d)01[016789][-\s]\d{3,4}[-\s]\d{4}(?!\d)"),
    re.compile(r"(?<!\d)\d{6}-[1-4]\d{6}(?!\d)"),
    re.compile(r"장대현|김다영|jangdaehyeon|@jangdaehyeon"),
]


def now_kst():
    return dt.datetime.now(KST).replace(microsecond=0)


def fetch(url: str, timeout: int = 15):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as e:
        return e


def clean(text: str) -> str:
    text = text.replace("**", "").strip()
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def has_pii(text: str) -> bool:
    return any(p.search(text) for p in PII)


def load_json(path: Path, default):
    if path.exists():
        with path.open(encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


# --------------------------------------------------------------------------- #
# 파서
# --------------------------------------------------------------------------- #
def parse_consumer24_recalls(raw: bytes):
    """소비자24 리콜뉴스 목록 HTML -> [{idx,title,url,producer,date}]"""
    text = raw.decode("utf-8", errors="ignore")
    out = []
    # 한 행: 제목 셀(<td class="title"> ... <span>제목</span> ... </td>) + 생산기관 <td> + 날짜 <td class="m-hide">
    pat = re.compile(
        r'<td class="title">.*?<a href="([^"]+)">\s*<span>(.*?)</span>.*?</td>\s*<td>(.*?)</td>\s*<td class="m-hide">\s*([\d-]{10})\s*</td>',
        re.S,
    )
    for m in pat.finditer(text):
        href, title, producer, date = m.groups()
        href = htmlmod.unescape(href)
        idx = ""
        mi = re.search(r"recallNewsIdx=(\d+)", href)
        if mi:
            idx = mi.group(1)
        title = clean(htmlmod.unescape(re.sub(r"<[^>]+>", "", title)))
        producer = clean(htmlmod.unescape(re.sub(r"<[^>]+>", "", producer)))
        if not title or has_pii(title):
            continue
        url = href if href.startswith("http") else "https://www.consumer.go.kr" + href
        out.append({"idx": idx, "title": title, "url": url, "producer": producer, "date": date})
    return out


def recall_item(rec, today):
    cat = "소비자24 리콜뉴스"
    rid = "c24-recall-" + (rec["idx"] or re.sub(r"[^0-9]", "", rec["date"]) + "-" + hashlib.md5(rec["title"].encode()).hexdigest()[:6])
    return {
        "id": rid,
        "title": rec["title"],
        "category": cat,
        "region": "전국",
        "summary": f"{rec['producer'] or '소비자24'}가 {rec['date']} 공개한 리콜뉴스.",
        "deadline_or_schedule": f"{rec['date']} 공고",
        "benefit_or_price": "리콜·회수 조치 안내",
        "conditions": "상세 제품·조치 내용은 소비자24 원문 확인",
        "source_url": rec["url"],
        "verified_at": today,
        "host": rec["producer"],
        "recall_idx": rec["idx"],
    }


def parse_event_notes(text: str, today: str):
    """notes-YYYY-MM-DD.md 의 '## 1. 로그인 없이 바로 응모 가능' 아래 표에서 이벤트 추출."""
    items = []
    lines = text.splitlines()
    in_sec1 = False
    for line in lines:
        if line.startswith("## "):
            in_sec1 = line.startswith("## 1.") or "로그인 없이" in line
            continue
        if not in_sec1 or not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        if cells[0].startswith("---") or "마감" in cells[0] or "마감" in cells[1]:
            continue
        deadline, name, prize, cond, link_cell = cells[0], cells[1], cells[2], cells[3], cells[4]
        deadline, name, prize, cond = clean(deadline), clean(name), clean(prize), clean(cond)
        if not name or len(name) < 4:
            continue
        m = re.search(r"https?://[^\s)<>\"']+", link_cell)
        url = m.group(0) if m else ""
        if not url:
            continue
        blob = " ".join([deadline, name, prize, cond, url])
        if has_pii(blob):
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", hashlib.md5(url.encode()).hexdigest()[:8])
        items.append({
            "id": "feed-" + slug,
            "title": name[:120],
            "category": "이벤트" if ("퀴즈" not in name and "설문" not in name) else ("퀴즈" if "퀴즈" in name else "설문"),
            "region": "전국",
            "summary": f"{name} — {prize}" if prize else name,
            "deadline_or_schedule": deadline or "공지 확인",
            "benefit_or_price": prize or "공지 확인",
            "conditions": cond or "원문 확인",
            "source_url": url,
            "verified_at": today,
            "apply_url": url,
            "feed_source": "local-event-notes",
        })
    return items


def parse_quiz_notes(text: str, today: str):
    """공공기관 퀴즈 notes.md 의 줄 단위 기록에서 최근 3일 이내 응모 건 추출."""
    items = []
    cutoff = (dt.date.fromisoformat(today) - dt.timedelta(days=2)).isoformat()
    for line in text.splitlines():
        if not line.startswith("- "):
            continue
        if "⛔" in line or "공유 글 발행" in line or "사용자 직접" in line:
            continue
        parts = [p.strip() for p in line[2:].split(" | ")]
        if len(parts) < 4:
            continue
        d0 = parts[0][:10]
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", d0) or d0 < cutoff or d0 > today:
            continue
        name, url = parts[1], parts[2]
        m = re.search(r"https?://[^\s)<>\"']+", url)
        url = m.group(0) if m else ""
        if not url or "tistory.com" in url or "공유 글" in name:
            continue
        if any(bad in url.lower() for bad in ("timesamo.com",)):
            continue
        rest = " | ".join(parts[3:])
        if "폼" in name[:4] or name.startswith("("):
            continue
        prize = ""
        mp = re.search(r"경품\s*:\s*([^|]+)", rest)
        if mp:
            prize = clean(mp.group(1))
        md = re.search(r"(마감|기간)\s*:?\s*([^|]+)", rest)
        sched = clean(md.group(0)) if md else ""
        if has_pii(line) or len(name) < 4:
            continue
        items.append({
            "id": "quiznote-" + hashlib.md5((name + url).encode()).hexdigest()[:8],
            "title": clean(name)[:140],
            "category": "퀴즈/설문",
            "region": "전국",
            "summary": clean(name)[:200] + (f" — 경품: {prize}" if prize else ""),
            "deadline_or_schedule": sched or "공지 확인",
            "benefit_or_price": prize or "공지 확인",
            "conditions": "참여 조건·정답은 공지 원문 확인",
            "source_url": url,
            "verified_at": d0,
            "feed_source": "local-quiz-notes",
        })
    return items


# --------------------------------------------------------------------------- #
# 병합
# --------------------------------------------------------------------------- #
def merge_items(dataset_path: Path, new_items, now_iso: str):
    ds = load_json(dataset_path, None)
    if ds is None:
        return 0
    existing_ids = {i["id"] for i in ds.get("items", [])}
    existing_urls = {i.get("source_url", "").rstrip("/") for i in ds.get("items", [])}
    existing_titles = {re.sub(r"\W+", "", i.get("title", "")) for i in ds.get("items", [])}
    added = 0
    for it in new_items:
        key_title = re.sub(r"\W+", "", it["title"])
        if it["id"] in existing_ids or it["source_url"].rstrip("/") in existing_urls:
            continue
        if key_title and any(key_title[:14] == t[:14] for t in existing_titles if t):
            continue
        # 핵심 필드 확인
        if not all(str(it.get(k, "")).strip() for k in
                   ("id", "title", "category", "region", "summary", "deadline_or_schedule",
                    "benefit_or_price", "conditions", "source_url", "verified_at")):
            continue
        ds["items"].append(it)
        existing_ids.add(it["id"])
        existing_urls.add(it["source_url"].rstrip("/"))
        existing_titles.add(key_title)
        added += 1
    if added:
        ds["item_count"] = len(ds["items"])
        ds["updated_at"] = now_iso
        save_json(dataset_path, ds)
    return added


def git(args, cwd=ROOT):
    return subprocess.run(["git"] + args, cwd=str(cwd), capture_output=True, text=True)


INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
SITE_BASE = "https://big-storage.github.io/kr-data-hub"
SITE_HOST = "big-storage.github.io"
INDEXNOW_CORE_PATHS = [
    "", "llms.txt", "llms-full.txt", "openapi.json", "sitemap.xml", "robots.txt",
    "api/v1/manifest.json", ".well-known/ai-plugin.json", ".well-known/mcp.json",
]


def submit_indexnow(changed_slugs=()):
    """IndexNow(Bing·ChatGPT Search·Copilot 등)에 갱신 URL 제출. 실패해도 예외를 밖으로 던지지 않는다.

    GitHub Pages 프로젝트 사이트는 호스트 루트에 파일을 둘 수 없으므로 keyLocation(= {SITE_BASE}/{key}.txt)을 함께 보낸다.
    """
    cfg_path = ROOT / "config" / "indexnow.json"
    if not cfg_path.exists():
        return {"status": "skipped", "reason": "config/indexnow.json 없음"}
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return {"status": "skipped", "reason": f"config 오류: {e}"}
    key = str(cfg.get("key", "")).strip()
    if cfg.get("enabled") is False or not re.fullmatch(r"[A-Za-z0-9-]{8,128}", key):
        return {"status": "skipped", "reason": "key 없음/비활성"}
    key_location = str(cfg.get("key_location") or f"{SITE_BASE}/{key}.txt")
    paths = list(INDEXNOW_CORE_PATHS)
    for slug in changed_slugs:
        paths += [f"datasets/{slug}/", f"api/v1/{slug}.json", f"data/{slug}.csv"]
    urls = [f"{SITE_BASE}/{p}" for p in paths]
    payload = {"host": SITE_HOST, "key": key, "keyLocation": key_location, "urlList": urls}
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return {"submitted": len(urls), "status": r.status, "key_location": key_location}
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode("utf-8", "replace")[:300]
        except Exception:  # noqa: BLE001
            body = ""
        return {"submitted": len(urls), "status": e.code, "error": body, "key_location": key_location}
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return {"submitted": len(urls), "status": "error", "error": str(e)[:200], "key_location": key_location}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="파일·git 변경 없이 점검 결과만 출력")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--no-indexnow", action="store_true", help="IndexNow 제출 생략")
    ap.add_argument("--date", default=None, help="기준 날짜(YYYY-MM-DD, KST). 기본 오늘")
    ap.add_argument("--workspace", default=os.environ.get("KR_DATA_HUB_WORKSPACE", "/workspace"))
    a = ap.parse_args()

    now = now_kst()
    today = a.date or now.strftime("%Y-%m-%d")
    now_iso = now.isoformat()
    state_dir = ROOT / "data" / "state"
    watch_state = load_json(state_dir / "watch_state.json", {})
    cfg = load_json(ROOT / "config" / "sources.json", {"watch": [], "parsers": []})
    report = {"checked_at": now_iso, "date": today, "watch": [], "added": {}, "errors": []}

    # 1) 공개 페이지 점검 + 리콜 파서
    for src in cfg.get("watch", []):
        url = src["url"]
        raw = fetch(url)
        if isinstance(raw, Exception):
            report["watch"].append({"name": src.get("name", url), "url": url, "status": "error", "error": str(raw)[:120]})
            watch_state[url] = {"sha256": watch_state.get(url, {}).get("sha256", ""), "checked_at": now_iso, "status": "error"}
            continue
        digest = hashlib.sha256(raw).hexdigest()
        prev = watch_state.get(url, {}).get("sha256", "")
        changed = bool(prev) and prev != digest
        watch_state[url] = {"sha256": digest, "checked_at": now_iso, "status": "ok", "bytes": len(raw)}
        report["watch"].append({"name": src.get("name", url), "url": url, "status": "ok", "changed": changed})
        if src.get("parser") == "consumer24_recalls" and not a.dry_run:
            recs = parse_consumer24_recalls(raw)
            items = [recall_item(r, today) for r in recs[:20]]
            n = merge_items(ROOT / "data/datasets/consumer-recalls-safety.json", items, now_iso)
            report["added"]["consumer-recalls-safety"] = report["added"].get("consumer-recalls-safety", 0) + n

    # 2) 로컬 워크스페이스 기록 병합
    ws = Path(a.workspace)
    event_note = ws / "scheduled-actions" / "📋-오늘의-이벤트-리스트업" / f"notes-{today}.md"
    quiz_note = ws / "scheduled-actions" / "🎁-공공기관-퀴즈-자동-응모" / "notes.md"
    feed_items = []
    if event_note.exists():
        try:
            feed_items += parse_event_notes(event_note.read_text(encoding="utf-8"), today)
        except Exception as e:  # noqa: BLE001
            report["errors"].append(f"event notes: {e}")
    else:
        report["watch"].append({"name": "오늘 이벤트 노트", "url": str(event_note), "status": "missing"})
    if quiz_note.exists():
        try:
            feed_items += parse_quiz_notes(quiz_note.read_text(encoding="utf-8"), today)
        except Exception as e:  # noqa: BLE001
            report["errors"].append(f"quiz notes: {e}")
    report["parsed_local_items"] = len(feed_items)
    if feed_items and not a.dry_run:
        n = merge_items(ROOT / "data/datasets/public-events-quizzes.json", feed_items, now_iso)
        report["added"]["public-events-quizzes"] = report["added"].get("public-events-quizzes", 0) + n

    if a.dry_run:
        report["mode"] = "dry-run"
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    save_json(state_dir / "watch_state.json", watch_state)

    # 3) 사이트 재생성
    r = subprocess.run([sys.executable, str(ROOT / "scripts/build_site.py"), "--date", today], capture_output=True, text=True)
    report["build"] = {"returncode": r.returncode, "stdout": r.stdout.strip()[-800:], "stderr": r.stderr.strip()[-400:]}
    if r.returncode != 0:
        report["errors"].append("build_site failed")
        save_json(state_dir / "last_run.json", report)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1

    # 4) git commit / push (변경분만)
    git(["add", "-A"])
    diff = git(["diff", "--cached", "--quiet"])
    changed = diff.returncode != 0
    report["git"] = {"changed": changed}
    if changed:
        msg = f"data: daily update {today} (added {sum(report['added'].values())} items)"
        c = git(["commit", "-m", msg])
        report["git"]["commit"] = c.stdout.strip().splitlines()[-1] if c.stdout.strip() else c.stderr.strip()[:200]
        if not a.no_push:
            p = git(["push", "origin", "HEAD"])
            report["git"]["push"] = "ok" if p.returncode == 0 else (p.stderr.strip()[-200:] or "failed")
            if p.returncode == 0 and not a.no_indexnow:
                changed_slugs = [s for s, n in report.get("added", {}).items() if n]
                report["indexnow"] = submit_indexnow(changed_slugs)
    save_json(state_dir / "last_run.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
