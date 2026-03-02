# Project Constitution (gemini.md)

*本项目最高法则。除非数据结构改变、规则新增或架构变动，否则不轻易修改此文件。*

## Data Schemas (数据结构)
*(必须在编写任何工具代码前定义并确认)*
- **Input Shape (输入数据)**: 
  - 格式: JSON 配置文件/数组
  - 内容: 包含 `source_name` (来源名称), `source_url` (API/RSS 链接), `parser_type` (解析器类型)
- **Output Shape / Payload (输出负载)**: 
  - 格式: 统一的 `articles.json`，供前端直接渲染
  - 内容: 列表结构 `[{ "id": string, "title": string, "url": string, "publisher": string, "published_at": ISO8601, "summary": string, "image_url": string }]`

## Behavioral Rules (行为准则)
*(根据 Discovery 阶段的用户反馈补充)*
- **首要原则**: 永远将可靠性 (Reliability) 置于速度 (Speed) 之上。
- **UI/UX 准则**: 前端呈现必须美观、交互丰富（例如运用高质感配色、毛玻璃效果、平滑动画），绝不用简陋凑合的界面。
- **自动化准则**: 数据采集脚本必须能够被设定为每 24 小时执行一次，并将最新文章同步写入 Payload 文件。
- **业务禁律**: 绝不擅自猜测业务逻辑，不确定的情况直接询问用户。
- **交互语言**: 必须始终使用简体中文交互、思考与代码备注。

## Architectural Invariants (架构不变量)
- **Layer 1: Architecture (`architecture/`)**: Markdown 格式的系统技术 SOP。逻辑变动必须先更新 SOP，再改代码。
- **Layer 2: Navigation**: 系统的决策与路由层。只负责调度 SOP 和工具，不直接执行复杂操作。
- **Layer 3: Tools (`tools/`)**: 高度确定性、原子化且可测试的 Python 脚本。
- **Environment**: 所有的 API keys 和密钥存放在 `.env` 中。
- **Intermediates**: 所有的中间态文件、暂存数据、临时日志均存放在 `.tmp/` 目录下。
