# Home Dashboard Prototype (v1.0)

目录：prototypes/home_dashboard_v1/

包含：
- index.html
- styles.css
- app.js
- mock.json

说明：
- KPI / 行动中心数据来自 mock.json，由 app.js 读取并渲染
- 直接双击 index.html（file://）在部分浏览器会拦截 fetch 本地 JSON
- 建议用本地静态服务器打开：

## Python（推荐）
```bash
cd prototypes/home_dashboard_v1
python3 -m http.server 8000
# 浏览器打开 http://localhost:8000
```

## Node
```bash
npx serve .
```
