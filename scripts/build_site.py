#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한국 로컬 데이터 허브 (kr-data-hub) 정적 사이트 빌더.

data/datasets/*.json 을 읽어 아래를 전부 재생성한다. 파이썬 표준 라이브러리만 사용.
  - index.html, datasets/<slug>/index.html, 404.html
  - api/v1/<slug>.json, api/v1/manifest.json, api/v1/history/<YYYY-MM-DD>/<slug>.json
  - data/<slug>.csv
  - llms.txt, llms-full.txt, openapi.json, sitemap.xml, robots.txt

사용:  python3 scripts/build_site.py [--date YYYY-MM-DD] [--root PATH] [--no-history]
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

BASE_URL = "https://big-storage.github.io/kr-data-hub"
SITE_NAME = "한국 로컬 데이터 허브"
SITE_NAME_EN = "KR Data Hub"
SCHEMA_VERSION = "1.0"
KST = dt.timezone(dt.timedelta(hours=9))

ORDER = [
    "childbirth-benefits",
    "mart-discounts-holidays",
    "public-events-quizzes",
    "housing-subscriptions",
    "youth-welfare-grants",
    "hospital-night-pharmacy",
    "popup-festivals",
    "telecom-card-promos",
    "school-daycare-calendar",
    "consumer-recalls-safety",
    "yearend-tax-guide-kr",
    "kr-rail-highway-info",
    "kr-holidays-2027",
    "kr-savings-rates",
    "kr-parking-rates",
    "kr-transit-passes",
    "kr-health-checkups",
    "kr-subscription-plans",
    "kr-winter-resorts",
    "kr-exam-schedules-2027",
    "kr-tax-calendar-2027",
    "kr-minimum-wage-2027",
    "kr-social-insurance-rates",
    "kr-electricity-gas-rates",
    "kr-parcel-postal-rates",
    "kr-national-recreation-forests",
    "kr-passport-guide",
    "kr-traffic-fines",
    "kr-car-inspection",
    "kr-waste-disposal-guide",
]

COMMON_FIELDS = [
    "id",
    "title",
    "category",
    "region",
    "summary",
    "deadline_or_schedule",
    "benefit_or_price",
    "conditions",
    "source_url",
    "verified_at",
]

DEFAULT_POLICY = (
    "모든 항목은 공개된 공식·공공 출처에서 확인한 사실만 담습니다. "
    "지어낸 수치나 예시 데이터는 넣지 않으며, 항목마다 source_url 과 verified_at(확인일)을 기록합니다. "
    "개인정보는 포함하지 않습니다. 신청·이용 전에는 원문에서 최신 조건을 다시 확인하세요."
)


# --------------------------------------------------------------------------- #
# 데이터 로드
# --------------------------------------------------------------------------- #
def load_datasets(root: Path):
    ddir = root / "data" / "datasets"
    datasets = {}
    for p in sorted(ddir.glob("*.json")):
        with p.open(encoding="utf-8") as f:
            ds = json.load(f)
        slug = ds.get("dataset") or p.stem
        ds["dataset"] = slug
        ds.setdefault("schema_version", SCHEMA_VERSION)
        ds.setdefault("source_policy", DEFAULT_POLICY)
        ds.setdefault("faqs", [])
        ds.setdefault("sources", [])
        items = []
        seen_ids = set()
        for raw in ds.get("items", []):
            it = dict(raw)
            for k in COMMON_FIELDS:
                if it.get(k) is None:
                    it[k] = ""
                it[k] = str(it[k]).strip()
            if not it["id"]:
                it["id"] = re.sub(r"[^a-z0-9]+", "-", it["title"].lower()).strip("-")[:48]
            base = it["id"]
            n = 2
            while it["id"] in seen_ids:
                it["id"] = f"{base}-{n}"
                n += 1
            seen_ids.add(it["id"])
            if not it["verified_at"]:
                it["verified_at"] = ds.get("updated_at", "")[:10]
            items.append(it)
        ds["items"] = items
        ds["item_count"] = len(items)
        datasets[slug] = ds
    ordered = [datasets[s] for s in ORDER if s in datasets]
    ordered += [ds for s, ds in datasets.items() if s not in ORDER]
    return ordered


def extra_keys(items):
    common = set(COMMON_FIELDS)
    keys = []
    for it in items:
        for k in it:
            if k not in common and k not in keys:
                keys.append(k)
    return keys


# --------------------------------------------------------------------------- #
# JSON / CSV / API
# --------------------------------------------------------------------------- #
def api_payload(ds):
    out = {
        "dataset": ds["dataset"],
        "title": ds["title"],
        "description": ds["description"],
        "updated_at": ds["updated_at"],
        "source_policy": ds["source_policy"],
        "schema_version": ds["schema_version"],
        "item_count": ds["item_count"],
        "items": ds["items"],
    }
    for key in ("short_title", "category_group", "homepage", "keywords", "sources", "faqs"):
        if ds.get(key):
            out[key] = ds[key]
    return out


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def write_csv(path: Path, ds):
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = extra_keys(ds["items"])
    cols = COMMON_FIELDS + keys
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for it in ds["items"]:
            w.writerow([it.get(c, "") for c in cols])


# --------------------------------------------------------------------------- #
# HTML 공통
# --------------------------------------------------------------------------- #
CSS = r"""
:root{--bg:#f6f7f9;--panel:#ffffff;--ink:#14181f;--sub:#55606f;--line:#dde2e8;--accent:#1558d6;--accent-soft:#e8f0fe;--chip:#eef1f5;--ok:#0b7a4b;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}
@media (prefers-color-scheme: dark){:root{--bg:#0f1216;--panel:#171c22;--ink:#e8edf3;--sub:#9aa6b5;--line:#2a323c;--accent:#7fb0ff;--accent-soft:#1c2a42;--chip:#232b35;--ok:#5fd39b;}}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",Segoe UI,Roboto,sans-serif;line-height:1.55;font-size:15px;-webkit-text-size-adjust:100%}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1120px;margin:0 auto;padding:0 18px}
header.top{background:var(--panel);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:10}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:54px;flex-wrap:wrap}
.brand{font-weight:700;color:var(--ink);font-size:16px;letter-spacing:-.01em}
.brand small{color:var(--sub);font-weight:500;margin-left:6px;font-size:12px}
nav.top a{color:var(--sub);margin-left:14px;font-size:13px;white-space:nowrap}
nav.top a:hover{color:var(--accent)}
main{padding:26px 0 60px}
h1{font-size:28px;line-height:1.25;letter-spacing:-.02em;margin:0 0 8px}
h2{font-size:19px;letter-spacing:-.01em;margin:34px 0 12px}
h3{font-size:15px;margin:0 0 4px;letter-spacing:-.01em}
.lede{color:var(--sub);margin:0 0 18px;max-width:820px}
.meta-row{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
.chip{display:inline-block;background:var(--chip);color:var(--sub);border-radius:999px;padding:3px 10px;font-size:12px;white-space:nowrap}
.chip.ok{color:var(--ok)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:16px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:14px;margin-top:16px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;display:flex;flex-direction:column;gap:8px;min-width:0}
.card:hover{border-color:var(--accent)}
.card .top{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.card h2{margin:0;font-size:17px}
.card h2 a{color:var(--ink)}
.card p{margin:0;color:var(--sub);font-size:13.5px}
.card .links{display:flex;flex-wrap:wrap;gap:10px;font-size:12.5px;margin-top:auto;padding-top:6px}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 16px;min-width:120px;flex:1 1 120px}
.stat b{display:block;font-size:22px;letter-spacing:-.02em}
.stat span{color:var(--sub);font-size:12px}
code,pre{font-family:var(--mono);font-size:12.5px}
pre{background:#0d1117;color:#e6edf3;border-radius:10px;padding:14px 16px;overflow:auto;line-height:1.5;border:1px solid #222b36}
:root:not(.dark) pre{background:#121821}
code{background:var(--chip);padding:1px 5px;border-radius:4px}
pre code{background:none;padding:0}
.toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:14px 0 10px}
.toolbar input[type=search]{flex:1 1 240px;min-width:0;padding:9px 12px;border:1px solid var(--line);border-radius:9px;background:var(--panel);color:var(--ink);font-size:14px}
.toolbar select{padding:9px 10px;border:1px solid var(--line);border-radius:9px;background:var(--panel);color:var(--ink);font-size:14px}
.toolbar .count{color:var(--sub);font-size:12.5px;white-space:nowrap}
.table-wrap{overflow-x:auto;background:var(--panel);border:1px solid var(--line);border-radius:12px}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{text-align:left;vertical-align:top;padding:11px 12px;border-bottom:1px solid var(--line)}
th{background:var(--chip);color:var(--sub);font-size:12px;font-weight:600;white-space:nowrap;position:sticky;top:0}
tr:last-child td{border-bottom:0}
td.title{min-width:220px}
td.title a{font-weight:600}
td .sub{display:block;color:var(--sub);font-size:12.5px;margin-top:3px}
td .lab{display:none}
.badge{display:inline-block;font-size:11.5px;background:var(--chip);color:var(--sub);padding:1px 7px;border-radius:999px;margin-right:4px;white-space:nowrap}
.answer{display:block;margin-top:5px;color:var(--ok);font-size:12.5px}
.empty{padding:22px;text-align:center;color:var(--sub)}
details.faq{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:8px 0}
details.faq summary{cursor:pointer;font-weight:600}
details.faq p{margin:8px 0 0;color:var(--sub)}
footer{border-top:1px solid var(--line);padding:22px 0 40px;color:var(--sub);font-size:12.5px;background:var(--panel)}
ul.sources{padding-left:18px;margin:6px 0}
ul.sources li{margin:3px 0;font-size:13px}
@media (max-width:760px){
  h1{font-size:23px}
  body{font-size:14.5px}
  table,thead,tbody,tr,td{display:block;width:100%}
  thead{display:none}
  .table-wrap{border:0;background:transparent;overflow:visible}
  tr{background:var(--panel);border:1px solid var(--line);border-radius:12px;margin-bottom:10px;padding:6px 2px}
  td{border:0;padding:6px 14px;display:grid;grid-template-columns:72px 1fr;gap:8px}
  td.title{min-width:0;border-bottom:1px solid var(--line);padding-bottom:9px;margin-bottom:4px;display:block}
  td.title .lab{display:none}
  td .lab{display:block;color:var(--sub);font-size:11.5px;padding-top:2px}
  td > .v{min-width:0;overflow-wrap:anywhere}
  td:empty{display:none}
}
"""


def esc(s):
    return html.escape(str(s or ""), quote=True)


def page_shell(title, desc, canonical, body, jsonld_blocks=(), url_path=""):
    ld = "\n".join(
        '<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False) + "</script>"
        for b in jsonld_blocks
    )
    depth = len([p for p in url_path.split("/") if p])
    home = "" if depth == 0 else "../" * depth
    # 상대 경로로 사이트 내 이동 (깊이 0: index.html, 깊이 2: datasets/<slug>/index.html)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(canonical)}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<style>{CSS}</style>
{ld}
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{home}index.html">{SITE_NAME} <small>{SITE_NAME_EN}</small></a>
  <nav class="top">
    <a href="{home}index.html#datasets">데이터셋</a>
    <a href="{home}api/v1/manifest.json">manifest.json</a>
    <a href="{home}llms.txt">llms.txt</a>
    <a href="{home}openapi.json">openapi.json</a>
  </nav>
</div></header>
{body}
<footer><div class="wrap">
  <p>{SITE_NAME} · 공개 출처에서 확인한 사실만 정리합니다. 항목마다 확인일(verified_at)과 원문 링크(source_url)가 있습니다. 신청·이용 전에 원문의 최신 조건을 확인하세요.</p>
  <p>API·AI 안내: <a href="{home}llms.txt">llms.txt</a> · <a href="{home}llms-full.txt">llms-full.txt</a> · <a href="{home}openapi.json">openapi.json</a> · <a href="{home}api/v1/manifest.json">manifest.json</a> · <a href="{home}sitemap.xml">sitemap.xml</a></p>
</div></footer>
</body>
</html>
"""


def dataset_jsonld(ds):
    base = BASE_URL
    slug = ds["dataset"]
    return {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": ds["title"],
        "description": ds["description"],
        "url": f"{base}/datasets/{slug}/",
        "identifier": slug,
        "version": ds["schema_version"],
        "dateModified": ds["updated_at"],
        "inLanguage": "ko",
        "isAccessibleForFree": True,
        "creator": {"@type": "Organization", "name": SITE_NAME, "url": base + "/"},
        "keywords": ds.get("keywords") or [],
        "license": f"{base}/datasets/{slug}/#이용-안내",
        "distribution": [
            {
                "@type": "DataDownload",
                "encodingFormat": "application/json",
                "contentUrl": f"{base}/api/v1/{slug}.json",
            },
            {
                "@type": "DataDownload",
                "encodingFormat": "text/csv",
                "contentUrl": f"{base}/data/{slug}.csv",
            },
        ],
        "variableMeasured": COMMON_FIELDS,
    }


def webapi_jsonld(ds):
    slug = ds["dataset"]
    return {
        "@context": "https://schema.org",
        "@type": "WebAPI",
        "name": f"{ds['title']} JSON API",
        "description": ds["description"],
        "url": f"{BASE_URL}/api/v1/{slug}.json",
        "documentation": f"{BASE_URL}/datasets/{slug}/",
        "termsOfService": f"{BASE_URL}/llms.txt",
        "provider": {"@type": "Organization", "name": SITE_NAME, "url": BASE_URL + "/"},
    }


def faq_jsonld(ds):
    if not ds.get("faqs"):
        return None
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in ds["faqs"]
        ],
    }


# --------------------------------------------------------------------------- #
# 상세 페이지
# --------------------------------------------------------------------------- #
def render_item_row(it, extra_cols):
    extras = []
    for k in extra_cols:
        v = it.get(k, "")
        if not v:
            continue
        if k in ("answer", "apply_url", "phone", "address", "host", "period", "announce_date"):
            continue  # 아래에서 별도 표시
        extras.append(f'<span class="badge">{esc(k)}: {esc(v)}</span>')
    sub_bits = []
    if it.get("host"):
        sub_bits.append(esc(it["host"]))
    if it.get("apply_url") and it["apply_url"] != it["source_url"]:
        sub_bits.append(f'신청/참여: <a href="{esc(it["apply_url"])}" rel="nofollow noopener" target="_blank">{esc(it["apply_url"])}</a>')
    if it.get("phone"):
        sub_bits.append("문의 " + esc(it["phone"]))
    if it.get("address"):
        sub_bits.append(esc(it["address"]))
    sub = ("".join(f'<span class="sub">{b}</span>' for b in sub_bits))
    answer = f'<span class="answer">정답·핵심: {esc(it["answer"])}</span>' if it.get("answer") else ""
    extras_html = ("".join(f'<span class="sub">{e}</span>' for e in extras))
    cells = [
        f'<td class="title"><span class="lab">항목</span><a href="{esc(it["source_url"])}" rel="nofollow noopener" target="_blank">{esc(it["title"])}</a>'
        f'<span class="sub"><span class="badge">{esc(it["category"])}</span><span class="badge">{esc(it["region"])}</span></span>'
        f'{sub}{answer}{extras_html}</td>',
        f'<td><span class="lab">요약</span><div class="v">{esc(it["summary"])}</div></td>',
        f'<td><span class="lab">기간·일정</span><div class="v">{esc(it["deadline_or_schedule"])}</div></td>',
        f'<td><span class="lab">혜택·가격</span><div class="v">{esc(it["benefit_or_price"])}</div></td>',
        f'<td><span class="lab">조건</span><div class="v">{esc(it["conditions"])}</div></td>',
        f'<td><span class="lab">확인일</span><div class="v"><span class="chip">{esc(it["verified_at"])}</span></div></td>',
    ]
    cats = esc(it["category"])
    regs = esc(it["region"])
    search = esc((it["title"] + " " + it["category"] + " " + it["region"] + " " + it["summary"] + " " + it["conditions"]).lower())
    return (
        f'<tr data-q="{search}" data-cat="{cats}" data-reg="{regs}">' + "".join(cells) + "</tr>"
    )


def render_dataset_page(ds):
    slug = ds["dataset"]
    extras = extra_keys(ds["items"])
    cats = sorted({it["category"] for it in ds["items"] if it["category"]})
    regs = sorted({it["region"] for it in ds["items"] if it["region"]})
    rows = "\n".join(render_item_row(it, extras) for it in ds["items"])
    cat_opts = "".join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in cats)
    reg_opts = "".join(f'<option value="{esc(r)}">{esc(r)}</option>' for r in regs)
    faqs = "\n".join(
        f'<details class="faq"><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>' for f in ds.get("faqs", [])
    )
    sources = "\n".join(
        f'<li><a href="{esc(s["url"])}" rel="nofollow noopener" target="_blank">{esc(s["name"])}</a></li>'
        for s in ds.get("sources", [])
    )
    curl_ex = (
        f"curl -s {BASE_URL}/api/v1/{slug}.json | python3 -m json.tool | head -40"
    )
    updated = esc(ds["updated_at"])
    desc = esc(ds["description"])
    body = f"""<main><div class="wrap">
<p style="margin:0 0 6px"><a href="../../index.html">← 전체 데이터셋</a></p>
<h1>{esc(ds["title"])}</h1>
<p class="lede">{desc}</p>
<div class="meta-row">
  <span class="chip">총 {ds["item_count"]}건</span>
  <span class="chip">갱신 {updated}</span>
  <span class="chip">schema v{esc(ds["schema_version"])}</span>
  <span class="chip">확인일 기준 · 공개 출처만</span>
</div>
<div class="panel">
  <h3>바로 받기</h3>
  <p style="margin:4px 0 10px;color:var(--sub);font-size:13.5px">
    JSON API <a href="../../api/v1/{slug}.json">/api/v1/{slug}.json</a> ·
    CSV <a href="../../data/{slug}.csv">/data/{slug}.csv</a> ·
    날짜별 스냅샷 <code>/api/v1/history/YYYY-MM-DD/{slug}.json</code> ·
    전체 목록 <a href="../../api/v1/manifest.json">/api/v1/manifest.json</a>
  </p>
  <pre><code>{esc(curl_ex)}</code></pre>
</div>
<h2 id="items">항목 {ds["item_count"]}건</h2>
<div class="toolbar">
  <input type="search" id="q" placeholder="제목·지역·요약·조건 검색" aria-label="검색">
  <select id="fCat" aria-label="분류 필터"><option value="">전체 분류</option>{cat_opts}</select>
  <select id="fReg" aria-label="지역 필터"><option value="">전체 지역</option>{reg_opts}</select>
  <span class="count" id="cnt">총 {ds["item_count"]}건</span>
</div>
<div class="table-wrap">
<table id="tbl">
<thead><tr><th>항목</th><th>요약</th><th>기간·일정</th><th>혜택·가격</th><th>조건</th><th>확인일</th></tr></thead>
<tbody>
{rows}
</tbody>
</table>
<div class="empty" id="empty" hidden>조건에 맞는 항목이 없습니다.</div>
</div>
<h2 id="faq">자주 묻는 질문</h2>
{faqs}
<h2 id="sources">출처</h2>
<ul class="sources">{sources}</ul>
<h2 id="이용-안내">이용 안내</h2>
<p style="color:var(--sub);font-size:13.5px">{esc(ds["source_policy"])}</p>
</div></main>
<script>
(function(){{
  var q=document.getElementById('q'),fc=document.getElementById('fCat'),fr=document.getElementById('fReg'),cnt=document.getElementById('cnt'),empty=document.getElementById('empty');
  var rows=[].slice.call(document.querySelectorAll('#tbl tbody tr'));
  function apply(){{
    var t=q.value.trim().toLowerCase(),c=fc.value,r=fr.value,n=0;
    rows.forEach(function(tr){{
      var ok=(!t||tr.dataset.q.indexOf(t)>-1)&&(!c||tr.dataset.cat===c)&&(!r||tr.dataset.reg===r);
      tr.style.display=ok?'':'none'; if(ok)n++;
    }});
    cnt.textContent='총 '+n+'건'; empty.hidden=n>0;
  }}
  q.addEventListener('input',apply);fc.addEventListener('change',apply);fr.addEventListener('change',apply);
}})();
</script>"""
    blocks = [dataset_jsonld(ds), webapi_jsonld(ds), faq_jsonld(ds)]
    return page_shell(
        f"{ds['title']} — {SITE_NAME}",
        ds["description"],
        f"{BASE_URL}/datasets/{slug}/",
        body,
        [b for b in blocks if b],
        url_path="datasets/" + slug + "/",
    )


# --------------------------------------------------------------------------- #
# 메인 페이지
# --------------------------------------------------------------------------- #
def render_index(datasets, generated_at):
    total = sum(d["item_count"] for d in datasets)
    cards = []
    for ds in datasets:
        slug = ds["dataset"]
        cards.append(
            f"""<article class="card">
  <div class="top"><h2><a href="datasets/{slug}/index.html">{esc(ds["title"])}</a></h2><span class="chip">{ds["item_count"]}건</span></div>
  <p>{esc(ds["description"])}</p>
  <div class="meta-row"><span class="chip">갱신 {esc(ds["updated_at"][:10])}</span><span class="chip">{esc(slug)}</span></div>
  <div class="links">
    <a href="datasets/{slug}/index.html">상세 페이지</a>
    <a href="api/v1/{slug}.json">JSON</a>
    <a href="data/{slug}.csv">CSV</a>
  </div>
</article>"""
        )
    upd = datasets[0]["updated_at"] if datasets else generated_at
    count = len(datasets)
    topics = ", ".join(d.get("short_title") or d["title"] for d in datasets)
    lede = (
        f"{topics}을 공개 출처에서 확인해 정리한 데이터셋 {count}종입니다. "
        "모든 항목에 원문 링크(source_url)와 확인일(verified_at)이 있습니다."
    )
    body = f"""<main><div class="wrap">
<h1>한국 로컬 데이터 허브</h1>
<p class="lede">{esc(lede)}</p>
<div class="stats">
  <div class="stat"><b>{len(datasets)}</b><span>데이터셋</span></div>
  <div class="stat"><b>{total}</b><span>전체 항목</span></div>
  <div class="stat"><b>{esc(upd[:10])}</b><span>데이터 갱신일</span></div>
  <div class="stat"><b>무료</b><span>JSON · CSV · API 문서</span></div>
</div>
<div class="panel" id="api">
  <h3>API · AI 에이전트용 진입점</h3>
  <p style="margin:4px 0 10px;color:var(--sub);font-size:13.5px">
    기계 판독용 안내 <a href="llms.txt">/llms.txt</a> (전문 <a href="llms-full.txt">/llms-full.txt</a>) ·
    OpenAPI 3.1 <a href="openapi.json">/openapi.json</a> ·
    데이터셋 목록 <a href="api/v1/manifest.json">/api/v1/manifest.json</a> ·
    날짜별 스냅샷 <code>/api/v1/history/YYYY-MM-DD/{{slug}}.json</code>
  </p>
  <pre><code>curl -s {BASE_URL}/api/v1/manifest.json
curl -s {BASE_URL}/api/v1/public-events-quizzes.json
curl -s {BASE_URL}/data/childbirth-benefits.csv -o childbirth-benefits.csv</code></pre>
</div>
<h2 id="datasets">데이터셋 {len(datasets)}종</h2>
<div class="grid">
{chr(10).join(cards)}
</div>
<h2 id="schema">공통 항목 필드</h2>
<div class="panel"><p style="margin:0;color:var(--sub);font-size:13.5px">모든 <code>items[]</code>에 공통으로 들어가는 필드: <code>id</code>, <code>title</code>, <code>category</code>, <code>region</code>, <code>summary</code>, <code>deadline_or_schedule</code>, <code>benefit_or_price</code>, <code>conditions</code>, <code>source_url</code>, <code>verified_at</code>. 데이터셋에 따라 <code>answer</code>(퀴즈 정답·핵심), <code>phone</code>, <code>address</code>, <code>apply_url</code>, <code>host</code>, <code>period</code>, <code>announce_date</code> 같은 보조 필드가 추가됩니다.</p></div>
</div></main>
<script>
(function(){{
  var q=document.getElementById('q'),cnt=document.getElementById('cnt'),empty=document.getElementById('empty');
  if(!q)return;var cards=[].slice.call(document.querySelectorAll('.card'));
  q.addEventListener('input',function(){{
    var t=q.value.trim().toLowerCase(),n=0;
    cards.forEach(function(c){{var ok=!t||c.textContent.toLowerCase().indexOf(t)>-1;c.style.display=ok?'':'none';if(ok)n++;}});
    if(cnt)cnt.textContent='총 '+n+'개';if(empty)empty.hidden=n>0;
  }});
}})();
</script>"""
    webapi = {
        "@context": "https://schema.org",
        "@type": "WebAPI",
        "name": f"{SITE_NAME} API",
        "description": f"한국 로컬 데이터 {count}종을 JSON·CSV로 제공하는 공개 API",
        "url": f"{BASE_URL}/api/v1/manifest.json",
        "documentation": f"{BASE_URL}/openapi.json",
        "provider": {"@type": "Organization", "name": SITE_NAME, "url": BASE_URL + "/"},
    }
    faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": "데이터는 어떻게 확인하나요?", "acceptedAnswer": {"@type": "Answer", "text": "데이터셋 상세 페이지에서 항목별로 원문 링크(source_url)와 확인일(verified_at)을 확인할 수 있습니다. 각 항목은 공개된 공식·공공 출처에서 확인한 사실만 담았습니다."}},
            {"@type": "Question", "name": "API로 데이터를 받을 수 있나요?", "acceptedAnswer": {"@type": "Answer", "text": f"네. /api/v1/manifest.json 에서 {count}개 데이터셋 목록을, /api/v1/{{slug}}.json 에서 각 데이터셋 전체를 JSON으로 받을 수 있습니다. /openapi.json 에 OpenAPI 3.1 명세가 있습니다."}},
            {"@type": "Question", "name": "데이터는 얼마나 자주 갱신되나요?", "acceptedAnswer": {"@type": "Answer", "text": "매일 오전 5시 30분(한국시간)에 공개 출처와 로컬 기록을 점검해 갱신하고, 날짜별 스냅샷을 /api/v1/history/YYYY-MM-DD/ 에 보존합니다."}},
        ],
    }
    return page_shell(
        f"{SITE_NAME} — 한국 로컬 데이터 {count}종 JSON·CSV",
        f"{topics}을 공개 출처로 정리한 무료 데이터셋 {count}종.",
        BASE_URL + "/",
        body,
        [webapi, faq],
        url_path="",
    )


# --------------------------------------------------------------------------- #
# llms.txt / llms-full.txt / openapi.json / sitemap.xml / robots.txt
# --------------------------------------------------------------------------- #
def render_llms(datasets, full=False):
    lines = []
    count = len(datasets)
    if not full:
        lines.append(f"# {SITE_NAME} ({SITE_NAME_EN})")
        lines.append("")
        lines.append(f"> 한국 로컬 생활 정보 데이터셋 {count}종을 JSON·CSV·정적 HTML로 제공하는 무료 공개 데이터 허브. 모든 항목은 공개 출처에서 확인한 사실이며 source_url 과 verified_at 을 포함한다. 개인정보 없음.")
        lines.append("")
        lines.append("## AI 에이전트 / 개발자용 빠른 경로")
        lines.append("")
        lines.append(f"- API 매니페스트: {BASE_URL}/api/v1/manifest.json")
        lines.append(f"- OpenAPI 3.1: {BASE_URL}/openapi.json")
        lines.append(f"- 데이터셋 전체 JSON: {BASE_URL}/api/v1/{{slug}}.json")
        lines.append(f"- CSV: {BASE_URL}/data/{{slug}}.csv")
        lines.append(f"- 날짜별 스냅샷: {BASE_URL}/api/v1/history/{{YYYY-MM-DD}}/{{slug}}.json")
        lines.append("")
        lines.append("## 데이터셋")
        lines.append("")
        for ds in datasets:
            slug = ds["dataset"]
            lines.append(f"- [{ds['title']}]({BASE_URL}/datasets/{slug}/): {ds['description']} 항목 {ds['item_count']}건, 갱신 {ds['updated_at']}. JSON: {BASE_URL}/api/v1/{slug}.json · CSV: {BASE_URL}/data/{slug}.csv")
        lines.append("")
        lines.append("## 공통 필드")
        lines.append("")
        lines.append("- items[] 각 항목: " + ", ".join(COMMON_FIELDS))
        lines.append("- 보조 필드(데이터셋별): answer, phone, address, apply_url, host, period, announce_date 등")
        lines.append("")
        lines.append("## 이용 규칙")
        lines.append("")
        lines.append("- " + DEFAULT_POLICY)
        lines.append("- 출처를 밝히면 인용·가공·서비스 제공이 가능합니다. 실시간 신청·결제 판단에는 원문을 함께 확인하세요.")
        return "\n".join(lines) + "\n"
    lines.append(f"# {SITE_NAME} — 전체 데이터 ({SITE_NAME_EN} full)")
    lines.append("")
    lines.append(f"> {count}개 데이터셋의 모든 항목 요약. 원문 확인일과 출처 URL을 항목마다 표기한다. 개인정보 없음.")
    lines.append("")
    for ds in datasets:
        slug = ds["dataset"]
        lines.append("=" * 72)
        lines.append(f"## {ds['title']} ({slug})")
        lines.append("")
        lines.append(f"- 설명: {ds['description']}")
        lines.append(f"- 갱신: {ds['updated_at']} · 항목 {ds['item_count']}건 · schema v{ds['schema_version']}")
        lines.append(f"- JSON: {BASE_URL}/api/v1/{slug}.json · CSV: {BASE_URL}/data/{slug}.csv · 페이지: {BASE_URL}/datasets/{slug}/")
        lines.append(f"- 출처 정책: {ds['source_policy']}")
        lines.append("")
        for i, it in enumerate(ds["items"], 1):
            lines.append(f"{i}. {it['title']} [{it['category']} / {it['region']}]")
            lines.append(f"   - 요약: {it['summary']}")
            lines.append(f"   - 기간·일정: {it['deadline_or_schedule']}")
            lines.append(f"   - 혜택·가격: {it['benefit_or_price']}")
            lines.append(f"   - 조건: {it['conditions']}")
            if it.get("answer"):
                lines.append(f"   - 정답·핵심: {it['answer']}")
            for k in ("host", "phone", "address", "apply_url", "period", "announce_date"):
                if it.get(k):
                    lines.append(f"   - {k}: {it[k]}")
            lines.append(f"   - 출처: {it['source_url']} (확인 {it['verified_at']})")
        if ds.get("faqs"):
            lines.append("")
            lines.append("### 자주 묻는 질문")
            for f in ds["faqs"]:
                lines.append(f"- Q: {f['q']}")
                lines.append(f"  A: {f['a']}")
        lines.append("")
    return "\n".join(lines) + "\n"


def render_openapi(datasets, generated_at):
    count = len(datasets)
    dataset_names = ", ".join(d.get("short_title") or d["title"] for d in datasets)
    paths = {
        "/api/v1/manifest.json": {
            "get": {
                "operationId": "getManifest",
                "summary": f"데이터셋 {count}종 메타 목록",
                "tags": ["manifest"],
                "responses": {
                    "200": {
                        "description": "데이터셋 메타 목록",
                        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Manifest"}}},
                    }
                },
            }
        }
    }
    for ds in datasets:
        slug = ds["dataset"]
        paths[f"/api/v1/{slug}.json"] = {
            "get": {
                "operationId": "get_" + slug.replace("-", "_"),
                "summary": ds["title"],
                "description": ds["description"],
                "tags": [slug],
                "responses": {
                    "200": {
                        "description": f"{ds['item_count']}건 스냅샷 ({ds['updated_at']})",
                        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Dataset"}}},
                    }
                },
                "x-item-count": ds["item_count"],
                "x-updated-at": ds["updated_at"],
            }
        }
    paths["/api/v1/history/{date}/{slug}.json"] = {
        "get": {
            "operationId": "getHistorySnapshot",
            "summary": "날짜별 스냅샷",
            "description": "해당 날짜(KST, YYYY-MM-DD)에 저장된 데이터셋 스냅샷. 날짜별로 쌓일수록 시계열 DB가 된다.",
            "tags": ["history"],
            "parameters": [
                {"name": "date", "in": "path", "required": True, "schema": {"type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$"}},
                {"name": "slug", "in": "path", "required": True, "schema": {"type": "string", "enum": [d["dataset"] for d in datasets]}},
            ],
            "responses": {
                "200": {
                    "description": "스냅샷 JSON",
                    "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Dataset"}}},
                },
                "404": {"description": "해당 날짜 스냅샷 없음"},
            },
        }
    }
    item_props = {k: {"type": "string"} for k in COMMON_FIELDS}
    spec = {
        "openapi": "3.1.0",
        "info": {
            "title": f"{SITE_NAME} API",
            "version": SCHEMA_VERSION,
            "summary": f"한국 로컬 생활 정보 {count}종 공개 데이터 API",
            "description": (
                f"{dataset_names} 데이터셋 {count}종. "
                "모든 항목은 공개 출처 확인분이며 개인정보가 없다. 이 명세는 GPT Actions, MCP 래퍼, "
                "RapidAPI 등 유료 API 게이트웨이에 그대로 연결할 수 있는 구조다."
            ),
            "contact": {"name": "KR Data Hub", "url": BASE_URL + "/"},
            "license": {"name": "출처 표기 시 인용·가공 가능", "identifier": "CC-BY-4.0"},
            "x-generated-at": generated_at,
        },
        "servers": [{"url": BASE_URL, "description": "GitHub Pages (production)"}],
        "tags": [{"name": d["dataset"], "description": d["title"]} for d in datasets] + [{"name": "history"}, {"name": "manifest"}],
        "paths": paths,
        "components": {
            "schemas": {
                "Item": {
                    "type": "object",
                    "required": COMMON_FIELDS,
                    "properties": item_props,
                    "additionalProperties": {"type": "string"},
                },
                "Dataset": {
                    "type": "object",
                    "required": ["dataset", "title", "description", "updated_at", "source_policy", "schema_version", "item_count", "items"],
                    "properties": {
                        "dataset": {"type": "string"},
                        "title": {"type": "string"},
                        "description": {"type": "string"},
                        "updated_at": {"type": "string", "format": "date-time"},
                        "source_policy": {"type": "string"},
                        "schema_version": {"type": "string"},
                        "item_count": {"type": "integer"},
                        "items": {"type": "array", "items": {"$ref": "#/components/schemas/Item"}},
                    },
                },
                "Manifest": {
                    "type": "object",
                    "properties": {
                        "generated_at": {"type": "string", "format": "date-time"},
                        "dataset_count": {"type": "integer"},
                        "total_items": {"type": "integer"},
                        "datasets": {"type": "array", "items": {"type": "object"}},
                    },
                },
            }
        },
    }
    return spec


def render_sitemap(datasets, generated_at):
    urls = [
        (BASE_URL + "/", "1.0", "daily"),
        (BASE_URL + "/llms.txt", "0.8", "weekly"),
        (BASE_URL + "/llms-full.txt", "0.8", "weekly"),
        (BASE_URL + "/openapi.json", "0.8", "weekly"),
        (BASE_URL + "/api/v1/manifest.json", "0.9", "daily"),
    ]
    for ds in datasets:
        slug = ds["dataset"]
        urls.append((f"{BASE_URL}/datasets/{slug}/", "0.9", "daily"))
        urls.append((f"{BASE_URL}/api/v1/{slug}.json", "0.8", "daily"))
        urls.append((f"{BASE_URL}/data/{slug}.csv", "0.6", "daily"))
    body = "\n".join(
        f"  <url><loc>{u}</loc><lastmod>{generated_at[:10]}</lastmod><changefreq>{f}</changefreq><priority>{p}</priority></url>"
        for u, p, f in urls
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'


def render_robots():
    agents = ["*", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Yeti", "Applebot", "Applebot-Extended", "Amazonbot", "CCBot"]
    parts = [f"# robots.txt — {SITE_NAME}\n"]
    for a in agents:
        parts.append(f"User-agent: {a}\nAllow: /\n")
    parts.append(f"Sitemap: {BASE_URL}/sitemap.xml\n")
    return "\n".join(parts)


def render_404():
    return page_shell(
        f"페이지를 찾을 수 없습니다 — {SITE_NAME}",
        "요청한 페이지가 없습니다.",
        BASE_URL + "/404.html",
        """<main><div class="wrap"><h1>페이지를 찾을 수 없습니다</h1>
<p class="lede">주소가 바뀌었거나 없는 페이지입니다. <a href="/">데이터셋 목록</a>으로 돌아가세요.</p></div></main>""",
        url_path="",
    )


# --------------------------------------------------------------------------- #
# 빌드
# --------------------------------------------------------------------------- #
def build(root: Path, date_str: str = None, history: bool = True):
    datasets = load_datasets(root)
    if not datasets:
        print("data/datasets 에 데이터셋이 없습니다.", file=sys.stderr)
        return 1
    if not date_str:
        date_str = dt.datetime.now(KST).strftime("%Y-%m-%d")
    generated_at = dt.datetime.now(KST).replace(microsecond=0).isoformat()
    # 생성 시각이 데이터 갱신 시각보다 빠르지 않게
    manifest = {
        "name": SITE_NAME,
        "name_en": SITE_NAME_EN,
        "base_url": BASE_URL,
        "generated_at": generated_at,
        "schema_version": SCHEMA_VERSION,
        "dataset_count": len(datasets),
        "total_items": sum(d["item_count"] for d in datasets),
        "common_fields": COMMON_FIELDS,
        "endpoints": {
            "manifest": "/api/v1/manifest.json",
            "dataset": "/api/v1/{slug}.json",
            "history": "/api/v1/history/{YYYY-MM-DD}/{slug}.json",
            "csv": "/data/{slug}.csv",
            "llms": "/llms.txt",
            "llms_full": "/llms-full.txt",
            "openapi": "/openapi.json",
            "sitemap": "/sitemap.xml",
        },
        "datasets": [
            {
                "dataset": d["dataset"],
                "title": d["title"],
                "description": d["description"],
                "item_count": d["item_count"],
                "updated_at": d["updated_at"],
                "verified_latest": max((i["verified_at"] for i in d["items"]), default=""),
                "schema_version": d["schema_version"],
                "source_policy": d["source_policy"],
                "api_url": f"{BASE_URL}/api/v1/{d['dataset']}.json",
                "history_url": f"{BASE_URL}/api/v1/history/{{YYYY-MM-DD}}/{d['dataset']}.json",
                "csv_url": f"{BASE_URL}/data/{d['dataset']}.csv",
                "page_url": f"{BASE_URL}/datasets/{d['dataset']}/",
            }
            for d in datasets
        ],
    }

    # API JSON
    write_json(root / "api/v1/manifest.json", manifest)
    for d in datasets:
        write_json(root / f"api/v1/{d['dataset']}.json", api_payload(d))
        write_csv(root / f"data/{d['dataset']}.csv", d)
        if history:
            hpath = root / f"api/v1/history/{date_str}/{d['dataset']}.json"
            if not hpath.exists():
                write_json(hpath, api_payload(d))
        # 상세 페이지
        p = root / "datasets" / d["dataset"] / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(render_dataset_page(d), encoding="utf-8")

    # 메인/문서
    (root / "index.html").write_text(render_index(datasets, generated_at), encoding="utf-8")
    (root / "404.html").write_text(render_404(), encoding="utf-8")
    (root / "llms.txt").write_text(render_llms(datasets, full=False), encoding="utf-8")
    (root / "llms-full.txt").write_text(render_llms(datasets, full=True), encoding="utf-8")
    write_json(root / "openapi.json", render_openapi(datasets, generated_at))
    (root / "sitemap.xml").write_text(render_sitemap(datasets, generated_at), encoding="utf-8")
    (root / "robots.txt").write_text(render_robots(), encoding="utf-8")
    (root / ".nojekyll").write_text("", encoding="utf-8")

    print(f"built {len(datasets)} datasets, {manifest['total_items']} items, date={date_str}")
    for d in datasets:
        print(f"  {d['dataset']:28s} {d['item_count']:3d} items  updated={d['updated_at']}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None, help="history snapshot date (YYYY-MM-DD, KST)")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--no-history", action="store_true")
    a = ap.parse_args()
    sys.exit(build(Path(a.root), a.date, history=not a.no_history))


if __name__ == "__main__":
    main()
