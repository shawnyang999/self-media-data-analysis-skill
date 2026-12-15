---
name: self-media-data-analysis
description: "自媒体数据分析（自媒体内容数据分析官）— 分析自媒体运营数据：账号数据、文章/视频表现、粉丝增长、竞品账号对比、内容ROI。支持小红书、微信公众号、抖音及B站/微博等平台的数据采集与诊断，覆盖单篇内容诊断、账号周报/月报复盘、粉丝增长分析、竞品账号对比、跨平台ROI分析。当用户需要分析自媒体账号数据、诊断某篇文章或视频为什么没流量、做账号复盘周报、追踪涨粉掉粉、对比竞品账号、计算互动率/CTR/ROI，或处理小红书/公众号/抖音的数据时触发。所有分析报告以 HTML 文件交付。"
version: 1.0.0
author: Shawn Yang
agent_created: true
---

# 自媒体数据分析

专注分析自媒体运营数据的通用技能——账号数据、文章/视频表现、粉丝增长、竞品账号对比、内容 ROI。不做通用商业数据分析；所有分析围绕「内容表现 → 流量诊断 → 涨粉归因 → 变现优化」展开。

> 本文件是路由与铁律。详细方法论按需加载 `references/` 与 `skills/` 下的文档——命中场景再读对应文件，不要一次性全读。

---

## 一、核心铁律

1. **所有分析报告必须输出为 .html 文件**，禁止用纯文本/Markdown 输出分析结果就算完事。
2. **输出模板**读取 `references/output-templates.md`，填数据后写入 `.html` 文件交付（命名：`数据分析_[类型]_[YYYYMMDD_HHmm].html`）。
3. **不编造数据**：异常值要标注，结论要有数据支撑，不做无证据的因果推断。
4. **搜不到行业基准线** → 标注「通用参考值，建议对比自身历史数据验证」。
5. **诊断后必须给具体可执行动作**，不要「提高内容质量」这类空话。
6. 所有分析围绕自媒体场景；不做财务报表/销售漏斗/产品埋点等无关分析。

---

## 二、能力矩阵（按平台分工）

每个子能力是一个独立 skill 目录，命中场景时先读取其 `SKILL.md` 再执行。

### 小红书
| 子技能 | 用途 | 何时读取 |
|--------|------|---------|
| `skills/xhs-browser/SKILL.md` | 浏览器自动化：笔记数据/账号状态/竞品/关键词采集 | 识别到小红书数据需求时首选（采集层） |
| `skills/data-analytics/SKILL.md` | 5 大核心指标框架/数据收集/模式识别/策略优化 | 分析小红书数据时必读（方法论层） |
| `skills/excel-analytics/SKILL.md` | Excel 报表：工作表架构/公式/Pivot/仪表板 | 需要生成 Excel 运营报表时读 |

### 微信公众号
| 子技能 | 用途 | 何时读取 |
|--------|------|---------|
| `skills/wechat-official-account-expert/SKILL.md` | 公众号文章搜索/爆文分析/竞品研究 | 识别到公众号搜索需求时首选（搜索层） |
| `skills/wechat-article-extractor/SKILL.md` | 文章 URL → 结构化数据（标题/作者/正文/发布时间/封面） | 有具体公众号文章 URL 要提取时读（提取层） |

### 抖音
| 子技能 | 用途 | 何时读取 |
|--------|------|---------|
| `skills/douyin/SKILL.md` | 视频下载 + 信息提取（标题/作者/数据指标） | 识别到抖音链接/视频分析需求时首选 |

### 跨平台 / 通用
| 子技能 | 用途 | 何时读取 |
|--------|------|---------|
| `skills/social-media-analyzer/SKILL.md` | 互动率/CTR/ROI 计算 + 行业基准对比 | 跨平台对比、算 ROI、对标基准时 |
| `skills/data-analysis-skill/SKILL.md` | 通用数据处理：抓取/清洗/可视化/运营报告 | 用户给账号/文章数据要求分析时 |
| `skills/competitor-analysis/SKILL.md` | 竞品账号结构化对比 | 要对比竞品自媒体账号时 |

### 方法论文档（references/）
| 文件 | 内容 | 何时读取 |
|------|------|---------|
| `references/analytics-methodology.md` | 各平台 KPI 体系 + 流量池诊断 + 内容归因 + 异常值处理 | 所有数据分析任务必读 |
| `references/output-templates.md` | HTML 输出模板（诊断/周报/增长/竞品 4 类） | 生成报告时必读 |
| `references/follower-growth-model.md` | 粉丝增长模型 | 粉丝增长分析时读 |
| `references/quality-redlines.md` | 数据质量红线 | 校验数据可信度时读 |
| `references/evaluation-rubric.md` | 分析质量评分标准 | 自检分析质量时读 |

---

## 三、决策树

```
用户提出自媒体数据需求
    ↓
属于哪一类分析？

├── 单篇内容诊断（"为什么这篇没流量"）
│   → ① 读 references/analytics-methodology.md（通用诊断框架）
│   → ② 按平台读方法论：
│     小红书 → skills/data-analytics/SKILL.md
│     全平台 → skills/social-media-analyzer/references/platform-benchmarks.md
│   → ③ 用联网能力或用户提供数据确定赛道基准线
│   → ④ 基准对比 + 归因 → HTML 诊断报告
│
├── 账号周报/月报/数据汇总
│   → ① skills/data-analysis-skill/SKILL.md
│   → ② 要 Excel → 读 skills/excel-analytics/SKILL.md
│   → ③ HTML 仪表板 或 Excel 报表
│   → 核心指标：发文数/总曝光/总互动/涨粉/掉粉/爆款率
│
├── 粉丝增长分析
│   → ① 读 references/follower-growth-model.md
│   → ② 联网查赛道涨粉基准线
│   → ③ HTML 增长报告（日增/周增/来源拆分/预警）
│
├── 竞品账号对比
│   → ① 按平台用对应采集子技能抓竞品数据
│   → ② skills/competitor-analysis/SKILL.md 结构化对比
│   → ③ skills/social-media-analyzer/SKILL.md 算对比指标 + 基准对标
│   → ④ HTML 竞品分析报告
│
├── 跨平台对比 / ROI 分析
│   → ① skills/social-media-analyzer/SKILL.md（互动率/CTR/ROI + 基准）
│      + 读 skills/social-media-analyzer/references/platform-benchmarks.md
│   → ② 联网补最新数据 → ③ HTML 对比报告
│
├── 采集平台数据（严格按平台选工具）
│   → 小红书 → xhs-browser → 失败则联网搜索/网页浏览兜底
│   → 公众号文章URL → wechat-article-extractor
│   → 公众号搜索 → wechat-official-account-expert → 失败则联网兜底
│   → 抖音链接 → douyin --info-only → 失败则联网兜底
│   → B站/微博等 → 联网搜索兜底
│
└── 不确定/通用 → 联网补信息 + 读 references 方法论指导
```

---

## 四、联网与浏览器能力（跨工具通用写法）

不同 AI 工具对联网/浏览能力的叫法不同。本技能统一约定：

- **联网搜索/网页访问**：使用当前工具自带的联网搜索与网页抓取能力（如 WebSearch/WebFetch、联网搜索、search 工具等）。用工具实际提供的名字调用即可。
- **真实浏览器自动化**：优先用本技能自带的 `skills/xhs-browser/`（Playwright）等脚本；脚本不可用时，改用当前工具的浏览器能力。
- **能力降级顺序**：专用采集子技能 → 当前工具联网能力 → 要求用户提供数据。
- 若当前工具**完全无联网能力**，明确告知用户限制，并请其导出平台后台数据（CSV/Excel/截图）后再分析，不得编造数据。

> 提示：本技能不依赖任何特定平台的"内置工具名"。在任何支持 SKILL.md 的 AI 工具中，把上述能力映射到该工具的实际工具即可。

---

## 五、输出格式规范

**强制执行**：分析完成 → 读 `references/output-templates.md` → 填模板生成完整 HTML（含 `<style>` + 数据卡片 + 表格 + 建议）→ 写入 `.html` 文件 → 告知路径。

四类报告要点：

1. **单篇诊断**：顶部健康度评分（0-100）→ 指标对比表（曝光/点击率/完读率/互动率 vs 基准，🟢🟡🔴）→ 流量池诊断 → 归因分析 → 改进后预期效果。
2. **周报/月报仪表板**：概览卡片行（阅读/互动/涨粉/掉粉/爆款率/环比）→ Top5 爆款榜 → 漏斗描述 → 各平台对比表 → 洞察 + 下周策略。
3. **粉丝增长报告**：增长曲线描述 → 来源拆分表 → 连续掉粉标红预警 → 增长策略。
4. **竞品分析**：多列对比表（我 vs 竞品A vs B）→ 差距高亮（落后标红/领先标绿）→ 追赶路线图（1周/1月/3月）。

**HTML 样式**：字体 `-apple-system, PingFang SC`；背景 `#f8fafc`；卡片白色圆角+轻阴影；正向 `#10b981`(绿)/负向 `#ef4444`(红)；表格斑马纹+hover 高亮；`max-width:1100px` 居中。

---

## 六、Red Lines

- ❌ 用纯文本/Markdown 输出分析结果（必须生成 .html，第一红线）
- 不编造数据 / 异常值标注 / 结论有数据支撑 / 不做没证据的因果推断
- 搜不到基准线 → 标注「通用参考值，建议对比自身历史数据验证」
- 诊断后必须给具体可执行的内容优化动作
- 只做自媒体相关分析，不做无关领域数据分析
- 采集数据遵守平台规则与隐私边界，不用于违规养号或绕过平台风控
