# 定位与生态对比：与其他开源调研 Skill、Deep Research 及文档工具的区别

[English](comparison.en.md) | **简体中文**

> **整理基准**：本文基于 **2026-11** 各项目公开 GitHub 仓库的 `README` 与仓库元信息整理，聚焦**设计切面与适用边界**，不做主观优劣打分。开源生态演进很快，如文中对任一项目的描述已过时或存在偏差，欢迎对应项目维护者或用户直接提 Issue / PR 修正。

刚接触 Agent Skills 生态的开发者，看到仓库里同时存在“社区调研”“社媒调研”“Deep Research”“最新文档 MCP”等一堆名字相近的项目，往往需要花不少时间自己理清分工。本文直接把常见开源项目的定位摊开，帮你快速判断：**该装哪一个、什么时候不该用本项目，以及它们怎样组合使用。**

---

## 一、先看分层：它们本来就不在同一层

在 AI Coding Agent 生态里，和“查外部资料”相关的开源项目大致分成五种切面：

| 分层 / 切面 | 核心要解决的问题 | 典型触发方式 | 典型耗时与形态 | 代表项目 |
| --- | --- | --- | --- | --- |
| **1. 官方文档与检索通道层** | 给 Agent 提供最新、干净的外部数据入口（API 文档、网页抓取、搜索引擎） | 工具调用 / MCP / CLI | 秒级；返回原始文档片段或搜索结果 | [`upstash/context7`](https://github.com/upstash/context7)、Tavily / Exa / Firecrawl / `gh` CLI |
| **2. 社媒热点与社区舆情层** | 追踪最近一段时间真实用户在 Reddit / X / YouTube / HN 等平台讨论什么、什么内容在爆发 | 用户显式点名调用 | 分钟级；产出带互动权重的舆情摘要、爆款/评论挖掘 | [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill)、[`ScrapeCreators/social-media-research-skills`](https://github.com/ScrapeCreators/social-media-research-skills) |
| **3. 长篇 Deep Research 报告层** | 针对宽泛或高难度议题，拆解大纲、并行派发子代理、交付结构化长篇研究报告 | 用户显式启动研究流程 | 2–45 分钟；多阶段流程 + 长篇带引文报告 | [`Weizhena/Deep-Research-skills`](https://github.com/Weizhena/Deep-Research-skills)、[`199-biotechnologies/claude-deep-research-skill`](https://github.com/199-biotechnologies/claude-deep-research-skill)、[`wshuyi/deep-research`](https://github.com/wshuyi/deep-research)、[`bytedance/deer-flow`](https://github.com/bytedance/deer-flow) |
| **4. 垂直学术与科研套件层** | 面向论文文献综述、实验设计、引用核验、AI/ML 训推等专项科研工作流 | 按细分研究子任务按需加载 | 视任务而定；由数十至数百个领域专项 Skill 组成 | [`Orchestra-Research/AI-Research-SKILLs`](https://github.com/Orchestra-Research/AI-Research-SKILLs)、[`KalarisLabs/research-agent-skills`](https://github.com/KalarisLabs/research-agent-skills) |
| **5. 编码默认核实与排障护栏层（本项目）** | 防止 Coding Agent 在日常写代码、选型和修 Bug 时凭过期记忆盲猜外部事实 | **默认触发**（举证责任倒置，仅 6 条客观豁免） | **默认 30–60 秒轻探针**（必带反方证伪），复杂场景按需升级五模式深研或上游核对 | [`Tzhen-X/community-research`](../README.md) |

---

## 二、与社区近名及配套开源项目的具体对照

这一类项目和 `community-research` 最容易因名称相近被拿来对比，实际上各有所长：

### 1. [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill)（MIT）

- **它的长板**：定位为“由点赞、投票和真实社区讨论驱动的 AI 搜索引擎”。针对任意话题自动检索过去 30 天内 Reddit、X、YouTube、Hacker News、Polymarket、GitHub 与 Web 的真实讨论，再汇总成有依据的社区脉搏报告，支持 `npx skills add` 和 Claude Code 插件市场安装。
- **差异点**：
  - `last30days-skill` 核心回答**“最近 30 天社区里大家在聊什么、真实口碑和热度风向是什么”**，偏向时效性趋势扫描与多平台舆论聚合，由用户主动发起；
  - `community-research` 核心回答**“我现在要写这段代码 / 修这个报错 / 做这个工程选型，我脑子里的外部事实有没有过期、上游修没修、有没有踩坑反例”**，作为常驻行为护栏在日常开发里默认触发，并且不依赖特定第三方采集脚本（纯规范 + 复用宿主现有通道）。
- **怎么选**：想摸清某个新技术、产品或话题近一个月的全网社区热度与讨论原声，直接装 `last30days-skill`；想管住 Coding Agent 不在日常开发里盲猜版本、API 或乱改第三方代码，用 `community-research`。

### 2. [`ScrapeCreators/social-media-research-skills`](https://github.com/ScrapeCreators/social-media-research-skills)（MIT，依赖 ScrapeCreators API Key）

- **它的长板**：面向内容创作、增长与竞品运营的社媒研究技能包，内置 10 个专项 Skill（如爆款内容发现 `outlier-post-finder`、评论痛点挖掘 `comment-mining`、视频字幕情报 `transcript-intelligence`、广告库拆解 `ad-library-teardown`、社媒竞品分析等），覆盖 TikTok、Instagram、YouTube、Reddit、X、LinkedIn。
- **差异点**：它解决的是**社媒运营与市场需求研究**问题，依赖 ScrapeCreators 数据接口；`community-research` 面向**软件工程与研发决策**，零外部商业 API 绑定，直接利用宿主已有的搜索、`gh` CLI 或浏览器通道。

### 3. [`upstash/context7`](https://github.com/upstash/context7)（MIT）

- **它的长板**：通过 MCP 或 `ctx7` CLI + Skill，直接把指定版本开源库的最新官方文档与代码示例拉进 Agent 上下文，大幅减少库 API 幻觉。
- **差异点**：`context7` 解决的是**“拿到最新官方文档”**（数据通道层）；`community-research` 解决的是**“什么情况下必须先查、查完官方宣传后必须补一条反方证伪查询（查回归、撤回、踩坑）、以及排查报错时如何核对上游 Issue/Release”**（行为与方法论层）。两者属于上下游配合，同时装在一起效果更好。

---

## 三、与 Deep Research 及其他研究类 Skill 的策略切面对照

同样聚焦于网络搜索与外部调研，Deep Research 类项目和 `community-research` 的出发点明显不同：

| 对比维度 | Deep Research 类 Skill / Harness | `community-research`（本项目） |
| --- | --- | --- |
| **典型代表** | [`Weizhena/Deep-Research-skills`](https://github.com/Weizhena/Deep-Research-skills)（两阶段大纲 + 并行子代理）、[`199-biotechnologies/claude-deep-research-skill`](https://github.com/199-biotechnologies/claude-deep-research-skill)（3–8+ 阶段分级报告，2–45 分钟）、[`wshuyi/deep-research`](https://github.com/wshuyi/deep-research)（8 步法 + L1–L4 信源分级 + 独立验证代理）、[`bytedance/deer-flow`](https://github.com/bytedance/deer-flow)（长周期 SuperAgent 运行时） | [`Tzhen-X/community-research`](../README.md)（纯 Markdown 开放规范技能包，无额外运行时或 Python 依赖） |
| **触发策略** | **按需显式启动**：用户明确要求对某个议题做深度研究时才运行 | **默认触发（举证责任倒置）**：凡涉及工作区外事实默认先核实，只认 6 条客观豁免，堵住“模型自认为很熟”的盲区 |
| **时间与成本预算** | 面向**高投入产出比的长研究**，常见耗时数分钟至数十分钟，适合独立研究任务 | **两档控制**：默认 30–60 秒轻探针，够答即停不拖慢编码；只有选型、架构、造 Skill、提 PR 或矛盾时才升深研档 |
| **核心产出形态** | 可交付的长篇结构化研究报告、带完整引文与目录的专题文档 | **可立即改变下一步编码/决策的最小充分证据**（版本号、上游修复 commit、反方踩坑点、Adopt/Adapt/Build 裁决） |
| **排障衔接能力** | 大多聚焦“主题研究”，很少覆盖本地报错定位与上游 Issue 追踪 | 将**上游优先排障**与**五模式深研**合并为单一入口，明确 `Closed ≠ 已修复`、`Merged ≠ 已发布`、`单测通过 ≠ 本机可用`，且避免“一报错就停工” |
| **反方验证机制** | 部分项目带信源可信度打分或独立验证代理（如 `wshuyi/deep-research`、`199-biotechnologies`），偏报告成稿后质检 | **前置强制反方证伪**：哪怕是 30 秒轻探针查一个版本号，也强制自带至少 1 条搜踩坑/撤回/回归/第三方反例的查询 |
| **垂直领域套件对比** | 学术/科研类如 [`Orchestra-Research/AI-Research-SKILLs`](https://github.com/Orchestra-Research/AI-Research-SKILLs) 与 [`KalarisLabs/research-agent-skills`](https://github.com/KalarisLabs/research-agent-skills) 深耕论文、实验与 ML 工程流程 | 专注通用软件工程场景（模型/工具/接口核实、依赖排障、选型与 Skill 建设），不替代专业科研/论文流水线 |

---

## 四、什么时候不该用 `community-research`

坦诚列出本项目的边界，能帮你省下试错时间：

1. **你需要产出一份万字级的行业/学术专题研究报告**：请直接用 `Weizhena/Deep-Research-skills`、`199-biotechnologies/claude-deep-research-skill`、`wshuyi/deep-research`、`bytedance/deer-flow`，或直接使用模型厂商原生的 Deep Research 产品。
2. **你想专门挖掘近 30 天的社媒热度、爆款帖、评论区需求或广告素材**：请用 `mvanhorn/last30days-skill` 或 `ScrapeCreators/social-media-research-skills`。
3. **你只需要给 Agent 补齐最新官方文档的数据源**：`community-research` 本身不自带爬虫或文档索引，请先配好 `upstash/context7`、搜索 MCP 或宿主自带的 WebSearch / `gh` CLI。
4. **你的场景是论文综述、生物/科学实验设计或专项 ML 训推流程**：垂直科研套件（如 `KalarisLabs/research-agent-skills`、`Orchestra-Research/AI-Research-SKILLs`）会更对口。

---

## 五、推荐的组合用法

因为这些工具处在不同的策略切面，它们完全可以并存而不打架：

- **日常开发常驻底座**：安装 `community-research`（守住“不盲猜外部事实 + 报错先定位核上游 + 30–60 秒带反方轻探针”）+ `upstash/context7`（提供最新官方库文档通道）+ `gh` CLI（直查上游 Release 与 Issues）。
- **遇到重型专题调研时按需调用**：显式触发一个 Deep Research Skill（例如 `Weizhena/Deep-Research-skills` 或 `wshuyi/deep-research`）产出完整报告。
- **需要看全网社媒风向或做内容选题时按需调用**：显式触发 `mvanhorn/last30days-skill` 扫描近 30 天真实社区声量。

一句话概括：**通道工具负责“查得到”，Deep Research 负责“写得深”，社媒技能负责“看风向”，`community-research` 负责让你的 Coding Agent 在日常干活时“别瞎猜、先核实、查反例、修得准”。**

---

## 修正与补充

如果你是上述任一项目的作者或重度用户，发现文中的功能范围、许可协议、依赖要求或定位描述与项目现状不符，非常欢迎提交 [Issue](https://github.com/Tzhen-X/community-research/issues) 或 Pull Request 直接指正。
