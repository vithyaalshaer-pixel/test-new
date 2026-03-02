# SOP 02: UI & UX Guidelines

## 1. Goal
打造一个“惊艳、交互丰富、高质感美学（Apple-inspired / Modern Web）”的前端展示面板，渲染最新的聚合文章。

## 2. Aesthetic Principles & Brand Guidelines (品牌美学原则)
根据最新的品牌指南文件，UI 必须严格遵循以下原则营造“Tech-savvy, High Energy, Modern”的氛围：
- **Color Palette (色彩字典)**:
  - **背景 (Background)**: 纯黑 `#000000`，营造出极客与高端感。
  - **主色 (Primary)**: 活力橙黄 `#FFB400`，用于核心强调。
  - **辅助/点缀色 (Accent)**: 科技蓝 `#0669DA`。
  - **文字字色 (Text)**: 由于背景是纯黑，为了确保对比度，我们将正文颜色反转为**白色/浅灰**（指南中`Text Primary: #000000`在黑色背景下会不可见，这是常见的设计反转适配情况。**注意：我会默认使用高对比度浅色文字以适应纯黑背景，包含 `#FFFFFF` 与 `#E0E0E0`**）。
  - **链接色 (Link)**: `#0669DA`。
- **Typography (排版)**:
  - 全局字体：`MiSans VF`。
  - 字号基准：H1/H2/Body 基础字号全部统一使用指南里的 `14px`。我们会通过字重（Font-weight）与颜色来区分文本层级，保持界面紧凑和技术感。
- **Geometry (几何与间距)**:
  - Border Radius: `8px`。
  - 基础间距单元 (Base Unit): `4px`。
- **Personality (调性)**: 现代 (Modern)、高能量 (High energy)、面对纯电车硬核科技受众。
- **微交互与毛玻璃**: 依旧延续极简与高质感的前端反馈交互体验（玻璃质感卡片、平滑过渡）。

## 3. Interaction Flow
- 页面加载时使用 Fade-In 动画，依次呈现侧边栏与主卡片网格。
- 文章展现为 Grid (网格状) 或 Masonry (瀑布流)，自适应移动设备与桌面端。
- 点击卡片可以（使用平滑过渡）在新标签页打开源文章。

## 4. Constraint Checklist
- 纯原生技术 (Vanilla CSS & JS / HTML)（或者按照用户指定的最小化框架）。
- 绝不使用简陋的占位框。没有图片的数据必须要用精美的默认插画或色块填补。
- 保证语义化标签结构 (`<header>`, `<main>`, `<article>`, `<time>`)。
