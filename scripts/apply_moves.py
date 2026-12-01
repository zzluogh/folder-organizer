#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 plan.json 安全搬运文件：默认 dry-run，只有加 --commit 才真正移动。

铁律（与 SKILL.md 一致）：
  1. 只处理 root 目录内的路径，越界目标一律拒绝。
  2. 永不覆盖：目标已存在即中止该条并报错。
  3. 永不删除：目录只增不减，不做 rmdir / unlink / 回收站。
  4. 每次 --commit 都写一份 run-<时间>.json，可用于 --rollback 反向搬回。

plan.json 结构:
{
  "root": "/path/to/folder",
  "mkdir": ["00-说明与日志", "01-项目产出"],
  "moves": [
    {"src": "会议纪要.txt", "dst": "01-项目产出/会议纪要.txt", "note": "平级移动"},
    {"src": "附件/1.pdf", "dst": "02-参考资料/供应商报价单_20260101.pdf"}
  ]
}
src / dst 可写相对 root 的路径，也可写绝对路径（必须在 root 内）。
root 可省略；省略时按 plan.json 所在目录处理，适合"整理当前文件夹"。

用法:
  python apply_moves.py plan.json                # 预览，不动文件
  python apply_moves.py plan.json --commit       # 执行
  python apply_moves.py --rollback <run.json>    # 预览回滚
  python apply_moves.py --rollback <run.json> --commit
"""
import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024.0


def resolve(root: Path, p: str) -> Path:
    """把 plan 里的路径解析成绝对路径，并确保落在 root 内。"""
    path = Path(p)
    path = (root / path).resolve() if not path.is_absolute() else path.resolve()
    try:
        path.relative_to(root)
    except ValueError:
        raise SystemExit(f"❌ 越界：{path} 不在 {root} 内，拒绝执行（铁律 1）")
    return path


def snapshot(root: Path) -> tuple[int, int]:
    files = size = 0
    for cur, dnames, fnames in os.walk(root):
        dnames[:] = [d for d in dnames if d not in (".git", ".organizer", "node_modules", "__pycache__")]
        for fn in fnames:
            try:
                files += 1
                size += (Path(cur) / fn).stat().st_size
            except OSError:
                pass
    return files, size


def load_plan(path: Path) -> tuple[Path, list[str], list[dict]]:
    plan = json.loads(path.read_text(encoding="utf-8"))
    # root 省略时按 plan.json 所在目录处理，便于"整理当前文件夹"
    root = Path(plan.get("root") or path.parent).expanduser().resolve()
    if not root.is_dir():
        sys.exit(f"❌ root 不存在: {root}")
    mkdirs = plan.get("mkdir") or []
    moves = plan.get("moves") or []
    if not moves and not mkdirs:
        sys.exit("❌ plan.json 里既没有 mkdir 也没有 moves")
    return root, mkdirs, moves


def preflight(root: Path, mkdirs: list[str], moves: list[dict], commit: bool):
    errors, seen_src, seen_dst, rows = [], set(), set(), []
    dirs_to_make = []
    for d in mkdirs:
        target = resolve(root, d)
        dirs_to_make.append(target)
        if not target.exists() and not commit:
            rows.append(("新建目录", str(target.relative_to(root)).replace("\\", "/"), "—", "—"))

    for m in moves:
        src = resolve(root, m["src"])
        dst = resolve(root, m["dst"])
        note = m.get("note", "")
        if src == dst:
            errors.append(f"源与目标相同: {m['src']}")
            continue
        if not src.exists():
            errors.append(f"源不存在: {m['src']}")
            continue
        if dst.exists():
            errors.append(f"目标已存在，拒绝覆盖: {m['dst']}")
            continue
        if str(src) in seen_src:
            errors.append(f"同一源被重复搬运: {m['src']}")
            continue
        if str(dst) in seen_dst:
            errors.append(f"多个源指向同一目标: {m['dst']}")
            continue
        seen_src.add(str(src))
        seen_dst.add(str(dst))
        rows.append((("移动" if src.is_file() else "移动目录"),
                     str(src.relative_to(root)).replace("\\", "/"),
                     str(dst.relative_to(root)).replace("\\", "/"),
                     note))
    return errors, rows, dirs_to_make


def do_commit(root: Path, moves: list[dict], dirs_to_make: list[Path], log_dir: Path):
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d-%H%M%S")
    log_path = log_dir / f"run-{ts}.json"

    for d in dirs_to_make:
        d.mkdir(parents=True, exist_ok=True)

    before_files, before_bytes = snapshot(root)
    done = []
    for m in moves:
        src = resolve(root, m["src"])
        dst = resolve(root, m["dst"])
        try:
            size = src.stat().st_size if src.is_file() else 0
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                print(f"  跳过（目标已出现）: {m['dst']}")
                continue
            shutil.move(str(src), str(dst))
            done.append({"src": str(src), "dst": str(dst), "bytes": size,
                         "note": m.get("note", ""), "at": time.strftime("%Y-%m-%d %H:%M:%S")})
            print(f"  ✓ {m['src']} → {m['dst']}")
        except Exception as e:
            print(f"  ✗ 失败 {m['src']}: {e}")
    after_files, after_bytes = snapshot(root)

    payload = {
        "root": str(root),
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "mkdir": [str(d) for d in dirs_to_make],
        "moves": done,
        "before": {"files": before_files, "bytes": before_bytes},
        "after": {"files": after_files, "bytes": after_bytes},
    }
    log_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n移动 {len(done)} 项")
    print(f"文件数 {before_files} → {after_files}｜总字节 {before_bytes} → {after_bytes}"
          f"（差 {after_bytes - before_bytes:+d}，应为 0）")
    print(f"运行日志: {log_path}")
    print(f"回滚命令: python apply_moves.py --rollback \"{log_path}\" --commit")
    return log_path


def do_rollback(log_path: Path, commit: bool):
    payload = json.loads(log_path.read_text(encoding="utf-8"))
    root = Path(payload["root"]).resolve()
    moves = payload["moves"]
    print(f"回滚 {len(moves)} 项（root={root}）")
    blocked = 0
    for m in reversed(moves):
        src, dst = Path(m["src"]), Path(m["dst"])
        if not dst.exists():
            print(f"  ⚠ 已不在目标位置，跳过: {dst}")
            blocked += 1
            continue
        if src.exists():
            print(f"  ⚠ 原位置已有同名文件，跳过（不覆盖）: {src}")
            blocked += 1
            continue
        print(f"  ↩ {dst.name} → {src}")
        if commit:
            src.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dst), str(src))
    if commit:
        print(f"\n回滚完成，跳过 {blocked} 项。目录未删除（铁律 3）。")
    else:
        print("\n以上为预览。加 --commit 才会执行。")


def main():
    ap = argparse.ArgumentParser(description="按 plan.json 安全搬运（默认 dry-run）")
    ap.add_argument("plan", nargs="?", help="plan.json 路径")
    ap.add_argument("--rollback", help="按运行日志反向搬回")
    ap.add_argument("--commit", action="store_true", help="真正执行（默认只预览）")
    ap.add_argument("--log-dir", help="运行日志目录，默认 <root>/.organizer/runs")
    a = ap.parse_args()

    if a.rollback:
        do_rollback(Path(a.rollback), a.commit)
        return

    if not a.plan:
        sys.exit("需要 plan.json，或使用 --rollback")

    root, mkdirs, moves = load_plan(Path(a.plan))
    errors, rows, dirs_to_make = preflight(root, mkdirs, moves, a.commit)

    w1 = max([len(r[1]) for r in rows] + [8])
    w2 = max([len(r[2]) for r in rows] + [8])
    print(f"root: {root}")
    print(f"{'动作':<6} {'源':<{w1}}  目标")
    print("-" * (w1 + w2 + 12))
    for act, s, d, note in rows:
        print(f"{act:<6} {s:<{w1}}  {d}" + (f"   [{note}]" if note else ""))

    if errors:
        print("\n❌ 预检发现阻塞问题：")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    if not a.commit:
        print(f"\n预检通过：{len(rows)} 项待执行（未做任何变更）。加 --commit 执行。")
        return

    log_dir = Path(a.log_dir).resolve() if a.log_dir else root / ".organizer" / "runs"
    print("\n开始执行…")
    do_commit(root, moves, dirs_to_make, log_dir)


if __name__ == "__main__":
    main()
