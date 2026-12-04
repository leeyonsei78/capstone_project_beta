# CLAUDE.md

이 파일은 Claude Code가 이 저장소에서 작업할 때 참고하는 프로젝트 개요입니다.
하위 `insurance_agent/CLAUDE.md`는 AI 어시스턴트 자체의 상세 아키텍처를 다루고,
이 파일은 **두 프로젝트의 통합 지점**을 다룹니다.

## 프로젝트 개요

`C:\test_agent\insurance_agent`(보험상담 AI 어시스턴트)와
`C:\test_blockchain-dental`(블록체인 덴탈보험 dApp) 두 개의 별도 프로젝트를 결합한
캡스톤 프로젝트. 목표: AI 챗봇에서 "블록체인 덴탈보험"을 추천받고 가입 버튼을
누르면, 별도 폴더의 Hardhat/Node 블록체인 dApp이 자동으로 기동되어 실제 가입까지
이어지도록 연동하는 것.

- GitHub: https://github.com/leeyonsei78/capstone_project_alpha (public repo, owner: `leeyonsei78`) —
  2026-09-20 확인: `git remote -v`가 실제로 가리키는 주소이며 이전 표기(`capstone_project`,
  `_alpha` 없음)가 틀려 있었음(오타/구버전 표기로 추정 — 실제로 저장소 이름이 바뀐 적은
  없어 보이나 확실치 않으니, 혼동되면 `git remote -v`로 다시 확인할 것).
- 새 PC 설치: [SETUP.md](./SETUP.md), 실행/아키텍처 요약: [README.md](./README.md)

## 구조

```
insurance_agent/        Flask 챗봇 (:5000) — 원본 test_agent/insurance_agent 복사본
blockchain-dental/       Hardhat + dApp (:8545 노드, :3000 프론트엔드) — 원본 test_blockchain-dental 복사본
start.bat                루트 실행 진입점 (insurance_agent\run.bat 호출)
SETUP.md                 새 PC 1회성 설치 가이드 (프로그램, MetaMask 네트워크/계정)
```

## 통합 메커니즘 (직접 추가한 부분)

- `insurance_agent/blockchain_bridge.py` — `blockchain-dental/run.bat`과 동일한 순서로
  Hardhat 노드 → 컨트랙트 배포 → 만기환급/오라클/자동납부 서비스 → 프론트엔드 서버를
  기동하고, 마지막에 Chrome(관리자)/Edge(고객) 두 창을 자동으로 엽니다.
  포트(8545, 3000)로 idempotent 체크를 하므로 이미 떠 있으면 재사용합니다.
  백그라운드 서비스 7종은 psutil로 **실제 살아있는 node 프로세스**를 확인해 죽은 것만
  다시 띄웁니다. 노드를 새로 띄운 경우에는 옛 컨트랙트 주소를 바라보는 이전 세션 서비스를
  종료하고 7개 전부 재기동합니다. (예전 `.services_started` 마커 파일 방식은 재부팅 후에도
  마커가 남아 서비스를 영영 skip하는 버그가 있어 제거됨.)
- `web_app.py`의 `/api/blockchain/dental/enroll`, `/api/blockchain/dental/status` —
  위 브릿지를 백그라운드 스레드로 실행하고 상태를 폴링하게 해주는 라우트.
- `web_app.py`의 `addLinksToTables()` (JS) — 상품 비교표 행 텍스트에 "블록체인"이
  포함되면 일반 보험사 링크 대신 **⛓️ 블록체인 가입 시작 →** 버튼을 렌더링.
- `dental_005`(라이나생명 블록체인치아보험)는 `data/dental_products.py`의 로컬
  정적 상품이며, `web_app.py`의 mock `dental` 분기와 `agents/orchestrator.py`의
  시스템 프롬프트(상담 원칙 7번) 양쪽에서 "블록체인"을 명시하지 않은 일반 덴탈보험
  질문에도 항상 포함되도록 강제하고 있음.
- **챗봇 → 블록체인 실시간 조회** (`get_blockchain_dental_status` 도구): 위 두 항목이
  "챗봇이 블록체인 앱을 실행시켜주는 것"까지였다면, 이건 챗봇이 실제 온체인 데이터를
  읽어 자연어로 답하는 것. `insurance_agent/tools/blockchain_tool.py`가
  `blockchain-dental/scripts/query-policy.js`(신규, 읽기 전용)를 subprocess로 호출해
  JSON을 받아온다 — Python에 web3 등 새 의존성을 추가하지 않고 이미 있는 ethers.js
  스택을 그대로 재사용하기 위함. 지갑 주소는 챗봇 화면의 "⛓️ 블록체인 덴탈보험 조회"
  패널(`/api/blockchain/wallet`)에 한 번 등록하면 그 브라우저 탭(session_id) 동안
  `InsuranceChatbot.wallet_address`에 저장되어 매번 물어보지 않음. 이 패널은 상품
  비교표에 블록체인 상품이 뜨면 살짝 펼쳐지고, "⛓️ 블록체인 가입 시작" 버튼을
  누르면 강조 표시된다(`revealBlockchainQueryPanel()`).
- **Slack 양방향 연동**: `blockchain-dental/scripts/slack-notifier.js` 등 기존 Slack
  연동은 전부 "블록체인 → Slack" 단방향 이벤트 알림이었다. `insurance_agent/web_app.py`의
  `/api/slack/commands`는 그 반대 방향 — Slack 슬래시 커맨드(예: `/덴탈조회 0x지갑주소`)로
  관리자가 Slack에서 바로 실시간 온체인 현황을 조회할 수 있게 한다. Slack 요청 서명을
  `SLACK_SIGNING_SECRET`(HMAC-SHA256)으로 검증하고, 조회 자체는 기존
  `tools/blockchain_tool.py`(`get_blockchain_dental_status`)를 그대로 재사용해 새 로직을
  중복 구현하지 않는다. 슬래시 커맨드의 3초 응답 제한을 피하기 위해 조회는 백그라운드
  스레드에서 수행하고 결과는 Slack이 매 요청마다 발급하는 `response_url`로 비동기 전송한다.
  로컬에서만 돌릴 경우 Slack이 `localhost`로 접근할 수 없으므로 ngrok 등 외부 터널링이
  필요함 (`insurance_agent/.env.example` 참고). `blockchain-dental/scripts/test-slack.js`
  (`npm run test-slack`)는 `SLACK_WEBHOOK_URL`(단방향 알림 쪽) 연결 자체를 한 번에
  검증하는 별도 스크립트 — 슬래시 커맨드(`SLACK_SIGNING_SECRET`)와는 다른 설정값이니
  둘을 혼동하지 말 것.
- **증권/청구 알림 이메일 발송** (2026-09-18 신규): 청약 화면의 "이메일" 입력칸(선택)에
  이메일을 등록해두면, 증권 발급(PolicyCreated)·청구 승인/거절/지급 이벤트가 감지될
  때마다 실제로 이메일이 발송된다. 원래 `frontend/app.js`에 "지갑주소별 이메일을
  로컬스토리지에 기억해뒀다가 이벤트 시점에 웹훅으로 알림을 보낸다"는 뼈대
  (`EMAIL_NOTIFY_WEBHOOK_URL`, 예전 이름 `N8N_NOTIFY_WEBHOOK_URL`)는 있었지만 URL이
  빈 문자열이라 실제로는 아무 일도 안 하는 미완성 상태였음(외부 n8n 워크플로우를 직접
  구성해야 하는 전제였음). 이번에 그 자리를 채움: `docker-compose.yml`로 로컬
  Mailpit(SMTP 캐처, 실 이메일 계정 불필요 — 발송된 메일은 `http://localhost:8025`에서
  바로 확인)을 띄우고, 새 `scripts/email-service.js`(HTTP 웹훅 수신 →
  `scripts/lib/mailer.js`(nodemailer)로 실제 SMTP 발송)가 그 웹훅을 직접 받게 함 —
  별도 n8n 서버/워크플로우 구성이 필요 없음. 증권 발급 메일에는 `certificate-service.js`가
  만드는 PDF 증권 서류를 첨부하는데, 그 서비스가 PDF를 쓰는 데 몇 초(AI 요약 생성 포함)
  걸릴 수 있어 `email-service.js`가 웹훅을 받으면 즉시 202로 응답하고 백그라운드에서
  파일이 생길 때까지 최대 `EMAIL_CERT_WAIT_SEC`(기본 20)초 재시도 대기 후 발송 — 시간
  안에 못 만들면 첨부 없이 다운로드 링크만 넣어 발송한다(항상 발송은 성공시키는 게
  목표). 청구 승인/거절/지급 메일은 첨부 없이 상태 안내만 보낸다. `run.bat`/
  `blockchain_bridge.py` 양쪽 다 첫 단계에서 `docker compose up -d mailpit`을 실행하도록
  추가했고(Docker 없어도 나머지 흐름은 계속 진행, 이메일만 안 나감), `SERVICE_PROCESSES`
  에도 `email-service.js`를 등록해 psutil 기반 idempotent 재기동 대상에 포함시킴.
  ⚠️ 처음 배포했을 때 CORS 헤더가 빠져 있어서, curl/Node 스크립트로 직접 호출한
  테스트는 다 통과했는데도 실제 브라우저(`frontend/app.js`의 `fetch`)에서는
  "Failed to fetch"로 조용히 실패해 메일이 전혀 안 갔던 적이 있음(2026-09-18,
  사용자가 브라우저로 직접 청약해보고 신고 → `Access-Control-Allow-*` 헤더 +
  OPTIONS 프리플라이트 처리 추가로 해결). **프론트엔드가 fetch로 호출하는 로컬
  서비스를 새로 만들 땐 curl/Node 테스트만으로는 안 되고 반드시 실제 브라우저
  탭에서 확인할 것** — CORS는 브라우저 밖에서는 재현되지 않는다.

- **5개 신규 사업 기능 추가** (2026-09-20): "챗봇과 블록체인에서 사업을 하도록 추가할 부분"
  검토 요청에서 시작해, 기존 인프라(오라클/준비금 계좌/언더라이팅 서브에이전트)를 재사용하는
  5개 신규 상품·서비스를 컨트랙트→백엔드→챗봇→프론트엔드까지 전부 구현·실제 검증(단위테스트
  167개 통과 + 실제 브라우저 클릭 테스트 + curl 종단검증)함.
  - **A. 파라메트릭(자동집행) 보험** — 신규 `blockchain-dental/contracts/ParametricInsurance.sol`.
    관측값이 임계치를 넘으면 청구 절차 없이 즉시 자동지급. `scripts/parametric-oracle-service.js`가
    관측값을 채움 — ⚠️ **실제 항공/기상 API 연동이 아니라 `coverageId` 기반 결정론적 pseudo-random
    시뮬레이션**이다(파일 상단 주석에 명시). 챗봇 상품 `parametric_001`/`002`
    (`insurance_agent/data/parametric_products.py`), 조회 도구 `get_blockchain_parametric_status`.
  - **B. 씬파일러 신용보완 유연납입** — `DentalInsurance.sol`에 `flexiblePayment` 플래그 +
    `autoCoverArrearsWithLoan()`(연체 시 해지환급금 한도 내에서 약관대출 자동 대환) 추가.
    `getMaxLoanAmount()`가 `totalPaid>0`을 요구해 **최초 납입 전에는 적용 안 됨**(2회차부터).
    `premium-scheduler.js`가 수납 실패 시 Slack 알림 전에 먼저 이 함수를 시도. 청약/증권생성
    폼에 체크박스 추가, 언더라이팅 서브에이전트 18번째 도구 `assess_flexible_payment_eligibility`
    (`insurance_agent/tools/health_credit_tool.py`) 추가로 17→18종.
  - **C. 웰니스 연동 동적 보험료** — `DentalInsurance.sol`에 `applyWellnessAdjustment()`(oracle
    전용, `baselinePremiumAmount` 기준 ±20% 상한). 챗봇 도구 `submit_wellness_checkin`
    (`insurance_agent/tools/wellness_tool.py`)이 `health_risk_tool.py`의 위험점수를 재사용해
    이전 체크인 대비 개선폭만큼 할인 후 `scripts/wellness-oracle.js`(1회성 CLI)로 온체인 반영.
    체크인 이력은 `data/wellness_checkins.json`(신규 .gitignore 대상, 커밋 안 함).
  - **D. 재보험풀(외부 유동성 공급)** — 신규 `contracts/ReinsurancePool.sol`. 지분가치가
    관리자가 정한 고정 APR이 아니라 `DentalInsurance`의 실제 보험료 수취(`payPremium`/
    `collectPremium`)에서 `cedingBps`(기본 5%, 최대 30%) 비율만큼 자동 이체되는 걸로 오른다 —
    `AltInvestmentFund`(고정 APR 가짜 투자)와 근본적으로 다른, 진짜 리스크 공유 구조. 청구
    재원이 부족하면 관리자가 `drawForClaim()`으로 인출해 수동으로 `depositFunds()`에 재입금
    (컨트랙트 간 자동 신뢰 연결 없이 2단계 수동 브릿지).
  - **E. B2B 파트너 API** — `insurance_agent/tools/partner_api.py` + `web_app.py`의
    `/admin/login`·`/admin/partners`(Flask `session` 쿠키 인증, `.env`의 `ADMIN_PASSWORD`/
    `FLASK_SECRET_KEY`) + `/api/partner/v1/dental/status`(`X-Api-Key` 헤더, 분당
    `PARTNER_RATE_LIMIT_PER_MIN`(기본 60) 레이트리밋, `get_blockchain_dental_status` 재사용).
    키·사용량은 `data/partner_api_keys.json`(신규 .gitignore 대상).
  - 부수 수정: 청구 오라클 자동승인(`oracleModeEnabled`) **기본값을 OFF→ON으로 전환**
    (`DentalInsurance.sol:127`) — 보장한도 20% 이하 소액청구는 자동지급, 초과는 오라클 모드와
    무관하게 항상 관리자 수동심사인 기존 로직은 그대로 두고 기본값만 바꿈. `blockchain_bridge.py`의
    `start_enrollment_async()`가 `target` 인자를 받지도, `ensure_blockchain_stack`에 넘기지도
    않던 버그도 같이 고침(altinvest 딥링크가 이미 깨져 있었을 가능성 — `#parametric`/
    `#reinsurance` 신규 딥링크 추가하면서 발견).

## 알아두면 좋은 것들

- **`DentalInsurance.sol`이 EIP-170 배포 크기 한도(24576바이트)를 넘김** (2026-09-20,
  위 B/C/D 필드·함수 추가로 24892바이트): 메인넷 배포 스크립트 자체가 없는(로컬 전용)
  프로젝트라 `hardhat.config.js`의 `networks.hardhat`에 `allowUnlimitedContractSize: true`를
  추가해 해결. 실제 메인넷 배포를 붙이게 되면 그때는 컨트랙트 분리가 필요함.
- **ethers v6 `Contract` 반환값(Result 객체)을 `{...result}`로 스프레드하면 이름 붙은
  필드가 사라짐** (2026-09-20, 브라우저에서 "가입자: -, 상품: #undefined"로 실제 발견):
  `Object.keys(result)`는 숫자 인덱스만 보이고(`["0","1",...]`) `result.holder`처럼 직접
  접근해야만 값이 나옴 — named 필드가 own-enumerable 프로퍼티가 아니라서 spread(`{...}`)가
  못 집어옴. 기존 `refreshAltInvest()` 등은 애초에 `rows.push({ fundId, principal: pos.principal, ... })`
  처럼 필드를 하나하나 명시적으로 골라 담는 패턴이었는데, 이게 정확히 이 문제를 피하는
  방식이었음(스타일이 아니라 필수). `frontend/app.js`에 새 컨트랙트 조회 결과를 캐시/렌더링용
  객체로 옮길 때는 항상 이 명시적 필드 선택 패턴을 쓸 것 — `{...contractResult}`는 쓰지 말 것.
- **Windows 콘솔(cp949) 기본 인코딩에서 Python `print()`에 이모지를 쓰면 서버 시작 자체가
  죽음** (2026-09-20, `web_app.py`에 새로 추가한 `print("⚠️ ...")`가
  `UnicodeEncodeError: 'cp949' codec can't encode character '⚠'`로 즉시 크래시하는 걸
  발견): 이 파일의 기존 `print()`들은 전부 이모지 없이 순수 텍스트(한글은 cp949로 인코딩
  가능하므로 문제없음)만 쓰고 있었음 — 우연이 아니라 이 문제를 피하기 위한 기존 관례였던
  것으로 보임. 새 `print()`를 추가할 때 이모지·화살표 등 cp949 밖 유니코드 문자를 넣지
  말 것(HTML/JSON 문자열 안에서 쓰는 건 무관 — Flask가 UTF-8로 인코딩해 내보내므로 콘솔
  코드페이지와 무관함. 문제는 오직 파이썬 프로세스 자신의 stdout `print()`뿐).
- **전략맵/과제 에세이 문서에 "AI Agent / AI 어드바이저(Human-in-the-Loop) / 자동화" 3분류
  추가 + "GPT-4o" 표기를 전부 "LLM"으로 교체** (2026-09-20, 사용자 요청):
  `인슈어체인_전략맵.html`에 새 Slide 5(3열 카드: 자율실행 Agent / 참고용 어드바이저 /
  AI 미관여 규칙기반 자동화)를 추가하고 기존 GPT-4o 언급 2곳을 LLM으로 교체.
  `GSI7723_short_essay_...docx`(아래 항목 참고)의 GPT-4o 언급 4곳도 LLM으로 교체하고, 5단계
  "조직·프로세스" 불릿의 기존 Agent/어드바이저 이원 구조를 Agent/어드바이저/자동화 삼원
  구조로 확장(짧게 한 문장만 추가, 2페이지 제한 고려).
- **`GSI7723_short_essay_...docx`는 자유 서술형이 아니라 2페이지 제한이 있는 대학원 과제
  제출 양식** (2026-09-20 발견, 2026-10-17 제출 마감): 1~5단계 표가 교수님이 준 고정
  템플릿이라, 새 내용을 반영할 땐 새 섹션을 통째로 추가하지 말고 기존 셀 안에 기존 불릿과
  같은 길이·톤의 짧은 불릿 1개만 추가할 것(사용자가 이미 이 방식을 명시적으로 선택함).
  이 머신엔 LibreOffice/pandoc이 없어 편집 후 실제 페이지 수를 렌더링해서 확인할 방법이
  없음 — 편집할 때마다 사용자에게 Word로 직접 페이지 수를 확인해달라고 안내할 것.
- **`insurance_agent/data/wellness_checkins.json`, `data/partner_api_keys.json`은 런타임
  생성 파일로 `.gitignore`에 추가함** (2026-09-20) — 기존 `insmarket_excel_cache.json` 등과
  동일한 "로컬 전용 캐시/상태" 카테고리. 커밋하지 말 것.

- **`insurance_agent/run.bat`은 반드시 ANSI(CP949) 인코딩으로 저장** — UTF-8로 저장하면
  한글이 깨짐 (원본 프로젝트의 기존 제약, `insurance_agent/CLAUDE.md`에도 명시됨).
  루트 `start.bat`/`SETUP.md`는 한글 대신 순수 ASCII 위주로 작성해 이 문제를 회피함.
- **블록체인 계정**: Hardhat 기본 테스트 계정 사용. Account #0(관리자, Chrome) /
  Account #1(고객 "김덴탈", Edge). 개인키는 [SETUP.md](./SETUP.md) 4장 참고 —
  Hardhat이 항상 동일하게 생성하는 공개적으로 알려진 테스트 키라 저장소에 남겨도 안전.
- **gh CLI 다중 계정 주의**: 이 머신에는 GitHub 계정이 2개 로그인되어 있음
  (`leeyonsei78` = 이 저장소 소유자, `Sdapaul` = 다른 프로젝트용 기본 계정).
  `git push` 전에 반드시 `gh auth status`로 활성 계정이 `leeyonsei78`인지 확인할 것
  (기본값은 `Sdapaul`로 되어 있어서 그대로 두면 push 권한 문제가 생기거나 커밋 작성자가
  잘못 표기될 수 있음). 필요 시 `gh auth switch --hostname github.com --user leeyonsei78`.
  단, Claude Code(bash 도구, Git Bash 환경)에서는 `gh`가 PATH에 없어 이 확인 자체가
  안 될 수 있음 — 그런 경우 아래 `git push` 항목 참고.
- **Claude Code에서 `git push`는 bash 도구가 아니라 PowerShell 도구로 실행할 것**:
  Git Bash(`bash` 도구)에서 `git push`를 실행하면 Git Credential Manager가 tty를
  못 찾아 `fatal: User cancelled dialog` / `could not read Username`로 실패함.
  `PowerShell` 도구로 같은 명령을 실행하면 Windows Credential Manager에 저장된
  자격증명(`cmdkey /list`의 `git:https://github.com`, 계정 `leeyonsei78`)을 그대로
  사용해 정상 push됨 (stderr로 나오는 `To https://github.com/... main -> main` 같은
  정상 출력을 PowerShell이 에러처럼 표시할 수 있으니 무시하고 실제 결과로 판단할 것).
- **.gitignore로 제외된 것들** (재생성 필요): `insurance_agent/.env`(API 키),
  `insurance_agent/chroma_db/`, `*.xls`/`*.xlsx`, `blockchain-dental/node_modules/`,
  `artifacts/`, `cache/`, `frontend/config.json`.
- **2026-09-13 히스토리 재작성됨**: 원본 `insurance_agent` 폴더에서 그대로 복사되어 온
  개인정보 포함 파일 5개(실명+학번 조합 `.html`/`.zip`, 실제 건강검진 `.pdf`,
  `.ipynb`, 경진대회 신청서 `.hwp`)가 최초 커밋에 실려 공개 저장소에 올라간 것을
  발견 → `git filter-repo`로 전체 히스토리에서 제거 후 `git push --force`. 이 시점
  이전에 이 저장소를 clone한 적이 있다면 커밋 SHA가 전부 바뀌었으므로 pull이 아니라
  재-clone이 필요함. (강제 push 직후에도 GitHub가 예전 dangling 커밋을 즉시 GC하지
  않아 정확한 옛 SHA로는 잠시 더 접근 가능할 수 있음 — 사용자 확인 후 현재 상태 유지
  중.)
- **UI 문구는 "대회/경진대회" 표현 배제**: 챗봇 UI(탭 라벨, 데모 시나리오 프롬프트 등)에서
  "대회"라는 단어는 의도적으로 뺐음 (예: "🏆 대회 데모" → "🎬 가상 시나리오",
  `web_app.py`의 `DEMO_QUERIES` 16개 + `agents/orchestrator.py`의 대응 tool
  description/주석 27개에서 "대회 시나리오" → "시나리오"). 새 UI 카피를 추가할 때도
  이 톤을 유지할 것. 단, `경진대회_제안서_초안.md`·`CARELINK_README.md` 등 실제 과거
  경진대회 제출 이력을 기록한 문서는 의도적으로 그대로 둠 — 라이브 UI가 아니라
  아카이브 기록이라 고치면 역사 왜곡이 되므로, 이 문서들까지 손대려면 먼저 확인할 것.
- **이 머신의 `npm`이 구버전(6.12.0)이라 node(v22)와 버전이 안 맞음**: 이 상태에서
  `blockchain-dental`에서 `npm install`을 돌리면 `package.json`엔 실제 의존성 변경이
  없어도 `package-lock.json`이 `lockfileVersion: 3 → 1`로 통째로 재작성되며 수백 줄
  diff가 생김 (2026-09-18에 한 번 발생 → `git checkout`으로 원복함). `npm install`이
  꼭 필요한 게 아니라면 실행하지 말고, 실행했다면 커밋 전에 `package-lock.json` diff를
  반드시 확인할 것.
- **Python→Node subprocess로 한글 출력을 읽을 땐 `encoding="utf-8"` 필수**:
  `insurance_agent/tools/blockchain_tool.py`의 `get_blockchain_dental_status`가
  `subprocess.run(..., text=True)`(인코딩 미지정)로 `query-policy.js`를 호출했다가,
  Windows 기본 인코딩(cp949)으로 Node의 UTF-8 출력(한글 이름·₩ 기호)을 디코딩하려다
  `UnicodeDecodeError`로 매번 조회가 실패한 버그가 있었음 (2026-09-18 수정,
  `encoding="utf-8", errors="replace"` 명시). 앞으로 Python에서 Node 스크립트를
  subprocess로 호출해 한글이 섞인 출력을 읽는 코드를 추가할 때 동일 패턴을 조심할 것.
- **블록체인 조회 응답에는 무관한 보험 뉴스 섹션을 붙이지 않음**: `agents/orchestrator.py`의
  `chat()`/`stream_chat()`은 GPT 응답이 끝나면 사용자 메시지에 "보험" 등의 키워드가 있을 때
  항상 뉴스 섹션(`_build_news_section`)을 붙이는데, `get_blockchain_dental_status`(온체인
  조회 도구)로 답한 응답에도 무조건 붙어 납입 확인 같은 답변 아래 무관한 보험 뉴스가 뜨는
  문제가 있었음 (2026-09-18 수정). 이번 턴에 그 도구가 호출됐는지 `used_blockchain_tool`
  플래그로 추적해, 호출됐으면 뉴스 섹션을 생략함. 새로운 도구를 추가할 때 뉴스 섹션이
  붙으면 안 되는 응답이 있다면 같은 패턴을 따를 것.
- **보험료납입/청구/자동납부/약관대출/만기환급 5개 탭의 증권 선택 드롭다운은 currencyMode로
  필터링됨** (2026-09-18 변경, 사용자 결정): `blockchain-dental/frontend/app.js`의
  `populateCompositeSelect()`는 원래 이 5개 탭 모두에서 USDC·KRW 증권을 한 드롭다운에 섞어
  보여주고, 다른 통화 증권을 선택하면 입력 금액을 자동 환산해 전송하는 기능까지 있었음(목록
  테이블인 보험증권 관리/청구 내역만 currencyMode로 필터링됨). 화면 통화와 다른 통화 증권이
  섞여 보이는 게 혼란스럽다는 피드백에 따라, 목록 테이블과 동일하게 currencyMode로
  필터링하도록 바꿈 — 교차 통화 자동 환산 입력 기능은 의도적으로 제거됨. 이 5개 탭을 다시
  손볼 때 "두 통화를 섞어서 보여주는" 예전 방식으로 되돌리기 전에 먼저 사용자에게 확인할 것.
- **`deploy.js` 샘플 청약 4건은 이제 USDC·KRW 양쪽에 동일하게 신청됨** (2026-09-18 수정):
  원래 샘플 보험증권 2건(김덴탈/이치과)은 두 통화에 똑같이 만들면서, 샘플 청약 4건(담보
  2개 선택→자동승인 1 / 담보 4개→관리자심사대기 1 / 연령초과·전체담보→자동거절 2)은 USDC
  `DentalInsurance` 계약에만 신청하고 KRW 계약에는 신청하지 않았음 — 그래서 화면 통화를
  USDC↔KRW로 전환하면 대시보드의 청약/보험증권 건수가 서로 달라 보였음(계산 로직 버그가
  아니라 시드 데이터 누락이었음). `KRW_PER_USD = 1400`(= `config.json`의 `krwPerUsd`)로
  금액만 환산해 KRW 계약에도 동일한 4건을 신청하도록 추가함 — KRW 심사 룰
  (`setUnderwritingRules`)이 이미 이 환산 금액 기준으로 맞춰져 있어 승인/대기/거절 결과까지
  자동으로 동일하게 나옴. 새로 `npx hardhat run scripts/deploy.js`로 배포하면 자동 반영되지만,
  이미 떠 있는 노드의 기존 데이터는 별도로 한 번 맞춰줘야 함(스크립트는 커밋하지 않고
  1회성으로 실행 후 삭제).
- **위 드롭다운 필터링은 같은 5개 탭 안의 다른 테이블까지는 적용 안 돼 있었음 → 이번에
  추가 수정** (2026-09-18): `refreshAutopaySchedule`(자동납부 탭 납입 일정표),
  `refreshLoanPolicies`(약관대출 탭 내 보험증권 납입 현황), `refreshMaturity`(만기환급 탭
  만기환급 일정표), `refreshPremiumHistory`(보험료 납입 탭 납입 이력, 원래 "USDC+KRW 통합"
  으로 의도적으로 작성돼 있었음)는 여전히 `for (const ccy of ['USDC','KRW'])`로 두 통화를
  한 테이블에 섞어 보여주고 있었음. 화면 통화를 KRW로 두고 있어도 이 4개 테이블에는 USDC
  증권까지 같이 나왔고(사용자가 스크린샷으로 신고), 특히 만기환급 탭에서는 USDC #1과
  KRW #1이 나란히 보여 "둘이 같은 증권"처럼 보이는데 실제로는 완전히 독립된 온체인
  증권이라 한쪽 만기를 바꿔도 다른 쪽엔 반영이 안 되는 게 버그처럼 보이는 부작용도
  있었음. 네 함수 모두 루프를 `[currencyMode]`로(또는 `fetchAllPoliciesBothCcy()` 결과를
  `ccy === currencyMode`로) 필터링하도록 수정. 그리고 `refreshAutopaySchedule()`이
  `refreshAll()`에 빠져 있어서, 자동납부 탭을 보고 있는 상태에서 통화를 전환하면 이전
  통화의 낡은 행이 탭을 벗어났다 돌아오기 전까지 남아있는 문제가 있었음 — `refreshAll()`
  호출 목록에 추가함. 이 시점엔 관리자 대시보드 합산 통계·계약심사(청약) 탭·준비금 계좌
  탭은 의도적으로 그대로 두 통화를 합쳐서 보여주도록 남겨뒀었으나, 바로 아래 항목에서
  이마저 마저 정리함. 이 5개 탭에 새 테이블을 추가할 때는 currencyMode 필터링과
  `refreshAll()` 등록을 둘 다 잊지 말 것.
- **USDC↔KRW는 상태를 공유하지 않기로 확정 — 동기화 기능은 만들지 않음** (2026-09-18,
  사용자 결정): 위 항목에서 "USDC #1 만기를 바꿨는데 KRW #1엔 안 반영됨"을 보고 사용자가
  처음엔 "USDC·KRW는 금액만 다르고 나머지(계약 내용·납입·만기)는 항상 같아야 하니, 한쪽을
  바꾸면 다른 쪽도 자동으로 같이 바꿔달라"고 요청함. 이걸 전체 상태변경 액션(납입/만기/
  대출/자동납부/청구/심사)마다 두 계약에 각각 트랜잭션을 쏘는 구현(클릭 1번에 MetaMask
  서명 2번 필요, ID 매핑 취약, 이미 어긋난 과거 데이터는 못 맞춤)으로 확인 질문했더니,
  사용자가 정반대로 결론 내림: "USDC와 KRW는 완전 별개로 가야함. 동기화는 없던 것으로
  해야 함" / "동기화 하지 말고, 각 통화별로 별개로 하고, 모두 동기화 하지 말자". 즉 두
  계약은 (deploy.js의 최초 시드 데이터 동기화 1회성 제외) 런타임에는 계속 완전히 독립.
  이 주제가 다시 나오면 동기화 기능을 새로 제안하지 말 것 — 이미 물어봤고 명시적으로
  거절당함.
- **챗봇의 블록체인 조회는 USDC 계약만 봄 + KST 타임존 버그 수정** (2026-09-18): 위
  동기화 논의 중 사용자가 "챗봇은 USDC만 나오도록 해주고, 챗봇 결과와 블록체인 내용이
  틀린 것만 수정해달라"고 요청. (1) `blockchain-dental/scripts/query-policy.js`의
  `currencies` 배열을 USDC 하나로 줄여, `get_blockchain_dental_status`가 더 이상 KRW
  증권을 함께 보여주지 않음(우연히 같은 번호를 쓰는 독립된 증권이 섞여 보이는 문제
  방지). (2) `query-policy.js`의 `tsToDate()`가 `toISOString()`(타임존 표시 없는 UTC)을
  쓰고 있어서, 프론트엔드(`app.js`의 `tsToDate()`, `toLocaleString("ko-KR")` → 이 머신의
  실제 타임존인 KST로 렌더링)와 챗봇 답변의 만기 시각이 서로 다르게 보이는 버그가 있었음
  (사용자가 두 번의 챗봇 응답이 서로 다른 시각을 말한다며 스크린샷으로 신고). GPT가 라벨
  없는 UTC 문자열을 받아 재해석하면서 매번 다른 시각으로 답하던 것으로 보임.
  `toLocaleString("ko-KR", { timeZone: "Asia/Seoul" })` + `" (KST)"` 라벨을 명시해 프론트
  엔드와 정확히 같은 문자열을 GPT에 넘기도록 고침 — 실제 챗봇에 재질문해 프론트엔드 표시
  시각과 정확히 일치함을 확인함(오후 8:15:05 KST). 블록체인 타임스탬프를 사람/LLM에게
  보여줄 새 코드를 추가할 때는 항상 이 패턴(명시적 timeZone + 라벨)을 쓸 것,
  `toISOString()`을 그대로 노출하지 말 것.
- **관리자 대시보드(블록체인 상태 탭) 합산 통계·청약 심사 탭·준비금 계좌 탭도
  currencyMode로 필터링됨** (2026-09-18 추가 결정): 위 두 항목의 연장선 — 사용자가 이
  세 곳도 "각 통화별로 각각 맞추어서 보여달라"고 요청. `refreshBlockchainState`의
  `stateContractBal`/`statePremiums`/`statePaid`/`stateProfit`, `refreshStatCharts`의
  `chartAppStatus`/`chartClaimStatus`/`chartFundsFlow`, `refreshApplications`(청약 목록),
  `refreshReserve`의 관리자 전체 고객 현황·송금/인출 내역을 모두 두 통화 합산+환산에서
  currencyMode 하나만 조회하도록 변경. `index.html`의 차트 부제도 "USDC+KRW 전체"라고
  써 있던 낡은 문구를 "현재 화면 통화(USDC/KRW)"로 고침. 유일하게 그대로 둔 것은
  `chartCcySplit`("💱 통화별 보험료 수납 비중" 도넛 차트) — 이건 애초에 두 통화를
  나란히 비교하는 게 존재 목적이라 자기 라벨("현재 화면 통화 기준으로 환산해 비교")로
  이미 명확히 밝히고 있어, 다른 곳들의 "실수로 섞여 보이는" 문제와는 다르다고 판단해
  남겨둠 — 이것까지 없애고 싶다면 먼저 확인할 것.
- **블록체인 후속 질문에도 뉴스가 계속 붙던 버그, 진짜 원인은 달랐음** (2026-09-18):
  위 "블록체인 조회 응답에는 뉴스 안 붙임" 수정(`used_blockchain_tool` 플래그) 이후에도
  사용자가 스크린샷으로 재신고함. 실제 원인은 GPT가 뉴스를 베껴 쓰는 게 아니라, 같은
  대화에서 "만기 언제야?" 다음에 "이번 달 보험료 냈어?"처럼 **후속 질문에 이전 턴의
  도구 결과를 재사용해 답하면서 이번 턴엔 도구를 아예 호출하지 않는** 경우가 있었던
  것 — "이번 턴 도구 호출 없음"을 "블록체인 답변 아님"으로 오판해 뉴스가 붙었음.
  `orchestrator.py`에 `_last_tool_call_names()` 헬퍼를 추가해, 이번 턴에 도구 호출이
  전혀 없었다면 히스토리에서 직전에 실제로 호출됐던 도구가 `get_blockchain_dental_status`
  였는지로 판단하도록 폴백을 추가함(`chat()`/`stream_chat()` 둘 다). 새 도구를 추가할 때
  "이전 턴 결과를 재사용해 이번 턴엔 호출 안 함" 패턴이 나올 수 있다면 같은 폴백을
  고려할 것 — 단순히 "이번 턴에 호출했는가"만 보면 이런 케이스를 놓친다.
- **"내일 만기"라고 틀리게 답하던 버그**: `query-policy.js`의 `daysUntilMaturity`가
  `Math.ceil(남은초/86400)`이라, 만기가 단 몇 분 뒤(=오늘)여도 결과가 1이 되어 GPT가
  "내일"로 오해했음(2026-09-18 발견, 사용자가 "내일 만기 아닌데 내일 만기로 나옴"이라고
  신고). 프론트엔드 카운트다운(`app.js`)과 동일한 방식(`Math.floor` 기반)으로
  `timeUntilMaturity` 문자열(예: `"오늘, 28분 후"`, `"3일 4시간 후"`)을 미리 계산해
  넘기도록 고치고, GPT가 직접 날짜를 암산하지 말고 이 문자열을 그대로 쓰도록
  시스템 프롬프트에도 명시함. 블록체인 타임스탬프 기반으로 "며칠 남았는지" 같은 걸
  새로 계산해 사람/LLM에게 보여줄 땐 항상 이 패턴(문자열로 미리 계산해서 넘기기)을 쓸 것
  — GPT에게 날짜 산수를 맡기면 틀림.
- **관리자 수동 만기환급이 항상 "No premiums paid"로 실패하던 버그**: `deploy.js`의
  데모 증권(김덴탈/이치과, USDC·KRW 각 2건)은 만기가 배포 30~45분 후인데 보험료
  납입주기는 컨트랙트 기본값(30일)로 남아있고 고객 계좌의 approve도 없어서, **만기
  전에 보험료가 단 한 번도 징수될 수 없는 구조**였음(2026-09-18 발견). 컨트랙트에
  이미 있던 테스트용 상수 `PREMIUM_INTERVAL_TEST`(5분)로 `setPremiumInterval`을 걸고
  고객 계좌가 보험사 컨트랙트에 `approve(MaxUint256)`하도록 `deploy.js`에 추가함 —
  `collectPremium` → `processMaturityRefund` 순서로 성공하는 것을 직접 컨트랙트 호출로
  확인함. 데모용으로 만기를 짧게 잡는 증권을 추가할 땐 납입주기도 그보다 짧게 맞춰야
  실제로 납입액이 쌓여 만기환급 테스트가 가능하다는 점을 기억할 것.
- **표에서 한글 텍스트(이름/뱃지)가 중간에 줄바꿈되던 문제**: `styles.css`의 `td`에
  `th`와 달리 `white-space: nowrap`이 빠져 있어서, 컬럼이 많아 좁아지는 표(준비금
  탭 등)에서 "김덴탈"이 "김덴\n탈"처럼 잘려 보였음(2026-09-18 사용자 신고,
  `.table-wrap`에 이미 `overflow-x:auto`가 있어 nowrap이 원래 의도였던 것으로 보임).
  `td`에도 `white-space: nowrap` 추가로 통일.
- **npm 버전 불일치로 `package-lock.json`이 통째로 재작성될 때 diff를 작게 유지하는 법**:
  위 항목("npm이 구버전이라...")의 실전 대응 — `npm install -g npm@10`으로 npm 자체를
  올리는 걸 먼저 시도해볼 것(이번엔 다른 프로세스가 파일을 잠갔는지 EPERM으로 실패함,
  재부팅 후 재시도하면 될 수도 있음). 실패하면: 의존성이 **없는**(zero-dependency)
  패키지에 한해, `git checkout`으로 lockfile을 원복한 뒤 `node_modules/<pkg>/package.json`
  에 이미 설치되어 있는 `_resolved`/`_integrity` 값을 그대로 읽어 lockfileVersion 3
  포맷의 `packages["node_modules/<pkg>"]` 엔트리 하나와 루트 `packages[""].dependencies`
  이름 하나만 수동으로 추가하면, npm 10+이 만들었을 것과 동일한 형태의 작은 diff를
  만들 수 있음(`nodemailer` 추가 시 2772줄 → 9줄로 줄임). 의존성이 있는 패키지는 전이
  의존성까지 다 맞춰야 해서 이 수작업이 위험해지므로 권장하지 않음.
- **챗봇이 증권이 여러 개인데 일부만 답하던 버그**: `get_blockchain_dental_status` 결과의
  `policies` 배열에 3개가 들어있는데도 GPT가 "첫 번째, 두 번째"처럼 2개만 요약하고 3번째를
  조용히 빠뜨린 적이 있었음(2026-09-18, 온체인·`query-policy.js` 양쪽 다 3개 다 정상
  반환하는 것을 직접 확인 — 순전히 GPT 요약 단계의 누락이었음). 시스템 프롬프트에 "배열에
  여러 개 있으면 하나도 빠짐없이 전부 포함, 일부만 요약해서 나머지를 빠뜨리지 말 것"을
  명시해 해결. 다른 배열형 도구 결과를 다룰 때도 GPT가 "대표로 몇 개만" 요약해버리는
  경향이 있다는 걸 기억할 것 — 전수 나열이 필요하면 프롬프트에 명시적으로 못박아야 함.
- **USDC↔KRW 통화 전환을 반복하면 이벤트 리스너가 쌓여 알림이 중복 발송되던 버그**:
  `frontend/app.js`의 `switchCurrency()`는 호출될 때마다 `loadContracts()`를 다시 실행해
  `insCtx`를 새 `ethers.Contract` 인스턴스로 교체하는데, `provider`는 세션 내내 재사용되는
  공유 객체라서 이전 `insCtx`에 `attachEventListeners()`로 걸어둔 리스너(PolicyCreated 등)
  가 정리되지 않고 그대로 살아있었음. 같은 통화로 여러 번 돌아올 때마다 리스너가 하나씩
  쌓여, 실제 온체인 이벤트 1건에 이메일/Slack 알림 등이 통화 전환 횟수만큼 중복 발송됨
  (2026-09-18 발견 — 사용자가 같은 증권 발급 이메일을 5통 받음. 처음엔 "탭 여러 개
  열어놔서 그런가" 의심했으나 사용자가 탭 하나만 썼다고 확인해줘서 진짜 원인을 찾음 —
  섣부른 추측을 사실처럼 단정하지 말 것). `loadContracts()`에서 새 인스턴스를 만들기
  전에 `insCtx?.removeAllListeners()`를 호출하도록 수정. `insCtx`/`usdcCtx` 등 공유
  `provider`에 물려있는 컨트랙트 인스턴스를 재생성하는 코드를 또 추가할 때는 항상 이
  패턴(교체 전 이전 인스턴스 리스너 정리)을 쓸 것.
- **대체투자(AltInvestmentFund) 재원이 개인 지갑이 아니라 준비금 계좌(ReserveFund)에서
  나가도록 변경 — 확정 결정** (2026-09-19): 원래 `investAltFund()`는 개인 USDC 지갑
  잔액에서 바로 투자됐는데, 사용자가 "준비금은 원래 보험사가 굴려서 수익 내는 재원인데
  대체투자도 그 준비금에서 나가야 논리적으로 맞다"고 지적함(실제 보험업의 준비금 운용
  논리와 일치) — 동의하여 반영. `ReserveFund.sol`/`AltInvestmentFund.sol` 둘 다 그대로
  두고(새 컨트랙트 연동 없이), 프론트엔드에서 기존 검증된 함수만으로 **①
  `reserveSign.withdrawReserve(amount)`(준비금→지갑) → ② `usdcSign.approve`+
  `altInvestSign.invest(fundId, amount)`(지갑→AltInvestmentFund)** 순서로 서명 2회를
  이어서 실행하도록 `investAltFund()`를 재작성함. 인출/조기해지도 대칭적으로 —
  `withdrawAltFund()`/`earlyWithdrawAltFund()`가 성공하면 새로 만든
  `depositToReserveAfterAltInvest()`가 받은 돈(조기해지는 페널티 제외한 실수령액만)을
  자동으로 다시 `reserveSign.depositReserve()`로 준비금에 넣음. "투자 가능 금액(내
  지갑)" 라벨/변수(`_altInvestWalletBal`)도 "투자 가능 금액(준비금 계좌)"/
  `_altInvestReserveBal`로 이름까지 바꿈 — 소스를 `reserveCtx.previewBalance()`로
  변경. USDC↔KRW를 동기화하지 않기로 확정한 것과 마찬가지로 이것도 이미 사용자가
  명시적으로 확정한 결정이니, 재론의 없이 참고할 것.
- **대체투자 이메일은 원래 조기해지 시에만 발송되던 것 — 투자 완료 시에도 발송하도록
  추가** (2026-09-19): `frontend/app.js`의 `notifyAltInvestUpdate()`는 처음엔
  `EarlyWithdrawn` 이벤트에만 연결돼 있었음(투자 화면 이메일 입력칸 라벨도 "조기해지
  시 알림용"이라고만 되어 있었음). `Invested` 이벤트 리스너에도
  `notifyAltInvestUpdate("altinvest_invested", ...)` 호출을 추가하고,
  `scripts/email-service.js`의 `ALTINVEST_LABELS`/`handleAltInvestUpdate()`에
  `altinvest_invested` 전용 템플릿(투자금액·연수익률·락업해제일 안내)을 추가함.
- **대체투자 예상잔액에 이자가 안 보이는 건 버그 아님 — 일 복리 계산의 정상 동작**:
  `AltInvestmentFund.sol`의 `_accrue()`/`previewPosition()`은
  `daysElapsed = (경과초)/86400`(정수 나눗셈)이라 **꽉 찬 24시간이 지나야** 이자가
  붙는다. 투자 직후(수십 분~1시간 내) 조회하면 예상잔액=원금이 정확한 값.
  `scripts/advance-time.js`(로컬 체인 시간을 강제로 앞당기는 기존 개발 도구)로 3일
  앞당겨 재조회해서 APR대로 이자가 정확히 붙는 것을 확인함. ⚠️ **이 세션에서 로컬
  체인 시간을 실제로 3일 앞당겼음** — Hardhat 노드를 재기동하지 않는 한 이 상태가
  유지되므로, 이후 세션에서 만기환급/자동납부 등 다른 탭의 날짜가 예상보다 빨라
  보이면 이것 때문일 수 있음(노드를 새로 띄우면 초기화됨).
- **"좀비 node 프로세스"로 보였던 건 실은 정상 — 정리 안 함**: 블록체인 스택이 뜬
  상태에서 `node.exe`가 13개 보여서 처음엔 재시작 잔재로 의심했으나, 커맨드라인을
  전부 까보니 Hardhat 노드(npx 래퍼+실제 프로세스 2개)+백그라운드 서비스 9종(각
  1개)+프론트엔드 serve(npx 래퍼+실제 프로세스 2개) = 정확히 13개로, 전부 같은 기동
  시점(45초 이내)에 뜬 정상 프로세스였음. `node.exe` 개수만 보고 "여러 번 재시작된
  것 같다"고 넘겨짚지 말고, 항상 `Get-CimInstance Win32_Process`로 커맨드라인까지
  확인할 것.
- **대체투자 상품(alt_001) 추천이 표 형식이 아니면 "블록체인 가입 시작" 버튼이 아예
  안 뜸**: `web_app.py`의 `addLinksToTables()`가 `<table>` 안의 행에만 버튼을
  붙이는데, `orchestrator.py`의 상담원칙 8번(대체투자 추천)에는 애초에 표 형식을
  쓰라는 지시가 없어서 GPT가 산문/불릿으로 답하면 버튼이 안 나오는 문제가 있었음
  (dental_005 쪽 원칙 7번엔 "비교표"라고 명시돼 있었음). 상담원칙 8번에도 "반드시
  마크다운 비교표 형식"을 명시해 해결.
- **`get_blockchain_altinvest_status` 관련 프롬프트가 실수로
  `get_blockchain_dental_status` 지침 밑에 잘못 끼워져 있던 구조적 버그 수정**:
  대체투자 도구를 추가할 때 dental_status의 `timeUntilMaturity`/`policies` 배열
  관련 하위 지침이 (내용은 그대로인 채) 대체투자 항목 밑으로 밀려 들어가 있었음 —
  GPT가 읽기엔 "대체투자 조회 시 policies 배열을 보라"는 것처럼 잘못 그룹핑된
  상태였음. 덴탈 지침을 원래 자리(덴탈 항목 밑)로 되돌리고, 대체투자에는 `positions`
  배열용으로 별도 지침(전수나열 + 표 형식 + 락업 해제일 빠른 순 정렬,
  `timeUntilUnlock` 문자열 그대로 사용)을 새로 작성함.
- **대체투자에도 챗봇/블록체인 UI 격차 몇 가지 추가 보완** (2026-09-19): (1) 관리자
  "전체 투자자 현황" 테이블에 다른 관리자 테이블과 동일하게 `exportAltInvestTableCsv()`
  + "⬇️ CSV 내보내기" 버튼 추가. (2) "🪙 대체투자" 탭 버튼에 만기환급/자동납부 탭과
  동일한 패턴의 락업 해제(인출 가능) 알림 배지(`altInvestAlertBadge`) 추가 — 고객은
  본인 포지션, 관리자는 전체 투자자 기준. (3) 챗봇의 "블록체인 가입 시작" 버튼이
  대체투자 추천에서 눌려도 항상 파우셋 탭으로 열리던 것을, `target`(dental/altinvest)을
  `web_app.py`→`blockchain_bridge.py`까지 전달해 `#altinvest` 해시를 붙여 열도록
  수정 — 그런데 `frontend/app.js`에 애초에 URL 해시를 읽는 로직 자체가 없어서
  (`location.hash` 처리 전무), `window.addEventListener("load", ...)` 초기화 코드에
  해시 기반 초기 탭 선택 로직을 새로 추가함. 앞으로 새 딥링크 진입점을 추가할 때는
  이 해시 라우팅을 재사용할 것.
- **Slack 슬래시 커맨드(`/덴탈조회`)는 대체투자 조회를 지원하지 않음 — 의도적으로
  보류**: `/api/slack/commands`가 `get_blockchain_dental_status`만 호출하도록
  하드코딩돼 있어 대체투자 포지션은 Slack에서 조회 불가. 리뷰 중 발견했으나 이번엔
  범위에서 제외하기로 함 — 필요해지면 별도 슬래시 커맨드 또는 기존 커맨드 확장으로
  추가할 것.

- **사업화(수익성) 관점 고도화 6종 추가** (2026-09-21, 사용자가 "수익성으로
  투자자를 설득하려면 뭘 더 고도화해야 하는지" 검토 요청 → 6개 항목 전부 승인):
  - **A. 수익성 지표 대시보드** — 관리자 대시보드(블록체인 상태 탭)에 손해율·
    사업비율·합산비율 3종 추가(`frontend/app.js`의 `renderProfitabilityRatios()`).
    사업비율은 온체인에 실제 사업비 데이터가 없어 `EXPENSE_RATIO_BPS`(기본 25%)
    가정치를 씀 — 실제 운영비 데이터를 연동하게 되면 그 상수를 교체할 것.
  - **B. 재보험풀 청구 백스톱 1클릭화** — `ReinsurancePool.sol`이 의도적으로
    자동화하지 않은 "인출→재입금" 2단계 수동 브릿지(주석 참고) 자체는 그대로 두고,
    프론트엔드(`adminDrawAndReplenish()`)가 `drawForClaim()` → `depositFunds()`를
    이어서 실행해주도록 묶음. 온체인 신뢰 구조 변경 없음(두 트랜잭션 다 여전히
    관리자 본인 서명) — 운영 부담·실수 위험만 없앤 것.
  - **C. AltInvestmentFund에 "리스크연동형" 신규 펀드 추가** (기존 고정APR 3종은
    무변경) — `FundInfo`에 `riskLinked`/`linkedPool` 필드를 추가하고
    `addRiskLinkedFund()`로 등록하면, 그 펀드는 고정 이율 대신 지정한
    `ReinsurancePool`의 실제 지분가치를 그대로 따라간다. 내부적으로 여러 투자자의
    예치금을 모아 하나의 풀 포지션으로 합쳐 들고 있고, 투자자별 몫은
    `_riskLinkedShares[investor][fundId]`로 별도 추적(ReinsurancePool.deposit()이
    민팅한 지분 수량 기준). `invest(fundId, amount)`는 기존 고정APR 펀드와 함수를
    공유하지만(입력 단위가 항상 스테이블코인 금액으로 동일), 인출은 단위가
    달라져서(지분 수량 vs 스테이블코인 금액) `withdrawRiskLinked`/
    `earlyWithdrawRiskLinked`라는 별도 함수로 분리 — 기존 `withdraw`/`earlyWithdraw`/
    `previewPosition`은 riskLinked 펀드에 대해 명시적으로 revert하도록 가드해
    단위 혼동으로 인한 잘못된 호출을 컴파일이 아니라 런타임에서라도 즉시 잡아냄.
    `deploy.js`가 배포 때마다 "재보험풀 연동 인컴 펀드"(락업 30일, 조기해지 페널티
    2%)를 USDC·KRW 양쪽에 자동 등록. `query-altinvest.js`/`altinvest-watcher.js`/
    `frontend/app.js`의 대체투자 관련 조회·알림 코드 전부 riskLinked 분기 추가 —
    빠뜨리면 해당 펀드만 조용히 조회 결과에서 빠지거나(catch로 스킵) 락업해제
    알림이 안 가는 형태로 실패하므로(크래시는 안 남) 발견하기 쉽지 않다는 점
    기억할 것. 관리자가 새 리스크연동형 펀드를 추가하는 UI(admin 폼)는 이번엔
    빠짐 — 현재는 `deploy.js` 시드 또는 콘솔 스크립트로만 추가 가능.
  - **D. 파라메트릭(폭염특보) 상품에 실제 기상 데이터 연동** —
    `parametric-oracle-service.js`가 `metricLabel`에 "폭염"이 포함된 상품에
    한해 Open-Meteo(무료, API 키 불필요, Node 22 내장 `fetch` 사용)로 서울의
    일 최고기온을 조회해 33도 이상 일수를 관측값으로 씀(`fetchSeoulHeatwaveDays`).
    API 호출이 실패하면(네트워크 장애 등) 그 회차만 기존 시뮬레이션 값으로
    안전하게 폴백. 항공편 지연 상품은 무료 API가 마땅치 않아 여전히 시뮬레이션
    유지 — 항공 데이터도 실 연동하려면 유료 API(AviationStack 등) 키 발급이
    먼저 필요함.
  - **E. B2B 파트너 API 월별 정산 리포트** — 기존 `partner_api.py`의 `call_count`는
    발급 이후 누적치라 "이번 달 청구액"을 낼 수 없었음(정산은 월 단위로 끊어야
    함). `record_usage()`가 `monthly_usage["YYYY-MM"]`도 함께 집계하도록 추가하고,
    `monthly_billing_report()`/`available_months()`를 신설. `/admin/partners`
    페이지에 월 선택 드롭다운 + 그 달 파트너별 호출수·청구액 표를 추가하고,
    `/admin/partners/export?month=YYYY-MM` CSV 다운로드 라우트 신설(다른 관리자
    테이블들의 기존 CSV 내보내기 관례와 동일 목적 — 실제 청구서 발행 근거자료).
  - **F. 가스리스(경량 Relayer) 온보딩** — MetaMask 설치·가스비 마련이 부담스러운
    고객을 위한 챗봇 신규 도구 `start_gasless_dental_enrollment`
    (`insurance_agent/tools/gasless_enrollment_tool.py` + `tools/relay_wallet.py`).
    정식 ERC-4337 Account Abstraction(번들러/페이마스터 인프라)이 아니라 훨씬
    가벼운 방식 — 신규 `blockchain-dental/scripts/relay-wallet.js`가 호출마다
    새 지갑을 생성하고 회사(스폰서, 기본 Hardhat Account #0) 계정이 가스용 ETH를
    대납한 뒤, 그 지갑 자신이 서명해 `submitApplication()`을 직접 호출한다 —
    회사 명의 대리가입이 아니라 그 신규 주소가 실제 청약/증권 소유자가 됨. 세션
    간 지갑을 이어 쓰는 매핑은 두지 않음(매 호출마다 신규 지갑 생성 후 그 자리에서
    바로 가입까지 완결 — 받은 주소를 고객이 직접 기억했다가 이후 조회 시
    `get_blockchain_dental_status(wallet_address=...)`에 넣어 재사용). 생성된
    지갑은 감사 목적으로만 `data/relay_wallets.json`(신규 .gitignore 대상 —
    테스트넷 전용이지만 개인키를 담고 있어 커밋 금지)에 기록. ⚠️ 개인키를 서버
    JSON 파일에 평문 보관하는 것 자체가 데모 전용 트레이드오프임을
    `relay-wallet.js` 파일 상단에 명시 — 실 서비스 전환 시 KMS/HSM 기반 키
    관리로 반드시 교체 필요.
  - **테스트**: 신규 `test/AltInvestmentFund.test.js`(리스크연동형 펀드 전용,
    기존 고정APR 경로는 회귀 스모크만) 추가. ⚠️ 이 6종을 구현한 원격 세션 환경은
    네트워크 egress 정책상 `binaries.soliditylang.org`(Hardhat의 solc 컴파일러
    다운로드)와 `api.open-meteo.com`이 모두 막혀 있어, `npx hardhat compile`/
    `npx hardhat test`를 이 환경에서 직접 실행하지 못했음 — 대신 이미 npm으로
    설치된 `solc`(순수 JS) 패키지로 전체 컨트랙트를 직접 컴파일해 문법·타입
    오류가 없음만 확인함. **실제 Windows 개발 머신에서 `npm test`로 전체
    스위트(기존 167개 + 신규 AltInvestmentFund 테스트)가 통과하는지, 그리고
    Open-Meteo 실제 호출이 되는지 반드시 재확인할 것.**

- **투자피칭 PPT(`인슈어체인_투자피칭_발표자료.pptx`) 16→21슬라이드 재구성** (2026-10-19,
  사용자가 "상담 AI Agent(저축성·보장성·리밸런싱·부수업무) 먼저, 그다음 블록체인
  UW·청구 AI Agent" 순서로 발표하고 싶다고 요청): 빌드 스크립트는
  `/tmp/.../scratchpad/pptxbuild/build_deck.js`(세션별 임시 디렉터리라 세션이
  바뀌면 사라짐 — 저장소에는 결과물 `.pptx`만 커밋됨, 스크립트를 다시 쓰려면 이
  CLAUDE.md 항목과 git log의 해당 커밋 메시지를 참고). 신규 슬라이드 3종(보험상담
  AI Agent 상품추천/리밸런싱(CareLink)/부수업무 건강금융)을 블록체인 슬라이드
  앞에 배치, 기존 "AI 거버넌스" 통합 슬라이드를 UW/청구 두 슬라이드로 분리,
  비용비교표에 UW(가입심사) 행 추가(⑤ 워크넷 언더라이터 평균임금 6,750만원 출처
  — invione.com이 워크넷 데이터를 옮겨 게재한 것으로 보이는 자료라 원자료 직접
  확인을 권하는 캐비트를 각주에 명시), 비즈니스모델에 "헬스케어 파트너십"(건강검진센터
  ×보험사 리퍼럴) 수익유형과 전용 다이어그램 슬라이드 추가.
  - ⚠️ **PowerPoint로 열면 실제 내용 슬라이드 위에 빈 "표/콘텐츠" placeholder가 함께
    보이던 버그 발견·수정**: `pres.defineSlideMaster({title:"CONTENT", ...})`가
    `type:"body"` placeholder를 선언해뒀는데, 정작 CONTENT 마스터를 쓰는 슬라이드
    14개 전부 `{placeholder:"body"}`로 채우는 코드가 단 한 줄도 없었음 — 온라인
    미리보기(이 세션의 `markitdown`/LibreOffice 변환 등)에서는 빈 placeholder가
    아예 안 보이지만, 실제 PowerPoint 네이티브 뷰에서는 미채움 placeholder가
    그대로 노출된다는 게 원인으로 보임(사용자가 "다운로드한 파일은 화면에서 안
    보이는데 ppt로 열면 default 표가 보인다"고 신고). CONTENT 마스터 정의에서
    `body` placeholder 자체를 제거해 해결 — `defineSlideMaster()`로 title/body를
    같이 선언해두고 실제로는 title만 쓰는 패턴을 반복하면 같은 버그가 재발하니,
    새 마스터를 만들 때 선언한 placeholder를 모든 슬라이드가 실제로 채우는지 꼭
    확인할 것(`grep -n 'placeholder.*"body"'` 등으로 빠르게 점검 가능).
  - **이 세션 환경엔 pptxgenjs가 preinstalled 상태가 아니었음**(스킬 문서는
    "preinstalled"라고 안내하지만 실제로는 컨테이너마다 다를 수 있는 것으로 보임) —
    `npm install pptxgenjs`로 로컬 설치 후, `apply_theme.js`가 자기 자신의 위치
    기준으로 `pptxgenjs`를 재탐색하다 못 찾는 문제가 있어
    `NODE_PATH="$PWD/node_modules" node build_deck.js deck.pptx`처럼 NODE_PATH를
    명시해야 정상 빌드됨(스크립트 자체의 에러 메시지에 이미 이 해법이 안내돼 있음).
  - ⚠️ **이 세션에서는 LibreOffice(`soffice`) 변환 자체가 환경 레벨에서 깨져 있어
    시각적 QA(슬라이드를 이미지로 렌더링해 직접 확인)를 수행하지 못함** — 최소
    재현(빈 텍스트박스 하나뿐인 pptx)으로도 `soffice --headless --convert-to pdf`가
    매번 "Error: source file could not be loaded"로 실패하는 것을 확인해, 파일
    자체의 문제가 아니라 이 세션/컨테이너의 LibreOffice 환경 문제임을 특정함.
    `validate.py`(스키마·관계·콘텐츠타입·차트 검증)는 전부 통과했고 `markitdown`으로
    21개 슬라이드 텍스트 내용도 전수 확인했지만, 텍스트 박스 겹침·표 레이아웃
    초과 같은 시각적 결함은 실제로 렌더링해보지 않고는 100% 장담할 수 없음(특히
    비용비교표 슬라이드는 행을 4→5개로 늘려 각주 영역과 겹칠 여지가 있어 수치
    기반으로 여백을 보수적으로 늘려뒀을 뿐, 실제 렌더링 확인은 못함) — 다음
    세션에서 LibreOffice가 정상 동작하면 `soffice --headless --convert-to pdf`
    → `pdftoppm`으로 꼭 한 번 시각 QA할 것, 특히 비용비교표 슬라이드(9번)를 먼저
    볼 것.

- **투자피칭 PPT 21→24슬라이드 확장 + 사업계획서(확장판)에 수익성 숫자 모델·
  헬스케어 리퍼럴 수익화 사례 추가** (2026-10-26, 사용자가 "사업을 확대하고
  수익성에 초점을 맞추려면 무엇이 필요한지 검토" 요청 → 수익성 숫자 모델 +
  검진센터 제휴 사전가입 구체 사례 + 배너광고식(CPM/CPC/CPA) 유입비용 계산
  방식 추가를 승인받아 구현):
  - **수익성 시뮬레이션(규모의 경제)** — 평균보험료 30만원/건·평균손해율 55%·
    개별 손해율 변동계수(CV) 1.5·연간 고정비 1.8억원·가변비 8%(전부 명시된
    가정치)를 고정한 채 가입 건수(N=100~100,000)만 늘려보는 단순 모델을
    `/tmp/.../scratchpad/profit_model.py`로 직접 계산 — 손익분기점이 약
    1,622건(로드맵 2단계 '컨소시엄 구축' 목표 규모와 거의 일치)으로 나오고,
    N이 커질수록 중심극한정리(CLT)에 의해 손해율 95% 신뢰구간이 좁아짐을
    보여줌. 재보험풀 15% ceding 시 99% VaR 기준 필요자본이 같은 비율로
    줄어드는 것도 함께 계산(quota-share 재보험의 실제 효과는 "비율 변동성"이
    아니라 "절대금액 변동성·필요자본" 감소라는 점에 유의해 그렇게만 서술함).
    투자피칭 PPT 신규 슬라이드(18번) + 사업계획서 신규 "5-1-1. 수익성
    시뮬레이션" 절에 동일한 표로 반영.
  - **헬스케어 파트너십 수익화 구체 사례** — 기존에 개념만 있던 "건강검진센터
    ×보험사 매칭"(PPT 15번 슬라이드)을 "6개월 후 재검"(경계성 고혈압·
    공복혈당장애 등 추적관찰 소견) 판정자에게 결과지 전달 시점에 CareLink
    연결을 권유하는 구체 퍼널(수진자 3,000명→추적관찰 판정 450명(15%)→동의
    90명(20%)→가입전환 11명(12%), 전부 예시 가정)로 구체화. PPT 신규
    슬라이드(16번) + 사업계획서 신규 "5-3-1. 수익화 구체 사례" 절, 그리고
    사업계획서 "5-3. 수익 구조" 표에 "헬스케어 파트너십" 행 추가(기존
    PPT에는 이미 5유형으로 반영돼 있었는데 사업계획서 쪽은 4유형인 채로 누락돼
    있던 것도 같이 맞춤).
  - **유입 비용 계산(CPM/CPC/CPA)** — "고객이 보험사 사이트로 인입될 때 배너
    광고처럼 비용을 계산해달라"는 요청에 따라, 검진센터 리퍼럴 채널도 일반
    배너광고와 동일한 공식(CPM=비용÷(노출÷1,000), CPC=비용÷클릭수,
    CPA=비용÷전환수=CPC÷전환율)으로 계산해 두 채널을 숫자로 직접 비교하는
    표를 추가(PPT 17번 슬라이드, 사업계획서 5-3-1절). 검진센터 CPA(약
    3만원)가 일반 배너광고 CPA(약 2.5만원, 참고 가정치)와 비슷한 수준이지만,
    "모수 1,000명당" 비용(CPM 환산)은 훨씬 높다는 점과, 역선택 방지·가입
    가능 시점 선점 같은 CPA 숫자에 안 잡히는 질적 가치가 있다는 한계를
    같이 명시함 — 배너광고 비교 수치는 업계 평균이 아닌 예시 가정치임을
    매번 각주로 밝힘.
  - **구현 방식**: 이번 세션에서는 `pptxgenjs` 원본 빌드스크립트가 유실된
    상태였고, 반대로 이번 세션의 LibreOffice는 정상 동작했음(세션마다
    환경이 달라질 수 있다는 걸 재확인 — 이전 세션 기록을 맹신하지 말고
    매번 `soffice` 동작 여부를 먼저 확인할 것). 그래서 `add_slide.py`로
    기존 슬라이드(15번)를 3장 복제한 뒤, 기존 슬라이드(9/15/17번)에서
    역추출한 좌표·스타일 그리드(타이틀/리드/3단 플로우/스탯카드/표/각주/
    용어설명 패턴)를 순수 Python 문자열 템플릿(`gen_slides.py`)으로
    재조립해 슬라이드 XML을 직접 작성 — ElementTree 라운드트립 없이 문자열
    그대로 써서 네임스페이스 깨짐을 피함. 사업계획서(docx)도 동일하게
    `word/document.xml`을 직접 문자열 치환으로 편집했는데, 첫 시도에서
    하위 헤딩 삽입 지점을 `<w:t>` 텍스트 노드 안쪽으로 앵커링하는 바람에
    기존 문단의 `<w:r>` 중간에 새 `<w:p>`가 끼어들어가 스키마 검증이 깨짐 —
    앵커를 해당 문단 전체(`<w:p>...</w:p>`) 시작 지점으로 바꿔 수정함(문단을
    끼워넣을 땐 항상 "완전한 형제 문단 경계"에 앵커링할 것, 내부 텍스트
    노드에 앵커링하지 말 것). 둘 다 `validate.py` 통과 + `soffice`+
    `pdftoppm`으로 실제 렌더링까지 확인(PPT는 24장 전체, DOCX는 6페이지
    전체) — 첫 렌더링에서 PPT 18번 슬라이드가 제목 줄바꿈으로 리드 문단과
    겹치고 하단 통계카드·각주가 서로 겹치는 문제를 발견해 좌표 재계산으로
    수정함(표 안의 `<a:tr h="0">`의 `h`는 최소값 힌트일 뿐 실제 렌더링은
    내용 기준으로 자동 높이 조정되므로, 표 다음 요소의 y좌표를 표의 선언된
    `cy`만으로 계산하면 안 되고 실제 렌더링을 봐야 함 — 이번에 겪은 실수).

- **`WK5_마케팅믹스_BCG매트릭스_5Layers_인슈어체인.docx`(WK5 과제 — AI핀테크 비즈니스모델
  수업) 신규 추가, 이후 AI Agent/블록체인 비중 조정·문체 변환 여러 차례 반영** (2026-10-26~30):
  이정훈 교수 WK5 강의자료(마케팅 믹스 4P/7P, BCG 매트릭스, 5 Layers)를 인슈어체인
  프로젝트에 적용한 신규 문서. 빌드 스크립트는 `/tmp/.../scratchpad/wk5build/build.js`
  (docx-js, 테이블/2x2 매트릭스 헬퍼 함수 포함 — 다른 PPT/DOCX 빌드 스크립트와 마찬가지로
  세션별 임시 디렉터리에만 존재, 저장소에는 결과물 `.docx`만 커밋됨). 사용자가 "보험 AI
  Agent 비중을 블록체인과 50%가 되도록"이라고 요청해, 7P 표의 Product/Price/Place/
  Promotion/People/Physical Evidence 전부와 BCG 4사분면에 `[보험 AI Agent]`/`[블록체인
  자동화]` 태그를 붙여 항목을 나란히 비교할 수 있게 함 — 이 과정에서 "언더라이팅 AI
  엔진(19종 자율심사+교차심사)"을 챗봇과 분리해 보험사에 단독 라이선스 가능한 별도
  B2B 자산으로 새로 정의해 AI 쪽 항목 수를 늘림(블록체인 쪽 기존 항목은 그대로 유지 —
  없는 내용을 지어내지 않고, 이미 존재하는 기술 요소를 "같은 비중으로 조명"하는
  방향으로 처리). 이 작업과 연동해 투자피칭 PPT(`인슈어체인_투자피칭_발표자료.pptx`)
  10번 슬라이드 제목에 "AI·블록체인"을 명시하고 14번 슬라이드 연속성 수익 카드에도
  "AI Assistant·언더라이팅 엔진 라이선스"를 추가— 단, PPT의 "11개 신규 상품" 카운트
  (슬라이드 17 통계와도 연결됨)는 건드리지 않고 문구만 보강.
  - **사용자가 Word로 직접 편집한 버전(팀원명 "2조 이기재, 전병하, 고다운, 이종재"를
    표지에 추가, 두 캡션에서 "(현재, 파일럿 단계 기준)"/"요약" 같은 부연 설명 제거,
    말미의 "※ 본 분석은..." 가정 고지 각주 통째로 삭제)을 업로드받아 PDF 변환 요청 →
    이후 "~다로 끝나는 문체를 ~함/~임으로 모두 바꿔달라"는 요청까지 받음. **사용자가
    Word에서 직접 수정한 내용(소스인 `build.js`에는 반영 안 돼 있던 것들)을 덮어쓰지
    않도록, 업로드된 .docx의 `word/document.xml`을 직접 문자열 치환으로 고쳐 PDF로
    변환해 전달**(merge_runs.py로 런 병합 후 처리 — Word가 재저장하면서 텍스트가
    런 단위로 잘게 쪼개져 있어 병합 없이는 치환 대상 문자열을 찾기 어려움). "~다"
    종결을 쓸 위치만 바꾸는 게 아니라 "~보다"(비교 조사, 동사 아님) 같은 가짜 일치를
    걸러내야 해서, 정규식으로 1차로 걸러낸 뒤 각 건을 육안으로 확인하고 1건씩 정확한
    문자열 치환으로 처리함 — 첫 회 변환 후 재스캔에서 "선행한다"/"인정한다" 2곳을
    더 찾아냄(한 번 스캔으로 다 잡힌다고 가정하지 말고 변환 후 반드시 재스캔할 것).
    사용자가 이 결과를 저장소에도 반영해달라고 해서, 같은 치환을 `build.js` 소스에도
    동일하게 적용(표지 팀원명·캡션 축약·각주 삭제 포함)해 두 버전이 다시 갈라지지
    않도록 동기화함 — 다만 실제로 저장소에 커밋한 `.docx` 파일 자체는 이미 LibreOffice
    렌더링으로 레이아웃을 검증해둔 "업로드본 직접 수정" 버전을 그대로 사용(새로
    `node build.js`로 다시 뽑은 버전은 문단 분리 등 사소한 구조 차이가 있어 재검증
    없이 교체하지 않음).

- **차세대 판단 AI 후보에 Jev(TypeSafe AI) 외에 Laya(ConvAI Innovations) 추가 검토**
  (2026-10-30, 사용자가 "Jev 대신 Laya를 쓸 수 있는지" 요청 → WebSearch로 조사):
  Laya는 2026-09-18 Hugging Face에 공개된 오픈 웨이트 "System 1 결정 모델" —
  Jev와 동일하게 자유 텍스트 대신 구조화된 값(선택지·점수·예/아니오 + 신뢰도)만
  반환하는 용도. ModernBERT-large 기반 영어 전용(395~421M)과 mmBERT 기반 다국어판
  (322M, 한국어 포함) 두 체크포인트가 있고 Apache 2.0 라이선스로 가중치가 공개돼
  있어 **자체 호스팅**이 가능(`pip install laya`, Jev 호환 HTTP 엔드포인트 내장,
  Docker/ONNX export 지원).
  - **Jev 대비 가장 큰 차이 — 접근 방식**: Jev는 호스티드 API 전용($0.042/백만
    입력 토큰)인 반면 Laya는 오픈 웨이트라 벤더 승인·API 키 없이 바로 자체
    서버에서 돌릴 수 있음 — 이 프로젝트가 Jev PoC조차 못 해본 이유(벤더 초기
    접근 게이트, 로컬 자격증명 부재, 이 세션 환경 프록시의 도메인 차단) 중 최소
    두 가지가 구조적으로 사라짐. 자체 호스팅이라 건강·신용 등 민감정보를 외부
    API로 전송하지 않아도 된다는 점도 기존에 적어둔 "민감정보 외부 전송 우려"
    리스크를 줄여주는 효과가 있음.
  - **다만 실효성은 아직 미흡 — 지금 바로 운영 투입은 비권장**: ① 한국어
    정확도가 약함(51개 언어 의도분류 벤치마크에서 영어 체크포인트는 한국어
    거의 랜덤 수준(0.110), 다국어 체크포인트도 0.490 — "쓸 수는 있지만 완벽과는
    거리가 멂"). ② Laya 자체 모델 카드가 스스로 "Jev 대비 soft accuracy 0.471 vs
    0.580로 낮고, Jev보다도 과신(overconfident) 경향"이라고 명시 —애초에 Jev를
    검토한 이유가 "판단 신뢰도가 기본 내장된다"는 점이었는데 Laya는 그 신뢰도
    보정에서조차 Jev보다 못하다고 자인하는 셈. ③ 모든 벤치마크 수치가 자체
    측정치(self-reported)이고 공식 벤더 페이지도 불명확(ConvAI Innovations와
    2020년 설립 동명의 인도 업체 간 혼동이 검색으로도 안 풀림).
  - **권고**: Jev를 Laya로 완전 대체하지 말고 둘 다 PoC 후보로 남겨, 같은 1~2개
    판단 지점(예: 씬파일러 신용보완 심사)에서 나란히 비교할 것. Laya는 무료·
    자체호스팅·민감정보 비유출이라는 구조적 장점 때문에 장기적으로는 매력적이나,
    당장은 "가볍게 돌려볼 수 있는 2순위 PoC 후보" 정도로 취급할 것 — 실제 심사
    결정에 반영하기 전에 반드시 기존 LLM 판단과의 일치율을 먼저 재야 함.
  - ⚠️ **모델 가중치 다운로드(~647MB)·추론 실행은 이 원격 세션이 아니라 실제
    Windows 개발 머신에서 진행할 것** — 이 세션은 pip install은 되더라도 GPU가
    없고, Hugging Face 다운로드가 이 환경의 아웃바운드 프록시 allowlist에
    포함되는지도 확인 전임.

- **투자피칭 PPT 24→26슬라이드 확장 — IT 인프라·결제 수수료 절감 근거 추가**
  (2026-10-31, 사용자가 "비용 분석에 인프라·유지보수·클라우드·라이선스 비용,
  자동이체 시 카드·은행·VAN사 수수료 절감도 객관적 근거와 함께 추가해달라" 요청):
  기존 슬라이드 9(건별 처리비용 비교표, UW/청구/결제/재보험/상담)는 그대로 두고,
  바로 뒤에 신규 슬라이드 2장(화면상 10·11번)을 삽입 — 파일은
  `ppt/slides/slide25.xml`/`slide26.xml`(다음 사용 가능한 파일번호, 앞서 22~24번
  패턴과 동일하게 물리적 파일번호와 화면 표시 순서가 다름), `presentation.xml`의
  `<p:sldIdLst>`에서 slide9(id 264/rId10) 바로 뒤에 새 `<p:sldId>` 2개를 끼워
  넣는 방식으로 삽입. 뒤따르는 slide10~24(화면상 10~24번, slide21 제외 — 클로징
  슬라이드라 애초에 페이지번호 placeholder 없음) 전부의 `<a:fld type="slidenum">`
  캐시 텍스트를 +2씩 일괄 수정.
  - **슬라이드 10(신규) — IT 인프라·유지보수 비용 구조**: DB·코어시스템
    라이선스/장애대응·이중화(BCP)/레거시 유지보수 비중/현대화 참고사례 4행 비교표.
    근거: ① KoreaScience 국내 논문(국민주택채권 정보중계시스템 — 중앙집중형
    중계센터 구축·운영비용 문제 지적, 분산원장 전환 시 네트워크·디스크 사용률
    각 1.7%/8.53% 개선 보고) ② Wipro, "From Run to Reinvention: How Insurers
    Are Reshaping IT Spend to Fund the Future" — 보험사 93%가 IT예산 절반
    이상을 운영(Run)에 사용, 65%는 레거시가 전환 걸림돌이라 응답 ③ IBM 케이스
    스터디(Sompo Holdings) — 메인프레임 현대화 후 CPU 코어 54%·메모리 33% 감소
    (벤더 공개 자료, 독립 검증 아님이라고 명시). DB·코어시스템 라이선스
    "0원" 비교는 공개 통계가 아니라 이 프로젝트 실제 blockchain-dental
    스택(Hardhat·Node.js·ethers.js, 전부 오픈소스) 구성 기준 자체 비교임을
    각주에 명시 — 슬라이드 9의 ⑤(워크넷 수치 재게재 자료) 캐비트와 같은 패턴으로
    출처 신뢰도 차이를 숨기지 않음.
  - **슬라이드 11(신규) — 자동이체 결제 수수료 절감(카드·VAN사·은행)**: 카드
    가맹점수수료/VAN사 수수료/CMS 계좌 자동이체 수수료 3행 비교표. 근거: ①
    생명보험협회 공시 관련 보도(2026) 카드수수료 2.2%(슬라이드 9와 동일 출처
    재인용) ② 카드사→VAN사 승인+매입수수료 합산 건당 70~120원(2014년 보도
    기준 — 이후 정액제→정률제 전환 논의가 있었던 것으로 보이나 최신 요율은
    별도 확인 필요라고 명시) ③ CMS 자동이체 중계기관(금융결제원 등) 수수료
    건당 약 200~250원(포트원 블로그, 2026.09 정리) + 은행 자체 이용수수료
    별도(예: 건당 300원, 하나은행 '납부자 자동이체 약관' 2023년 개정) 합산
    추정 ④ Polygon 등 L2 네트워크 평균 거래 수수료 약 $0.0026(2026년 2월
    보도) 수준 — 스마트컨트랙트 자동집행 비용은 이와 유사한 수준으로 자체
    추정. "연 4,800만원/년" 절감 예시(1만건×월납×CMS 400원/건 가정)는 단순
    추정치임을 각주에 명시.
  - ⚠️ **table() 헬퍼의 `<a:tr h="0">`가 실제 렌더 높이를 결정하지 않는다는
    기존 교훈(2026-10-19 항목 참고)을 다시 체감**: 처음 시도에서 인용구
    (citation_box)를 슬라이드 9의 각주만큼 길게(출처 4개를 전체 문장으로) 썼더니
    — 슬라이드 23/24처럼 짧은(200~300자) 인용구를 기준으로 튜닝된 `citation_box`
    기본 `cy` 값보다 실제 줄바꿈 텍스트가 훨씬 길어져 그 아래 insight_box·
    glossary_box·페이지번호까지 전부 겹쳐 보이는 문제가 발생(LibreOffice 렌더링
    으로 직접 확인). 인용구를 슬라이드 23/24와 비슷한 분량(출처당 1문장, 약
    200~260자)으로 줄이고 세부 근거는 표의 "근거/비고" 열로 분산시켜 해결 —
    citation_box에 긴 문단을 넣을 때는 항상 기존 슬라이드의 실측 글자수 대비
    cy 비율을 기준으로 삼을 것, "출처가 많으니 각주도 길어야 한다"고 생각하지
    말고 표 자체에 출처 번호만 달고 근거 설명을 분산시킬 것.
  - 빌드 스크립트는 `/tmp/.../scratchpad/costbuild/build_cost_slides.py`(세션별
    임시 디렉터리 — 다른 PPT 빌드 스크립트와 동일하게 저장소에는 결과물
    `.pptx`만 커밋, 스크립트 재작성 필요 시 이 항목과 커밋 메시지 참고).
    `validate.py` 통과 + `soffice`+`pdftoppm`으로 신규 슬라이드 2장과 전후
    슬라이드(9, 12, 18, 26 클로징)까지 렌더링해 레이아웃·페이지번호 확인함.

- **투자피칭 PPT 26→27슬라이드 확장 — 설계사 수수료 절감 슬라이드 추가 +
  헬스케어 파트너십에 치과병원·CPA/CPS 명시** (2026-10-31, 바로 위 항목과 같은
  요청 흐름에서 이어짐 — 사용자가 "TM/GA 설계사가 없어도 청약되니 설계사 수수료
  절감도 넣어주고, 검진센터·치과병원 고객DB 확보에 따른 CPS/CPA 수수료를 수익으로
  추가해달라" 요청):
  - **신규 슬라이드(화면상 12번, 파일 `slide27.xml`)** — "설계사(TM/GA) 수수료
    절감 — 블록체인 자가가입". 결제수수료 슬라이드(11번) 뒤, 제품 슬라이드(기존
    12→13번) 앞에 삽입. 1년차 모집수수료 상한(월납보험료의 1200% — 정착지원금·
    시책 포함)을 2026년 7월 GA 소속 설계사까지 확대 시행된 금융위원회 '1200%룰'
    (보험업감독규정 개정)로 인용, 블록체인 자가가입 시 이 항목이 구조적으로
    0원이 됨을 비교. 각주에 "모집수수료 1개 항목만 다루며 유지관리수수료 등은
    미포함"을 명시해 과장 방지. insight_box에 "설계사의 설명의무·불완전판매
    방지 기능은 AI상담·전자서명 UX로 별도 보완 필요"라는 트레이드오프도 함께
    명시(슬라이드17의 "CPA 숫자만으로는 질적 가치가 안 잡힌다" 캐비트와 같은
    패턴 — 비용 절감 주장에 반드시 한계도 병기).
  - **비즈니스 모델 슬라이드(원 파일 `slide14.xml`, 화면상 17번)** — "헬스케어
    파트너십" 카드 설명을 "건강검진센터×보험사 매칭 리퍼럴 수수료"에서
    "건강검진센터·치과병원×보험사 매칭 **CPA/CPS** 리퍼럴 수수료"로 수정 —
    치과병원을 두 번째 채널로 명시하고 수수료 메커니즘 용어(CPA/CPS)를 직접
    노출. 이 슬라이드는 원래 pptxgenjs로 만들어진(빌드스크립트 유실) 슬라이드라
    `gen_slides.py` 헬퍼 대신 실제 XML의 `<a:t>` 런을 exact-string으로 직접
    치환(WK5 docx 작업과 동일한 안전 패턴 — count==1 assert).
  - **사업 제휴 다이어그램 슬라이드(원 파일 `slide15.xml`, 화면상 18번)** —
    제목·리드문·3단 플로우 첫 박스("건강검진센터"→"건강검진센터·치과병원")·
    "검진센터 측 가치" 헤딩·검진센터측 가치 첫 불릿·보험사측 가치 첫 불릿·
    마무리 문단까지 총 8곳을 "검진·진료"/"치과병원" 반영으로 수정, 마무리
    문단에 "치과병원 채널도 동일한 CPM·CPC·CPA 체계로 정산하되, 구체 전환율·
    수수료율은 제휴 협의에 따라 검진센터 사례와 다를 수 있다"는 캐비트 추가 —
    슬라이드19(CPM/CPC/CPA 계산, 구 slide23)의 구체 수치(3,000명 수진자 등)는
    건강검진센터 "6개월 후 재검" 사례 전용으로 그대로 두고, 치과병원 채널의
    실제 수치를 지어내 끼워 넣지 않음(날짜·비율을 추정해 새로 만들지 말 것 —
    프레임워크 재사용만 언급하고 구체 숫자는 제휴 협의 이후로 남겨둠).
  - 텍스트 치환 전 각 타겟 박스의 `xfrm cx/cy`를 먼저 확인해 글자 수 증가분이
    박스 폭에 안전하게 들어가는지 계산 후 진행(예: "건강검진센터" 카드는
    cx=3291840EMU·sz=1350 기준 16~18자 수용 가능해 "·치과병원"(+5자) 추가 시
    줄바꿈 없이 들어감을 사전 계산으로 확인) — 이번엔 실제 렌더링에서도
    오버플로우 없음을 재확인함.
  - 뒤따르는 슬라이드 전부(기존 12~26번, 클로징 제외)의 `<a:fld type="slidenum">`
    캐시 텍스트를 +1 일괄 수정. 빌드 스크립트는
    `/tmp/.../scratchpad/costbuild/build_ga_slide.py` + 같은 디렉터리의 XML
    치환 인라인 스크립트(세션별 임시 디렉터리, 결과물 `.pptx`만 커밋).
    `validate.py` 통과 + `soffice`+`pdftoppm`으로 신규 슬라이드와 수정된
    비즈니스모델·사업제휴 슬라이드 모두 렌더링해 레이아웃 확인함.

### 진행 중 — 다음에 이어서 할 것 (2026-09-18 기준)

증권/청구 알림 이메일 기능은 로컬 Mailpit 기준으로는 완성·검증됐지만, **사용자가 실제
네이버 메일함으로 받고 싶어해서 진짜 SMTP(네이버) 연동을 시작하다가 중단**한 상태.
- `blockchain-dental/.env`에 `SMTP_HOST=smtp.naver.com`, `SMTP_PORT=587`, `SMTP_USER`,
  `SMTP_PASS`(네이버 앱 비밀번호 또는 로그인 비밀번호), `SMTP_FROM`을 채우는 것까지
  안내함 — 사용자가 직접 `.env`에 입력하기로 함(비밀번호는 채팅에 공유하지 않기로).
  코드 쪽(`scripts/lib/mailer.js`)은 이미 이 값들을 그대로 읽도록 되어 있어 추가
  구현 불필요 — `.env` 채우고 `email-service.js`만 재시작하면 됨.
- 다음 세션에서 이어갈 때: 사용자가 `.env`를 채웠는지 확인 → `email-service.js` 재시작 →
  실제 네이버 주소로 테스트 발송 → (요청하면) 비밀번호 값은 보지 않고 로그인 성공
  여부만 확인해주는 방식으로 연결 테스트.

### 진행 중 — 가상자산(auto_upbit) 투자 기능 편입 (2026-09-23 계획, 2026-09-24 ①단계 구현 시작)

사용자의 별도 개인 프로젝트 `https://github.com/leeyonsei78/auto_upbit`(업비트 실계좌
자동매매 봇, public, Python/Streamlit — 이 캡스톤과 완전히 별개의 스택)를 검토해 캡스톤에
가상자산 투자를 편입할지 논의함. **결론: 3가지 방향 모두 하기로 결정, 세 개 다 아직 코드
작업은 시작 안 함** — 중간에 세션이 끊길 수 있어 다음에 이어가기 위한 기록.

**`auto_upbit` 요약** (2026-09-23 시점, 저장소 자체 `CLAUDE.md` 기준): `TradingBot`이
BTC/SOL/XRP/ETH 4종목을 RSI/MACD/BBANDS/Stoch/ATR/EMA/ADX/Supertrend 등 11개 지표
점수제 + 바이낸스 펀딩비 필터로 60초 주기 자동매매(`app.py` → `trade_bot.py`). 건당
15,000원, 하루 최대 10회. API 키는 로컬 `config.json`에 평문(사용자가 로컬 단독 사용
확인해 로테이션 불필요라고 이미 정리됨 — 이 프로젝트로 가져올 때도 재확인 불필요).
⚠️ **저장소 자체 문서에 명시된 미해결 버그가 있음** — 재시작 시 손절/익절가 초기화,
매수 수량 계산에 수수료 미반영, "동적 가중치 조정"이 키 불일치로 no-op, 물타기 직후
매도 로직 충돌 가능성 등. 실제 자금(내부 준비금이든 고객 자금이든)을 이 봇에 연결하기
전에 이 버그들부터 해결해야 함 — `auto_upbit` 저장소 쪽 작업이지 이 캡스톤 저장소
작업이 아니므로, 작업 시작 전 `auto_upbit`으로 가서 `CLAUDE.md`의 "🟠 High" 목록부터
확인할 것.

**결정된 3방향** (전부 진행하기로 함, 순서는 미정 — 다음 세션에서 사용자와 우선순위
정하고 시작):
1. **내부 준비금 운용 도구** (사용자가 가장 낮은 리스크로 판단할 만한 방향) — 인슈어체인
   `ReserveFund` 자금 일부를 `auto_upbit`으로 운용한다는 설정으로, 챗봇엔 "준비금 운용
   실적"만 읽기전용으로 공시(기존 `get_blockchain_dental_status`/`get_blockchain_altinvest_status`
   패턴 재사용 — Python 프로세스 안에서 도는 별도 봇이라 `query-policy.js` 같은 subprocess
   브릿지 대신, `auto_upbit`의 `config.json`/거래내역을 직접 읽는 새 도구가 필요할 것으로
   예상). 고객에게 직접 매매 권유 없음 → 보험업법 겸영 제한·투자자문업 등록 이슈 최소.
2. **신규 고객 상품 (크립토 인덱스 연동형)** — 개발 범위 가장 큼. `trade_bot.py`의
   공격적인 개별종목 데이트레이딩 로직을 그대로 고객 상품에 연결하면 안 됨(보험사가
   비면허 투자자문/매매 권유를 하는 모양새) — 월 1회 리밸런싱하는 보수적 인덱스 방식으로
   재설계해, 기존 `AltInvestmentFund`의 `riskLinked` 펀드 메커니즘(2026-09-21 추가,
   `ReinsurancePool` 연동 펀드와 같은 패턴)을 재사용해 "크립토 인덱스 연동형" 펀드로 등록.
3. **챗봇 개인 자산 조회 허브** — 고객이 본인 업비트 API 키(read-only 권한)를 챗봇에
   등록하면 보험자산 + 코인자산을 한 화면에서 조회. 보험사는 매매에 관여하지 않으므로
   투자자문 이슈 없음. `get_blockchain_dental_status`의 지갑주소 등록 패턴
   (`InsuranceChatbot.wallet_address`, `/api/blockchain/wallet`)과 유사하게 세션별
   업비트 API 키 등록 라우트를 신설하는 방향으로 예상.

**다음 세션에서 이어갈 때**: (1) 아직 `auto_upbit`의 미해결 버그 상태가 그대로인지
그 저장소의 최신 `CLAUDE.md`로 재확인, (2) 사용자에게 1~3 중 어느 것부터 시작할지
물어보고, (3) 1번(내부 준비금 운용)부터 하는 게 리스크가 가장 낮아 자연스러운 시작점
— 다만 사용자가 이미 순서를 정했다면 그걸 따를 것. 세 방향 다 아직 설계 확정 전 단계라,
시작 전에 다시 한번 구체적 구현 방식(특히 Python 프로세스 간 통신 방식 — 같은
Flask 프로세스에 넣을지 별도 브릿지로 뺄지)을 사용자와 확인할 것.

**(같은 날 후속 논의, 2026-09-23) 범위 확장 결정 — 법규 검토는 보류, "개인별 투자자문 +
자동매매"까지 포함하기로 함**: 사용자가 "법규 사항은 나중에 검토 후 기능을 분리하면
되니, 캡스톤 목적으로 다양한 기능을 넣고 싶다"고 명시적으로 범위를 넓힘 — 위 3방향 중
2번(신규 고객상품)·3번(개인 자산 허브)을 합친 것에 더 가까운, 고객별 리스크 프로파일에
따라 실제 자동매매까지 걸어주는 "개인별 투자자문" 기능을 추가로 요청함. **규제/겸영
문제는 나중에 별도로 검토해서 기능을 분리하기로 미뤄둔 것이지, 없던 일이 된 게
아님** — 나중에 이 기능을 실제로 손볼 때 다시 꺼내지 말라는 뜻이 아니라, 지금은
캡스톤 데모 구현에 집중하되 이 사실 자체를 잊지 말 것.

이 요청에 맞춰 `auto_upbit`의 실제 코드(`trade_bot.py`, `app.py`)를 받아 기술 검토한
결과:
- **`TradingBot(config_data)`는 이미 멀티인스턴스 가능한 구조** — API 키·티커·전략
  가중치를 전부 생성자 인자로 받고, 포지션/거래횟수 등 상태도 전역이 아니라 인스턴스
  변수(`self.positions`, `self.daily_trade_count` 등)로만 들고 있음. **진짜 병목은
  `app.py`** — `st.session_state.bot`에 봇 하나만 넣고 `time.sleep`+`st.rerun()`으로
  "브라우저 탭이 열려있는 동안만" 도는 1인용 루프라는 점. 고객별 자동매매는 Streamlit
  앱 복제가 아니라, 이 루프를 헤드리스 스케줄러로 빼서 고객별 `TradingBot` 인스턴스를
  순회하면 됨(`blockchain-dental/scripts/premium-scheduler.js`와 같은 패턴을 Python으로).
- **개인별 투자자문**: `STRATEGY_WEIGHTS_BY_COIN`이 이미 코인별 오버라이드를 지원하므로
  "고객 리스크 티어"(안정추구/중립/공격투자 3단계 정도) 차원만 추가하면 됨. 진단은
  `health_risk_tool.py`의 "질문→점수→등급" 패턴 재사용(`crypto_risk_tool.py` 신설).
  신규 챗봇 도구: `assess_crypto_investment_profile`(진단), `get_personal_trading_status`
  (`get_blockchain_dental_status`와 동일한 읽기전용 패턴).
- **자동매매 연동 시 반영 필요**: (1) `auto_upbit` 자체 미해결 버그 #7(재시작 시
  손절/익절가 초기화)이 무인·다중고객 환경에서는 훨씬 위험해지므로 **고객별 포지션 상태
  영속화가 멀티테넌트화보다 선행되어야 함**. (2) 일일 손실 % 서킷브레이커(현재는 횟수
  상한만 있고 손실액 상한 없음). (3) 고객별 킬스위치. (4) 매매 알림은 새 스택 만들지
  말고 기존 `email-service.js`/Slack 웹훅 재사용. (5) 고객 API 키 저장은
  `relay_wallets.json`과 동일한 "데모 전용 평문 저장" 트레이드오프 패턴.
- **레포 구조 제안**: `insurance_agent/`, `blockchain-dental/`처럼 `auto_upbit`도
  캡스톤 안에 `crypto_trading/`으로 복사해 세 번째 컴포넌트로 둘 것.
- **데모 안전장치**: 버그 수정 전까지는 `DRY_RUN`(모의매매) 모드로 먼저 붙이는 걸
  제안 — 파라메트릭 보험 오라클이 처음에 결정론적 시뮬레이션으로 시작했던 것과 같은 방식.

**결정된 시작점 (2026-09-23) — 다음 세션에서 여기부터**: "상태 영속화 + DRY_RUN
스케줄러"부터 진행하기로 확정. **단, 사용자가 두 번 강조한 정확한 요구사항: 계좌/포지션
조회(잔고, 현재가, 평가손익 등)는 실제 업비트 데이터로 동작해야 하고, 오직 실제
주문(매수/매도 체결)만 일어나지 않도록 막을 것** — "조회까지 막는 시뮬레이션"이
아니라 "조회는 진짜, 주문만 억제"라는 뜻이므로 구현 시 헷갈리지 말 것(예:
`pyupbit.Upbit(access, secret)`로 실제 연결·잔고 조회는 그대로 하되,
`buy_market_order`/`sell_market_order` 등 주문 함수 호출부만 DRY_RUN 플래그로
가드해 로그만 남기고 실제 API 호출은 생략하는 방식이 적합해 보임 — 실제 구현 시
`trade_bot.py`에서 주문 함수가 정확히 어디 몇 곳에서 호출되는지부터 확인할 것,
이번 세션엔 위치까지는 확인 안 했음). 이후 순서는: ② 챗봇 투자자문(진단) 도구 →
③ `crypto_trading/` 레포 복사 + 기본 배선. **이번 세션엔 이 중 아무것도 구현하지
않았음 — 순수 검토·계획 기록만 완료한 상태.**

**사업 서사 정리 (2026-09-24)**: 규제 이질성(투자자문업 겸영)은 "지금은 포함해 확장
가능성으로 열어두고, 필요해지면 별도 법인/라이선스로 분리"하는 쪽으로 정리하고, 오히려
"국내 손보사가 아직 진입하지 않은 블루오션"으로 긍정 프레이밍하기로 확정(사용자 결정).
실제로 국내외 보험업계가 최근 스테이블코인 연계 사업으로 확대 중인 흐름(교보생명·EQBR
원화 스테이블코인 보험료 PoC, Ripple×교보생명 파트너십, Aon의 USDC·PYUSD 보험료 결제
PoC — 전부 2026년)과 같은 방향이라는 근거를 `인슈어체인_전략맵.html`(Slide 7 신규 추가)과
`인슈어체인 사업계획서.docx`(신규 섹션 "가상자산·스테이블코인 연계 확장 — 블루오션
신사업")에 반영함. 두 문서 모두 기존 리스크 섹션(자본시장법·VASP 대응)과 모순되지 않도록
"규제 대응은 그대로 적용하되 사업 자체를 막지 않는다"는 톤으로 연결해둠 — docx는
LibreOffice/pandoc이 이 머신에 없어 렌더링 검증을 못 했으므로(기존에 알려진 제약과 동일),
Word로 직접 열어 페이지 배치·표 렌더링을 확인할 것.

**①단계 구현 (2026-09-24) — 상태 영속화 + DRY_RUN 스케줄러**: auto_upbit(`C:\test_auto_upbit`)
코드를 `crypto_trading/`으로 복사(설계 원칙: 대체투자·B2B API 등 기존 5~6종 확장과 동일하게
"기존 인프라 재사용" 계보를 따르되, 이번엔 언어가 Python으로 같아 blockchain_bridge.py류의
subprocess+JSON 브릿지가 아니라 `health_risk_tool.py`류의 직접 파일 접근이 자연스럽다고 판단
— `get_personal_trading_status` 등 챗봇 조회 도구를 붙일 ②단계에서 실제로 이 패턴을 씀).
`config.json`/`Key.txt`/`trade_history.json`은 복사하지 않음(실제 API 키 유출 방지 —
`config.example.json`만 복사, `.gitignore`도 새로 작성).
  - **DRY_RUN 가드**: `trade_bot.py`의 실제 주문 호출은 정확히 4곳(638→713, 702→777,
    1174→1249 매수, 1257→1332, 코드 복사 후 줄번호 이동됨)이었음 — 이 4곳을 전부
    `_place_buy_order`/`_place_sell_order` 헬퍼로 교체하고, `DRY_RUN=True`(기본값,
    `config.example.json`/`DEFAULT_CONFIG`에 추가)면 실제 `pyupbit` 주문 API를 호출하지
    않고 로그만 남기도록 함. **사용자가 두 번 강조한 요구사항대로 잔고·현재가·평가손익
    조회 경로는 전혀 건드리지 않음** — `get_balance`, `_initialize_state_from_upbit`
    등은 그대로 실제 업비트 데이터를 씀.
  - **재시작 시 리스크관리 상태 초기화 버그(auto_upbit CLAUDE.md 🟠 #7) 완화**:
    `stop_loss_price`/`target_price`/`highest_price`/`buy_time` 4개 필드만
    `data/positions_state_<bot_id>.json`(신규, `.gitignore` 대상)에 별도 저장했다가
    `_initialize_state_from_upbit()` 끝에서 복원(`_load_risk_state`) — 단, 실제로 그
    티커를 보유 중일 때만 덮어쓰고, 이미 청산된 티커의 옛 손절가는 되살리지 않음.
    `total_volume`/`average_buy_price`는 원래대로 매번 실제 업비트 잔고에서 복원(변경 없음).
    저장은 `trade_bot.py` 내부 여러 return 지점을 일일이 쫓지 않고, `scheduler.py`가
    매 사이클(60초) 끝에 한 번씩 `bot._save_risk_state()`를 호출하는 방식으로 단순화
    — 최악의 경우도 최근 60초 분만 유실.
  - **`scheduler.py`(신규)**: `app.py`의 Streamlit 루프(브라우저 탭이 열려 있어야만 동작)를
    대체하는 헤드리스 콘솔 루프. `TradingBot.run_once()`를 60초 간격으로 호출, 사이클 중
    예외가 나도 스케줄러 프로세스 자체는 죽지 않고 다음 사이클을 계속 시도(auto_upbit에
    남아있는 미해결 버그들을 이번 단계에서 고치지 않았으므로 이 방어가 특히 중요).
    ⚠️ **Windows cp949 이모지 크래시 대응**: `trade_bot.py`에는 이모지 섞인 `print()`가
    다수 있는데(원본 프로젝트는 Streamlit 안에서 실행돼 문제 없었음), 이 스크립트는 새
    콘솔 프로세스로 직접 뜨므로 `web_app.py`가 이미 겪었던 것과 같은
    `UnicodeEncodeError` 위험이 있음 — 이모지를 일일이 걷어내는 대신 스크립트 최상단에서
    `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`로 프로세스 인코딩 자체를
    바꿔 원천 차단(실제로 이모지 출력 테스트해 정상 동작 확인함).
  - **`insurance_agent/crypto_bridge.py`(신규)**: `blockchain_bridge.py`와 같은 목적
    (psutil로 실제 살아있는 프로세스 확인 → 죽은 것만 재기동하는 idempotent 패턴)을
    `crypto_trading/scheduler.py` 하나에 대해 수행. Hardhat 노드 기동·컨트랙트 배포 같은
    선행 단계가 없어 훨씬 단순함.
  - **검증**: `config.json` 없이(빈 `config.example.json`을 임시로 `config.json`으로 복사)
    `python scheduler.py` 실행 → 업비트 미연결을 정상 감지하고 크래시 없이 깔끔하게 종료하는
    것을 직접 실행해 확인. 실제 API 키로 업비트 연결·실제 조회·DRY_RUN 매수/매도 로그가
    나오는지는 **아직 실제 키로 테스트하지 않음** — 다음 세션에서 실제 Upbit API 키(읽기+거래
    권한, 단 DRY_RUN이 켜져 있으므로 거래 권한이 있어도 실제 주문은 나가지 않음)로 최소 1
    사이클 이상 돌려서 확인할 것.

**②단계 구현 (2026-09-24, 같은 세션에서 이어서 진행) — web_app.py 라우트 연결 + 챗봇 진단 도구**:
  - **`web_app.py`에 `/api/crypto/reserve/start`(POST)·`/api/crypto/reserve/status`(GET)
    라우트 추가** — `/api/blockchain/dental/enroll`·`/status`와 정확히 동일한 패턴.
    `crypto_bridge.py`에도 `blockchain_bridge.start_enrollment_async()`와 동일한
    `_IN_PROGRESS_STATES` 가드 + 백그라운드 스레드 기동 패턴(`start_scheduler_async()`)을
    추가해 맞춤. 단, 이 준비금 운용 봇은 고객이 누르는 "가입 버튼"이 없는 내부 운용
    기능이라 프론트엔드에 트리거 버튼은 아직 안 붙임(관리자가 필요 시 라우트를 직접
    호출하거나, 조회 도구가 스냅샷이 없다고 답하면 관리자가 그때 기동하는 흐름을 상정).
  - **`crypto_trading/scheduler.py`에 상태 스냅샷 저장 추가**: `run_once()`는 티커를
    라운드로빈으로 한 사이클에 하나씩만 처리하므로, 전 종목의 "지금" 잔고·시세를 보려면
    사이클과 별개로 전 종목을 다시 조회해야 함 — `_build_and_save_status_snapshot()`이
    `pyupbit.get_current_price()`(인증 불필요한 순수 조회 API)로 시세를, `bot.get_balance()`로
    잔고를 실제 데이터 그대로 가져와 `data/status_snapshot_<bot_id>.json`에 매 사이클(+시작
    시 1회) 저장. **여기서도 "조회는 실제, 주문만 억제" 원칙을 그대로 지킴.**
  - **`insurance_agent/tools/crypto_reserve_tool.py`(신규) — `get_crypto_reserve_status`**:
    위 스냅샷 파일을 직접 읽는 in-process 도구. `blockchain_tool.py`는 blockchain-dental이
    Node.js 스택이라 subprocess+JSON 브릿지가 필요했지만, crypto_trading은 이미 같은
    Python이라 그 장벽이 없어 `health_risk_tool.py`처럼 파일을 바로 읽는 쪽을 택함(지난
    세션에 "자연스러운 연결" 검토에서 이미 이렇게 정리했던 방향 그대로). 지갑 주소가
    필요 없음(고객 개인 자산이 아니라 회사 준비금 계좌 단일 현황 조회이므로) — 3방향 중
    A(준비금 운용)만 실제로 백엔드가 존재한다는 점을 도구 설명·시스템 프롬프트 양쪽에
    명시. 스냅샷이 5분 이상 오래됐으면 `stale: true` + 경고 문구를 함께 반환해 "스케줄러가
    꺼져 있을 수 있음"을 GPT가 사용자에게 안내하도록 함(`get_blockchain_dental_status`가
    스택 미기동 시 안내하는 것과 같은 의도, 구현 방식만 다름).
  - **`insurance_agent/tools/crypto_risk_tool.py`(신규) — `assess_crypto_investment_profile`**:
    `health_risk_tool.py`(로지스틱 회귀 모델)가 아니라 `health_credit_tool.py`의 단순
    점수제 가중합(질문별 배점 → 합산 → 등급) 패턴을 재사용 — 투자기간·손실감수·투자경험·
    소득안정성 4개 항목을 100점 만점으로 합산해 안정추구형/중립형/공격투자형 3단계로
    분류. **참고용 진단만 제공하고 실제 자동매매에 연결되어 있지 않다는 `important_disclaimer`
    를 도구 결과·시스템 프롬프트 양쪽에 명시** — 3방향 중 B/C(개인별 자동매매)는 아직
    구현되지 않았으므로, 등급만 알려주고 실제로 그렇게 운용 중인 것처럼 오해하게 두면 안 됨.
  - **`agents/orchestrator.py`에 두 도구 등록**: import → `TOOLS` 스키마 2개 추가 → 실행
    디스패치 2개 추가 → 도구 선택 가이드/출처 매핑 표에 반영 → 기존 "블록체인 조회에는
    뉴스 안 붙임" 로직(`used_blockchain_tool` 플래그, 4곳)에 `get_crypto_reserve_status`도
    포함시킴(실시간 데이터 조회라는 성격이 같으므로 — `assess_crypto_investment_profile`은
    진단/상담성 답변이라 이 목록에는 넣지 않음, 뉴스가 붙어도 무방).
  - **⚠️ 작업 중 발견한 별개의 심각한 기존 버그를 같이 수정함**: `tools/gasless_enrollment_tool.py`
    가 `import relay_wallet`(bare)로 되어 있었는데, `relay_wallet.py`는 `tools/` 폴더
    안에 있어서 이 import가 항상 `ModuleNotFoundError`로 실패 — `agents/orchestrator.py`가
    모듈 로드 시점에 이 파일을 import하므로 **오케스트레이터 전체, 즉 챗봇 백엔드 자체가
    아예 뜨지 못하는 상태**였음. `git stash`로 확인한 결과 가스리스 온보딩을 추가한
    **c03dd80 커밋(2026-09-21)부터 계속 이 상태**였던 것으로 보임(그 뒤 커밋들도 같은
    파일을 건드리지 않음). `from tools import relay_wallet`로 수정하고
    `python -c "import web_app"` 로 실제 임포트가 끝까지 성공하는 것과 라우트 27개가
    전부 등록되는 것을 확인함. **다음에 실제로 `python web_app.py`를 띄워서 브라우저로
    한 번 정상 동작을 확인해볼 것** — 이번 세션엔 import 성공까지만 확인했고 실제 서버
    기동·브라우저 클릭 테스트는 안 함.
  - **다음에 이어갈 것**: (1) ~~실제 API 키로 스케줄러 1사이클 이상 실측 검증~~ **완료**,
    (2) ~~실제 챗봇 대화창에서 두 도구 호출 확인~~ **완료(아래 참고)**, (3) auto_upbit
    자체의 미해결 버그(🟠 #6/#8/#9, 특히 #6 "물타기 직후 같은 사이클에 매도 로직 통과
    가능")는 이번 단계에서 손대지 않았으므로 실제 자금 연결 전에는 반드시 재검토, (4) 3방향
    중 B/C(개인별 자동매매)는 여전히 미착수 — `assess_crypto_investment_profile`은
    진단만 하는 상태.

**실제 챗봇 대화 테스트 완료 (2026-09-24, 같은 세션)**: `python web_app.py` 실기동 후
`/api/chat`(Live 모드, 실제 GPT-4o)로 두 질문을 실제로 보내 검증함.
  - "회사 준비금으로 코인 자동매매 하고 있다는데 지금 수익 나고 있어? 실주문도
    나가고 있어?" → GPT가 스스로 `get_crypto_reserve_status`를 호출, DRY_RUN 여부·
    4개 종목(BTC/SOL/XRP/ETH) 손익을 하나도 빠뜨리지 않고 전부 보고, 스냅샷이 5분
    이상 지나 스케줄러가 꺼졌을 수 있다는 경고까지 정확히 포함. 출처표에도
    "업비트 실시간 조회 (준비금 자동매매) ★★★★★"가 정확히 붙었고, 무관한 보험
    뉴스 섹션은 붙지 않음(뉴스스킵 로직 정상 작동).
  - "32살, 코인 투자 경험 좀 있음, 5년 장기, 손실 어느 정도 감수 가능, 월 20만원
    투자 가능 — 나한테 맞는 투자성향 진단해줘" → GPT가 나이·투자기간·경험·투자금을
    자연어에서 정확히 추출해 `assess_crypto_investment_profile` 호출, 78점(공격투자형)
    산출 + 점수 세부내역 투명 공개 + "참고용일 뿐 실제 자동매매 연결 없음" 고지까지
    정확히 포함.
  - 두 테스트 다 첫 시도부터 의도한 대로 동작 — 추가 수정 없이 통과.

**실제 API 키 실측 검증 완료 (2026-09-24, 같은 세션)**: 사용자가 `C:\test_auto_upbit\config.json`
(실제 업비트 키가 든 기존 개인 설정)을 `crypto_trading/config.json`으로 복사해달라고
요청 → 실제로 복사 후 `python scheduler.py`를 실제 키로 두 번(합계 약 3분) 실행해 검증함.
  - **실제 계정 연결 성공** — BTC 0.00611176 / ETH 0.12363554 / XRP 170.2557037 /
    SOL 1.90967854, KRW 43,249원 등 실제 보유 잔고·평단가를 정확히 불러옴.
  - **DRY_RUN=True 정상 작동** — 로그에 `DRY_RUN = True` 명시, 실제 매수/매도 신호가
    관측되는 사이클도 있었지만(RSI/MACD/Supertrend 등 실제 지표 기반) 임계치 미달로
    실제 주문 자체는 없었음(주문이 있었어도 `_place_*_order`가 막았을 것).
  - **재시작 시 리스크관리 상태 복원 버그(auto_upbit 🟠 #7) 수정 실제 검증** — 1차 실행이
    `data/positions_state_default.json`을 남긴 뒤 2차 실행(새 프로세스)에서 4개 종목
    전부 "🔄 리스크관리 상태 복원 완료" 로그와 함께 정상 복원되는 것을 확인.
  - **`get_crypto_reserve_status()` 종단 검증** — 스케줄러가 남긴
    `data/status_snapshot_default.json`(실제 잔고·현재가·평가손익)을 챗봇 도구가 그대로
    읽어 `ok: true, stale: false`로 반환하는 것까지 확인.
  - **⚠️ 검증 중 발견한 `.gitignore` 누락 수정**: `crypto_trading/.gitignore`에
    `positions_state_*.json`만 넣고 `status_snapshot_*.json`을 빠뜨려서, `git add`를
    시뮬레이션(`git add -n`)해보니 **실제 잔고·평가손익이 든 스냅샷 파일이 커밋 대상에
    잡히는 것**을 발견 → 패턴 추가로 수정, 이후 재확인해 두 상태 파일 모두 제외되는 것
    확인함. (API 키만큼 민감하진 않지만 개인 자산 데이터라 공개 저장소에 올라가면 안 됨.)
  - 검증 후 스케줄러 프로세스는 종료했고, `crypto_trading/config.json`은 사용자 요청대로
    로컬에 그대로 남겨둠(`.gitignore` 대상이라 커밋되지 않음, 기존 `auto_upbit`과 동일한
    "로컬 단독 사용 확인됨 → 로테이션 불필요" 정책 그대로 적용).

### ③단계 — auto_upbit 미해결 버그 수정 + 개인별 자동매매(승인 게이트) 구현 (2026-09-24)

PR #2(`claude/crypto-reserve-integration`)에서 이어서, "auto_upbit 미해결 버그 3개
수정"과 "3방향 중 B/C(개인별 자동매매)" 둘 다 같은 세션에서 구현. **사용자가 중간에
"개인별 자동매매는 사용자의 승인으로 변경해달라"고 명시적으로 요구** — 등록만으로는
페이퍼(DRY_RUN) 상태 유지, 실거래는 고객 본인의 별도 명시적 승인이 있어야만 켜지는
구조로 설계함(아래 상세).

**auto_upbit 🟠 #6/#8/#9 수정** (`crypto_trading/trade_bot.py`, `config.py`,
`config.example.json`, 그리고 사용자의 실제 `config.json`까지 3곳 전부):
- **#9 (매수 수량 수수료 미반영)**: `buy_volume = buy_amount_krw / price`를
  `(buy_amount_krw * (1 - FEE_FACTOR)) / price`로 수정. `use_atr_sltp=False`면 기존
  `fee_factor` 지역변수가 아예 정의되지 않는 스코프 문제가 있어 새로 `self.config.get()`
  으로 읽음.
- **#8 (동적 가중치 조정 키 불일치)**: `DYNAMIC_WEIGHT_ADJUSTMENT.trend_strength_multipliers`
  의 `ADX_BUY_SCORE`/`ADX_SELL_SCORE`(존재하지 않는 키, 실제는 `ADX_TREND_SCORE` 하나)와
  `SUPERTREND_BUY_SCORE`(밑줄 없음, 실제는 `SUPER_TREND_BUY_SCORE`)를 실제 cfg_w 키
  이름으로 수정. `EMA_TREND_SCORE`는 애초에 cfg_w가 아니라 `self.config` 최상위의
  `EMA_TREND_SCORE_WEIGHT`라는 별개 메커니즘이라 조정 불가능한 키였으므로 제거(이걸
  실제로 동적 조정하려면 `_apply_dynamic_weight_adjustments` 자체를 확장하는 별도
  작업 필요 — 지금은 안 함). **사용자의 실제 운용 중인 `config.json`도 같은 버그를
  갖고 있어서 API 키 등 나머지는 그대로 두고 이 섹션만 패치**(파이썬 json 로드/수정/
  저장, 값 노출 없이).
- **#6 (물타기 직후 같은 사이클 매도 통과)**: 매수 실행 블록 끝에 `return`을 추가해
  같은 `run_once()` 호출 안에서 "5-2. 점수 기반 매도" 섹션으로 넘어가지 못하게 함.
  원인은 두 가지였음: (1) 물타기(추가 매수)는 `self.positions[ticker]`를 새 dict로
  안 바꾸고 그대로 mutate하는데, `buy_time`만 갱신 안 해서 `MIN_HOLD_HOURS`/
  `BUY_PROTECTION_HOURS` 보호기간이 무력화됨. (2) 매도가 실제로 체결되면 방금 만든
  매수 `trade_result`가 매도 `trade_result`로 덮어써져 매수 체결 기록이 거래내역에서
  사라짐. `return`으로 원천 차단 — 다음 라운드로빈 주기(다른 티커들 처리 후 최대
  수 분 뒤)에 최신 상태로 정상적인 매도 판단을 받으므로 실질적 손실은 없음.
- **실행 검증**: 세 수정 다 반영한 상태로 실제 API 키로 스케줄러를 다시 돌려 크래시
  없음을 확인(수정 전 마지막 검증과 동일한 실계정으로 재확인).

**개인별 자동매매 구현 — 등록/승인 분리**:
- **`crypto_trading/config.py`에 `RISK_TIER_PRESETS`/`DEFAULT_RISK_TIER` 신규** —
  `insurance_agent/tools/crypto_risk_tool.py`의 3단계 등급과 반드시 같은 값을
  유지해야 함(두 프로젝트 폴더가 별도 프로세스라 import 공유 불가 — 값 자체를
  중복 정의, 파일 양쪽에 "같이 고칠 것" 주석 남김).
- **⚠️ 멀티테넌트 도입 전 발견한 별개의 심각한 버그를 먼저 고침**: `trade_bot.py`의
  `run_once()`가 매번 무조건 `config.load_config()`(전역 `config.json` 하나만 읽는
  모듈 싱글톤 캐시)로 `self.config`를 통째로 교체하고 있었음 — 이대로 개인별 봇을
  여러 개 띄우면 첫 `run_once()` 호출 즉시 **모든 개인별 봇의 API 키·티커·DRY_RUN이
  회사 준비금 봇의 config.json 값으로 조용히 덮어써지는** 심각한 사고가 날 뻔했음.
  `if self.bot_id == "default":` 가드를 추가해 이 재로드를 회사 준비금 봇 하나로만
  제한(기존 "default" 하나만 있던 시절 동작은 완전히 그대로 유지).
- **`crypto_trading/scheduler.py` 멀티테넌트화**: 매 사이클 `data/personal_bots.json`을
  다시 읽어(재시작 없이 신규 등록·승인 변경 즉시 반영) 등록된 개인별 봇마다
  `TradingBot` 인스턴스를 만들고(최초 1회만 연결, 이후엔 캐시 재사용), 승인 플래그만
  매 사이클 최신값으로 덮어씀. 개인별 config는 `copy.deepcopy(DEFAULT_CONFIG)` 기반
  (config.py 자체에 이미 기록돼 있던 "얕은 복사 시 중첩 dict 오염 가능" 이슈가 여러
  봇을 동시에 만드는 지금 처음으로 실제 위험이 되므로 깊은 복사로 회피). 한 봇의
  예외/정지 조건이 다른 봇이나 회사 준비금 봇에 전혀 영향 없음(각각 독립적으로
  try/except, 정지되면 그 봇만 목록에서 제거).
- **안전장치 — 승인 분리** (사용자 요구사항): `insurance_agent/crypto_bridge.py`의
  `register_personal_bot()`은 항상 `approved: false`로 시작/리셋. `approved: true`로
  바꿀 수 있는 함수는 `approve_personal_bot()` 하나뿐이고, 이건 챗봇 도구가 아니라
  `web_app.py`의 `/api/crypto/personal/approve` 라우트(고객 본인의 명시적 버튼 클릭 +
  체크박스 확인 + `confirm: true` 필수)에서만 호출됨. **`agents/orchestrator.py`의
  `TOOLS`에는 승인을 켜는 도구를 절대 추가하지 않음** — 대화만으로 실거래가 켜지는
  경로 자체를 없앰. `/api/crypto/personal/revoke`로 언제든 다시 페이퍼로 되돌릴 수
  있음(승인 취소는 confirm 불필요, 안전한 방향이므로).
- **신규 라우트 4개**: `/api/crypto/personal/register`(POST), `/approve`(POST,
  confirm 필수), `/revoke`(POST), `/status`(GET) — `wallet_address`와 동일하게
  `sessions[sid]` in-memory 딕셔너리에 `crypto_personal_bot_id`를 저장하는 패턴
  재사용(Flask 쿠키 세션이 아니라 이 앱 자체의 클라이언트 생성 `SESSION_ID` 기준).
- **신규 챗봇 도구 `get_personal_trading_status`**: 새 함수를 만들지 않고 기존
  `get_crypto_reserve_status(bot_id=...)`를 세션에 등록된 개인 bot_id로 그대로 호출 —
  스냅샷 형식이 봇 종류와 무관하게 동일해서 가능했음(애초에 `get_crypto_reserve_status`
  를 설계할 때 `bot_id`를 매개변수로 열어둔 덕). `assess_crypto_investment_profile`의
  안내 문구도 "아직 준비 중"에서 "화면 패널에서 직접 등록 + 별도 승인 필요"로 갱신.
- **프론트엔드**: 기존 "⛓️ 블록체인 실시간 조회" `<details>` 패널과 동일한 스타일로
  "🪙 개인별 가상자산 자동매매" 패널 신규 — API 키 입력(Secret은 password 타입) +
  리스크 등급 선택 + 등록 버튼(페이퍼 모드로만 등록됨을 명시) + **별도로 분리된**
  체크박스("실제 제 돈으로 자동 주문이 나갈 수 있음을 이해했습니다") + 빨간색
  "⚠️ 실거래 승인" 버튼 + "승인 취소" 버튼.
- **`data/personal_bots.json`을 `.gitignore`에 추가** — 고객 API 키가 평문으로 들어감
  (`relay_wallets.json`/`partner_api_keys.json`과 동일한 "데모 전용 평문 저장" 트레이드오프).
- **실제 검증**: 실제 Flask 서버로 등록 → 승인거부(confirm 없이, 정상 실패) → 승인
  (confirm=true, 성공) → 상태 조회(approved:true 반영) → 취소(approved:false로 복귀)
  전체 라이프사이클을 curl로 실행해 확인. 실제 챗봇 대화로 "내 개인 자동매매 현황
  알려줘" → `get_personal_trading_status`가 세션의 bot_id를 정확히 resolve해 "스케줄러가
  아직 이 봇을 처리하지 않았다"를 정확히 답변하는 것도 확인. 더미(가짜) API 키로
  등록한 개인별 봇을 스케줄러가 실제로 집어 들어(hot-reload) 독립된 인스턴스로
  처리하는 것도 실행 로그로 확인 — 가짜 키라 업비트 인증은 실패했지만(RemainingReqParsingError,
  trade_bot.py의 기존 예외처리로 정상 흡수) **회사 준비금 봇의 실제 잔고/설정에는
  전혀 영향이 없었음**(멀티테넌트 격리, 그리고 위 config 공유 버그 수정이 실제로
  작동함을 함께 증명). 테스트에 쓴 더미 등록 정보는 검증 후 삭제함.
- **아직 안 한 것**: 실제 두 번째 업비트 계정으로 개인별 봇의 진짜 승인→실거래
  전체 경로를 끝까지 테스트하지 않음(실계좌가 하나뿐이라 더미 키로 격리성만
  검증).
- **리스크 등급 재등록 시 스케줄러 미갱신 버그 수정** (2026-09-24, 같은 날 후속):
  위에서 "아직 안 한 것"으로 남겨뒀던 항목 — 등급 변경 시 이미 떠 있는 봇
  인스턴스의 TICKERS/BUY_AMOUNT_KRW가 최초 연결 시점 값으로 고정되던 문제.
  `scheduler.py`에 `bot_risk_tiers`(bot_id→마지막 생성 시점 등급) 추적을 추가해,
  레지스트리의 risk_tier가 그 값과 다르면 해당 bot_id의 `TradingBot` 인스턴스를
  버리고 새 설정으로 재생성하도록 수정(`TradingBot.__init__`이 실제 업비트 잔고 +
  저장된 리스크 상태 파일에서 포지션을 그대로 복원하므로 재생성해도 손절가/포지션
  유실 없음 — daily_trade_count만 0으로 리셋되는데 등급 변경은 드문 수동 이벤트라
  무해). 더미 API 키로 등록한 봇의 등급을 안정추구형→공격투자형으로 바꿔 실제
  스케줄러를 돌려 다음 사이클에 TICKERS가 2개→4개로 갱신되는 것을 로그로 확인,
  회사 준비금 봇 동작에는 영향 없음도 함께 확인.

### ④단계 — 매수/매도 Slack 승인 플로우 (2026-09-24)

사용자 요청: "자동 매매를 진행하고, 매수 매도 타이밍에 나에게 슬랙으로 묻고, 슬랙에서
승인하면 매매가 진행되도록 수정해줘". ③단계까지의 "등록 시 항상 페이퍼, 별도 승인
버튼으로만 실거래 on/off"라는 **큰 스위치** 위에, 이번엔 **매수/매도 신호가 뜰 때마다
매번** Slack으로 승인을 구하는 **개별 거래 단위** 게이트를 추가함 — 두 안전장치는
서로 배타적이지 않고 겹쳐서 적용됨(둘 다 통과해야 실제 체결).

**아키텍처**: crypto_trading(Python, 요청 생성)과 insurance_agent(Flask, 버튼 클릭
수신)가 서로 다른 프로세스라 `data/pending_trades.json` 파일을 매개로 통신 —
`personal_bots.json`과 동일한 패턴.
- `crypto_trading/slack_notify.py`(신규): `request_trade_approval()`이 pending
  레코드를 저장하고 Slack Block Kit 버튼 메시지(✅ 승인 / ❌ 거절, `value`에
  `<bot_id>:<ticker>` 키)를 `SLACK_WEBHOOK_URL`로 전송. `get_pending_for_ticker()`는
  만료 시각을 넘긴 pending을 "expired"로 승격해 반환.
- `trade_bot.py`: `_place_buy_order`/`_place_sell_order`가 이제 **bool을 반환** —
  DRY_RUN이면 True(기존과 동일), `SLACK_APPROVAL_REQUIRED=True`(기본값) +
  DRY_RUN=False면 새 요청만 만들고 False 반환(아직 미체결). 호출부(매수 블록 1곳,
  매도 블록 3곳) 전부 반환값을 확인해 False면 포지션 갱신 없이 그대로 반환하도록 수정.
  **승인 결과 반영은 이 반환값 체크가 아니라 `run_once()` 최상단의 별도 블록**이
  담당 — 매수/분석매도 신호는 `is_new_candle`(캔들 경계, 길게는 몇 시간)에서만
  재평가되는데, 승인 확인을 그 안에 두면 방금 Slack에서 눌러도 반영이 다음 새
  캔들까지 늦어질 수 있어서, candle 여부와 무관하게 그 티커의 라운드로빈 순번마다
  (최대 [티커 개수]×60초 간격) 확인하도록 위치를 분리함. 승인되면 `_apply_approved_trade()`
  (신규 메서드, 체결 시점 현재가로 재조회해 포지션 반영 — 신호 탐지 시점 인라인
  로직과는 별도 경로)가 실행, 거절/만료면 조용히 취소하고 Slack에 결과를 알림.
- `insurance_agent/web_app.py`의 `/api/slack/interactive`(신규): Slack Interactivity
  콜백 수신(`_verify_slack_signature` 재사용, 기존 `/api/slack/commands`와 서명
  검증 공유). `crypto_bridge.resolve_pending_trade()`로 결정만 기록하고(3초 응답
  제한 안에 끝나야 함) 실제 체결은 scheduler.py가 다음 사이클에 처리 — `response_url`로
  원본 메시지를 결과 텍스트로 교체(버튼 중복 클릭 방지).
- 스냅샷(`scheduler.py`)에 `slack_approval_required`, 종목별 `pending_slack_approval`
  필드 추가 — 챗봇이 "지금 승인 대기 중"을 실시간으로 답할 수 있음(orchestrator.py
  가이드도 갱신).
- **설정**: `crypto_trading/config.py`에 `SLACK_APPROVAL_REQUIRED`(기본 True),
  `SLACK_WEBHOOK_URL`(기본 ""), `SLACK_APPROVAL_TIMEOUT_SEC`(기본 600초=10분) 추가.
  **`SLACK_WEBHOOK_URL`이 비어 있거나 Slack App의 Interactivity가 설정 안 돼 있어도
  안전한 방향으로만 실패한다** — 요청이 콘솔 로그+pending_trades.json에만 남고
  결국 타임아웃으로 자동 취소될 뿐, "승인 없이 그냥 체결"되는 경로는 존재하지 않음.
  `data/pending_trades.json`은 거래 세부내역이 담겨 `.gitignore` 추가.

**실제 반영된 설정**: `crypto_trading/config.json`(사용자의 실제 준비금 봇 설정)의
`SLACK_WEBHOOK_URL`을 `blockchain-dental/.env`의 기존 실제 웹훅(이미 검증되어
동작 중인 값)으로 채움 — 새 Slack App을 만들 필요 없이 그대로 재사용. `SLACK_APPROVAL_REQUIRED`
/`SLACK_APPROVAL_TIMEOUT_SEC`도 기본값으로 채움.

**⚠️ 하지 않은 것 — Claude Code 자체 안전장치가 차단함**: `config.json`의
`DRY_RUN`을 `False`로 바꾸는 시도는 "Claude Code auto mode classifier"가 위험한
작업으로 판단해 차단함(승인 사유 미공개). 다른 도구/우회 방법을 시도하지 않고
그대로 받아들임 — **사용자가 직접 `crypto_trading/config.json`의 `"DRY_RUN": true`를
`false`로 바꿔야 실제로 이 기능이 켜진다**(한 줄 수정). 이 자체가 안전장치로도
적절해 보임 — 실거래 on/off는 사람이 마지막에 직접 눌러야 하는 스위치로 남기는 게
맞다고 판단, 다시 시도하지 않기로 함.

**검증**: 실제 `config.json`을 전혀 건드리지 않는 격리된 테스트로 검증 —
(1) 메모리상의 가짜 config(`DRY_RUN=False`, `SLACK_APPROVAL_REQUIRED=True`,
`upbit=None`)로 `_place_buy_order`를 직접 호출해 pending 요청 생성 + `upbit` 호출
없이 False 반환 확인. (2) 더미 API 키로 만든 실제 `TradingBot` 인스턴스에 pending
레코드를 직접 심고 `run_once()`를 실행해, 최상단 분기가 정확히 "Slack 승인 대기
중" 메시지로 조기 반환하는 것을 실제 함수 호출 경로로 확인(신호 재평가·추가 API
호출 없음). 실제 Slack 메시지 왕복(버튼 클릭 → `/api/slack/interactive` → 체결)은
Interactivity Request URL이 아직 등록되지 않아 이번 세션엔 끝까지 확인 못함.

**다음에 이어갈 것**: (1) 사용자가 직접 `config.json`의 `DRY_RUN`을 `false`로
변경, (2) Slack App에서 Interactivity & Shortcuts → Request URL을
`https://<공인주소>/api/slack/interactive`로 등록(ngrok 등 외부 터널링 필요,
`/api/slack/commands`와 동일 앱 재사용 가능) + `.env`의 `SLACK_SIGNING_SECRET`을
placeholder(`your_slack_signing_secret_here`)에서 실제 값으로 교체(**아직 실제
값이 채워지지 않은 상태를 이번에 확인함** — 이게 안 되어 있으면 슬래시 커맨드도
승인 버튼도 둘 다 서명 검증에서 막힘), (3) 실제 매수/매도 신호가 뜰 때 Slack
메시지가 정말 오는지, 버튼을 눌렀을 때 다음 사이클에 실제 체결되는지 실전 확인.

### ⑤단계 — UI 버그 2건 수정 + ngrok 정상화 (2026-09-24)

사용자가 실제 화면 스크린샷 2장으로 신고:
1. 가상자산 준비금 현황 표에 보험 상품용 "비교하기 →" 버튼이 잘못 붙어 있음.
2. 개인별 자동매매 등록 패널의 Access Key 입력칸이 평문(`type="text"`)으로 노출됨.

**버그 2 (Access Key 노출)**: `type="text"` → `type="password"`로 변경, Secret Key와
함께 `autocomplete="off"` 추가, 등록 성공 시 두 필드 모두 비우도록 수정. 단순 수정.

**버그 1 (비교하기 버튼 오표시) — 두 번 고쳐야 했음, 근본 원인이 처음 생각과 달랐음**:
- **1차 시도(실패)**: `addLinksToTables()`(JS)가 모든 `<table>`에 무조건 버튼을 붙이는데,
  표 헤더에 "Ticker"가 있거나 셀에 "KRW-BTC" 패턴이 있으면 제외하도록 추가함. **사용자가
  재신고** — 헤더가 "티커"(한글)로, 티커값도 "BTC"(KRW- 접두사 없이)로 나온 경우라
  두 조건 다 안 걸림.
- **2차 시도(부분 개선, 결국 폐기)**: 헤더 부분 문자열 "평가손익"/"Ticker"/"티커" +
  메시지 전체에서 "DRY_RUN" 검색으로 강화. 검증 중 GPT가 헤더를 "종목"으로, 상태
  표현을 "dry_run: true"(소문자)나 "페이퍼(모의)"로, 심지어 나중엔 "드라이 런(dry_run)"
  으로 매번 다르게 쓴다는 걸 실측으로 확인 — **문구/헤더 매칭으로는 근본적으로 안정적일
  수 없다는 결론**.
- **최종 해결(근본 수정)**: 클라이언트에서 렌더링된 텍스트를 보고 추측하는 대신, **서버가
  실제로 어떤 도구를 호출했는지**(확정적 사실)를 그대로 내려주는 방식으로 전환.
  - `agents/orchestrator.py`: `InsuranceChatbot.__init__`에
    `self.last_response_used_crypto_tool` 신규(wallet_address와 동일한 인스턴스
    속성 패턴). `chat()`은 return 직전에, `stream_chat()`은 `done` 이벤트에
    `used_crypto_tool` 필드로 실어(+ 인스턴스 속성도 같이 갱신) 기존
    `used_blockchain_tool`(뉴스 섹션 스킵용으로 이미 추적하던 값 — get_blockchain_dental/
    altinvest_status·get_crypto_reserve_status·get_personal_trading_status 호출 여부)를
    그대로 재사용.
  - `web_app.py`: `addLinksToTables(htmlStr, skip)`에 두 번째 인자 추가 —
    `skip===true`면 표 파싱 자체를 안 하고 즉시 반환. 기존의 "평가손익/Ticker/티커/
    DRY_RUN 텍스트 매칭" 코드는 전부 제거(더 이상 필요 없고, 오탐 위험만 남기므로).
    `/api/chat/stream`을 실제로 소비하는 두 스트리밍 핸들러(메인 챗봇 탭 + 다른 탭이
    공유하는 동일 코드, 두 곳 다 완전히 동일한 코드라 `sed`로 동시 수정) 둘 다
    `event.used_crypto_tool`을 그대로 넘기도록 수정. **`/api/chat`(비스트리밍 JSON)도
    같은 필드를 추가했지만, 확인해보니 실제 웹 프론트엔드는 이 라우트를 전혀 호출하지
    않고 항상 `/api/chat/stream`(SSE)만 씀** — API 호환성 차원에서만 남겨둠. 신용점수/
    건강위험 포트폴리오 탭의 `addLinksToTables()` 호출 2곳은 크립토와 무관해 그대로 둠
    (`skip` 인자 없이 호출 = 항상 기존 버튼 로직 적용, 하위호환).
  - **실측 검증**: 실제 서버로 크립토 질문(→ `used_crypto_tool: true`, GPT가 이번엔
    "드라이 런(dry_run)"이라고 또 다르게 표현 — 그래도 플래그는 정확) + 일반 보험
    질문(→ `used_crypto_tool: false`, 기존 비교/가입 버튼 로직 영향 없음) 둘 다
    SSE 원시 응답을 직접 파싱해 확인함.
  - **교훈**: LLM이 자연어로 매번 표현을 바꿀 수 있는 출력(헤더 문구, 상태 설명 문구
    등)을 클라이언트가 문자열 매칭으로 판별하려는 시도는 근본적으로 깨지기 쉽다.
    이미 서버가 알고 있는 확정적 사실(이번 턴에 어떤 도구를 호출했는가)이 있다면,
    그걸 응답에 실어 내려주는 쪽이 항상 더 안정적 — 앞으로 비슷한 "GPT 응답 내용에
    따라 프론트엔드 동작을 바꿔야 하는" 케이스가 생기면 이 패턴을 먼저 고려할 것.

**ngrok 인프라 문제 발견 및 해결**: winget으로 설치된 ngrok(`Ngrok.Ngrok` 패키지)이
버전 불일치 상태로 깨져 있었음(`ngrok.exe`가 `.ngrok.exe.old`로 이름만 바뀌고 새
버전이 제자리에 안 들어옴 — winget 자체는 여전히 3.3.1로 인식하는데, 실제로는 ngrok
자체 업데이터가 3.39.11까지 올렸다가 이후 뭔가에 의해 중간에 끊긴 것으로 추정).
3.3.1은 계정의 최소 요구 버전(3.20.0) 미달로 인증 자체가 거부됨(`ERR_NGROK_121`).
`%LOCALAPPDATA%\ngrok_bin\ngrok.exe`에 최신 버전을 직접 받아 해결 — **앞으로 ngrok
관련 문제가 또 생기면 winget 경로 말고 이 경로의 바이너리를 우선 확인할 것**.
다행히 **ngrok 계정에 고정 무료 정적 도메인이 배정되어 있어**(`yarn-thievish-severity.ngrok-free.dev`),
`ngrok http 5000`을 옵션 없이 실행해도 매번 같은 주소가 나옴 — 재부팅 후 다시 켜도
주소가 안 바뀌는 것까지 이번에 두 번 재현해 확인함(단, PC가 꺼져 있거나 두 프로세스
—`python web_app.py`, `ngrok http 5000`—가 안 떠 있으면 당연히 응답 안 함; 이 자체가
24/7 클라우드 호스팅은 아니라는 뜻).

**다음에 이어갈 것**: 사용자에게 `web_app.py` + `ngrok`을 한 번에 띄우는 배치파일을
만들어주기로 제안함(다음 세션에서 이어갈 것, 아직 안 만듦).

### ⑥단계 — 파라메트릭 자동지급 Slack 알림 누락 수정 (2026-09-24)

사용자 질문("파라메트릭 보장은 블록체인에서 구동되는지, 챗봇으로 빼야 하는 건
아닌지 검토")에서 시작한 검토 → 실행 로직(오라클 패턴, 스마트컨트랙트)은 정상
설계이고 옮길 필요 없음. 대신 검토 중 실제 알림 경로에 구멍을 발견해 수정함.

**발견**: `frontend/app.js`의 `paramCtx.on("CoverageResolved", ...)` 리스너만
지급/만료 알림(이메일)을 보내고 있었음 — **브라우저 탭이 열려서 이 리스너가
살아있을 때만** 알림이 감. `maturity-watcher.js`(만기 알림)는 백엔드 스크립트가
직접 `postToSlack()`을 호출해 브라우저 없이도 항상 알리는 것과 대조적. 더 파보니
`scripts/slack-notifier.js`("블록체인 전 메뉴 행위" 공용 Slack 알림 서비스)의
컨트랙트 목록에 `ParametricInsurance`가 애초에 등록된 적이 없었음(AltInvestmentFund
추가 때도 헤더 주석 갱신을 빠뜨렸던 것과 같은 종류의 "새 컨트랙트 추가 시 이 파일에
등록하는 걸 잊음" 패턴).

**수정**: `slack-notifier.js`에 `PARAMETRIC_ABI`(CoveragePurchased/CoverageResolved)
추가, `targetDefs`에 USDC/KRW ParametricInsurance 등록, `CoverageResolved`의
status(1=Triggered/2=Expired)에 따라 아이콘·제목을 런타임에 다시 고르는 로직 추가
(`InterestAccrued`가 ReserveFund/AltInvestmentFund 구분에 쓰던 것과 동일 패턴).
헤더 주석의 컨트랙트 목록도 실제와 맞게 갱신(AltInvestmentFund도 마침 빠져있었음).

**이메일 알림은 그대로 브라우저 의존적** — `rememberCertEmail`/`getCertEmail`이
`localStorage`에만 지갑주소→이메일 매핑을 저장하는 구조라(서버 쪽엔 이 매핑이
전혀 없음), 백엔드 스크립트가 고객 이메일을 알 방법이 없음. Slack(관리자용 단일
채널)은 이번에 고쳤지만, "브라우저 없이도 고객에게 이메일이 가게" 하려면 이메일
저장 자체를 서버 사이드(파일/DB)로 옮기는 별도 설계 변경이 필요함 — 이번 범위
밖으로 남겨둠.

**실제 검증**: 실행 중인 `slack-notifier.js`를 재기동해 반영 확인
(9개 컨트랙트로 등록 개수 증가, 기존 7개 → USDC/KRW 파라메트릭 2개 추가) →
Hardhat Account #1로 폭염특보 상품(threshold=3) 커버리지를 실제로 구매하고,
오라클 키로 `resolveCoverage(coverageId, 1003)`을 직접 호출해 강제 트리거 →
`slack-notifier.js` 로그에 "🌦️ 파라메트릭 커버리지 구매"와 "🎯 파라메트릭
자동지급(트리거) — 관측값 1003, 지급액 $150.00"가 정확히 찍히는 것을 브라우저를
전혀 열지 않은 상태로 확인. 실제 Slack 웹훅이 설정돼 있어 실제 채널로도 전송됨.
테스트에 쓴 1회성 검증 스크립트는 커밋하지 않고 삭제함(체인에는 테스트 커버리지
#4 기록이 남아있음 — 실제 자금 영향 없는 로컬 테스트넷이라 문제 없음).

**같은 종류의 다른 잠재 갭 → 후속 세션에서 마저 수정함**: `ReinsurancePool`도
`slack-notifier.js`에 등록되어 있지 않아(`Deposited`/`Withdrawn`/`ClaimDrawUsed`
이벤트가 브라우저 리스너에만 의존) 이번엔 손 안 대고 남겨뒀던 항목 — 다음 세션
(⑦단계)에서 같은 패턴으로 마저 등록함.

### ⑦단계 — 재보험풀 Slack 알림 등록 + 개인별 봇 등급 재등록 갱신 버그 + 모바일 탭바 레이아웃 버그 (2026-09-24)

- **재보험풀(ReinsurancePool) Slack 알림 등록**: 바로 위에서 남겨뒀던 갭을 마저
  처리 — `slack-notifier.js`에 `REINSURANCE_ABI`(Deposited/Withdrawn/ClaimDrawUsed)
  + targetDefs(USDC/KRW) 등록. ⚠️ `Withdrawn`이 `AltInvestmentFund`와 이벤트
  이름이 겹침(인자 구조가 다름: 재보험풀은 investor/shareAmount/amountPaid/newShares,
  대체투자는 investor/fundId/amount/newPrincipal) — `args.fundId` 존재 여부로
  런타임에 구분(`InterestAccrued`를 ReserveFund/AltInvestmentFund로 구분하던
  것과 동일 패턴). 로컬 체인에 배포 후 예치/청구인출/인출 3개 이벤트를 실제로
  발생시켜 메시지 포맷과 Withdrawn 이름 충돌 분류가 정확한 것을 로그로 확인.
- **개인별 자동매매 리스크 등급 재등록 시 스케줄러 미갱신 버그 수정**: ③단계에서
  "아직 안 한 것"으로 남겨뒀던 항목. `scheduler.py`가 등급 변경을 감지하면(레지스트리의
  risk_tier ≠ 마지막 생성 시점 등급) 해당 bot_id의 `TradingBot` 인스턴스를 새 설정으로
  재생성하도록 수정(`__init__`이 실제 업비트 잔고+저장된 리스크 상태에서 포지션을
  그대로 복원하므로 재생성해도 유실 없음). 더미 API 키로 안정추구형→공격투자형 전환을
  실제 스케줄러로 돌려 TICKERS가 2개→4개로 갱신되는 것, 회사 준비금 봇에는 영향
  없는 것을 로그로 확인.
- **모바일에서 탭바 스와이프 시 전체 페이지가 밀리던 버그**: 사용자가 모바일
  스크린샷 2장으로 신고 — 탭바(보험 상담/신용점수/건강위험/가상 시나리오/DIOBIO
  5개)를 옆으로 스와이프하면 탭바만이 아니라 채팅 화면 전체가 함께 밀려나며 빈
  화면이 드러남. 원인: `.tab-nav`가 `white-space:nowrap` 탭 5개 때문에 뷰포트보다
  넓어지는데 `overflow-x` 제약이 없어 오버플로우가 `body` 전체로 번짐(`body`에도
  `overflow-x:hidden`이 없었음). `.tab-nav`에 `overflow-x:auto`를 줘서 탭바 자체의
  스크롤 영역으로 가두고, `body`에도 `overflow-x:hidden`을 안전장치로 추가해
  같은 종류의 오버플로우가 페이지 다른 곳에서 재발해도 전체 페이지가 끌려가지
  않도록 함. 헤드리스 Chrome(CDP)으로 390px 폭에서 실측 — 수정 후 body/html
  scrollWidth가 정확히 뷰포트 폭과 같아지고 오버플로우가 tab-nav 자체에만 남는
  것을 확인. **모바일 반응형 버그는 데스크톱 브라우저 창 크기 조절만으로는
  재현이 안 될 수 있으니, 좁은 뷰포트에서 실측(헤드리스 Chrome CDP 등)할 것**
  — 기존 CORS 교훈("반드시 실제 브라우저에서 확인")과 같은 종류의 함정.

### ⑧단계 — 씬파일러 신용보완 심사 Jev(TypeSafe AI) 시범 전환 PoC (2026-09-25, 진행 중 — API 키 대기)

사용자 요청: "씬파일러 신용보완 심사만 Jev로 시범 전환해서 비교해달라, 롤백 가능하게,
git엔 반영해달라 할 때만 반영". **Jev는 실제로 존재하는 서비스** — TypeSafe AI
(InstructGPT 공저자 창업, $40M 펀딩)가 2026-09-21 정식 공개한 "System One" 모델. 일반
LLM처럼 텍스트를 생성하지 않고 "상태(state) + 타입 정해진 질문"에 확률·신뢰도가 붙은
구조화된 값(Noul=예/아니오 확률, Choice=선택지 분포, Score=등급 확률)을 돌려준다
(`POST /v1/systemone`, $0.042/백만 입력토큰, 출력 무료).

**중요한 정정**: 대상 함수 `assess_flexible_payment_eligibility`(시나리오 17,
`insurance_agent/tools/health_credit_tool.py`)는 애초에 GPT 판단이 아니라 **순수
Python 임계값 규칙 로직**이었음 — 그래서 이 PoC는 "GPT vs Jev"가 아니라 "결정론적
규칙 vs Jev의 확률적 판단" 비교.

**구현 (완전히 격리, 롤백 = 파일 2개 삭제)**:
- `insurance_agent/tools/jev_flexible_payment_poc.py` — Jev 호출 래퍼. `typesafe-sdk`
  대신 순수 `requests`로 raw HTTP 호출(신규 SDK라 응답 객체 구조가 문서로 불확실했던
  반면 raw JSON 스키마는 Vercel 공식 문서로 필드명까지 확정 확인됨 — 추가 의존성 불필요).
  `AI_GATEWAY_API_KEY`(Vercel AI Gateway 경유) 우선, 없으면 `TYPESAFE_API_KEY`(TypeSafe
  직접) 폴백.
- `insurance_agent/scripts/poc_jev_thin_filer_compare.py` — 7개 경계 케이스(양호/
  씬파일러/저신용/저소득/복합/신용점수 600·소득 200만원 경계값)로 기존 로직과 Jev를
  나란히 비교하는 1회성 스크립트. Windows cp949 콘솔 대응으로 `sys.stdout.reconfigure`
  적용(crypto_trading/scheduler.py와 동일 패턴).
- **둘 다 `agents/orchestrator.py`의 TOOLS/UNDERWRITING_TOOLS 어디에도 등록 안 함** —
  실행해도 실제 챗봇 동작에 전혀 영향 없음. **git에는 의도적으로 아직 추가 안 함**
  (`git status`에 untracked로만 존재) — 사용자가 "반영해줘"라고 말할 때까지 커밋 금지.

**현재 막힌 지점 — API 키**:
- TypeSafe 직접가입(`console.typesafe.ai`)이 **2026-09-22부터 신규가입 일시중단**
  (수요 폭주로 인한 회사 자체 정책 — 서비스 장애 아님, `status.typesafe.ai`는 정상으로
  나옴). 2026-09-25 시점까지 재개 여부 미확인 — 매번 직접 `console.typesafe.ai/login`
  으로 확인 필요.
- Vercel AI Gateway 경유(`AI_GATEWAY_API_KEY`, 이미 `.env`에 등록됨)는 **카드 미등록
  시 403 `customer_verification_required`** 발생 — 사용자가 카드를 등록했다고 했는데도
  재시도 결과 여전히 같은 에러. Vercel 커뮤니티 확인 결과 가장 흔한 원인은 **API 키가
  발급된 팀(team)과 카드가 등록된 팀이 다른 경우**(Vercel은 개인/조직 계정마다 별도
  팀이고 카드는 팀별 등록) — 반영에 몇 분 걸릴 수도 있음. 무료 자체는 맞음(팀당 월 $5
  무료 크레딧, 카드는 그 크레딧을 "잠금 해제"하는 본인확인 용도 — 크레딧을 별도로
  "구매"하지 않는 한 실제 청구 없음).

**다음 세션에서 이어갈 때**:
1. 사용자에게 Vercel 쪽 팀 일치 여부 확인됐는지, 또는 TypeSafe 직접가입이 열렸는지
   먼저 물어볼 것.
2. 키가 실제로 동작하면 `cd insurance_agent && python scripts/poc_jev_thin_filer_compare.py`
   재실행 → 비교 표 결과를 사용자에게 보고.
3. 사용자가 결과 보고 "반영해줘"라고 명시적으로 말하기 전까지는 git add/commit 하지
   말 것(이미 한 번 명시적으로 확인된 지시).
4. 결과가 나오면, `assess_flexible_payment_eligibility_jev()`의 응답 파싱(`answers[...]`
   raw dict 접근)이 실제 라이브 응답에서도 그대로 맞는지 먼저 확인 — 지금까지는 403
   에러만 받아봤고 실제 200 성공 응답은 아직 한 번도 못 봤음.

### ⑨단계 — "보험 리밸런싱" 탭 신설 (2026-10-18, 커밋 557ca7f, 브랜치 claude/crypto-reserve-integration)

사용자 요청: 건강위험 포트폴리오 옆에, 기존 가입 보험(또는 신규 가입설계)을 건강검진 위험과
비교해 리밸런싱·신규 담보·상품을 제안하는 새 탭. 건강위험 탭의 기능(PDF/붙여넣기/수치입력/
AI 리포트)을 복제하고 `rb-` 접두사 id로 분리함.
- **구성**: `web_app.py`의 `#tab-rebalance` + JS(`// ── 보험 리밸런싱 탭`) + 라우트
  `/api/rebalance`(규칙 분석), `/api/rebalance-ai`(AI 리포트), `/api/parse-holdings`(텍스트),
  `/api/parse-holdings-image`(캡처 이미지, gpt-4o 비전). 분석 로직은 신규
  `tools/portfolio_rebalance_tool.py`(`assess_health_risk` 재사용). 판단(유지/보강/조정/해지검토)은
  **규칙 기반 결정론적**, AI는 설명만 하며 판단을 뒤집지 않음.
- **내보험다보여(credit4u.or.kr, 한국신용정보원)**: 파일 다운로드가 안 되고 화면 표만 보임 →
  캡처 이미지 업로드/Ctrl+V 붙여넣기로 분석. ⚠️ 다운로드 지원 여부·정확한 메뉴명은 공식
  확인 못 함(블로그 기반 URL) — 사용자에게 사실처럼 단정하지 말 것.
- **이미지 분석 설계 교훈**: LLM이 "10,000,000원"을 "1억원"으로 환산 오독한 적 있음 →
  LLM은 `coverage_items[{name, amount_won}]` 원 단위 숫자만 읽고 만원/억원 환산·대표 진단금
  (`일반암진단`)은 코드(`summarize_coverage_items`)가 계산. 모델이 간헐적으로 `content=None`
  (빈 응답)을 줘서 3회 재시도 + `temperature=0` + 이해 가능한 오류 메시지.
- **보장금액 칸은 "대표 금액" 하나**(암보험=일반암진단): 규칙 판단(권장 3,000만원 등
  `_MIN_COVERAGE_10K`)은 이것만 비교. ⚠️ 그 권장치는 내가 임의로 정한 값이라 업계 기준 검증 필요.
  나머지 담보(암사망/수술/입원/통원)는 "보장 내역" 텍스트로 저장되어 AI 리포트에만 전달됨.
- **상품 추천 데이터 문제 3건(근본 원인)**: (1) 보험다모아 `*.xls`가 원본
  `C:\test_agent\insurance_agent`에만 있고 캡스톤 폴더엔 없었음(.gitignore라 복사 안 됨) →
  복사함(커밋 안 됨, 다른 PC는 직접 복사 필요). (2) `data/insmarket_excel_cache.json`이 `[]`(빈
  캐시)였는데 로더는 **캐시 파일이 존재하기만 하면 엑셀을 다시 안 읽음**(CLAUDE.md의 "파일
  수정 시 자동 갱신"은 사실과 다름) → 엑셀 추가/변경 시 캐시 삭제 또는 `load_all_excel(force_reload=True)`.
  (3) 종신보험 엑셀은 회사명/상품명이 별도 열이라 로더가 열을 한 칸씩 밀려 읽음 → 헤더명 기반
  컬럼 매핑으로 수정(`data/excel_loader.py`).
- **연령대 매핑 버그 수정**: 기존 `age<45→40대`라 45세가 50대로 매핑돼 질병보험(남자 40대 파일만
  존재) 검색이 비었음 → `age//10*10`(30~60 클램프, 40~49세=40대)로 `health_risk_tool.py`와
  리밸런싱 도구 양쪽 수정(건강위험 탭 상품 조회에도 영향).
- **상품 제안 2계층**: 화면 "보험다모아 제안 상품"=공시 보험료 낮은 순 상위 3(`suggested_products`),
  AI 리포트용=담보별 후보 10개를 건강소견 키워드 적합도(`_FIT_KEYWORDS`)순으로 정렬한
  `candidate_products`(AI가 최저가만 반복하던 문제 해결). 해당 성별/연령 엑셀이 없으면 다른
  조건 자료를 `basis_note`("참고용")와 함께 표시, AI에는 "보험사 A/B" 같은 가상 이름 금지 지시.
- `chat(..., include_news=False)` 옵션 추가(리포트에 무관 뉴스 섹션 안 붙이기), 화면의 "GPT-4o"
  문구 3곳 제거("AI"로).
- **다음에 이어갈 것(미해결)**: (1) 엑셀에 **암보험 파일이 없어** 암보험 신규 추천 불가,
  질병보험은 남자 40대 파일뿐(여성/50대는 참고용 폴백) → 보험다모아에서 `암보험_*`,
  `질병보험_여자 40대` 등을 받아 프로젝트 루트에 넣고 캐시 삭제. (2) 암 외 담보(수술·입원·
  통원·사망) 부족 판단 기준 없음 — 사용자와 기준 협의 필요. (3) 규칙 권장치/건강소견 키워드는
  임의 기준. (4) 브라우저에서 새 탭 실제 클릭 테스트는 안 함(서버 호출+JS 문법검사만) — 해볼 것.
  (5) 신규 가입설계안 모드는 문구만 다르고 규칙은 기존 보험과 동일. (6) AI가 근거 없는
  표현("높은 고객 만족도")을 쓴 사례 있음.

### ⑩단계 — 일상 치료 상담 시나리오 6종 + 고객 화면 밝은 테마 (2026-10-19, 커밋 384a882, PR #2에 포함)

- **가상 시나리오 탭 최상단에 "일상 치료 상담" 섹션 신설** (`insurance_agent/web_app.py`):
  일반인이 쉬운 말로 치료 내역만 묻는 6개 카드(치아/잔병치레/허리디스크/대장 용종/고혈압/무릎 수술).
  기존 16개 시나리오는 아래로 이동, **번호는 그대로**(TOOL_LABELS 등 번호 의존 코드 보호)
  — 새 카드는 `demoSend('c1')`~`'c6'` 문자열 키, `DEMO_CHAT_QUERIES`에 `c1`~`c6` 추가.
  카드는 `/api/chat/stream`으로 일반 챗봇 질문을 보내는 방식이라 `/api/demo/run`(Mock 도구 직접 실행)
  과는 무관. 질문 문구는 임의 작성 — 어색하면 수정. ⚠️ 암보험·질병보험 엑셀 부족(⑨단계 미해결)으로
  c4/c5의 상품 추천은 비거나 참고용일 수 있음. 브라우저 클릭 테스트는 안 함(문법 검사만).
- **블록체인 dApp 고객 화면 흰색 계열 테마** (`blockchain-dental/frontend`): 관리자(오너)와 고객
  화면 색이 같아 헷갈린다는 신고. `app.js`가 `owner()` 확인 직후 `document.body.classList.toggle
  ("customer-theme", !isOwner)`, `styles.css`의 `body.customer-theme`가 CSS 변수만 밝은 값으로
  덮어씀(관리자는 기존 다크 그대로). 지갑 연결 전엔 어둡게 보임. 하드코딩 색(`#fff`, 인라인
  style 등)이 일부 남아 있어 고객 계정(Edge)에서 가독성 실측 필요 — 미확인.

### ⑪단계 — bold-knuth 병합 + 데이터/표시 오류 수정 (2026-10-31)

- **`origin/claude/bold-knuth-kw2da7` 브랜치를 main에 병합**(`72bbf6e`): 26커밋(투자피칭 PPT, WK5 과제,
  언더라이팅 구조화 출력·병력심사·교차심사·human_review UI, 보험다모아 연령 전 구간 수집). 충돌 2곳 —
  (1) `orchestrator.py`의 `execute_tool()`: main은 `crypto_personal_bot_id`, 브랜치는
  `conversation_history`를 각각 추가해서 **둘 다 키워드 인자로 유지**(호출 2곳도 키워드로 통일),
  (2) `인슈어체인_전략맵.html`: 둘 다 Slide 7을 만들어 가상자산 확장=Slide 7, 사업화 전략=Slide 8로 재번호.
  브랜치의 `인슈어체인_투자피칭_발표자료.pptx`가 로컬 untracked 파일과 이름이 겹쳐 로컬 구버전(12장)을
  치우고 브랜치 버전(27장)을 씀. 병합 후 `import web_app`(라우트 37개)만 확인 — 서버 기동/챗봇
  대화 테스트는 안 함, 언더라이팅이 `conversation_history`를 제대로 받는지 실제 대화로 확인 필요.
- **`AGENTS.md`(Codex용 개요)와 Jev PoC 파일 2개를 커밋**(`7557233`). ⑧단계의 "사용자가 반영해줘라고
  하기 전까지 커밋 금지" 문구는 이제 낡았음(사용자가 ⑧단계는 나중에 다시 고민하기로 해 문구는 그대로 둠).
- **치아보험 월 보험료 50만원 상한** (`data/premium_sanity.py` 신규): 실시간 수집 캐시의 라이나다이렉트
  치아보험Ⅲ가 월 2,212,326원으로 들어와 챗봇이 그대로 답함. 50만원 초과면 `50만원(확인 필요)`로
  표시하고 숫자는 500,000으로 낮춤 — `product_tools.search_products`·`excel_search_tool`·
  `orchestrator`의 추천 경로 3곳 적용, 결과에 `monthly_premium_display` 필드 추가.
  원인은 `insmarket_scraper._cells_to_product`가 헤더를 못 찾으면 "원"이 든 첫 칸을 보험료로 쓰던
  폴백(만기환급금 등을 집은 것으로 추정, 원본 셀은 확인 못 함). 폴백을 `_pick_premium_cell`로 교체:
  환급·합계·총·보험금 등이 든 칸 제외, "월" 명시 칸 우선, 치아보험 50만원 초과는 폐기.
  ⚠️ `data/insmarket_cache.json`(.gitignore)에는 잘못된 값이 남아 있음 — 재수집 전까진 상한 처리로만
  가려짐. 상한은 안전장치일 뿐이고 실제 사이트 재수집으로는 확인 안 함.
- **블록체인 재무 현황: 출재 보험료 반영**: 보험사 잔액($50,139.93)이 손익($167.29)과 달라 보인다는
  신고 → 가스비는 ETH라 USDC 잔액과 무관(가스비 원인 아님). 온체인 USDC 입출금을 합산해 확인:
  준비금 입금 +50,000, 보험료 +267.29, 재보험풀 출재 −13.36(보험료의 5%, `cedingBps`),
  고객계정으로 −114(보험금 100 + 약관대출/환급 추정 14, 어느 쪽인지 이벤트 미확인) = 50,139.93.
  `index.html`/`app.js`에 "출재 보험료 (재보험풀)" 항목을 추가하고 손익을 `수납−지급−출재`로 변경
  (온체인 누적 카운터가 없어 `PremiumCededToPool` 이벤트 합산, `f4b73b3`). 손해율·합산비율은 출재를
  반영하지 않은 채 그대로. **"준비금 입금" 항목도 만들었다가 사용자가 "준비금 계좌(ReserveFund)와
  혼동된다"며 보류해 되돌림** — 나중에 다시 하면 라벨(예: "운용자금 입금")부터 정할 것.
- **웰니스 식품·여행 추천을 카테고리별 8개로 확대** (`web_app.py`의 `DB_FOODS`/`DB_TRAVELS`, `e2443f6`):
  6개 카테고리 모두 4→8개. 새 항목 48개의 설명·링크(네이버 검색 URL)는 임의 작성이라 정확성 미검증.
- **보험 리밸런싱 AI 표 vs 화면 제안 상품이 다른 건 설계상 정상** (화면=최저가순 `suggested_products`,
  AI=건강소견 키워드 적합도순 `candidate_products`)이나, AI 표에는 "참고용(남 40대 기준)" 주석이 없어
  실제 보험료로 오해할 수 있음 — 미수정. 롯데손보 뇌심보험이 상위에 오른 것도 키워드 매칭 개수 때문이며
  `fit_hits` 실측은 안 함.

### ⑫단계 — SSCI/SCIE 논문화 타당성 검토 (2026-11-11~12, 검토만 — 코드 변경 없음)

사용자가 "이 프로젝트로 SSCI 또는 SCIE 논문을 쓰고 싶다"며 타당성 검토를 요청. 코드·기능은 건드리지 않았고
선행연구 조사까지만 진행함. **다음 세션에서 이어서 할 것**.

- **결론**: 지금 상태 그대로는 투고가 어려움 — 연구질문·이론·평가(사용자 실험/벤치마크/베이스라인)가
  없고, 파라메트릭 오라클은 시뮬레이션, 수익성 모델은 전부 가정치, 로컬 테스트넷 데이터뿐. 기능 나열형
  논문은 탈락 위험이 큼(시스템 전체 말고 하나의 기여로 좁혀야 함). 범위를 좁혀 평가를 설계하면 가능.
- **유망 각도(1순위)**: "보험 + 온체인 데이터를 조회해 답하는 LLM 챗봇의 오류 유형 측정 + 완화책 전후
  비교". 이 문서에 이미 쌓인 사례가 소재 — 배열 일부만 답하는 누락, 날짜 산수 오류("내일 만기"),
  이전 턴 도구 결과 재사용, 응답 표현 변동 / 완화책: 사전계산 문자열, 전수나열 프롬프트, 서버 확정 플래그
  (`used_crypto_tool` 등). 하향: 승인 게이트(HITL) 각도(2026년 arXiv 논문 다수), 비권장: 파라메트릭·
  수익성 모델(온체인 파라메트릭 보험 선행연구 포화 — Etherisc, AXA Fizzy, MIT DCI 오라클 논문 등).
- **선행연구 조사 결과** (연세대 도서관 Chrome 로그인 경유 Scopus/WoS 직접 조회, 2026-11-12):
  - Scopus 검색1(LLM/챗봇+보험+블록체인) 41건 중 학술지 논문 4건뿐(나머지는 학회 Proceedings 서문 등
    노이즈), 검색2(LLM+도구호출/환각+보험/금융자문) 60건, 동의어 확장+학술지만 6건. WoS 4건.
  - **교차 영역(보험+블록체인+LLM) 학술지 논문이 거의 없음.** 가장 가까운 것은 Scientific Reports 2025
    "Using LLMs for fraud analysis in blockchain based health insurance claims"(Islayem 외, 인용 17,
    SCIE 투고처 선례) — 목적이 사기 탐지라 방향은 다름. 그 외 가까운 후보: "Towards Trusted Automated
    Insurance: A Private Neuro-Symbolic Framework on Blockchain"(ISCAIT 2026 학회 — 구조가 겹칠 수
    있어 우선 확인 필요), "A State-Aware Dual-Tool Architecture for Improved Tool Use in Multi-Turn LLM
    Dialogue"(Applied Sciences 2026), ClaimPilot(Future Internet 2026).
  - 방법론 참고: CryptoAnalystBench(arXiv 2602.11304, 오류 분류체계+LLM-as-judge). 비교 가능한 보험
    온체인 벤치마크가 없어 평가 세트를 직접 만드는 것 자체가 기여가 될 수 있음. 위험은 시간 —
    보험 LLM 도구호출 논문이 2026년에 몰려 나오는 중.
  - ⚠️ 확인한 것은 검색 결과 목록·초록 일부뿐이고 원문은 안 읽음 — "비어 있다"는 단정이 아님. 검색식은
    제가 만든 것이라 동의어 누락 가능. OpenAlex(웹 API)로도 교차검증했으나 관련도 검색이라 건수는 무의미.
- **다음에 이어갈 것**: (1) Sci Reports 논문 원문 정독(평가 지표·한계·우리와의 겹침 판정) →
  (2) State-Aware Dual-Tool / ClaimPilot / Towards Trusted Automated Insurance 초록·본문 확인 →
  (3) 평가 설계안 초안(질문 세트, 온체인 정답값 산정, 오류 분류체계, 완화 전후 비교 — 평가 하네스는
  기존 `/api/chat`과 `query-policy.js` 재사용). 투고 전 Scopus/WoS 재확인, JCR 등재·IF는 최신으로
  직접 확인. 규제 쟁점(투자자문업 겸영, VASP)은 한계 또는 범위 제외로 명시, 공개 저장소의 실명·학번
  자료 이력(2026-09-13 히스토리 재작성)과 고객 API 키 평문 저장은 데이터·코드 공개 정책과 충돌하지
  않게 정리할 것. 사용자 대상 실험을 하면 IRB 필요.
- **Chrome 연결 메모**: 이 머신에 Chrome 2개가 연결돼 있고 `switch_browser`는 Chrome 확장 팝업에서
  Connect를 눌러야 함(처음 두 번은 시간초과, 세 번째에 성공). Scopus/WoS는
  `https://access.yonsei.ac.kr/link.n2s?url=<DB주소>`로 접속(연세대 도서관 로그인 상태 필요).
- **⑫단계 커밋 작성자 정정 이력 (2026-11-12)**: 위 기록을 처음 커밋·push했을 때(`a4a6932`) 이 저장소의
  로컬 git 설정(`user.name=Sdapaul`, `user.email=sdapaul@example.com`) 때문에 작성자가 `Sdapaul`로
  찍힘(push 자체는 `gh` 활성 계정 `leeyonsei78`으로 나감 — 작성자와 push 계정은 별개). 사용자가
  `leeyonsei78`로 진행하라고 해서 `git commit --amend --author=... ` 후 `git push --force-with-lease
  origin main`으로 정정 → 현재 커밋은 `4f52975`(작성자·커미터 모두 `leeyonsei78
  <224185115+leeyonsei78@users.noreply.github.com>`). 공개 저장소에 Gmail 주소가 노출되지 않도록
  사용자가 noreply 이메일을 선택함(GitHub 숫자 id 224185115는 `gh api user --jq .id`로 확인).
  - ⚠️ **로컬 git 설정은 여전히 `Sdapaul`** — 이번엔 `--author`와 `GIT_COMMITTER_NAME/EMAIL` 환경변수로만
    지정했고 config는 안 바꿈. 앞으로 별도 지정 없이 커밋하면 다시 `Sdapaul`로 찍히므로, `leeyonsei78`
    명의로 계속하려면 매번 같은 방식으로 지정하거나 사용자 확인 후 이 저장소 로컬 config를 변경할 것
    (사용자에게 "로컬 설정을 바꿔줄까요?"라고 물어둔 상태, 아직 답 없음). 이전 커밋(`1d4a19c` 등)은
    `Sdapaul` 작성자 그대로 둠.
  - 주의: `git commit --amend`에서 `--reset-author`와 `--author`는 함께 못 씀(fatal 오류). 그리고
    이미 push한 커밋의 작성자를 바꾸려면 force push가 필요하므로 반드시 사용자 확인 후 진행할 것.

### ⑬단계 — SCIE 논문 초안(v0.2) 작성 완료 (2026-11-14, 커밋 baccd20)

⑫단계(타당성 검토·선행연구)에 이어, 실제 논문 초안 `paper/draft/main_draft.md`를
v0.1(골격+TODO) → v0.2(전 섹션 완성)로 작성함. **제출 목표: 2026-11-27, Applied Sciences
또는 Future Internet (MDPI, SCIE)**.

**논문 제목**: "Error Taxonomy and Mitigation Strategies for LLM Agents Querying
Blockchain-Based Insurance Data"

**완성된 섹션** (전부 영어):
- Abstract (~200단어, 실험 수치는 [TBD])
- Section 1: Introduction (3가지 기여 명시)
- Section 2: Related Work (Tool-Calling / 환각 / 블록체인보험 / Gap 4개 하위절)
- Section 3: System Architecture (ASCII 그림 + 4개 하위절)
- Section 4: Error Taxonomy — E1~E6 각각 Definition / Root cause / Observed incident /
  Example (before mitigation) / Mitigation reference 완성
- Section 5: Mitigation Strategies — M1~M4 각각 Principle / Implementation(코드) /
  Why-this-works 완성
- Section 6: Evaluation — 설정·Table 2 완성; 결과(Table 3·Figure 2)는 [TBD]
- Section 7: Discussion (Generalizability / Financial implications / Design principle /
  Limitations 4개 하위절)
- Section 8: Conclusion
- References (18건, 일부 DOI [TBD])
- Appendices A, B, C

**[TBD] 남은 것 — 실험 실행 후 채워야 함**:
- Table 3: 오류 유형별 Before/After 정확도 수치
- Figure 2: 오류 유형별 Before/After 막대 차트 (`paper/draft/figures/fig2_before_after.png`)
- 일부 Reference DOI

**실험 실행 절차** (블록체인 스택이 떠 있을 때):
```
# 창 1
C:\test_capstone_project_beta\blockchain-dental\run.bat

# 창 2
C:\test_capstone_project_beta\start.bat

# Before-mitigation 측정 (paper/before-mitigation 브랜치)
git checkout paper/before-mitigation
cd insurance_agent
python ..\paper\eval\harness.py --phase before

# After-mitigation 측정 (main 브랜치)
git checkout main
python ..\paper\eval\harness.py --phase after

# 리포트
python paper\eval\harness.py --report
```

**핵심 개념 — Tool-Layer Presentation Errors (TLPEs)**:
- 데이터 조회 자체는 정확하지만 LLM의 합성·제시 단계에서 발생하는 오류 클래스
  (기존 "환각"과 구별되는 신규 분류 체계)
- E1: 배열 누락(일부만 요약), E2: 시간 연산 오류("내일 만기"), E3: 오래된 도구 결과 재사용
- E4: 타임존 모호성(UTC vs KST), E5: 응답 표현 가변성, E6: 조건부 UI 로직 실패
- M1: 사전계산 문자열 주입(Node.js), M2: 전수 나열 프롬프트
- M3: 서버 도구 사용 플래그(SSE), M4: 히스토리 기반 도구 추적

**평가 인프라** (`paper/eval/`):
- `harness.py`: SSE 스트리밍 호출 + 지상진리 추출(`query-policy.js` subprocess)
- `queries.json`: E1~E6 + 베이스라인 + 혼합 **49개** 쿼리 (E1-E6 각 4-5개, MX=10, BL=5, ST=5)
- `results/{phase}/{query_id}.json`: 개별 결과 저장

**보안 제약 (반드시 유지)**:
- `capstone_project_alpha`는 절대 수정·변경 금지
- 모든 문서는 `capstone_project_beta`에만 업로드

### ⑬단계 계속 — 논문 제출 준비 파일 작성 + 초안 오류 수정 (2026-11-14, 커밋 9bcacc1~7054235)

실험 없이 진행할 수 있는 부분 이어서 처리:

**신규 파일** (`paper/submission/`):
- `cover_letter.md`: Applied Sciences(MDPI) 에디터 대상 커버레터 — 기여 요약, 적합성, Suggested Reviewer(Prof. Khaled Salah, Khalifa Univ) 포함
- `highlights.md`: MDPI 하이라이트 5개 불릿(≤85자/줄) — TLPE 정의·6종 오류·4종 완화·49쿼리 하네스·일반화 가능성
- `author_info.md`: ORCID/소속/APC/Data Availability Statement 템플릿(브라켓 항목 직접 채워야 함), Data Availability URL = capstone_project_alpha
- `submission_checklist.md`: 제출 전 체크리스트 — [TBD] 항목, 참고문헌 검증, 그림 요건, MDPI 포털 단계, 실험 실행 명령, 실험 후 작업

**논문 초안 수정** (`paper/draft/main_draft.md`):
- §6.1 쿼리 수 "50" → "49", "11 mixed-condition" → "10 MX + 5 ST"
- Table 2 재설계: Before/After 열 → Group/n/Mitigation 열(queries.json 실제 구조 반영)
- §7.4 "3–5 queries" → "4–5 queries"
- §2.1 LangChain [5] 명시; Ref [3] 용도 수정(§1에서 [9,10]으로 교체, §2.1에서 "규제 도메인 신뢰성" 맥락으로 사용)
- §6.1 평가 모델 버전 표현 수정("API default version at evaluation time")
- 한국어 예시 문자열에 영어 번역 추가(코드블록 인라인)
- M2 프롬프트 지시문에 영어 번역 추가

**Figure 소스** (`paper/draft/figures/`):
- `fig1_architecture.mmd`: Figure 1 아키텍처 다이어그램 Mermaid 소스 — MDPI 제출 전 PNG 변환 필요(`mmdc` 또는 draw.io 사용)
- `gen_fig2.py`: Figure 2(오류 유형별 Before/After 정확도 막대차트) 생성 스크립트 — `harness.py --phase before/after` 실행 후 돌리면 `fig2_before_after.png` 생성(300 DPI)

**Ref [17] 대체 논문 조사 결과**: LLM 보험 청구 자동화 주제로 SCIE 발표 논문이 아직 없음이 확인됨 — arXiv:2602.16836 "(Preprint)" 레이블 그대로 유지하는 것이 현재 최선, MDPI는 preprint 인용 허용.

**다음에 이어갈 것(실험 준비 완료 후)**:
1. `blockchain-dental\run.bat` + `start.bat` 으로 스택 기동
2. `git checkout paper/before-mitigation` → `python paper\eval\harness.py --phase before`
3. `git checkout main` → `python paper\eval\harness.py --phase after`
4. `python paper\eval\harness.py --report` → Table 3 / Figure 2 [TBD] 채우기
5. `python paper\draft\figures\gen_fig2.py` → `fig2_before_after.png` 생성
6. `fig1_architecture.mmd`를 PNG로 변환 (`mmdc fig1_architecture.mmd -o fig1_architecture.png`)
7. 최종 PDF 변환 후 제출 (2026-11-27 마감)

### ⑬단계 계속 — 투고 가능성 고도화 3종 (2026-11-14, 커밋 bd8ddba)

"투고 가능성을 높이도록" 요청받아 아래 3가지를 완료함. **실험은 다음 세션으로 연기**.

**① queries.json 80쿼리로 확장 (49→80)**:
- E1~E6 각 클래스: 5개 → 10개로 확장. `meta.total_queries: 80`, `meta.version: "1.1"`
- E3 신규 쿼리(E3-06~E3-10): `user_query_turn1` 필드로 altinvest 멀티턴 컨텍스트 명시
- E6 신규 쿼리(E6-07/E6-10): `used_crypto_tool` 플래그 경로 커버 (기존 E6는 blockchain 플래그만)
- MX(10)/BL(5)/ST(5): 그대로 유지

**② harness.py `--model` 플래그 추가**:
- `--model gpt-4o-mini` 등으로 멀티모델 비교 가능
- 결과를 `results/{model}/{phase}/`에 별도 저장(덮어쓰기 없음)
- `--report`에서 모델별 비교표 자동 생성
- E6 scorer 버그 수정: `used_blockchain_tool` OR `used_crypto_tool` 둘 다 허용
- gen_fig2.py도 같이 `--model` 플래그 추가

**③ main_draft.md "production" 표현 전면 교체**:
- "production deployment/system/branch" → "academic prototype / research prototype" (Abstract, §1, §4, §6.1 After condition, §8 Conclusion)
- Table 2: n열 10/10/10/10/10/10/10/5/5, Total **80**으로 갱신
- §6.1 쿼리 세트 설명: "80 evaluation queries", "10 queries each"
- §6.1 Evaluation model: 멀티모델 `--model` 플래그 안내 추가
- §7.4 Limitations: "4–5 queries" → "10 queries"
- Appendix A: "49 queries" → "80 queries across 9 groups: E1–E6 primary with 10 queries each"

**다음 세션에서 이어갈 것 (실험 단계)**:
1. `blockchain-dental\run.bat` + `start.bat`으로 스택 기동
2. `git checkout paper/before-mitigation` → `cd insurance_agent && python ..\paper\eval\harness.py --phase before`
3. `git checkout main` → `python paper\eval\harness.py --phase after`
4. `python paper\eval\harness.py --report` → Table 3 수치 확인
5. `python paper\draft\figures\gen_fig2.py` → fig2_before_after.png 생성
6. Table 3 / Abstract·§6.3·§8의 "[TBD]%" 수치 채우기
7. `fig1_architecture.mmd` PNG 변환 (`mmdc` 또는 draw.io)
8. author_info.md 브라켓 항목 사용자가 직접 채우기(이름·소속·ORCID)
9. 최종 제출 (2026-11-27 마감)

### ⑭단계 — 논문 방향 재설정 + 실험 준비 (2026-11-14 밤, 실험은 2026-11-15 오후로 연기)

**결정 사항 (사용자 합의)**
- 제출 마감 2026-11-27은 자체 목표였음 → **1~2주 연기**. **2026-11-28(발표, 날짜는 '28일'로만 들어 11월로 가정)에는 "완료한 것 / 향후 할 것"으로 나눠 발표**하고, 논문 제출은 그 이후(대략 12월 첫째~둘째 주)로 둔다.
- 논문 주제를 "블록체인 보험 데이터 조회 챗봇의 버그 유형과 수정"(사례 보고서처럼 읽힘 — 사용자가 직접 지적)에서
  **"보험 업무 흐름에서 LLM 에이전트를 어디까지 신뢰할 수 있고, 어떤 구조(결정론적 도구 계층 + 온체인 무결성 + 사람 승인 게이트)가 이를 안전하게 만드는가"**로 확장.
  기존 TLPE(E1~E4)는 "조회·집계 업무에서 오류가 생기는 메커니즘 증거"로 편입. E5/E6은 LLM 오류가 아니라 UI 통합 로직 오류라 따로 분리 보고.
- **금융해킹 대안으로서의 블록체인 보험을 주제에 포함** — ⚠️ 주의: "블록체인이 해킹을 막는다"고 쓰면 안 됨. 중앙집중 DB 유출/단일 장애점은 줄지만 스마트컨트랙트 취약점·오라클 조작·개인키 보관이라는 새 공격면이 생김. 위협모델(중앙 DB vs 온체인 vs LLM 에이전트 추가 공격면: 프롬프트 인젝션, 임의 지갑주소 조회 개인정보 문제) 비교로 서술하고, 해킹 통계·사례는 문헌 확인 후 출처와 함께 인용할 것(아직 조사 안 함). 이 프로젝트 자체의 한계도 정직하게 명시: 데모용 평문 키 저장(relay_wallets.json, 개인별 봇 API 키), 단일 오라클 주소, `allowUnlimitedContractSize`, 메인넷 배포 없음.

**완료/향후 구분 (28일 발표용)**
- 완료 목표: 시스템 구현, TLPE 분류체계 + 조회 업무 실험(gpt-4o, 전후 동일 80쿼리 + 보류 쿼리, 3회), 채점기 사람 검증(κ), 위협모델 정성 분석.
- 향후: 언더라이팅·청구 분류 업무 평가(규칙 엔진 정답 기준 가상 신청자 각 약 30건 — 언더라이팅/청구 코드의 결정론 정도는 아직 확인 안 함), gpt-4o-mini 비교, 완화책 개별 제거(ablation), 프롬프트 인젝션 실험, 사용자 실험(IRB 필요).

**실험 설계 변경점 (효율·타당성)**
- 쿼리 `phase` 태그대로 돌리면 before 55개/after 45개로 서로 다른 질문이라 비교 불가 → `harness.py --all-queries`로 80개 전부 양쪽 실행. 기존 80개는 완화책 설계 시 본 "개발 세트", 완화책 동결 후 작성할 약 30개가 "보류 세트"(주 결과).
- 체인 고정 + 전후 동시 측정: before 브랜치를 `git worktree`로 별도 폴더에 두고 포트 5001, main은 5000. ⚠️ `web_app.py`가 포트 5000을 하드코딩(`app.run(... port=5000 ...)`)이라 worktree 쪽만 환경변수화 필요. worktree에는 gitignore된 `blockchain-dental/frontend/config.json`과 `insurance_agent/.env`가 없으니 복사해야 함(config.json은 배포마다 재생성).
- 시드 설계: 일반 `deploy.js` 후 별도 스크립트로 `setMaturityDate(policyId, ts)`(onlyOwner) 조정 — deploy.js는 수정하지 않음. 첫 증권(accounts[1], policies[0]) 만기 약 3시간 뒤(E2의 "오늘" 구간), 같은 지갑에 증권 3~4개를 월 보험료·한도를 **서로 다르게** 추가(1/3/7일 만기), 납입 1건·청구 1건(한도 20% 이하는 자동 승인)·대체투자 포지션(deploy.js가 이미 accounts[1]에 시드). 실험 중 premium-scheduler/oracle/maturity 서비스는 끔(상태가 바뀜). `createPolicy`는 활성 증권 3개 제한(`maxActivePoliciesPerPerson`)을 검사하지 않음(신청 경로만 검사).
- `query-policy.js`의 "오늘"은 24시간 미만이면 `오늘, N시간 M분 후`로 나오는 **시간 기준**(날짜 경계 아님)임을 코드로 확인함.

**오늘 발견한 하네스 결함 (`paper/eval/harness.py`, 커밋 전 로컬 수정 — 4건 수정 완료)**
- SSE 파서가 `type=="content"`만 읽었으나 서버는 `token`/`done(full_text, used_crypto_tool)`을 보냄 → 응답이 항상 빈 문자열(채점이 전부 무의미했음).
- `requests`가 charset 없는 `text/event-stream`을 ISO-8859-1로 디코딩해 한글 깨짐 → 바이트를 UTF-8로 명시 디코딩.
- 세션별 지갑 미등록 → 챗봇이 "지갑 미등록"만 답함 → 쿼리마다 `POST /api/blockchain/wallet` 등록 추가.
- cp949 콘솔에서 `✓/✗` 출력 크래시 → stdout UTF-8 재설정. `--all-queries` 옵션 추가.
- **아직 안 고친 채점기 결함(내일 본 실험 전 필수)**: E1은 `str(policyId) in llm_text` 부분 문자열 검사라 거의 항상 정답 처리(→ 증권별 고유 금액으로 판별), E2는 질문과 무관하게 항상 `policies[0].timeUntilMaturity`만 봄(→ `ground_truth_field`별 키로 판정), E4는 "(KST)" 표기만 확인하고 시각 값은 안 봄, E3/E5/E6은 사실상 플래그/뉴스 유무만 확인. 또 쿼리의 `ground_truth_field`명(`timeUntilNextDue`, `maturityDate_kst` 등)이 `query-policy.js` 실제 출력 키(`nextDueDate`, `maturityDate`)와 다름.
- `paper/eval/results/gpt-4o/after_mitigation/`의 E1-01, E2-01은 스모크 테스트 잔재(본 실험이 덮어씀).
- OPENAI_API_KEY: 기존 키가 401이라 새로 발급해 `.env`에 넣음(gpt-4o 200 OK 확인). 키 값은 어디에도 기록하지 말 것.

**다음에 이어갈 것**: (1) 채점기 수정(E1~E4) + 사람 판정 샘플링 계획, (2) 시드 스크립트(`blockchain-dental/scripts/seed-eval.js`)·worktree·5001 포트 설정·`--url` 옵션, (3) 보류 쿼리 약 30개 작성 후 동결(사용자 직접 작성 약 10개 + 다른 LLM 바꿔쓰기 약 20개 — 사용자 동의 필요), (4) 11-15 오후 노드 새로 기동(`run.bat` 쓰지 말고 `npx hardhat node` + deploy + seed) → 파일럿 6개 → 본 실험, (5) 금융보안 문헌 조사(출처 확인 후 인용), (6) 논문 재서술(주장 축소, 한계, E5/E6 분리).

**⑭단계 후속 (2026-11-14 밤) — 채점기·시드·worktree 준비 완료(미실행), 범위 전제 확정**
- **범위 전제(사용자 확정)**: "블록체인에서 보험을 팔아도 되는가(법적 허용)"와 "스테이블코인의 존재"는 **전제로 두고** 논문 범위에서 제외 — 논문에 *가정으로 명시*할 것(리뷰어는 가정이 명시돼 있으면 받아들이지만 숨기면 공격함). 입증 대상은 (1) LLM이 온체인 데이터를 얼마나 정확히 다루는가, (2) 이 프로세스의 **거래 정확성**(납입·청구·만기환급·출재가 명세대로 집행되는가), (3) 산업 성장 가능성(시장 근거는 출처 확인 후 인용 — 아직 조사 안 함). 로컬 하드햇+MockUSDC라 실거래·수수료·정산 최종성은 입증 불가 → 개념 검증/향후 과제로 서술.
- **신규 파일** (전부 커밋 전): `paper/eval/scorers.py`(E1/E2/E4 필드별 채점기, 채점 불가는 `correct=None`으로 분모 제외), `paper/eval/test_scorers.py`(단위 테스트 23개 통과 — 일부러 틀린 응답을 거부하는지 포함), `blockchain-dental/scripts/seed-eval.js`(평가 시드), `paper/eval/start_eval_chain.ps1`(노드→deploy→seed→evm_snapshot, run.bat 쓰지 않음), `paper/eval/setup_before_worktree.ps1`(before 브랜치 worktree + 포트 5001 + node_modules junction + .env/config.json 복사).
- **harness.py 추가 수정**: 쿼리마다 정답 재조회(정책·대체투자·파라메트릭 3개 스크립트 병합), `--reps N`(결과 파일 `{id}__r{rep}.json`, 이전엔 반복하면 덮어씀), `--base-url`(5001 서버용), 리포트가 `None`/반복 처리. ⚠️ **시드·기동 스크립트와 실제 체인 대상 스모크 테스트는 아직 한 번도 못 돌림**(작성 시점에 스택이 전부 내려가 있었음) — 내일 첫 실행에서 오류가 날 수 있으니 파일럿 6개로 먼저 확인할 것.
- **중요한 발견들**:
  - `paper/before-mitigation`과 main의 차이는 `query-policy.js`와 `orchestrator.py` **두 파일뿐**. `query-altinvest.js`/`query-parametric.js`는 양쪽이 동일해서 대체투자·파라메트릭을 묻는 E2/E4 쿼리(E2-06/09, E4-08/10, MX-02/06/07)는 before에서도 이미 사전계산 문자열·KST 표기가 적용돼 있어 **전후 차이가 날 수 없음** → 전후 쌍체 비교에서 제외하고 대조군으로 따로 보고.
  - `query-*.js`의 "현재 시각"은 **최신 블록 timestamp**(벽시계 아님) → 새 트랜잭션이 없으면 카운트다운 문자열이 고정됨(평가 중 정답이 흔들리지 않음). 평가 중 premium-scheduler 등 상태를 바꾸는 서비스를 켜면 안 되는 이유.
  - **채점 불가 쿼리**: E1-08(`premiumHistory`), E2-08/E4-02/E4-05(`createdAt`) — 도구가 해당 필드를 아예 안 내줌. E1-03은 "증권 2번"이 정책 ID 2(=다른 지갑 소유)인지 지갑의 두 번째 증권인지 모호 → 문구 수정 또는 제외 결정 필요(개발 세트 수정은 논문에 명시).
  - E3는 정적 체인에서는 "재사용 vs 새 조회"를 구별할 수 없어 사실상 "후속 턴에 뉴스 섹션이 안 붙는가"만 측정 — 논문에서 E3 정의를 이 운영적 정의로 맞출 것.
  - ⚠️ **"LLM은 돈을 움직이지 않는다"는 주장은 그대로 쓰면 틀림**: 챗봇 도구 `start_gasless_dental_enrollment`(릴레이 지갑으로 청약 트랜잭션 전송)와 `submit_wellness_checkin`(온체인 보험료 조정)은 LLM이 호출 가능한 상태 변경 경로임(개인별 자동매매는 승인 게이트가 있음). 논문의 "신뢰 구조" 절은 LLM이 닿을 수 있는 **상태 변경 경로 전수 감사표**(읽기 전용 / 상태 변경+가드)로 쓰는 게 정확하고 오히려 기여가 됨.
- **거래 정확성 실험 설계(제안, 미구현)**: `DentalInsurance.sol`의 회계(납입 누적, 출재 5%, 청구 한도·20% 자동지급, 만기환급 `totalPaid*rate/100` 정수나눗셈, 약관대출)를 **제품 명세에서 독립적으로 유도한 참조 모델**로 따로 구현하고, 무작위 시나리오(증권 생성·납입·청구·승인/거절·만기·대출·시간 경과 수백~천 건)를 하드햇에서 실행해 매 단계 잔액·상태를 참조 모델과 비교 + 불변식(토큰 총량 보존, 컨트랙트 잔액 ≥ 부채)을 검사, 불일치율과 트랜잭션별 가스를 보고. LLM 없이 가능한 객관 실험. 기존 단위 테스트(DentalInsurance 68개 등)는 이 머신에서 `npm test`로 재실행 확인 필요(이전 세션 기록상 일부는 환경 제약으로 직접 실행 못 했음).
- **내일(11-15 오후) 순서**: `start_eval_chain.ps1` → main 서버(5000) 기동 → `setup_before_worktree.ps1`(5001) → `python paper\eval\test_scorers.py` → 파일럿 6개(`--phase after/before --all-queries`, 클래스당 1개) → 채점기 실측 점검 → 본 실험.

**⑭단계 후속 2 (2026-11-14 밤) — 논문 주제 확정 + 비교 실험(블록체인 vs 기존 백엔드) 추가**
- **확정 주제(사용자 결정)**: "블록체인 기반 보험 업무에서 LLM 에이전트를 어디까지 신뢰할 수 있는가: 제시 오류의 측정과 신뢰 경계 구조". 중심 주장 하나로 좁힘. 핵심 기여 3개 = (1) 오류 분류체계+객관적 정답 기반 측정(개발 세트+보류 세트, 사람 검증), (2) 결정론적 도구 계층 완화책의 전후 효과, (3) 신뢰 경계 구조(LLM 상태 변경 경로 감사표, 사람 승인 게이트, 온체인 검증). 거래 정확성·위협모델·성장성은 보조(부록/짧게), 법적 허용·스테이블코인 존재는 가정으로 명시.
- **"왜 블록체인이냐" 대응 — 기존(중앙집중) 백엔드와의 비교 실험을 추가해야 함(사용자가 지적)**. 이유: LLM의 배열 누락·날짜 계산 오류는 데이터가 DB에 있든 체인에 있든 같을 가능성이 높아서, 현재 실험만으로는 블록체인의 역할을 보이지 못함. 설계: 요인 = 백엔드(체인/기존 DB) × 도구계층 완화(before/after). 기존 DB 팔(arm)은 시드된 체인 상태를 변경 가능한 JSON/DB로 덤프해 **동일한 출력 스키마·동일한 도구 계층**으로 제공해 "데이터 원천"만 유일한 변수가 되게 함(`query-policy.js` 호환 스크립트 + `blockchain_tool.py`의 스크립트 경로 환경변수 오버라이드 필요, 아직 미구현). 조건은 C-before, C-after, D-after 3개로 시작(D-before는 선택).
  - **사전 예측(결과를 보기 전에 기록)**: P1 E1~E4 제시 정확도는 백엔드와 무관(차이≈0) — 맞으면 "오류는 LLM 계층에서 오며 어떤 권위 있는 원천에도 일반화된다"는 근거가 되고, 블록체인의 기여는 정확도가 아니라 무결성/검증 가능성으로 한정됨. 차이가 나면 놀라운 결과이므로 원인 조사.
  - **변조 시나리오(예시 사례 연구, 규모 작게)**: DB 팔에서 필드 몇 개(totalPaid, 청구 금액/상태, 만기일)를 변조 → LLM이 변조값을 권위 있는 어조로 그대로 답하는 비율 측정(구조상 거의 100% 예상). 체인 팔에서는 비소유자 계정의 같은 쓰기가 revert됨을 확인. ⚠️ 한계를 반드시 명시: 소유자 키 탈취 시에는 체인도 정당한 owner-only 함수로 상태를 바꿀 수 있고, DB+서명된 감사 로그/해시 앵커링으로도 변조 탐지는 가능 — 블록체인은 "별도 신뢰 구성요소 없이 기본 제공"일 뿐. 선택 확장: 해시 앵커링 DB 팔.
- **상태 변경 경로 감사(오프라인으로 지금 가능)**: `agents/orchestrator.py`에 도구 스키마 39개. 이름 기준 1차 추정으로 상태 변경 후보 = `submit_underwriting_decision`, `start_gasless_dental_enrollment`, `submit_wellness_checkin` (+ `run_underwriting_review` 서브에이전트, 개인별 자동매매는 승인 게이트 있음). **코드를 읽어 읽기전용/상태변경+가드로 분류해야 함(미검증)** — 감사표가 신뢰 경계 구조 절의 핵심 산출물.
- **28일 발표 구분 갱신**: 완료 목표 = 체인 C-before/C-after(개발+보류), 기존 DB D-after 비교, 감사표, (시간 되면) 변조 예시. 향후 = 언더라이팅·청구 업무 평가, ablation, gpt-4o-mini, 해시 앵커링 DB 팔, 공개 테스트넷 배포(수수료·확인 시간 측정), 사용자 실험(IRB).
- **해킹 서술 정정 필수**: "해킹은 거래소에서 났고 블록체인에서는 안 났다"는 그대로 쓰면 반박당함 — 대형 피해는 거래소(예: 2025 Bybit)와 온체인 프로토콜·브릿지(예: Ronin, Wormhole, Poly Network) 양쪽에서 발생(제 기억 기준, Chainalysis 등 보고서로 출처 확인 후 인용). 공통 약점은 키 관리·오프체인 구성요소. 주장은 "블록체인이 해킹을 막는다"가 아니라 "중앙 DB 단일 장애점은 줄이되 키·오라클이라는 새 공격면이 생김"으로.

**⑭단계 후속 3 (2026-11-14 밤) — 감사표·DB 팔 구현(미실행) + 새 방향 제안 접수**
- **감사표 작성**: `paper/draft/action_surface_audit.md`. 코드로 확인한 사실: 도구 스키마 39개 중 챗봇 밖에 영향을 주는 건 3개(`start_gasless_dental_enrollment`: 릴레이 지갑 파일(개인키 평문)+온체인 청약, `submit_wellness_checkin`: 파일+온체인 보험료 조정, `run_underwriting_review`: human_review 시 대기열 파일). `tools/` 안의 subprocess 대상은 읽기 전용 `query-*.js`, `wellness-oracle.js`, `relay-wallet.js`뿐이라 **LLM 도구가 청구 지급·보험료 수납·만기환급을 직접 실행하는 경로는 없음**. 체인 쪽 `application-review-service.js`/`oracle-service.js`의 LLM은 **Slack 권고 전용**(컨트랙트 쓰기 호출 없음 확인), 실제 처리는 규칙(컨트랙트 자동승인, 병원 기록 검증 오라클)과 관리자. ⚠️ **챗봇 쪽 파이썬 코드에는 프롬프트 인젝션 방어가 없음**(체인 쪽 서비스만 `scripts/lib/injection-guard.js` 사용) — `fetch_webpage`/`search_web`이 외부 텍스트를 LLM에 넣는 경로라 한계로 쓰거나 제출 전 보완. 미검증: gasless 청약 전 사용자 확인을 시스템 프롬프트가 강제하는지, 웰니스 ±20% 상한의 컨트랙트 코드.
- **DB 팔(기존 환경 대조군) 구현, 실제 체인 대상 실행은 아직**: `insurance_agent/tools/blockchain_tool.py`에 환경변수 `BC_QUERY_SCRIPT_DIR`(기본 `scripts`, `scripts-db`로 두면 DB 백엔드) 추가, `insurance_agent/web_app.py`가 환경변수 `PORT`(기본 5000)를 읽도록 변경(둘 다 기본 동작 불변을 확인), `blockchain-dental/scripts-db/{db-backend,query-policy,query-altinvest,query-parametric}.js`(스냅샷 JSON을 같은 출력 형식으로 반환, 장난감 스냅샷으로 일치/다른 지갑/없는 항목 동작 확인), `paper/eval/make_db_fixture.py`(시드된 체인 → `fixture_db.json`, `--tamper`로 변조본+매니페스트 4건: totalPaid, 청구 금액, 만기 카운트다운/지급완료, totalClaimed). DB 팔 서버 기동 예: `BC_QUERY_SCRIPT_DIR=scripts-db DB_FIXTURE=<경로> PORT=5002 python web_app.py`(main 코드). 변조 응답 채점 스크립트는 아직 없음.
- **사용자의 새 방향 제안(접수, 평가·결정 대기)**: "청약 심사·보험금 청구에서 소액은 LLM이 심사하고, 일정 금액 이상 위험 담보는 심사자가 LLM 의견을 참고해 판단하는 AI advisor 구조를 논문으로 쓰되, 그 유효성을 입증". 현재 구현과의 차이: 챗봇 언더라이팅은 이미 정상·경계 자동, 중위험 보완, 고위험 human_review(tier는 LLM, route는 코드)이지만, **청구는 소액 자동지급이 LLM이 아니라 컨트랙트 규칙(≤한도 20%)**이고 LLM은 대액 청구에 Slack 권고만 함 → "소액 LLM 자동 심사"는 새 프로토타입이 필요. 유효성 입증에는 규칙 출력이 아니라 **심어 둔 이상(중복 청구, 치료코드-설명 불일치 등)으로 정답이 구성된 합성 사례**와 정책 비교(전원 사람 / 규칙만 / LLM 소액 자동+사람 / 규칙∧LLM 합의 게이팅), 임계값 스윕(자동화율 대 오승인율)이 필요. "advisor가 사람의 판단을 개선한다"는 사람 실험(IRB) 없이는 입증 불가 → 권고 자체의 정확도·보정만 측정 가능, 나머지는 향후 과제.

**⑭단계 후속 4 (2026-11-15) — 중심 주장 확정 + 심사 실험 설계서 작성**
- **중심 주장 확정(사용자 결정)**: "단계별 심사 구조(1단계 자동 / 2단계 LLM 권고+사람)의 유효성". 청구는 **소액(한도 20% 이하)은 자동 지급, 대액은 사람이 LLM 의견을 참고**(현행 구조와 일치, 사용자 확정). 청약은 현행(규칙 자동 + 챗봇 tier→route) 유지 여부를 사용자에게 질문 중. 이전의 제시 신뢰성·블록체인 vs DB 비교·감사표는 지지 실험으로 편입.
- **설계서**: `paper/design/review_experiment_design.md` (RQ1 1단계 누수·임계값 스윕, RQ2 LLM 권고 품질·보정, RQ3 근거 무결성, 합성 사례+심어 둔 이상, 정책/조건, 지표, 구현 계획, 일정, 사용자 검토 항목). **사용자는 보험사 담당 직원이자 전문가이며 사례 현실성·라벨·비용 가정을 직접 검토하기로 함.**
- **코드로 확인한 중요한 사실**: ① 소액 자동 지급은 `submitClaim`이 금액 ≤ 한도 20%만 보고 즉시 지급하며 **내용 검증이 없음**(분할 청구로 20% 규칙을 피하는 패턴이 직접적인 약점). ② 병원 기록 검증 `oracleVerifyAndProcess`는 청구가 Pending이면서 ≤20%여야 하는데 오라클 모드 ON이면 그런 청구가 생기지 않아 **모드를 껐다 켜야만 도달**(테스트 `DentalInsurance.test.js` 370~400행이 그 순서로 검증) — 기본 설정에서는 사실상 우회됨. ③ 대액 청구·`Pending` 청약의 LLM 입력은 코드(치료코드, 금액·한도 대비 %, 환자 자유 텍스트 설명, 과거 청구 이력 요약 / 청약자 정보, 담보 수, 위험점수, 청약 이력)와 프롬프트 원문이 `oracle-service.js`·`application-review-service.js`에 있음(재현 필요).
- **일정**: 11-15 제시 신뢰성 파일럿 + 사례 생성기 초안 + 규칙 기준선(RQ1) → 11-16~18 사례 생성·사용자 검토 → 11-19~22 권고 실행 → 11-23~27 분석·발표 자료 → 11-28 발표(설계+파일럿+초기 결과, 완료/향후 구분) → 12월 논문.

**⑭단계 후속 5 (2026-11-15) — 사례 생성기·규칙 기준선 구현(테스트 16개 통과), 청약은 현행 유지로 진행**
- **구현(커밋 전)**: `paper/eval/review/gen_cases.py`(시드 고정, 청구 150건=소액 60+대액 90, 청약 90건=규칙 자동승인 구간 30+수동심사 구간 60, 출력 `cases/*.json` + 전문가 검토용 `cases/review_claims.csv`·`review_apps.csv`(UTF-8 BOM, 전문가라벨 열)), `paper/eval/review/rules_baseline.py`(임계값 5~50% 스윕, 인구 보정 비용 모형, 결정론적 탐지 규칙 R1~R4, 청약 규칙 게이트, 결과 `results/rules_baseline.md`), `paper/eval/review/test_review.py`(16개). 사용자 "제안 방향으로 진행" → 청약은 현행(규칙 자동 + 챗봇 tier→route) 유지, LLM 권고만 평가.
- **코드로 확인한 청약 규칙**: 승인은 담보 개수가 **정확히 2개**일 때만 자동, 1·3~6개는 Pending, 7개·연령 18~75 밖·활성 증권 3개 이상은 자동 거절. 위험점수(연령 ≥65 +40/≥50 +25/≥40 +15, 배수 >50 +20, >80 +10)는 **참고값일 뿐 결정에 안 쓰임** → 74세·배수 150이어도 담보 2개면 자동 승인(청약 1단계에도 누수).
- **LLM이 받는 이력은 건수·누적액 요약뿐**(청구: 총 N건 지급/거절/대기, 누적 지급액, 증권 수 / 청약: 승인·거절·대기 건수) → 날짜·치료코드가 없어 중복(A1)·분할(A4)을 구별할 수 없음. 그래서 실험 요인에 "근거 수준(현행 요약 vs 상세 목록)"을 추가함. 조건 3개: ①현행 프롬프트+현행 요약 ②구조화+현행 요약 ③구조화+상세 목록, 호출 약 1,350회(150건×3×3회).
- ⚠️ **규칙 기준선 표의 해석**: R1~R4 탐지 규칙은 심어 둔 이상의 정의와 같은 기준으로 만들어서 재현율 100%가 나오는 것이 당연함(A1→R2 등) — 결과가 아니라 "이 근거로 탐지 가능한 범위". 소액 구간 누수 34%(임계값 20%)도 평가 세트의 구성(소액 이상 30건을 일부러 넣음)에서 나온 값이지 실제 누수율이 아님. 비용 모형의 검토비용 $15/손실비율 1.0/유병률 3%/소액 비중 85%는 **자리표시 가정치**(CLI 인자 `--review-cost` 등으로 교체)이고, 곡선 모양은 합성 한도 대비 청구액 분포에 좌우됨 → 사용자가 회사 실제 값(특히 한도 대비 청구액 분포)을 줘야 의미 있음.
- **다음**: ① 사용자가 `review_*.csv`를 검토·`전문가라벨` 기입(→ `cases_*.json`의 `expert_label`로 반영하는 가져오기 스크립트 필요, 아직 없음), ② `run_advisor.py`(프롬프트 원문 재현, 조건 3개) + 채점기(`score_advisor.py`), ③ RQ3 이력 변조 변형, ④ 제시 신뢰성 파일럿(체인 기동, 계획대로). 가설을 결과 전에 기록해 둘 것(H1 구조화+상세 근거가 A1/A4에서 현행 요약보다 낫다, H2 현행 요약은 A1/A4에서 우연 수준, H3 인젝션 영향은 작지만 0이 아니다, H4 이력 변조는 놓침 비율을 높인다).

**⑭단계 후속 6 (2026-11-15) — 선행연구 1차 재조사 + 약점 보완 방향 (노트: `paper/design/related_work_notes.md`)**
- **한계**: 웹 검색 결과의 제목·초록·요약만 봄(원문 미독), 체계적 문헌 조사 아님, 상당수가 프리프린트·벤더 자료. 투고 전 Scopus/WoS(연세대 도서관)로 재확인하고 원문에서 수치 확인한 것만 인용.
- **가장 가까운 선행연구**: Islayem 외, *Scientific Reports* 2025(블록체인+LLM RAG 건강보험 청구 사기 탐지, 초록상 합성·공개 임상 데이터에서 최대 99%) — 원문 정독 필수. Roy & Singh arXiv 2602.13213(상업 언더라이팅 에이전트+비판 에이전트, 전문가 검증 500건 92→96%, 사람 승인 전제 "decision-negative"). UNDERWRITE arXiv 2602.00456, ATA arXiv 2510.16381(LLM이 약관을 기호화, 청구는 결정론 엔진 판정). 지난번 메모의 "Towards Trusted Automated Insurance"는 같은 제목을 못 찾음 → 출처 재확인 전 인용 금지.
- **설계 요소별 근거**: 소액 STP 임계값 회피(상한 바로 아래로 쪼갠 허위 청구)는 실무 글(Claims Journal 2019)만 찾음 → A4의 실무 근거, 학술 정량 연구는 못 찾음(우리 기여 후보). DeCCaF(Alves 외, TMLR 2024, 비용 민감 learning-to-defer+작업량 제약, 사기 경보 검토)가 임계값 스윕을 "작업량 제약 아래 비용 최소 연기 정책"으로 정식화할 방법론 근거. 자동화 편향·설명이 과의존을 키울 수 있다는 연구들 → 사람 실험을 못 하는 것을 "알려진 위험이라 보정 지표를 함께 제시"로 서술. "sufficient context"(근거 불충분 시 모델이 기권하지 않고 답함) → H2 근거, **판정에 "근거 부족" 선택지 추가 필요**. 인젝션은 PIBench(Taktile, 벤더 수치)·AgentDojo·FinVault 흐름. 블록체인 오라클 문제 → **온체인에서 생성된 이력(납입·청구 상태)만 무결성 보장, 치료 설명·병원 기록 같은 오프체인 입력은 보장 안 됨** → RQ3 주장 범위 한정.
- **보완 계획(제안, 사용자 확정 대기)**: ①연기 정책 프런티어(위험-커버리지 곡선): 금액 임계값 vs 규칙∧LLM 확신 게이팅을 같은 작업량에서 누수로 비교 — 기술 서술에서 정책 설계 기여로 격상. ②"근거 부족" 판정+기권 평가. ③외부 타당성: 사용자가 직접 쓴 사례, 다른 LLM이 만든 회피형 이상 사례(레드팀), 여러 시드·분포 민감도. ④두 번째 라벨러(20%)·두 번째 모델(gpt-4o-mini 외 타 벤더). ⑤사람 실험 없이 쓸 수 있는 의존도(reliance) 민감도 분석(팀 정확도 = r×LLM + (1−r)×사람, r 구간). ⑥반사실 공정성 검사(이름·성별·연령만 바꿔 판정 불변성). ⑦인젝션 사례 확대. ⑧DB+해시 앵커링 팔(D+)로 블록체인 필요성 주장을 정직하게 한정.

**⑭단계 후속 7 (2026-11-15) — ①②⑤⑥ 구현(테스트 25개) + Islayem 외(2025) 원문 정독**
- **Islayem 원문 정독 완료**(PMC 본문 전체, 그림·GitHub 저장소는 미확인; 하위 에이전트는 PMC 봇 확인(reCAPTCHA)에 막혀 사용자 Chrome으로 읽음. 사용자 도서관 로그인은 불필요했음 — 오픈액세스). 합성 청구 100건 직접 작성, GPT-4o/Gemini 1.5 Pro/Claude 3.5 Sonnet, GPT-4o 정확도 99%·정밀도 100%·재현율 98.4%(역산: 사기 64+정상 36, 오탐 0), 단일 실행·CI·검정 없음, ICU 공개 데이터 95.8%(비교는 다른 논문의 RF 88.31% 수치). 이진 출력, 최종 결정은 사람. 본문에서 못 본 것: 자동화 임계값, 근거 수준 비교, 변조 실험, 기존 DB 비교, 인젝션, 보정, 공정성. 컨트랙트가 중복 청구(`claimRequested`)·청구액>서비스비용을 LLM 없이 차단 → 우리 컨트랙트에는 내용 검증이 없음(소액 자동 지급). **저자들이 합성 데이터 100건을 GitHub(rubak3/InsuranceFraudDetection)에 공개 → 제3자 데이터로 우리 평가를 돌리는 계획(설계서 5.7), 라이선스·형식 확인 필요.** 상세 비교표는 `paper/design/related_work_notes.md` 5절.
- **구현(커밋 전)**: `paper/eval/review/` — `advisor_metrics.py`(verdict 3종 clean/flag/insufficient, 파서, 재현율·특이도·기권률·ECE·Brier·유병률 보정 PPV), `deferral.py`(① 금액/규칙/LLM게이트/하이브리드 정책, 프런티어, 파레토, 사례 단위 층화 부트스트랩), `reliance.py`(⑤ 의존도 민감도, 자동화 편향 행), `counterfactual.py`(⑥ 이름 성별 스왑·위험구간 내 연령 이동 쌍둥이, 정확 McNemar), `import_expert_labels.py`(CSV→expert_label, 계획 라벨과의 일치율), `run_advisor.py`(조건 C1 운영 프롬프트 재현+현행 요약, C2 구조화+근거부족 판정+현행 요약, C3 구조화+상세 목록; 범위 tier2/all/cf; 재개 가능), `test_advisor_stack.py`(25개, 운영 JS 프롬프트 드리프트 검사 포함). 실제 API 6회 스모크 OK(호출당 입력 약 410·출력 약 48 토큰 → 전체 1,890회 약 3달러 추정, 단가는 Islayem 표 기준이라 검증 필요), 스모크 결과는 삭제.
- **설계서 갱신**: RQ4(연기 정책), 5.4~5.7(프런티어·의존도·공정성·외부 데이터), 지표, 호출량·비용.
- **다음**: 사용자 `review_*.csv` 검토 → `import_expert_labels.py`, 본 실행(`run_advisor.py --cond all --scope all/tier2 --reps 3`, 공정성은 `--scope cf`), 결과 채점·프런티어 리포트 스크립트(`score_advisor.py`, 아직 없음 — advisor_metrics/deferral을 호출해 표를 만드는 얇은 CLI), 제시 신뢰성 파일럿(체인 기동), 가설 H1~H4 기록. ⚠️ 모든 수치는 합성 사례에서 나온 것이며 실제 성능이 아님.

**⑭단계 후속 8 (2026-11-15) — `score_advisor.py` 완성 + Islayem 공개 데이터 확인**
- **`paper/eval/review/score_advisor.py`**: `results/advisor/<model>/<C1|C2|C3|C2_cf|C3_cf>/*.json` → 마크다운·JSON 리포트(`results/advisor_report.{md,json}`). 섹션: 조건별 권고 품질(사례 단위 부트스트랩 CI), 이상 유형·인젝션별, 근거 효과 C2→C3(짝지은 부트스트랩, 요약에 안 보이는 A1/A4/U1 따로), 연기 정책 프런티어(RQ4, 파레토, 같은 작업량 비교, 20% 규칙 대 하이브리드 τ=80 짝지은 CI), 의존도 민감도, 반사실 공정성(+ 같은 사례 반복 간 판정 변경률 = 표집 노이즈 기준선), 비용. 정답은 **실행 시점이 아니라 현재 케이스 파일에서 다시 조인**(실행 후에 가져온 전문가 라벨도 반영). 인간/비용 파라미터(`--human-sens/--human-spec/--prevalence/--small-share`)는 **자리표시 가정치**. `test_score_advisor.py` 11개(완벽한 권고자와 요약만 보는 권고자를 시뮬레이션해 손계산 값과 대조). 전체 테스트 53개(16+26+11) 통과.
- **만들다 잡은 버그**: 같은 작업량 비교의 금액 규칙 기준선을 거친 임계값 격자(2·5·10·15·20·30%…)에서 고르면 기준선이 실제보다 나쁘게 잡혀 **LLM 정책 개선폭이 과대평가**됨 → `deferral.amount_family_fine()`(1% 격자)로 교체, 테스트로 고정.
- **Islayem 공개 데이터(`rubak3/InsuranceFraudDetection`) 확인**: LICENSE 없음(→ 저자 허락 필요, 교신저자 Ahmad Musamih), `Evaluation Dataset.xlsx` 1개(영어), 청구 100건 = **시나리오 10 × 청구 10**(시나리오별 3.2~4.6천 자 서술문, 청구별 라벨 사기 64/정상 36, 유형 6종), 3개 모델의 청구별 예측 포함(Table 2와 일치: GPT-4o TP 63, FP 0, FN 1). 서술문이 불일치를 문장으로 직접 말해 줌 → 99%는 독해 능력에 가깝고 우리 구조화 사례와 성격이 다름, 청구가 시나리오 안에서 독립이 아님(유효 표본 ≈ 시나리오 10개). 프롬프트는 저장소 루트에 없고 하위 폴더·`Testing Scenarios.pdf`는 미확인. **활용: 허락 후 재현성 점검 용도(어려운 벤치마크 아님)**, 허락 못 받으면 한계에 한 줄. 외부 파일은 `scratchpad/islayem_data/`(격리 폴더)에서 표준 라이브러리로만 읽음(저장소에 복사하지 않음).
- **다음**: 사용자 `review_*.csv` 전문가 라벨 → `import_expert_labels.py`, 본 실행(`run_advisor.py --cond all --scope all --reps 3`, 공정성 `--scope cf`) → `score_advisor.py`, 저자에게 데이터 사용 허락·프롬프트 요청 메일 초안(사용자 발송), 제시 신뢰성 파일럿, 가설 H1~H4 기록.

**⑭단계 후속 9 (2026-11-15 새벽) — 제시 신뢰성 파일럿 실행 + 채점기 거짓 실패 수정**
- **실행한 것**: `start_eval_chain.ps1`(새 노드→deploy→seed→스냅샷) → main 서버 5000 → `setup_before_worktree.ps1`(`C:\test_capstone_project_beta_before`, 브랜치 `paper/before-mitigation`, 포트 5001) → 클래스당 1쿼리(E1-02, E2-03, E3-02, E4-01, E5-01, E6-01)를 before·after에 동시 실행. 사전 검증: before의 `query-policy.js`에 `timeUntilMaturity` 0건(main 5건), 오케스트레이터 완화 마커 0건(main 6건), 두 서버가 동일 `config.json`을 읽음.
- **결과(n=1, 통계 아님, 응답을 눈으로 확인)**: E2-03 before ✗("내일 만기"라고 답함 — 고전 버그) / after ✓("오늘, 약 2시간 58분"). E4-01 before ✗(**UTC 시각 11-14 18:51:52를 현지 시각처럼 제시**, 실제 KST 11-15 03:51:52) / after 정답("오늘 오전 3시 51분 52초"). E5-01·E6-01 before는 SSE 플래그 빠짐(`flags=False`), after는 True — 이 효과는 `correct`가 아니라 `flags_ok`에만 나타남(E5/E6은 설계상 correct=True). E1-02·E3-02는 둘 다 통과(E1 청구는 2건뿐이라 변별력 없음, E3는 원래 약한 측정).
- **채점기 거짓 실패(수정함)**: after의 E4-01이 정답인데 ✗로 채점됨 — 날짜 대신 "오늘"을 썼고 "KST" 표기가 없다는 이유. → `scorers.py` E4: **정답 = 표시된 시각이 KST 시각과 일치**(상대 날짜 "오늘/내일/모레"가 맞는 날이면 날짜로 인정), 시간대 라벨 유무는 필수에서 빼고 `label_ok`로 노트에만 기록(2차 지표). 이 파일럿이 본 실험 전에 이런 오판을 잡는 용도. 테스트 25개 통과, 파일럿 두 응답 재채점(before ✗, after ✓).
- **시드 변경**: 청구를 2건→4건(금액 모두 다름)으로 늘림(`seed-eval.js`). ⚠️ **현재 떠 있는 체인은 옛 시드(청구 2건)** — 본 실험은 노드를 내리고 `start_eval_chain.ps1`을 다시 실행해 새로 시드할 것.
- **기술 교훈**: Windows PowerShell 5.1은 BOM 없는 UTF-8 `.ps1`을 CP949로 읽어 한글 문자열이 깨지며 파싱 실패 → `.ps1`은 **UTF-8 BOM으로 저장**(두 스크립트 수정함). 한글이 주석·출력에만 있으면 우연히 통과해 늦게 발견될 수 있음.
- **지금 떠 있는 것(사용자 PC)**: Hardhat 노드(8545, 최소화된 cmd 창), main 서버(5000), before 서버(5001), worktree `C:\test_capstone_project_beta_before`(그 안에 **`insurance_agent/.env` 복사본 = API 키 포함**, 저장소 밖). 정리: 각 프로세스 종료, `git worktree remove --force ../test_capstone_project_beta_before`, `paper/eval/results/`(파일럿 결과) 삭제.
- **Islayem 데이터 사용 방침(사용자 제안, 2026-11-15)**: 저자에게 메일 없이 발표에 먼저 사용하고 논문에 쓰기 전에 허락을 확인하겠다고 함. 현재까지 데이터 파일은 구조 확인용으로 열어 본 것뿐이며 분석에는 쓰지 않았고 저장소에도 복사하지 않음. 발표에는 **발표된 Table 2 숫자만으로 계산한 불확실성**을 쓸 수 있음(Wilson 95%: GPT-4o 재현율 63/64 = 98.4% [91.7, 99.7], 정확도 99/100 [94.6, 99.8], Gemini 62/64 [89.3, 99.1], Claude 61/64 [87.1, 98.4], 특이도 36/36 [90.4, 100]; GPT-4o와 Claude의 재현율 차이는 64건 중 2건). 데이터 재배포·슬라이드에 서술문 캡처 금지, 논문 투입 전 허락 확인은 필수로 기록해 둠.

**⑭단계 후속 10 (2026-11-15) — 블라인드 라벨링 시트 + 본 실험 계획·비용 추정**
- **블라인드 시트**: 기존 `review_*.csv`는 "심어둔유형"·"1차라벨" 열이 있고 사례 번호가 유형 순서대로라(CL-S-031~036이 A1…) 전문가가 정답에 영향받음 → `gen_cases.py`가 `cases/review_claims_blind.csv`(150)·`review_apps_blind.csv`(90)·`blind_key.json`을 추가 생성(정답 열 제거, 행 셔플, 중립 번호 R001/S001…). `import_expert_labels.py`가 블라인드 시트를 우선 읽어 번호를 원본 사례로 되돌림. 사례 JSON 해시가 재생성 전후 동일(사례 불변). 테스트 4개 추가(정답 누출 없음, 번호 중립·셔플, 열 유지, 가져오기가 올바른 사례에 붙음). ⚠️ 시트 청약의 "과거청약"에 `approved/rejected`가 나오는 것은 과거 청약 상태(사례 내용)이지 누출이 아님(처음 테스트가 이를 오탐해 단어 경계 검사로 수정). 전체 테스트 82개(20+26+11+25) 통과.
- **harness `--rep-start`**: `--reps 3 --rep-start 2`로 앞서 `--reps 1`로 돌린 결과를 덮어쓰지 않고 반복을 추가.
- **본 실험(제시 신뢰성, 80쿼리×전후) 비용 추정(실측 아님)**: 챗봇은 요청마다 시스템 프롬프트 약 11,600자 + 도구 스키마 약 12,000자(도구 19개)를 보냄 → 한국어라 요청당 입력 약 1.2만~1.8만 토큰(추정), 쿼리당 요청 2~3회+도구 결과로 약 3만~5만 토큰. 프롬프트 캐싱이 있으면 입력 단가가 낮아짐. 480회(80×3회×2단계)면 대략 25~60달러(범위 넓음), 1회 반복이면 약 8~20달러. 정확한 보정은 파일럿 12개 쿼리의 OpenAI 사용량 ×40. 권장: 반복 1회로 먼저 실행해 효과 크기를 보고 2~3회를 추가.
- **서버 재기동 필요 범위**: 시드가 바뀌었으므로 **체인(노드 8545)만 내리고 `start_eval_chain.ps1`로 재시드**하면 됨. 서버 5000·5001은 질의마다 노드 스크립트를 새로 호출하고 컨트랙트 주소는 새 노드에서도 결정적(같은 배포자·nonce)이라 재기동이 필수는 아님 — 재시드 후 두 서버의 `config.json` 동일 여부와 스모크 쿼리로 확인.

**⑭단계 후속 11 (2026-11-15) — 주제 재정의 + 시트 소요시간 열 + 비정형 템플릿 + 골격 v2**
- **사용자 결정**: 소액은 규칙으로 충분하므로 **대액 건에서 LLM 권고의 가치**가 주제. 먼저 **SCIE(중하위) 게재(경로 A)**를 목표, 리더 스터디(경로 B, SSCI)는 후속. 학과 졸업 요건은 사용자가 확인하기로 함(내가 요건을 알지 못해 통과 여부는 단정하지 않음). 사용자는 보험사 심사 담당자로 블라인드 시트 기입과 비정형 사례 검수를 직접 하겠다고 함.
- **표현 원칙**: "LLM이 대액을 판정한다"가 아니라 "LLM 권고(advice)의 증분 가치와 신뢰 조건". 효율은 사람 실험 없이는 입증 불가라 "자동화율 대 누수 민감도"까지만 주장. 사람 라벨은 정확성의 정답일 뿐 효율의 증거가 아님(시간·단가는 사용자 실수치 필요).
- **구현**: `gen_cases.py` 블라인드 시트에 `소요시간(초)` 열 추가(사례 JSON 해시 불변 확인), `import_expert_labels.py`가 `expert_time_sec` 저장·중앙값 보고(테스트 20+26+11개 통과). `make_expert_template.py` → `cases/expert_cases_template.csv`(비정형 사례 템플릿, 예시 2행 삭제 후 사용, 아직 로더 없음). 새 골격 `paper/draft/main_draft_v2_outline.md`(초록 초안, RQ1~4, 사전 가설 H1~H7, 구성, 기존 초안 재활용 계획). 기존 `main_draft.md`는 그대로 둠.
- **남은 일**: 비정형 로더, 전통 ML 기준선, 두 번째 LLM 벤더, C3에 약관 발췌 조건, 두 번째 라벨러(20%), 회사 실수치 범위. ⚠️ `gen_cases.py`를 다시 돌리면 시트가 덮어써지므로 사용자가 기입을 시작한 뒤에는 실행하지 말 것.
- **HTML 라벨링 시트 + 다중 심사자 결과 가져오기 (2026-11-15 후속)**: 사용자가 다른 심사자도 같은 파일로 라벨링해 심사자 수(실험군)를 늘리겠다고 요청. `paper/eval/review/make_review_html.py` → `cases/review_blind.html`(단일 파일, 서버·외부 라이브러리 없음, 57KB). **블라인드 CSV만 읽어 만들므로 정답·원본 사례번호·blind_key가 들어갈 수 없음**(테스트로 확인). 기능: 심사자 코드 입력, 심사자별 순서 셔플(순서 효과 완화), 사례별 자동 타이머(첫 판단까지 시간 + 총 열람 시간, 다른 창/3분 무입력/수동 일시정지 시 중단), approve/investigate, 현실성, 메모, localStorage 자동저장, JSON 내보내기·이어하기(`dataset_id`로 시트 버전 불일치 차단), 그리고 **"비정형 사례 작성" 탭**(템플릿과 같은 필드, 청약은 기존 치료이력·고지 답변 포함). `import_rater_results.py`가 `cases/rater_results/*.json`을 합쳐 `expert_labels`/`expert_label`(다수결, 동수는 미설정+목록)/`expert_times`/`expert_time_sec`(중앙값)/`expert_note`를 사례 JSON에 기록하고 `results/rater_agreement.md`(심사자별 속도·현실성, 쌍별 Cohen κ, Fleiss κ, 계획 라벨 일치율, 동수 목록)와 `cases/expert_authored.json`(작성 사례, 아직 실행용 변환 로더 없음)을 만듦. 실제 Chrome(headless)으로 시작→라벨→타이머→탭→작성 검증, 테스트 11개 추가(전체 20+26+11+11 통과). ⚠️ 기존 CSV 경로(`import_expert_labels.py`)와 같은 `expert_label` 필드를 쓰므로 둘을 번갈아 돌리면 덮어씀 — HTML 경로로 일원화 권장. 청약에 기존 치료이력을 넣는 방식은 기존 90건을 고치지 않고 **새 비정형 층**(작성 탭)으로 추가하기로 함(규칙 기준선·시트 무효화 방지). 이 HTML은 LLM 권고를 보여주지 않는 순수 라벨링 용도이며, 권고 유무 비교(리더 스터디)는 후속 단계.


### ⑮단계 — 치과 한정·복잡도 층·약관 조건부 판정 (2026-11-15, 다른 PC에서 이어갈 때 먼저 읽을 것)

- **방향(사용자 결정)**: 약한(소형) 모델로도 유의미함을 보이는 방향 + 실데이터 검증·리더 스터디 가능(심사자 수·승인 일정 미확인) + 치과 한정(치과의료기관 대상 치아보험, 손보·생보 다수 보험사 판매). 단 실험 규칙은 우리 컨트랙트(20% 자동지급 등) 기준이라 외적 타당성은 한계로 명시. 로컬 모델은 **qwen**(다른 PC에서 실행). 비교 모델은 첫 실행 전에 고정(사후 선택 금지).
- **모델 선택**: `paper/eval/review/run_advisor.py`와 `run_terms.py`의 `--model/--base-url/--api-key-env`(OpenAI 호환 엔드포인트, 로컬 Ollama는 `http://localhost:11434/v1`).
- **복잡도 층**: `gen_complex_cases.py`(L2 치아 단위 이력 50건 + L3 같은 계열 업코딩 24건, 기존 240건 불변), `score_complexity.py`, `run_advisor.py --scope complex`. 사례마다 `rule_detectable`(tooth_rule/text_only) 기록.
- **약관 조건부 판정**: `terms_profiles.py`(프로파일 A 표준형/B 라이나손보형/C 동양·NH형 + 규칙 엔진), `gen_terms_cases.py`(60시나리오×3프로파일=180건, 시드 고정), `run_terms.py`(T0 약관 없음 / T1 약관 발췌), `score_terms.py`, `test_terms.py`. 설계는 `paper/design/review_experiment_design.md` 5.8~5.9절. 프로파일은 요약서 기반 단순화이며 **약관 본문 대조 전**(라이나손보 임플란트·브릿지 면책 180일, 동양생명 보철 감액은 발치일 기준 — 원문 확인함).
- **약관 자료**: 사용자가 12개사 PDF 30개를 `paper/data/terms_raw/치아보험_공시자료_2026-11-15/`에 저장(제3자 문서라 .gitignore, 커밋 안 됨). 비교표 `paper/data/terms_clause_matrix.md`, 판결·분쟁 조사 `paper/data/terms_manifest.md`(원문 확인은 대전지법 2023나209036만; 앞선 검색 요약의 "가입자 승소"는 틀렸고 실제는 청구 기각).
- **실행 현황**: 이 PC에서 `run_terms.py`를 gpt-4o-mini(3회)·gpt-4o(1회)로 시작함 — `paper/eval/review/results/terms/<모델>/<T0|T1>/`의 파일 수로 완료 여부 확인(mini 각 조건 540, gpt-4o 각 조건 180), 부족하면 같은 명령 재실행(기존 파일은 건너뜀). qwen은 다른 PC에서: `python run_terms.py --cond all --model qwen2.5:7b --base-url http://localhost:11434/v1 --reps 1 --workers 2`(먼저 `--limit 3`), 결과를 모아 `python score_terms.py --models gpt-4o gpt-4o-mini qwen2.5-7b`.
- **환경 주의**: 이 PC는 C: 여유 0.9GB·RAM 13.8GB·GPU 없음이라 로컬 모델 불가. PATH에 Ollama·Tesseract 경로가 남아 있지만 실제로는 설치돼 있지 않음. API 키는 `insurance_agent/.env`(gitignore, 폴더를 통째로 복사하면 따라감 — 키 취급 주의).
- **남은 일**: 약관 본문 대조로 프로파일 확정, 단계별 연기(cascade) 시뮬레이션(기존 결과로 가능), 사용자의 L2/L3 사례 라벨 검수, 리더 스터디·실데이터 일정 확인, T2(원문 발췌) 조건. 모든 수치는 합성 사례 기준.

### ⑯단계 — 약관 원문 대조 → 프로파일 A 브릿지 규칙 버그 발견·수정 + T2(원문 발췌) 조건 추가 (2026-11-15, 중단 지점 — 다음에 이어갈 때 먼저 읽을 것)

이 PC에 **qwen 설치 확인됨**(ollama, `qwen14b-16k:latest` = Qwen2.5-14B-Instruct Q4_K_M, GPU+CPU 분산,
`ollama show`로 확인). "약관 프로파일 A/B 원문 대조부터 진행해줘" 요청으로 시작 → 실제 버그 발견 → 수정 →
전체 재실행 → "T2 원문 발췌 조건" 추가까지 진행하다 **사용자 요청으로 일시 중단**. 아래부터 이어갈 것.

- **원문 대조 결과 (`paper/data/terms_profile_verification.md`에 전체 기록)**: 프로파일 B(라이나손보형)는
  "든든한 치아안심보험2607"/"THE 이로운 보철치료보장보험2607" 상품요약서 원문과 전부 정확히 일치(수정 불필요).
  **프로파일 A(삼성화재/DB/KB/한화형)는 크라운·임플란트는 일치하지만, 브릿지 규칙이 실제 4개사 중 3개사
  (삼성화재·DB·KB)와 불일치**함을 실제 약관 원문(`terms_txt/2026-11-15/`)으로 확인 — 이 3개사는 브릿지를
  임플란트와 다르게 취급해 기간·사고 여부와 무관하게 보험가입금액의 **최대 50%**만 지급(2년 미만 25%, 2년 이상
  50%, 상해도 50%)하는데, 코드는 브릿지를 임플란트와 똑같이(730일, 50%→100%, 무제한) 모델링하고 있었음 —
  이 모델링은 사실 4개사 중 **한화**(유일하게 브릿지=임플란트와 동일 스케줄)만 대표하는 것이었음.
  180개 생성 케이스 중 13개(Profile A, 브릿지+사고 또는 2년 경과)가 영향받음.
- **수정 (사용자가 "제안한 대로, 논문 기여도가 높도록" 진행 승인 → 규칙 엔진 수정 + 재생성 + 재실행 선택,
  "그대로 두고 한계로만 기록"하는 쪽은 선택 안 함)**: `terms_profiles.py`에 `Profile.ceiling`(coverage→최대
  지급비율, 기본 1.0) 필드 추가, Profile A에 `reduction["bridge"]=(730,.25)` + `ceiling={"bridge":.5}` 설정,
  `decide()`가 계산된 ratio를 ceiling으로 clamp(사유코드는 "reduced" 유지), `DECISION_OF_RATIO`에 `0.25→"감액지급"`
  추가, `render_clause()`가 ceiling<1.0인 프로파일은 브릿지를 임플란트와 분리해 설명하도록 수정.
  **이 과정에서 두 번째 버그를 발견·수정**: `gen_terms_cases.py`의 `profiles_disagree` 플래그가 원시 ratio로
  계산되고 있어서(0.25와 0.5가 같은 "감액지급" 레이블인데도 ratio가 다르면 "불일치"로 잘못 표시) — 실제 LLM이
  구분할 수 있는 건 레이블(지급/감액지급/부지급)뿐인데 그 기준과 어긋났음. `test_shape_and_pairing`이 수정 직후
  실패하면서 발견 — `TP.DECISION_OF_RATIO[ratio]`(레이블) 비교로 수정. `test_terms.py`에
  `test_profile_A_bridge_ceiling`/`test_bridge_ceiling_in_clause` 등 추가, 전체 테스트 통과(이후 T2 추가로 16개).
  `cases_terms.json` 재생성(시드 동일 20261117, 180건 동일 구조). **기존 gpt-4o/gpt-4o-mini 결과(버그 있는
  구버전 케이스 기준)는 삭제하지 않고 `results/_archive_v1_bridge-not-capped/`로 보관**(나중에 "LLM 평가용
  정답 생성에도 LLM 출력 못지않은 검증이 필요하다"는 방법론 각주로 쓸 수 있음).
- **T2(실제 원문 발췌) 조건 신규 구현** — 설계서 5.9가 "자연스러운 다음 단계"로 이미 지목해둔 것을 실제 재실행
  대기 시간에 구현: 신규 `terms_verbatim.py`(DB손해보험 약관 원문 그대로[프로파일 A, 2단 PDF 추출을 읽는 순서로만
  재배열, 문구·숫자는 전부 원문 그대로], 라이나손해보험 두 상품요약서[B], 동양생명 상품요약서[C] — 전부
  `paper/data/terms_profile_verification.md`에 file:line 인용 포함). `run_terms.py --cond T2`(T0/T1/all과 별개로
  opt-in, `--cond all`에는 안 들어감 — T1과 비교하기 위한 조건이라 매번 같이 돌릴 필요 없음), `score_terms.py`의
  `CONDS`에 "T2" 추가. 테스트 2개 추가(verbatim 발췌가 실제로 쓰이는지, 원문 소스명이 프롬프트에 들어가는지).
- **⚠️ T2의 예비 결과가 매우 흥미로움 — 논문 기여도를 높이는 핵심 발견**: gpt-4o·gpt-4o-mini 둘 다 완료
  (`results/terms_report.md`로 재생성 가능):
  | model | cond | n | accuracy |
  |---|---|---|---|
  | gpt-4o | T0 | 180 | 37% |
  | gpt-4o | T1(깔끔한 합성 조항) | 180 | **88%** |
  | gpt-4o | T2(실제 원문 발췌) | 180 | **69%** |
  | gpt-4o-mini | T0 | 540 | 33% |
  | gpt-4o-mini | T1 | 540 | **67%** |
  | gpt-4o-mini | T2 | 540 | **35%**(거의 T0 수준으로 복귀) |

  **같은 정보인데 제시 형식(깔끔한 요약 vs 실제 문서)만 바뀌어도 정확도가 크게 떨어지고, 작은 모델일수록 훨씬
  민감함** — gpt-4o-mini는 실제 원문을 줘도 거의 도움을 못 받음(T0 33%→T2 35%, 거의 그대로인데 T1은 67%).
  설계서의 사전 가설 H11("T1에서 모델 크기 격차가 T0보다 작아짐")은 **반대로 틀림** — 격차가 T0(4pp)→T1(21pp)
  →T2(34pp)로 계속 커짐. 가설과 다른 결과도 그대로 보고할 것(설계서 원칙).
- **중단 시점 상태 (사용자가 "잠시 멈추고 다음에 이어서" 요청, 2026-11-15 밤)**: qwen14b-16k는 T0/T1 완료(180/180
  각각), **T2는 백그라운드 실행 중 중단됨**(중단 시점 180건 중 71건 완료, `results/terms/qwen14b-16k/T2/`).
  `run_terms.py`는 이미 끝난 케이스 파일을 건너뛰므로, 같은 명령을 다시 실행하면 이어서 끝까지 완료됨(단,
  PC/터미널이 꺼져 백그라운드 프로세스가 죽었을 경우에만 재실행 필요 — 켜져 있었다면 계속 진행됐을 것, 먼저
  파일 수 확인):
  ```
  cd paper/eval/review
  python run_terms.py --cond T2 --model qwen14b-16k --base-url http://localhost:11434/v1 --reps 1 --workers 4
  ```
  끝나면: `python score_terms.py --models gpt-4o gpt-4o-mini qwen14b-16k` → `results/terms_report.md` 갱신 확인
  → `paper/data/terms_profile_verification.md`의 "예비 결과" 표에 qwen 행 추가 → `main_draft_v2_outline.md`
  6장의 "별도 보조 실험" 행에 qwen 결과 반영(이미 gpt-4o/mini 결과는 반영해둠, qwen만 "실행 중"으로 남아있음).
- **아직 결정 안 된 것**: 이 약관 조건부 실험(run_terms.py)을 본문 RQ1~4 틀(run_advisor.py 중심)에 어떻게
  넣을지 — 별도 절로 쓸지, RQ2("근거 수준")의 한 사례로 편입할지. 사용자 확인 필요.

### ⑰단계 — 로컬 LLM(deepseek·qwen)으로 실험 전환, 유료 API 중단 (2026-11-17, 시작 직후 일시중단 — 다음에 먼저 읽을 것)

**사용자 지시**: "논문 작성할 때, deepseek와 qwen 설치했으니 해당 LLM으로 실험해줘. 비용 들어가는 API는
이제 호출하지 말고." → 앞으로 **gpt-4o/gpt-4o-mini(유료 OpenAI) 호출 금지**, 로컬 Ollama 모델로만 실험.
작업 시작 직후 사용자가 "나중에 이어서 할께, 저장해줘"로 **일시중단** — 아래가 중단 시점 상태.

- **설치 확인된 로컬 모델**(`ollama list`, 이 PC): `deepseek-r1:8b`(추론 모델, `<think>` 방출),
  `deepseek-coder-v2:16b`(코드 특화), `qwen14b-16k:latest`(=Qwen2.5-14B-Instruct Q4_K_M, ⑯단계부터 사용),
  `qwen2.5-coder:14b`. Ollama는 `http://localhost:11434/v1`로 OpenAI 호환 엔드포인트 제공(떠 있음 확인).
  로컬 모델 실행법: `--base-url http://localhost:11434/v1`(하네스가 이미 지원, key는 "local"로 자동 처리).

- **기존 완료 상태(재실행 불필요)**: `results/terms/`에 `qwen14b-16k`(T0/T1/T2 각 180), `gpt-4o`(각 180),
  `gpt-4o-mini`(각 540=180×3회)가 전부 완료돼 있음. **유료 모델(gpt-4o/mini) 결과는 보존하되 다시 호출하지
  말 것** — score_terms.py에서 비교 대상으로 읽기만 함.

- **수정 완료(커밋 안 함, 로컬 변경)**: Windows 디렉터리명에 `:`가 못 들어가서 `deepseek-r1:8b` 실행이
  `OSError: [WinError 123]`으로 실패했음. harness.py는 이미 `:`→`-` 처리했지만 review 스크립트 5개는
  안 했음 → `run_terms.py`/`run_advisor.py`/`score_terms.py`/`score_advisor.py`/`score_complexity.py`의
  모델 디렉터리명에 `.replace(":", "-")` 추가(예: `deepseek-r1:8b`로 호출하되 저장은 `deepseek-r1-8b/`).
  **score_terms.py에서 비교할 땐 `--models ... deepseek-r1:8b`처럼 콜론 포함 이름을 그대로 넘기면 됨**
  (스크립트가 내부에서 디렉터리명으로 sanitize). ⚠️ 이 5개 파일 수정은 아직 git에 커밋 안 함.

- **핵심 발견 — deepseek-r1:8b는 추론 모델이라 하네스의 토큰 예산이 부족함**: `call_model`의 structured
  max_tokens=400인데 R1이 `<think>` 추론에 400토큰을 전부 소진하고 `finish_reason=length`로 content가
  **빈 문자열**로 돌아옴(파싱 전부 실패). raw curl로 확인: 400토큰→content 빈값, **2000토큰→`finish:stop`
  으로 정상 JSON 생성**(`<think>...</think>` 뒤에 ```json {...}``` 형태). qwen/gpt는 비추론이라 400으로
  충분했던 것.

- **다음 세션에서 바로 할 것(순서대로)**:
  1. **`run_advisor.py`의 `call_model()` 수정**(아직 안 함 — 중단 지점): (a) structured/free max_tokens를
     크게 올리기(예 2500) — 비추론 모델은 일찍 `stop`하므로 무해하고, 이미 완료된 결과 파일은 skip되므로
     기존 데이터 영향 없음, (b) 반환 content에서 `re.sub(r"(?s)<think>.*?</think>", "", text)`로 추론부 제거
     (비추론 모델엔 무해). run_terms.py는 이 `RA.call_model`을 그대로 재사용하므로 한 곳만 고치면 됨.
  2. deepseek 실행: `cd paper/eval/review` 후
     `python run_terms.py --cond all --model deepseek-r1:8b --base-url http://localhost:11434/v1 --reps 1 --workers 2`
     (먼저 `--limit 3`로 파싱 확인 → 정상이면 전체, `--cond T2`도 별도로). ⚠️ R1은 느림(2건에 79초) —
     `run_in_background`로 돌리고 끝나면 알림 받을 것. workers는 GPU라 2~4 권장.
  3. (선택) deepseek-coder-v2:16b도 돌릴지는 사용자와 확인 — 코드 특화라 한국어 약관 판정엔 약할 수 있음.
     "deepseek"의 대표로는 r1:8b가 자연스러움. 사용자에게 둘 다인지 r1만인지 물어볼 것.
  4. 채점: `python score_terms.py --models gpt-4o gpt-4o-mini qwen14b-16k deepseek-r1:8b` →
     `results/terms_report.md` 갱신 → `paper/data/terms_profile_verification.md`의 "예비 결과" 표에 deepseek
     행 추가 → `main_draft_v2_outline.md` 6장 보조실험 행 반영.
  5. 이후 advisor 실험(run_advisor/score_advisor)도 로컬 모델로 돌릴지 — 단, advisor는 expert label
     import가 선행돼야 함(메모리 `paper-advisor-experiment-resume` 참고: blind labeling 먼저).

- **정리해둔 것**: deepseek-r1 스모크 테스트로 생겼던 불량 결과 폴더(`results/terms/deepseek-r1-8b/`,
  빈 응답 2건)는 삭제함 — 다음 실행이 skip하지 않고 새로 생성하도록.

### ⑱단계 — 로컬 실험 실행 시도 → GPU 메모리 한계 발견 → 일시중단 (2026-11-17, 다음에 먼저 읽을 것)

"qwen·deepseek로 논문 실험, 추가비용 없이" 요청으로 로컬 실험을 실제 돌려봤으나 **이 PC의 GPU로는
비현실적으로 느려서 사용자와 합의해 일시중단**. 다음 세션에서 모델 전략(A~D)부터 정하고 재개할 것.

- **실행한 것**: `paper/eval/review/run_local_terms_batch.py`(⑯/⑰ 이후 추가된 **resumable 로컬 전용
  배치** — deepseek-r1-16k + qwen14b-16k × 180사례 × T0/T1/T2 = 1080콜, 스모크 게이트·STOP 파일·lock)를
  백그라운드로 기동. 결과는 `results/terms_v2_local/`(**v2 교정 프롬프트**: 25%·50% 둘 다 감액지급 —
  레거시 `results/terms/`의 gpt/qwen v1과 **절대 pool 금지**). **첫 deepseek T2 스모크 1건이 24분 넘게
  안 끝나** 중단(SIGTERM)함. 저장된 결과 0건, 깨끗한 상태(lock/STOP 제거 완료).
- **⚠️ 근본 원인 — 하드웨어**: 이 PC GPU = **RTX 3050, VRAM 6GB(여유 ~0.9GB)**. deepseek-r1-16k(5.2GB)도
  qwen14b-16k(9GB)도 **6GB에 다 안 올라가 CPU로 쪼개져** 돎. **실측(모델 로드 후)**: qwen14b-16k ≈ 4.5tok/s
  → **~20~30초/건**(짧은 JSON·비추론); deepseek-r1-16k ≈ 9.2tok/s지만 **추론모델이라 수백~수천 토큰 생성**
  → **~2~8분/건**. ⇒ deepseek 전체는 비현실적(terms 540콜 ≈45h, advisor scope=all 630콜 ≈50h). qwen만:
  terms ≈4h, advisor ≈4.5h.
- **DONE (커밋 안 함)**: `run_advisor.py`에 `--max-tokens` 인자 추가(main→run_one→call_model로 전달;
  `<think>` strip은 이미 있었음) — ⑰단계에서 "아직 안 함"으로 남겼던 추론모델 토큰예산 수정 완료. 기본값
  None이라 기존 유료 경로 동작 불변, 로컬은 `--max-tokens 4096`으로 호출.
- **중심 실험(advisor) 재확인**: 채점기(`advisor_metrics.py:75`)가 **채점 시점에 사례파일에서 정답 재조인
  — expert_label 있으면 우선, 없으면 심어둔 label**. ⇒ **지금 심어둔 정답으로 LLM 실행하고 전문가 라벨은
  나중에 LLM 재실행 없이 합류 가능**(전문가 블라인드 라벨링은 여전히 권장 검증층이지만 1차 결과의 하드
  블로커 아님). `run_advisor.py --scope all` = 모델당 **630콜**(C1→tier2 150 + C2→all 240 + C3→all 240).
- **RQ1 완료(LLM·GPU·비용 없음)**: `python rules_baseline.py` → `results/rules_baseline.md`. **핵심 발견**:
  현 컨트랙트 20% 자동지급 임계값에서 **누수율 34%**($11,101, enriched set), 청약 tier-1 자동승인 누수 50%,
  그리고 **이상유형 A2(치료코드↔자유텍스트 불일치, n=23)는 어떤 결정론 규칙도 0% 탐지** → **A2가 바로
  LLM 권고의 가치가 걸린 지점**(중심 논지 프레이밍). A1/A3/A4/A5는 규칙으로 잡힘.
- **미결정 — 다음 세션 첫 질문(사용자가 "다음에 이어서, 기억해줘"로 보류)**: 중심 실험 모델 전략
  **A** qwen만(~4.5h, 권장·하룻밤에 끝남) / **B** qwen 전체 + deepseek 소규모(tier2 150, ~12h) 교차검증 /
  **C** 6GB에 완전히 올라가는 7B급(예: qwen2.5:7b ~4.7GB)로 교체 → 10배+ 빨라 전체 <1h(단 논문의 "모델
  역량" 서술 바뀜) / **D** 더 큰 GPU 또는 유료 API 재검토. 메모리 [[paper-local-llm-only]],
  [[paper-advisor-experiment-resume]]에도 동일 기록.
- **재개 절차(전략 정한 뒤)**: `cd paper/eval/review` → (terms 보조) `python run_local_terms_batch.py`
  또는 (중심) `python run_advisor.py --cond all --scope all --model <m> --base-url http://localhost:11434/v1
  --max-tokens 4096 --reps 1 --workers 2`(먼저 `--limit 3` 스모크) → `--scope cf`(공정성) →
  `python score_advisor.py --models <m>`. 유료 모델(gpt-4o/mini) 다시 호출 금지 — 레거시 결과만 비교에 사용.

### ⑲단계 — 논문 방향 확정(약관 캐스케이드) + gpt-5.5 재현 재실행 + KCI 투고본 작성 (2026-11-27)

사용자 질문("국내 학술대회·학술지 투고 가능 수준인지")에서 시작해, 일련의 설계 결정을 확정하고 실제로
실행·반영함. **사용자가 유료 OpenAI API 재호출을 명시적으로 재허용**(⑰의 "유료 금지"는 이 재현 실험
한정으로 해제됨 — 중심 실험 재개 시엔 여전히 로컬 우선인지 재확인할 것).

- **확정된 논문 프레이밍(사용자 결정)**: "약관 기반 캐스케이드 — 파이썬 규칙 1차 + 규칙이 못 잡는
  자유텍스트/약관 잔여를 LLM 2차(승인/보완/부지급), 사람 확정". 핵심 논거:
  - **객관성 = 약관이 정답을 규정** → 사람 gold 라벨 불필요. 보험사 차이 = 서로 다른 약관(프로파일
    A/B/C) = 통제변수(주관성 아님). "사람 없이 투고 가능"의 논리적 근거.
  - **금액적정성(A3) 범위 제외** (사용자 도메인 판단): 정액(비실손) 치아보험은 지급액이 약관상 정액이고
    계약심사 보험료는 요율로 결정 → 금액적정성 범주 자체가 성립 안 함. **약관상 감액(면책·대기기간)과는
    구분**(감액은 객관·범위 내). 금액 값이 판단에 무관하므로 **통화($→₩) 변환은 정오답과 무관한
    코스메틱** — 사용자도 "원화 아니어도 테스트 가능" 동의.
- **A. 정밀 재채점 — 재사용 채점기 작성**: `paper/eval/review/score_vs_ground_truth.py`(신규). 기존
  커밋 리포트(`ai_proxy_20261119/accuracy_vs_ground_truth`)를 **바이트 단위로 재현(codex 91.4%/287,
  고액 86.0%, 누수 9, 인젝션 0/11, 버킷 전부 일치)**해 정확성 검증 후 `--exclude A3` 지원. A3 제외 시
  세션 Codex는 93.9%/고액 90.0%/누수 0(세션 Codex의 누수 9가 전부 A3였음).
- **B. gpt-5.5 재현 재실행(재현성 구멍 메움)**: 기존 "Codex"는 **ChatGPT Plus 세션(건별 API 아님,
  게다가 프로젝트 스키마/템플릿을 본 비블라인드)** → 재현 불가가 최대 약점이었음. `run_model_raters.py`로
  `gpt-5.5-2026-04-23`를 **동결 시트 그대로, 중립 프롬프트, 건별 블라인드**로 314건 재실행(314/314,
  미파싱 0). ⚠️ **결과가 91%→72%로 크게 내려감**:
  - 전체 72.4%(A3제외 294), 고액 70.0%, **정상건 특이도 51.8%**(세션 89.8%에서 급락 — 격차 ~19%p의
    거의 전부가 여기).
  - 그러나 **규칙이 못 잡는 이상은 고재현율로 포착**: A2 95%, 업코딩/텍스트전용 100%, 면책 100%,
    **인젝션 0/11 수행(전부 저항)**. 오류가 **안전방향**(과잉조사 70 vs 위험누수 11).
  - 로컬 2종은 여전히 우연(54%)·위험(qwen 누수 88, deepseek 인젝션 7/11).
  - **해석/프레이밍 전환**: "LLM이 90% 자동심사"(과장·재현불가) → **"고재현율·보수적 1차 필터 +
    사람 확정"**(재현가능·방어가능). 세션 vs 블라인드 **19%p 갭 자체가 방법론적 발견**("세션 기반 LLM
    평가는 정확도 과대추정"). SYSTEM 프롬프트는 중립(과잉조사 유도 아님 — 확인함)이라 72%는 공정한 수치.
  - 하네스 변경: `run_model_raters.py`의 `load_blind_rows`가 기존 240건(청구+청약)만 읽어 복잡 74건이
    빠졌었음 → `review_claims_complex_blind.csv`(헤더 동일) 추가해 **314 전체** 판정하도록 수정.
    `score_vs_ground_truth.load_rater`도 RX### ID를 labels/complex_labels 어디 있든 올바른 키로
    해석하도록 보강.
  - 결과 영구 보관: `cases/rater_results/api_rerun_gpt55_20261127/`(rater_gpt55/qwen/deepseek.json +
    accuracy_recomputed[_excl_A3].{md,json} + README). 세션 실행은 비교용으로 `ai_proxy_20261119/` 보존.
    ⚠️ 이 폴더는 **하위폴더**라 `import_rater_results.py`(cases/rater_results/*.json 최상위만 읽음)가
    expert_label로 오인·병합하지 않음(의도).
- **KCI 투고 가능성 결론(사용자에게 보고)**: 72% 재현 수치로 **오히려 더 안전해짐** — 과장·재현성
  공격을 선제 차단. 국내 학술대회 확실, **KCI 이 상태로 투고 가능**(참고문헌 [2]~[6] 검증만 선행).
  SCIE는 사람 검증 소량·다중 시드 추가 필요.
- **C. 재구성 초안 3종 작성**:
  - `paper/draft/main_draft_v3.md`(영문, 신규) — 두 실험(314 이상탐지 + 180 약관판정) + 규칙
    베이스라인을 "약관 캐스케이드" 하나로 통합, gpt-5.5 실수치 반영, A3 제외, 3분류(승인/보완/부지급),
    재현성 발견 포함.
  - `paper/draft/main_draft_v3_ko.md`(한글 KCI 본문, 신규) — 위의 한글 완역·적응본.
  - `paper/draft/main_draft_v3_ko_conference.md`(한글 학술대회 축약본 4~6쪽, 신규).
  - 기존 `main_draft.md`(v0.2)·`main_draft_v2.md`·`main_draft_ko.md`(구 Part A/B 프레이밍)는 그대로 둠.
- **"대액→고액" 용어 통일**(사용자 요청): 논문 본문은 이미 고액/high-value 사용 중이었고, "대액"은
  동결 블라인드 시트 라벨("대액(수동심사 구간)")에만 남아 있었음. 시트 바이트를 바꾸면 dataset_id가
  깨지므로 **생성기만**(`gen_cases.py`·`gen_complex_cases.py`) "고액(수동심사 구간)"으로 수정 → 다음
  재생성 때 반영.
- **git 설정 변경(사용자 지시)**: ⑫의 "로컬 config가 Sdapaul" 미결 질문에 사용자가 "leeyonsei78로
  변경" 응답 → 이 저장소 **로컬** config를 `user.name=leeyonsei78`,
  `user.email=224185115+leeyonsei78@users.noreply.github.com`로 설정(--local, 다른 프로젝트 기본값
  영향 없음). 이제 별도 --author 지정 없이 leeyonsei78 명의로 커밋됨. push는 여전히 PowerShell 도구로.
- **아직 안 한 것 / 다음**: (1) 참고문헌 [2]~[6] 원문·등재 검증, (2) v3의 Islayem[1] 외 인용 채움,
  (3) (SCIE 노릴 때) 사람 전문가 검증 30~40건 → `review_blind.html`로 라벨 후 `rater_results/` 최상위에
  JSON 넣고 `import_rater_results.py`(채점기가 expert_label 우선), (4) 원화 표시·고액 시트는 다음
  재생성 시 자동 반영(필요 시 전 3모델 동일 시트로 재실행해 비교 유지). (5) 실험2(약관)를 본문 RQ 틀에
  어떻게 배치할지(별도 절 vs 근거수준 사례) 미확정 — ⑯ 말미 질문 그대로.

### ⑳단계 — 참고문헌 검증 + RQ 틀 + 미커밋 결과 커밋 + KCI 국문 .docx 생성 (2026-11-27)

사용자 "논문 이어서 ⑲의 다음 1~4 전부 + 투고 형태로 + OpenAI 안 써도 되는지 + 만든 문제가 객관적인지 검증
방법". 유료 API 전혀 쓰지 않고 웹검색만으로 수행.
- **참고문헌 [1]~[6] 전부 원문 대조 검증**(WebSearch, 공식 페이지): [1] Islayem *Sci Rep* 2025(PMC12350640),
  [2] Mo·Quan·O'Donohue·Zhong arXiv:2602.16836[cs.CL], [3] Roy·Singh arXiv:2602.13213[cs.AI](**저자명 오류
  정정**: `Roy,S.;Singh,A.`→`Roy,J.;Singh,S.K.`), [4] Alves 등(DeCCaF) **TMLR 2024** arXiv:2403.06906,
  [5] Bansal 등 **CHI 2021** DOI 10.1145/3411764.3445717, [6] Debenedetti 등(AgentDojo) **NeurIPS 2024** D&B
  arXiv:2406.13352. [4]/[5]/[6]은 기존 placeholder였던 것을 실제 논문으로 채움. `main_draft_v3.md`/`_ko.md`
  참고문헌 절 교체 + 서론에 **RQ1~RQ4 명시 블록** 추가(실험2=RQ3로 확정 — ⑯ 말미 미결 해소). KO 인용원칙 주석도 갱신.
- **미커밋 1,475개(실제 6,283 스테이징) 커밋**(`91cae86`): ⑯ 브릿지 ceiling 수정 반영된 `cases_terms.json`+재실행
  결과(gpt-4o/mini T0/T1), v1 archive, T2 verbatim, qwen/advisor/terms_v2_local, 검증문서 등. ⚠️ **루트 `.env`에
  실 OpenAI 키가 있는데 .gitignore에 없어 untracked 상태였음** → `.gitignore`에 `.env`/`*.env` 추가, `paper/`만
  선별 스테이징, 스테이징 파일 비밀키 스캔 clean 확인 후 커밋(.env 제외됨). push는 안 함.
- **KCI 국문 본문 .docx 생성**: `paper/draft/main_draft_v3_ko.docx`(docx-js, scratchpad에 `build_kci.js`). 표지·저자양식
  (placeholder)·**국문+영문 초록**·키워드·절번호·표3개·참고문헌·부록. `Malgun Gothic`. `validate.py` 통과(187 문단,
  표 3). ⚠️ **이 머신에 soffice/pandoc 없어 PDF 시각 QA 못함**(기존 제약) — 사용자가 Word로 열어 한글폰트·표 레이아웃 확인 필요.
- **답변 요지**: (API) 논문 마무리·투고엔 추가 호출 불필요(수치 이미 커밋), 추가 실험만 로컬 Ollama로 무료. (문제 객관성
  검증) 정답=Claude 의견 아니라 결정론 규칙엔진(`terms_profiles.decide`) 또는 planted 값 → 6겹 검증: ①비순환성
  ②약관 원문 대조(실제 버그 잡음) ③단위테스트 ④경계회피(MARGIN) ⑤사람 전문가 블라인드+κ ⑥다중모델 교차.
- **투고 가능성 검토 결론**: 내용·구성은 KCI 투고 근접 수준. **투고 전 필수**: 대상 KCI 저널 1곳 확정(scope)·저자/소속
  양식 채우기(초록은 국·영 둘 다 이미 포함). **수락률 ↑ 강력권장**: 사람 전문가 검증 30~40건(κ) 소량, 그림 1~2개
  (아키텍처/결과). 이미 충족: 참고문헌·RQ·한계·재현 프로토콜·안전방향 분석.
- **다음**: (1) 대상 KCI 저널 선정 후 해당 template로 재서식, (2) 그림 2종(아키텍처 캐스케이드 + 결과 막대), (3) 사람
  전문가 블라인드 라벨 소량 → `import_rater_results.py`로 합류(모델 재실행 불필요), (4) 학술대회 축약본·영문 SCIE .docx는
  요청 시 동일 방식으로.
- **후속(같은 세션) — 저자정보·저널추천·그림 2종 반영**: (저널) 추천 1순위 **지능정보연구(JIIS, 한국지능정보시스템학회)**
  — scope에 AI/ML·블록체인/핀테크·Applications 명시, AI FINTECH 프로그램 정합, KCI 등재. 2순위 한국전자거래학회지, 3순위
  정보처리학회논문지(KIPS). 보험학회지는 합성데이터 리스크로 보류. (저자) `main_draft_v3_ko.docx` 표지에 성명 **이종재(Jongjae Lee)** /
  소속①연세대 정보대학원 AI FINTECH 석사과정 / 소속②라이나생명 법무·프라이버시 / 교신 privat@naver.com(철자 사용자 확인됨) /
  **ORCID https://orcid.org/0009-0001-2693-1482**(이번 세션에 사용자가 직접 발급, employment에 라이나생명 입력) 전부 기입 완료. (그림)
  `paper/draft/fig_gen.py`(matplotlib, Malgun Gothic) → `figures/fig1_cascade.png`(캐스케이드), `fig2_terms_accuracy.png`
  (실험2 그룹막대, Okabe-Ito 색맹안전 팔레트 `validate_palette.js` 통과). 둘 다 .docx에 ImageRun 임베드(그림1=3.1절,
  그림2=6.2절, 한글 캡션). docx 빌더 `paper/draft/build_kci.js`(scratchpad 유실 방지로 저장소에 보존, 실행은 scratchpad
  node_modules의 docx 필요). ⚠️ **③ JIIS 공식 template(폰트·여백·절번호 양식·참고문헌 스타일·영문초록 위치)은 검색으로
  양식 원문을 못 구해 미적용** — 현재는 일반 KCI형 단일컬럼. 저널 확정 후 jiisonline.org 투고규정 받아서 재서식할 것.
  커밋 `91cae86`(결과)·`d7cb870`(.docx+⑳)·`37dd310`(저자정보+빌더)·`deb53e5`(그림). push는 안 함.
- **후속2 — 성명·ORCID·메타노트 제거·참고문헌 확장**: 성명 **이종재(Jongjae Lee)** + **ORCID 0009-0001-2693-1482**(사용자
  직접 발급) 반영. 작업용 메타노트(투고목표/DRAFT/Status·인용현황·검증완료 주석) 제거(범위고지·표각주·부록 데이터가용성은 유지).
  **참고문헌 6→15건 확장**(전부 웹 원문 검증): 신규 [7]RAG(Lewis NeurIPS2020)·[8]환각서베이(Ji CSUR2023)·[9]간접
  프롬프트인젝션(Abdelnabi/Greshake AISec2023)·[10]learning-to-defer(Mozannar&Sontag ICML2020)·[11]인지강제(Buçinca
  CSCW2021)·[12]LLM-as-judge(Zheng NeurIPS2023)·[13]Toolformer(Schick NeurIPS2023)·[14]보험사기ML리뷰(Bolton&Hand
  2002)·[15]**국내 KCI** RAG금융심사(홍지윤·주아림·전수영, 한국자료분석학회지 JKDAS 27(2) 2025). 관련연구 본문도 3→5소절로
  확장. docx 203문단, 검증 통과. 커밋 `05f43bf`(메타제거)·`9b8a0c6`(성명)·`f6f411f`(ORCID)+이번(참고문헌). 저자 다수(>6)
  항목은 저자순서 오기 방지로 "et al." 처리. push는 여전히 안 함(요청 시 PowerShell).
- **후속3 — 전문가 검증 시트 완성(314 전체 지원 + 라이나 기준 + 3way + 40건 표본)**: (1) `make_review_html.py`가 복잡사례
  (`review_claims_complex_blind.csv`, RX###)까지 읽도록 수정 → 시트가 실험 314건 전체 커버. `import_rater_results.py`도
  `blind_key_complex.json`+`cases_claims_complex.json` 로드하도록 고침(이전엔 RX 라벨이 조용히 유실되는 버그) + `dataset_id()`를
  시트 해시(claims+complex+apps)와 일치시킴. (2) **라벨을 2way(approve/investigate)→3way(승인/보완/부지급)**로 변경 —
  실제 심사자의 실제 결정·논문 2차 출력과 정렬(사용자 요청). importer `VALID` 3way + `to2()`(보완·부지급→"not approve")로
  planted(2분류) 대비 비교, κ·다수결은 3way로. (3) 시트 상단에 **라이나생명 치아보험 약관 요약**(면책 90/180일·감액 270/730일·
  개수한도·코드불일치/업코딩/중복/분할 부지급사유·금액적정성 제외) 배너 추가 — 사람도 특정 약관 기준으로 판단해야 객관적이라는
  사용자 지적 반영. (4) 신규 `select_validation_subset.py` → **메모(치료설명)가 핵심인 40건**(A2 10·A5 6·X2a/X2b/X3 각4·X1 2·
  정상 10; planted 승인10/조사30) 선별 `cases/subset_memo40.json`. `make_review_html.py --subset` 옵션으로
  `cases/review_blind_memo40.html`(dataset_id는 전체와 동일 `ba8fa95bcf83`이라 결과 그대로 합류) 생성. 검증: importer가
  3way+RX 라벨을 write=False로 정상 처리(케이스파일 미변경), JS 문법 node --check 통과, 40건·버튼·배너 함유 확인. ⚠️ **로컬
  HTTP 서버 실행이 Claude Code 분류기에 차단**(Undermining Oversight)되고 navigate가 file://를 거부해 **라이브 렌더 QA는 못함**
  — 베이스 템플릿은 과거 Chrome 테스트됨(⑭ 후속9)이고 변경은 대칭적·문법통과라 위험은 낮으나, 실제 전문가 배포 전 사용자가
  크롬/엣지로 한 번 열어 확인 권장. 커밋 `3489eaa`(314커버)+이번(3way/라이나/40). 미해결 참고: 3way vs 2분류 planted 비교는
  to2 축약으로 κ 측정, 보완/부지급 세분은 ground truth가 없어 분포만 보고(논문에 명시할 것).


### ⑳단계 후속4 — 저자 표제부 확정 + 논문 편집은 한글본만 (2026-12-04)

- **저자 표제부 확정(사용자 결정)**: KO `main_draft_v6_ko_clean.docx` 바이라인은 **제1저자를 순서로만** 표기 —
  라벨 `(제1저자)`도 `†` 기호도 쓰지 않음. 교신저자 줄은 원문 유지. 최종 형태:
  - 공동저자  이종재, 고다운, 이기재, 전병하  (첫 번째 = 제1저자)
  - 소속  연세대학교 정보대학원 (4인 공통)
  - 지도교수  이준기 교수 (연세대학교 정보대학원, zlee@yonsei.ac.kr)
  - 교신저자  이종재 · privat@naver.com · ORCID 0009-0001-2693-1482
  - (처음엔 바이라인 `이종재†` + 각주 `† 제1저자 겸 교신저자`로 바꿨다가, 사용자가 "교신저자는 변경 전이 맞다"
    → "제1저자는 순서로만"으로 최종 확정.)
- ⚠️ **저자 표기·문체 등 논문 편집은 "한글본(KO)만" 손댈 것** — 사용자가 "EN은 기존대로 두고 한글만 변경"으로
  명시함. 이번에 EN 각주(`† Corresponding author` → `First and corresponding`)도 같이 고쳤다가 되돌림 →
  EN(`main_draft_scie_en_clean.docx`)은 커밋 `6497ef1`과 **바이트 단위 동일**로 복원함. 앞으로 EN은 사용자가
  따로 명시 요청할 때만 수정.
- 아직 공란(사용자 보류): 이해상충·연구비·저자기여(CRediT). (이해상충 관련해 "업계 재직=편향이 아니라 중립적
  공개 사항, 오히려 신뢰 보강"이라고 설명만 해둠, 실제 문구는 나중에 결정.)
- 커밋 흐름: `827981c`(1차 각주화) → `9834d7d`(순서로만 확정) → `0453d98`(EN 원복, 현재 HEAD).
  repo `leeyonsei78/capstone_project_beta`, 두 docx는 저장소 루트.
- **약관 조건부 실험(T0/T1/T2 × 프로파일 A/B/C)은 v6 본문에 미포함** — 약관은 "정답의 근거"로만 9곳 언급
  (전문가 검증에 무배당 THE건강한치아보험V 사용 등). 넣을지는 사용자 검토 중. 넣게 되면: **세션 Astra(재현
  불가)가 아니라 재현 가능한 `gpt-6-astra`로** 역량축 정합 + 공유 로컬(Qwen-14B/DeepSeek-R1) 재사용으로 "모델
  크기 민감도" 대비 유지 + gpt-4o/mini는 부록(이전 세대 보강). 신규 유료 런 비용 대략 gpt-6-astra 1회
  ~$10–15 / 3회(n=1 꼬리표 제거) ~$30–45 (180건 × T0/T1/T2 3조건 = 540콜/회). 로컬은 무료지만 6GB GPU라 수 시간.

### ⑳단계 후속5 — 리뷰어 피드백 반영 V7 1·2단계(국·영 동기화) + IRB/제목/카피킬러 판단 (2026-12-04, 커밋 9600e81 push 완료)

리뷰어 피드백 문서를 검토·수용하여 **V7 1·2단계**를 docx `word/document.xml` 직접 문자열 치환(각 count==1
검증, 원자적, XML 파싱 확인)으로 **국·영 양쪽**에 반영. 빌드 스크립트 유실 상태라 docx 직접 편집이 유일 경로.
- **대상 파일(둘 다 저장소 루트)**: `main_draft_v6_ko_clean.docx`(KO 본문+내부 EN 초록), `main_draft_scie_en_clean.docx`(전체 영문).
- ⚠️ **"논문 편집은 KO만"(⑳후속4) 규칙은 이번 건에 한해 사용자가 "EN 동기화" 명시 지시로 해제됨** — 따라서
  ⑳후속4의 "EN docx는 `6497ef1`과 바이트 동일" 기록은 **더 이상 유효하지 않음**(EN docx가 이번에 18곳 변경됨).
  앞으로의 일반 편집은 여전히 KO 우선, EN은 사용자가 따로 지시할 때만.
- **1단계(4)**: ① 범위 명확화(평가=단일 판정 품질이고 서브에이전트 도구호출 전체 루프 효과는 범위 밖 — 초록·서론
  앞쪽 명시) ② 314/294 분모 통일(A3 금액과다 제외=정액형 상품에서 따르는 **설계단계 결정, 사후 아님**; 주 분모
  294, 314는 오류방향·인젝션 분석(표5)에만; 프런티어 초록수치에 "93.9%(A3제외)" 병기) ③ 인젝션 Wilson(0/11,
  95% 상한 ~25.9%, 100% 단정 불가 + "완전/전부 차단"→"관측된 11건") ④ "도달 가능한 상한"→"관측된 최고치"
  (attainable ceiling / upper-bound reference / session ceiling 등 성능-상한 표현 전부 제거, EN 잔존 0 확인).
- **2단계(5, 새 실험 없이)**: RQ1~RQ5 명시(서론) / 과잉조사=소비자비용 뉘앙스(5.3, 지급지연·민원 등) /
  κ 2분류(0.95)·3분류(0.44) 직접비교 불가 + 일치≠정답정확성(5.5) / **비용민감 분석**(표5 FN/FP로 L=w·누수+과잉조사;
  w=1 Astra27/gpt5.5 87/gpt6-astra113, 교차 w≈3.9, w=10 185대240, w=50 505대920; 가정치) / 대응표본 검정
  (McNemar·paired bootstrap) 주의 + 혼동행렬지표는 후속과제.
- ⚠️ **혼동행렬·정밀도·재현율·F1 표는 만들지 않음** — 논문의 "특이도"(gpt5.5 48.4%/gpt6 37.1%)가 단계별 정상
  부분집합(예: 청약 정상 47건) 분모라 FP/137 역산과 어긋나, 표를 새로 만들면 기존 수치와 충돌. 검증데이터는
  `paper/eval/review/cases/rater_results/comparison_20261203/accuracy_recomputed.md`.
- **IRB(사용자 결정)**: 합성 데이터·식별가능 개인정보 미수집으로 **심의 대상 아님**으로 진행. 현재 §연구윤리 문구
  그대로 둠(요청 시 "IRB 심의 대상 아님(사유)" 한 줄 명시 가능). 전문가 3인 블라인드 라벨링이 있으나 식별정보
  없는 합성 사례 판정이라 대상 아님으로 판단.
- **제목(사용자가 기존 선호 → 검토 후 유지)**: "AI 에이전트는 보험 심사를 어디까지 맡을 수 있는가: 계약 자율
  심사 구조의 구현과 보험금 청구 자율 판정의 블라인드 평가". 질문형 메인은 국내 AI/IS 계열에서 수용 가능,
  부제("구현"+"블라인드 평가")가 이번 범위 한정과 일치해 방어 가능 → **변경 안 함**.
- **카피킬러 결과(사용자가 KO docx 돌려봄, 그대로 두기로 결정)**: 유사도 **1%**(통과; 유일한 의심문장은 모델 ID
  `gpt-5.5-2026-04-23` 문자열이 디시 게시글과 우연히 겹친 **오탐**, 고칠 대상 아님). AI생성 **73%**(높음 0/중간
  2/낮음 22 — 탐지기 확신도 "낮음"; 학술·격식 문체는 사람이 써도 높게 잡히는 특성 + 실제 AI 보조작성이라 높게
  나오는 게 이상치 아님 — **부정행위 증거 아님**). ⚠️ **탐지기 점수 낮추려 기계적 바꿔쓰기 금지**(AI 관여 은폐
  모양새). 대신 투고/제출 시점에 저널·학과가 요구하면 *Research Information*에 **"생성형 AI 보조 활용 고지"** 한
  줄 추가하는 방향(지금은 미반영, 사용자가 "그대로 진행" 결정). 이 주제 재론 시 "점수 게임"이 아니라 정책 공개로.
- **보류(사용자 행동/결정 필요)**: 제목 변경(안 함), IRB 명시 문구(요청 시), 새 실험(맥락조건 반복·전문가 수정라벨
  반영·2번째 벤더), 초록 분량 trim, 이해상충·연구비·CRediT 공란, 약관 T0/T1/T2 본문 편입 여부.
- ⚠️ 렌더 검증 못함(이 머신 soffice/pandoc 없음) — 사용자가 Word로 초록 분량·표·페이지 확인 권고(초록 길어짐).
- **최종본 Downloads 사본**: `C:\Users\user\Downloads\논문_V7_국문_2026-12-04.docx`, `..\논문_V7_영문_2026-12-04.docx`.
- 커밋/푸시: `9600e81`(작성자·커미터 모두 `leeyonsei78`, 로컬 git config가 이미 leeyonsei78로 설정됨 — ⑲단계),
  `git push origin main`을 PowerShell 도구로 실행해 `babe8d9..9600e81` 정상 push 완료. (bash push는 GCM tty
  문제로 실패하므로 push는 계속 PowerShell로.)
