# 🔍 AI 论文诚信观察（AI Paper Integrity Watch）

**追踪 AI/ML 顶会论文中的数值异常、伪造数据与 AI 生成内容 —— 案例、工具、检测方法。**

[English](../README.md) | 简体中文

> ⚠️ **定位与立场**：本仓库只索引**已公开报道**的异常，聚合**开源**检测工具。我们从不自行指控任何人造假或学术不端。定性结论属于会议组委会、调查机构、期刊与撤稿声明——我们引用它们，而不是发布它们。

---

## 为什么建这个仓库

2026 年 12 月，苏黎世联邦理工学院（ETH Zurich）SRI Lab 发布了对 **ICLR 2027 全部 42,705 篇投稿**的自动化审计，核心发现（[来源](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)）：

- 人工复核确认 **65 篇投稿存在显著数值异常**，其中 **12 篇已录用**；报告发布数日内至少 6 篇撤回。
- **35 篇论文把随机数生成器的输出画成了实验结果**——曲线可被 `np.random.seed(42)` 风格的脚本**逐点精确重建**。
- 随机数假图比例从 2021–2025 年的**每千篇 1–2 篇**跃升至 2026 年起的**每千篇 7–9 篇**——作者将这一时间相关性归因于 LLM 辅助写作（"AutoResearch"）的普及。
- 同期，Dan Elton 的 [rngdetect](https://github.com/The-Metascience-Observatory/metascience-observatory-rng-detector) 扫描了 Europe PMC 约 800 万篇开放获取论文，发现 **419 篇**强异常证据论文；[Blacklight 项目](https://blacklight.science)在 100 万+篇中标记约 500 篇——含 Nature 20 篇、Nature Communications 168 篇。

这不是一次性丑闻，而是**坏论文生产方式的结构性变化**——幸运的是，抓它们的方式也在同步进化：PDF 里的矢量曲线携带精确坐标，随机数流会留下可计算的指纹。检测正在从少数志愿者的手工调查，变成可规模化、可复现的技术流程。

**本仓库建立在一条纪律之上：一个发现只有当任何陌生人拿着同一份 PDF 能重复你的检查时，才算成立。**

### 用图表看 ICLR 2027 审计

以下全部数字转录自 SRI Lab 原文（2026-12-22 更新）。图表由 [`scripts/make_charts.py`](../scripts/make_charts.py) 从单一数据块生成，若派生数字与原文标题数字不一致则拒绝渲染。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/charts/funnel_dark.svg">
  <img src="assets/charts/funnel.svg" alt="审计漏斗：42,705 篇投稿 → 263 篇被标记 → 57 项人工复核 → 51 案例逐一列出" width="880">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/charts/trend_dark.svg">
  <img src="assets/charts/trend.svg" alt="每千篇 ICLR 投稿中确认的随机数假图数量：2025 年前约 1–2 篇，2026–2027 年约 7–9 篇" width="880">
</picture>

<sub>2021–2025 年原文只给出一个区间、未公布逐年数值，图中按单一区间绘制，不编造逐年值。</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/charts/per_check_dark.svg">
  <img src="assets/charts/per_check.svg" alt="各自动检查项命中的投稿数：文本重叠 4,862；图像哈希 1,869；基线差异 1,586；表格行匹配 1,491；曲线匹配 1,040；随机数曲线 529；表内算术 175" width="880">
</picture>

---

## 仓库内容

| 路径 | 说明 |
|---|---|
| [`integrity-checklist.md`](integrity-checklist.md) | **核心资产。** 十模块诚信核查 SOP（M1–M10），统一证据分级（E1 硬异常 / E2 强信号 / E3 风险点）、复现失败分级（R1–R5）、良性解释门、标准作者问询句式。可用作人工 SOP、LLM 审稿 Prompt、社区爆料模板。 |
| [`../cases/cases.md`](../cases/cases.md) | 案例总表：ICLR 2027 全部 51 个逐一列出案例（OpenReview ID、状态、生成器/种子、点数、错误种子比、来源）+ 其他会议审计 + 期刊批量扫描。 |
| [`../cases/2026-12-iclr2027.md`](../cases/2026-12-iclr2027.md) | 深挖：ICLR 2027 审计事件——经核实的数字、检测方法（二阶差分去趋势 + 随机数流匹配）、以及事件的长远意义。 |
| [`../cases/verifications/`](../cases/verifications/) | **第一方验证记录**：我们亲手对某篇 PDF 跑过的检测，含文件哈希、命令、输出、未达成的目标与未排除的良性解释。 |
| [`tools.md`](tools.md) | 20+ 开源检测工具的注释式目录，分六类：随机数指纹检测、一站式体检、统计法医（GRIM/statcheck）、AI 文本检测、幻觉引用核查、图像取证。 |
| [`../scripts/rng_scan.py`](../scripts/rng_scan.py) | 单篇 PDF 矢量曲线随机数指纹扫描（PyMuPDF + NumPy）：提取路径顶点、二阶差分去趋势、与种子化 NumPy 流做滑动 Pearson 匹配、错误种子对照、连续块结构检测。 |
| [`../scripts/monitor_discussions.py`](../scripts/monitor_discussions.py) | 只读监控脚本：从 PubPeer、r/MachineLearning、Hacker News、GitHub 等来源拉取新的讨论信号，生成日期摘要到 `log/`。 |
| [`../scripts/make_charts.py`](../scripts/make_charts.py) | 从单一引用数据块生成本页全部图表（明/暗两套 SVG）；`--check` 断言派生数字与标题数字一致。 |
| [`monitoring.md`](monitoring.md) | 每日监控的工作方式、运行方法与摘要结构。 |

---

## 证据分级体系（我们的分类标准）

本仓库所有内容都分级。无一例外。

| 等级 | 含义 | 例子 |
|---|---|---|
| **E1 — 硬异常** | 数学上不可能，或可复现的生成指纹 | average 列与自己行对不上；图内曲线坐标可从固定 NumPy 种子精确重建；baseline 数值被无说明压低（与原论文不符） |
| **E2 — 强信号** | 多个独立信号共振，或无法归因于环境的复现失败 | 正文与附录同一实验数值矛盾；官方代码能跑通但结果系统性低于报告值 |
| **E3 — 风险点** | 信息缺失、有常见良性解释的单点异常 | 未报告随机种子；loss 曲线可疑地平滑 |

**我们发布什么**：带复现步骤、且已排除良性解释的 E1/E2 发现。
**我们不做什么**：叫任何人"造假者"、揣测动机、收录无出处的指控。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/charts/ladder_dark.svg">
  <img src="assets/charts/ladder.svg" alt="证据分级 E1–E3 与复现分级 R1–R5" width="880">
</picture>

---

## 案例追踪

实时总表：[`cases/cases.md`](../cases/cases.md) —— 51 个逐一列出的 ICLR 2027 案例（含 OpenReview ID、种子/点数、状态、来源）+ 其他会议审计。快照（2026-12-24）：

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/charts/types_status_dark.svg">
  <img src="assets/charts/types_status.svg" alt="环形图：35 随机数、9 重复投稿、4 操纵分数、3 复制曲线；状态条：12 录用、15 拒稿、15 撤回、9 桌拒" width="880">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/charts/seeds_dark.svg">
  <img src="assets/charts/seeds.svg" alt="35 个随机数案例中的种子与生成器分布：seed 42 最多，其后是 7、1、0、2027……" width="880">
</picture>

<sub>种子按"流"计数而非按论文；42 和 7 作为示例代码默认值流行，本身不构成任何证据。</sub>

### 头部案例

| 论文 / ID | 会议 | 状态 | 发现 | 来源 |
|---|---|---|---|---|
| Agent-Reflex (#16789) | ICLR 2027 | 已录用 → 一作 2026-12-21 公开致歉、上传更正包、撤回图 4(b) 对比声明；arXiv 已撤回（12-21）；组委会决定待定 | 图 4(b)：24 条曲线 / 2,424 个点可由 `default_rng(7)` 重建；"均值线"系硬编码。更正包显示 ORPO 训练奖励在四个已发布方法中**最低**（69% vs 71%）。[我们的验证](../cases/verifications/agent-reflex-16789.md) | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) · [作者声明](https://github.com/RUC-NLPIR/Agent-Reflex/issues/9) |
| BRIDGE (#37930) | ICLR 2027 | 已录用 → 已撤回 | 240 个绘制点与固定种子随机数块吻合至 ~3e-5；作者："AI 生成的占位数据未替换" | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) |
| GEAR (#24067) | ICLR 2027 | 已录用 → 已撤回；一作公布真实结果 | 训练曲线 = TD-MPC2（ICLR 2024）曲线 × 0.931；baseline 复制重缩放（TD-MPC × 0.915、DreamerV3 × 0.90）；演示视频系 TD-MPC2 官网视频缩放；未引用 TD-MPC2 | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) |
| HiKGR (#31498) | ICLR 2027 | 已录用 → 已报道 | 108 个 baseline 单元格中 25 处与原发表值不同，其中 12 处把平手/落后翻转为 HiKGR 领先；另三个 baseline 的 107/108 格与原发表值完全一致 | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) |
| Task-State Agents (#15879) | ICLR 2027 | 已录用 → 已撤回 | 图 2 四条曲线由 `randn` 种子 1–4 逐点复现（164/164 点吻合至 6e-6）；作者："AI 静默将实验结果替换成了随机数据" | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) |
| ~500 篇 | Nature、Nat. Commun.、PLOS ONE 等 | 已标记，核查中 | 表格/矢量图数据与随机数流吻合（NumPy seed 42 等） | [Blacklight](https://blacklight.science)、[rngdetect](https://github.com/The-Metascience-Observatory/metascience-observatory-rng-detector) |

状态词汇表：`Reported`（已公开标记）→ `Responded`（作者已回应）→ `Withdrawn` / `Fixed` / `Investigating` / `Adjudicated`（组委会/机构裁决——只引用，不自判）。

---

## 快速开始

**想立刻检查一篇论文**（无需配置，约 30 分钟）：

```bash
# 1. 对 PDF 的矢量曲线做随机数指纹扫描（PyMuPDF + NumPy）
pip install pymupdf numpy
python scripts/rng_scan.py paper.pdf --pages 9 --min-pts 50
#   -> 每条曲线的最优（生成器, 种子, 偏移, |r|）+ 错误种子对照；
#      多条曲线为同一种子流的连续块时额外输出"结构佐证"。
#   已在 Agent-Reflex PDF（18/18 细线 -> default_rng(7)）和
#   合成种子化 PDF（含非种子阴性对照页）上验证：
#   cases/verifications/agent-reflex-16789.md
#   表格 / 位图 / 附件请用成熟的 rngdetect：
#   https://github.com/The-Metascience-Observatory/metascience-observatory-rng-detector

# 2. 一站式百分制审计：统计复算、查引、AI 腔、隐藏文字注入
npx skills add MoyLab/scislop-scan            # 或: git clone https://github.com/MoyLab/scislop-scan
python3 scripts/scan.py paper.pdf

# 3. 跨 5 个学术数据库核查参考文献
pip install academic-refchecker
refchecker paper.pdf
```

**想参与监控**：

```bash
pip install -r scripts/requirements.txt
python scripts/monitor_discussions.py --date today    # 输出 log/YYYY-MM-DD.md
```

**发现了问题**：用[爆料模板](../.github/ISSUE_TEMPLATE/report-anomaly.md)开 Issue。必须附复现步骤和已排除的良性解释。新发现建议先以 PubPeer 匿名评论形式首发——我们只索引公开内容，不发起指控。

---

## 社区与更新

- **每日监控**：自动任务每天扫描讨论来源并生成摘要到 `log/`（见 [`monitoring.md`](monitoring.md)）。维护者审阅后将够格的 E1/E2 条目晋升进 `cases/`。
- **欢迎贡献**：见 [CONTRIBUTING.md](../CONTRIBUTING.md)——注意措辞红线强制执行；新增检查项的 PR 必须自带"常见良性解释"栏。
- **法律与伦理**：先读 [DISCLAIMER.md](../DISCLAIMER.md)。一句话总结：我们追踪公开记录；不对人下判断；每张表的每一行都适用"疑罪从无"。

---

## 致谢与来源

- [ETH Zurich SRI Lab — Numerical Irregularities in ICLR 2027 Submissions](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)（Mündler, Dekoninck, Vechev）
- [rngdetect / Metascience Observatory](https://github.com/The-Metascience-Observatory/metascience-observatory-rng-detector)（Dan Elton）· [Blacklight](https://blacklight.science)（Derik Kauffman）
- [PubPeer](https://pubpeer.com) · [Retraction Watch Database](https://retractionwatch.com) · [Problematic Paper Screener](https://www.irit.fr/~Guillaume.Cabanac/problematic-paper-screener)（Cabanac, Labbé, Magazinov）
- 方法论谱系：Bik（图像取证）、Brown & Heathers（GRIM）、Nuijten et al.（statcheck）、Data Colada（统计 + 元数据取证）
- 全部工具作者见 [`tools.md`](tools.md)

## 许可

内容：[CC BY 4.0](../LICENSE)。代码：[MIT](../scripts/LICENSE-CODE)。

---

*如果这个仓库对你的审稿或研究有帮助，欢迎点个 ⭐ 让更多人看到。如果它帮你赶在投稿前修好了自己的论文——那更好，这正是它存在的意义。*
