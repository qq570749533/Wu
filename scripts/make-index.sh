#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
REPO_URL="${REPO_URL:-https://qq570749533.github.io/Wu/}"; mkdir -p debs
command -v apt-ftparchive >/dev/null 2>&1 || { echo "缺少 apt-ftparchive"; exit 1; }
# apt-ftparchive 只跑一遍：旧版先空跑探测再正式跑，全部 deb 的哈希要算两遍。
# 先写临时文件、成功才落 Packages，避免失败时留下半截索引。
TMP_INDEX="$(mktemp)"; trap 'rm -f "$TMP_INDEX"' EXIT
if apt-ftparchive packages "$ROOT/debs" > "$TMP_INDEX" 2>/dev/null; then
  sed "s#^Filename: .*/#Filename: debs/#" "$TMP_INDEX" > Packages
else
  # 回退：复制到临时目录再扫描（仓库路径含特殊字符等情况下的兜底）
  SCAN="$(mktemp -d)/debs"; mkdir -p "$SCAN"; cp -f "$ROOT/debs"/*.deb "$SCAN"/ 2>/dev/null || true
  apt-ftparchive packages "$SCAN" | sed "s#^Filename: .*/#Filename: debs/#" > Packages
  rm -rf "$(dirname "$SCAN")"
fi
[ -f overrides.json ] && command -v python3 >/dev/null 2>&1 && python3 scripts/apply-overrides.py
# dates.json 供主页「按最新」排序（数据来源见 scripts/make-dates.py）；失败不阻断索引
if command -v python3 >/dev/null 2>&1; then
  python3 scripts/make-dates.py || echo "警告: dates.json 生成失败，主页「按最新」排序将无数据" >&2
fi
# -n 不写入文件名/时间戳：Packages 不变时 Packages.gz 字节不变，不产生无意义提交
gzip -9 -n -kf Packages
gen_hashes(){ local alg="$1"; shift; local f; for f in "$@"; do [ -f "$f" ] || continue;
  local size; size=$(wc -c < "$f" | tr -d ' '); local h;
  case "$alg" in md5) h=$(md5sum "$f"|awk '{print $1}');; sha256) h=$(sha256sum "$f"|awk '{print $1}');; esac
  printf ' %s  %s %s\n' "$h" "$size" "$f"; done; }
{ echo "Origin: 一个人的冬季"; echo "Label: 一个人的冬季"; echo "Suite: stable"; echo "Version: 1.0";
  echo "Codename: ios"; echo "Architectures: iphoneos-arm64 iphoneos-arm64e"; echo "Components: main";
  echo "Description: qq570749533 的越狱软件源"; echo "Support: $REPO_URL";
  echo "MD5Sum:"; gen_hashes md5 Packages Packages.gz; echo "SHA256:"; gen_hashes sha256 Packages Packages.gz; } > Release
echo "索引完成: $(grep -c '^Package:' Packages) 个包"