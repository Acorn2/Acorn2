#!/usr/bin/env python3
"""Generate Acorn2 GitHub Profile SVGs (light + dark) with dynamic career tenure."""

from __future__ import annotations

import datetime as dt
import os
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CAREER_START = dt.date(2018, 7, 1)


def calc_experience(today: dt.date) -> tuple[int, int]:
    months = (today.year - CAREER_START.year) * 12 + (today.month - CAREER_START.month)
    if today.day < CAREER_START.day:
        months -= 1
    months = max(months, 0)
    return months // 12, months % 12


THEMES = {
    "light": {
        "bg": "#ffffff",
        "border": "#d0d7de",
        "border_soft": "#e5e9ef",
        "title": "#1f2328",
        "text": "#57606a",
        "muted": "#6e7781",
        "accent": "#2b7fd8",
        "accent_soft": "#ddf4ff",
        "green": "#1a7f37",
        "pill_bg": "#f0f3f6",
        "pill_text": "#24292f",
        "grid_0": "#ebedf0",
        "grid_1": "#9be9a8",
        "grid_2": "#40c463",
        "grid_3": "#30a14e",
        "grid_4": "#216e39",
        "snake": "#2b7fd8",
        "snake_head": "#1a5fb4",
        "hero_grad_1": "#ffffff",
        "hero_grad_2": "#f4f8fd",
        "wave_1": "#2b7fd8",
        "wave_2": "#f4d758",
    },
    "dark": {
        "bg": "#0d1117",
        "border": "#30363d",
        "border_soft": "#21262d",
        "title": "#e6edf3",
        "text": "#8b949e",
        "muted": "#6e7681",
        "accent": "#58a6ff",
        "accent_soft": "#13233a",
        "green": "#3fb950",
        "pill_bg": "#21262d",
        "pill_text": "#c9d1d9",
        "grid_0": "#161b22",
        "grid_1": "#0e4429",
        "grid_2": "#006d32",
        "grid_3": "#26a641",
        "grid_4": "#39d353",
        "snake": "#58a6ff",
        "snake_head": "#f4d758",
        "hero_grad_1": "#0d1117",
        "hero_grad_2": "#131b26",
        "wave_1": "#58a6ff",
        "wave_2": "#f4d758",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"


def render_hero(theme_name: str, years: int, lang: str = "zh") -> str:
    t = THEMES[theme_name]
    subtitle = (
        "Java 后端出身，现在业余用 AI 做自己和身边人真在用的工具与产品。"
        if lang == "zh"
        else "Java backend engineer building practical tools and indie products with AI."
    )
    pill_1 = f"{years} 年+ 研发经验（2018.07 至今）" if lang == "zh" else f"{years}+ yrs engineering (since 2018.07)"
    pill_2 = "macOS · Web · iOS · 微信小程序 · 浏览器插件" if lang == "zh" else "macOS · Web · iOS · Mini Program · Extensions"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="172" viewBox="0 0 880 172" role="img" aria-label="hresh GitHub Profile Header">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['hero_grad_1']}"/>
      <stop offset="100%" stop-color="{t['hero_grad_2']}"/>
    </linearGradient>
    <linearGradient id="bar-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['wave_1']}"/>
      <stop offset="65%" stop-color="{t['wave_1']}"/>
      <stop offset="100%" stop-color="{t['wave_2']}"/>
    </linearGradient>
    <style>
      .pulse {{ animation: pulse 3.2s ease-in-out infinite; }}
      .drift {{ animation: drift 9s ease-in-out infinite alternate; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.35; }} }}
      @keyframes drift {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(10px); }} }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="171" rx="12" fill="url(#bg-{theme_name})" stroke="{t['border']}"/>
  <g class="drift" opacity="0.16">
    <path d="M620 146 C680 92, 735 132, 800 70 C832 40, 855 46, 875 32" fill="none" stroke="{t['wave_1']}" stroke-width="2"/>
    <path d="M645 158 C705 108, 760 144, 822 86 C848 62, 865 66, 880 54" fill="none" stroke="{t['wave_2']}" stroke-width="1.6"/>
    <circle cx="800" cy="70" r="4" fill="{t['wave_1']}"/>
    <circle cx="735" cy="115" r="3" fill="{t['wave_2']}"/>
    <circle cx="670" cy="123" r="2.5" fill="{t['wave_1']}"/>
  </g>
  <rect x="28" y="28" width="44" height="4" rx="2" fill="url(#bar-{theme_name})"/>
  <circle cx="82" cy="30" r="3.5" fill="{t['green']}" class="pulse"/>
  <text x="94" y="34" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="0.8">ACORN2 / HRESH</text>

  <text x="28" y="74" fill="{t['title']}" font-family="{FONT_SANS}" font-size="28" font-weight="700">Hi, I'm hresh</text>
  <text x="28" y="104" fill="{t['text']}" font-family="{FONT_SANS}" font-size="14.5">{escape(subtitle)}</text>

  <g transform="translate(28, 124)">
    <rect x="0" y="0" width="230" height="26" rx="6" fill="{t['accent_soft']}"/>
    <text x="12" y="17" fill="{t['accent']}" font-family="{FONT_SANS}" font-size="12" font-weight="600">{escape(pill_1)}</text>

    <rect x="240" y="0" width="276" height="26" rx="6" fill="{t['pill_bg']}"/>
    <text x="252" y="17" fill="{t['pill_text']}" font-family="{FONT_SANS}" font-size="12">{escape(pill_2)}</text>
  </g>
</svg>
"""


def render_project_card(
    theme_name: str,
    title: str,
    tag: str,
    desc_1: str,
    desc_2: str,
    lang_name: str,
    lang_color: str,
    meta_right: str,
) -> str:
    t = THEMES[theme_name]
    pill_w = max(72, len(tag) * 11 + 20)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="430" height="128" viewBox="0 0 430 128" role="img" aria-label="{escape(title)}">
  <rect x="0.5" y="0.5" width="429" height="127" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>
  <rect x="0.5" y="18" width="3.5" height="22" rx="1.75" fill="{lang_color}"/>
  <text x="18" y="34" fill="{t['title']}" font-family="{FONT_SANS}" font-size="16" font-weight="700">{escape(title)}</text>
  <rect x="{412 - pill_w}" y="18" width="{pill_w}" height="22" rx="11" fill="{t['pill_bg']}"/>
  <text x="{412 - pill_w / 2:.1f}" y="33" text-anchor="middle" fill="{t['text']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">{escape(tag)}</text>

  <text x="18" y="62" fill="{t['text']}" font-family="{FONT_SANS}" font-size="12.5">{escape(desc_1)}</text>
  <text x="18" y="81" fill="{t['text']}" font-family="{FONT_SANS}" font-size="12.5">{escape(desc_2)}</text>

  <line x1="18" y1="96" x2="412" y2="96" stroke="{t['border_soft']}" stroke-width="1"/>
  <circle cx="24" cy="111" r="4.5" fill="{lang_color}"/>
  <text x="35" y="115" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11.5">{escape(lang_name)}</text>
  <text x="412" y="115" text-anchor="end" fill="{t['accent']}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600">{escape(meta_right)}</text>
</svg>
"""


def render_snake_preview(theme_name: str) -> str:
    """Local preview placeholder until Platane/snk Action generates the live contribution snake."""
    t = THEMES[theme_name]
    cols, rows = 52, 7
    cell, gap = 13, 3
    ox, oy = 24, 34
    cells = []
    levels = [t["grid_0"], t["grid_1"], t["grid_2"], t["grid_3"], t["grid_4"]]
    for c in range(cols):
        for r in range(rows):
            lvl = (c * 7 + r * 11 + (c // 3)) % 5
            if lvl == 0 and (c + r) % 3 != 0:
                lvl = 2
            x = ox + c * (cell + gap)
            y = oy + r * (cell + gap)
            cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{levels[lvl]}"/>')
    snake_y = oy + 3 * (cell + gap) + 1
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="164" viewBox="0 0 880 164" role="img" aria-label="GitHub Contribution Snake Animation">
  <defs>
    <style>
      .snake-run {{ animation: glide 10s linear infinite; }}
      @keyframes glide {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(740px); }} }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="163" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="24" y="22" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11">Contribution Snake · Platane/snk Action 自动同步</text>
  <g>{''.join(cells)}</g>
  <g class="snake-run">
    <rect x="{ox - 48}" y="{snake_y}" width="11" height="11" rx="3" fill="{t['snake']}" opacity="0.35"/>
    <rect x="{ox - 32}" y="{snake_y}" width="11" height="11" rx="3" fill="{t['snake']}" opacity="0.55"/>
    <rect x="{ox - 16}" y="{snake_y}" width="11" height="11" rx="3" fill="{t['snake']}" opacity="0.8"/>
    <rect x="{ox}" y="{snake_y}" width="13" height="13" rx="3.5" fill="{t['snake_head']}"/>
  </g>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    today = dt.date.today()
    years, months = calc_experience(today)

    cards = [
        (
            "card-readcover",
            "ReadCover",
            "Web / PWA",
            "打字推进原文的隐蔽阅读器，支持本地 TXT / EPUB",
            "内置普通 / Word / VS Code 单双栏视图与老板键",
            "Vue 3 / TypeScript",
            "#41b883",
            "readcover.cn ↗",
        ),
        (
            "card-tongliao",
            "通辽宇宙知识库",
            "Web 全栈",
            "持续维护的互动资料库：47 小国、114 狠人、500+ 梗",
            "支持地图可视化与全文检索，日均约 200 UV 访问",
            "Vue / Node / MongoDB",
            "#2b7fd8",
            "tongliaouniverse.cn ↗",
        ),
        (
            "card-firework",
            "云上花火",
            "WebGL 2",
            "4 套夜景互动烟花与烟花小铺，可寄定时拆开烟花信",
            "支持城市共燃地图与浏览器本地导出 8 秒视频",
            "Three.js / Vue 3",
            "#e34c26",
            "yunyanhua.top ↗",
        ),
        (
            "card-pets",
            "宠物照护助手",
            "微信小程序",
            "给家里 4 岁三花柯基「二七」做的全免费养宠助手",
            "支持照护快记、主粮对比「当前在吃」与寄养速览卡",
            "WeChat Mini Program",
            "#07c160",
            "更多作品 ↗",
        ),
    ]

    for theme_name in ("light", "dark"):
        (ASSETS / f"hero-{theme_name}.svg").write_text(
            render_hero(theme_name, years, lang="zh"), encoding="utf-8"
        )
        (ASSETS / f"hero-en-{theme_name}.svg").write_text(
            render_hero(theme_name, years, lang="en"), encoding="utf-8"
        )
        for slug, title, tag, d1, d2, lang_name, lang_color, meta_right in cards:
            (ASSETS / f"{slug}-{theme_name}.svg").write_text(
                render_project_card(theme_name, title, tag, d1, d2, lang_name, lang_color, meta_right),
                encoding="utf-8",
            )
        snake_file = ASSETS / ("github-snake.svg" if theme_name == "light" else "github-snake-dark.svg")
        if not snake_file.exists() or os.environ.get("OVERWRITE_SNAKE_PREVIEW") == "1":
            snake_file.write_text(render_snake_preview(theme_name), encoding="utf-8")

    print(f"Generated profile SVGs in {ASSETS} (experience: {years}y {months}m)")


if __name__ == "__main__":
    main()
