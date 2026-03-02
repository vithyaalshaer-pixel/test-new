# SOP 01: System Architecture (Data Pipeline)

## 1. Goal
每天从特定数据源定时获取前 24 小时内的最新文章，并部署到 Modal Serverless 平台上。处理成统一格式后持久化存入 Modal 云端，同时暴露一个 Web API 供前端仪表盘消费。

## 2. Tools & Layer 3 Scripts
由于我们需要保证高度确定性和高可用性，项目已从本地执行升级至云端执行：
- **`tools/modal_main.py`**：集成了定时任务和 HTTP 服务接口的核心 Modal 应用脚本。

## 3. Data Flow
1. **Triggering**:
   - `modal.Period(days=1)` 装饰器触发，利用 Modal 云端每 24 小时自动拉起采集函数。
2. **Collection (Layer 3)**:
   - 读取 HackerNews API，过滤 `(current_time - 24 hours)` 内的文章并处理数据。
3. **Persisting**:
   - 数据最终写入 `modal.Dict` (名为 tech-pulse-articles-dict) 中进行云端持久化存储。
4. **Delivery API**:
   - 提供 `@modal.web_endpoint` 接口。前端（`app.js`）只需发送请求，API 将返回自带 CORS `Access-Control-Allow-Origin: *` 的 JSON 数据。

## 4. Edge Cases & Constraints
- 被请求方触发 Rate Limit（限流）：实现退避策略（Exponential Backoff）。
- 没有图片 URL (`image_url` 缺失)：提供一个优美的默认回退图片地址，避免 UI 破损。
- 某数据源完全宕机：跳过该数据源并在日志中记录，保留其他来源的可用数据。
