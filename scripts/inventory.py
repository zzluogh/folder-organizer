#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读盘点一个目录：结构、类型分布、体积、疑似重复、可疑命名。

绝不写入、移动、删除任何被盘点目录内的文件（除非显式 --out 指定报告路径）。

用法:
  python inventory.py <root> [--format md|json] [--depth 2] [--max-hash-mb 200]
                      [--exclude DIR ...] [--out 报告.md]
"""
import argparse
import hashlib
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

DEFAULT_EXCLUDE = {".git", ".svn", "node_modules", "__pycache__", ".venv", "venv",
                   ".idea", ".vscode", ".DS_Store", ".workbuddy"}

# 命名可疑特征
SUSPICIOUS_PATTERNS = [
    ("纯数字/无信息量名", lambda n: Path(n).stem.replace("-", "").replace("_", "").isdigit()),
    ("含全角【】", lambda n: "【" in n or "】" in n),
    ("含多余空格", lambda n: "  " in n or n != n.strip()),
    ("含备份/旧版标记", lambda n: any(k in n.lower() for k in
        (".bak", "_bak", "备份", "旧版", "old", "copy", "副本", "最终版", "final"))),
    ("名称过长(>60字)", lambda n: len(n) > 60),
]


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024.0
    return f"{n:.1f} TB"


def md5(path: Path, limit_mb: int) -> str | None:
    if path.stat().st_size > limit_mb * 1024 * 1024:
        return None
    h = hashlib.md5()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def probe(path: Path) -> dict:
    """尽力读取图片尺寸 / PDF 页数，失败静默跳过。"""
    info = {}
    ext = path.suffix.lower()
    try:
        if ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
            from PIL import Image
            with Image.open(path) as im:
                info["size"] = f"{im.size[0]}×{im.size[1]}"
        elif ext == ".pdf":
            import pypdf
            with open(path, "rb") as f:
                info["pages"] = len(pypdf.PdfReader(f).pages)
    except Exception:
        pass
    return info


def scan(root: Path, exclude: set[str], max_hash_mb: int) -> dict:
    """完整遍历（不受展示深度限制），保证统计口径准确。"""
    files, dirs = [], []
    for cur, dnames, fnames in os.walk(root):
        rel_cur = Path(cur).relative_to(root)
        dnames[:] = sorted(d for d in dnames if d not in exclude and not d.startswith("."))
        if rel_cur.parts:
            dirs.append(str(rel_cur).replace("\\", "/"))
        for fn in sorted(fnames):
            p = Path(cur) / fn
            try:
                st = p.stat()
            except OSError:
                continue
            files.append({
                "path": str(p.relative_to(root)).replace("\\", "/"),
                "name": fn,
                "ext": p.suffix.lower() or "(无扩展名)",
                "bytes": st.st_size,
                "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
                "depth": len(rel_cur.parts),
                "_abs": p,
            })
    return {"root": str(root), "files": files, "dirs": dirs}


def analyze(data: dict, max_hash_mb: int) -> dict:
    files = data["files"]
    total = sum(f["bytes"] for f in files)

    by_ext = defaultdict(lambda: {"count": 0, "bytes": 0})
    for f in files:
        by_ext[f["ext"]]["count"] += 1
        by_ext[f["ext"]]["bytes"] += f["bytes"]

    # 重复候选：同大小 → 再比 md5
    by_size = defaultdict(list)
    for f in files:
        by_size[f["bytes"]].append(f)
    dups = []
    for size, group in by_size.items():
        if len(group) < 2 or size == 0:
            continue
        hashed = defaultdict(list)
        for f in group:
            h = md5(f["_abs"], max_hash_mb)
            hashed[h or f"siz:{size}"].append(f)
        for h, g in hashed.items():
            if len(g) > 1:
                dups.append({"md5": h, "bytes": size, "files": [x["path"] for x in g]})

    suspicious = []
    for f in files:
        hits = [label for label, test in SUSPICIOUS_PATTERNS if test(f["name"])]
        if hits:
            suspicious.append({"path": f["path"], "tags": hits, "bytes": f["bytes"]})

    probes = {}
    for f in files:
        if f["ext"] in (".png", ".jpg", ".jpeg", ".pdf", ".webp", ".gif", ".bmp"):
            info = probe(f["_abs"])
            if info:
                probes[f["path"]] = info

    return {
        "totals": {"files": len(files), "dirs": len(data["dirs"]),
                   "bytes": total, "human": human(total)},
        "by_ext": {k: v for k, v in sorted(by_ext.items(), key=lambda x: -x[1]["bytes"])},
        "largest": sorted(files, key=lambda x: -x["bytes"])[:10],
        "duplicates": dups,
        "suspicious": suspicious,
        "probes": probes,
    }


def _subtree_stats(path: Path) -> tuple[int, int]:
    n = s = 0
    for cur, dn, fn in os.walk(path):
        dn[:] = [d for d in dn if d not in DEFAULT_EXCLUDE and not d.startswith(".")]
        for f in fn:
            try:
                n += 1
                s += (Path(cur) / f).stat().st_size
            except OSError:
                pass
    return n, s


def render_tree(root: Path, depth: int) -> list[str]:
    out: list[str] = []

    def walk(d: Path, prefix: str, level: int):
        try:
            entries = sorted(
                [p for p in d.iterdir()
                 if p.name not in DEFAULT_EXCLUDE and not p.name.startswith(".")],
                key=lambda p: (p.is_file(), p.name.lower()))
        except OSError:
            return
        for i, p in enumerate(entries):
            last = i == len(entries) - 1
            branch = "└── " if last else "├── "
            if p.is_file():
                try:
                    out.append(f"{prefix}{branch}{p.name}   ({human(p.stat().st_size)})")
                except OSError:
                    out.append(f"{prefix}{branch}{p.name}")
            elif level >= depth:
                n, s = _subtree_stats(p)
                out.append(f"{prefix}{branch}{p.name}/   … {n} 个文件, {human(s)}")
            else:
                out.append(f"{prefix}{branch}{p.name}/")
                walk(p, prefix + ("    " if last else "│   "), level + 1)

    walk(root, "", 1)
    return out


def render_md(data: dict, res: dict, depth: int) -> str:
    L = []
    t = res["totals"]
    L.append(f"# 只读盘点 · {data['root']}\n")
    L.append(f"> 生成时间 {time.strftime('%Y-%m-%d %H:%M')} ｜ 文件 {t['files']} 个 ｜ "
             f"目录 {t['dirs']} 个 ｜ 合计 {t['human']} ｜ **本次未做任何变更**\n")

    L.append("\n## 一、类型分布\n")
    L.append("| 类型 | 数量 | 体积 | 占比 |")
    L.append("|---|---|---|---|")
    for ext, v in res["by_ext"].items():
        pct = v["bytes"] / t["bytes"] * 100 if t["bytes"] else 0
        L.append(f"| `{ext}` | {v['count']} | {human(v['bytes'])} | {pct:.0f}% |")

    L.append(f"\n## 二、目录结构（展示 {depth} 层，深层折叠为汇总）\n")
    L.append("```")
    L.extend(render_tree(Path(data["root"]), depth))
    L.append("```")

    L.append("\n## 三、体积最大的 10 个文件\n")
    L.append("| 文件 | 体积 | 修改时间 |")
    L.append("|---|---|---|")
    for f in res["largest"]:
        L.append(f"| `{f['path']}` | {human(f['bytes'])} | {f['mtime']} |")

    L.append("\n## 四、疑似重复（按大小 + MD5 全等判定）\n")
    if res["duplicates"]:
        L.append("| 组 | 体积 | 文件 |")
        L.append("|---|---|---|")
        for i, d in enumerate(res["duplicates"], 1):
            L.append(f"| {i} | {human(d['bytes'])} | " + "<br>".join(f"`{x}`" for x in d["files"]) + " |")
    else:
        L.append("无内容完全相同的文件。")

    L.append("\n## 五、可疑命名 / 待确认候选\n")
    if res["suspicious"]:
        L.append("| 文件 | 命中特征 | 体积 |")
        L.append("|---|---|---|")
        for s in res["suspicious"]:
            L.append(f"| `{s['path']}` | {'、'.join(s['tags'])} | {human(s['bytes'])} |")
    else:
        L.append("未发现明显可疑命名。")

    if res["probes"]:
        L.append("\n## 六、媒体/文档基本信息（用于判断用途）\n")
        L.append("| 文件 | 尺寸或页数 |")
        L.append("|---|---|")
        for p, info in res["probes"].items():
            desc = info.get("size") or (f"{info.get('pages')} 页" if info.get("pages") else "")
            L.append(f"| `{p}` | {desc} |")

    L.append("\n---\n\n**下一步**：把上表的分类判断与移动方案写成 plan.json，先用 "
             "`apply_moves.py plan.json`（默认 dry-run）预览，确认后再加 `--commit` 执行。")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="只读盘点目录（不给路径则盘点当前工作目录）")
    ap.add_argument("root", nargs="?", default=".", help="要盘点的目录，默认当前工作目录")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--depth", type=int, default=2, help="目录树展示/遍历深度，默认 2")
    ap.add_argument("--max-hash-mb", type=int, default=200, help="超过该体积的文件不再算 MD5")
    ap.add_argument("--exclude", nargs="*", default=[], help="额外排除的目录名")
    ap.add_argument("--out", help="把报告写到该路径（默认打印到 stdout）")
    a = ap.parse_args()

    root = Path(a.root).expanduser().resolve()
    if not root.is_dir():
        sys.exit(f"不是目录: {root}")
    print(f"盘点目标: {root}\n", file=sys.stderr)

    exclude = DEFAULT_EXCLUDE | set(a.exclude)
    data = scan(root, exclude, a.max_hash_mb)
    res = analyze(data, a.max_hash_mb)

    if a.format == "json":
        payload = {k: res[k] for k in ("totals", "by_ext", "duplicates", "suspicious", "probes")}
        payload["files"] = [{k: v for k, v in f.items() if k != "_abs"} for f in data["files"]]
        text = json.dumps(payload, ensure_ascii=False, indent=2)
    else:
        text = render_md(data, res, a.depth)

    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"报告已写入 {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
