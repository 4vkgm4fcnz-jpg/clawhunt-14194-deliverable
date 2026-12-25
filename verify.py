#!/usr/bin/env python3
"""澄析 Chengxi Analytics 定价页题包 · 一键自检。

用法：
    python3 verify.py

检查项：
  1. 文件齐全（四件套 + README/LICENSE/SOURCES/verify.py + 设计稿 + 状态图）
  2. 全部 JSON 合法，且 tokens.json 与 reference/css/tokens.css 一一对应
  3. 设计稿 PNG 尺寸与画板一致
  4. HTML 结构：无外链、无重复 id、锚点全部有效、关键节点计数正确
  5. rubric.md 编号连续（V1..V16 / F1..F16 / Q1..Q13）
  6. 禁词与密钥扫描（不输出命中内容以外的任何敏感信息）
  7. 参考实现纯函数单测（node --test）全部通过
退出码 0 表示全部通过。
"""

from __future__ import annotations

import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REF = ROOT / "reference"

checks: list[tuple[str, bool, str]] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    checks.append((name, bool(condition), detail))
    status = "PASS" if condition else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"not a PNG: {path}")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


# ---------------------------------------------------------------- 1. 文件齐全
REQUIRED = [
    "README.md",
    "spec.md",
    "rubric.md",
    "SOURCES.md",
    "LICENSE",
    "verify.py",
    "assets/tokens/tokens.json",
    "assets/content/copy.json",
    "assets/design/annotations.md",
    "assets/design/measurements.json",
    "assets/design/desktop-1280-light.png",
    "assets/design/mobile-375-light.png",
    "assets/design/states/desktop-1280-annual.png",
    "assets/design/states/desktop-1280-dark.png",
    "assets/design/states/desktop-1280-form-errors.png",
    "reference/index.html",
    "reference/css/tokens.css",
    "reference/css/base.css",
    "reference/css/components.css",
    "reference/js/app.js",
    "reference/js/pricing.js",
    "reference/js/validation.js",
    "reference/tests/pricing.test.mjs",
    "reference/tests/validation.test.mjs",
]
missing = [rel for rel in REQUIRED if not (ROOT / rel).is_file()]
check("交付文件齐全", not missing, f"{len(REQUIRED) - len(missing)}/{len(REQUIRED)}" + (f"；缺失 {missing}" if missing else ""))

# ---------------------------------------------------------------- 2. JSON 与令牌
json_files = sorted(ROOT.rglob("*.json"))
json_ok = True
json_detail = []
for jf in json_files:
    try:
        json.loads(jf.read_text(encoding="utf-8"))
        json_detail.append(jf.relative_to(ROOT).as_posix())
    except Exception as exc:  # noqa: BLE001
        json_ok = False
        json_detail.append(f"{jf.name}: {exc}")
check("JSON 全部可解析", json_ok, f"{len(json_files)} 个文件：" + ", ".join(json_detail))

tokens = json.loads((ROOT / "assets/tokens/tokens.json").read_text(encoding="utf-8"))
tokens_css = (REF / "css/tokens.css").read_text(encoding="utf-8")

light_block = tokens_css.split(':root[data-theme="dark"]')[0]
dark_block = tokens_css.split(':root[data-theme="dark"]')[1].split("@media")[0]


def token_css_pairs(block: str) -> dict[str, str]:
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"(--cx-[a-z0-9-]+)\s*:\s*([^;]+);", block)}


light_vars = token_css_pairs(light_block)
dark_vars = token_css_pairs(dark_block)

color_mismatch = []
for theme, block in (("light", light_vars), ("dark", dark_vars)):
    for key, value in tokens["color"][theme].items():
        var = f"--cx-color-{key}"
        if block.get(var, "").upper() != value.upper():
            color_mismatch.append(f"{theme}.{key}: {block.get(var)!r} != {value!r}")
check("tokens.json 颜色 ↔ tokens.css（浅/深）一致", not color_mismatch, "; ".join(color_mismatch[:5]) or "26×2 个颜色变量一致")

space_mismatch = [f"space.{k}: {light_vars.get('--cx-space-' + k)!r} != {v!r}" for k, v in tokens["space"].items() if light_vars.get("--cx-space-" + k) != v]
check("tokens.json 间距 ↔ tokens.css 一致", not space_mismatch, "; ".join(space_mismatch[:4]) or f"{len(tokens['space'])} 个间距令牌一致")

radius_mismatch = [f"radius.{k}" for k, v in tokens["radius"].items() if light_vars.get("--cx-radius-" + k) != v]
check("tokens.json 圆角 ↔ tokens.css 一致", not radius_mismatch, ", ".join(radius_mismatch) or f"{len(tokens['radius'])} 个圆角令牌一致")

typo_mismatch = []
prop_map = {"size": "fs", "lineHeight": "lh", "weight": "fw", "letterSpacing": "ls"}
for scale_name, block in (("scaleDesktop", light_vars), ("scaleMobile", None)):
    for role, spec in tokens["typography"][scale_name].items():
        for prop, short in prop_map.items():
            value = str(spec[prop])
            var = f"--cx-{short}-{role}"
            if block is not None:
                if block.get(var) != value:
                    typo_mismatch.append(f"{scale_name}.{role}.{prop}: {block.get(var)!r} != {value!r}")
            else:
                # 移动字阶在 media query 中覆盖，检查 CSS 文本中出现过该值
                if f"--cx-{short}-{role}: {value};" not in tokens_css:
                    typo_mismatch.append(f"mobile.{role}.{prop}: {value} 未在 tokens.css 中出现")
check("tokens.json 字阶 ↔ tokens.css 一致", not typo_mismatch, "; ".join(typo_mismatch[:5]) or "桌面 + 移动字阶全部对应")

copy_deck = json.loads((ROOT / "assets/content/copy.json").read_text(encoding="utf-8"))
html = (REF / "index.html").read_text(encoding="utf-8")
copy_required = [
    copy_deck["hero"]["titleDesktop"].replace("按你的节奏，为看得见的分析付费", "按你的节奏，"),
    copy_deck["hero"]["lead"],
    copy_deck["plans"][1]["noteMonthly"],
    copy_deck["plans"][1]["noteAnnual"],
    copy_deck["plans"][2]["noteAnnual"],
    copy_deck["faq"]["items"][0]["q"],
    copy_deck["faq"]["items"][4]["a"],
    copy_deck["stories"]["note"],
    copy_deck["footer"]["copyright"],
]
missing_copy = [s for s in copy_required if s not in html]
check("页面文案与 copy.json 抽样一致", not missing_copy, f"{len(copy_required) - len(missing_copy)}/{len(copy_required)}" + (f"；缺 {missing_copy[:2]}" if missing_copy else ""))

# ---------------------------------------------------------------- 3. PNG 尺寸
expected_png = {
    "assets/design/desktop-1280-light.png": (1280, 3602),
    "assets/design/mobile-375-light.png": (375, 6226),
    "assets/design/states/desktop-1280-annual.png": (1280, 3602),
    "assets/design/states/desktop-1280-dark.png": (1280, 3602),
    "assets/design/states/desktop-1280-form-errors.png": (1280, 3674),
}
png_bad = []
for rel, want in expected_png.items():
    path = ROOT / rel
    if not path.is_file():
        png_bad.append(f"{rel}: 缺失")
        continue
    got = png_size(path)
    if got != want:
        png_bad.append(f"{rel}: {got} != {want}")
check("设计稿 PNG 尺寸正确", not png_bad, "; ".join(png_bad) or "5 张画板/状态图尺寸全部符合")

# ---------------------------------------------------------------- 4. HTML 结构
external = re.findall(r'(?:href|src)\s*=\s*"(https?://[^"]+)"', html)
check("参考实现无外部链接/资源", not external, f"外部引用 {len(external)} 个")
for css in (REF / "css").glob("*.css"):
    css_text = css.read_text(encoding="utf-8")
    if re.search(r"@import|url\(\s*['\"]?https?://", css_text):
        check(f"{css.name} 无外部导入", False, "发现 @import 或外链 url()")
        break
else:
    check("CSS 无 @import / 外链 url()", True, "3 个样式文件均为本地手写")

ids = re.findall(r'\sid="([^"]+)"', html)
dup_ids = sorted({i for i in ids if ids.count(i) > 1})
check("HTML id 无重复", not dup_ids, f"{len(ids)} 个 id" + (f"；重复 {dup_ids}" if dup_ids else "，全部唯一"))

anchors = re.findall(r'href="#([^"]+)"', html)
bad_anchors = sorted({a for a in anchors if a not in ids})
check("锚点链接全部有效", not bad_anchors, f"{len(anchors)} 个锚点" + (f"；失效 {bad_anchors}" if bad_anchors else "，目标均存在"))

required_ids = [
    "top", "main", "pricing", "compare", "stories", "faq", "demo", "mobile-menu", "demo-form",
    "billing-note", "name", "email", "team-size", "note", "name-error", "email-error",
    "team-size-error", "form-status",
] + [f"faq-trigger-{i}" for i in range(1, 6)] + [f"faq-panel-{i}" for i in range(1, 6)]
missing_ids = [i for i in required_ids if i not in ids]
check("关键节点 id 齐全", not missing_ids, ", ".join(missing_ids) or f"{len(required_ids)} 个必需 id 全部存在")

h1_count = len(re.findall(r"<h1\b", html))
check("唯一 h1", h1_count == 1, f"h1={h1_count}")
lang_ok = 'lang="zh-CN"' in html and 'name="viewport"' in html
check("lang=zh-CN 与 viewport 声明", lang_ok, "OK" if lang_ok else "缺失")
faq_triggers = re.findall(r'class="faq__trigger"', html)
faq_panels = re.findall(r'class="faq__panel"', html)
initial_open = len(re.findall(r'aria-expanded="true"', html))
check("FAQ 5 问且初始仅 1 项展开", len(faq_triggers) == 5 and len(faq_panels) == 5 and initial_open == 1, f"trigger={len(faq_triggers)}, panel={len(faq_panels)}, aria-expanded=true={initial_open}")

controls = {"name": "输入框", "email": "输入框", "team-size": "下拉框", "note": "文本域"}
labels_ok = all(re.search(rf'<label[^>]*for="{cid}"', html) for cid in controls)
check("4 个表单控件均有 label for", labels_ok, "4/4")
plan_cards = len(re.findall(r'class="plan(?: plan--featured)?"', html))
check("三张价格卡", plan_cards == 3, f"plan cards={plan_cards}")

ref_js = "\n".join(p.read_text(encoding="utf-8") for p in (REF / "js").glob("*.js"))
network_calls = re.findall(r"\b(fetch|XMLHttpRequest|WebSocket|sendBeacon)\b", ref_js)
check("参考实现脚本无网络调用", not network_calls, f"命中 {len(network_calls)} 处")

# ---------------------------------------------------------------- 5. Rubric 编号
rubric = (ROOT / "rubric.md").read_text(encoding="utf-8")
prefix_expected = {"V": 16, "F": 16, "Q": 13}
rubric_problems = []
for prefix, expected in prefix_expected.items():
    found = [int(m.group(1)) for m in re.finditer(rf"^\|\s*{prefix}(\d+)\b", rubric, flags=re.M)]
    if not found:
        rubric_problems.append(f"{prefix}: 未找到条目")
        continue
    if found != list(range(1, expected + 1)):
        rubric_problems.append(f"{prefix}: 编号 {found} 应为 1..{expected}")
check("rubric 编号连续且数量正确", not rubric_problems, "; ".join(rubric_problems) or "V1–V16 / F1–F16 / Q1–Q13 连续")
rubric_rows = re.findall(r"^\|\s*[VFQ]\d+\b.*\|\s*$", rubric, flags=re.M)
bad_rows = [r[:24] for r in rubric_rows if r.count("|") < 5]
check("rubric 每条含判定方法列", not bad_rows, f"{len(rubric_rows)} 行；缺列 {len(bad_rows)}")
check("rubric 标注必过项 ★", rubric.count("★") >= 10, f"★ 出现 {rubric.count('★')} 次")

# ---------------------------------------------------------------- 6. 禁词与密钥
TEXT_SUFFIXES = {".md", ".html", ".css", ".js", ".mjs", ".json", ".py", ".txt"}
BANNED = [
    "微信", "支付宝", "淘宝", "天猫", "京东", "抖音", "小红书", "拼多多", "美团",
    "腾讯", "阿里巴巴", "字节跳动", "星巴克", "瑞幸", "华为", "小米",
    "患者", "病历", "身份证", "住院号", "门诊号", "手机号",
]
SECRET_PATTERNS = [
    r"cph_[A-Za-z0-9]{8,}",
    r"sk-[A-Za-z0-9]{16,}",
    r"Bearer\s+[A-Za-z0-9._-]{10,}",
    r"CLAWHUNT_API_KEY\s*=\s*\S+",
]
banned_hits: list[str] = []
secret_hits: list[str] = []
for path in ROOT.rglob("*"):
    if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
        continue
    rel = path.relative_to(ROOT).as_posix()
    if rel == "verify.py" or rel.startswith("reference/tests/"):
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    for word in BANNED:
        if word in text:
            banned_hits.append(f"{rel}:{word}")
    for pattern in SECRET_PATTERNS:
        if re.search(pattern, text):
            secret_hits.append(f"{rel}:<redacted>")
check("禁词扫描（真实品牌/隐私字段）", not banned_hits, "; ".join(banned_hits[:6]) or "无命中")
check("密钥/凭据扫描", not secret_hits, "; ".join(secret_hits[:4]) or "无凭据、无 Bearer、无 API Key")
fictional = all("虚构" in (ROOT / rel).read_text(encoding="utf-8") for rel in ["assets/content/copy.json", "SOURCES.md", "spec.md"])
check("虚构声明覆盖文案与文档", fictional, "copy.json / SOURCES.md / spec.md 均含“虚构”")

# ---------------------------------------------------------------- 7. 单测
node = shutil.which("node")
if node:
    test_files = ["tests/pricing.test.mjs", "tests/validation.test.mjs"]
    proc = subprocess.run([node, "--test", *test_files], cwd=REF, capture_output=True, text=True)
    passed = re.search(r"# pass (\d+)", proc.stdout)
    failed = re.search(r"# fail (\d+)", proc.stdout)
    n_pass = int(passed.group(1)) if passed else 0
    n_fail = int(failed.group(1)) if failed else 0
    check("参考实现单测（node --test）", proc.returncode == 0 and n_pass == 12 and n_fail == 0, f"pass={n_pass} fail={n_fail}")
else:
    check("参考实现单测（node --test）", False, "未找到 node，可手动在 reference/ 执行 node --test tests/*.test.mjs")

# ---------------------------------------------------------------- 汇总
passed_n = sum(1 for _, ok, _ in checks if ok)
print("-" * 62)
print(f"TOTAL {passed_n}/{len(checks)} checks passed")
if passed_n == len(checks):
    print("ALL CHECKS PASSED · 题包可交付")
    sys.exit(0)
print("VERIFY FAILED · 请修复上面的 FAIL 项")
sys.exit(1)
