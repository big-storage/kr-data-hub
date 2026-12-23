# 한국 로컬 데이터 허브 (kr-data-hub)

공개 출처에서 확인한 한국 로컬 생활 정보 30종을 JSON·CSV·정적 HTML로 제공하는 공개 데이터 허브입니다.

- 사이트: https://big-storage.github.io/kr-data-hub/
- AI/에이전트 안내: https://big-storage.github.io/kr-data-hub/llms.txt (전문 `llms-full.txt`)
- OpenAPI 3.1: https://big-storage.github.io/kr-data-hub/openapi.json
- API 매니페스트: https://big-storage.github.io/kr-data-hub/api/v1/manifest.json
- 데이터셋 전체 JSON: https://big-storage.github.io/kr-data-hub/api/v1/{slug}.json
- 날짜별 스냅샷: https://big-storage.github.io/kr-data-hub/api/v1/history/{YYYY-MM-DD}/{slug}.json
- CSV: https://big-storage.github.io/kr-data-hub/data/{slug}.csv

## 데이터셋 30종

### 기존 10종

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

### 추가 10종 (2026-12-22)

| slug | 내용 |
| --- | --- |
| `yearend-tax-guide-kr` | 2026년 귀속 연말정산 간소화 일정·카드/월세/연금저축/출산입양 공제 한도 |
| `kr-rail-highway-info` | 2027 설 연휴 KTX·SRT 예매 일정, 고속철도 통합 운임표, 고속도로 명절 통행료 면제 기준 |
| `kr-holidays-2027` | 2027년 법정공휴일·대체공휴일 24일·황금연휴·연차 조합 |
| `kr-savings-rates` | 시중은행·인터넷은행·저축은행 12개월 정기예금·적금·파킹통장 최고금리(2026-12) |
| `kr-parking-rates` | 인천·김포공항 주차요금, 한강공원 주차·명절 무료개방, 서울 공영주차장 감면 |
| `kr-transit-passes` | 모두의카드(K-패스)·기후동행패스·The 경기패스·인천 I-패스 환급 기준 |
| `kr-health-checkups` | 국가건강검진 대상·주기·연령별 항목, 영유아 8회 검진, 6대 암검진, 무료 예방접종 |
| `kr-subscription-plans` | 넷플릭스·유튜브 프리미엄·티빙·웨이브·디즈니+·쿠팡 와우·배민클럽·통신3사 요금 |
| `kr-winter-resorts` | 2026-2027 시즌 전국 스키장 11곳 개장·운영·리프트권 요금·할인 |
| `kr-exam-schedules-2027` | 2027년 정보처리기사·한국사능력검정·공인중개사·공무원 공채·PSAT·토익·오픽 일정 |

### 추가 10종 (2026-12-23)

| slug | 내용 |
| --- | --- |
| `kr-tax-calendar-2027` | 2027년 국세·지방세 신고·납부 일정 (부가세·종합소득세·법인세·원천세·재산세·자동차세·주민세·종부세) |
| `kr-minimum-wage-2027` | 2027년 최저임금 시간급 10,700원·월 환산 2,236,300원·주휴수당·수습 감액(9,630원) |
| `kr-social-insurance-rates` | 2026~2027년 4대보험료율 (국민연금 9.5→10%·건강보험 7.19% 동결·장기요양·고용보험) |
| `kr-electricity-gas-rates` | 주택용 전기요금 누진제·기후환경·연료비조정요금, 서울 도시가스·상수도·하수도 요율 |
| `kr-parcel-postal-rates` | 우체국 소포 요금표·편의점 4사 택배 기본운임·반값택배·당일 수거 마감시간 |
| `kr-national-recreation-forests` | 국립자연휴양림 입장료·객실·야영시설 요금·감면율·주말·성수기 추첨 일정 |
| `kr-passport-guide` | 여권 종류별 수수료(2026-03 인상)·처리기간·준비서류·사진 규격 |
| `kr-traffic-fines` | 교통법규 위반 범칙금·과태료·벌점, 보호구역 가중, 음주운전 처벌 기준 |
| `kr-car-inspection` | 자동차 정기·종합검사 주기·수수료·감면·지연 과태료·종합검사 대상지역 |
| `kr-waste-disposal-guide` | 서울 종량제봉투·음식물·특수마대 가격, 자치구 배출시간, 대형폐기물 수수료·폐가전 무상수거 |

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
config/sources.json      일일 갱신이 점검할 공개 출처 목록(30개 데이터셋)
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

1. `config/sources.json` 의 공개 페이지(소비자24 리콜뉴스, 식품안전나라, 응급의료포털, 코스트코 + 신규 데이터셋 감시원 10곳) 해시 변화
2. 소비자24 리콜뉴스 목록에서 새 공고를 추출해 `consumer-recalls-safety`에 병합
3. 로컬 워크스페이스 기록(`scheduled-actions/📋-오늘의-이벤트-리스트업/notes-YYYY-MM-DD.md`, `scheduled-actions/🎁-공공기관-퀴즈-자동-응모/notes.md` 최근 3일)에서 이벤트 추출·병합 (개인정보 패턴 줄 제외)
4. `build_site.py` 실행 후 30개 데이터셋의 API·CSV·상세 페이지·오늘 날짜 `history` 스냅샷 재생성
5. 변경분만 `git commit && git push`

## 유료 API(RapidAPI 등) 연결 메모

- `openapi.json`(OpenAPI 3.1)을 그대로 게이트웨이에 import하면 30개 데이터셋과 manifest·history 엔드포인트가 자동 등록됩니다.
- RapidAPI는 원격 서버 URL을 프록시하므로, GitHub Pages 정적 JSON을 그대로 업스트림으로 둘 수 없으면 Cloudflare Worker/Supabase Edge Function 등 얇은 프록시(1개 파일)를 `openapi.json`의 서버 URL로 두고 원본 JSON을 캐시해 중계하면 됩니다.
- 날짜별 `history/YYYY-MM-DD/` 스냅샷이 시계열 해자가 되므로, 유료 티어는 (a) 과거 스냅샷 접근, (b) 마감 임박 알림, (c) CSV 벌크 다운로드를 차별화 포인트로 잡을 수 있습니다.
- 데이터 라이선스는 출처 표기(CC-BY-4.0 표기)로 두었으며, 각 항목 `source_url`이 원문입니다.
