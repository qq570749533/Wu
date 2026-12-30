#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
REPO_URL="${REPO_URL:-https://qq570749533.github.io/Wu/}"; mkdir -p debs
command -v apt-ftparchive >/dev/null 2>&1 || { echo "缺少 apt-ftparchive"; exit 1; }
DEBS_ABS="$ROOT/debs"
if apt-ftparchive packages "$DEBS_ABS" >/dev/null 2>&1; then
  apt-ftparchive packages "$DEBS_ABS" | sed "s#^Filename: .*/#Filename: debs/#" > Packages
else
  SCAN="$(mktemp -d)/debs"; mkdir -p "$SCAN"; cp -f "$DEBS_ABS"/*.deb "$SCAN"/ 2>/dev/null || true
  apt-ftparchive packages "$SCAN" | sed "s#^Filename: .*/#Filename: debs/#" > Packages
fi
[ -f overrides.json ] && command -v python3 >/dev/null 2>&1 && python3 scripts/apply-overrides.py
# Section 统一成中文大类（规则分类，新包自动归类）
python3 scripts/apply-sections.py
# dates.json: 前端「按最新」排序依赖它，取每个 deb 最后一次提交时间
python3 - <<'PYEOF'
import subprocess, json, os
dates = {}
if os.path.isdir('.git'):
    out = subprocess.check_output(['git','-c','core.quotepath=false','log','--format=@%cI','--name-only','--','debs/'], text=True)
    cur = ''
    for line in out.splitlines():
        if line.startswith('@'): cur = line[1:]
        elif line.startswith('debs/') and line not in dates: dates[line] = cur
for name in os.listdir('debs'):
    path = 'debs/' + name
    if name.endswith('.deb') and path not in dates:
        dates[path] = subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'], text=True).strip()
json.dump(dates, open('dates.json','w'), ensure_ascii=False, sort_keys=True)
print('dates.json:', len(dates), 'entries')
PYEOF
gzip -9 -nkf Packages
gen_hashes(){ local alg="$1"; shift; local f; for f in "$@"; do [ -f "$f" ] || continue;
  local size; size=$(wc -c < "$f" | tr -d ' '); local h;
  case "$alg" in md5) h=$(md5sum "$f"|awk '{print $1}');; sha256) h=$(sha256sum "$f"|awk '{print $1}');; esac
  printf ' %s  %s %s\n' "$h" "$size" "$f"; done; }
# Architectures 按 Packages 实际架构生成（现全 iphoneos-arm64e），不写死双架构口径
ARCHS=$(awk '/^Architecture:/{print $2}' Packages | sort -u | tr '\n' ' ' | sed 's/ $//')
[ -n "$ARCHS" ] || ARCHS="iphoneos-arm64e"
{ echo "Origin: 一个人的冬季"; echo "Label: 一个人的冬季"; echo "Suite: stable"; echo "Version: 1.1";
  echo "Codename: ios"; echo "Architectures: $ARCHS"; echo "Components: main";
  echo "Date: $(date -u '+%a, %d %b %Y %H:%M:%S UTC')";
  echo "Description: qq570749533 的越狱软件源（iphoneos-arm64e）"; echo "Support: $REPO_URL";
  echo "MD5Sum:"; gen_hashes md5 Packages Packages.gz; echo "SHA256:"; gen_hashes sha256 Packages Packages.gz; } > Release
echo "索引完成: $(grep -c '^Package:' Packages) 个包"