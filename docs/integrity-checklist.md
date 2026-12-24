# AI 顶会论文诚信检查清单 (Integrity Checklist) v1.0

> 定位：针对 ML/AI 顶会论文（ICLR / NeurIPS / ICML / CVPR / ACL / EMNLP 等）的科研诚信核查标准作业程序（SOP）。
> 原则：**只记录可复现的观察，不做超出证据的指控。** 每一条发现都是「疑点」或「异常」，不是「造假结论」。

---

## 0. 使用说明

### 0.1 三种用法

| 用法 | 方式 |
|---|---|
| **人工核查 SOP** | 按模块 M1→M10 顺序逐项执行，先跑自动化工具（附录 A），再人工复核 |
| **AI 审稿 Prompt** | 将附录 C 的 prompt + 本清单模块内容投喂给 LLM，配合 PDF/代码使用 |
| **社区爆料 Issue 模板** | 使用附录 B 模板，强制填写证据级与良性解释排除栏 |

### 0.2 证据分级体系（全清单统一使用）

| 等级 | 名称 | 定义 | 典型例子 |
|---|---|---|---|
| **E1** | 硬异常 (Hard Anomaly) | 数学上不可能、或可被精确复现的生成痕迹 | 表格 average 列计算错误；曲线坐标可被 `np.random.seed(42)` 逐点重建（误差 < 1e-3）；baseline 数值与原论文不一致 |
| **E2** | 强信号 (Strong Signal) | 多处独立疑点共振，或复现失败且无法归因于环境 | 附录与正文数值矛盾 + 该数字支撑核心 claim；官方代码跑通但结果系统性低于报告值 |
| **E3** | 风险点 (Risk Signal) | 信息缺失、单点异常、有常见良性解释的信号 | 未报告随机种子；单张图略过度平滑；单处 typo 级数值偏差 |

**升级规则：**
- 单一 E3 不构成任何结论，仅记录。
- ≥2 个独立 E3 指向同一 claim，或 1 个 E2 → 该 claim 标记「需要作者解释 (Author Response Required)」。
- ≥1 个 E1 且复现验证通过 → 该 claim 标记「重大数值异常 (Significant Numerical Irregularity)」。
- **任何情况下都不使用「造假 / fraud / fabrication / misconduct」等定性词汇。** 定性只能由会议组委会、机构调查或撤稿声明做出，我们只引用其裁决。

### 0.3 措辞红线（写入 CONTRIBUTING，违反即删改）

1. 只陈述**可被第三方用相同材料复现的观察**（ETH 标准：a finding is real only if a stranger with the PDF can repeat your exact check）。
2. 每条发现必须附带：定位（Fig/Table/Sec/页码）→ 复现步骤 → 结果 → **已排除的良性解释**。
3. 引用他人的指控必须带原始出处链接；无出处的一律不收录。
4. 作者回应或撤稿后，状态必须在 48 小时内更新（`Responded` / `Withdrawn` / `Fixed`）。
5. 自己的新发现优先走 PubPeer 匿名评论渠道首发，仓库只做已公开内容的索引。

### 0.4 标准工作流

```
① 自动初筛（半天）: rngdetect + scislop-scan + RefChecker + paper-inspector
      ↓ 输出候选疑点清单
② 人工复核（每条疑点）: 按模块 M2-M9 逐项确认，排除良性解释
      ↓ 输出带证据级的疑点表
③ 复现验证（E1/E2 必做）: 跑官方代码 / 重算统计量 / 重建曲线
      ↓
④ 汇总报告: 按 M10 模板输出，标注总体风险等级
      ↓
⑤ 发布: Issue/README 表格，仅收录 E1/E2 + 已排除良性解释的条目
```

---

## M1 整体风险评估（入口模块）

**目的**：5 分钟内建立初步风险画像，决定后续核查深度。

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M1-1 | 撤稿/关注状态 | 查 Retraction Watch DB、PubPeer、OpenReview 评论 | 已有公开质疑记录 | —（直接引用，不新增） | — |
| M1-2 | AI 使用披露 | 读 compliance statement（ICLR 2027 起 AI policy 要求披露） | 使用了 LLM 参与实验/图表但核心 claim 无原始日志支撑 | E3 | 披露规范且只用于润色 |
| M1-3 | 图件密度 vs 实验描述 | 正文声称的实验数量 vs 实际图/表数量 | 摘要提到 N 处实验结果但正文仅 1 图 0 位图 | E2 | 部分会议页数限制，结果移入附录（需核实附录） |
| M1-4 | 核心证据集中度 | 核心 claim 是否只由单一图/表支撑且该图表不可溯源 | 唯一证据为矢量曲线图且无日志 | E2 | — |
| M1-5 | 时间线合理性 | 投稿-声称训练量（GPU 时×卡数）与投稿截止日期对比 | 声称 208 卡时实验但仓库创建晚于投稿、或算力来源不可信 | E3 | 使用了云算力/合作方资源（需说明） |

---

## M2 图像完整性检查

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M2-1 | 跨图/跨页重复面板 | 感知哈希 (pHash) 全图对比 + SIFT 关键点匹配（含翻转/旋转） | 不同实验条件的面板哈希距离 < 阈值且非同一实验的合理复用 | E1（若旋转/翻转后匹配） | 同一实验的放大插图与母图；方法示意重复引用 |
| M2-2 | 图内局部复制 | Copy-move 检测（DCT 块匹配 / SIFT+RANSAC，工具见附录 A） | 恒定偏移的克隆区域且远离图像边缘 | E1 | 显微图天然自相似（需人工确认区域语义不同） |
| M2-3 | 压缩/来源不一致 | ELA 误差分析 + 逐块噪声一致性 | 同一子图内存在噪声底显著不同的连续区域 | E2 | JPEG 重压缩伪影；局部分辨率增强处理（需说明） |
| M2-4 | 分辨率与字体突变 | 放大检查坐标轴、图例、标注字体 | 同一 Figure 内两套字体/两套渲染风格拼接 | E2 | 从不同工具导出后拼版（作者需说明各面板来源） |
| M2-5 | 定性结果与定量排序一致性 | 对照主表排名看 qualitative 对比图 | 表格中方法 A 显著优于 B，但可视化中 A 的结果更差或无差异 | E2 | 可视化任务与表格任务不同（需说明对应关系） |
| M2-6 | Failure case 选择性省略 | 检查是否仅展示成功样例 | 声称鲁棒性提升但零失败案例展示 | E3 | 页数限制（但至少附录应有） |
| M2-7 | 隐藏注入内容 | 白字/极小微字/零宽字符扫描（scislop-scan 安全门禁） | 存在针对 AI 审稿人的隐藏提示词 | E1 | —（几乎无良性解释，OCR 豁免情形除外） |
| M2-8 | 生成图像痕迹 | AI 生成检测器 + 手工检查手部/纹理/文字细节 | photorealistic 图存在生成模型特征且论文未声明使用生成数据 | E3 | 数据增强合法使用合成数据（需披露） |

---

## M3 表格与数值检查

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M3-1 | Average / Rank 列重算 | 手工或脚本重算所有均值、排名列 | 与标称值差 > 最后一位 ±1 | E1 | —（纯算术，无解释空间） |
| M3-2 | Improvement % 重算 | 重算 (new-base)/base | 与标称不符 | E1 | — |
| M3-3 | Bold/Underline 标记核对 | 逐列找最优/次优 | 标错、或只给自己的方法加粗而某 baseline 更优 | E2 | 多指标并列最优时规则不同（需说明） |
| M3-4 | baseline 数值溯源 | 与各 baseline 原论文报告值逐一比对 | 无说明地系统性低于原论文值（如全体 -0.1），且基线设置未变 | E1（HiKGR 案例：108 处中 13 处被压低） | 使用了不同 split/预处理（必须在脚注说明并给出差异原因） |
| M3-5 | 跨表数值串复制 | 对比同一方法在不同数据集/表格的数值行 | 完全相同的长数值串出现在逻辑上应不同的实验中 | E2 | 真实复制了相同配置结果（需日志佐证） |
| M3-6 | 提升模式异常 | 观察各数据集上的提升幅度分布 | 每个数据集提升都异常接近（如全部 +1.2~1.5%），无自然波动 | E3 | 方法确实稳定（需多 seed std 支撑，转 M7-3） |
| M3-7 | 末位数字分布 | 统计表格所有数值末位数字频率 | 末位分布显著偏离均匀（如 70% 以 0/5 结尾），或全部同位数 | E3 | 有效位数少、指标本身量程小（小表格慎用此检验） |
| M3-8 | GRIM 类粒度校验 | 对整数量表均值检查 mean×N 是否在舍入容差内为整数 | 数学上不可能的均值 | E1 | N 报错（笔误）——但若多处 GRIM 失败则共振升级 |
| M3-9 | statcheck p 值重算 | 从 t/F/r/χ² + df 重算 p（工具见附录 A） | 重算 p 与报告 p 不符（gross = 显著性翻转） | E1（gross inconsistency） | 单侧检验、修正后 p 值、APA 格式解析错误（人工确认） |
| M3-10 | 主文 vs 附录一致性 | 脚本比对两处同一实验的数值 | 同一实验两处数字不同且无解释 | E1 | 版本迭代残留（属严重疏漏，仍需作者澄清） |
| M3-11 | 数值 vs 正文声明一致性 | 提取正文中所有「提升 X%」「达到 Y」类声明 | 与表格数字对不上 | E2 | 指代了另一张表（需澄清） |

---

## M4 曲线与绘图一致性检查（AI 顶会重点模块）

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M4-1 | **随机数指纹匹配** | ① 用 pdfplumber/PyMuPDF 提取矢量图路径坐标；② 二阶差分去除趋势项；③ 残差与常见 RNG 流匹配（`np.random.seed` / `default_rng`，种子扫描 0/1/7/42/123/2026/3407，含缩放+仿射拟合） | 残差与固定种子序列逐点吻合（误差 < 1e-3，且换种子误差放大 >100x） | **E1**（ETH 核心方法） | 绘图软件为重叠点加的随机抖动（jitter）——但仅能解释个别点，不能解释整条曲线 |
| M4-2 | 均值线真实性 | 从矢量坐标检查粗线是否等于各细线的逐点均值 | 「均值线」是独立硬编码曲线，不等于细线均值（Agent-Reflex 案例） | E1 | —（算术事实） |
| M4-3 | Error band 真实性 | 检查阴影带宽度随训练进程的变化 | 宽度恒定/对称完美，不随 loss 量级变化；或带宽与 std 声明不符 | E2 | 绘图库默认样式（但真实多次运行的 band 极少恒定） |
| M4-4 | 曲线间复制缩放检测 | 曲线 A 与 B 做线性回归 A ≈ a·B + b | a/b 拟合精度异常高（R² > 0.999）且两曲线声称来自不同实验（GEAR 案例：×0.931 复制 TD-MPC2） | E1 | 同一实验的不同可视化视角（需作者说明对应关系） |
| M4-5 | 训练动态合理性 | 检查 loss 曲线是否含真实训练的 spikes、plateau、warmup 段 | 曲线全程完美指数下降、零毛刺，与声称的大规模训练不符 | E3 | 平滑绘图选项开启（需提供原始日志） |
| M4-6 | 收敛速度 vs 规模 | 对照模型规模/数据量/训练步数评估收敛位置 | 声称 100 步小规模训练却达到超出常理的收敛水平且无预训练说明 | E3 | 使用了大模型初始化（方法部分应写明） |
| M4-7 | 曲线趋势 vs 表格终值 | 检查曲线终点与表格最终数值是否一致 | 曲线收敛值与主表数字矛盾 | E2 | 曲线为验证集、表格为测试集（需标注） |
| M4-8 | 坐标轴规范 | 检查轴标签、单位、log scale 标注 | 刻度数值与声称的实验设置不一致（如 x 轴最大值 < 声称训练步数） | E2 | 后期截断绘图（需说明完整日志范围） |

---

## M5 实验设计与 Baseline 公平性

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M5-1 | Baseline 新旧与强度 | 列出所有 baseline 的发表年份与 SOTA 状态 | 全部 baseline 早于 2 年前，刻意回避当年 SOTA | E3 | 方法定位不同赛道（需说明为何不可比） |
| M5-2 | 训练预算对齐 | 检查各方法 FLOPs/参数量/训练时长/搜索预算是否对齐 | proposed method 预算远超 baseline 且未归一化对比 | E2 | 附了同预算对照实验（应有） |
| M5-3 | Baseline 实现来源 | 检查是复现还是引用原论文数值，是否官方实现 | 自行复现全部 baseline 且普遍低于原报告值，无调优说明 | E2 | 提供了复现细节与超参（附录应有） |
| M5-4 | **数据污染检查（LLM 时代核心）** | 检查 benchmark test set 是否可能进入训练语料：训练数据来源说明、时间截断、n-gram 重叠检测、canary 检查 | 训练语料时间覆盖 test set 发布后且无去重声明；或 test 样本在训练集 n-gram 命中 | E2（系统性命中升 E1） | 已声明使用去污染流程并给出检测数据 |
| M5-5 | Prompt/label 泄漏 | 检查 few-shot 示例、检索库是否包含 test 集内容 | 检索增强系统的库中含 test 样本 | E1 | — |
| M5-6 | 隐藏测试集合规 | 检查 leaderboard 提交是否可能过拟合隐藏集 | 大量针对 test 的提交迭代且报告该成绩为主结果 | E3 | 官方允许的开发集协议内操作 |
| M5-7 | 评测协议一致性 | 检查 metric 实现、数据 split、预处理是否与 baseline 原协议一致 | 私有 metric 实现或改动了 split 却声称可比 | E2 | 提供了对齐实验 |

---

## M6 消融与敏感性分析

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M6-1 | 模块-消融对应完整性 | 列出 method 中每个模块，对照 ablation 表 | 方法部分提出的模块有 1/3 以上未出现在消融中 | E3 | 附录含（需核实）；否则记为缺失 |
| M6-2 | 消融幅度合理性 | 检查去掉各模块的性能变化分布 | 去掉任一模块都大幅掉点且各模块掉点幅度几乎相同（异常整齐） | E3 | 各模块确实同等重要（需配合 M7 多 seed 验证） |
| M6-3 | 有利消融选择性 | 检查是否只消融有效组合、回避最简 baseline（vanilla）对照 | 缺 vanilla baseline 或 vanilla 结果未报告 | E3 | 定位是分析性论文（需说明） |
| M6-4 | 消融 vs 主表一致性 | 对照消融表中「full model」行与主表对应行 | 同一配置两处数值不同 | E1 | —（同 M3-10，版本残留也需澄清） |
| M6-5 | 超参/种子/规模敏感性 | 检查是否有对关键超参、随机种子、数据规模的敏感性曲线 | 核心方法对超参完全敏感缺失报告 | E3 | 篇幅限制（附录应有，ETH/NeurIPS checklist 通常要求） |

---

## M7 统计可靠性

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M7-1 | 多次运行声明 | 检查是否报告 runs 数量 | 单次运行支撑全部主结果 | E3 | 大规模预训练场景单次可接受（需声明） |
| M7-2 | std / CI / 显著性检验 | 检查是否报告 std、95% CI 或 paired test | 全表无任何离散度信息 | E3 | 部分会议惯例缺失（记为 reporting issue） |
| M7-3 | 提升幅度 vs 波动 | 检查 mean 提升 > 1×std | 提升 < 1σ 仍声称「显著提升」 | E2 | 需 paired test 复核（逐任务配对可能显著） |
| M7-4 | std 行本身合理性 | 检查 std 数值分布 | 所有数据集的 std 几乎相同 / std 与均值强线性相关（假数据特征） | E2 | 指标量纲统一导致（小表格人工判断） |
| M7-5 | best-run 选择性报告 | 检查是否有 checkpoint/seed 选择策略声明 | 声称 N runs 但只报 best，或 val/test 混用选模型 | E2 | 声明了标准模型选择协议 |
| M7-6 | 小样本夸大 | 检查小数据集/少样本实验的结论强度 | n < 5 的对比给出方向性结论 | E3 | 明确声明为初步观察 |

---

## M8 可复现性检查（含「无法复现」分级处理）

> **核心原则：无法复现 ≠ 造假。** 必须先分级，再决定信号强度。只有 R3/R4/R5 级才构成强信号。

### 8.1 复现失败分级

| 级别 | 情形 | 判定 | 证据级 | 说明 |
|---|---|---|---|---|
| **R1** | 未提供代码/权重 | 可复现性差，单独仅为 reporting issue | E3 | 多数会议不强制开源；但若论文明确承诺开源则升 E2 |
| **R2** | 代码在，环境依赖缺失/版本冲突跑不通 | 常见现象，弱信号 | E3 | 记录 issue 后观察作者响应速度与态度 |
| **R3** | **代码跑通，结果系统性低于报告值**（核心指标差距 > 2σ 或无法复现核心 claim） | 强信号 | **E2**（多环境验证后仍失败 → E1 边缘） | 必须记录：硬件、依赖版本、随机种子、跑过的配置清单 |
| **R4** | **代码结构性缺失**：无训练脚本只有推理、evaluation script 不含主实验、演示视频与代码能力不符（GEAR 案例：仓库无两个基准的训练代码） | 强信号 | **E2** | 结构性缺失 + 论文声称完整训练 = 需要作者给出日志 |
| **R5** | **代码即证据**：硬编码结果、随机数生成「实验数据」、metric 实现错误、test 集路径指向训练数据 | 硬异常 | **E1** | 直接可复现的代码级证据 |

### 8.2 检查项清单

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M8-1 | 代码/权重链接有效性 | 逐一访问匿名仓库与代码链接 | 404 / 空仓库 / 「coming soon」超过会议 rebuttal 期 | E3→E2 | 匿名期限制（NeurIPS 匿名仓库属正常） |
| M8-2 | 训练细节完整性 | 核对 checkpoint：模型规模、batch size、lr、schedule、epochs、硬件 | 关键超参缺失无法重建实验 | E3 | 附录含配置文件（需核实） |
| M8-3 | 数据处理管线 | 检查预处理、split 划分代码是否可追溯 | split 代码缺失且 split 非标准 | E2 | 使用标准公开 split（应指明版本号） |
| M8-4 | Metric 实现核验 | 对照官方 metric 实现逐行核对 | 实现与 benchmark 官方定义不一致（如正则不同、后处理不同） | E1 | 版本迭代（metric 演进需声明并双报） |
| M8-5 | Evaluation 脚本完整性 | 检查能否从原始输出一路复算到论文数字 | 中间某环节只能「信」不能「验」（如人工标注无标注协议） | E2 | 提供了标注指南与一致性数据（IAA） |
| M8-6 | 依赖私有资源 | 检查是否依赖不可公开的数据/标注/模型 | 核心 claim 依赖私有资源且无替代验证 | E3 | 明确声明并提供了统计特征描述 |
| M8-7 | Issue 区响应度 | 观察公开仓库 issue 中复现请求的处理 | 多个独立复现失败 issue 长期不回应/被关闭 | E2（与其他 R 级共振升级） | 维护者精力有限（但核心 claim 受质疑时的沉默本身是信号） |

---

## M9 跨章节自洽性

| 编号 | 检查项 | 检查方法 | 异常判定 | 证据级 | 常见良性解释 |
|---|---|---|---|---|---|
| M9-1 | Abstract/Intro 数字溯源 | 提取所有声明数字，逐一在实验部分定位 | 摘要数字在任何表格中不存在 | E2 | 引用了 extension 版本结果（需说明） |
| M9-2 | Contribution-实验映射 | 列出 claimed contributions，逐一找直接实验支撑 | 某 contribution 无任何对应实验 | E3 | 属于定性贡献（需弱化措辞） |
| M9-3 | 图文描述一致性 | 对照 caption 与正文对该图的解读 | 正文描述图中「负相关」但图中实际为正相关（ETH 案例 #16787：正文称 illustrate failure mode，附录当真实训练分析） | E1 | — |
| M9-4 | 方法设置前后一致 | 核对实验设置在各章节的陈述 | M 节说 lr=1e-4，附录配置文件为 3e-4 | E3 | 迭代残留（多处共振升 E2） |
| M9-5 | Limitation 与结果矛盾 | 检查 limitation 是否与实验声明冲突 | 实验声称鲁棒，limitation 承认某场景失效且该场景恰为主 benchmark | E2 | 场景划分不同（需澄清） |
| M9-6 | 引用支撑度 | 抽查关键 related work 声明是否有真实文献支撑 | 引用不存在（幻觉引用）或 DOI 指向别的论文 | E1（RefChecker 查证） | 元数据错误（年份错属笔误级） |

---

## M10 汇总与结论模板

### 10.1 总体风险等级（三档）

| 等级 | 判定标准 | 输出措辞 |
|---|---|---|
| **Low Risk** | 仅 E3 级风险点，无共振 | `No strong evidence of irregularities; several reporting issues need clarification.` |
| **Medium Risk** | ≥1 个 E2，或 ≥3 个 E3 共振指向同一 claim | `Moderate integrity risk; several numerical/consistency issues require author response.` |
| **High Risk** | ≥1 个经验证 E1，或 E2 覆盖核心 claim 且复现失败 | `Significant integrity risk; the paper requires substantial verification before acceptance.` |

### 10.2 报告结构（每篇论文产出一份）

```markdown
# Integrity Check Report: <论文标题 / OpenReview ID>
- 核查日期 / 核查人 / 工具版本
- Overall Risk: Low | Medium | High

## Major Concerns (3-5 条，只列 E1/E2)
| # | 位置 | 发现 | 证据级 | 复现步骤 | 已排除的良性解释 |

## Minor Concerns (E3 列表)
## Questions for Authors（可直接发给作者的问题清单）
## Tool Outputs（自动化工具原始输出存档链接）
```

### 10.3 Questions for Authors 标准句式

- `Please provide raw training logs (TensorBoard/W&B export) for Figure X.`
- `Please clarify whether the curves in Figure X were generated from actual runs or visualization scripts. If scripts, please provide them.`
- `Please report Table Y results over ≥3 random seeds with standard deviation.`
- `Please explain the discrepancy between Table Y (main) and Table Z (appendix).`
- `Please provide the unprocessed source images for Figure X.`
- `Please confirm the baseline numbers in Table Y match the original publications, or explain the differences.`

---

## 附录 A：自动化工具映射表

| 模块 | 工具 | 用途 | 链接 |
|---|---|---|---|
| M4-1 随机数指纹 | **rngdetect** | PDF 矢量图/表格随机数流匹配 | github.com/The-Metascience-Observatory/metascience-observatory-rng-detector |
| 全模块综合初筛 | **scislop-scan** | 100 分制双轨审计（统计复算/查引/AI 腔/注入检测），中文友好 | github.com/MoyLab/scislop-scan |
| M2-M9 综合 | **paper-inspector** | 图像重复/表格数值串/statcheck/GRIM/GRIMMER/Carlisle/隐藏指令一站式 | github.com/RuntianWu/paper-inspector |
| M3-9 p 值重算 | **statcheck** | APA 统计量 p 值复算 | github.com/MicheleNuijten/statcheck |
| M3-8 GRIM | **scrutiny** (R) | GRIM/GRIMMER/DEBIT 全家桶 | github.com/lhdjung/scrutiny |
| M9-6 引用核验 | **RefChecker** | 五库交叉核对幻觉引用 | github.com/markrussinovich/refchecker |
| M2 图像取证 | **copy-move-detection-keypoint** | SIFT 翻转/旋转鲁棒重复检测 | github.com/researchintegrity/copy-move-detection-keypoint |
| M2-7 注入检测 | scislop-scan 安全门禁 / 手工 | 白字/微字/零宽字符 | — |
| M5-4 数据污染 | n-gram 重叠脚本 + benchmark canary | 训练集-test 集污染 | 自建脚本（列入 roadmap） |
| M4-1 坐标提取 | pdfplumber / PyMuPDF | 矢量图路径点提取 | 自建脚本（列入 roadmap） |

## 附录 B：爆料 Issue 模板

```markdown
### Paper
- Title / OpenReview ID / Venue+Year:

### Claim(s) in Question
<!-- 只列具体 claim，不评价论文整体价值 -->

### Finding
- Location (Fig/Table/Sec/Page):
- Evidence Level: E1 | E2 | E3
- Reproduction steps (必须可由第三方重复):
- Observed result:

### Benign Exclusions (必填)
<!-- 逐条说明已检查并排除的良性解释；未检查的写"未检查" -->

### Public Sources
<!-- 已存在的公开讨论链接（PubPeer/OpenReview/X/博客）；无则填 Self-checked -->

### Proposed Wording
<!-- 按措辞红线写出建议收录的一句话描述 -->
```

## 附录 C：AI 审稿 Prompt（可直接投喂 LLM）

将本清单 M2-M9 各表格作为附件提供给 LLM，配合以下指令：

```
You are a meticulous, conservative research-integrity reviewer for AI
conference papers. Apply the attached checklist module by module.

Rules:
1. Never allege fraud or misconduct. Only report reproducible observations
   as "anomaly / suspicious pattern / requires author explanation".
2. For EVERY finding output: what was found, why it matters, possible
   benign explanation, and what evidence authors should provide.
3. Assign an evidence level (E1 hard anomaly / E2 strong signal / E3 risk)
   per the attached definitions.
4. If evidence is insufficient, explicitly state it is a risk signal only.
5. Cross-check main paper vs appendix vs code/README before reporting.
6. Prioritize numerical pattern analysis in tables: decimal granularity,
   duplicated values, unnaturally stable improvements, average/rank
   recomputation, main-vs-appendix mismatches, and plausibility of
   baseline numbers against their original publications.

Output format: follow section 10.2 of the checklist.
```

---

## 版本与维护

- v1.0 (2026-12-24)：基于 ICLR 2027 ETH SRI Lab 审计事件、PubPeer/Bik/Data Colada 方法论及公开检测工具生态整理。
- Roadmap：数据污染检测脚本、矢量图坐标提取脚本、自动生成报告的 CLI。
- 欢迎提交 PR 补充检查项；新增检查项必须自带「常见良性解释」栏。
