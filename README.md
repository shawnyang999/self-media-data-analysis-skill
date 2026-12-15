# 自媒体数据分析（self-media-data-analysis）

一个**跨平台、可移植**的 AI 技能包：让任意支持 `SKILL.md` 的 AI 工具都能分析自媒体运营数据（小红书 / 微信公众号 / 抖音 / 跨平台）。

- **技能标识名**：`self-media-data-analysis`（技术名，符合各工具命名规范）
- **显示名**：自媒体数据分析 / 自媒体内容数据分析官
- **核心能力**：账号数据诊断、单篇内容诊断、周报/月报、粉丝增长分析、竞品对比、跨平台 ROI 分析
- **输出**：所有分析报告强制输出为 `.html` 文件

---

## 1. 目录结构

```
self-media-data-analysis/
├── SKILL.md                       # 主入口：路由、铁律、决策树、输出规范
├── README.md                      # 本说明
├── requirements.txt               # Python 依赖（汇总）
├── package.json                   # Node 依赖（汇总）
├── references/                    # 通用方法论（5 份）
│   ├── analytics-methodology.md   # 各平台 KPI 体系 + 流量池诊断 + 归因
│   ├── output-templates.md        # HTML 报告模板（诊断/周报/增长/竞品）
│   ├── follower-growth-model.md   # 粉丝增长模型
│   ├── quality-redlines.md        # 数据质量红线
│   └── evaluation-rubric.md       # 分析质量评分标准
└── skills/                        # 9 个子技能（每个含自己的 SKILL.md）
    ├── xhs-browser/               # 小红书浏览器自动化（采集）
    ├── data-analytics/            # 小红书 5 大指标方法论
    ├── excel-analytics/           # Excel 运营报表
    ├── wechat-official-account-expert/  # 公众号文章搜索
    ├── wechat-article-extractor/  # 公众号文章结构化提取
    ├── douyin/                    # 抖音视频下载 + 信息提取
    ├── social-media-analyzer/     # 互动率/CTR/ROI + 行业基准
    ├── data-analysis-skill/       # 通用数据处理 + 可视化
    └── competitor-analysis/       # 竞品账号对比
```

> 子技能层级嵌套：主 `SKILL.md` 负责调度，命中场景时按需读取对应子技能的 `SKILL.md` 与 references，符合渐进式加载，避免一次性塞满上下文。

---

## 2. 安装（换电脑、换工具都能用）

本技能遵循 Agent Skills 通用规范（一个带 YAML frontmatter 的 `SKILL.md` + 附带资源目录），被主流 AI 编码工具广泛支持。按你用的工具选一种：

### 方式 A：WorkBuddy

把整个 `self-media-data-analysis/` 目录放到用户级技能目录：

```bash
# Windows
%USERPROFILE%\.workbuddy\skills\self-media-data-analysis\

# macOS / Linux
~/.workbuddy/skills/self-media-data-analysis/
```

即最终路径形如 `~/.workbuddy/skills/self-media-data-analysis/SKILL.md`，重启会话即可触发。

### 方式 B：Claude Code

放到项目或用户技能目录：

```bash
# 用户级（所有项目可用）
~/.claude/skills/self-media-data-analysis/

# 项目级（仅当前项目）
.claude/skills/self-media-data-analysis/
```

### 方式 C：Cursor / Windsurf / 其他支持 SKILL.md 的工具

将这些工具的用户规则/技能目录指向本技能目录，或直接把 `SKILL.md` 内容作为项目规则（`.cursor/rules/`、`.windsurfrules` 等）加载。核心是把主 `SKILL.md` 纳入上下文，让它按需读取 `skills/` 与 `references/`。

### 方式 D：任意工具（通用）

只要工具能读取本地文件并执行脚本，就能用：把本目录放到任意位置，在需要时让 AI 读取 `SKILL.md`，它会按里面的相对路径自己去读子技能和方法论文档。**所有内部引用均为相对路径，不依赖任何绝对位置。**

---

## 3. 依赖安装（按需）

主流程（方法论 + HTML 报告生成）**无需额外依赖**，纯 Markdown + 写文件即可。只有用到具体数据采集脚本时才需要装依赖：

### Python 依赖

```bash
pip install -r requirements.txt
```

| 包 | 用途 | 相关子技能 |
|----|------|-----------|
| requests | HTTP 请求 | 公众号/通用采集 |
| nodriver-kit | 浏览器自动化（抖音） | douyin |
| playwright | 浏览器自动化（小红书） | xhs-browser |

> Playwright 首次使用需额外装浏览器内核：`playwright install chromium`

### Node 依赖

```bash
npm install
```

| 包 | 用途 | 相关子技能 |
|----|------|-----------|
| cheerio / dayjs / qs / request-promise / lodash.unescape | HTML 解析与文章提取 | wechat-article-extractor |

### 浏览器能力

小红书/抖音采集脚本需要浏览器。若当前 AI 工具自带浏览器能力，可优先用工具自带能力；脚本方式需本机安装 Chromium（见上）。

---

## 4. 联网能力说明（重要）

本技能**不写死任何平台的"内置工具名"**，因此换工具也能用。它只约定三类能力，并映射到当前工具的实际工具：

1. **联网搜索 / 网页抓取** → 用当前工具的联网能力（WebSearch/WebFetch 或等价工具）
2. **真实浏览器自动化** → 优先用本技能自带 Playwright 脚本，其次用工具自带浏览器
3. **降级顺序** → 专用采集子技能 → 工具联网能力 → 请用户提供后台导出数据

如果当前工具完全无联网能力，技能会明确告知限制并请你导出数据，**绝不编造数据**。

---

## 5. 使用示例

触发场景举例（用自然语言即可）：

- "帮我诊断这篇文章为什么没流量，曝光 1200、点击率 3%、完读率 20%"
- "做一份本周账号周报，数据我贴在下面"
- "分析这个月粉丝为什么掉得多"
- "对比我这个号和竞品账号 @xxx 的差距"
- "帮我算这几条视频的互动率和 ROI，和行业基准比一比"
- "提取这篇公众号文章的结构化数据：<URL>"

AI 会加载主 `SKILL.md`，按决策树命中对应子技能与方法论，最终生成 `.html` 报告文件并告诉你路径。

---

## 6. 设计原则

- **可移植**：无绝对路径、无平台专有工具名、依赖清单齐全。
- **渐进式加载**：主文件只做路由，细节按需读，节省上下文。
- **输出标准化**：所有报告统一 HTML 模板，视觉一致、可直接交付。
- **数据诚实**：不编造、标注异常、结论有据、给出可执行动作。

---

## 7. 许可与来源

内部工作技能包，供自媒体数据分析场景使用。请勿用于违反平台规则的自动化养号或绕过风控。

作者：Shawn Yang
