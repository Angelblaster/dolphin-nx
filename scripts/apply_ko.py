#!/usr/bin/env python3
"""dolphin-nx 소스에 한국어(ko) 런처 언어를 추가한다.

사용법: apply_ko.py <dolphin-nx 소스 루트> <ko.json 경로>

바꾸는 것은 세 가지뿐이다.
  1. Localization.cpp 의 언어 목록에 Korean(ko) 추가
  2. DolphinSwitch/CMakeLists.txt 의 번역 카탈로그 목록에 ko 추가 (Languages/po/ko.po -> ko.mo)
  3. Data/Sys/i18n/launcher/ko.json 배치
원본 구조가 달라져 패턴을 찾지 못하면 조용히 넘어가지 않고 오류로 멈춘다.
"""
import json
import re
import shutil
import sys
from pathlib import Path


def patch(path: Path, pattern: str, repl: str, marker: str) -> None:
    text = path.read_text(encoding="utf-8")
    if marker in text:
        print(f"[건너뜀] {path.name}: 이미 적용됨")
        return
    new_text, count = re.subn(pattern, repl, text, count=1, flags=re.S)
    if count != 1:
        sys.exit(f"[오류] {path}: 패턴을 찾지 못했습니다 -> {pattern!r}")
    path.write_text(new_text, encoding="utf-8")
    print(f"[적용] {path.name}")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    root = Path(sys.argv[1])
    ko_json = Path(sys.argv[2])
    switch_dir = root / "Source/Core/DolphinSwitch"

    # 번역 파일이 올바른 JSON 인지 먼저 확인한다.
    data = json.loads(ko_json.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in data.items()
    ):
        sys.exit("[오류] ko.json 은 문자열-문자열 쌍의 JSON 객체여야 합니다")

    # 1. 언어 목록: std::array<LauncherLanguage, N> 의 N 을 하나 늘리고 끝에 Korean 을 붙인다.
    #    영어 UI(표준 글꼴)에서도 깨지지 않도록 표시 이름은 중국어 항목처럼 영문으로 둔다.
    loc = switch_dir / "Localization.cpp"
    text = loc.read_text(encoding="utf-8")
    if '{"ko", "Korean"}' in text:
        print("[건너뜀] Localization.cpp: 이미 적용됨")
    else:
        match = re.search(
            r"constexpr std::array<LauncherLanguage, (\d+)> LANGUAGES = \{\{(.*?)\}\};", text, re.S
        )
        if not match:
            sys.exit("[오류] Localization.cpp: LANGUAGES 배열을 찾지 못했습니다")
        count = int(match.group(1))
        body = match.group(2).rstrip()
        replacement = (
            f"constexpr std::array<LauncherLanguage, {count + 1}> LANGUAGES = {{{{{body},\n"
            f'    {{"ko", "Korean"}}}}}};'
        )
        text = text[: match.start()] + replacement + text[match.end() :]
        loc.write_text(text, encoding="utf-8")
        print("[적용] Localization.cpp")
    if 'm_resolved_code == "ko"' not in text:
        sys.exit("[오류] Localization.cpp: 한국어 글꼴 분기(GetFontFamily)가 없습니다")

    # 2. gettext 카탈로그 목록
    patch(
        switch_dir / "CMakeLists.txt",
        r"set\(_switch_translation_languages ([^)]*?)\)",
        r"set(_switch_translation_languages \1 ko)",
        " ko)",
    )
    if not (root / "Languages/po/ko.po").is_file():
        sys.exit("[오류] Languages/po/ko.po 가 없습니다")

    # 3. 런처 번역 JSON
    dest = root / "Data/Sys/i18n/launcher/ko.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ko_json, dest)
    print(f"[적용] {dest.relative_to(root)} ({len(data)}개 문자열)")


if __name__ == "__main__":
    main()
