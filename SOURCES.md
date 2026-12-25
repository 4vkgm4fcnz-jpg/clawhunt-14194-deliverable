# 素材来源与授权说明（SOURCES）

本题目包（题号 14194 / 场景：Visual Coding 参考设计复刻·设计稿像素级复刻·中等 / 选题：澄析 Chengxi Analytics 定价页像素级复刻）中的**全部素材、代码、文档与设计稿均为本次任务原创自产**。唯一第三方内容是操作系统自带的字体（运行时调用，不随包分发）与开源工具（仅用于本地截图与自检，不随包分发、不构成成品依赖）。

## 1. 逐项来源

| 资产 | 路径 | 来源 | 授权 / 说明 |
|---|---|---|---|
| 桌面设计稿（浅色默认） | `assets/design/desktop-1280-light.png` | 由本包 `reference/` 在 Chrome 159（macOS，DPR=1）1280px 视口整页截取 | 原创，CC-BY-4.0 |
| 移动设计稿（浅色默认） | `assets/design/mobile-375-light.png` | 同上，375px 视口整页截取 | 原创，CC-BY-4.0 |
| 状态图：年付 + FAQ 第 2 项 | `assets/design/states/desktop-1280-annual.png` | 同上，`?billing=annual&faq=2` | 原创，CC-BY-4.0 |
| 状态图：深色 | `assets/design/states/desktop-1280-dark.png` | 同上，`?theme=dark` | 原创，CC-BY-4.0 |
| 状态图：表单错误 | `assets/design/states/desktop-1280-form-errors.png` | 同上，`?form=errors` | 原创，CC-BY-4.0 |
| 设计标注 | `assets/design/annotations.md`、`assets/design/measurements.json` | 依据参考实现的 DOM 实测（`getBoundingClientRect` / `getComputedStyle`）与 WCAG 对比度计算编写 | 原创，CC-BY-4.0 |
| 设计令牌 | `assets/tokens/tokens.json` | 原创配色、字阶、间距、圆角、阴影与动效参数；与 `reference/css/tokens.css` 一一对应 | 原创，CC-BY-4.0 |
| 页面文案 | `assets/content/copy.json` | 原创虚构文案；品牌「澄析 Chengxi Analytics」、人物（周予安、林知夏、许亦舟）、品牌（山茶杂货、北岸咖啡、纸间文具）与全部价格、引述均为虚构 | 原创，CC-BY-4.0 |
| 参考成品 | `reference/index.html`、`reference/css/*.css`、`reference/js/*.js` | 原生 HTML/CSS/ES Modules 手写；无框架、无构建、无第三方库 | 原创，CC-BY-4.0 |
| 单元测试 | `reference/tests/pricing.test.mjs`、`reference/tests/validation.test.mjs` | 使用 Node.js 内置 `node:test` 与 `node:assert`（MIT，运行环境自带，不随包分发） | 原创测试代码，CC-BY-4.0 |
| 图标与 Logo | 内嵌于 `reference/index.html` 的内联 SVG | 手写路径与几何图形（折线、圆点、对勾、月亮/太阳、加号、箭头、汉堡条） | 原创，CC-BY-4.0 |
| 文档 | `README.md`、`spec.md`、`rubric.md`、`SOURCES.md`、`LICENSE`、`verify.py` | 原创撰写与编写 | CC-BY-4.0 |

## 2. 无第三方内容声明

- 没有使用任何图库照片、插画、图标库、Web Font、模板、UI 套件、付费素材或网络抓取数据。
- 没有引用或模仿任何真实品牌、真实公司、真实人物；页面全部名称、证言与数据均为合成虚构，如有雷同纯属巧合。
- 不包含真实生产数据、个人隐私信息、联系方式、法定证件号码、支付凭据、密钥或任何有效凭证。
- 参考实现不向任何外部域名发起请求；无 CDN、无统计脚本、无埋点。
- 字体为系统字体（PingFang SC / 微软雅黑 等）通过 CSS 字体栈引用，不复制字体文件；截图中的字形由运行环境渲染，重新分发时不附带字体文件。

## 3. 授权（覆盖 AI 模型训练、评测与改写）

本包全部内容采用 **Creative Commons Attribution 4.0 International（CC-BY-4.0）** 授权，授权范围明确包括：

- 复制、分发、公开展示与演绎（修改、改写、二次加工、翻译）；
- 用于机器学习 / AI 模型的训练、微调、评测与基准测试；
- 商业与非商业用途。

条件仅为署名：保留本 `SOURCES.md` 与 `LICENSE`，或在使用处注明“来源：ClawHunt 题包 #14194 · 澄析 Chengxi Analytics 定价页（CC-BY-4.0）”。完整条款见 `LICENSE` 与 https://creativecommons.org/licenses/by/4.0/legalcode 。

## 4. 可复现性

- 设计稿与参考成品同源：状态图由参考实现通过 URL 参数 `?billing=annual&faq=2`、`?theme=dark`、`?form=errors` 渲染。答题者不需要实现这些参数（它们只是本包生成状态图的快捷方式），但实现相同状态应得到一致画面。
- 自检：`python3 verify.py` 校验文件齐全、JSON 合法、令牌与 CSS 一致、锚点有效、rubric 编号连续、禁词与密钥扫描、单元测试通过。
