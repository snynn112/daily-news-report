# Daily News Report 작성 지침

이 저장소는 스케줄러 앱(https://workingtorch-scheduler.netlify.app)의 `Daily News Report` 탭이 읽는 리포트 보관함이다.
매일 Claude 예약 작업이 이 지침에 따라 하루 두 번 리포트를 만들어 올린다: **Morning**(새벽 4개 작업, 06:00쯤 완성)과 **Evening**(오후 4개 작업, 17:30 전에 완성, 6절). 예약 작업은 이 파일을 먼저 끝까지 읽고 그대로 따른다.

- 날짜 기준: 한국 시간(Asia/Seoul). `DATE`는 실행 시점의 한국 날짜 `YYYY-MM-DD`.
- 리포트 제목: `YYYY. MM. DD. Daily News Report` (예: `2026. 11. 22. Daily News Report`)
- 이 파일, `index.json`, `reports/`, `parts/`, `runs/` 외의 파일은 만들거나 고치지 않는다.

## 1. 실행 단계

| 단계 | 시각(KST) | 담당 | 결과 파일 |
|---|---|---|---|
| part1 | 04:13 | 권역 ② 중국, ③ 미국 (주요국 심층, 3-1절) | `parts/DATE-part1.json` |
| part2 | 04:47 | 권역 ① 아시아-태평양, ④ 유럽(동유럽, 서유럽) (주요국 심층, 3-1절) | `parts/DATE-part2.json` |
| part3 | 05:21 | 권역 ⑤ 중남미, ⑥ 중동, ⑦ 아프리카 | `parts/DATE-part3.json` |
| part4 | 05:55 | 헤드라인, 경제, 기술과학 + part1~3을 합쳐 최종 리포트 완성 | `reports/DATE.json`, `index.json` |

공통 절차:
1. `git pull` 로 최신 상태를 받는다.
2. **멱등성:** `reports/DATE.json`이 이미 있고 `status`가 `complete`면 아무것도 하지 않고 끝낸다. 자기 단계의 `parts/` 파일이 이미 있으면 그 단계는 다시 하지 않는다(part4는 합치기만 다시 할 수 있다).
3. 조사·작성 후 결과 파일과 `runs/DATE.json`(자기 단계 항목만 갱신)을 커밋하고 `main`에 푸시한다. 커밋 메시지: `DATE partN` 형식.
4. 푸시가 충돌하면 `git pull --rebase` 후 한 번 더 푸시한다.

part4 추가 절차:
- `parts/DATE-part1.json`~`parts/DATE-part3.json` 중 없는 것이 있으면 빠진 권역을 2-6절 검색 예산 안에서 채운다(그룹당 최소 3건 목표, 예산이 없으면 빈 그룹). 시간이 모자라 못 채운 권역은 그룹 `items`를 비워 두고 `status`를 `partial`로 하며, 사유는 `runs/DATE.json`과 리포트 최상위 `notes`에만 적는다.
- 최종 리포트는 **직접 쓰지 않고** `python3 scripts/merge_report.py DATE` 로 만든다(7절). 이 스크립트가 섹션 순서·주식 골격·note 비우기·counts·status·`index.json` 갱신·점검 경고를 모두 처리한다.
- 마지막 응답(예약 작업 알림에 표시됨)은 한국어 3줄 이내: 상태, 기사 수, 빈 칸 수.

## 2. 참고 매체와 검색 방법

### 2-1. 검색 범위: 신뢰도 높은 외신·주요 언론 전체

특정 몇 곳에 한정하지 않고 **신뢰도 높은 국제 언론과 각국 주요 언론 전체**에서 찾는다. 아래 매체를 우선 살피되, 같은 수준의 신뢰 매체라면 어디든 쓸 수 있다.

| 분야 | 우선 매체 (예시) |
|---|---|
| 국제 전반 | Reuters, BBC, The Guardian, The New York Times, The Washington Post, The Wall Street Journal, Financial Times, The Economist, Bloomberg, Al Jazeera, Euronews, NPR, PBS NewsHour, CNN, ABC News, CBS News, NBC News, DW, France 24, Le Monde |
| 아시아-태평양·중국 | South China Morning Post, Nikkei Asia, NHK World, Kyodo, The Japan Times, Asahi Shimbun, Yomiuri Shimbun, Mainichi, Nikkei, Caixin, The Straits Times, ABC(호주), The Hindu, Channel NewsAsia |
| 한국 | Korea JoongAng Daily, The Korea Herald, The Korea Times, KBS, 조선·중앙·동아·한겨레·경향, 한국경제·매일경제, 정부 정책브리핑(korea.kr) |
| 미국 정치 | The Hill, Axios, NPR, PBS, NYT, Washington Post, 주요 방송사 본사 기사, 여론조사 기관(Gallup, Pew Research, YouGov, Ipsos, Quinnipiac 등) |
| 중국 내정 | SCMP, Caixin, Reuters, Bloomberg, FT, Nikkei Asia, BBC, 신화·인민일보(당국 발표 확인용, 단독 출처 금지) |
| 영국·독일·프랑스 등 서유럽 내정 | BBC, The Guardian, FT, The Times, Sky News, DW, Der Spiegel, FAZ, Tagesschau, Le Monde, France 24, Le Figaro, 여론조사 기관(YouGov, Ipsos, Infratest dimap, Forsa, IFOP, Elabe 등) |
| 중남미 | Reuters, BBC Mundo, El País, MercoPress, Americas Quarterly, Buenos Aires Times, Folha de S.Paulo, O Globo, El Universal, Clarín, La Nación |
| 중동·아프리카 | Al Jazeera, BBC, Reuters, The National, Times of Israel, Haaretz, Africa News, Daily Maverick, The East African |
| 경제·시장 | Bloomberg, Reuters, Financial Times, WSJ, CNBC, Nikkei, 각국 정부·중앙은행·통계기관 발표 |
| 기술과학 | Reuters, Nature·Science 뉴스, MIT Technology Review, TechCrunch, The Register, WIRED·Ars Technica·The Verge(검색 결과로 개별 기사가 열릴 때) |

- **접근이 막힌 매체:** AP News, POLITICO, 연합뉴스는 Claude의 검색·열람 도구에서 차단되어 있다. 웹 검색 `allowed_domains`에 넣지 않는다(검색 요청 전체가 거부됨). 일반 검색 결과에 이들 원문 주소가 직접 나오면 쓰되, **재게재 사이트·캐시·미러로 우회하지 않는다.**
- 검색은 기본적으로 `allowed_domains` 없이 하고 결과에서 신뢰 매체 기사만 고른다. 특정 매체를 좁혀 찾고 싶으면 접근 가능한 도메인만 `allowed_domains`에 넣는다.
- **한 매체 쏠림 금지:** 한 매체가 리포트 전체 링크의 25%를 넘지 않게 하고, 한 그룹의 기사가 모두 같은 매체에서 나오지 않게 한다. 권역 기사는 가능하면 그 지역 사정에 밝은 매체와 국제 통신·방송을 섞는다.
- 유료 기사(Bloomberg, FT, WSJ 등)는 공개된 제목·요약만 이용하고 구독 제한을 우회하지 않는다. 링크는 원문 주소.

### 2-2. 쓰지 않는 출처

- 투자 정보·주식 홍보 사이트(The Motley Fool, StockTitan, The Closing Print, Investing.com, FXStreet, InvestmentNews, Benzinga, Seeking Alpha 등)
- 지역 TV·라디오 계열사의 통신 재게재(ABC13, WSMV, WCAX, AJC 재게재 등)와 Yahoo·MSN 등 포털 재게재
- 뉴스 요약·다이제스트·주간 모음(The Neuron, SingularityHub 주간 모음 등), 블로그, 보도자료 배포 사이트(PR Newswire 등), 콘텐츠 농장
- 국영 선전 매체를 단독 출처로 쓰는 것(Global Times, RT, KCNA 등은 '당국 입장'을 전할 때만, 다른 매체와 함께)
- 단독 출처의 미확인 의혹 보도
- 경제 지표·시장 수치는 공식 기관 발표나 Bloomberg·Reuters·FT·WSJ·한국 주요 경제지 보도를 기준으로 하고, 기준 시점·단위·출처를 적는다.

### 2-3. 기준 기간

- 직전 24시간 보도를 우선하고, 최대 48시간까지만 쓴다. 그보다 오래된 기사는 쓰지 않는다(큰 사건의 최신 후속 보도는 예외). 48시간 안에 3건이 정말 없으면 있는 만큼만 쓴다.

### 2-4. 최신 기사 찾는 법

- **최신 뉴스는 웹 검색 `mode: "extended"`로 찾는다.** 기본(standard) 검색 색인은 며칠 늦을 수 있어 24~48시간 안 기사가 잘 나오지 않는다. 검색어에 날짜(예: `November 27 2026`)나 `today`, 사건 핵심어를 넣는다.
- 열리지 않는 주소(`PROVENANCE_REQUIRED`·시간초과·robots 차단)는 다시 시도하지 말고 바로 검색으로 넘어간다. 검색 결과에 나온 기사 주소는 열 수 있다. 검색·열람 예산과 보조 에이전트 수는 2-6절을 따른다.
- 3-1절 주요국은 나라·그룹마다 따로 검색한다(예: `UK politics poll`, `Bundestag bill vote`, `Assemblée nationale budget`, `China State Council policy`, `US Senate bill`). 여러 나라를 한 검색어로 묶지 않는다.
- **보조 에이전트를 병렬로 쓴다(2-6절의 표에 정한 개수만).** 담당 권역 묶음마다 보조 에이전트를 하나씩 동시에 띄워, 각자 extended 검색 → 기사 본문 확인 → 후보 목록(제목·주소·게시일·핵심 사실)을 돌려받는다. 본 작업은 후보를 모아 중복을 정리하고 고르고 요약한다. 보조 에이전트에게도 2절·3절 규칙(출처, 기간, 주소를 만들지 않기)을 그대로 전달한다.
- **2차 검색:** 1차 결과로 3건이 안 되는 그룹은 다른 각도로 다시 찾는다. ① 현지어 검색어(독일어 `Bundestag Abstimmung`, 프랑스어 `Assemblée nationale vote`, 일본어 `国会 法案`, 중국어 `国务院 政策`, 스페인어 `Congreso votación`, 한국어 `국회 본회의`), ② 매체명+주제(`Reuters China property`, `BBC UK politics`), ③ 그날의 큰 사건명으로 후속 보도 찾기. 현지어 기사도 2-1·2-2 기준을 통과하면 쓴다(요약은 한국어).
- 본문 페이지가 열리지 않는 기사는 같은 사건을 다룬, 열리는 다른 신뢰 매체 기사로 사실을 확인한 뒤 쓴다. 제목만 보고 요약을 쓰지 않는다.

### 2-6. 효율 규칙 (검색·토큰 예산)

한 번의 실행(세션)은 웹 검색 200회를 보조 에이전트와 함께 나눠 쓴다. 에이전트를 많이 띄워도 총량은 같고, 한도에 걸려 중간에 끊기면 그때까지의 검색이 헛수고가 된다. 아래 상한을 지킨다.

| 작업 | 보조 에이전트 | 검색 상한 |
|---|---|---|
| Morning ① 중국·미국 | 2개 (중국 / 미국·캐나다) | 에이전트당 40회 |
| Morning ② 아태·유럽 | 3개 (일본 전담 / 한국·나머지 아태·동유럽 / 서유럽) | 에이전트당 35회 (합계 105회) |
| Morning ③ 중남미·중동·아프리카 | 3개 (섹션별) | 에이전트당 30회 |
| Morning ④ 경제·주식·기술·합치기 | 2개 (경제 표·기사 / 기술과학) | 경제 40 + 기술과학 40 = 합계 80회. **주식 시세는 검색하지 않는다**(자동 수집) |
| Evening ① | (폐지 — 중국·미국은 Evening ③이 맡는다) | — |
| Evening ② | 3개 (일본 / 나머지 아태 / 유럽) | 합계 90회 (주말 45회) |
| Evening ③ | 없음 (본 작업이 직접) | 합계 55회 (주말 28회) — 중국·미국 15회(주말 8회) 포함 |
| Evening ④ | 2개 (주식시장·경제 기사 / 기술과학) | 합계 60회 (주말 45회). **주식 시세는 검색하지 않는다**(자동 수집) |

- 그룹당 검색 4~6회가 목표다. 총 검색이 상한의 80%에 이르면 새 검색을 멈추고 지금까지의 후보로 작성한다.
- 2차 검색(2-4절)은 3건 미만 그룹에 대해 남은 예산이 있을 때만, 전체 20회 이내로 한다. 예산이 없으면 3건 미만·빈 그룹으로 두고 사유를 runs notes에 적는다.
- 열리지 않은 주소를 재시도하지 않는다. 이미 확인한 기사 주소를 다시 열지 않는다. 열람만 하는 보조 에이전트를 따로 띄우지 않는다.
- 자동 실행에서 거의 열리지 않는 매체 홈페이지는 열지 않는다(검색 결과의 제목·스니펫과 열리는 다른 매체 기사로 확인): BBC, CNBC, Bloomberg, SCMP, Washington Post, France 24, Japan Times, Ars Technica, The Verge, WIRED, tldr.tech. 비교적 잘 열리는 매체: Korea Herald, Euronews, Al Jazeera, ABC News(호주), NHK World, Taipei Times, Times of Israel. 검색 결과로 나온 개별 기사 주소는 먼저 열어 본다.
- **주말**(한국 날짜 기준 토·일, `TZ=Asia/Seoul date +%u` 가 6 또는 7)의 Evening은 위 표의 괄호 안 횟수로 줄인다. 새 소식이 적은 날이므로 빈 그룹을 허용한다.
- **실행 순서:** 모든 예약 작업은 저장소를 받은 직후, GUIDE.md 를 읽기 전에 먼저 끝난 작업인지 확인하고(자기 단계 결과 파일이 있으면 종료) 끝났으면 바로 종료한다.
- 주말·휴일 등 증시 휴장일에는 시장 조사에 검색을 쓰지 않고 지표표는 직전 마감값을 유지한다.

### 2-5. 웹페이지 여는 방법 (중요)

- **주소를 직접 만들거나 추측해서 열지 않는다.** 자동 실행에서는 권한 확인을 받을 수 없어 실패한다(PROVENANCE_REQUIRED).
- 웹페이지는 (1) 예약 작업 지시문에 적힌 주소, (2) 웹 검색 결과에 나온 주소, (3) 이미 연 페이지 안의 링크만 연다.
- 리포트의 기사 링크는 검색 결과나 연 페이지에서 실제로 확인한 원문 주소만 쓴다. 다른 사이트 재게재본 주소는 쓰지 않는다.
- 기술과학: tldr.tech 보관함은 자동 실행에서 거의 열리지 않으므로 열어 보지 않는다. 웹 검색(extended)으로 Reuters·Nature·MIT Technology Review·TechCrunch·The Register 등의 최신 기사를 찾고, 검색 결과에 원문 주소가 나온 것만 쓴다(`outlet`은 원문 매체명). AI 뉴스 다이제스트는 쓰지 않는다. Gmail은 사용하지 않는다.

## 3. 기사 선정·작성 원칙

- 세부 카테고리(그룹)마다 **중요도순 최소 3개, 최대 5개**. 단 `china`, `usa`, `asia-pacific`, `eu-west` 섹션의 그룹은 **최대 8개**까지 쓴다(3-1절). 검색 범위가 넓으니 여러 매체를 충분히 확인한 뒤 고른다. 검색이 부족하다는 이유로 줄이지 않는다.
- 정말 관련 보도가 없을 때만 `items`를 빈 배열로 둔다(앱에서 그 칸은 자동으로 숨겨진다).
- **앱에는 기사만 보인다.** 섹션·그룹의 `note`는 항상 빈 문자열 `""`로 둔다. 조사 경위·빈 칸 사유·대체 내역 같은 작업 메모는 `runs/DATE.json`의 `notes`에만 적는다.
- **요약에도 작업 메모를 쓰지 않는다.** "확인하지 못했다", "~로 대체함", "배경으로 포함함", "며칠 전 기사로", "재게재본" 같은 조사 과정 설명이나 매체 사정은 `summary`·`title_ko`에 넣지 않는다. 요약은 뉴스 내용만 담는다.
- 같은 사건을 다룬 여러 매체 기사는 한 항목으로 묶고 `links`에 여러 원문을 단다. 같은 기사를 여러 칸에 반복해 개수를 채우지 않는다.
- 사건 발생일(`event_date`)과 기사 게시일(`published`)이 다르면 둘 다 적는다.
- 확인되지 않은 주장은 단정하지 않는다. 당사자 주장, 정부 발표, 언론 보도를 구별해 쓴다.
- 경제 지표 수치는 경제 섹션의 `dashboard` 표에 모은다(4절 '경제 지표표'). 기사 항목의 `figure`·`source`는 기사 내용상 꼭 필요한 수치에만 쓴다.
- `title_orig`은 원문 제목 그대로, `title_ko`는 한국어 제목. 링크는 반드시 **기사 페이지로 직접 연결되는 URL**(홈페이지·검색 결과 링크 금지). 링크는 실제로 열어 보거나 검색 결과에서 확인한 것만 쓴다.
- 요약(`summary`)은 한국어 2~3문장, 자기 말로 쓴다. 원문 문장을 옮겨 적지 않는다(인용은 15단어 미만, 기사당 1회 이내).

### 3-1. 주요국 국내 상황 심층 조사

미국, 중국, **일본**, 영국, 독일, 프랑스와 그 밖의 OECD 회원국(이탈리아, 스페인, 캐나다, 호주, 네덜란드, 폴란드, 멕시코, 칠레, 이스라엘, 튀르키예 등)은 **한국 뉴스를 다루듯 국내 정치·경제·사회문화를 자세히** 조사한다. 따로 섹션을 만들지 않고, 각 나라가 속한 권역 섹션의 그룹에 넣는다(캐나다는 `usa` 섹션, 멕시코·칠레·콜롬비아·코스타리카는 `latam`, 튀르키예는 `eu-east`, 이스라엘은 `middle-east`). 뉴스거리가 있을 때만 넣고, 없는데 억지로 채우지 않는다.

- **정치 및 외교** 그룹에서 국내 정치를 빠뜨리지 않는다.
  - 선거: 대선·총선·지방선거·보궐선거·국민투표 일정과 결과, 후보 등록·경선·후보 토론, 당 대표·지도부 경선
  - 여론: 대통령·총리 국정 지지율, 정당 지지도, 주요 쟁점 여론. 조사 기관명, 조사 기간, 수치를 함께 쓰고, 조사 하나를 대세처럼 단정하지 않는다(가능하면 여러 조사를 비교).
  - 입법·정책 갈등: 법안 발의·상정·표결·거부권, 예산안·부채한도·셧다운, 연정 협상과 붕괴, 불신임, 개각, 위헌 판결·주요 소송, 여야 충돌
  - 중국: 당·정 인사, 중앙위 전체회의·전인대 입법, 반부패 조사, 지방 정책, 홍콩·대만 관련 국내 조치
  - 일본: 내각·총리 동정과 개각, 국회 법안·예산 심의와 표결, 내각 지지율·정당 지지율(NHK·교도통신·요미우리·아사히·마이니치·닛케이 조사, 기관·기간·수치 명시), 자민당 등 정당 내부 동향·연립 협상, 지방선거·보궐선거, 일본은행 통화정책과 엔화, 물가·임금(춘투)·세제, 방위·외교 정책의 국내 논쟁, 사회 이슈(저출산·이민·재해 대응)
- **경제** 그룹: 예산·세제·재정 적자, 고용·임금·물가 대책, 부동산, 산업·통상 정책, 파업과 노사 협상, 대형 기업 이슈
- **사회 및 문화** 그룹: 이민·난민, 교육, 보건·의료, 치안·사법 제도, 시위, 인권, 문화·종교 논쟁
- 정치 기사는 중립적으로 쓴다. 각 진영의 주장은 누가 한 말인지 밝혀 전하고, 평가나 전망은 출처가 한 것만 옮긴다.
- 이 나라들의 그룹은 최대 8개까지 쓸 수 있다(3절). **일본**은 아시아-태평양 섹션에서 한국 다음으로 비중 있게 다루고, 뉴스가 있으면 정치 및 외교·경제 그룹에 일본 국내 기사를 빠뜨리지 않는다.

## 4. 파일 형식

### 기사 항목 (item)
```json
{
  "title_ko": "한국어 제목",
  "title_orig": "Original headline",
  "summary": "한국어 요약 2~3문장.",
  "published": "2026-11-21",
  "event_date": "2026-11-20",
  "figure": "3.4% (2026년 10월, 전년동월비)",
  "source": "통계청",
  "links": [{ "outlet": "Reuters", "url": "https://www.reuters.com/...", "title": "Original headline" }]
}
```
`event_date`, `figure`, `source`는 해당될 때만 넣는다. `links`의 `outlet`은 매체 이름만 쓴다(예: `Reuters`; `AP (재게재: …)` 같은 표기 금지).

### 그룹 (group)
```json
{ "name": "정치 및 외교", "items": [ /* item 3~5개, 주요국 섹션은 3~8개 */ ], "note": "" }
```

### 섹션 (section)
```json
{ "id": "asia-pacific", "part": "2. 권역별 뉴스", "name": "1) 아시아-태평양", "groups": [ /* group */ ], "note": "" }
```

섹션 목록과 고정 순서(`id` / `part` / `name` / 그룹 이름):
| id | part | name | groups |
|---|---|---|---|
| headline | 1. 헤드라인 | 헤드라인 | 오늘의 헤드라인 (5~8개) |
| asia-pacific | 2. 권역별 뉴스 | 1) 아시아-태평양 | 정치 및 외교 · 경제 · 사회 및 문화 · 사건사고 |
| china | 2. 권역별 뉴스 | 2) 중국 | (같음) |
| usa | 2. 권역별 뉴스 | 3) 미국 | (같음) |
| eu-east | 2. 권역별 뉴스 | 4) 유럽 (1) 동유럽 | (같음) |
| eu-west | 2. 권역별 뉴스 | 4) 유럽 (2) 서유럽 | (같음) |
| latam | 2. 권역별 뉴스 | 5) 중남미 | (같음) — 중앙아메리카·카리브·남아메리카 |
| middle-east | 2. 권역별 뉴스 | 6) 중동 | (같음) |
| africa | 2. 권역별 뉴스 | 7) 아프리카 | (같음) |
| economy | 3. 경제 | 경제 | (맨 앞에 `dashboard` 지표표) + 헤드라인 · 한국 주식시장 · 미국 주식시장 · 주요 기업 |
| stocks | 4. 주식 | 주식 | 기사 그룹 없음. `dashboard`에 아래 8개 탭(지역)만 둔다 (아래 '주식 섹션') |
| tech | 5. 기술과학 | 기술과학 | 주요 기사 (웹 검색으로 찾은 최신 기술 기사 5~8개) |

### 경제 지표표 (economy 섹션의 `dashboard`)

경제 섹션은 기사 그룹보다 먼저 **한국 → 미국 → 세계** 순의 지표표를 보여 준다. 기사 그룹에는 거시경제 지표 그룹을 따로 두지 않는다.

```json
"dashboard": [
  { "id": "kr", "name": "한국", "en": "KOREA", "tables": [
      { "name": "주요 거시경제 지표", "rows": [ /* row */ ] },
      { "name": "주식시장·환율", "rows": [ /* row */ ] } ] },
  { "id": "us", "name": "미국", "en": "UNITED STATES", "tables": [
      { "name": "주요 거시경제 지표", "rows": [] },
      { "name": "주식시장", "rows": [] } ] },
  { "id": "world", "name": "세계", "en": "WORLD", "tables": [
      { "name": "주요 거시경제 지표", "rows": [] },
      { "name": "국제 유가·원자재", "rows": [] } ] }
]
```
row: `{ "name": "소비자물가 상승률(전년동월비)", "value": "2.8%", "change": "전월 2.9%", "period": "2026년 10월", "source": "국가데이터처", "url": "https://…" }`

- `value`는 단위를 붙인 최신 발표치, `period`는 기준 기간 또는 기준일(시장 지표는 `YYYY-MM-DD 종가`), `change`는 시장 지표면 `+1.23% (+45.67)`처럼 부호로 시작하는 등락, 거시 지표면 `전월 2.9%`처럼 직전 값.
- 지표마다 **가장 최근 공식 발표치**를 쓴다. 발표 기관 자료(한국은행, 국가데이터처, 산업통상부, 연준, BLS, BEA, Eurostat, ECB, 중국 국가통계국, 일본은행 등)나 그 발표를 전한 신뢰 언론 기사에서 확인한 값만 쓰고, `url`은 그 확인한 페이지 주소다. 투자 홍보 사이트는 출처로 쓰지 않는다.
- 확인하지 못한 지표는 행을 빼고, 추정치·예상치·기억에 의존한 값은 쓰지 않는다(빠진 사유는 `runs` notes에만).
- 기본 지표 목록(확인되는 것만, 순서 유지):
  - **한국 거시:** 기준금리, 소비자물가 상승률(전년동월비), 근원물가(농산물·석유류 제외), 실질 GDP 성장률(전기비·속보/잠정), 실업률(계절조정), 취업자 증감(전년동월비), 수출(금액·전년동월비), 무역수지, 경상수지
  - **한국 시장:** 코스피, 코스닥(직전 거래일 종가·등락률·포인트), 원/달러 환율(15:30 종가), 국고채 3년물 금리
  - **미국 거시:** 연방기금금리 목표 범위, CPI(전년동월비 또는 전월비), 근원 CPI, 근원 PCE, 실질 GDP 성장률(전기비 연율), 실업률, 비농업 고용 증감
  - **미국 시장:** S&P 500, 다우존스, 나스닥 종합, 러셀 2000, VIX, 미 국채 10년물 금리
  - **세계 거시:** 유로존 물가(HICP)·ECB 예금금리, 중국 GDP·CPI, 일본은행 정책금리·일본 근원 CPI(필요하면 영국·인도 등 주요국 지표 추가)
  - **세계 국제 유가·원자재:** 브렌트유(ICE 근월물 정산가, 달러/배럴), WTI(NYMEX 근월물 정산가), 두바이유(현물, 한국 도입 원유 기준), 금 현물 가격. 가능하면 한국 표에 `국내 유가` 표를 더해 휘발유·경유 전국 평균 판매가격(원/리터, 한국석유공사 오피넷 발표 또는 이를 전한 신뢰 언론)을 넣는다.

**출처가 서로 다를 때 (지표를 빼지 않는다)**
- 출처 간 값이 다른 것은 대부분 **기준 시점이 달라서**다(장중 시세 vs 정산가·종가, 미국 날짜 vs 한국 날짜, 속보치 vs 수정치). 먼저 같은 기준끼리 맞춘다: 시장 지표는 **해당 거래소의 공식 종가·정산가**, 거시 지표는 **발표 기관의 최신 공식치(수정치가 나왔으면 수정치)**.
- 기준을 맞춘 뒤에도 값이 다르면 아래 우선순위가 가장 높은 출처의 값을 쓴다. `period`에 기준을 밝힌다(예: `2026-11-27 ICE 정산가`, `2026-11-27 종가`, `2026년 10월(수정치)`). 다른 값은 `runs` notes에만 적는다.
  - 유가: Reuters 원유 시황 기사의 정산가 → Bloomberg → CNBC·FT → 미국 에너지정보청(EIA). 두바이유: 한국석유공사(오피넷)·Reuters → 한국 주요 경제지.
  - 주가지수·금리·환율: 거래소·발표 기관(한국거래소, 한국은행, S&P Dow Jones Indices, 미 재무부) → Reuters → Bloomberg·CNBC → Korea Herald·Korea JoongAng Daily·한국경제·매일경제.
  - 금: Reuters 금 시황(현물) → Bloomberg → CNBC.
  - 거시 지표: 발표 기관 원자료 → Reuters·Bloomberg → 각국 주요 언론.
- 신뢰 출처 하나에서라도 기준과 날짜가 분명한 값을 확인했다면 그 값을 쓴다. **어떤 신뢰 출처에서도 기준·날짜가 분명한 값을 확인하지 못한 경우에만** 행을 뺀다.

### 주식 섹션 (`stocks`)

경제 지표표와 **같은 형식**의 `dashboard`를 쓰되, 지역(region) 8개가 앱의 탭이 된다. 순서와 `id`·`name`은 고정이다.

```json
{ "id": "stocks", "part": "4. 주식", "name": "주식", "groups": [], "note": "",
  "dashboard": [
    { "id": "core",    "name": "해외투자(코어)",        "tables": [ { "name": "표 이름", "rows": [ /* row */ ] } ] },
    { "id": "hedge",   "name": "해외투자(헤지 및 방어)", "tables": [] },
    { "id": "isa",     "name": "국내투자(ISA)",         "tables": [] },
    { "id": "reserve", "name": "국내투자(예비자금)",    "tables": [] },
    { "id": "pension", "name": "국내투자(연금저축)",    "tables": [] },
    { "id": "irp",     "name": "국내투자(IRP)",         "tables": [] },
    { "id": "etf",     "name": "주요 ETF",             "tables": [] },
    { "id": "crypto",  "name": "가상화폐",              "tables": [] } ] }
```

- row 형식과 `value`·`change`·`period`·`source`·`url` 규칙은 경제 지표표와 같다(종목은 직전 거래일 종가, 가상화폐는 기준 시각을 `period`에 적는다).
- **조사할 종목은 아래 '관심 종목' 목록에 적힌 것뿐이다.** 목록에 없는 종목은 조사하지 않고, 목록이 비어 있는 탭은 `tables: []`로 둔다(앱에는 '아직 등록된 종목이 없습니다'로 보인다).
- 아래 '관심 종목'이 비어 있는 탭은 검색 없이 `tables: []`로 둔다.
- **시세는 이 작업이 조사하지 않는다.** 아래 표는 표시 이름 기준표일 뿐이고, 값은 자동 수집(GitHub Actions)이 `prices/` 에 따로 만들어 앱이 합쳐 보여 준다. 이 작업은 `dashboard` 의 8개 탭만 `tables: []` 로 둔다(검색·보조 에이전트·웹 열람 모두 쓰지 않는다 — 토큰 절감).
- Morning part4가 이 섹션을 만든다(경제 다음, 기술과학 앞). Evening part4도 같다.

**관심 종목** (사용자가 사진으로 알려 준 목록. 탭 순서·종목 순서를 그대로 지킨다)

각 탭의 `tables`에는 표 하나(`name`: `시세`)를 두고, 종목마다 row 하나를 쓴다. row의 `name`은 아래 `표시 이름` 그대로 쓴다.

| 탭 id | 표시 이름 (코드·상장 시장) |
|---|---|
| core 해외투자(코어) | `SPYM · S&P500 (미국)`, `iShares S&P500 엔화헤지 (일본 상장·엔)`, `SPPE (독일 상장·유로)`, `QQQM · 나스닥100 (미국)`, `SPMO · S&P500 모멘텀 (미국)`, `SCHD · 미국 배당 (미국)`, `IDEV · 선진국 (미국)`, `IEMG · 신흥국 (미국)` |
| hedge 해외투자(헤지 및 방어) | `SGOV · 미국 초단기국채 0-3M (미국)`, `VGLT · 미국 장기국채 (미국)`, `금 99.99_1kg (KRX 금시장·원/g)` |
| isa 국내투자(ISA) | `TIGER 미국S&P500 (360750)`, `TIGER 미국나스닥100 (133690)`, `TIGER 미국배당다우존스 (458730)` |
| reserve 국내투자(예비자금) | `KODEX KOFR금리액티브(합성)`, `KODEX CD금리액티브(합성)` |
| pension 국내투자(연금저축) | `TIGER 미국배당다우존스 (458730)`, `TIGER 미국S&P500 (360750)`, `KIWOOM 미국S&P500모멘텀 (0137V0)`, `TIGER 미국나스닥100 (133690)` |
| irp 국내투자(IRP) | `TIGER 미국배당다우존스 (458730)`, `TIGER 미국S&P500 (360750)`, `KIWOOM 미국S&P500모멘텀 (0137V0)`, `ACE 미국나스닥100미국채혼합50액티브 (438100)` |
| etf 주요 ETF (표 7개로 나눔) | 1. 첨단 연산: `SMH · 반도체`, `DTCR · 데이터센터·디지털 인프라`, `QTUM · 양자컴퓨팅·머신러닝` / 2. 에너지·전력: `GRID · 스마트그리드·전력망`, `URA · 원자력·우라늄` / 3. 자원안보: `COPX · 구리`, `REMX · 희토류·전략광물`, `FIW · 수자원·수처리`, `MOO · 농업·식량` / 4. 첨단 제조: `BOTZ · 로봇·자동화` / 5. 국가안보: `SHLD · 첨단 방위산업`, `CIBR · 사이버보안`, `UFO · 우주산업·위성` / 6. 생명과학: `XBI · 바이오테크놀로지` / 7. 글로벌 공급망: `BOAT · 해운·물류` (모두 미국 상장) |
| crypto 가상화폐 | `BTC · 비트코인 (USD)`, `ETH · 이더리움 (USD)` |

**시세 수집 방식 (검색 없음)**
- 저장소의 GitHub Actions(`.github/workflows/prices.yml`, `scripts/fetch_prices.py`)가 매일 06:05(Morning, 06:17·06:28 재시도)·16:25(Evening, 17:10·17:55 재시도) KST에 위 28개 종목의 종가를 받아 `prices/DATE.json`·`prices/DATE-evening.json` 으로 저장한다. 앱은 이 파일을 우선 쓰고, 값을 받지 못한 종목은 `확인 불가`로 보여 준다.
- 값 형식: 미국 상장 `$85.29`, 일본 `379.2엔`, 독일 `17.54유로`, 국내 `23,590원`, 금 `161,100원/g`, 가상화폐 `$46,958.66`(실행 시점 가격, 24시간 변동). `period` 는 `2026-12-09 종가`.
- 미국 상장 종목은 Yahoo → 네이버 해외주식 → TradingView → Nasdaq 순으로 시도하고(Nasdaq 은 시간 초과가 나면 그 실행에서는 건너뜀), 모두 실패하면 최근 7일 안의 마지막 정상값을 `period`의 원래 기준일과 함께 이어서 보여 준다. 종목을 바꾸거나 더하려면 `scripts/fetch_prices.py` 의 표(`N`, `REGIONS`)와 이 표를 함께 고친다. **리포트 작업(Morning·Evening ④)은 `prices/` 와 이 스크립트를 고치지 않는다.**

### parts/DATE-partN.json
```json
{ "date": "DATE", "part": 1, "generatedAt": "ISO8601", "sections": [ /* 담당 섹션 */ ], "notes": [] }
```

### reports/DATE.json (최종)
```json
{
  "date": "DATE",
  "title": "YYYY. MM. DD. Daily News Report",
  "generatedAt": "ISO8601 (+09:00)",
  "status": "complete | partial | failed",
  "counts": { "items": 0, "emptyGroups": 0 },
  "notes": ["(앱에는 표시되지 않는 작업 기록) TLDR 2026-11-21호 없음(주말): 직전 호와 Ars Technica로 보완"],
  "sections": [ /* 위 표 순서대로 12개 */ ]
}
```

### runs/DATE.json
```json
{
  "date": "DATE",
  "part1": { "status": "ok | partial | failed", "startedAt": "", "finishedAt": "", "notes": [] },
  "part2": { "status": "", "startedAt": "", "finishedAt": "", "notes": [] },
  "part3": { "status": "", "startedAt": "", "finishedAt": "", "notes": [] },
  "part4": { "status": "", "startedAt": "", "finishedAt": "", "notes": [] }
}
```

### index.json
```json
{ "latest": "DATE", "updated": "ISO8601", "dates": ["DATE", "…최신순"] }
```

## 5. 점검 (푸시 전)

- JSON이 문법적으로 올바른지 확인한다(`python3 -m json.tool`).
- 그룹마다 items 3~5개(china·usa·asia-pacific·eu-west는 3~8개)인지 확인한다. 모든 섹션·그룹의 `note`가 빈 문자열인지, `summary`에 조사 과정 메모가 섞이지 않았는지 확인한다.
- 모든 item에 `links`가 1개 이상 있고 URL이 `https://`로 시작하며 기사 페이지 주소인지 확인한다.
- 링크 도메인 분포를 세어 한 매체가 25%를 넘지 않는지, 2-2의 '쓰지 않는 출처'가 섞이지 않았는지 확인하고, 걸리면 2-1의 신뢰 매체 기사로 바꾼다.
- 경제 `dashboard`에 한국·미국·세계 표가 모두 있고, 각 행에 `value`·`period`·`source`·`url`이 있는지 확인한다.
- `status`는 빈 그룹이 3개 이하이고 모든 섹션이 있으면 `complete`, 그 밖에는 `partial`.

## 6. Evening 리포트 (매일 17:30 전 완성)

Evening은 **그날 Morning 리포트(`reports/DATE.json`) 이후에 새로 생긴 일과 달라진 일만** 다룬다. 섹션·그룹 구성, 그룹별 기사 수 범위, 매체·작성 규칙(2~5절)은 Morning과 똑같다.

| 단계 | 시각(KST) | 담당 | 결과 파일 |
|---|---|---|---|
| evening-part1 | (폐지) | 중국·미국은 evening-part3 에서 함께 조사 | — |
| evening-part2 | 14:59 | 권역 ① 아시아-태평양, ④ 유럽(동유럽, 서유럽) | `parts/DATE-evening-part2.json` |
| evening-part3 | 15:27 | 권역 ② 중국, ③ 미국, ⑤ 중남미, ⑥ 중동, ⑦ 아프리카 | `parts/DATE-evening-part3.json` |
| evening-part4 | 16:43 | 헤드라인, 경제, 기술과학 + 합치기 | `reports/DATE-evening.json`, `index.json` |

### 6-1. 무엇을 넣나
- **기준 시각:** Morning 리포트의 `generatedAt`(없으면 DATE 06:00 KST). 그 이후 보도된 기사만 쓴다.
- **겹침 제외:** 먼저 `reports/DATE.json`을 읽고, 거기 실린 사건과 같은 사건은 넣지 않는다. 같은 기사 주소는 물론, 다른 매체가 같은 사실을 다시 보도한 것도 제외한다.
- **변화는 넣는다:** Morning에 실린 사건이라도 그 뒤 새 사실이 생겼으면(표결 결과, 사상자 수 변동, 공식 발표, 시장 마감, 체포·사임 등) 넣고, item에 `"update": true`를 붙인다. 이때 `summary` 첫 문장에 아침 이후 무엇이 달라졌는지를 쓴다(예: "오전에 예고된 하원 표결이 오후에 찬성 218표로 가결됐다."). 앱에는 '업데이트' 표시가 붙는다.
- **새 사건:** Morning 이후 처음 보도된 사건은 그대로 넣는다(`update` 없음).
- **기사 수:** 그룹별 범위는 Morning과 같다. 다만 겹치는 소식으로 채우지 않는다. 새 소식이 모자라면 그 그룹은 있는 만큼만 넣고(0건이면 `items: []`), 사유는 runs 파일 notes에만 적는다.
- **경제 dashboard:** Evening에는 **주식시장 표만** 넣는다 — 한국 `주식시장·환율`(당일 15:30 마감값)과 미국 `주식시장`(직전 거래일 종가). 거시경제 지표·국제 유가·원자재 표는 Morning에만 둔다(`dashboard`에 한국·미국 두 지역, 각 표 하나).
- **헤드라인:** Evening 각 섹션에서 고른 가장 중요한 새 소식·변화 5~8개.

### 6-2. 파일
- `parts/DATE-evening-partN.json`: `{ "date": "DATE", "edition": "evening", "part": N, "generatedAt": "", "sections": [], "notes": [] }`
- `reports/DATE-evening.json`: Morning 최종 파일과 같은 형식에 `"edition": "evening"`, `"since": "Morning generatedAt"`을 더하고, `title`은 `YYYY. MM. DD. Daily News Report · Evening`.
- `runs/DATE-evening.json`: runs 형식과 같음(part1~part4).
- `index.json`: `evening` 배열 맨 앞에 DATE 추가(중복 금지), `latestEvening`과 `updated` 갱신. **`dates`·`latest`는 Morning 전용이므로 건드리지 않는다.**
- 멱등성: `reports/DATE-evening.json`의 `status`가 `complete`면 끝낸다. 자기 단계의 evening part 파일이 있으면 그 단계는 다시 하지 않는다. Morning 파일(`reports/DATE.json`, `parts/DATE-partN.json`, `runs/DATE.json`)은 읽기만 하고 고치지 않는다.
- 커밋 메시지: `DATE evening-partN`.
- Morning 리포트가 없으면 전날 Morning·Evening 리포트를 기준으로 겹침을 판단하고, 기준 시각은 DATE 00:00 KST로 한다. Morning 최종 파일은 없고 `parts/DATE-partN.json`만 있으면 그 파일들을 겹침 기준으로 쓰고 기준 시각은 그중 가장 늦은 `generatedAt`으로 한다.

### 6-3. Evening 효율 규칙
- **중국·미국**은 미국 동부 기준 새벽대라 새 소식이 적으니 evening-part3 에서 합계 15회(주말 8회) 안으로만 찾고 빈 그룹을 허용한다. 보조 에이전트와 열람 전용 보조 에이전트는 쓰지 않는다.
- **evening-part4** 는 evening part1~3 파일이 없는 권역을 직접 조사하지 않고 빈 그룹으로 둔다(status `partial`, 사유는 runs notes). 검색은 주식시장 표·경제 기사·기술과학·헤드라인 보강에만 쓴다.
- 각 단계는 2-6절의 검색 상한을 지킨다. 한도에 가까워지면 검색을 멈추고 확보한 것으로 쓴다.

## 7. 예약 작업 절차 (8개 작업이 모두 이 절을 따른다)

예약 작업의 지시문은 짧게 두고 세부는 이 절에 둔다. 사람이 지켜보지 않는 자동 실행이므로 질문하지 않고 끝까지 한다. Gmail 등 메일 도구는 쓰지 않는다.

### 7-1. 공통 순서
1. 저장소 준비: 세션에 없으면 `add_repo`(owner `snynn112`, repo `daily-news-report`, access `push`) 후 `git clone --depth 1 https://github.com/snynn112/daily-news-report`, 있으면 `git pull`.
2. `DATE=$(TZ=Asia/Seoul date +%F)`, 요일 `TZ=Asia/Seoul date +%u`(6·7 주말). **GUIDE.md 를 읽기 전에** 끝난 작업인지 확인한다(작업별 기준은 7-2). 끝났으면 한 줄만 남기고 종료한다.
3. **GUIDE.md 는 필요한 절만 읽는다.** `grep -n '^## \|^### ' GUIDE.md` 로 위치를 찾고 `sed -n 'A,Bp'` 로 읽는다. 읽을 범위는 7-2 표. 전부 읽지 않는다.
4. 조사·작성 → 결과 파일 저장 → `python3 -m json.tool` 검증 → 커밋(`DATE partN` 또는 `DATE evening-partN`) → `main` 푸시(충돌 시 `git pull --rebase` 후 1회 재시도). 한도에 가까워도 푸시까지는 끝낸다.
5. 마지막 응답: 한국어 한 줄(③·④는 3줄 이내 알림 형식).

### 7-2. 작업별 기준

| 작업 | 끝난 것으로 보는 조건 | 읽을 범위 | 담당 |
|---|---|---|---|
| Morning ①②③ | `reports/DATE.json` 또는 `parts/DATE-partN.json` 있음 | 1·2·3절, 4절 '기사 항목'~'섹션'·'parts', 5절 | 권역 조사 → `parts/DATE-partN.json` |
| Evening ①②③ | `reports/DATE-evening.json` 또는 `parts/DATE-evening-partN.json` 있음 | 위 + 6절 | 같음, Morning 이후 새 소식·변화만 |
| Morning ④ | `reports/DATE.json` 있음 | 1·2·3절, 4절 '기사 항목'~'섹션'·'경제 지표표'·'parts', 5절 | 7-3 |
| Evening ④ | `reports/DATE-evening.json` 있음 | 위 + 6절 | 7-3 |

주식 섹션·`prices/`·`scripts/` 는 읽을 필요도 고칠 필요도 없다(자동 수집·합치기 스크립트 담당).

### 7-3. ④ 단계(최종 완성)
1. **시작 표시:** 조사에 들어가기 전에 `runs/DATE[-evening].json` 의 part4 에 `startedAt` 만 적어 바로 푸시한다(재시도 작업이 진행 중인지 알아본다).
2. 조사: 2-6절 예산·보조 에이전트 수를 지킨다. Morning: 경제 지표표 전체(한국·미국·세계) + 경제 기사 + 기술과학 + 헤드라인. Evening: 주식시장 표(한국·미국)만 + 경제 기사 + 기술과학 + 헤드라인(6-1절).
3. `parts/DATE[-evening]-part4.json`(형식은 parts 와 같음, `sections` 에 **headline·economy·tech** 만)을 쓴다. 앞 단계(part1~3)가 없는 권역은 Morning 만 예산 안에서 같은 파일에 함께 넣고, Evening 은 직접 조사하지 않는다.
4. `python3 scripts/merge_report.py DATE [evening]` 를 실행한다. 경고(링크 없음·25% 초과·쓰지 않는 출처·Morning 과 겹침·작업 메모 의심 등)가 나오면 part4(또는 해당 part) 파일을 고쳐 경고가 없어질 때까지 다시 실행한다. 최종 리포트를 손으로 합치거나 고치지 않는다. (합치기 스크립트가 3일 지난 `parts/` 파일도 자동으로 지운다.)
5. `runs/DATE[-evening].json` part4 항목을 마무리하고 커밋·푸시한다(`DATE part4`, `DATE evening-part4`).
6. 시세 파일 확인: `prices/DATE.json`(Morning) 또는 `prices/DATE-evening.json`(Evening)이 없으면 `gh api -X POST repos/snynn112/daily-news-report/actions/workflows/prices.yml/dispatches -f ref=main -f 'inputs[edition]=morning'`(Evening 은 `evening`)을 한 번 실행해 본다. 실패해도 무시한다(자동 수집이 따로 돈다).

### 7-4. ④ 재시도 작업
Morning ④(05:55)와 Evening ④(16:43)는 각각 재시도 작업이 06:12·17:00 에 한 번 더 뜬다. 재시도 작업은 `reports/DATE[-evening].json` 이 있으면 바로 종료한다. 없고 `runs` part4 의 `startedAt` 이 12분 안이면(원래 작업이 진행 중) 종료한다. 시작 표시가 없거나 12분이 지났으면 7-3 을 처음부터 한다(이미 있는 `parts/` 파일은 다시 만들지 않는다).

### 7-5. ④ 작성 범위 요약 (재시도 작업이 참고)
- **Morning ④:** `parts/DATE-part4.json` 의 sections = headline·economy·tech. economy `dashboard` 는 한국(거시 / 주식시장·환율 / 가능하면 국내 유가)·미국(거시 / 주식시장)·세계(거시 / 국제 유가·원자재), 기사 그룹은 헤드라인·한국 주식시장·미국 주식시장·주요 기업 각 3~5개. tech 5~8개, headline 5~8개. 조사: 보조 에이전트 2개(경제 / 기술과학), 검색 합계 80회(경제 40 + 기술과학 40). part1~3 중 없는 권역은 같은 파일에 예산 안에서 채운다. 알림용 마지막 응답 3줄(`📰 YYYY. MM. DD. Daily News Report 준비 완료`, 상태·기사 수, 문제 요약, 주소 https://workingtorch-scheduler.netlify.app/#news).
- **Evening ④:** `parts/DATE-evening-part4.json` 의 sections = headline·economy·tech, 모두 Morning 이후 새 소식·변화만. economy `dashboard` 는 한국 `주식시장·환율`(15:30 마감값)·미국 `주식시장`(직전 거래일 종가) 두 표만. 기사 그룹 최대 5개, tech 최대 8개, headline 5~8개. 조사: 평일 보조 에이전트 2개·검색 합계 60회, 주말 45회(주식시장 조사 생략). evening part1~3 이 없는 권역은 직접 조사하지 않는다. 알림용 3줄(`🌙 YYYY. MM. DD. Daily News Report · Evening 준비 완료`, 새 기사·업데이트 수, 문제 요약, 주소 …/#news-evening).
- 공통: 주식 섹션은 쓰지 않는다. AP News·POLITICO·연합뉴스 차단(allowed_domains 금지). 링크는 확인한 실제 기사 원문, 요약은 한국어 2~3문장, 한 매체 25% 초과 금지, note 는 "".

## 8. 주요기업 리포트 (Morning 전용, 하루 한 번)

(앱 표시 순서는 …주식 → **주요기업 리포트** → 기술과학. 주요기업 리포트가 보이는 Morning 에서는 앱이 기술과학의 번호를 6으로 바꿔 보여 주므로 뉴스 파일의 `part` 는 그대로 `5. 기술과학` 로 둔다.)

57개 해외기업(16개 섹터)을 매일 아침 한 번 조사해 `companies/DATE.json` 으로 올린다. 뉴스 리포트(`reports/`)와 **별도 파일**이라 뉴스 작업과 서로 영향을 주지 않는다. 앱은 주식 탭과 기술과학 탭 사이에 '주요기업 리포트'로 보여 준다. Evening 에는 만들지 않는다.

- **관찰 목록:** `watch.json`(기업 57개·섹터 16개·참고 ETF 18개)이 유일한 기준이다. 기업·ETF 를 바꾸려면 `scripts/make_watch.py` 를 고쳐 다시 실행한다. **목록을 임의로 바꾸지 않는다.** 새 후보는 `issues` 가 아니라 `candidates` 에 적는다(앱에 표시).
- **시세는 조사하지 않는다.** 종가·등락률·거래량·현지 거래일은 자동 수집(`scripts/fetch_companies.py` → `prices/DATE-companies.json`)이 채운다. 이 작업은 **원인과 의미(질적 분석)만** 쓴다. 거래량 비교 기준은 최근 30거래일 평균(TradingView 제공값)이다.
- **우선 조사 대상:** 시세 파일에서 `|chg| ≥ 3` 이거나 `volx ≥ 2` 인 기업(앱의 '주요 주가 변동 기업' 표에 자동으로 올라간다), 그리고 시장·동종업계와 다르게 움직인 기업.
- **조사 순서:** ① `git pull` ② `prices/DATE-companies.json` 이 없으면 `gh api -X POST repos/snynn112/daily-news-report/actions/workflows/448090899/dispatches -f ref=main -f 'inputs[edition]=companies'` 로 한 번 실행하고 최대 3분 기다린다(없어도 진행, 변동 원인은 뉴스로 판단) ③ 담당 기업 조사 ④ 파일 저장·검증·푸시.

### 8-1. 작업 분담 (예약 작업 2개)

| 작업 | 시각(KST) | 담당 | 결과 |
|---|---|---|---|
| 주요기업 ① | 06:21 | 섹터 01~08 (기업 1~40) | `parts/DATE-company1.json` |
| 주요기업 ② | 06:51 | 섹터 09~16 (기업 41~57) + 전체 종합 + 합치기 | `parts/DATE-company2.json`, `companies/DATE.json` |

- 멱등성: `companies/DATE.json` 의 `status` 가 `complete` 면 끝낸다. 자기 단계 `parts/` 파일이 있으면 그 단계는 다시 하지 않는다(②는 합치기만 다시 할 수 있다).
- **검색 예산(토큰 절감):** ① 합계 45회(보조 에이전트 3개: 섹터 01~03 / 04~06 / 07~08, 각 15회), ② 합계 45회(보조 에이전트 2개: 섹터 09~13 / 14~16 + 일정·거시, 각 22~23회). **섹터 단위로 묶어 검색**한다(그 섹터 기업 이름 3~5개를 한 검색어에 넣고 최신 뉴스·공시를 찾는다. 섹터당 2~3회). 개별 검색은 시세 파일에서 `|chg| ≥ 3` 이거나 `volx ≥ 2` 인 기업, 또는 묶음 검색에서 중요한 사건이 보인 기업에만 기업당 1~2회 더한다. 묶음 검색에서 아무것도 안 나온 기업은 `○`(조사했으나 특이사항 없음)로 하되, 그 섹터를 아예 검색하지 못했다면 `－`. 한도의 80%에서 새 검색을 멈춘다. 평일·주말 구분 없음(휴장 기업은 `halt`).
- 출처·기준 기간은 2절과 같다(직전 24시간, 최대 48시간). 기업 IR·거래소 공시·정부·규제기관·신뢰 언론 우선, 영어·일본어·중국어 원문 활용. 확인하지 못한 가격·뉴스·수치를 만들지 않는다. 조사하지 못한 기업을 '특이사항 없음'으로 처리하지 않는다(`mark: "－"`).

### 8-2. parts 파일 형식 (`parts/DATE-company1.json`, `company2.json`)
```json
{ "date": "DATE", "part": 1, "generatedAt": "ISO8601",
  "notes": {
    "NVDA": { "mark": "●", "text": "특이사항 한 문장(한국어, 60자 안팎)", "cause": "주가 변동 원인 한 문장(변동이 크거나 거래량이 많았을 때만)",
              "links": [ { "outlet": "Reuters", "url": "https://…" } ] }
  },
  "sectors": { "02": "섹터 동향 1~2문장(그날 가장 중요한 변화 하나만). 특이사항이 없으면 이 키를 쓰지 않는다." },
  "run": [ "작업 기록(앱에 표시 안 됨)" ] }
```
- `notes` 의 키는 티커. **담당 기업 전부**에 `mark` 를 쓴다: `●` 주요 변화 발생 / `○` 특이사항 없음 / `△` 일부 자료 미확인 / `－` 조사 불가·자료 미확인. 휴장·거래정지면 `"halt": "휴장"` 또는 `"거래정지"` 를 더한다. `○` 인 기업은 `text` 를 `"특이사항 없음"` 으로 쓰고 `links` 는 생략할 수 있다. `●`·`△` 는 `text` 와 `links` 가 필요하다.
- **변동 원인을 확인하지 못했으면** `cause` 에 `"원인 미확인"` 이라고만 쓴다. 추측하지 않는다.
- 사실·기업 전망·시장 전망·자체 분석을 구분해 쓴다(`text`·`cause` 안에서 "회사 전망", "시장 예상", "분석:" 으로 표시). 출처 없는 정보를 확정 사실로 쓰지 않는다.
- 런던 상장 주가는 GBX(펜스)임을 헷갈리지 않는다(시세 파일이 단위를 붙여 준다).
- **간결하게 쓴다.** 전문 용어·수치 나열·배경 설명을 줄이고, 한국어 한두 문장으로 '무슨 일이 있었고 왜 중요한가'만 쓴다. `○` 기업은 `text` 를 `특이사항 없음`으로 두고 `cause`·`links` 를 쓰지 않는다. `●` 기업도 `text` 한 문장, `links` 1~2개.
- 요약·`text` 에는 작업 메모("확인하지 못함", "대체함" 등)를 쓰지 않는다.

### 8-3. 최종 파일 (`companies/DATE.json`, ②가 만든다)
`python3 scripts/merge_companies.py DATE` 가 `parts/DATE-company1.json`·`company2.json` 과 ②가 쓴 `parts/DATE-company-final.json` 을 합친다. 손으로 합치지 않는다. 경고(링크 없음, 57개 누락·중복, `●` 인데 text 없음, 쓰지 않는 출처 등)가 나오면 해당 part 파일을 고쳐 없어질 때까지 다시 실행한다.

`parts/DATE-company-final.json` (②가 직접 쓴다. 전체를 보고 종합):
```json
{ "date": "DATE",
  "issues": [ { "title": "사건 제목", "event": "발생한 사건(한 문장)", "companies": ["NVDA","TSM"], "figures": "핵심 수치(있을 때만)",
                "why": "중요한 이유(한 문장)", "impact": "단기·중장기 영향(한 문장)", "watch": "향후 확인할 점(한 문장)",
                "links": [ { "outlet": "…", "url": "https://…" } ] } ],
  "linkage": [ { "title": "산업 간 연결 제목", "chain": "A → B → C", "analysis": "분석(2문장 이내)", "korea": "삼성전자·SK하이닉스 등 영향(관련 있을 때만, 한 문장)" } ],
  "schedule": [ { "date": "2026-12-31", "time": "22:30 KST", "kind": "실적|제품·기술|경제지표|정책·규제|인허가|국제정치경제", "text": "내용(한 줄)" } ],
  "candidates": [ "새 후보 기업과 이유(관찰 목록 변경 아님)" ] }
```
- `issues`: 가장 중요한 사건 최대 5개. `linkage`: 1~3개(분석 가설은 실제 자료로 검증하고 상관을 인과로 단정하지 않는다). `schedule`: 향후 7일 중 시장에 영향이 큰 것만 최대 10건, 한국시간 환산.
- 최종 파일은 `{date, generatedAt, status, issues, linkage, schedule, candidates, sectors, notes}` 형태이며 앱이 `watch.json`·시세 파일과 합쳐 보여 준다. `status` 는 57개 기업이 모두 `notes` 에 있으면 `complete`, 아니면 `partial`.
- `index.json` 의 `companies` 배열 맨 앞에 DATE 를 넣고 `latestCompanies` 를 갱신한다(스크립트가 한다).
- 커밋 메시지: `DATE company1`, `DATE company2`.

## 9. 뉴스의 관련 기업·ETF 표시

앱이 `watch.json` 의 별칭·키워드로 모든 뉴스 항목(제목·요약)을 훑어 **관찰 기업 57개**와 **주요 ETF 15개 섹터(보조 3개 포함)** 에 해당하면 항목에 배지를 붙인다(`🏢 엔비디아`, `📈 반도체 SMH`). 뉴스 작성 작업은 따로 할 일이 없다. 다만 기사를 고를 때 관찰 기업·섹터와 관련된 기사를 빠뜨리지 않는다. 별칭·키워드 보완은 `scripts/make_watch.py` 에서 한다.

## 10. 분기 리밸런싱 리뷰 (분기 말일 아침 한 번)

매일 쌓인 `companies/`·`prices/*-companies.json` 을 모아 **분기마다** 관찰 목록(섹터·기업·ETF)을 점검하고, 추가·제외·교체할 대상과 이유를 제시한다. 사용자가 결과를 보고 직접 조치하므로 **`watch.json`·`make_watch.py` 는 절대 고치지 않는다.**

- **시각:** 3·6·9·12월 마지막 날 08:13 KST(예약 작업이 28~31일마다 깨어 '오늘이 말일인지' 먼저 확인하고 아니면 한 줄만 남기고 종료). 말일 아침 주요기업 리포트(약 07:30)가 반영된 뒤에 돈다.
- **순서(토큰 절감):** ① `git pull` ② `companies/` 리포트일이 20일 미만이면 `quarterly/ID-data.json` 을 만들지 않고 '자료 부족' 한 줄로 종료 ③ `python3 scripts/quarter_data.py ID` (ID=`YYYY-Qn`)로 통계를 만든다 ④ 그 통계 파일과 직전 분기 `quarterly/` 결과만 읽고 판단한다 — **일별 리포트를 다시 읽지 않는다** ⑤ 새 후보·제외 후보만 웹 검색으로 확인(합계 **20회 이내**, 후보당 1~2회, 보조 에이전트 없이 직접) ⑥ `quarterly/ID.json` 작성·검증 ⑦ `quarterly/index.json` 갱신 ⑧ 커밋 `ID quarterly`, main 푸시.
- **판단 기준(자산운용사 방식):** 섹터는 분기 수익률·● 빈도·ETF 흐름·구조적 성장성으로 '유지/확대 검토/축소 검토/제외 검토/신설 검토', 기업은 분기 수익률·시장 대비 상대 성과·조사된 사건(●)·'조사 못 함(－)' 비율·경쟁력 변화·`candidates` 반복 등장 횟수로 '추가/제외/교체/유지(관찰)'. 단기 주가 예측·매매 추천은 쓰지 않는다. 변경 제안은 근거가 뚜렷한 것만(분기당 섹터 3개, 기업 6개 이내), 없으면 "변경 없음"이라고 쓴다. 한 번 눈에 띈 것만으로 제외하지 않고 **2개 분기 연속**일 때 '제외'를 권고하고 첫 분기는 '유의 관찰'로 쓴다.
- **형식** (`quarterly/ID.json`, 모두 한국어, 문장은 짧게):
```json
{ "quarter": "2027-Q1", "asOf": "2027-03-31", "generatedAt": "…+09:00",
  "summary": "분기 전체 요약 3~4문장",
  "sectors":   [ { "no": "03", "action": "확대 검토|축소 검토|제외 검토|신설 검토|유의 관찰", "name": "섹터명(신설이면 새 이름)", "reason": "이유 1~2문장", "etf": ["SMH"] } ],
  "companies": [ { "ticker": "XXX", "name": "기업명", "sector": "03", "action": "추가|제외|교체|유의 관찰", "replace": "교체 상대(교체일 때만)", "reason": "이유 1~2문장", "links": [ { "outlet": "…", "url": "https://…" } ] } ],
  "etfs":      [ { "ticker": "XXX", "action": "추가|제외|교체|유의 관찰", "reason": "이유 1문장" } ],
  "risks":     [ "다음 분기 확인할 위험·변수 (최대 4개)" ],
  "nochange":  false }
```
- `quarterly/index.json`: `{"latest":"2027-Q1","list":["2027-Q1","2026-Q4"]}` (최신이 앞). 앱은 이 파일과 `ID.json`, `ID-data.json` 을 읽는다.
- 마지막 응답은 휴대폰 알림용 한국어 3줄: "📊 YYYY년 N분기 리밸런싱 리뷰 준비 완료" / 변경 제안 수(섹터·기업·ETF) / 앱 주소 https://workingtorch-scheduler.netlify.app/#news 에서 '분기 리뷰' 버튼.
- AP News·POLITICO·연합뉴스 차단(allowed_domains 금지, 우회 금지). 링크는 확인한 실제 원문만, 한국어 자기 말.
