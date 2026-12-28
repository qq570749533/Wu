#!/usr/bin/env python3
"""生成 dates.json：{ "debs/<文件名>": "YYYY-MM-DD" }，供主页「按最新」排序。

数据来源：git 历史中每个 deb 最近一次被提交的日期（新版本同名覆盖会刷新日期）。
CI 需 actions/checkout 的 fetch-depth: 0 才能拿到完整历史；浅克隆或无 git 时
退化为保留已有 dates.json 的条目、只给新文件打当天日期，避免把全部日期冲成同一天。
由 scripts/make-index.sh 调用，产物随索引文件一起由 CI 提交。
"""
import datetime
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEBS_DIR = os.path.join(ROOT, "debs")
OUT = os.path.join(ROOT, "dates.json")


def git(*args):
    return subprocess.run(
        ["git", "-C", ROOT, "-c", "core.quotepath=false", *args],
        capture_output=True, text=True, timeout=120,
    )


def dates_from_history():
    """完整历史可用时返回 {path: date}，否则返回 None。"""
    probe = git("rev-parse", "--is-shallow-repository")
    if probe.returncode != 0 or probe.stdout.strip() != "false":
        return None
    log = git("log", "--format=%ad", "--date=format:%Y-%m-%d",
              "--name-only", "--", "debs")
    if log.returncode != 0:
        return None
    dates = {}
    current = None
    for line in log.stdout.splitlines():
        line = line.strip()
        if len(line) == 10 and line[4] == "-" and line[7] == "-":
            current = line  # git log 默认新→旧，文件首次出现即最近一次提交
        elif current and line.startswith("debs/") and line.endswith(".deb"):
            dates.setdefault(line, current)
    return dates


def main():
    files = sorted(
        "debs/" + name for name in os.listdir(DEBS_DIR) if name.endswith(".deb")
    ) if os.path.isdir(DEBS_DIR) else []

    dates = dates_from_history()
    if dates is None:
        print("make-dates: 无完整 git 历史，保留已有 dates.json 并补新文件",
              file=sys.stderr)
        dates = {}
        try:
            with open(OUT, encoding="utf-8") as fh:
                existing = json.load(fh)
            if isinstance(existing, dict):
                dates = {k: v for k, v in existing.items()
                         if isinstance(v, str)}
        except (OSError, ValueError):
            pass

    today = datetime.date.today().isoformat()
    result = {path: dates.get(path, today) for path in files}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, sort_keys=True, indent=1)
        fh.write("\n")
    print(f"dates.json: {len(result)} 个包")


if __name__ == "__main__":
    main()
