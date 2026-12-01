# folder-organizer

一个把「乱成一团的文件夹」变成「一眼能看懂的目录结构」的 WorkBuddy skill。
**只移动，不删除；默认预览，确认后才动手；每一步都能回滚。**

```bash
git clone https://github.com/zzluogh/folder-organizer ~/.workbuddy/skills/folder-organizer
```

- 仓库：<https://github.com/zzluogh/folder-organizer> ｜ 默认分支 `main`
- 已发布标签：`v1.1.0` / `v1.2.0` / `v1.2.1`（跟最新就克隆 `main`）
- 不想用 git：<https://github.com/zzluogh/folder-organizer/archive/refs/heads/main.zip>

版本：v1.2.1 · 许可：MIT · 零必需依赖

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

四种方式，任选其一。**只有方式一装出来的目录带 `.git`**，后面能直接 `git pull` 升级；其余三种都是「一份静态副本」，升级要按下一节走。

**方式一：git clone（唯一能 `git pull` 升级的方式）**

```bash
git clone https://github.com/zzluogh/folder-organizer ~/.workbuddy/skills/folder-organizer
```

Windows 上 `~` 只在 Git Bash / WSL 里有效。PowerShell 或 cmd 请写绝对路径：

```powershell
git clone https://github.com/zzluogh/folder-organizer "$HOME\.workbuddy\skills\folder-organizer"
```

想锁版本而不是跟 `main` 走，加 `--branch`：

```bash
git clone --branch v1.2.1 --depth 1 https://github.com/zzluogh/folder-organizer ~/.workbuddy/skills/folder-organizer
```

> **装不上时的三种退路**（本仓库实测都可用）：
>
> 1. **代理导致 502**：若本机设了 `HTTP_PROXY` / `HTTPS_PROXY`，git 可能报
>    `CONNECT tunnel failed, response 502`。临时绕过代理重试：
>    ```bash
>    env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy \
>      git clone https://github.com/zzluogh/folder-organizer ~/.workbuddy/skills/folder-organizer
>    ```
> 2. **`github.com:443` 连不上**（部分地区常见）：改用 GitHub 保留的 SSH 443 通道，效果完全一样：
>    ```bash
>    git clone ssh://git@ssh.github.com:443/zzluogh/folder-organizer.git ~/.workbuddy/skills/folder-organizer
>    ```
>    走 SSH 需要先在 GitHub 账号里添加本机公钥。
> 3. **完全不碰 git**：直接下 zip，见方式二。

**方式二：下载 zip 解压到用户级目录（推荐给大多数情况，所有项目可用）**

```bash
# 1. 下载
curl -L -o fo.zip https://github.com/zzluogh/folder-organizer/archive/refs/heads/main.zip
# 需要锁版本就把 URL 换成 .../archive/refs/tags/v1.2.1.zip

# 2. 解压（Git Bash / macOS / Linux）
unzip fo.zip -d ~/.workbuddy/skills/
mv ~/.workbuddy/skills/folder-organizer-main ~/.workbuddy/skills/folder-organizer
```

```powershell
# PowerShell 等价写法
Invoke-WebRequest -Uri "https://github.com/zzluogh/folder-organizer/archive/refs/heads/main.zip" -OutFile "$env:TEMP\fo.zip"
Expand-Archive "$env:TEMP\fo.zip" -DestinationPath "$HOME\.workbuddy\skills" -Force
Move-Item "$HOME\.workbuddy\skills\folder-organizer-main" "$HOME\.workbuddy\skills\folder-organizer"
```

> **最容易踩的坑**：zip 解出来会多套一层 `folder-organizer-main/`。**必须把这一层去掉**，让 `SKILL.md` 直接躺在技能目录下——否则 WorkBuddy 认不出这个 skill（它只认 `<技能目录>/SKILL.md`）。

**方式三：解压到项目级目录（只对某个仓库生效）**

```bash
<你的项目>/.workbuddy/skills/folder-organizer/
```

项目级与用户级同名时，通常项目级优先。只想在某个仓库里试这个 skill，用这种。

**方式四：技能市场**

搜索 `folder-organizer` 安装即可。

**装完三件事**

1. **重启会话**，新 skill 才会出现在可用列表里。
2. 自检目录层级（下面这条能列出文件就说明层级对了）：
   ```bash
   ls ~/.workbuddy/skills/folder-organizer/SKILL.md ~/.workbuddy/skills/folder-organizer/scripts/
   ```
3. 确认 Python 可用：`python --version`（需 3.9+）。

---

## 升级到新版本

**先说清一件事**：除方式一外，已装好的目录里**没有 `.git`**（只有 `.gitattributes` / `.gitignore` 这些普通文件）。所以不能 `cd` 进去 `git pull`，也不能对它直接 `git clone`（目标目录非空，git 会拒绝）。

先确认自己在哪种状态：

```bash
ls -d ~/.workbuddy/skills/folder-organizer/.git    # 有输出 = 能 pull；报 No such file = 走下面路线 A
```

### 路线 A · 覆盖式升级（大多数情况选这个）

安全、可控、不碰你的本地改动判断。

```bash
# 1. 拉到临时目录（Git Bash / macOS / Linux 都有 /tmp；Windows 上它就落在用户临时目录）
git clone --depth 1 https://github.com/zzluogh/folder-organizer /tmp/fo-new

# 2. 先看差异，别急着覆盖
diff -r --brief /tmp/fo-new ~/.workbuddy/skills/folder-organizer
```

> 若第 1 步报 `CONNECT tunnel failed, response 502`，按安装节「退路 1」绕过代理再试。

然后按差异决定：

- **差异只在新版本带来的内容**（说明你没改过本地文件）→ 逐文件覆盖，或直接把技能目录改名备份、把新副本改名顶上：
  ```bash
  mv ~/.workbuddy/skills/folder-organizer ~/.workbuddy/skills/folder-organizer.bak-$(date +%Y%m%d)
  cp -r /tmp/fo-new ~/.workbuddy/skills/folder-organizer
  ```
- **差异里有你自己改的东西**（改过分类目录、加过检测规则）→ 只覆盖 `scripts/`、`references/`，保留自己改过的 `SKILL.md`。

> **不要 `rm -rf` 旧目录再复制**。上面用 `mv` 改名备份，出问题能立刻改回来；`rm -rf` 一旦误删就没有回头路。备份确认无问题后再自己手动清。

### 路线 B · 让现有目录被仓库接管（之后能 `git pull`）

适合你**确实没改过本地文件**、又想以后一条命令升级的情况。

```bash
cd ~/.workbuddy/skills/folder-organizer

# 0. 先备份，这一步别省
cp -r . ~/.workbuddy/skills/folder-organizer.bak-$(date +%Y%m%d)

git init
git remote add origin https://github.com/zzluogh/folder-organizer
git fetch --depth 1 origin main
git checkout -f -B main --track origin/main   # -f 必须加：现有文件是「未跟踪」，不加会被拒绝
```

之后升级就是 `git pull`。

> **为什么必须加 `-f`**：`git init` 之后，目录里原有的 `SKILL.md`、`scripts/` 全是「未跟踪文件」，直接 `checkout` 会报
> `The following untracked working tree files would be overwritten… Aborting`。`-f` 表示用远端版本覆盖工作区——**这正是你要的效果**，但前提是第 0 步的备份已经做好。
> **风险**：本地未提交的改动会被覆盖。有自定义就选路线 A。
> **顺手注意**：`git init` 的默认分支可能是 `master`，所以这里显式 `-B main`；不写这一步后面设上游会失败。
> **另一个前提**：这个目录里如果还有你放的其他文件（临时笔记、测试数据），它们会变成「未跟踪文件」；`checkout -f` 不删它们，但 `git clean -fd` 会——别顺手敲。

### 有自定义改动？别在原目录改

按下面「二次改造」一节复制一份出去、改成自己的 skill 名。原目录保持干净，升级才不会打架。

---

## 在 WorkBuddy 里怎么用（建议切计划模式）

**一句话：整理文件夹这类任务，调用本 skill 时切到 Plan 模式，效果明显更好。**

位置在输入框旁的模式切换，三个选项：

| 模式 | 它的行为 | 适不适合整理任务 |
|---|---|---|
| **Agent** | 边说边做，直接动手 | 适合查资料、写代码、算数 |
| **Plan** | 先出方案，等你批准才执行 | **整理类任务选这个** |
| **Ask** | 只读只答，不动文件 | 只想先看看里面有什么 |

**为什么 Plan 模式更好**，说人话就是：这个 skill 有三层防护，强度不一样。

1. **代码层**：`--commit` 默认关闭。不敲这个参数，脚本只打表、不动任何文件。
2. **工具层**：执行前必须弹选择卡片（`全部执行 / 只搬不改名 / 暂不执行`），且拿到选择后本轮立刻结束，下一轮才动手。
3. **模式层**：Plan 模式下没拿到批准，写操作物理上执行不了。

前两层都得靠助手「记得这么做」，第三层不靠任何人自觉。三层叠起来，才真的不会出现「它自己觉得方案挺合理、直接搬完再汇报」。

**现成话术**：

- 第一步（Plan 模式）：`用 folder-organizer 整理 D:\Download，先只盘点，别动文件`
- 第二步（看完清单和方案后）：`按方案执行` / `按方案执行，但不要改名` / `先只搬 01 和 02 两批`

**一个边界**：Plan 模式下如果它直接给了方案、没弹选择卡片，属正常——模式批准本身就是那道闸门，不必再要求它弹卡片。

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
| 不用文字问一句就动手 | 必须弹出选择卡片拿到你的明确选择，且拿到后本轮即停，下一轮才执行 |
| 计划模式下物理无法写入 | Plan 模式未获批准时，写操作和 `--commit` 都执行不了，属模式层阻断（见「在 WorkBuddy 里怎么用」） |
| 可追溯 | 每次执行写 `run-<时间>.json`，含每一条的源、目标、字节数 |
| 可回滚 | 按运行日志反向搬回，原位置有同名文件时拒绝覆盖 |

---

## 它不是「问一句就自己动手」

这是 v1.2.0 重点修掉的问题。

**原来的毛病**：`SKILL.md` 里写着「把方案摆给用户，等确认」。但这只是一句自然语言，不是断点。模型读完可以自己判断「方案挺合理、风险不高」，然后直接跑完 `--commit` 才汇报——你从头到尾没机会说不。更糟的是流程里设了**两道**确认（方案确认 + dry-run 确认），两道反而更容易被合并成一道、或者一起跳过。

**根本原因**：同一件事有三层机制，强制力差很远。

| 层 | 形态 | 能不能拦住 | 说明 |
|---|---|---|---|
| 模式层 | Plan 模式 | **能** | 不给批准，写操作执行不了 |
| 工具层 | 选择卡片 | **半能** | 弹出即拦住，但要模型主动调用 |
| 文本层 | 正文写「等确认」 | **不能** | 模型可以自己判断、自己往下走 |

原来的写法落在**文本层**，所以同一个 skill 在不同轮次表现不一致：这次弹了卡片，下次可能直接搬完。

**现在的做法**（三层同时上）：

1. **只保留一道闸门**，放在 `--commit` 之前。方案和 dry-run 表一次交付，不拆两轮。
2. **强制走工具层**：必须弹选择卡片（`全部执行 / 只搬不改名 / 暂不执行`），拿到选择后本轮即停。
3. **`--commit` 默认关闭**作为代码级兜底——这一步不靠任何模型自觉，不敲参数就绝对不动文件。

想更硬一点：**用 Plan 模式跑这类任务**。模式层是唯一不依赖模型判断的阻断——具体怎么切、话术怎么写，见上文「在 WorkBuddy 里怎么用（建议切计划模式）」。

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

**Q：为什么一定要弹个选择框？我直接说「整理吧」不行吗？**

「整理吧」是**委托**，不是**确认**——它授权你去盘点、出方案，但不等于批准某一份具体清单。选择卡片存在的意义是让「批准哪一批」这件事发生在你眼前。如果你想省掉这一步，就明确说「不用确认，直接按你的方案执行」，此时闸门才会让开。

**Q：我回一句「可以」算确认吗？**

算，但只覆盖当前这一批。而且如果你没说明是否包含改名，「可以」只授权到「搬」为止——助手的正确做法是先问清覆盖范围，而不是默认全量。想一次说全：**「按方案全部执行，含改名」**。

**Q：整理时遇到带 API Key / 密码的笔记怎么办？**

只标记，不处理。v1.2.0 起明确规定：**不改内容、不脱敏、不搬进归档、不把内容输出到日志**，一律进待确认清单并单独提醒你轮换凭证。因为整理工具无法判断这些 key 是否还有效、属于谁，动它只会制造新的风险。

**Q：搬完留下一个空目录，要不要删？**
脚本不会删。空目录会列进待确认清单，由你决定。

**Q：能整理网络盘 / 移动硬盘吗？**
可以，但注意上面第 1 条：跨设备移动会走「复制 + 删源」路径。

---

## 许可

MIT，可自由使用、修改、再分发。
