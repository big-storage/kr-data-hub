# 한국 로컬 데이터 허브 (kr-data-hub)

공개 출처에서 확인한 한국 로컬 생활 정보 10종을 JSON·CSV·정적 HTML로 제공하는 공개 데이터 허브입니다.

- 사이트: https://big-storage.github.io/kr-data-hub/
- AI/에이전트 안내: https://big-storage.github.io/kr-data-hub/llms.txt (전문 `llms-full.txt`)
- OpenAPI 3.1: https://big-storage.github.io/kr-data-hub/openapi.json
- API 매니페스트: https://big-storage.github.io/kr-data-hub/api/v1/manifest.json
- 데이터셋 전체 JSON: https://big-storage.github.io/kr-data-hub/api/v1/{slug}.json
- 날짜별 스냅샷: https://big-storage.github.io/kr-data-hub/api/v1/history/{YYYY-MM-DD}/{slug}.json
- CSV: https://big-storage.github.io/kr-data-hub/data/{slug}.csv

## 데이터셋 10종

| slug | 내용 |
| --- | --- |
| `childbirth-benefits` | 전국 지자체 출산·육아 지원금·혜택 (첫만남이용권, 부모급여, 아동수당, 서울시·중랑구 등) |
| `mart-discounts-holidays` | 코스트코·이마트·홈플러스 할인 & 의무휴업일·영업시간 |
| `public-events-quizzes` | 공공기관·지자체 무료 이벤트·퀴즈 마감 피드 (정답 포함) |
| `housing-subscriptions` | 청약·공공임대·신혼부부 주택 공고 요약 |
| `youth-welfare-grants` | 청년·직장인·소상공인 정부 지원금·정책자금 |
| `hospital-night-pharmacy` | 달빛어린이병원 & 휴일·심야 약국 |
| `popup-festivals` | 겨울 축제·팝업스토어·무료 전시 일정 |
| `telecom-card-promos` | 알뜰폰 요금제 & 카드·생활 프로모션 |
| `school-daycare-calendar` | 어린이집·유치원·초등 입학·방학 일정 |
| `consumer-recalls-safety` | 식약처·소비자원 제품 리콜·위해정보 |

## 원칙

- 모든 `items[]`는 공개 출처에서 확인한 사실만 담습니다. 지어낸 수치·가짜 URL·더미 데이터는 넣지 않습니다.
- 각 항목은 공통 필드 `id, title, category, region, summary, deadline_or_schedule, benefit_or_price, conditions, source_url, verified_at` 를 가집니다.
- 개인정보는 포함하지 않습니다(빌드·갱신 스크립트가 전화번호·주민번호·이름 패턴을 검사).
- 신청·이용 전에는 `source_url` 원문에서 최신 조건을 다시 확인하세요.

## 구조

```
data/datasets/*.json     원본 데이터 (사이트 빌더의 입력)
data/seeds/*.py          초기 적재용 시드 (scripts/seed_data.py 로 JSON 생성)
data/state/              일일 갱신 점검 상태(watch_state.json, last_run.json)
config/sources.json      일일 갱신이 점검할 공개 출처 목록
scripts/build_site.py    정적 HTML·API·CSV·llms.txt·openapi.json·sitemap·robots 재생성 (표준 라이브러리만)
scripts/daily_update.py  브라우저 없는 경량 HTTP 점검 + 로컬 기록 병합 + 빌드 + 변경분 commit/push
scripts/seed_data.py     초기 시드 적재
api/, datasets/, data/*.csv, index.html, llms*.txt, openapi.json, sitemap.xml, robots.txt  (빌드 산출물, 커밋됨)
```

## 빌드

```bash
python3 scripts/build_site.py --date 2026-12-22
```

## 일일 갱신

```bash
python3 scripts/daily_update.py            # 점검 → 병합 → 빌드 → 변경분 commit/push
python3 scripts/daily_update.py --dry-run  # 파일·git 변경 없이 점검 결과만
```

`daily_update.py`는 브라우저를 쓰지 않고 `urllib` GET으로 다음을 점검합니다.

1. `config/sources.json` 의 공개 페이지(소비자24 리콜뉴스, 식품안전나라, 응급의료포털, 코스트코 매장 찾기) 해시 변화
2. 소비자24 리콜뉴스 목록에서 새 공고를 추출해 `consumer-recalls-safety`에 병합
3. 로컬 워크스페이스 기록(`scheduled-actions/📋-오늘의-이벤트-리스트업/notes-YYYY-MM-DD.md`, `scheduled-actions/🎁-공공기관-퀴즈-자동-응모/notes.md` 최근 3일)에서 이벤트 추출·병합 (개인정보 패턴 줄 제외)
4. `build_site.py` 실행 후 변경분만 `git commit && git push`

## 유료 API(RapidAPI 등) 연결 메모

- `openapi.json`(OpenAPI 3.1)을 그대로 게이트웨이에 import하면 10개 데이터셋과 manifest·history 엔드포인트가 자동 등록됩니다.
- RapidAPI는 원격 서버 URL을 프록시하므로, GitHub Pages 정적 JSON을 그대로 업스트림으로 둘 수 없으면 Cloudflare Worker/Supabase Edge Function 등 얇은 프록시(1개 파일)를 `openapi.json`의 서버 URL로 두고 원본 JSON을 캐시해 중계하면 됩니다.
- 날짜별 `history/YYYY-MM-DD/` 스냅샷이 시계열 해자가 되므로, 유료 티어는 (a) 과거 스냅샷 접근, (b) 마감 임박 알림, (c) CSV 벌크 다운로드를 차별화 포인트로 잡을 수 있습니다.
- 데이터 라이선스는 출처 표기(CC-BY-4.0 표기)로 두었으며, 각 항목 `source_url`이 원문입니다.
