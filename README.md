# 한국 로컬 데이터 허브 · KR Data Hub

> **한국 로컬 생활·공공 데이터 30종 · 689건**을 JSON·CSV·OpenAPI로 제공하는 무료 공개 데이터 허브입니다.
> 항목마다 공식 출처(`source_url`)와 확인일(`verified_at`)이 있고 개인정보는 없습니다. **매일 05:30 KST 자동 갱신.**

**키워드 / Keywords:** `한국 데이터 API` `공공데이터` `로컬 데이터` `생활 정보 DB` `출산·육아 지원금` `공공 이벤트·퀴즈` `청약·공공임대` `달빛어린이병원` `연말정산` `2027 공휴일` `최저임금` `4대보험` `전기·가스 요금` `알뜰폰 요금제` `여권 수수료` `교통 범칙금` `korea open data` `korean data api` `korea public data json` `json api` `datasets` `openapi` `llms-txt` `ai-agent` `mcp` `csv` `automation` `public-data` `open-data`

| | |
|---|---|
| 사이트 | https://big-storage.github.io/kr-data-hub/ |
| AI/LLM 안내 | [`llms.txt`](https://big-storage.github.io/kr-data-hub/llms.txt) · [`llms-full.txt`](https://big-storage.github.io/kr-data-hub/llms-full.txt) · [`.well-known/ai-plugin.json`](https://big-storage.github.io/kr-data-hub/.well-known/ai-plugin.json) · [`.well-known/mcp.json`](https://big-storage.github.io/kr-data-hub/.well-known/mcp.json) |
| API 명세 | [`openapi.json`](https://big-storage.github.io/kr-data-hub/openapi.json) (OpenAPI 3.1) · [`api/v1/manifest.json`](https://big-storage.github.io/kr-data-hub/api/v1/manifest.json) |
| 유료 관리형 API | **RapidAPI — [KR & Global Data Hub API](https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/kr-global-data-hub-api3)** · 한국 30종 + 글로벌 30종, 서버 검색·필터·페이징 · BASIC $0(월 100회) / PRO $9(5,000회) / ULTRA $29(50,000회) / MEGA $99(250,000회) |
| 사이트맵 | [`sitemap.xml`](https://big-storage.github.io/kr-data-hub/sitemap.xml) |
| Related tools (English) | [Quick Utility Tools — free 2027 US tax brackets, 401(k), IRA, HSA/FSA, Social Security COLA, Medicare Part B/IRMAA and deduction calculators](https://quickutilitytoolsblog.blogspot.com/) |

## 빠른 시작 (curl / Python)

무료 원본 JSON·CSV는 **키 없이** 바로 읽을 수 있습니다. `{slug}`는 아래 표의 slug를 넣으세요.

```bash
# 1) 전체 목록 — 먼저 이걸로 slug와 건수를 확인
curl -s https://big-storage.github.io/kr-data-hub/api/v1/manifest.json

# 2) 데이터셋 전체 JSON
curl -s https://big-storage.github.io/kr-data-hub/api/v1/public-events-quizzes.json

# 3) CSV 다운로드
curl -s -o childbirth-benefits.csv https://big-storage.github.io/kr-data-hub/data/childbirth-benefits.csv

# 4) 날짜별 스냅샷(시계열)
curl -s https://big-storage.github.io/kr-data-hub/api/v1/history/2026-12-26/kr-minimum-wage-2027.json
```

```python
import json, urllib.request

BASE = "https://big-storage.github.io/kr-data-hub"

def get(path):
    with urllib.request.urlopen(f"{BASE}{path}", timeout=20) as r:
        return json.load(r)

manifest = get("/api/v1/manifest.json")           # 30 datasets / 689 items
ds = get("/api/v1/public-events-quizzes.json")     # any slug from manifest["datasets"]
for item in ds["items"][:3]:
    print(item["title"], "|", item["deadline_or_schedule"], "|", item["source_url"], item["verified_at"])
```

RapidAPI 구독 키(`X-RapidAPI-Key`)로는 같은 데이터를 서버 검색(`q`)·지역/분류 필터(`region`, `category`)·페이징(`limit`, `offset`)으로 받습니다.

```bash
curl -s "https://kr-global-data-hub-api3.p.rapidapi.com/v1/datasets/public-events-quizzes?q=%ED%80%B4%EC%A6%88&limit=5" \
  -H "X-RapidAPI-Key: $RAPIDAPI_KEY" -H "X-RapidAPI-Host: kr-global-data-hub-api3.p.rapidapi.com"

# 글로벌 영문 30종은 hub=global (또는 /global/v1/...)
curl -s "https://kr-global-data-hub-api3.p.rapidapi.com/v1/datasets/ai-api-pricing?hub=global&limit=5" \
  -H "X-RapidAPI-Key: $RAPIDAPI_KEY" -H "X-RapidAPI-Host: kr-global-data-hub-api3.p.rapidapi.com"
```

## 데이터셋 전체 요약 (30종)

<!-- DATASETS-TABLE:START -->
<!-- 이 표는 scripts/build_site.py 가 매 빌드마다 자동 갱신합니다. 손으로 고치지 마세요. -->

| # | slug | 데이터셋 | 항목 | 갱신 |
|---:|---|---|---:|---|
| 1 | `childbirth-benefits` | 전국 지자체 출산·육아 지원금·혜택 DB | 18 | 2026-12-22 |
| 2 | `mart-discounts-holidays` | 코스트코·대형마트 할인 & 점포별 의무휴업일 DB | 17 | 2026-12-22 |
| 3 | `public-events-quizzes` | 공공기관·지자체 무료 이벤트·퀴즈 마감 피드 | 55 | 2026-12-27 |
| 4 | `housing-subscriptions` | 청약·공공임대·신혼부부 주택 공고 요약 DB | 14 | 2026-12-22 |
| 5 | `youth-welfare-grants` | 청년·직장인·소상공인 정부 지원금·정책자금 DB | 13 | 2026-12-22 |
| 6 | `hospital-night-pharmacy` | 달빛어린이병원(야간·휴일 진료) & 휴일지킴이 약국 안내 DB | 30 | 2026-12-22 |
| 7 | `popup-festivals` | 전국 팝업스토어·겨울 축제·무료 전시 일정 DB | 25 | 2026-12-22 |
| 8 | `telecom-card-promos` | 알뜰폰 가성비 요금제 & 카드·생활 프로모션 요약 DB | 32 | 2026-12-22 |
| 9 | `school-daycare-calendar` | 어린이집·유치원·초중고 입소·입학·방학 주요 일정 DB | 15 | 2026-12-22 |
| 10 | `consumer-recalls-safety` | 식약처·소비자원 제품 리콜·위해정보 요약 DB | 27 | 2026-12-25 |
| 11 | `yearend-tax-guide-kr` | 2026년 귀속 연말정산·세액공제 한도·일정 DB | 18 | 2026-12-22 |
| 12 | `kr-rail-highway-info` | 2027 설 연휴 KTX·SRT 예매 & 고속도로 통행료·요금 DB | 19 | 2026-12-22 |
| 13 | `kr-holidays-2027` | 2027년 공휴일·대체공휴일·황금연휴 캘린더 DB | 23 | 2026-12-22 |
| 14 | `kr-savings-rates` | 주요 은행 예금·적금·파킹통장 최고금리 비교 (2026년 12월) | 24 | 2026-12-22 |
| 15 | `kr-parking-rates` | 서울·수도권 공영주차장·공항주차 요금·무료개방 정보 DB | 23 | 2026-12-22 |
| 16 | `kr-transit-passes` | 모두의카드(K-패스)·기후동행패스·경기패스 대중교통 환급 비교 DB | 20 | 2026-12-22 |
| 17 | `kr-health-checkups` | 국가건강검진 대상·항목 & 무료 예방접종 일정 DB | 23 | 2026-12-22 |
| 18 | `kr-subscription-plans` | OTT·배달·쇼핑·통신 멤버십 월 요금 비교 DB (2026년 12월) | 23 | 2026-12-22 |
| 19 | `kr-winter-resorts` | 2026-2027 전국 스키장 개장·운영·리프트권 요금 DB | 15 | 2026-12-22 |
| 20 | `kr-exam-schedules-2027` | 2027년 국가자격증·공무원·어학시험 일정 DB | 23 | 2026-12-22 |
| 21 | `kr-tax-calendar-2027` | 2027년 국세·지방세 신고·납부 일정 캘린더 | 28 | 2026-12-23 |
| 22 | `kr-minimum-wage-2027` | 2027년 최저임금·주휴수당·수습 감액 기준 | 19 | 2026-12-23 |
| 23 | `kr-social-insurance-rates` | 2026~2027년 4대보험료율·기준소득월액 | 22 | 2026-12-23 |
| 24 | `kr-electricity-gas-rates` | 2026년 전기·도시가스·수도 요금 기준표 | 23 | 2026-12-23 |
| 25 | `kr-parcel-postal-rates` | 국내 택배·소포 요금 비교 — 우체국택배·편의점 4사 | 23 | 2026-12-23 |
| 26 | `kr-national-recreation-forests` | 국립자연휴양림 이용료·감면·추첨 예약 일정 | 23 | 2026-12-23 |
| 27 | `kr-passport-guide` | 여권 발급 수수료·절차·사진 규격 (2026년 3월 개정) | 25 | 2026-12-23 |
| 28 | `kr-traffic-fines` | 2026년 교통법규 위반 범칙금·과태료·벌점 기준표 | 28 | 2026-12-23 |
| 29 | `kr-car-inspection` | 자동차 정기검사·종합검사 주기·수수료·과태료 (2026) | 19 | 2026-12-23 |
| 30 | `kr-waste-disposal-guide` | 서울 생활폐기물·대형폐기물 배출·수수료 안내 | 24 | 2026-12-23 |

**합계: 30종 · 691건** (빌드 2026-12-27T05:40:20+09:00)
<!-- DATASETS-TABLE:END -->

## 원칙

- 모든 `items[]`는 공개 출처에서 확인한 사실만 담습니다. 지어낸 수치·가짜 URL·더미 데이터는 넣지 않습니다.
- 각 항목은 공통 필드 `id, title, category, region, summary, deadline_or_schedule, benefit_or_price, conditions, source_url, verified_at` 를 가집니다.
- 개인정보는 포함하지 않습니다(빌드·갱신 스크립트가 전화번호·주민번호·이름 패턴을 검사).
- 신청·이용 전에는 `source_url` 원문에서 최신 조건을 다시 확인하세요.
- 출처(`source_url`)와 확인일을 밝히면 인용·가공·서비스 제공이 가능합니다(CC BY 4.0 표기).

## 구조

```
data/datasets/*.json     원본 데이터 (사이트 빌더의 입력)
data/seeds/*.py          초기 적재용 시드 (scripts/seed_data.py 로 JSON 생성)
data/state/              일일 갱신 점검 상태(watch_state.json, last_run.json)
config/sources.json      일일 갱신이 점검할 공개 출처 목록(30개 데이터셋)
config/indexnow.json     IndexNow 키·키 위치(빌드가 루트 {key}.txt 생성, 일일 갱신이 자동 제출)
scripts/build_site.py    정적 HTML·API·CSV·llms.txt·openapi.json·.well-known/*·sitemap·robots·logo.svg 재생성 (표준 라이브러리만)
scripts/daily_update.py  브라우저 없는 경량 HTTP 점검 + 로컬 기록 병합 + 빌드 + 변경분 commit/push + IndexNow 제출
scripts/seed_data.py     초기 시드 적재
api/, datasets/, data/*.csv, index.html, llms*.txt, openapi.json, .well-known/, logo.svg, sitemap.xml, robots.txt  (빌드 산출물, 커밋됨)
```

## 빌드

```bash
python3 scripts/build_site.py --date 2026-12-26
```

`build_site.py`는 매번 `.well-known/ai-plugin.json`·`.well-known/mcp.json`(건수·갱신 시각·데이터셋 목록 포함), `llms.txt`·`llms-full.txt` 상단의 AI 에이전트 규칙 블록, `{indexnow_key}.txt`, `logo.svg`, README의 데이터셋 요약 표를 최신 값으로 다시 씁니다.

## 일일 갱신

```bash
python3 scripts/daily_update.py              # 점검 → 병합 → 빌드 → 변경분 commit/push → IndexNow 제출
python3 scripts/daily_update.py --dry-run    # 파일·git 변경 없이 점검 결과만
python3 scripts/daily_update.py --no-indexnow  # IndexNow 제출 생략
```

`daily_update.py`는 브라우저를 쓰지 않고 `urllib` GET으로 다음을 점검합니다.

1. `config/sources.json` 의 공개 페이지(소비자24 리콜뉴스, 식품안전나라, 응급의료포털, 코스트코 + 신규 데이터셋 감시원 10곳) 해시 변화
2. 소비자24 리콜뉴스 목록에서 새 공고를 추출해 `consumer-recalls-safety`에 병합
3. 로컬 워크스페이스 기록(`scheduled-actions/📋-오늘의-이벤트-리스트업/notes-YYYY-MM-DD.md`, `scheduled-actions/🎁-공공기관-퀴즈-자동-응모/notes.md` 최근 3일)에서 이벤트 추출·병합 (개인정보 패턴 줄 제외)
4. `build_site.py` 실행 후 30개 데이터셋의 API·CSV·상세 페이지·오늘 날짜 `history` 스냅샷, `.well-known/*`, `llms*.txt` 재생성
5. 변경분만 `git commit && git push`
6. 푸시 성공 시 IndexNow(`https://api.indexnow.org/indexnow`)에 핵심 URL + 바뀐 데이터셋 URL 제출 (실패해도 갱신은 성공으로 처리, 응답 코드는 `last_run.json`의 `indexnow`에 기록)

## 유료 API(RapidAPI 등) 연결 메모

- `openapi.json`(OpenAPI 3.1)을 그대로 게이트웨이에 import하면 30개 데이터셋과 manifest·history 엔드포인트가 자동 등록됩니다.
- RapidAPI는 원격 서버 URL을 프록시하므로, GitHub Pages 정적 JSON을 그대로 업스트림으로 둘 수 없으면 Cloudflare Worker/Supabase Edge Function 등 얇은 프록시(1개 파일)를 `openapi.json`의 서버 URL로 두고 원본 JSON을 캐시해 중계하면 됩니다.
- 날짜별 `history/YYYY-MM-DD/` 스냅샷이 시계열 해자가 되므로, 유료 티어는 (a) 과거 스냅샷 접근, (b) 마감 임박 알림, (c) CSV 벌크 다운로드를 차별화 포인트로 잡을 수 있습니다.
- 데이터 라이선스는 출처 표기(CC-BY-4.0 표기)로 두었으며, 각 항목 `source_url`이 원문입니다.
- 공개 마켓: https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/kr-global-data-hub-api3 · 게이트웨이: `https://kr-global-data-hub-api3.p.rapidapi.com` (한국·글로벌 겸용, `hub=global`)
