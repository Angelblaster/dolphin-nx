#!/usr/bin/env python3
"""ko.json 검사: 형식, 자리표시자(%d, %s, {} 등)와 줄바꿈 개수 일치 여부.

사용법: check_ko.py <dolphin-nx 소스 루트> <ko.json 경로>
자리표시자가 어긋나면 오류로 멈추고, 소스에서 찾지 못한 키는 참고용으로만 알린다.
"""
import json
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"%[0-9.]*[dsufx%]|\{[^{}]*\}")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    root, ko_path = Path(sys.argv[1]), Path(sys.argv[2])
    data = json.loads(ko_path.read_text(encoding="utf-8"))
    errors = []
    for source, target in data.items():
        if not isinstance(target, str) or not target:
            errors.append(f"빈 번역: {source!r}")
            continue
        if sorted(PLACEHOLDER.findall(source)) != sorted(PLACEHOLDER.findall(target)):
            errors.append(f"자리표시자 불일치: {source!r} -> {target!r}")
        if source.count("\n") != target.count("\n"):
            errors.append(f"줄바꿈 개수 불일치: {source!r}")
        if (source[:1] == " ") != (target[:1] == " ") or (source[-1:] == " ") != (target[-1:] == " "):
            errors.append(f"앞뒤 공백 불일치: {source!r} -> {target!r}")
    blob = ""
    for path in (root / "Source/Core/DolphinSwitch").glob("*.cpp"):
        blob += path.read_text(encoding="utf-8", errors="replace")
    po = root / "Languages/po/dolphin-emu.pot"
    if po.is_file():
        blob += po.read_text(encoding="utf-8", errors="replace")
    unused = [s for s in data if json.dumps(s, ensure_ascii=False)[1:-1][:40] not in blob]
    print(f"ko.json: {len(data)}개 문자열, 소스에서 못 찾은 키 {len(unused)}개")
    for source in unused[:30]:
        print(f"  (참고) {source!r}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(f"[오류] {len(errors)}건")


if __name__ == "__main__":
    main()
