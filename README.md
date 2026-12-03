# steam-tag-quiz

스팀(Steam) 유저들이 직접 붙인 인기 태그를 보고 어떤 게임인지 맞추는 웹 퀴즈 게임입니다.  
별도의 백엔드 서버 없이 **GitHub Actions**로 매일 스팀 실시간 동접자 상위 게임 데이터를 자동 수집하고, **GitHub Pages**로 배포하는 완전 무서버(Serverless) 구조로 운영됩니다.

**플레이하기:** [https://hss1967.github.io/steam-tag-quiz/](https://hss1967.github.io/steam-tag-quiz/)

---

## 주요 기능

- **실시간 트렌드 자동 동기화**: 매일 한국 시간 오전 9시(UTC 00:00)에 스팀 동접자 상위 50위 게임의 메타데이터와 한국어 인기 태그를 자동 갱신합니다.
- **5단계 점진적 힌트 시스템**: 오답을 입력하거나 힌트를 열 때마다 정보가 순차적으로 공개됩니다.
  1. 인기 태그 4개
  2. 인기 태그 6개 + 출시일
  3. 인기 태그 8개 + 개발사 + 배너 이미지 (강한 블러)
  4. 인기 태그 10개 + 배너 이미지 (중간 블러)
  5. 게임 제목이 마스킹된 한 줄 설명
- **스마트 자동완성 검색**: 게임 썸네일이 포함된 실시간 검색 드롭다운과 키보드(화살표, `Enter`, `Esc`) 조작을 지원합니다.
- **결과 공유 및 기록 저장**: 10라운드 챌린지 완료 시 결과를 클립보드에 복사할 수 있으며, 최고 기록은 브라우저(`localStorage`)에 저장됩니다.
- **폴백(Fallback) 모드**: 데이터 파일 로드에 실패하더라도 내장된 샘플 데이터로 즉시 플레이할 수 있습니다.

---

## 동작 구조 (Serverless)

1. **데이터 수집 (`scripts/fetch_steam.py`)**: 스팀 차트 API(`GetMostPlayedGames`)로 상위 게임 AppID를 추출한 뒤, 상점 API(`appdetails`)와 스팀 상점 페이지 파싱으로 한국어 태그 및 상세 정보를 수집해 `data/games.json`에 저장합니다.
2. **자동화 (`.github/workflows/update-steam.yml`)**: GitHub Actions가 매일 스케줄(또는 수동 실행)에 따라 수집 스크립트를 실행하고 변경된 `data/games.json`을 저장소에 자동 커밋합니다.
3. **웹 프론트엔드 (`index.html`)**: GitHub Pages에서 정적 파일인 `data/games.json`을 불러와 CORS 문제 없이 빠르게 퀴즈를 제공합니다.

---

## 폴더 구조

```text
steam-tag-quiz/
├── .github/
│   └── workflows/
│       └── update-steam.yml   # 매일 자동 실행되는 GitHub Actions 워크플로우
├── data/
│   └── games.json             # 자동 수집·갱신되는 스팀 게임 데이터
├── scripts/
│   └── fetch_steam.py         # 스팀 동접자 순위 및 한국어 태그 수집 스크립트
├── index.html                 # 퀴즈 웹 애플리케이션 (단일 HTML)
└── README.md