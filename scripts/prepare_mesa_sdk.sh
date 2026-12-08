#!/usr/bin/env bash
# 원본의 Tools/Switch/prepare_mesa_sdk.sh 를 실행해 Mesa SDK 를 준비한다.
#
# 사용법: prepare_mesa_sdk.sh <dolphin-nx 소스 루트> <SDK 스테이징 폴더> <출력 폴더>
#
# 리눅스에서 빌드한 libvulkan.a 에는 vulkan-dispatch.o(libnvk 전체를 묶은 객체)와 같은 내용의
# 낱개 객체가 함께 들어 있을 수 있다. 그러면 원본 스크립트의 부분 링크가 "multiple definition"
# 으로 실패하므로, 그때는 vulkan-dispatch.o 를 먼저 링크하도록 바꾼 사본으로 다시 시도한다.
# 이렇게 하면 중복 객체는 아직 정의되지 않은 심볼이 있을 때만 끌려온다.
set -euo pipefail

SRC="$1"
STAGE="$2"
OUT="$3"
DEVKITPRO="${DEVKITPRO:-/opt/devkitpro}"
BIN="${DEVKITPRO}/devkitA64/bin"
ORIGINAL="${SRC}/Tools/Switch/prepare_mesa_sdk.sh"
WORKDIR="$(mktemp -d)"
trap 'rm -rf -- "${WORKDIR}"' EXIT

(cd "${STAGE}" && zip -q -r "${WORKDIR}/mesa-sdk.zip" .)

LIB="$(find "${STAGE}" -path '*/lib/libvulkan.a' | head -1)"
echo "== libvulkan.a 진단 =="
(
  set +o pipefail
  members="$("${BIN}/aarch64-none-elf-ar" t "${LIB}")"
  echo "객체 수: $(printf '%s\n' "${members}" | wc -l)"
  echo "앞쪽 객체: $(printf '%s\n' "${members}" | sed -n '1,3p' | tr '\n' ' ')"
  echo "vulkan-dispatch.o 위치: $(printf '%s\n' "${members}" | grep -n -x 'vulkan-dispatch.o' | cut -d: -f1 | tr '\n' ' ')"
  echo "이름이 겹치는 객체 수: $(printf '%s\n' "${members}" | sort | uniq -d | wc -l)"
) || true

if bash "${ORIGINAL}" "${WORKDIR}/mesa-sdk.zip" "${OUT}" 2> "${WORKDIR}/first.log"; then
  echo "원본 준비 스크립트 성공"
  exit 0
fi
echo "원본 준비 스크립트 실패 (multiple definition $(grep -c 'multiple definition' "${WORKDIR}/first.log" || true)건). 처음 몇 줄:"
grep -v 'multiple definition\|in function' "${WORKDIR}/first.log" | head -10 || true
head -4 "${WORKDIR}/first.log" | cut -c1-400

PATCHED="${WORKDIR}/prepare_dispatch_first.sh"
python3 - "${ORIGINAL}" "${PATCHED}" <<'PY'
import sys
src, dst = sys.argv[1:3]
text = open(src, encoding="utf-8").read()
old = '  --start-group "${PREPARED}/lib/libvulkan.a" --end-group \\\n'
if old not in text:
    sys.exit("[오류] 원본 준비 스크립트에서 링크 명령을 찾지 못했습니다")
new = '  "${WORK}/dispatch/vulkan-dispatch.o" \\\n' + old
text = text.replace(old, new, 1)
marker = 'MERGED="${WORK}/libvulkan_merged.o"\n'
if marker not in text:
    sys.exit("[오류] 원본 준비 스크립트에서 MERGED 정의를 찾지 못했습니다")
extract = (
    'mkdir -p "${WORK}/dispatch"\n'
    '(cd "${WORK}/dispatch" && "${AR}" x "${PREPARED}/lib/libvulkan.a" vulkan-dispatch.o)\n'
)
text = text.replace(marker, marker + extract, 1)
# ROOT 는 스크립트 위치로 계산되므로 사본에서는 쓰지 않도록 그대로 두되, 실행 위치만 다르다.
open(dst, "w", encoding="utf-8").write(text)
PY
echo "vulkan-dispatch.o 를 먼저 링크하는 방식으로 다시 시도합니다"
bash "${PATCHED}" "${WORKDIR}/mesa-sdk.zip" "${OUT}"
