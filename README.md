# 寰球指数雷达 Global Index Radar

全球指数智能分析与配置平台 —— 金融工程实践项目。

- 前端为纯静态构建产物（React + TypeScript + Vite + ECharts），托管于任意静态托管服务
- 数据层为三层混合架构：FRED 烘焙历史 + Stooq 10 秒轮询（多通道代理容灾）+ 浏览器边缘缓存
- 内置三大策略回测引擎（动量轮动 / 趋势择时 / 风险平价），全部浏览器端实时计算

## 目录结构

- `pipeline/fetch_data.py` — 数据管道脚本（全量历史 + 快照两种模式）
- 前端源码与构建产物通过 Kimi 站点平台管理与发布

## 启用自动更新管道（可选，约 2 分钟）

1. 将下方 YAML 保存到仓库路径 `.github/workflows/data-pipeline.yml`
2. 推送后，Action 会在每次推送时全量更新历史、并每 5 分钟刷新行情快照到 `gh-pages` 分支
3. 在 Settings → Pages 中选择 `gh-pages` 分支作为站点源

```yaml
name: data-pipeline
on:
  push: { branches: [main] }
  schedule: [ { cron: '*/5 * * * *' } ]
  workflow_dispatch:
permissions: { contents: write }
concurrency: { group: data-pipeline, cancel-in-progress: false }
jobs:
  fetch:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { ref: gh-pages, path: site }
      - uses: actions/checkout@v4
        with: { ref: main, path: code }
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - run: pip install yfinance
      - working-directory: code/pipeline
        env: { MODE: ${{ github.event_name == 'push' && 'full' || 'quotes' }} }
        run: python fetch_data.py --mode "$MODE" --out ../../site/data
      - working-directory: site
        run: |
          git config user.name "data-bot"
          git config user.email "data-bot@users.noreply.github.com"
          git add data/
          git diff --cached --quiet && echo "no changes" || (git commit -m "data update $(date -u +%Y-%m-%dT%H:%M:%SZ)" && git push)
```

## 数据源与免责声明

FRED（美联储圣路易斯分行，学术公开数据）；Stooq（免费行情，约 15 分钟延迟）。
本项目仅用于学术演示，不构成投资建议。
