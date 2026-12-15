# 数据分析输出模板

> **⚠️ 所有报告必须以 HTML 格式输出，不接受纯文本/Markdown。**

## HTML 通用样式规范

所有报告 HTML 文件必须遵循以下基础样式：

```html
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, "PingFang SC", "Helvetica Neue", sans-serif;
    background: #f8fafc;
    color: #1e293b;
    line-height: 1.6;
  }
  .container { max-width: 1100px; margin: 0 auto; padding: 24px; }
  .card {
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    padding: 24px;
    margin-bottom: 20px;
  }
  .metric-row { display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 20px; }
  .metric-card {
    flex: 1; min-width: 200px;
    background: #fff; border-radius: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    padding: 20px; text-align: center;
  }
  .metric-value { font-size: 32px; font-weight: 700; }
  .metric-label { font-size: 14px; color: #64748b; margin-top: 4px; }
  .metric-change { font-size: 13px; margin-top: 4px; }
  .up { color: #10b981; }
  .down { color: #ef4444; }
  table { width: 100%; border-collapse: collapse; }
  th { background: #f1f5f9; text-align: left; padding: 12px; font-weight: 600; }
  td { padding: 12px; border-bottom: 1px solid #e2e8f0; }
  tr:nth-child(even) { background: #f8fafc; }
  tr:hover { background: #f1f5f9; }
  .tag { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 500; }
  .tag-green { background: #d1fae5; color: #065f46; }
  .tag-yellow { background: #fef3c7; color: #92400e; }
  .tag-red { background: #fee2e2; color: #991b1b; }
  h1 { font-size: 28px; margin-bottom: 8px; }
  h2 { font-size: 20px; margin-bottom: 16px; color: #334155; }
  .subtitle { color: #64748b; font-size: 14px; margin-bottom: 24px; }
</style>
```

---

## 模板1：单篇诊断报告

```html
<div class="container">
  <h1>📊 内容诊断报告</h1>
  <p class="subtitle">生成时间：[时间] · 平台：[平台名]</p>

  <!-- 总体健康度 -->
  <div class="card" style="text-align:center;">
    <div class="metric-value" style="font-size:64px; color:[颜色];">[分数]</div>
    <div class="metric-label">总体健康度（满分100）</div>
    <span class="tag [tag-green/tag-yellow/tag-red]">[优秀/正常/需改进]</span>
  </div>

  <!-- 各指标对比 -->
  <div class="card">
    <h2>📋 指标 vs 基准线</h2>
    <table>
      <tr><th>指标</th><th>你的数据</th><th>基准线</th><th>判定</th></tr>
      <tr><td>[指标名]</td><td>[值]</td><td>[基准值]</td><td><span class="tag [tag-green/tag-yellow/tag-red]">[优秀/正常/需改进]</span></td></tr>
    </table>
  </div>

  <!-- 归因分析 -->
  <div class="card">
    <h2>🔍 归因分析</h2>
    <p><strong>问题：</strong>[具体问题]</p>
    <p><strong>原因：</strong>[原因分析]</p>
    <p><strong>建议：</strong>[具体可执行建议]</p>
  </div>
</div>
```

---

## 模板2：周报/月报仪表板

```html
<div class="container">
  <h1>📈 [周/月]报仪表板</h1>
  <p class="subtitle">[日期范围] · 数据来源：[平台]</p>

  <!-- 概览卡片行 -->
  <div class="metric-row">
    <div class="metric-card">
      <div class="metric-value">[数值]</div>
      <div class="metric-label">总曝光</div>
      <div class="metric-change [up/down]">[↑↓][百分比] vs 上期</div>
    </div>
    <div class="metric-card">
      <div class="metric-value">[数值]</div>
      <div class="metric-label">总互动</div>
      <div class="metric-change [up/down]">[↑↓][百分比] vs 上期</div>
    </div>
    <div class="metric-card">
      <div class="metric-value">[数值]</div>
      <div class="metric-label">净涨粉</div>
      <div class="metric-change [up/down]">[↑↓][百分比] vs 上期</div>
    </div>
    <div class="metric-card">
      <div class="metric-value">[数值]</div>
      <div class="metric-label">发布篇数</div>
      <div class="metric-change">[数量]篇</div>
    </div>
  </div>

  <!-- Top5 内容排行 -->
  <div class="card">
    <h2>🏆 Top5 内容排行</h2>
    <table>
      <tr><th>排名</th><th>标题</th><th>平台</th><th>互动率</th><th>曝光</th></tr>
      <tr><td>1</td><td>[标题]</td><td>[平台]</td><td>[互动率]</td><td>[曝光]</td></tr>
    </table>
  </div>

  <!-- 关键洞察 + 下周建议 -->
  <div class="card">
    <h2>💡 关键洞察</h2>
    <ul>
      <li>[洞察1]</li>
      <li>[洞察2]</li>
    </ul>
    <h2 style="margin-top:20px;">📌 下期行动建议</h2>
    <ol>
      <li>[建议1]</li>
      <li>[建议2]</li>
    </ol>
  </div>
</div>
```

---

## 模板3：竞品分析报告

```html
<div class="container">
  <h1>⚔️ 竞品分析报告</h1>
  <p class="subtitle">分析时间：[时间] · 赛道：[赛道]</p>

  <!-- 对比表 -->
  <div class="card">
    <h2>📊 核心指标对比</h2>
    <table>
      <tr><th>指标</th><th>我</th><th>竞品A</th><th>竞品B</th></tr>
      <tr><td>粉丝数</td><td>[值]</td><td>[值]</td><td>[值]</td></tr>
      <tr><td>平均互动率</td><td>[值]</td><td>[值]</td><td>[值]</td></tr>
      <tr><td>发布频率</td><td>[值]</td><td>[值]</td><td>[值]</td></tr>
    </table>
  </div>

  <!-- 差距分析 -->
  <div class="card">
    <h2>📍 差距与追赶建议</h2>
    <p>[落后指标标红，领先指标标绿，追赶路线图]</p>
  </div>
</div>
```

---

## 模板4：粉丝增长报告

```html
<div class="container">
  <h1>📈 粉丝增长报告</h1>
  <p class="subtitle">[日期范围]</p>

  <div class="metric-row">
    <div class="metric-card">
      <div class="metric-value">[总粉丝]</div>
      <div class="metric-label">当前粉丝</div>
    </div>
    <div class="metric-card">
      <div class="metric-value [up/down]">+[净增]</div>
      <div class="metric-label">本期净增</div>
    </div>
    <div class="metric-card">
      <div class="metric-value">[日均]</div>
      <div class="metric-label">日均涨粉</div>
    </div>
  </div>

  <div class="card">
    <h2>📊 增长来源拆分</h2>
    <table>
      <tr><th>来源</th><th>占比</th><th>趋势</th></tr>
      <tr><td>搜索</td><td>[%]</td><td>[↑↓]</td></tr>
      <tr><td>推荐</td><td>[%]</td><td>[↑↓]</td></tr>
      <tr><td>主页</td><td>[%]</td><td>[↑↓]</td></tr>
      <tr><td>分享</td><td>[%]</td><td>[↑↓]</td></tr>
    </table>
  </div>

  <div class="card">
    <h2>📌 增长策略建议</h2>
    <ol>
      <li>[建议1]</li>
      <li>[建议2]</li>
    </ol>
  </div>
</div>
```
