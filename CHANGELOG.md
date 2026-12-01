# Changelog

本项目遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-12-01

首个公开版本。

### 新增

- `SKILL.md`：五条铁律 + 五步流程（只读盘点 → 出方案 → plan.json 预演 → 执行核对 → 写文档），含待确认清单判定标准、命名规则、常见坑。
- `scripts/inventory.py`：只读盘点。输出类型分布、目录树、体积 Top10、按「大小 + MD5」两步判定的疑似重复、可疑命名命中、图片尺寸与 PDF 页数。超出指定体积的大文件自动跳过哈希。
- `scripts/apply_moves.py`：按 `plan.json` 搬运。默认 dry-run；`--commit` 才执行，执行后自动核对文件数与总字节，写 `run-<时间>.json` 运行日志并打印回滚命令；提供 `--rollback` 反向还原。
- `references/agents-template.md`：AGENTS.md 规则模板（中文、作用域、只读首轮、禁删、待确认、日志）。
- `references/doc-templates.md`：README / 整理日志 / 待确认清单三份文档模板。
- `README.md`：面向使用者的说明。
- `LICENSE`：MIT。

### 安全设计

- 代码中无删除调用（`rm` / `unlink` / 清空目录），回滚只搬回不删目录。
- 目标已存在即中止，不覆盖同名文件。
- 任何落在 `root` 之外的路径直接拒绝执行。
- 不加 `--commit` 时不产生任何文件系统变更。

### 已知限制

- 跨分区移动退化为「复制 + 删除源文件」，中断可能留下不完整文件。
- 隐藏目录（`.` 开头）与 `.git` / `node_modules` / `__pycache__` 默认不参与盘点。
- 判断文件用途时会读取 PDF 首页文本与图片首屏（纯本地，不联网）。
