# dolphin-nx 한국어 패치

닌텐도 스위치용 게임큐브·Wii 에뮬레이터 [NaGaa95/dolphin-nx](https://github.com/NaGaa95/dolphin-nx)의 런처를 한국어로 쓸 수 있게 하는 패치입니다. 기준 버전은 **1.2.3**입니다.

이 저장소에는 원본 소스가 들어 있지 않습니다. 번역 파일과 패치 스크립트, 그리고 원본 소스를 받아 한국어판 `dolphin.nro`를 만드는 GitHub Actions 워크플로만 있습니다.

## 무엇이 한국어로 바뀌나요

- 런처 전체: 게임 라이브러리, 설정 메뉴와 각 설정의 설명, 게임 메뉴, 컨트롤러 매핑, 세이브·NAND 관리, 파일 전송, 업데이트, 오류 메시지
- 원본에는 없던 언어 선택 항목 `Korean`이 추가됩니다. 본체 언어가 한국어면 자동으로 한국어가 선택됩니다.

아직 영어로 남는 부분도 있습니다.

- 게임 실행 중에 여는 **빠른 메뉴**(Quick Menu). 원본에서도 모든 언어가 영어로만 나오는 화면이고, 한글 글꼴을 따로 넣어야 해서 이번 범위에서 뺐습니다.
- `Wii Remote 1`처럼 번호가 붙는 항목은 번역했지만, 프로그램이 문장을 이어 붙여 만드는 일부 문구는 영어로 나올 수 있습니다.
- Switch 2용 `dolphin-nx2.nro`는 만들지 않습니다. 빌드에 필요한 Switch 2용 그래픽 SDK가 공개되어 있지 않습니다.

## 설치

1. [Actions](../../actions) 탭에서 가장 최근에 성공한 빌드를 열고 `dolphin-nx-1.2.3-ko` 아티팩트를 받습니다. (릴리스가 올라와 있으면 [Releases](../../releases)에서 받아도 됩니다.)
2. 압축을 풀어 `switch/dolphin/dolphin.nro`를 SD 카드의 `sdmc:/switch/dolphin/dolphin.nro`에 덮어씁니다.
3. Dolphin을 실행합니다. 본체 언어가 한국어가 아니라면 `Settings > Launcher > Language`에서 `Korean`을 고릅니다.

> **자동 업데이트 주의**: Dolphin은 원본 저장소의 새 릴리스를 확인해 스스로 업데이트합니다. 업데이트를 설치하면 원본(영어판)으로 바뀌므로, 한국어판을 계속 쓰려면 `설정 > 런처 > 시작할 때 업데이트 확인`을 끄고 업데이트 안내가 떠도 설치하지 마세요.

## 번역 고치기

빌드를 다시 하지 않고도 번역을 고칠 수 있습니다. 원본 런처가 SD 카드의 덮어쓰기 파일을 읽기 때문입니다.

1. 이 저장소의 [`i18n/ko.json`](i18n/ko.json)(아티팩트에도 들어 있습니다)을 받아 고칩니다.
2. SD 카드의 `sdmc:/switch/dolphin/i18n/ko.json`으로 넣습니다.
3. Dolphin을 다시 실행합니다.

형식은 `"영어 원문": "한국어 번역"`입니다. 원문은 한 글자도 바꾸면 안 되고, `%d`·`%s` 같은 자리표시자는 번역에도 그대로 있어야 합니다.

저장소의 `i18n/ko.json`을 고쳐 `main`에 올리면 워크플로가 새 `dolphin.nro`를 자동으로 빌드합니다.

## 빌드 방식

`.github/workflows/build.yml`이 하는 일은 다음과 같습니다.

1. **Mesa SDK**: [danfromtico/mesa-switch](https://github.com/danfromtico/mesa-switch)를 고정 커밋으로 빌드합니다. 한 시간쯤 걸리지만 한 번 빌드하면 캐시에 남아 다음부터는 건너뜁니다.
2. **dolphin.nro**: 원본 태그(기본 `1.2.3`)를 받아 `scripts/apply_ko.py`로 패치한 뒤 빌드합니다.

패치가 원본에서 바꾸는 것은 세 가지뿐입니다.

| 대상 | 변경 |
| --- | --- |
| `Source/Core/DolphinSwitch/Localization.cpp` | 언어 목록에 `{"ko", "Korean"}` 추가 |
| `Source/Core/DolphinSwitch/CMakeLists.txt` | 번역 카탈로그 목록에 `ko` 추가 (Dolphin 공식 `ko.po` 사용) |
| `Data/Sys/i18n/launcher/ko.json` | 이 저장소의 런처 번역 추가 |

한글 글꼴은 스위치 본체에 내장된 한국어 글꼴을 씁니다. 원본에 이미 그 처리가 들어 있어 글꼴 파일을 따로 넣지 않습니다.

새 원본 버전이 나오면 Actions 탭에서 워크플로를 수동 실행하고 `upstream_ref`에 새 태그를 넣으면 됩니다. 원본 구조가 바뀌어 패치할 자리를 찾지 못하면 빌드가 오류로 멈춥니다.

## 번역 용어

닌텐도 한국의 표기를 따랐습니다: Wii 리모컨, 눈차크, 클래식 컨트롤러, Joy-Con, HOME 메뉴, TV 모드. Dolphin 공식 한국어 번역(`ko.po`)의 표현 중 어색한 것은 `ko.json`에서 덮어썼습니다.

## 라이선스와 출처

- Dolphin과 dolphin-nx는 GPL-2.0-or-later입니다. 이 저장소의 스크립트와 번역도 같은 라이선스를 따릅니다.
- 원본: [dolphin-emu/dolphin](https://github.com/dolphin-emu/dolphin), [NaGaa95/dolphin-nx](https://github.com/NaGaa95/dolphin-nx)
- 빌드 결과물의 `BUILD_INFO.txt`에 사용한 원본 커밋, 패치 커밋, Mesa 커밋이 적혀 있습니다.
