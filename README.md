# folder-organizer

一个把「乱成一团的文件夹」变成「一眼能看懂的目录结构」的 WorkBuddy skill。
**只移动，不删除；默认预览，确认后才动手；每一步都能回滚。**

```bash
git clone https://github.com/zzluogh/folder-organizer ~/.workbuddy/skills/folder-organizer
```

版本：v1.0.0 · 许可：MIT · 零必需依赖

---

## 它解决什么问题

整理前，所有东西堆在一层：

```
Download/
├── 1.pdf
├── 826-1.jpg
├── 826-2.jpg
├── 报告（最终版）.docx
├── 报告（最终版2）.docx
├── 客户资料/
├── 会议纪要.txt
└── backup.bak
```

整理后，按**使用场景**分线（不是按文件格式分堆）：

```
Download/
├── 00-说明与日志/          整理报告、日志、待确认清单
├── 01-项目产出/            报告、纪要
├── 02-参考资料/            客户资料、报价单
├── 99-归档备份/            backup.bak
└── AGENTS.md               本目录的操作规则
```

区别在于：**每个文件都能回答「它是什么、什么时候会用」**，而不只是「它是 PDF」。

---

## 安装

三种方式，任选其一。

**方式一：git clone（能随时 `git pull` 升级）**

```bash
git clone https://github.com/zzluogh/folder-organizer ~/.workbuddy/skills/folder-organizer
```

**方式二：解压到用户级目录（推荐，所有项目可用）**

```bash
# 把 zip 解压到
~/.workbuddy/skills/folder-organizer/
# 结果应是 SKILL.md 直接在该目录下，而不是多套一层文件夹
```

**方式三：解压到项目级目录（只对某个仓库生效）**

```bash
<你的项目>/.workbuddy/skills/folder-organizer/
```

**方式四：技能市场**

搜索 `folder-organizer` 安装即可。

装完**重启会话**，新 skill 才会出现在可用列表里。

---

## 快速开始

### 1. 只读盘点

```bash
python scripts/inventory.py "D:/Download" --depth 2
```

输出会告诉你：有哪些类型的文件、各占多少体积、哪些可能是重复、哪些文件名可疑、图片多大、PDF 几页。
**这一步不动任何文件。**

### 2. 写一份搬运计划

把判断结果写成 `plan.json`：

```json
{
  "root": "D:/Download",
  "mkdir": ["00-说明与日志", "01-项目产出", "02-参考资料"],
  "moves": [
    {"src": "会议纪要.txt", "dst": "01-项目产出/会议纪要.txt", "note": "项目文档"},
    {"src": "1.pdf", "dst": "02-参考资料/供应商报价单_20260101.pdf", "note": "按首页内容改名"}
  ]
}
```

### 3. 先预览，再执行

```bash
python scripts/apply_moves.py plan.json            # 预览：只打表，不动文件
python scripts/apply_moves.py plan.json --commit   # 确认无误后执行
```

执行完会自动核对「文件数 / 总字节」并打印回滚命令：

```bash
# 搬错了？整批搬回去
python scripts/apply_moves.py --rollback "<run-xxx.json>" --commit
```

---

## 安全边界

这个工具的设计前提是：**整理文件是不可逆操作的近亲，所以默认什么都不做。**

| 保证 | 实现方式 |
|---|---|
| 不删除任何文件 | 代码里没有 `rm` / `unlink` / 清空目录的调用；回滚只搬回、不删目录 |
| 不覆盖同名文件 | 目标已存在即中止该条，报告后跳过 |
| 不越界 | 任何不在 `root` 内的路径直接拒绝执行 |
| 默认不改动 | 不加 `--commit` 时只打印计划表 |
| 可追溯 | 每次执行写 `run-<时间>.json`，含每一条的源、目标、字节数 |
| 可回滚 | 按运行日志反向搬回，原位置有同名文件时拒绝覆盖 |

---

## 注意事项

**1. 跨分区移动 = 复制 + 删源**

同一磁盘内移动是瞬时改名；跨磁盘（C: → D:、本机 → 移动硬盘）时 Python 会退化成「复制后删除源文件」。内容不会丢，但过程中断可能留下不完整文件。
**建议：优先在同一个磁盘内整理；跨盘前先做一份备份。**

**2. 隐藏目录会被跳过**

以 `.` 开头的目录、`.git`、`node_modules`、`__pycache__` 等默认不参与盘点。想整理 `.config` 这类目录，需要先改 `inventory.py` 里的 `DEFAULT_EXCLUDE`。

**3. 它会读取文件内容**

为了判断 `1.pdf` 到底是什么，脚本会读 PDF 首页文本、图片首屏、文本文件开头。**全部是本地读取，不联网、不上传**，但你需要知道助手会翻这些文件。

**4. 重复判定分两步**

先比文件大小，再比 MD5。只比文件名会把「同名但内容不同」误判成重复，这也是为什么 `最终版.docx` 和 `最终版2.docx` 不会被当成同一个文件。

**5. 超大文件不算哈希**

默认 200 MB 以上的文件跳过 MD5 计算（避免卡住），这类大文件需要人工判断。

---

## 目录结构

```
folder-organizer/
├── SKILL.md                      agent 读的操作手册（流程与判定规则）
├── README.md                     本文件，给人看
├── LICENSE                       MIT
├── scripts/
│   ├── inventory.py              只读盘点
│   └── apply_moves.py            预检 + 搬运 + 核对 + 回滚
└── references/
    ├── agents-template.md        AGENTS.md 规则模板
    └── doc-templates.md          README / 日志 / 待确认清单 模板
```

---

## 环境要求

- Python 3.9 以上，**核心功能无需第三方包**
- 可选：`Pillow`（读图片尺寸）、`pypdf`（读 PDF 页数）——缺失时自动跳过，不影响主流程
- Windows / macOS / Linux 通用

---

## 常见问题

**Q：会不会把我的文件弄丢？**
脚本没有任何删除入口。唯一的风险是「搬到了你没想到的位置」，而这有运行日志可查、可一键回滚。

**Q：能不能自动帮我分类，不用我写 plan.json？**
可以——把盘点结果给 agent，让它生成 plan.json 并解释每条的理由，你只做确认。这也是本 skill 的标准用法。

**Q：搬完留下一个空目录，要不要删？**
脚本不会删。空目录会列进待确认清单，由你决定。

**Q：能整理网络盘 / 移动硬盘吗？**
可以，但注意上面第 1 条：跨设备移动会走「复制 + 删源」路径。

---

## 许可

MIT，可自由使用、修改、再分发。
