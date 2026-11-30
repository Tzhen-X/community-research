# 社区调研（Community Research）

[English](README.en.md) | **简体中文**

> **拒绝 AI 盲猜：默认核实 + 反方证伪 + 上游排障 + 五模式深研。**

一个遵循 [Agent Skills](https://agentskills.io) 开放规范的 AI Coding Agent 社区调研与外部核实技能。适用于 Claude Code、Codex、Cursor、Antigravity、Gemini CLI 及所有支持 `SKILL.md` 的 Agent 宿主。

## 为什么需要这个 Skill

日常使用 Coding Agent 时，最常见也最昂贵的失误不是写不出代码，而是**凭过期的内置先验硬拍外部事实**：

- 用过时的模型参数、API 字段或依赖版本号直接写代码；
- 第三方组件一报错就反复在本地打补丁，从不核对上游 Release 或已关闭 Issue；
- 做选型只看厂商宣传页和 GitHub Star 数，不查踩坑记录与第三方反例；
- 拆成“排障技能”和“调研技能”后，中间落出一条窄缝，两头都不触发。

`community-research` 把**上游优先排障**与**五模式社区深研**合成一个统一入口，并把触发范式改为**举证责任倒置**：凡涉及本机当前文件之外的外部世界事实，默认先核实，只有命中 6 条客观豁免之一才跳过。

## 核心机制

1. **默认必搜 + 6 条客观豁免**
   - 不允许模型自评“这个我很熟”或凭“本机单次试跑没报错”跳过核实。
   - 仅 6 条客观边界可豁免：纯本机自有内容、纯文字表达加工、**本会话已读一手外部原文且条件未变**、已定路线的机械操作、用户明确要求离线、紧急止损。
2. **Step 0 通道自检**
   - 动手前几秒认清当前宿主有哪些可用通道（内置 WebSearch/WebFetch、`gh` CLI、浏览器/阅读器、本地记忆），缺哪条记哪条，绝不因缺通道伪造结论。
3. **两档深度控制（默认快、按需深）**
   - **轻探针（默认，30–60 秒）**：2–4 个并行多词查询（其中**至少 1 条反方证伪查询**）+ 1–2 份一手原文，够答即停，不拖慢日常开发。
   - **完整深研（按需升级）**：遇到产品选型、架构取舍、新建/改造 Skill、上游 PR 贡献、陌生能力启发、组件缺陷排障或轻探针结果矛盾时自动升级。
4. **强制反方证伪查询（Falsification）**
   - 轻探针与深研均自带至少 1 条专门搜踩坑、局限、版本撤回、社区反例或第三方复测的查询，不单靠官方宣传下定论。
5. **上游优先排障，但不“一报错就停工”**
   - 先保存现场、定位实际运行副本与版本、排除参数与瞬时故障；现役契约已明确的调用错误直接修并验证；仅怀疑组件/版本缺陷或准备改上游源码与配置时启动深研档上游核对（且该原则不豁免轻探针）。
   - 明确区分 `Closed ≠ 已修复`、`Merged ≠ 已发布`、`单测通过 ≠ 本机可用`。
6. **五模式深研 + 独有需求分堆**
   - 覆盖问题排查、需求实现、Skill 先行检索（Adopt / Adapt / Build）、上游贡献预检、能力启发发现五种场景。
   - 提出“独有需求双关筛选门”：只有同时满足“社区真分出差异”与“己方自补真的贵”，才配当筛选门；其余降级为横向对比或发现词，避免把所有开源候选一刀切否决。

## 与同类工具和 Deep Research 的定位区别

市面上与“外部调研/网络搜索”相关的开源项目很多，它们大多处在不同策略切面，适合**组合使用**而非互相替代：

| 类型 | 代表开源项目 | 核心切面与适用场景 | 与本项目的关系 |
| --- | --- | --- | --- |
| **文档/检索通道层** | `upstash/context7`、搜索 MCP、`gh` CLI | 提供最新官方文档或搜索接口（数据入口） | **上下游配合**：`community-research` 负责触发时机与核实规则，调用它们获取一手原文 |
| **社媒热点/舆情层** | `mvanhorn/last30days-skill`、`ScrapeCreators/social-media-research-skills` | 扫描近 30 天 Reddit/X/YouTube/HN 讨论热度、爆款帖与评论风向 | **互补**：看社媒趋势和选题用它们；写代码防盲猜 API/版本/排障用本项目 |
| **长篇 Deep Research 层** | `Weizhena/Deep-Research-skills`、`199-biotechnologies/claude-deep-research-skill`、`wshuyi/deep-research`、`bytedance/deer-flow` | 显式触发、多阶段/多子代理并行，产出带完整引文的长篇深度报告（通常数分钟至数十分钟） | **互补**：需要写专题长报告时用 Deep Research；日常编码每次外部核实只需 30–60 秒轻探针 + 反方证伪，用本项目不拖慢节奏 |
| **垂直学术/科研套件** | `Orchestra-Research/AI-Research-SKILLs`、`KalarisLabs/research-agent-skills` | 面向论文综述、实验设计与 AI/ML 训推的垂直科研技能库 | **领域不同**：前者服务学术与 ML 科研，本项目服务通用软件工程核实与上游排障 |
| **编码默认核实护栏（本项目）** | `Tzhen-X/community-research` | 默认触发（6 条客观豁免）+ 30–60 秒反方轻探针 + 上游优先排障与五模式工程深研合一 | 作为 Coding Agent 的**常驻核实底座**，零额外运行时依赖 |

更详细的分项对比、“什么时候不该用本项目”以及推荐组合方式，见 **[定位与生态对比（docs/comparison.md）](docs/comparison.md)**（[English version](docs/comparison.en.md)）。

## 安装方式

### 方式一：使用 `skills` CLI（推荐）

```bash
npx skills add Tzhen-X/community-research
```

如需指定单个宿主（例如 Claude Code、Codex、Cursor 等）：

```bash
npx skills add Tzhen-X/community-research -a claude-code
npx skills add Tzhen-X/community-research -a codex
npx skills add Tzhen-X/community-research -a cursor
```

### 方式二：手动复制到宿主技能目录

将本仓库的 [`skills/community-research/`](skills/community-research/) 目录整体复制到对应宿主的技能目录：

```bash
git clone https://github.com/Tzhen-X/community-research.git

# 通用 Agent Skills 目录（推荐）
mkdir -p ~/.agents/skills
cp -R community-research/skills/community-research ~/.agents/skills/

# 或复制到特定宿主目录（请先确保目标目录存在）
# Claude Code: ~/.claude/skills/
# Codex:       ~/.codex/skills/
# Cursor:      ~/.cursor/skills/
```

## 仓库结构

```text
.
├── LICENSE
├── README.md
├── README.en.md
├── CHANGELOG.md
├── docs/
│   ├── comparison.md                  # 定位与生态对比（简体中文，不进入技能上下文）
│   └── comparison.en.md               # Positioning & ecosystem comparison (English)
├── scripts/
│   ├── validate_skill.py              # 零依赖结构、链接与可移植性校验脚本
│   └── test_validate_skill.py         # 校验脚本单元测试
└── skills/
    └── community-research/            # 完整技能包（npx skills add 自动整包安装）
        ├── LICENSE                    # 随技能副本一同分发的 MIT 许可声明
        ├── SKILL.md                   # 主干规则（默认触发、6 条豁免、轻探针/深研）
        └── references/
            ├── upstream-first-debug.md       # 外部组件失败先定位与上游核对细则
            ├── five-modes.md                 # 五模式深研、完整实现比较与视频社区发现
            ├── proactive-triggers.md         # 深研触发判据、查询构造与停止边界
            ├── completeness-and-failure.md   # 所需材料完整性与读取失败处置
            ├── similar-product-review.md     # 相似产品作为工程参照
            └── platform-routes.md            # 多源与中文技术社区检索路线与访问边界
```

> **为什么把技能放在 `skills/community-research/` 而不是仓库根目录？**
> 遵循 `skills/<skill-name>/` 布局可确保通过 `npx skills add` 安装时将 `SKILL.md`、`LICENSE` 与 `references/` 完整复制，避免根目录单文件模式漏掉参考分册与许可声明。

## 本地覆盖层（可选接线）

`SKILL.md` 主干为零私有依赖的通用规范，开箱即用。如果你的 Agent 环境配有本地记忆、专用网页阅读器、受控浏览器或 `gh` CLI，可在个人/团队全局指令里按 `SKILL.md` 末尾的「宿主接线示例」表指定对应入口，无需修改技能主干。

## 校验

本仓库附带零外部依赖的校验脚本与单元测试，可在修改技能或提交 PR 前运行：

```bash
python3 scripts/validate_skill.py
python3 -m unittest scripts/test_validate_skill.py
```

脚本会核验：
- `SKILL.md` Frontmatter 是否为合法 YAML 且符合 Agent Skills 规范（`name` 匹配目录名、格式与长度、`description` 为非空字符串且 ≤ 1024 字符、`license` 与 `metadata` 类型合法）；
- `SKILL.md` 行数是否保持精炼（≤ 500 行），且技能目录随附与根目录一致的 `LICENSE`；
- 仓库内所有 Markdown 相对链接（内联与引用式、忽略代码块示例、含标题锚点）是否有效且技能内链接不越界；
- 仓库全部文本文件（含校验脚本自身）是否存在误提交的本机绝对路径或常见凭据前缀（所有报错输出统一脱敏，不回显凭据原文）。

## 致谢与参考

- [Agent Skills Open Specification](https://agentskills.io) 与 `agentskills/agentskills` 的技能描述优化指南。
- [GitHub Open Source Contribution Guides](https://docs.github.com/en/get-started/exploring-projects-on-github/contributing-to-open-source)。

## License

[MIT](LICENSE)
