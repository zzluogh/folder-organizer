# folder-organizer

一个把「乱成一团的文件夹」变成「一眼能看懂的目录结构」的 WorkBuddy skill。
**只移动，不删除；默认预览，确认后才动手；每一步都能回滚。**

```bash
git clone https://github.com/zzluogh/folder-organizer ~/.workbuddy/skills/folder-organizer
```

版本：v1.1.0 · 许可：MIT · 零必需依赖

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

> 如果 `github.com:443` 连不上（部分地区常见），改用 GitHub 保留的 SSH 443 通道，效果完全一样：
>
> ```bash
> git clone ssh://git@ssh.github.com:443/zzluogh/folder-organizer.git ~/.workbuddy/skills/folder-organizer
> ```
>
> 走 SSH 需要在 GitHub 账号里先添加本机公钥。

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

## 二次改造（自己改一份）

这个 skill 全部是纯文本 + 两个 Python 脚本，没有编译、没有加密，改起来不需要理解框架。

**先做一件事：复制一份再改。** 直接改 `~/.workbuddy/skills/folder-organizer/` 会覆盖原版，而且下次更新会冲突：

```bash
cp -r ~/.workbuddy/skills/folder-organizer ~/.workbuddy/skills/my-organizer
```

然后把 `my-organizer/SKILL.md` 开头 frontmatter 的 `name` 和 `description` 改成你自己的，否则两个 skill 会抢同一个触发词。

### 按需求选改造点

| 你想改什么 | 改哪里 | 说明 |
|---|---|---|
| **整理哪个目录** | 不用改代码 | 不传路径就整理当前目录，见下方 |
| 什么时候被唤起 | `SKILL.md` frontmatter 的 `description` | 触发词决定命中率。写具体场景，别写"整理文件"这种泛词 |
| 分类成哪些目录 | `SKILL.md` 的分类维度段 + `references/doc-templates.md` | 把示例目录换成你领域的（`01-合同`、`02-发票`…） |
| 盘点的检测项 | `scripts/inventory.py` 里的 `DEFAULT_EXCLUDE` 和可疑命名规则表 | 加自己的关键词，比如 `含"定稿"`、`含"扫描件"` |
| 搬运时的拦截 | `scripts/apply_moves.py` 的 `preflight()` | 加一条"目标目录必须已存在"之类的新规则 |
| 生成的说明文档长什么样 | `references/doc-templates.md` | README / 整理日志 / 待确认清单三个模板都在这 |

### 只想"整理当前文件夹"——已经支持，不用改

```bash
cd /path/to/那个乱文件夹

python scripts/inventory.py                 # 不给路径 = 盘点当前目录
python scripts/apply_moves.py plan.json     # plan.json 里可以不写 root，默认取它所在目录
```

`plan.json` 也可以省掉 `root` 字段，脚本按 `plan.json` 自身所在目录处理：

```json
{
  "mkdir": ["01-资料"],
  "moves": [{"src": "note.txt", "dst": "01-资料/note.txt"}]
}
```

**这种写法的代价**：plan.json 必须放在目标目录里，搬完记得它自己也在被整理的范围内（建议把它加进 `DEFAULT_EXCLUDE`，或放在目标目录外、显式写 `root`）。

### 改造后自检三行

```bash
python -m py_compile scripts/*.py        # 语法
python scripts/inventory.py . --depth 1  # 能跑、能出报告
git diff                                 # 看清楚自己改了什么
```

**不要动的部分**：四条铁律（不删除、不覆盖、不越界、可回滚）在 `apply_moves.py` 的 `resolve()` 和 `preflight()` 里实现，删掉就失去了这个工具最有价值的东西。要放宽也请只加不放。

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
