# 澄析 Chengxi Analytics 定价页像素级复刻 · Visual Coding 题包

- **题号**：ClawHunt #14194 ｜ 场景：参考设计复刻 · 设计稿像素级复刻 · 中等
- **一句话**：给一张 1280 桌面稿、一张 375 移动稿、三张状态图和一套设计令牌，要求答题者用纯 HTML/CSS/原生 ES Modules 逐像素复刻一个虚构 SaaS 定价页，并实现计费切换、FAQ 手风琴、深浅主题、移动菜单与表单校验。
- **全部内容为原创自产**；品牌、人物、引述与价格均为虚构示例，不含真实数据/隐私/凭据/第三方受版权素材。授权见 `SOURCES.md` 与 `LICENSE`（CC-BY-4.0，覆盖 AI 训练、评测与改写）。

## 目录索引（四件套）

```
14194/
├── README.md                  ← 本文件：题目说明、运行方式、验证记录
├── spec.md                    ← ① 原始需求（含 3 轮真实演进：静态复刻 → 交互状态 → 表单/无障碍/工程）
├── assets/                    ← ② 输入素材
│   ├── design/
│   │   ├── desktop-1280-light.png        桌面默认稿 1280×3602
│   │   │   └── desktop-1280-light.png.b64          同上（base64 文本副本，见下）
│   │   ├── mobile-375-light.png          移动默认稿 375×6226
│   │   │   └── mobile-375-light.png.b64
│   │   ├── states/
│   │   │   ├── desktop-1280-annual.png       年付 + FAQ 第 2 项
│   │   │   ├── desktop-1280-annual.png.b64
│   │   │   ├── desktop-1280-dark.png         深色模式
│   │   │   ├── desktop-1280-dark.png.b64
│   │   │   ├── desktop-1280-form-errors.png  表单错误态
│   │   │   └── desktop-1280-form-errors.png.b64
│   │   ├── annotations.md                设计标注（布局/组件/状态/响应式规则）
│   │   └── measurements.json             DOM 实测矩形、规则与 25 组对比度实测
│   ├── tokens/tokens.json                设计令牌（颜色/字阶/间距/圆角/阴影/动效）
│   └── content/copy.json                 全部页面文案（逐字）
├── reference/                 ← ③ 参考成品（纯静态、零依赖、零外部请求）
│   ├── index.html
│   ├── css/{tokens.css,base.css,components.css}
│   ├── js/{app.js,pricing.js,validation.js}
│   └── tests/{pricing.test.mjs,validation.test.mjs}   node:test 纯函数单测（12 项）
├── rubric.md                  ← ④ 验收 rubric（视觉 V1–V16 / 功能 F1–F16 / 定量 Q1–Q13，均为是/否）
├── SOURCES.md                 ← 素材来源、授权与无第三方声明
├── LICENSE                    ← CC-BY-4.0（覆盖训练与改写）
├── tools/materialize_assets.py ← 由 *.png.b64 还原 5 张 PNG（逐字节 + SHA-256 校验）
└── verify.py                  ← 一键自检
```

> **关于 PNG 的存储**：5 张设计稿/状态图在仓库里同时以二进制 PNG 与 `*.png.b64`（base64 文本，按 76 列换行）保存，便于纯文本传输与逐文件核对。若克隆后 PNG 缺失或需校验，在仓库根目录执行 `python3 tools/materialize_assets.py`，会解码并比对 `EXPECTED_SHA256`。

## 怎么跑参考成品

```bash
cd reference
python3 -m http.server 8419
# 浏览器打开 http://127.0.0.1:8419/
```

- 无需安装依赖、无需构建；必须通过 HTTP 访问（ES Modules 不支持 `file://` 直接打开）。
- 状态直达参数（仅用于复现设计状态图，答题者无需实现）：`?billing=annual`、`?theme=dark`、`?faq=2`（第 N 项展开，1 起）、`?form=errors`。
- 纯函数单测：`cd reference && node --test tests/pricing.test.mjs tests/validation.test.mjs`（Node 22，12 项全部通过）。

## 怎么自检题包

```bash
# 在仓库根目录
python3 tools/materialize_assets.py   # 如需由 .b64 还原 PNG（幂等）
python3 verify.py
```

`verify.py` 校验：文件齐全 → JSON 合法 → tokens.json 与 tokens.css 浅/深 26 色 + 14 间距 + 5 圆角 + 桌面/移动字阶逐项一致 → 文案抽样一致 → 5 张 PNG 尺寸 → 无外链/无重复 id/33 个锚点全有效/关键 id 28 个齐全/唯一 h1/5 个 FAQ 初始仅 1 展开/4 个 label/无网络调用 → rubric 45 条编号连续（V1–V16 / F1–F16 / Q1–Q13）→ 禁词与密钥扫描 → Node 单测 12/12。

### 本轮验证记录（2026-12-25，macOS 26 / Apple M1，Chrome 159.0.8154.113，Node v22.23.4，Python 3.13.12）

| 验证 | 命令 | 原始结果 |
|---|---|---|
| 图标尺寸与状态图 | `?billing=monthly` / `?billing=annual&faq=2` / `?theme=dark` / `?form=errors` 无头 Chrome 整页截图 | desktop 1280×3602；annual 1280×3602；dark 1280×3602；form-errors 1280×3674；mobile 375×6226 |
| DOM 实测 | `getBoundingClientRect` | 1280 宽：内容 x=80..1200；三卡 x=80/461/843、宽 357、高 503；对比表 x=81、宽 1118、高 441；预约大卡 1120×644；表单 440×548 |
| 交互验证 | 无头 Chrome 实际点击“年付”/“月付”、切换 FAQ、切换主题、提交空表单 | 年付：成长 249、团队 749、起步 0；月付恢复 299/899/0；FAQ 始终 ≤1 项展开；深色切换生效；空提交 3 条错误同时出现并聚焦姓名 |
| 单测 | `node --test tests/pricing.test.mjs tests/validation.test.mjs` | `# tests 12  # pass 12  # fail 0` |
| 题包自检 | `python3 verify.py` | 全部 PASS（见提交时运行输出；`TOTAL 26/26 checks passed`） |
| 对比度 | WCAG 2.1 相对亮度公式，25 组 | 最低 5.37:1（浅色 danger on bg），全部 ≥ 4.5:1 |

## 验收方式

按 `rubric.md` 逐条给出是/否；三类通过率均 ≥ 85% 且全部 ★ 必过项通过即合格。设计稿与参考成品同源，状态一致性问题优先以 `assets/design/states/*.png` 为准。

## 已知边界

- 字体使用系统字体栈，不同操作系统（macOS / Windows）字形度量略有差异；像素差异阈值按 macOS + Chrome 标定（≤ 3.0% / 3.5%），跨平台验收请以结构、令牌与布局量测为主。
- 移动端汉堡菜单展开后的抽屉没有单独设计稿，按 `annotations.md §6` 文字要求实现与判定。
- 成功提示样式在 `annotations.md §4.5` 描述，未单独出状态图。
