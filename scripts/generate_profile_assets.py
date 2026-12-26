#!/usr/bin/env python3
"""Generate Acorn2 GitHub Profile SVGs (light + dark) with dynamic experience & live stats."""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CAREER_START = dt.date(2018, 7, 1)
USERNAME = os.environ.get("GITHUB_PROFILE_USER", "Acorn2")


def calc_experience(today: dt.date) -> tuple[int, int]:
    months = (today.year - CAREER_START.year) * 12 + (today.month - CAREER_START.month)
    if today.day < CAREER_START.day:
        months -= 1
    months = max(months, 0)
    return months // 12, months % 12


def fetch_github_stats() -> dict:
    """Fetch live public stats when GITHUB_TOKEN is available; fall back to verified local baseline."""
    baseline = {
        "contributions": 1701,
        "public_repos": 194,
        "followers": 59,
        "repo_stars": {
            "devnook": None,
            "tab-nest": 10,
            "frame-loom": 7,
            "travel-planning": None,
            "toutiao-ops": None,
        },
        "languages": [
            ("Java", 34, "#b07219"),
            ("TypeScript", 28, "#3178c6"),
            ("JavaScript", 20, "#f1e05a"),
            ("Python", 12, "#3572A5"),
            ("Vue / Other", 6, "#41b883"),
        ],
        "source": "verified-local",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        return baseline

    query = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, orderBy: {field: UPDATED_AT, direction: DESC}) {
          totalCount
          nodes {
            name
            stargazerCount
            isFork
            primaryLanguage { name color }
          }
        }
        contributionsCollection {
          contributionCalendar { totalContributions }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Acorn2-Profile-Generator",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        user = payload.get("data", {}).get("user")
        if not user:
            return baseline
        nodes = user["repositories"]["nodes"]
        repo_stars = dict(baseline["repo_stars"])
        lang_counts: dict[str, tuple[int, str]] = {}
        for node in nodes:
            name = node["name"]
            if name in repo_stars:
                repo_stars[name] = node["stargazerCount"]
            if node.get("isFork"):
                continue
            lang = node.get("primaryLanguage")
            if lang and lang.get("name"):
                lname = lang["name"]
                lcolor = lang.get("color") or "#8b949e"
                prev_c, _ = lang_counts.get(lname, (0, lcolor))
                lang_counts[lname] = (prev_c + 1, lcolor)
        total_lang = sum(c for c, _ in lang_counts.values()) or 1
        top_langs = sorted(lang_counts.items(), key=lambda kv: kv[1][0], reverse=True)[:5]
        languages = [
            (name, max(1, round(count * 100 / total_lang)), color)
            for name, (count, color) in top_langs
        ]
        # Normalize to 100
        if languages:
            diff = 100 - sum(pct for _, pct, _ in languages)
            n0, p0, c0 = languages[0]
            languages[0] = (n0, max(1, p0 + diff), c0)
        return {
            "contributions": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
            "public_repos": user["repositories"]["totalCount"],
            "followers": user["followers"]["totalCount"],
            "repo_stars": repo_stars,
            "languages": languages or baseline["languages"],
            "source": "github-graphql",
        }
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError):
        return baseline


THEMES = {
    "light": {
        "bg": "#ffffff",
        "bg_alt": "#f6f8fa",
        "border": "#d0d7de",
        "border_soft": "#e5e9ef",
        "title": "#1f2328",
        "text": "#57606a",
        "muted": "#6e7781",
        "accent": "#2b7fd8",
        "accent_soft": "#ddf4ff",
        "gold": "#d9a404",
        "gold_bg": "#fff8c5",
        "green": "#1a7f37",
        "green_bg": "#dafbe1",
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
        "bg_alt": "#161b22",
        "border": "#30363d",
        "border_soft": "#21262d",
        "title": "#e6edf3",
        "text": "#8b949e",
        "muted": "#6e7681",
        "accent": "#58a6ff",
        "accent_soft": "#13233a",
        "gold": "#f4d758",
        "gold_bg": "#2b2410",
        "green": "#3fb950",
        "green_bg": "#12261e",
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


def render_hero(theme_name: str, years: int, months: int, stats: dict, lang: str = "zh") -> str:
    t = THEMES[theme_name]
    exp_zh = f"{years} 年+ 研发经验（2018.07 至今）"
    exp_en = f"{years}+ yrs engineering (since 2018.07)"
    subtitle = (
        "Java 后端出身，现在业余用 AI 做自己和身边人真在用的工具与产品。"
        if lang == "zh"
        else "Java backend engineer building practical tools & indie products with AI."
    )
    pill_1 = exp_zh if lang == "zh" else exp_en
    pill_2 = (
        f"近一年 {stats['contributions']:,} 次提交"
        if lang == "zh"
        else f"{stats['contributions']:,} contributions / yr"
    )
    pill_3 = "macOS · Web · 小程序 · 浏览器插件" if lang == "zh" else "macOS · Web · Mini Program · Extensions"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="176" viewBox="0 0 880 176" role="img" aria-label="hresh GitHub Profile Header">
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
  <rect x="0.5" y="0.5" width="879" height="175" rx="12" fill="url(#bg-{theme_name})" stroke="{t['border']}"/>
  <!-- Subtle decorative code-grid wave on right -->
  <g class="drift" opacity="0.16">
    <path d="M620 150 C680 95, 735 135, 800 72 C832 42, 855 48, 875 34" fill="none" stroke="{t['wave_1']}" stroke-width="2"/>
    <path d="M645 162 C705 112, 760 148, 822 90 C848 64, 865 68, 880 56" fill="none" stroke="{t['wave_2']}" stroke-width="1.6"/>
    <circle cx="800" cy="72" r="4" fill="{t['wave_1']}"/>
    <circle cx="735" cy="118" r="3" fill="{t['wave_2']}"/>
    <circle cx="670" cy="126" r="2.5" fill="{t['wave_1']}"/>
  </g>
  <!-- Left accent bar -->
  <rect x="28" y="30" width="44" height="4" rx="2" fill="url(#bar-{theme_name})"/>
  <circle cx="82" cy="32" r="3.5" fill="{t['green']}" class="pulse"/>
  <text x="94" y="36" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="0.8">ACORN2 / HRESH</text>

  <text x="28" y="76" fill="{t['title']}" font-family="{FONT_SANS}" font-size="28" font-weight="700">Hi, I'm hresh</text>
  <text x="28" y="106" fill="{t['text']}" font-family="{FONT_SANS}" font-size="14.5">{escape(subtitle)}</text>

  <!-- Crisp factual pills -->
  <g transform="translate(28, 126)">
    <rect x="0" y="0" width="224" height="26" rx="6" fill="{t['accent_soft']}"/>
    <text x="12" y="17" fill="{t['accent']}" font-family="{FONT_SANS}" font-size="12" font-weight="600">{escape(pill_1)}</text>

    <rect x="234" y="0" width="164" height="26" rx="6" fill="{t['green_bg']}"/>
    <text x="246" y="17" fill="{t['green']}" font-family="{FONT_SANS}" font-size="12" font-weight="600">{escape(pill_2)}</text>

    <rect x="408" y="0" width="232" height="26" rx="6" fill="{t['pill_bg']}"/>
    <text x="420" y="17" fill="{t['pill_text']}" font-family="{FONT_SANS}" font-size="12">{escape(pill_3)}</text>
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
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="430" height="128" viewBox="0 0 430 128" role="img" aria-label="{escape(title)}">
  <rect x="0.5" y="0.5" width="429" height="127" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>
  <rect x="0.5" y="18" width="3.5" height="22" rx="1.75" fill="{lang_color}"/>
  <text x="18" y="34" fill="{t['title']}" font-family="{FONT_SANS}" font-size="16" font-weight="700">{escape(title)}</text>
  <rect x="{412 - max(72, len(tag) * 11 + 18)}" y="18" width="{max(72, len(tag) * 11 + 18)}" height="22" rx="11" fill="{t['pill_bg']}"/>
  <text x="{412 - max(72, len(tag) * 11 + 18) / 2:.1f}" y="33" text-anchor="middle" fill="{t['text']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">{escape(tag)}</text>

  <text x="18" y="62" fill="{t['text']}" font-family="{FONT_SANS}" font-size="12.5">{escape(desc_1)}</text>
  <text x="18" y="81" fill="{t['text']}" font-family="{FONT_SANS}" font-size="12.5">{escape(desc_2)}</text>

  <line x1="18" y1="96" x2="412" y2="96" stroke="{t['border_soft']}" stroke-width="1"/>
  <circle cx="24" cy="111" r="4.5" fill="{lang_color}"/>
  <text x="35" y="115" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11.5">{escape(lang_name)}</text>
  <text x="412" y="115" text-anchor="end" fill="{t['accent']}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600">{escape(meta_right)}</text>
</svg>
"""


def render_stats_card(theme_name: str, stats: dict, today: dt.date) -> str:
    t = THEMES[theme_name]
    langs = stats["languages"]
    bar_x = 468
    bar_w = 384
    segments = []
    curr_x = bar_x
    for i, (_, pct, color) in enumerate(langs):
        w = round(bar_w * pct / 100) if i < len(langs) - 1 else (bar_x + bar_w - curr_x)
        if w > 0:
            segments.append(f'<rect x="{curr_x}" y="58" width="{w}" height="10" fill="{color}"/>')
            curr_x += w

    legend_items = []
    for idx, (name, pct, color) in enumerate(langs):
        col = idx % 2
        row = idx // 2
        lx = 468 + col * 195
        ly = 90 + row * 22
        legend_items.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" fill="{t["title"]}" font-family="{FONT_SANS}" font-size="12" font-weight="600">{escape(name)}</text>'
            f'<text x="{lx + 168}" y="{ly}" text-anchor="end" fill="{t["muted"]}" font-family="{FONT_MONO}" font-size="11.5">{pct}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="162" viewBox="0 0 880 162" role="img" aria-label="GitHub Activity and Languages">
  <defs>
    <clipPath id="lang-bar-{theme_name}">
      <rect x="468" y="58" width="384" height="10" rx="5"/>
    </clipPath>
  </defs>
  <!-- Left Card: Activity Metrics -->
  <rect x="0.5" y="0.5" width="430" height="161" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="20" y="30" fill="{t['title']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">GitHub 活跃概览</text>
  <text x="410" y="30" text-anchor="end" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11">Updated {today.isoformat()}</text>

  <g transform="translate(20, 48)">
    <rect x="0" y="0" width="124" height="92" rx="8" fill="{t['bg_alt']}" stroke="{t['border_soft']}"/>
    <text x="14" y="42" fill="{t['green']}" font-family="{FONT_MONO}" font-size="24" font-weight="700">{stats['contributions']:,}</text>
    <text x="14" y="64" fill="{t['title']}" font-family="{FONT_SANS}" font-size="12" font-weight="600">近一年提交</text>
    <text x="14" y="80" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="10.5">持续高频迭代</text>

    <rect x="134" y="0" width="124" height="92" rx="8" fill="{t['bg_alt']}" stroke="{t['border_soft']}"/>
    <text x="148" y="42" fill="{t['accent']}" font-family="{FONT_MONO}" font-size="24" font-weight="700">{stats['public_repos']}</text>
    <text x="148" y="64" fill="{t['title']}" font-family="{FONT_SANS}" font-size="12" font-weight="600">公开仓库</text>
    <text x="148" y="80" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="10.5">工具与实验项目</text>

    <rect x="268" y="0" width="122" height="92" rx="8" fill="{t['bg_alt']}" stroke="{t['border_soft']}"/>
    <text x="282" y="42" fill="{t['title']}" font-family="{FONT_MONO}" font-size="24" font-weight="700">{stats['followers']}</text>
    <text x="282" y="64" fill="{t['title']}" font-family="{FONT_SANS}" font-size="12" font-weight="600">Followers</text>
    <text x="282" y="80" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="10.5">301 篇去重文章</text>
  </g>

  <!-- Right Card: Language Distribution -->
  <rect x="448.5" y="0.5" width="431" height="161" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="468" y="30" fill="{t['title']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">常用技术栈分布</text>
  <text x="852" y="30" text-anchor="end" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11">Java · TS · JS · Python</text>
  <g clip-path="url(#lang-bar-{theme_name})">
    {''.join(segments)}
  </g>
  {''.join(legend_items)}
</svg>
"""


def render_snake_preview(theme_name: str) -> str:
    """Create a realistic animated snake SVG locally; replaced on GitHub by Platane/snk Action."""
    t = THEMES[theme_name]
    cols, rows = 52, 7
    cell, gap = 13, 3
    ox, oy = 24, 34
    cells = []
    # Deterministic dense green pattern echoing 1,701 contributions/yr
    levels = [t["grid_0"], t["grid_1"], t["grid_2"], t["grid_3"], t["grid_4"]]
    for c in range(cols):
        for r in range(rows):
            lvl = (c * 7 + r * 11 + (c // 3)) % 5
            if lvl == 0 and (c + r) % 3 != 0:
                lvl = 2
            x = ox + c * (cell + gap)
            y = oy + r * (cell + gap)
            cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{levels[lvl]}"/>')

    # Smooth animated snake path gliding across the grid
    snake_y = oy + 3 * (cell + gap) + 1
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="164" viewBox="0 0 880 164" role="img" aria-label="GitHub Contribution Snake Animation">
  <defs>
    <style>
      .snake-run {{
        animation: glide 10s linear infinite;
      }}
      @keyframes glide {{
        0% {{ transform: translateX(0px); }}
        100% {{ transform: translateX(740px); }}
      }}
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
    stats = fetch_github_stats()

    def star_text(repo: str, fallback: str) -> str:
        val = stats["repo_stars"].get(repo)
        return f"★ {val} · {fallback}" if val else fallback

    cards = [
        (
            "card-devnook",
            "DevNook",
            "macOS · MIT",
            "本地开发工作台：多项目服务编排、端口反查与日志",
            "支持 AI 直接保存配置，已发 v0.1.14 双架构 DMG",
            "Rust / TypeScript",
            "#dea584",
            star_text("devnook", "v0.1.14 ↗"),
        ),
        (
            "card-tabnest",
            "TabNest",
            "Chrome & Firefox",
            "本地优先的新标签页工作台，域名/窗口双视图管理",
            "书签工作台、资料组合与会话收纳，约 400 安装",
            "JavaScript · MV3",
            "#f1e05a",
            star_text("tab-nest", "双商店上线 ↗"),
        ),
        (
            "card-frameloom",
            "FrameLoom",
            "开源引擎",
            "面向 AI Agent 的程序化视频引擎，用代码驱动画面",
            "支持录屏混剪与时间线控制，已开放样片与 CLI",
            "JavaScript / Remotion",
            "#3178c6",
            star_text("frame-loom", "开源 ↗"),
        ),
        (
            "card-travel",
            "Travel Planning",
            "Codex 插件",
            "多源检索 + 评论核验，生成单文件水彩旅行手账",
            "含费用复算、行前清单与替换方案，自带在线样刊",
            "Python / HTML",
            "#3572A5",
            star_text("travel-planning", "在线样刊 ↗"),
        ),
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
    ]

    for theme_name in ("light", "dark"):
        (ASSETS / f"hero-{theme_name}.svg").write_text(
            render_hero(theme_name, years, months, stats, lang="zh"), encoding="utf-8"
        )
        (ASSETS / f"hero-en-{theme_name}.svg").write_text(
            render_hero(theme_name, years, months, stats, lang="en"), encoding="utf-8"
        )
        (ASSETS / f"stats-{theme_name}.svg").write_text(
            render_stats_card(theme_name, stats, today), encoding="utf-8"
        )
        for slug, title, tag, d1, d2, lang_name, lang_color, meta_right in cards:
            (ASSETS / f"{slug}-{theme_name}.svg").write_text(
                render_project_card(theme_name, title, tag, d1, d2, lang_name, lang_color, meta_right),
                encoding="utf-8",
            )
        # Only generate local snake preview if Platane/snk hasn't written a live one
        snake_file = ASSETS / ("github-snake.svg" if theme_name == "light" else "github-snake-dark.svg")
        if not snake_file.exists() or os.environ.get("OVERWRITE_SNAKE_PREVIEW") == "1":
            snake_file.write_text(render_snake_preview(theme_name), encoding="utf-8")

    print(
        f"Generated profile SVGs in {ASSETS} "
        f"(experience: {years}y {months}m, source: {stats['source']}, contributions: {stats['contributions']})"
    )


if __name__ == "__main__":
    main()
