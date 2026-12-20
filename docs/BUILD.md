# 빌드 방법

글꼴 파일, 원본 ROM, 일본어 원문은 저장소에 없으므로 아래처럼 준비합니다.

## 준비
- Python 3.11 이상, `pip install numpy pillow ndspy` (검사 도구까지 쓰려면 `capstone py-desmume`)
- 원본 `Daisenryaku DS - Great Strategy (Japan).nds`(README의 해시와 일치)를 저장소 최상위 폴더에 둡니다.
- 글꼴: `tools/fonts/`에 `Galmuri7.bdf`·`Galmuri9.bdf`·`Galmuri11.bdf`·`Galmuri11-Bold.bdf`·`Galmuri14.bdf`, 최상위 폴더에 `NanumSquareNeo-*.ttf` 5종

## 순서
저장소 최상위 폴더에서 실행합니다. Windows에서는 먼저 `$env:PYTHONUTF8=1`을 지정하세요.

1. `python tools/extract.py` → 원본에서 문장을 뽑아 `trans/*.ja.tsv`를 만듭니다(폭·줄 수 검사에 쓰며 커밋하지 않습니다).
2. `python tools/build.py` → `Daisenryaku DS - Great Strategy (Korean).nds` 생성. 칸이나 폭을 넘는 번역은 경고로 표시합니다.
3. 차분 파일: `xdelta3 -e -0 -S none -f -s "Daisenryaku DS - Great Strategy (Japan).nds" "Daisenryaku DS - Great Strategy (Korean).nds" Daisenryaku_DS_KO_v1.0.xdelta`

같은 글꼴 파일을 쓰면 README의 결과 ROM 해시와 같은 파일이 나옵니다.

## 파일
- `trans/*.ko.txt` — 번역문. `arm9.ko.txt`는 실행 파일 안의 문장이며 `@16진수`는 ARM9 안의 위치입니다.
- `tools/build.py` — 글꼴·문장·실행 파일·그림을 바꿔 ROM으로 묶는 전체 빌드
- `tools/gfx.py`, `tools/gfx_tab.txt` — 그림 글자와 그 좌표표
- `tools/uvchk.py` — 그림 글자가 잘리지 않는지 검사
- `tools/emu.py` — 창 없는 DeSmuME로 화면을 확인하는 도구
- `tools/dz.py`, `tools/xr.py` — ARM9 디스어셈블과 참조 찾기
