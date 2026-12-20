# 대전략 DS (닌텐도 DS) 비공식 한글패치

닌텐도 DS 일본판 **대전략 DS (大戦略DS GREAT STRATEGY, 겐키 2006)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구, 번역문, 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본과 일본어 원문은 포함하지 않습니다.

![타이틀](docs/images/01_title.png)

## 적용 방법
1. 아래 해시와 일치하는 **원본 `Daisenryaku DS - Great Strategy (Japan).nds`**를 준비합니다. 64MB 파일이고, 파일명이 달라도 내용이 같으면 됩니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Daisenryaku DS - Great Strategy (Japan).nds'`
2. xdeltaUI 같은 도구로 원본에 `Daisenryaku_DS_KO_v1.0.xdelta`를 적용합니다. (Patch = xdelta, Source File = 원본 ROM, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "Daisenryaku DS - Great Strategy (Japan).nds" Daisenryaku_DS_KO_v1.0.xdelta "Daisenryaku DS - Great Strategy (Korean).nds"`
3. 만들어진 ROM을 닌텐도 DS 에뮬레이터에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ROM 크기 | 67,108,864 바이트 |
| 원본 ROM CRC32 | `899b5bfc` |
| 원본 ROM MD5 | `2f756d1dd4be43de622ad8bfaea5a62a` |
| 원본 ROM SHA-256 | `3776d5cdfbcc6af9a1c7d2ef0b185370c2b51d0d0b5797813d504fa0e6512e9d` |
| xdelta SHA-256 | `b1d1c2fadf92e4ae4842f6def7fad0c22317c2db2e852c1f23b9faa7f57fb293` |
| 결과 ROM 크기 | 67,108,864 바이트 |
| 결과 ROM MD5 | `e311afbcbe887a363aa21e3303e7b8b4` |
| 결과 ROM SHA-256 | `085892f0714fb2730526efa91d17400de21e8290d89b176d9a085ce016676f27` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)**은 쓰지 마세요. 글꼴과 문장의 위치가 달라 글자가 깨질 수 있습니다.
- 원본에서 저장한 게임 안 세이브를 한글판에서 불러오는 것은 확인하지 않았습니다. 한글판에서 새로 저장해 쓰는 것을 권합니다.
- 통신 대전은 두 쪽 모두 한글판을 쓰는 것을 권합니다.
- 실기·플래시 카트리지에서는 동작을 확인하지 않았습니다.
- xdelta는 압축하지 않은 형식(`-0 -S none`)입니다(약 345KB).

## 한글화 내용
- 시나리오 29장의 전황 설명, 의뢰 내용, 승리 조건, 장마다의 결과 글
- 미션 50개의 이름·설명·달성 조건, 프리 모드 맵 이름
- 병기·무기·병종·지형 이름, 병기 도감, 부대 설명
- 메뉴·명령·조작 도움말, 생산·수용·보급·점령·전황표 화면
- 저장·불러오기·통신 대전 안내와 오류 메시지, 스태프 롤
- 그림 글자: 메뉴 제목, 명령 버튼, 턴·작전 알림, 전투 예측, 전과 보고 등(원본 위치·크기를 재어 맞춤)
- 타이틀: 원본 로고를 가리지 않게 로고 아래에 작은 한글 자막 「대전략 DS」를 넣음
- 글꼴: 본문은 **갈무리11**(12px) 원래 크기, 큰 그림 글자는 **나눔스퀘어 네오**, 작은 그림 글자는 **갈무리**

## 그대로 둔 것
- 타이틀 로고 「大戦略DS」, PRESS START·MODE SELECT·Game Mode 같은 원래 영어 표기, F-15·M1 같은 병기 형식 번호, 음악·효과음

## 검증 범위
DeSmuME를 창 없이 구동해 확인했습니다. 시나리오 첫 장은 자금 치트를 쓰며 11턴까지 자동으로 진행해 생산·이동·전투·점령을 확인했습니다. 미션 50개 목록과 설명, 장 설명·의뢰 29장, 결과 글, 병기 승격·획득 화면, 승패 화면, 저장 오류 안내는 치트나 강제 호출로 불러내 확인했습니다. 통신 대전은 연결된 것처럼 속여 화면 문구만 확인했습니다. 원본에 xdelta를 적용한 결과가 위 해시와 같은 것도 확인했습니다. **시나리오를 엔딩까지 치트 없이 이어서 플레이하지는 않았고, 병기 도감 일부 목록의 뒤쪽 항목, 실제 두 대의 통신 대전, 실기 동작은 확인하지 않았습니다.** 문제를 발견하면 Issues에 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![게임 모드 선택](docs/images/02_mode_menu.png) | ![시나리오 전황 설명](docs/images/03_story.png) |
| ![가담할 진영과 의뢰 선택](docs/images/04_request.png) | ![전략 지도](docs/images/05_map.png) |
| ![부대 생산](docs/images/06_production.png) | ![부대 명령](docs/images/07_command.png) |
| ![전투 전 전력 비교](docs/images/08_battle_preview.png) | ![전투 장면](docs/images/09_battle.png) |
| ![전황표와 승리 조건](docs/images/10_status.png) | ![병기 도감](docs/images/11_database.png) |
| ![미션 모드 목록](docs/images/12_mission_list.png) | ![프리 모드 맵 선택](docs/images/13_free_map.png) |
| ![작전 성공 화면](docs/images/14_success.png) |  |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — ROM 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
