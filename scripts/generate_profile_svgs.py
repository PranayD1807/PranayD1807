#!/usr/bin/env python3
"""In-house Valorant-inspired SVG generator for PranayD1807's GitHub profile.

Uses real official Valorant role/rank icons embedded as base64 and varies each
section's visual layout so the profile reads naturally without repetitive grids.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import math
import os
import urllib.request
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Profile Configuration
# ---------------------------------------------------------------------------
GITHUB_USERNAME = "PranayD1807"
LEETCODE_USERNAME = "Mellow-XD"
DISPLAY_NAME = "PRANAY DHONGADE"
CALLSIGN = "MELLOW"
AGENT_ROLE = "SENTINEL"
AGENT_NO = "07"

ROLE_LINES = [
    "JUNIOR SOFTWARE ENGINEER @ VIGOCARE",
    "KOTLIN · ANDROID · BLE · gRPC · FULL-STACK",
    "I CODE, DEBUG, AND GAME — ONE SITTING",
]

ABILITIES: list[dict[str, str]] = [
    {
        "key": "Q",
        "type": "MOBILE",
        "name": "ANDROID & BLE",
        "desc": "Kotlin & Android SDK streams in locked state.",
        "tag": "KOTLIN · BLE",
    },
    {
        "key": "E",
        "type": "SIGNATURE",
        "name": "FULL-STACK UI",
        "desc": "Web & mobile UIs with Next.js, Flutter & TS.",
        "tag": "NEXT.JS · FLUTTER",
    },
    {
        "key": "C",
        "type": "INFRA",
        "name": "BACKEND & gRPC",
        "desc": "gRPC APIs, Node.js, Python, Firebase & AWS.",
        "tag": "gRPC · CLOUD",
    },
    {
        "key": "X",
        "type": "CORE",
        "name": "SHIP & SCALE",
        "desc": "Builds, debugs, ships prod — and games too.",
        "tag": "END-TO-END",
    },
]

ARTICLE_TITLE = "Reliable BLE Scanning in Background/Locked State on Android"
ARTICLE_SUB = "Overcoming OS restrictions to build robust background BLE scanners."

FEATURED_PROJECTS: list[dict[str, str]] = [
    {
        "slug": "mellow-tools",
        "map": "ascent",
        "map_label": "ASCENT",
        "mode": "COMPETITIVE",
        "accent": "#FF4655",
        "name": "MELLOW TOOLS",
        "desc": "Full-stack productivity toolkit with templates, notes, and an admin panel.",
        "stack": "NEXT.JS  ·  TYPESCRIPT  ·  TAILWIND CSS",
        "cta": "LIVE ↗",
    },
    {
        "slug": "poketwo",
        "map": "bind",
        "map_label": "BIND",
        "mode": "SWIFTPLAY",
        "accent": "#4FB8A8",
        "name": "POKETWO-HELPER",
        "desc": "Multi-account Discord utility bot automating workflows (98k+ messages processed).",
        "stack": "NODE.JS  ·  EXPRESS.JS  ·  DISCORD",
        "cta": "REPO ↗",
    },
    {
        "slug": "commit-roaster",
        "map": "split",
        "map_label": "SPLIT",
        "mode": "SPIKE RUSH",
        "accent": "#E2B86B",
        "name": "COMMIT-ROASTER",
        "desc": "Fast, fun CLI tool built to roast your Git commit messages.",
        "stack": "GO  ·  CLI  ·  GIT",
        "cta": "REPO ↗",
    },
]

TECH_CATEGORIES: list[tuple[str, str, str, list[str]]] = [
    ("01", "MOBILE", "teal", ["Kotlin", "Android", "Flutter", "Dart", "Java"]),
    ("02", "FRONTEND", "accent", ["Next.js", "React", "TypeScript", "JavaScript", "Tailwind", "HTML5", "CSS3"]),
    ("03", "BACKEND", "gold", ["Node.js", "Express", "Python", "MongoDB", "MySQL", "Firebase", "AWS", "gRPC"]),
    ("04", "DEVOPS", "teal", ["Git", "GH Actions", "Docker", "Postman", "Vercel", "Figma"]),
]

QUOTES: list[tuple[str, str]] = [
    ("First, solve the problem. Then, write the code.", "John Johnson"),
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    ("Any fool can write code that a computer can understand. Good programmers write code that humans can understand.", "Martin Fowler"),
    ("Debugging is twice as hard as writing the code in the first place.", "Brian Kernighan"),
    ("Programs must be written for people to read, and only incidentally for machines to execute.", "Harold Abelson"),
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("Good software, like wine, takes time.", "Joel Spolsky"),
    ("The best error message is the one that never shows up.", "Thomas Fuchs"),
    ("Code is like humor. When you have to explain it, it's bad.", "Cory House"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
    ("It's not a bug — it's an undocumented feature.", "Anonymous"),
    ("Stay low, check your corners, and always check your edge cases.", "Mellow"),
    ("Clutching production bugs since day one.", "Mellow"),
]

LANG_COLORS: dict[str, str] = {
    "Kotlin": "#A78BFA",
    "TypeScript": "#3B82F6",
    "JavaScript": "#FACC15",
    "Java": "#FB923C",
    "Dart": "#2DD4BF",
    "Python": "#60A5FA",
    "Go": "#22D3EE",
    "HTML": "#F97316",
    "CSS": "#C084FC",
    "Shell": "#84CC16",
    "C++": "#F472B6",
    "C": "#94A3B8",
}

# ---------------------------------------------------------------------------
# Themes (crisp contrast, authentic Valorant ECE8E1 + FF4655 + 1CE8D0)
# ---------------------------------------------------------------------------
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "mode": "dark",
        "bg": "#141A20",
        "surface": "#1D252D",
        "surface_alt": "#252E38",
        "header_bg": "#182028",
        "border": "#36404A",
        "border_soft": "#28313A",
        "text": "#ECE8E1",
        "muted": "#A4ADB6",
        "accent": "#FF4655",
        "teal": "#4FB8A8",
        "gold": "#E2B86B",
        "silver": "#C5CDD4",
        "bronze": "#C88D6A",
        "green": "#5CB88A",
        "amber": "#E0AE5E",
        "red_bar": "#FF4655",
        "bar_track": "#2B343E",
        "ink_panel": "#141A20",
        "ink_text": "#ECE8E1",
        "key_bg": "#141A20",
        "key_text": "#ECE8E1",
    },
}

FONT_SANS = "'Segoe UI', 'Inter', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

# Pre-computed DIN Condensed Bold SVG path for DISPLAY_NAME ("PRANAY DHONGADE"),
# cap-height 48px, baseline y=119, origin x=46 — portable with zero font deps.
DISPLAY_NAME_PATH = (
    "M49.2 119V71H59.6Q62.4 71 64.5 71.7Q66.7 72.5 68.4 74.4Q70.2 76.3 70.9 78.8Q71.6 81.3 71.6 85.6Q71.6 88.9 71.2 91.1"
    "Q70.8 93.3 69.6 95.3Q68.2 97.6 65.8 98.9Q63.5 100.3 59.6 100.3H56.1V119ZM56.1 77.5V93.8H59.4Q61.5 93.8 62.7 93.2"
    "Q63.8 92.6 64.3 91.5Q64.9 90.5 65 89Q65.1 87.5 65.1 85.7Q65.1 84 65 82.5Q64.9 81 64.4 79.8Q63.9 78.7 62.8 78.1"
    "Q61.7 77.5 59.7 77.5ZM86.2 77.5V92.4H90.1Q91.9 92.4 93 91.9Q94 91.4 94.6 90.5Q95.2 89.5 95.4 88.2Q95.6 86.8 95.6 85"
    "Q95.6 83.1 95.4 81.8Q95.2 80.4 94.6 79.4Q93.3 77.5 89.7 77.5ZM79.3 119V71H90.3Q102.5 71 102.5 85.1Q102.5 89.3 101.2 92.3"
    "Q99.8 95.3 96.5 97.1L103.9 119H96.7L90.3 98.5H86.2V119ZM124.5 102.2 121.1 84.8H121L117.6 102.2ZM107.5 119 118.2 71"
    "H123.9L134.7 119H127.8L125.8 108.7H116.4L114.4 119ZM140.4 119V71H147L157.4 99.9H157.5V71H164.4V119H157.9L147.4 90.1"
    "H147.2V119ZM187.1 102.2 183.7 84.8H183.5L180.2 102.2ZM170.1 119 180.8 71H186.5L197.2 119H190.4L188.3 108.7H179"
    "L176.9 119ZM209.6 119V98.7L200.2 71H207.4L213 90.1H213.1L218.6 71H225.9L216.5 98.7V119ZM247.1 119V71H257.3"
    "Q263.2 71 266.3 74.2Q269.3 77.5 269.3 83.4V105.9Q269.3 112.6 266.1 115.8Q262.8 119 256.7 119ZM254 77.5V112.5H257.1"
    "Q260 112.5 261.3 111.1Q262.5 109.6 262.5 106.5V83.4Q262.5 80.6 261.3 79Q260.2 77.5 257.1 77.5ZM278.4 119V71H285.3"
    "V91.6H293.8V71H300.7V119H293.8V97.6H285.3V119ZM309.3 82.3Q309.3 79.4 310.3 77.2Q311.4 75 313 73.5Q314.7 72.1 316.7 71.3"
    "Q318.8 70.6 320.9 70.6Q323 70.6 325 71.3Q327.1 72.1 328.7 73.5Q330.4 75 331.4 77.2Q332.4 79.4 332.4 82.3V107.7"
    "Q332.4 110.7 331.4 112.9Q330.4 115 328.7 116.4Q327.1 117.9 325 118.7Q323 119.4 320.9 119.4Q318.8 119.4 316.7 118.7"
    "Q314.7 117.9 313 116.4Q311.4 115 310.3 112.9Q309.3 110.7 309.3 107.7ZM316.2 107.7Q316.2 110.2 317.6 111.3"
    "Q319 112.5 320.9 112.5Q322.7 112.5 324.1 111.3Q325.5 110.2 325.5 107.7V82.3Q325.5 79.8 324.1 78.7Q322.7 77.5 320.9 77.5"
    "Q319 77.5 317.6 78.7Q316.2 79.8 316.2 82.3ZM340.8 119V71H347.4L357.8 99.9H357.9V71H364.8V119H358.3L347.8 90.1"
    "H347.7V119ZM373.2 82.3Q373.2 79.4 374.2 77.2Q375.2 75 376.9 73.5Q378.5 72.1 380.6 71.3Q382.6 70.6 384.7 70.6"
    "Q386.8 70.6 388.9 71.3Q390.9 72.1 392.6 73.5Q394.2 75 395.2 77.2Q396.2 79.4 396.2 82.3V84.8H389.4V82.3"
    "Q389.4 79.8 388 78.7Q386.6 77.5 384.7 77.5Q382.8 77.5 381.4 78.7Q380.1 79.8 380.1 82.3V107.7Q380.1 110.2 381.4 111.3"
    "Q382.8 112.5 384.7 112.5Q386.6 112.5 388 111.3Q389.4 110.2 389.4 107.7V98.6H383.9V92.6H396.2V107.7Q396.2 110.7 395.2 112.9"
    "Q394.2 115 392.6 116.4Q390.9 117.9 388.9 118.7Q386.8 119.4 384.7 119.4Q382.6 119.4 380.6 118.7Q378.5 117.9 376.9 116.4"
    "Q375.2 115 374.2 112.9Q373.2 110.7 373.2 107.7ZM418.8 102.2 415.4 84.8H415.3L411.9 102.2ZM401.8 119 412.5 71H418.3"
    "L429 119H422.1L420.1 108.7H410.7L408.7 119ZM434.9 119V71H445.1Q451.1 71 454.1 74.2Q457.2 77.5 457.2 83.4V105.9"
    "Q457.2 112.6 453.9 115.8Q450.7 119 444.5 119ZM441.8 77.5V112.5H445Q447.9 112.5 449.1 111.1Q450.3 109.6 450.3 106.5"
    "V83.4Q450.3 80.6 449.2 79Q448 77.5 445 77.5ZM466.3 119V71H486.8V77.5H473.1V91.6H485V98H473.1V112.1H486.8V119Z"
)

# ---------------------------------------------------------------------------
# Local Valorant Game Assets
# ---------------------------------------------------------------------------
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def load_asset_data_uri(rel_path: str) -> str:
    p = ASSETS_DIR / rel_path
    if not p.exists():
        return ""
    return f"data:image/png;base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def role_icon_uri(role_name: str) -> str:
    slug = role_name.strip().lower()
    return load_asset_data_uri(f"roles/{slug}.png") or load_asset_data_uri("sentinel.png")


def compute_agent_role(gh: dict[str, Any]) -> tuple[str, str]:
    """Assign Valorant Agent Role dynamically from real GitHub activity."""
    commits = gh["total_commits"]
    prs = gh["total_prs"]
    issues = gh["total_issues"]
    repos = max(gh["total_repos"], 1)
    stars = gh["total_stars"]
    langs = gh.get("langs", [])
    top_pct = langs[0]["pct"] if langs else 100.0

    collab_ratio = (prs + issues) / max(commits, 1)
    velocity = commits / repos

    # High-output shipper: strong commit velocity per repo
    if commits >= 1500 and velocity >= 50:
        return "DUELIST", "HIGH COMMIT VELOCITY"
    # Collaborator / Recon: strong PR + issue participation
    if collab_ratio >= 0.12:
        return "INITIATOR", "HIGH PR / ISSUE RECON"
    # Balanced ecosystem architect: broad multi-language stack + stars
    if len(langs) >= 6 and stars >= 40 and top_pct < 45.0:
        return "CONTROLLER", "MULTI-STACK ARCHITECT"
    # Reliable builder / systems defender (default)
    return "SENTINEL", "RELIABLE BUILDER"


def rank_icon_uri(rank_name: str) -> str:
    slug = rank_name.strip().lower().split()[0]
    return load_asset_data_uri(f"ranks/{slug}.png")


def spike_icon_uri() -> str:
    return load_asset_data_uri("spike.png")


def act_rank_border_uri() -> str:
    return load_asset_data_uri("act_rank_border.png")


def map_banner_uri(map_slug: str) -> str:
    p = ASSETS_DIR / f"maps/{map_slug}.jpg"
    if not p.exists():
        return ""
    return f"data:image/jpeg;base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}k"
    return f"{n:,}"


def wrap_text(text: str, max_chars: int, max_lines: int = 3) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        candidate = f"{cur} {w}".strip()
        if len(candidate) <= max_chars:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines - 1:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and " ".join(words) != " ".join(lines):
        if len(lines[-1]) > max_chars - 3:
            lines[-1] = lines[-1][: max_chars - 3].rstrip() + "..."
        else:
            lines[-1] = lines[-1].rstrip(".") + "..."
    return lines


def chamfer_path(x: float, y: float, w: float, h: float, cut: float = 14) -> str:
    x2, y2 = x + w, y + h
    return (
        f"M {x},{y} L {x2 - cut},{y} L {x2},{y + cut} "
        f"L {x2},{y2} L {x + cut},{y2} L {x},{y2 - cut} Z"
    )


TIER_NAMES = ["BRONZE", "SILVER", "GOLD", "PLATINUM", "DIAMOND", "ASCENDANT", "IMMORTAL", "RADIANT"]
TIER_COLORS = {
    "BRONZE": "#D9926A",
    "SILVER": "#CBD5E1",
    "GOLD": "#F5C451",
    "PLATINUM": "#38BDF8",
    "DIAMOND": "#A78BFA",
    "ASCENDANT": "#1CE8D0",
    "IMMORTAL": "#FF4655",
    "RADIANT": "#FDE68A",
}
TIER_ORDER = {name: i + 1 for i, name in enumerate(TIER_NAMES)}


def stat_tier(val: int, th: tuple[int, int, int, int, int, int, int]) -> tuple[str, str]:
    """Unified 8-tier Valorant scale: (SILVER, GOLD, PLATINUM, DIAMOND, ASCENDANT, IMMORTAL, RADIANT)."""
    idx = 0
    for threshold in th:
        if val >= threshold:
            idx += 1
        else:
            break
    name = TIER_NAMES[idx]
    return name, TIER_COLORS[name]


def compute_stat_tiers(gh: dict[str, Any]) -> list[tuple[str, int, str, str, str]]:
    """Single source of truth for all 9 career stat milestones and their tiers."""
    since = int(gh.get("since_year", 2021))
    years_active = max(1, dt.datetime.now(dt.timezone.utc).year - since)
    return [
        ("TOTAL", gh["cal_total"], fmt_num(gh["cal_total"]), *stat_tier(gh["cal_total"], (100, 300, 600, 1000, 1800, 2800, 4500))),
        ("COMMITS", gh["total_commits"], fmt_num(gh["total_commits"]), *stat_tier(gh["total_commits"], (100, 250, 500, 900, 1500, 2500, 4000))),
        ("PRs", gh["total_prs"], fmt_num(gh["total_prs"]), *stat_tier(gh["total_prs"], (5, 15, 30, 50, 85, 150, 250))),
        ("ISSUES", gh["total_issues"], fmt_num(gh["total_issues"]), *stat_tier(gh["total_issues"], (5, 10, 20, 35, 60, 100, 180))),
        ("STARS", gh["total_stars"], fmt_num(gh["total_stars"]), *stat_tier(gh["total_stars"], (5, 15, 30, 60, 100, 200, 400))),
        ("REPOS", gh["total_repos"], fmt_num(gh["total_repos"]), *stat_tier(gh["total_repos"], (3, 8, 15, 25, 40, 60, 100))),
        ("STREAK", gh["longest_streak"], f"{gh['longest_streak']}d", *stat_tier(gh["longest_streak"], (5, 10, 21, 35, 60, 100, 180))),
        ("YEARS", years_active, f"{years_active}y", *stat_tier(years_active, (1, 2, 3, 4, 5, 7, 10))),
        ("FOLLOW", gh["followers"], fmt_num(gh["followers"]), *stat_tier(gh["followers"], (5, 15, 30, 60, 100, 250, 500))),
    ]


def compute_rank_from_stats(stats_list: list[tuple[str, int, str, str, str]]) -> tuple[str, str]:
    """Overall rank is the highest earned tier across all 9 stat milestones (like Valorant Act Rank)."""
    top = max(TIER_ORDER[s[3]] for s in stats_list)
    name = TIER_NAMES[top - 1]
    return name, TIER_COLORS[name]


def compute_rank(total_commits: int, stars: int, prs: int, streak_longest: int) -> tuple[str, str]:
    score = total_commits * 0.4 + stars * 15 + prs * 8 + streak_longest * 4
    if score >= 6000:
        return "RADIANT", TIER_COLORS["RADIANT"]
    if score >= 4000:
        return "IMMORTAL", TIER_COLORS["IMMORTAL"]
    if score >= 2500:
        return "ASCENDANT", TIER_COLORS["ASCENDANT"]
    if score >= 1500:
        return "DIAMOND", TIER_COLORS["DIAMOND"]
    if score >= 750:
        return "PLATINUM", TIER_COLORS["PLATINUM"]
    if score >= 300:
        return "GOLD", TIER_COLORS["GOLD"]
    return "SILVER", TIER_COLORS["SILVER"]


def ability_icon(key: str, cx: float, cy: float, color: str) -> str:
    if key == "Q":
        return (
            f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{color}"/>'
            f'<path d="M {cx - 7},{cy - 7} A 10,10 0 0 0 {cx - 7},{cy + 7}" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<path d="M {cx + 7},{cy - 7} A 10,10 0 0 1 {cx + 7},{cy + 7}" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="13" fill="none" stroke="{color}" stroke-width="1" stroke-dasharray="3 3" opacity="0.65"/>'
        )
    if key == "E":
        return (
            f'<rect x="{cx - 12}" y="{cy - 10}" width="24" height="4.5" fill="{color}"/>'
            f'<rect x="{cx - 9}" y="{cy - 2}" width="18" height="4.5" fill="{color}" opacity="0.82"/>'
            f'<rect x="{cx - 6}" y="{cy + 6}" width="12" height="4.5" fill="{color}" opacity="0.62"/>'
        )
    if key == "C":
        return (
            f'<line x1="{cx - 9}" y1="{cy - 6}" x2="{cx + 9}" y2="{cy - 6}" stroke="{color}" stroke-width="1.5"/>'
            f'<line x1="{cx - 9}" y1="{cy - 6}" x2="{cx}" y2="{cy + 9}" stroke="{color}" stroke-width="1.5"/>'
            f'<line x1="{cx + 9}" y1="{cy - 6}" x2="{cx}" y2="{cy + 9}" stroke="{color}" stroke-width="1.5"/>'
            f'<circle cx="{cx - 9}" cy="{cy - 6}" r="3.5" fill="{color}"/>'
            f'<circle cx="{cx + 9}" cy="{cy - 6}" r="3.5" fill="{color}"/>'
            f'<circle cx="{cx}" cy="{cy + 9}" r="3.5" fill="{color}"/>'
        )
    return (
        f'<polygon points="{cx},{cy - 13} {cx + 11},{cy} {cx},{cy + 13} {cx - 11},{cy}" '
        f'fill="{color}" fill-opacity="0.18" stroke="{color}" stroke-width="2"/>'
        f'<polygon points="{cx},{cy - 5.5} {cx + 4.5},{cy} {cx},{cy + 5.5} {cx - 4.5},{cy}" fill="{color}"/>'
    )


def spike_graphic(cx: float, cy: float, accent: str, teal: str, is_light: bool = False) -> str:
    """Actual planted Valorant Spike render + wiki-accurate closing sphere & blast."""
    ring_col = "#0F1923" if is_light else "#ECE8E1"
    return f"""
  <g transform="translate({cx}, {cy})">
    <g transform="translate(0, 38) scale(1, 0.30)">
      <circle r="56" fill="none" stroke="{teal}" stroke-width="1.3" stroke-dasharray="5 5" opacity="0.5"/>
      <circle r="46" fill="none" stroke="{accent}" stroke-width="2.2" class="det-wave-1"/>
    </g>

    <ellipse cx="0" cy="36" rx="28" ry="8" fill="{teal}" opacity="0.22"/>
    <circle cy="-2" r="46" fill="none" stroke="{ring_col}" stroke-width="1.8" class="closing-sphere"/>

    <g class="spike-float">
      <image href="{spike_icon_uri()}" x="-32" y="-50" width="64" height="96" preserveAspectRatio="xMidYMid meet"/>
    </g>

    <circle cy="-2" r="44" fill="#0F1923" stroke="{accent}" stroke-width="2.2" class="blast-sphere"/>
  </g>
"""


# ---------------------------------------------------------------------------
# Data Fetching (ALL-TIME GitHub GraphQL + LeetCode GraphQL)
# ---------------------------------------------------------------------------


def http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 25) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_streaks_from_days(day_counts: dict[str, int]) -> tuple[int, int, int]:
    days = sorted(day_counts.items(), key=lambda x: x[0])
    total = sum(c for _, c in days)
    longest = 0
    run = 0
    for _, c in days:
        if c > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0

    current = 0
    today_str = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    idx = len(days) - 1
    if idx >= 0 and days[idx][0] == today_str and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        current += 1
        idx -= 1
    return current, longest, total


def fetch_github_data(username: str, token: str | None) -> dict[str, Any]:
    if not token:
        print("[warn] No GITHUB_TOKEN/METRICS_TOKEN found; using demo GitHub data.")
        return demo_github_data()

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "PranayD1807-Profile-Generator",
    }
    base_query = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
          totalCount
          nodes {
            name
            stargazerCount
            forkCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name color } }
            }
          }
        }
        contributionsCollection { contributionYears }
      }
    }"""
    try:
        base_res = http_post_json("https://api.github.com/graphql", {"query": base_query, "variables": {"login": username}}, headers)
        user = (base_res.get("data") or {}).get("user")
        if not user:
            return demo_github_data()

        years = sorted(set(user["contributionsCollection"].get("contributionYears") or [dt.datetime.now(dt.timezone.utc).year]))
        year_blocks = [
            f"""
            y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") {{
              totalCommitContributions
              restrictedContributionsCount
              totalPullRequestContributions
              totalIssueContributions
              contributionCalendar {{ weeks {{ contributionDays {{ date contributionCount }} }} }}
              commitContributionsByRepository(maxRepositories: 15) {{
                repository {{ name stargazerCount forkCount isPrivate primaryLanguage {{ name color }} }}
                contributions {{ totalCount }}
              }}
            }}"""
            for y in years
        ]
        at_res = http_post_json(
            "https://api.github.com/graphql",
            {"query": f'query($login: String!) {{ user(login: $login) {{ {"".join(year_blocks)} }} }}', "variables": {"login": username}},
            headers,
        )
        at_user = (at_res.get("data") or {}).get("user") or {}

        total_commits = total_prs = total_issues = 0
        day_counts: dict[str, int] = {}
        repo_agg: dict[str, dict[str, Any]] = {}

        for y in years:
            block = at_user.get(f"y{y}")
            if not block:
                continue
            total_commits += int(block["totalCommitContributions"]) + int(block["restrictedContributionsCount"])
            total_prs += int(block["totalPullRequestContributions"])
            total_issues += int(block["totalIssueContributions"])
            for w in block["contributionCalendar"]["weeks"]:
                for d in w.get("contributionDays", []):
                    day_counts[d["date"]] = max(day_counts.get(d["date"], 0), int(d["contributionCount"]))
            for item in block.get("commitContributionsByRepository", []):
                repo = item["repository"]
                if repo.get("isPrivate"):
                    continue
                rn = repo["name"]
                if rn not in repo_agg:
                    repo_agg[rn] = {
                        "name": rn,
                        "stars": repo["stargazerCount"],
                        "forks": repo["forkCount"],
                        "commits": 0,
                        "lang": (repo.get("primaryLanguage") or {}).get("name", "Code"),
                        "lang_color": (repo.get("primaryLanguage") or {}).get("color") or "#94A3B8",
                    }
                repo_agg[rn]["commits"] += int(item["contributions"]["totalCount"])

        cur_streak, long_streak, cal_total = compute_streaks_from_days(day_counts)
        repos_nodes = user["repositories"]["nodes"]
        total_stars = sum(r["stargazerCount"] for r in repos_nodes)
        lang_bytes: dict[str, int] = {}
        for r in repos_nodes:
            for edge in r.get("languages", {}).get("edges", []):
                ln = edge["node"]["name"]
                lang_bytes[ln] = lang_bytes.get(ln, 0) + int(edge["size"])

        top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:6]
        total_b = sum(b for _, b in top_langs) or 1
        langs = [{"name": n, "pct": round(s * 100.0 / total_b, 1), "color": LANG_COLORS.get(n, "#94A3B8")} for n, s in top_langs]

        return {
            "total_commits": total_commits,
            "total_stars": total_stars,
            "total_prs": total_prs,
            "total_issues": total_issues,
            "total_repos": int(user["repositories"]["totalCount"]),
            "followers": int(user["followers"]["totalCount"]),
            "cal_total": cal_total,
            "current_streak": cur_streak,
            "longest_streak": long_streak,
            "since_year": years[0],
            "langs": langs,
            "top_repos": sorted(repo_agg.values(), key=lambda r: r["commits"], reverse=True)[:4],
        }
    except Exception as exc:
        print(f"[warn] GitHub API failed ({exc}); using demo data.")
        return demo_github_data()


def demo_github_data() -> dict[str, Any]:
    return {
        "total_commits": 2184,
        "total_stars": 64,
        "total_prs": 142,
        "total_issues": 68,
        "total_repos": 28,
        "followers": 42,
        "cal_total": 2496,
        "current_streak": 12,
        "longest_streak": 64,
        "since_year": 2021,
        "langs": [
            {"name": "Kotlin", "pct": 34.2, "color": LANG_COLORS["Kotlin"]},
            {"name": "TypeScript", "pct": 24.8, "color": LANG_COLORS["TypeScript"]},
            {"name": "JavaScript", "pct": 16.5, "color": LANG_COLORS["JavaScript"]},
            {"name": "Dart", "pct": 11.4, "color": LANG_COLORS["Dart"]},
            {"name": "Python", "pct": 7.6, "color": LANG_COLORS["Python"]},
            {"name": "Go", "pct": 5.5, "color": LANG_COLORS["Go"]},
        ],
        "top_repos": [
            {"name": "Mellow-Tools", "stars": 18, "forks": 4, "commits": 384, "lang": "TypeScript", "lang_color": "#3B82F6"},
            {"name": "Poketwo-Helper", "stars": 24, "forks": 7, "commits": 295, "lang": "JavaScript", "lang_color": "#FACC15"},
            {"name": "Commit-Roaster", "stars": 12, "forks": 2, "commits": 142, "lang": "Go", "lang_color": "#22D3EE"},
            {"name": "PranayD1807", "stars": 6, "forks": 1, "commits": 88, "lang": "Python", "lang_color": "#60A5FA"},
        ],
    }


def fetch_leetcode_data(username: str, use_demo: bool = False) -> dict[str, Any]:
    if use_demo:
        return demo_leetcode_data()
    query = """
    query($username: String!) {
      allQuestionsCount { difficulty count }
      matchedUser(username: $username) {
        profile { ranking }
        submitStats { acSubmissionNum { difficulty count } }
      }
    }"""
    try:
        res = http_post_json(
            "https://leetcode.com/graphql",
            {"query": query, "variables": {"username": username}},
            {"Content-Type": "application/json", "Referer": f"https://leetcode.com/u/{username}/", "User-Agent": "Mozilla/5.0"},
        )
        data = res.get("data") or {}
        mu = data.get("matchedUser")
        if not mu:
            return demo_leetcode_data()
        totals = {x["difficulty"]: int(x["count"]) for x in data.get("allQuestionsCount", [])}
        solved = {x["difficulty"]: int(x["count"]) for x in mu["submitStats"]["acSubmissionNum"]}
        return {
            "username": username,
            "ranking": int(mu["profile"].get("ranking") or 0),
            "solved_all": solved.get("All", 0),
            "total_all": totals.get("All", 3300),
            "easy": solved.get("Easy", 0),
            "easy_total": totals.get("Easy", 830),
            "medium": solved.get("Medium", 0),
            "medium_total": totals.get("Medium", 1740),
            "hard": solved.get("Hard", 0),
            "hard_total": totals.get("Hard", 730),
        }
    except Exception:
        return demo_leetcode_data()


def demo_leetcode_data() -> dict[str, Any]:
    return {
        "username": LEETCODE_USERNAME,
        "ranking": 252376,
        "solved_all": 470,
        "total_all": 4156,
        "easy": 171,
        "easy_total": 983,
        "medium": 262,
        "medium_total": 2168,
        "hard": 37,
        "hard_total": 1005,
    }


# ---------------------------------------------------------------------------
# 1. HERO — Agent Select Dossier + Centered Vertical Agent Card
# ---------------------------------------------------------------------------


def gen_hero(t: dict[str, str], gh: dict[str, Any] | None = None) -> str:
    w, h = 840, 268
    mode = t["mode"]
    is_light = mode == "light"
    outer = chamfer_path(2, 2, w - 4, h - 4, cut=24)
    role_name, role_reason = compute_agent_role(gh) if gh else (AGENT_ROLE, "RELIABLE BUILDER")

    role_svg = []
    dur = len(ROLE_LINES) * 3.6
    for i, line in enumerate(ROLE_LINES):
        role_svg.append(
            f'<text x="48" y="176" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" '
            f'letter-spacing="1.4" fill="{t["teal"]}" opacity="0" '
            f'style="animation: roleCycle {dur:.1f}s linear {i * 3.6:.1f}s infinite;">{esc(line)}</text>'
        )

    cx, cy, cw, ch = 602, 20, 212, 228
    strip_w = 26
    inner_cx = cx + strip_w + (cw - strip_w) / 2
    inner_cy = cy + (ch - 44) / 2
    card_p = chamfer_path(cx, cy, cw, ch, cut=16)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(DISPLAY_NAME)}">
  <defs>
    <clipPath id="hero-clip-{mode}"><path d="{outer}"/></clipPath>
    <clipPath id="agent-clip-{mode}"><path d="{card_p}"/></clipPath>
    <linearGradient id="agentBg-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#252E38"/>
      <stop offset="55%" stop-color="#141A20"/>
      <stop offset="100%" stop-color="#2B1B20"/>
    </linearGradient>
    <style>
      @keyframes roleCycle {{
        0% {{ opacity: 0; transform: translateY(5px); }}
        6% {{ opacity: 1; transform: translateY(0); }}
        28% {{ opacity: 1; transform: translateY(0); }}
        33.3% {{ opacity: 0; transform: translateY(-5px); }}
        100% {{ opacity: 0; }}
      }}
      @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
      @keyframes scanBar {{ 0% {{ transform: translateY(-10px); opacity: 0; }} 20%, 80% {{ opacity: 0.7; }} 100% {{ transform: translateY(230px); opacity: 0; }} }}
      @keyframes sweep {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes float3d {{ 0%, 100% {{ transform: translateY(0px) scale(1); }} 50% {{ transform: translateY(-4px) scale(1.03); }} }}
      @keyframes spinY3d {{ 0%, 100% {{ transform: scaleX(1); }} 50% {{ transform: scaleX(0.32); }} }}
      .radar {{ transform-box: fill-box; transform-origin: center; animation: sweep 7s linear infinite; }}
      .sentinel-3d {{ transform-box: fill-box; transform-origin: center; animation: float3d 3.2s cubic-bezier(0.7, 0, 0.3, 1) infinite; }}
      .orbit-3d {{ transform-box: fill-box; transform-origin: center; animation: spinY3d 5s ease-in-out infinite; }}
    </style>
  </defs>

  <path d="{outer}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.4"/>
  <g clip-path="url(#hero-clip-{mode})">
    <text x="18" y="256" font-family="{FONT_SANS}" font-size="168" font-weight="900" letter-spacing="10" fill="none" stroke="{t['text']}" stroke-opacity="0.06" stroke-width="2">{esc(role_name)}</text>
    <rect x="0" y="0" width="8" height="{h}" fill="{t['accent']}"/>
    <polygon points="480,0 590,0 440,{h} 330,{h}" fill="{t['accent']}" opacity="{'0.04' if is_light else '0.06'}"/>
    <line x1="48" y1="62" x2="540" y2="62" stroke="{t['border_soft']}" stroke-width="1"/>
    <line x1="48" y1="216" x2="540" y2="216" stroke="{t['border_soft']}" stroke-width="1"/>
  </g>

  <circle cx="52" cy="40" r="4" fill="{t['green']}" style="animation: pulseDot 1.8s ease-in-out infinite;"/>
  <text x="64" y="44" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['accent']}">SOFTWARE ENGINEER  //  {esc(CALLSIGN)}</text>
  <text x="328" y="44" font-family="{FONT_MONO}" font-size="10" font-weight="600" letter-spacing="1.4" fill="{t['muted']}">ACTIVE · BUILDING</text>

  <path d="{DISPLAY_NAME_PATH}" fill="{t['text']}"/>
  <rect x="48" y="128" width="128" height="4" fill="{t['accent']}"/>
  <rect x="184" y="128" width="32" height="4" fill="{t['teal']}"/>
  <text x="48" y="150" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="2" fill="{t['muted']}">ANDROID &amp; FULL-STACK  ·  VIGOCARE</text>

  {"".join(role_svg)}

  <text x="48" y="240" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.6" fill="{t['muted']}">GITHUB.COM/{esc(GITHUB_USERNAME.upper())}</text>
  <text x="540" y="240" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="{t['teal']}">KOTLIN · ANDROID · NEXT.JS</text>

  <path d="{card_p}" fill="url(#agentBg-{mode})" stroke="{t['accent']}" stroke-width="1.6"/>
  <g clip-path="url(#agent-clip-{mode})">
    <g transform="translate({inner_cx}, {inner_cy})">
      <circle r="72" fill="none" stroke="{t['teal']}" stroke-width="0.9" opacity="0.24"/>
      <circle r="50" fill="none" stroke="{t['accent']}" stroke-width="1" stroke-dasharray="6 5" opacity="0.4"/>
      <path d="M 0,0 L 0,-72 A 72,72 0 0 1 51,-51 Z" fill="{t['teal']}" opacity="0.14" class="radar"/>
    </g>
    <rect x="{cx}" y="{cy}" width="{strip_w}" height="{ch}" fill="{t['accent']}"/>
    <text x="{cx + strip_w / 2}" y="{cy + ch / 2}" text-anchor="middle" dominant-baseline="central" transform="rotate(-90 {cx + strip_w / 2} {cy + ch / 2})" font-family="{FONT_MONO}" font-size="11" font-weight="900" letter-spacing="3.6" fill="#FFFFFF">{esc(CALLSIGN)} // {AGENT_NO}</text>

    <g transform="translate({inner_cx}, {inner_cy})">
      <!-- 3D Isometric Mastery orbital ring -->
      <g transform="scale(1, 0.42) translate(0, 44)">
        <circle r="44" fill="none" stroke="{t['gold']}" stroke-width="1.4" stroke-dasharray="8 6" class="orbit-3d" opacity="0.72"/>
      </g>
      <circle r="44" fill="{t['accent']}" opacity="0.08"/>
      <circle r="38" fill="none" stroke="{t['teal']}" stroke-width="1" opacity="0.48"/>
      <g class="sentinel-3d">
        <image href="{role_icon_uri(role_name)}" x="-30" y="-30" width="60" height="60" preserveAspectRatio="xMidYMid meet"/>
      </g>
    </g>

    <!-- Subtle badge (top right of Agent Card) -->
    <g transform="translate({cx + cw - 58}, {cy + 12})">
      <rect x="0" y="0" width="46" height="15" fill="{t['bg']}" stroke="{t['gold']}" stroke-width="1"/>
      <text x="23" y="10.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" font-weight="900" fill="{t['gold']}">VERIFIED</text>
    </g>

    <rect x="{cx + strip_w}" y="{cy}" width="{cw - strip_w}" height="2" fill="{t['teal']}" opacity="0.8" style="animation: scanBar 4.5s ease-in-out infinite;"/>

    <rect x="{cx + strip_w}" y="{cy + ch - 44}" width="{cw - strip_w}" height="44" fill="{t['bg']}" opacity="0.94"/>
    <text x="{inner_cx}" y="{cy + ch - 23}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="900" letter-spacing="2.2" fill="{t['text']}">{esc(CALLSIGN)}</text>
    <text x="{inner_cx}" y="{cy + ch - 9}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" letter-spacing="1.4" fill="{t['teal']}">{esc(role_name)}</text>
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# 2. ABILITIES — Spacious 2-row HUD
# ---------------------------------------------------------------------------


def gen_abilities(t: dict[str, str]) -> str:
    w, h = 840, 272
    card_w, card_h = 408, 108
    gap_x, gap_y = 20, 16
    start_x, start_y = 2, 36
    slots = []

    ability_colors = {
        "Q": t["teal"],
        "E": t["accent"],
        "C": "#A78BFA" if t["mode"] == "dark" else "#7C3AED",
        "X": t["gold"],
    }
    ability_charges = {"Q": 2, "E": 1, "C": 3, "X": 7}

    for i, ab in enumerate(ABILITIES):
        is_ult = ab["key"] == "X"
        ci, ri = i % 2, i // 2
        x = start_x + ci * (card_w + gap_x)
        y = start_y + ri * (card_h + gap_y)
        accent = ability_colors[ab["key"]]
        n_bars = ability_charges[ab["key"]]
        cp = chamfer_path(x, y, card_w, card_h, cut=12)
        kp = chamfer_path(x + 16, y + 16, 30, 26, cut=5)
        bar_w = 56 if n_bars == 1 else (36 if n_bars == 2 else (28 if n_bars == 3 else 16))
        bar_gap = 6
        pips_svg = "".join(
            f'<rect x="{x + 16 + p_i * (bar_w + bar_gap)}" y="{y + card_h - 15}" width="{bar_w}" height="4" fill="{accent}" '
            f'opacity="{"0.25" if is_ult else "0.9"}" '
            f'style="animation: ultPip {2.6 if is_ult else 3.2:.1f}s ease-in-out {p_i * 0.18:.2f}s infinite;"/>'
            for p_i in range(n_bars)
        )

        icon_cls = ' class="ult-pulse"' if is_ult else ""
        slots.append(
            f'<g style="animation: abFade 0.35s cubic-bezier(0.16, 1, 0.3, 1) {i * 0.07:.2f}s both;">'
            f'<path d="{cp}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<rect x="{x}" y="{y}" width="{card_w - 12}" height="3" fill="{accent}" opacity="0.9"/>'
            f'<path d="{kp}" fill="{t["key_bg"]}"/>'
            f'<text x="{x + 31}" y="{y + 33}" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="900" fill="{t["key_text"]}">{esc(ab["key"])}</text>'
            f'<text x="{x + 58}" y="{y + 26}" font-family="{FONT_MONO}" font-size="9" font-weight="800" letter-spacing="1.2" fill="{accent}">{esc(ab["type"])}  ·  {esc(ab["tag"])}</text>'
            f'<text x="{x + 58}" y="{y + 45}" font-family="{FONT_SANS}" font-size="15.5" font-weight="900" letter-spacing="0.4" fill="{t["text"]}">{esc(ab["name"])}</text>'
            f'<g{icon_cls}>{ability_icon(ab["key"], x + card_w - 34, y + 34, accent)}</g>'
            f'<text x="{x + 16}" y="{y + 72}" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">{esc(ab["desc"])}</text>'
            f'{pips_svg}'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Agent Abilities HUD">
  <defs>
    <style>
      @keyframes abFade {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
      @keyframes ultPip {{ 0%, 100% {{ opacity: 0.25; }} 40%, 70% {{ opacity: 1; }} }}
      @keyframes ultPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.5; }} }}
      .ult-pulse {{ animation: ultPulse 2.2s ease-in-out infinite; }}
    </style>
  </defs>
  <text x="4" y="18" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="2" fill="{t['accent']}">// CORE SKILLS · LOADOUT</text>
  <line x1="188" y1="14" x2="730" y2="14" stroke="{t['border']}" stroke-width="1" stroke-dasharray="4 4"/>
  <text x="836" y="18" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.4" fill="{t['muted']}">Q · E · C · X</text>
  {"".join(slots)}
</svg>"""


# ---------------------------------------------------------------------------
# 3. SOCIAL PILLS
# ---------------------------------------------------------------------------


def gen_social_pill(label: str, sub: str, accent: str, t: dict[str, str]) -> str:
    w = max(142, len(label) * 9 + 50)
    h = 34
    outer = chamfer_path(1, 1, w - 2, h - 2, cut=7)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <defs>
    <style>@keyframes chevPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} }}</style>
  </defs>
  <path d="{outer}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="4" height="{h - 8}" fill="{accent}"/>
  <polygon points="16,12 22,17 16,22" fill="{accent}" style="animation: chevPulse 2.6s ease-in-out infinite;"/>
  <text x="31" y="21" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" letter-spacing="1.2" fill="{t['text']}">{esc(label)}</text>
  <text x="{w - 12}" y="21" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">{esc(sub)}</text>
</svg>"""


# ---------------------------------------------------------------------------
# 4. STATS — Scoreboard Rows + Planted SPIKE Panel
# ---------------------------------------------------------------------------


def gen_stats(gh: dict[str, Any], t: dict[str, str]) -> str:
    """Unified Career card: exact equilateral Rank Triangle + horizontal Spike panel + horizontal rank-sorted Timeline."""
    w, h = 840, 404
    mode = t["mode"]
    since = gh.get("since_year", 2021)
    years_active = max(1, dt.datetime.now(dt.timezone.utc).year - int(since))
    stats_list = compute_stat_tiers(gh)
    overall_name, overall_col = compute_rank_from_stats(stats_list)
    stats_list.sort(key=lambda x: (TIER_ORDER.get(x[3], 0), x[1]), reverse=False)

    # Top-left: Mathematically exact EQUILATERAL triangle (side = 200, height = 173.2)
    frame_outer = "#475569" if mode == "dark" else "#94A3B8"
    frame_inner = "#16202C" if mode == "dark" else "#E2E8F0"
    wing_col = "#CBD5E1" if mode == "dark" else "#334155"
    tcx, ty = 160.0, 68.0
    side = 200.0
    th_eq = side * math.sqrt(3) / 2.0  # 173.205
    tri_outer = f"{tcx:.1f},{ty:.1f} {tcx + side / 2:.1f},{ty + th_eq:.1f} {tcx - side / 2:.1f},{ty + th_eq:.1f}"

    # Inset equilateral triangle (uniform 10px margin)
    s_in = side - 22.0
    th_in = s_in * math.sqrt(3) / 2.0
    in_cy = ty + th_eq * (2.0 / 3.0)
    tri_inner = f"{tcx:.1f},{in_cy - th_in * (2.0 / 3.0):.1f} {tcx + s_in / 2:.1f},{in_cy + th_in / 3.0:.1f} {tcx - s_in / 2:.1f},{in_cy + th_in / 3.0:.1f}"

    # Exact outward normals of the 60-degree equilateral edges
    nx_l, ny_l = -math.sqrt(3) / 2.0, -0.5

    def lp(u: float, off: float = 12.0) -> tuple[float, float]:
        return (tcx - (side / 2) * u) + nx_l * off, (ty + th_eq * u) + ny_l * off

    def rp(u: float, off: float = 12.0) -> tuple[float, float]:
        bx, by = lp(u, off)
        return 2 * tcx - bx, by

    l1, l2, lmid = lp(0.26), lp(0.74), lp(0.50)
    r1, r2, rmid = rp(0.26), rp(0.74), rp(0.50)

    # Top-right: Wide horizontal Coding Streak Spike panel
    sx, sy, sw, sh = 318, 72, 518, 170
    sp = chamfer_path(sx, sy, sw, sh, cut=16)
    streak_ratio = min(1.0, gh["current_streak"] / max(gh["longest_streak"], 1)) if gh["longest_streak"] > 0 else 0.0
    streak_bar_w = 276

    # Build the 9 glossy colored mini-triangles (no longer drawn; kept clean inside ActRank_lvl5 border)
    desc_tiers = sorted(stats_list, key=lambda x: (TIER_ORDER.get(x[3], 0), x[1]), reverse=True)
    bx, by, bs = tcx - 94.0, 56.0, 188.0
    mtw, mth = 40.0, 34.0
    mhalf = mtw / 2.0
    mini_up = [
        (tcx, 102.0),
        (tcx - mhalf, 102.0 + mth),
        (tcx + mhalf, 102.0 + mth),
        (tcx - mtw, 102.0 + 2 * mth),
        (tcx, 102.0 + 2 * mth),
        (tcx + mtw, 102.0 + 2 * mth),
    ]
    mini_inv = [
        (tcx, 102.0 + mth),
        (tcx - mhalf, 102.0 + 2 * mth),
        (tcx + mhalf, 102.0 + 2 * mth),
    ]
    mini_tris = []
    for idx, (mx, my) in enumerate(mini_up):
        col = desc_tiers[idx][4]
        mini_tris.append(
            f'<polygon points="{mx:.1f},{my:.1f} {mx + mhalf:.1f},{my + mth:.1f} {mx - mhalf:.1f},{my + mth:.1f}" '
            f'fill="{col}" fill-opacity="0.88" stroke="#0B1218" stroke-width="1.4"/>'
            f'<polygon points="{mx:.1f},{my + 1:.1f} {mx:.1f},{my + mth - 1:.1f} {mx - mhalf + 2:.1f},{my + mth - 1:.1f}" fill="#FFFFFF" opacity="0.22"/>'
        )
    for idx, (mx, my) in enumerate(mini_inv):
        col = desc_tiers[6 + idx][4]
        mini_tris.append(
            f'<polygon points="{mx - mhalf:.1f},{my:.1f} {mx + mhalf:.1f},{my:.1f} {mx:.1f},{my + mth:.1f}" '
            f'fill="{col}" fill-opacity="0.76" stroke="#0B1218" stroke-width="1.4"/>'
            f'<polygon points="{mx - mhalf + 2:.1f},{my + 1:.1f} {mx:.1f},{my + 1:.1f} {mx:.1f},{my + mth - 2:.1f}" fill="#FFFFFF" opacity="0.16"/>'
        )

    # Bottom: Full-width Horizontal Rank-Sorted Timeline (9 evenly spaced nodes)
    tl_y = 342
    tl_x0, tl_x1 = 48.0, 792.0
    step = (tl_x1 - tl_x0) / (len(stats_list) - 1)
    tl_connectors = []
    tl_nodes = []
    for i, (label, _raw, disp, tier_name, color) in enumerate(stats_list):
        nx = tl_x0 + i * step
        if i < len(stats_list) - 1:
            nx_next = tl_x0 + (i + 1) * step
            tl_connectors.append(
                f'<line x1="{nx + 18:.1f}" y1="{tl_y}" x2="{nx_next - 18:.1f}" y2="{tl_y}" stroke="{t["border"]}" stroke-width="2"/>'
            )
        tl_nodes.append(
            f'<g style="animation: tlNode 0.45s ease-out {i * 0.06:.2f}s both;">'
            f'<text x="{nx:.1f}" y="{tl_y - 24}" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" font-weight="900" fill="{t["text"]}">{esc(disp)}</text>'
            f'<image href="{rank_icon_uri(tier_name)}" x="{nx - 14:.1f}" y="{tl_y - 14}" width="28" height="28" preserveAspectRatio="xMidYMid meet"/>'
            f'<text x="{nx:.1f}" y="{tl_y + 29}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="800" letter-spacing="0.6" fill="{t["text"]}">{esc(label)}</text>'
            f'<text x="{nx:.1f}" y="{tl_y + 41}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.2" font-weight="800" letter-spacing="0.6" fill="{color}">{esc(tier_name)}</text>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Career Rank Triangle and Horizontal Timeline">
  <defs>
    <style>
      @keyframes tlNode {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
      @keyframes triPulse {{ 0%, 100% {{ stroke-opacity: 0.55; }} 50% {{ stroke-opacity: 1; }} }}
      @keyframes haloBreathe {{ 0%, 100% {{ opacity: 0.10; transform: scale(0.95); }} 50% {{ opacity: 0.25; transform: scale(1.07); }} }}
      @keyframes spikeFloat {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes detWave1 {{
        0%, 20% {{ transform: scale(0.45); opacity: 0.25; }}
        30% {{ transform: scale(0.95); opacity: 0.85; }}
        42%, 52% {{ transform: scale(0.5); opacity: 0.35; }}
        58% {{ transform: scale(1.1); opacity: 0.95; }}
        64% {{ transform: scale(0.6); opacity: 0.5; }}
        72%, 100% {{ transform: scale(1.55); opacity: 0; }}
      }}
      @keyframes closingSphere {{
        0%, 44% {{ transform: scale(1.25); opacity: 0; }}
        50% {{ opacity: 0.75; }}
        68% {{ transform: scale(0.28); opacity: 0.95; }}
        70%, 100% {{ opacity: 0; }}
      }}
      @keyframes blastSphere {{
        0%, 68% {{ transform: scale(0.1); opacity: 0; }}
        74% {{ transform: scale(1.08); opacity: 0.72; }}
        86% {{ transform: scale(1.22); opacity: 0; }}
        100% {{ opacity: 0; }}
      }}
      .tier-halo {{ transform-box: fill-box; transform-origin: center; animation: haloBreathe 2.6s cubic-bezier(0.7, 0, 0.3, 1) infinite; }}
      .tri-rim {{ animation: triPulse 3s ease-in-out infinite; }}
      .spike-float {{ transform-box: fill-box; transform-origin: center; animation: spikeFloat 3s ease-in-out infinite; }}
      .det-wave-1 {{ transform-box: fill-box; transform-origin: center; animation: detWave1 6s ease-out infinite; }}
      .closing-sphere {{ transform-box: fill-box; transform-origin: center; animation: closingSphere 6s ease-in infinite; }}
      .blast-sphere {{ transform-box: fill-box; transform-origin: center; animation: blastSphere 6s ease-out infinite; }}
    </style>
  </defs>

  <text x="2" y="25" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" letter-spacing="2" fill="{t['accent']}">// CAREER STATS &amp; MILESTONES</text>
  <text x="2" y="41" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">ALL-TIME SINCE {since}  ·  INCL. PRIVATE CONTRIBUTIONS</text>
  <line x1="2" y1="51" x2="836" y2="51" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="2" y="50" width="60" height="2.5" fill="{t['accent']}"/>
  <rect x="776" y="50" width="60" height="2.5" fill="{overall_col}"/>

  <!-- Left: Official Valorant Act-Rank Level 5 border + clean centered crest -->
  <g>
    <image href="{act_rank_border_uri()}" x="{bx:.1f}" y="{by:.1f}" width="{bs:.1f}" height="{bs:.1f}" preserveAspectRatio="xMidYMid meet"/>
    <image href="{rank_icon_uri(overall_name)}" x="{tcx - 29:.1f}" y="{by + bs * 0.565 - 29:.1f}" width="58" height="58" preserveAspectRatio="xMidYMid meet" class="tri-rim"/>
    <text x="{tcx:.1f}" y="261" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" font-weight="900" letter-spacing="2" fill="{overall_col}">{esc(overall_name)}</text>
    <text x="{tcx:.1f}" y="274" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.2" font-weight="700" letter-spacing="1.4" fill="{t['muted']}">OVERALL TIER</text>
  </g>

  <!-- Right: Wide Horizontal Coding Streak Spike panel -->
  <path d="{sp}" fill="{t['surface']}" stroke="{t['accent']}" stroke-width="1.5"/>
  <text x="{sx + 24}" y="{sy + 26}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.8" fill="{t['accent']}">CODING STREAK</text>
  <text x="{sx + sw - 22}" y="{sy + 26}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.2" fill="{t['teal'] if gh['current_streak'] > 0 else t['muted']}">{'ACTIVE' if gh['current_streak'] > 0 else 'STANDBY'}</text>
  {spike_graphic(sx + 106, sy + 94, t['accent'], t['teal'], is_light=(t['mode'] == 'light'))}

  <line x1="{sx + 206}" y1="{sy + 42}" x2="{sx + 206}" y2="{sy + sh - 22}" stroke="{t['border']}" stroke-width="1"/>
  <text x="{sx + 228}" y="{sy + 86}" font-family="{FONT_SANS}" font-size="42" font-weight="900" fill="{t['text']}">{gh['current_streak']}d</text>
  <text x="{sx + 308}" y="{sy + 72}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.4" fill="{t['accent']}">CURRENT STREAK</text>
  <text x="{sx + 308}" y="{sy + 88}" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t['muted']}">BEST: {gh['longest_streak']} DAYS  ·  {years_active} YRS</text>

  <rect x="{sx + 228}" y="{sy + 114}" width="{streak_bar_w}" height="4" fill="{t['bar_track']}"/>
  <rect x="{sx + 228}" y="{sy + 114}" width="{streak_bar_w * streak_ratio:.1f}" height="4" fill="{t['teal']}"/>
  <line x1="{sx + 228 + streak_bar_w / 2}" y1="{sy + 110}" x2="{sx + 228 + streak_bar_w / 2}" y2="{sy + 122}" stroke="{t['text']}" stroke-width="1.4"/>
  <text x="{sx + 228}" y="{sy + 136}" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{t['muted']}">0d</text>
  <text x="{sx + 228 + streak_bar_w / 2}" y="{sy + 136}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{t['muted']}">50% CHECKPOINT</text>
  <text x="{sx + 228 + streak_bar_w}" y="{sy + 136}" text-anchor="end" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{t['muted']}">{gh['longest_streak']}d</text>

  <!-- Bottom: Full-width Horizontal Rank-Sorted Timeline (transparent icons, segmented connectors) -->
  <line x1="2" y1="288" x2="836" y2="288" stroke="{t['border_soft']}" stroke-width="1"/>
  {"".join(tl_connectors)}
  {"".join(tl_nodes)}
</svg>"""

def gen_langs(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 196
    langs = gh["langs"][:6]

    bar_x, bar_y, bar_w = 20, 56, w - 40
    segs = []
    cur_x = bar_x
    for i, lg in enumerate(langs):
        sw = max(6.0, (lg["pct"] / 100.0) * bar_w)
        if i == len(langs) - 1:
            sw = max(6.0, bar_x + bar_w - cur_x)
        segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{max(3.0, sw - 2):.1f}" height="10" fill="{lg["color"]}" '
            f'style="animation: xpPop 0.4s ease-out {i * 0.08:.2f}s both;"/>'
        )
        cur_x += sw

    # Spacious 2-column language breakdown inside 840px
    rows = []
    for i, lg in enumerate(langs):
        ci = i // 3
        ri = i % 3
        ox = 20 + ci * 412
        ry = 104 + ri * 32
        fw = max(8.0, (lg["pct"] / 100.0) * 190)
        rows.append(
            f'<rect x="{ox}" y="{ry - 12}" width="26" height="16" fill="{t["key_bg"]}" stroke="{lg["color"]}" stroke-width="1"/>'
            f'<text x="{ox + 13}" y="{ry - 1}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="900" fill="{lg["color"]}">#{i + 1}</text>'
            f'<text x="{ox + 36}" y="{ry}" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["text"]}">{esc(lg["name"])}</text>'
            f'<rect x="{ox + 142}" y="{ry - 8}" width="190" height="7" fill="{t["bar_track"]}"/>'
            f'<rect x="{ox + 142}" y="{ry - 8}" width="{fw:.1f}" height="7" fill="{lg["color"]}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: lgBar 0.9s ease-out {i * 0.1:.2f}s both;"/>'
            f'<text x="{ox + 388}" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="{t["text"]}">{lg["pct"]:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top Languages">
  <defs>
    <style>
      @keyframes lgBar {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
      @keyframes xpPop {{ from {{ opacity: 0; transform: scaleY(0.2); }} to {{ opacity: 1; transform: scaleY(1); }} }}
      @keyframes langGlow {{ 0%, 100% {{ opacity: 0.65; }} 50% {{ opacity: 1; }} }}
      @keyframes barSheen {{ 0% {{ transform: translateX(-140px); opacity: 0; }} 25%, 75% {{ opacity: 0.25; }} 100% {{ transform: translateX({w + 80}px); opacity: 0; }} }}
    </style>
    <clipPath id="lg-clip-{t['mode']}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10"/></clipPath>
  </defs>
  <polygon points="0,0 {w - 20},0 {w},20 {w},42 0,42" fill="{t['header_bg']}"/>
  <rect x="0" y="39" width="110" height="3" fill="{t['gold']}" style="animation: langGlow 2.8s ease-in-out infinite;"/>
  <text x="20" y="26" font-family="{FONT_MONO}" font-size="11" font-weight="900" letter-spacing="1.8" fill="{t['text']}">TOP LANGUAGES</text>
  <text x="{w - 24}" y="26" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.2" fill="{t['gold']}">BY CODEBASE % ACROSS OWNED REPOS</text>

  <rect x="0" y="42" width="{w}" height="{h - 42}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1"/>
  {"".join(segs)}
  <g clip-path="url(#lg-clip-{t['mode']})">
    <rect x="0" y="{bar_y}" width="110" height="10" fill="#FFFFFF" style="animation: barSheen 5.5s ease-in-out infinite;"/>
  </g>
  {"".join(rows)}
</svg>"""


# ---------------------------------------------------------------------------
# 6. TROPHIES — Tessellated Valorant Act-Rank Triangle Pyramid (412x276)
# ---------------------------------------------------------------------------


def gen_trophies(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 404

    def tier(val: int, th: tuple[int, int, int, int]) -> tuple[str, str]:
        if val >= th[3]:
            return "RADIANT", t["gold"]
        if val >= th[2]:
            return "IMMORTAL", t["accent"]
        if val >= th[1]:
            return "DIAMOND", t["teal"]
        if val >= th[0]:
            return "SILVER", t["silver"]
        return "BRONZE", t["bronze"]

    badges = [
        ("COMMITS", fmt_num(gh["total_commits"]), *tier(gh["total_commits"], (250, 750, 1500, 3000))),
        ("STARS", fmt_num(gh["total_stars"]), *tier(gh["total_stars"], (10, 30, 75, 200))),
        ("PULL REQ", fmt_num(gh["total_prs"]), *tier(gh["total_prs"], (20, 50, 120, 250))),
        ("REPOS", fmt_num(gh["total_repos"]), *tier(gh["total_repos"], (5, 15, 30, 50))),
        ("STREAK", f"{gh['longest_streak']}d", *tier(gh["longest_streak"], (10, 30, 60, 120))),
        ("FOLLOW", fmt_num(gh["followers"]), *tier(gh["followers"], (10, 25, 75, 200))),
    ]

    years_active = max(1, dt.datetime.now(dt.timezone.utc).year - int(gh.get("since_year", 2021)))
    inv_badges = [
        ("TOTAL", fmt_num(gh["cal_total"]), *tier(gh["cal_total"], (300, 900, 1800, 3500))),
        ("ISSUES", fmt_num(gh["total_issues"]), *tier(gh["total_issues"], (10, 25, 60, 120))),
        ("YEARS", f"{years_active}y", *tier(years_active, (1, 3, 5, 8))),
    ]

    mode = t["mode"]
    overall_name, overall_col = compute_rank(gh["total_commits"], gh["total_stars"], gh["total_prs"], gh["longest_streak"])
    frame_outer = "#475569" if mode == "dark" else "#94A3B8"
    frame_inner = "#1E293B" if mode == "dark" else "#CBD5E1"
    wing_col = "#CBD5E1" if mode == "dark" else "#334155"

    def inset_tri(pts: list[tuple[float, float]], shrink: float = 0.93) -> str:
        mx = sum(p[0] for p in pts) / 3.0
        my = sum(p[1] for p in pts) / 3.0
        return " ".join(f"{mx + (p[0] - mx) * shrink:.1f},{my + (p[1] - my) * shrink:.1f}" for p in pts)

    def tier_fill(tier_name: str) -> str:
        if mode == "dark":
            return {
                "RADIANT": "#3A2F16",
                "IMMORTAL": "#3A1720",
                "DIAMOND": "#261B3B",
                "SILVER": "#1F2933",
                "BRONZE": "#332219",
            }.get(tier_name, "#1F2933")
        return {
            "RADIANT": "#FEF3C7",
            "IMMORTAL": "#FEE2E2",
            "DIAMOND": "#EDE9FE",
            "SILVER": "#E2E8F0",
            "BRONZE": "#FFEDD5",
        }.get(tier_name, "#E2E8F0")

    # Large, super readable Act-Rank pyramid centered at x=420
    cx0, top_y = 420.0, 56.0
    tw, th = 148.0, 92.0
    half = tw / 2.0  # 74.0
    positions = [
        (cx0, top_y),
        (cx0 - half, top_y + th),
        (cx0 + half, top_y + th),
        (cx0 - tw, top_y + 2 * th),
        (cx0, top_y + 2 * th),
        (cx0 + tw, top_y + 2 * th),
    ]
    inv_coords = [
        (cx0, top_y + th),
        (cx0 - half, top_y + 2 * th),
        (cx0 + half, top_y + 2 * th),
    ]

    # Outer bevel triangle frame wrapping (420, 56), (642, 332), (198, 332)
    outer_pts = "420,40 658,340 182,340"
    inner_pts = "420,48 649,335 191,335"

    slope_len = math.hypot(238.0, 300.0)
    nx_l, ny_l = -300.0 / slope_len, -238.0 / slope_len

    def l_pt(u: float, off: float = 16.0) -> tuple[float, float]:
        return 420.0 + (182.0 - 420.0) * u + nx_l * off, 40.0 + (340.0 - 40.0) * u + ny_l * off

    def r_pt(u: float, off: float = 16.0) -> tuple[float, float]:
        bx, by = l_pt(u, off)
        return 840.0 - bx, by

    l1, l2, lmid = l_pt(0.28), l_pt(0.72), l_pt(0.50)
    r1, r2, rmid = r_pt(0.28), r_pt(0.72), r_pt(0.50)
    l_in1, l_in2 = l_pt(0.26, 8.0), l_pt(0.74, 8.0)
    r_in1, r_in2 = r_pt(0.26, 8.0), r_pt(0.74, 8.0)

    tri_elements = []
    for (label, val, tier_name, color), (cx, ty) in zip(badges, positions):
        raw = [(cx, ty), (cx + half, ty + th), (cx - half, ty + th)]
        poly = inset_tri(raw, 0.93)
        left_face = inset_tri([(cx, ty), (cx, ty + th), (cx - half, ty + th)], 0.93)
        r_uri = rank_icon_uri(tier_name)
        tri_elements.append(
            f'<polygon points="{poly}" fill="{tier_fill(tier_name)}" stroke="{color}" stroke-width="1.2" stroke-opacity="0.72"/>'
            f'<polygon points="{left_face}" fill="#FFFFFF" opacity="{"0.06" if mode == "dark" else "0.35"}"/>'
            f'<image href="{r_uri}" x="{cx - 15}" y="{ty + 20}" width="30" height="30" preserveAspectRatio="xMidYMid meet"/>'
            f'<text x="{cx}" y="{ty + 67}" text-anchor="middle" font-family="{FONT_SANS}" font-size="15.5" font-weight="900" fill="{t["text"]}">{esc(val)}</text>'
            f'<text x="{cx}" y="{ty + 81}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="800" letter-spacing="0.8" fill="{t["text"]}" opacity="0.85">{esc(label)}</text>'
        )

    for (label, val, tier_name, color), (ix, iy) in zip(inv_badges, inv_coords):
        raw = [(ix - half, iy), (ix + half, iy), (ix, iy + th)]
        poly = inset_tri(raw, 0.93)
        left_face = inset_tri([(ix - half, iy), (ix, iy), (ix, iy + th)], 0.93)
        r_uri = rank_icon_uri(tier_name)
        tri_elements.append(
            f'<polygon points="{poly}" fill="{tier_fill(tier_name)}" stroke="{color}" stroke-width="1.2" stroke-opacity="0.72"/>'
            f'<polygon points="{left_face}" fill="#FFFFFF" opacity="{"0.05" if mode == "dark" else "0.28"}"/>'
            f'<image href="{r_uri}" x="{ix - 13}" y="{iy + 8}" width="26" height="26" preserveAspectRatio="xMidYMid meet"/>'
            f'<text x="{ix}" y="{iy + 49}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="900" fill="{t["text"]}">{esc(val)}</text>'
            f'<text x="{ix}" y="{iy + 61}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" font-weight="800" letter-spacing="0.6" fill="{t["text"]}" opacity="0.85">{esc(label)}</text>'
        )

    # Compact tier color legend in bottom-left corner
    legend_items = [("RADIANT", t["gold"]), ("IMMORTAL", t["accent"]), ("DIAMOND", t["teal"]), ("SILVER", t["silver"])]
    legend_svg = "".join(
        f'<rect x="24" y="{264 + i * 20}" width="10" height="10" fill="{col}"/>'
        f'<text x="42" y="{273 + i * 20}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.8" fill="{t["muted"]}">{name}</text>'
        for i, (name, col) in enumerate(legend_items)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Act Rank Milestones">
  <rect x="0" y="0" width="{w}" height="{h}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="24" y="28" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="2" fill="{t['accent']}">// MILESTONES</text>
  <text x="{w - 24}" y="28" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">ALL-TIME · INCL. PRIVATE</text>

  <line x1="420" y1="26" x2="420" y2="38" stroke="{wing_col}" stroke-width="2" opacity="0.7"/>
  <polygon points="{outer_pts}" fill="{frame_inner}" stroke="{frame_outer}" stroke-width="2"/>
  <polygon points="{inner_pts}" fill="{t['bg']}" stroke="{overall_col}" stroke-width="1" stroke-opacity="0.5"/>

  <polyline points="{l_in1[0]:.1f},{l_in1[1]:.1f} {l1[0]:.1f},{l1[1]:.1f} {l2[0]:.1f},{l2[1]:.1f} {l_in2[0]:.1f},{l_in2[1]:.1f}" fill="none" stroke="{wing_col}" stroke-width="2.2" opacity="0.82"/>
  <polyline points="{r_in1[0]:.1f},{r_in1[1]:.1f} {r1[0]:.1f},{r1[1]:.1f} {r2[0]:.1f},{r2[1]:.1f} {r_in2[0]:.1f},{r_in2[1]:.1f}" fill="none" stroke="{wing_col}" stroke-width="2.2" opacity="0.82"/>
  <polygon points="{lmid[0]:.1f},{lmid[1] - 5:.1f} {lmid[0] + 5:.1f},{lmid[1]:.1f} {lmid[0]:.1f},{lmid[1] + 5:.1f} {lmid[0] - 5:.1f},{lmid[1]:.1f}" fill="{overall_col}"/>
  <polygon points="{rmid[0]:.1f},{rmid[1] - 5:.1f} {rmid[0] + 5:.1f},{rmid[1]:.1f} {rmid[0]:.1f},{rmid[1] + 5:.1f} {rmid[0] - 5:.1f},{rmid[1]:.1f}" fill="{overall_col}"/>

  {legend_svg}
  {"".join(tri_elements)}

  <polyline points="356,343 366,350 474,350 484,343" fill="none" stroke="{wing_col}" stroke-width="2" opacity="0.8"/>
  <text x="420" y="370" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="900" letter-spacing="2.8" fill="{overall_col}">{esc(overall_name)}</text>
</svg>"""


# ---------------------------------------------------------------------------
# 7. REPOS — Clean Ranked Leaderboard List (NO 2x2 grid!)
# ---------------------------------------------------------------------------


def gen_repos(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 248
    repos = gh["top_repos"][:4] or demo_github_data()["top_repos"]
    sites = ["#1", "#2", "#3", "#4"]
    max_c = max((r["commits"] for r in repos), default=1) or 1
    rows = []

    for i, r in enumerate(repos):
        ry = 48 + i * 48
        site_col = t["accent"] if i == 0 else t["teal"]
        bar_w = max(40.0, (r["commits"] / max_c) * 260)
        name = r["name"] if len(r["name"]) <= 28 else r["name"][:26] + ".."
        dot_style = f' style="animation: dotPulse 2.8s ease-in-out {i * 0.45:.2f}s infinite;"'
        rows.append(
            f'<g style="animation: repoSlide 0.55s ease-out {i * 0.1:.2f}s both;">'
            f'<rect x="4" y="{ry}" width="{w - 8}" height="40" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="4" y="{ry}" width="4" height="40" fill="{r["lang_color"]}"/>'
            f'<circle cx="30" cy="{ry + 20}" r="11" fill="{t["key_bg"]}" stroke="{site_col}" stroke-width="1.4"{dot_style}/>'
            f'<text x="30" y="{ry + 24}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="900" fill="{site_col}">{sites[i]}</text>'
            f'<text x="54" y="{ry + 24}" font-family="{FONT_MONO}" font-size="13.5" font-weight="800" fill="{t["text"]}">{esc(name)}</text>'
            f'<text x="300" y="{ry + 24}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t["muted"]}">● {esc(r["lang"])}</text>'
            f'<text x="415" y="{ry + 24}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["muted"]}">★ {r["stars"]}   ⑂ {r["forks"]}</text>'
            f'<rect x="500" y="{ry + 17}" width="210" height="6" fill="{t["bar_track"]}"/>'
            f'<rect x="500" y="{ry + 17}" width="{bar_w * (210.0 / 260.0):.1f}" height="6" fill="{r["lang_color"]}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: lbBar 1s ease-out {i * 0.1:.2f}s both;"/>'
            f'<text x="{w - 18}" y="{ry + 24}" text-anchor="end" font-family="{FONT_SANS}" font-size="15" font-weight="900" fill="{site_col}">{r["commits"]} <tspan font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t["muted"]}">COMMITS</tspan></text>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top Contributed Repositories">
  <defs>
    <style>
      @keyframes lbBar {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
      @keyframes repoSlide {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: translateX(0); }} }}
      @keyframes dotPulse {{ 0%, 100% {{ stroke-opacity: 1; }} 50% {{ stroke-opacity: 0.4; }} }}
    </style>
  </defs>
  <text x="4" y="20" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="2" fill="{t['accent']}">// TOP REPOSITORIES</text>
  <text x="{w - 4}" y="20" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">BY ALL-TIME COMMITS</text>
  <line x1="4" y1="30" x2="{w - 4}" y2="30" stroke="{t['border']}" stroke-width="1" stroke-dasharray="4 4"/>
  {"".join(rows)}
</svg>"""


# ---------------------------------------------------------------------------
# 8. LEETCODE — Compact Vertical Target Card (412x232, restored)
# ---------------------------------------------------------------------------


def gen_leetcode(lc: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 232
    total_pct = lc["solved_all"] / max(lc["total_all"], 1)
    circ = 2 * math.pi * 46
    offset = circ * (1.0 - min(1.0, max(0.05, total_pct)))
    rank_suffix = f" · #{fmt_num(lc['ranking'])}" if lc["ranking"] > 0 else ""

    bars = [
        ("EASY", lc["easy"], lc["easy_total"], t["green"]),
        ("MEDIUM", lc["medium"], lc["medium_total"], t["amber"]),
        ("HARD", lc["hard"], lc["hard_total"], t["red_bar"]),
    ]
    bar_svgs = []
    for i, (label, solved, total, col) in enumerate(bars):
        by = 92 + i * 44
        bw = 200
        fw = max(6.0, (solved / max(total, 1)) * bw)
        bar_svgs.append(
            f'<text x="184" y="{by}" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="{col}">{label}</text>'
            f'<text x="384" y="{by}" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="{t["text"]}">{solved}<tspan fill="{t["muted"]}">/{total}</tspan></text>'
            f'<rect x="184" y="{by + 8}" width="{bw}" height="7" fill="{t["bar_track"]}"/>'
            f'<rect x="184" y="{by + 8}" width="{fw:.1f}" height="7" fill="{col}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: rngBar 1s ease-out {i * 0.14:.2f}s both;"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="LeetCode Stats">
  <defs>
    <style>
      @keyframes rngArc {{ from {{ stroke-dashoffset: {circ:.1f}; }} to {{ stroke-dashoffset: {offset:.1f}; }} }}
      @keyframes rngBar {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
      @keyframes aimSpin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes targetPulse {{ 0%, 100% {{ opacity: 0.08; transform: scale(0.92); }} 50% {{ opacity: 0.22; transform: scale(1.06); }} }}
      .rng-arc {{ animation: rngArc 1.3s ease-out forwards; }}
      .aim-spin {{ transform-box: fill-box; transform-origin: center; animation: aimSpin 18s linear infinite; }}
      .target-pulse {{ transform-box: fill-box; transform-origin: center; animation: targetPulse 3.2s ease-in-out infinite; }}
    </style>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{w - 2}" height="3" fill="{t['teal']}"/>
  <text x="20" y="28" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['teal']}">// LEETCODE</text>
  <text x="{w - 20}" y="28" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">LC/{esc(lc['username'])}{esc(rank_suffix)}</text>

  <g transform="translate(92, 134)">
    <circle r="34" fill="{t['teal']}" class="target-pulse"/>
    <circle r="60" fill="none" stroke="{t['border_soft']}" stroke-width="1"/>
    <circle r="46" fill="none" stroke="{t['bar_track']}" stroke-width="8"/>
    <circle r="46" fill="none" stroke="{t['teal']}" stroke-width="8" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{offset:.1f}" transform="rotate(-90)" class="rng-arc"/>
    <circle r="32" fill="none" stroke="{t['accent']}" stroke-width="1" stroke-dasharray="3 4" opacity="0.7" class="aim-spin"/>
    <line x1="-66" y1="0" x2="-52" y2="0" stroke="{t['accent']}" stroke-width="1.2"/>
    <line x1="52" y1="0" x2="66" y2="0" stroke="{t['accent']}" stroke-width="1.2"/>
    <line x1="0" y1="-66" x2="0" y2="-52" stroke="{t['accent']}" stroke-width="1.2"/>
    <line x1="0" y1="52" x2="0" y2="66" stroke="{t['accent']}" stroke-width="1.2"/>
    <text y="6" text-anchor="middle" font-family="{FONT_SANS}" font-size="26" font-weight="900" fill="{t['text']}">{lc['solved_all']}</text>
    <text y="22" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1" fill="{t['muted']}">SOLVED</text>
  </g>
  <text x="184" y="64" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1" fill="{t['muted']}">PROBLEM SOLVING</text>
  {"".join(bar_svgs)}
</svg>"""


# ---------------------------------------------------------------------------
# 9. QUOTE — Compact Radio Comms Card (412x232, restored)
# ---------------------------------------------------------------------------


def gen_quote(t: dict[str, str]) -> str:
    w, h = 412, 232
    day_idx = dt.datetime.now(dt.timezone.utc).timetuple().tm_yday
    quote, author = QUOTES[day_idx % len(QUOTES)]
    lines = wrap_text(f'"{quote}"', max_chars=34, max_lines=4)
    start_y = 108 if len(lines) <= 3 else 94
    line_svgs = [
        f'<text x="28" y="{start_y + i * 26}" font-family="{FONT_SANS}" font-size="16.5" font-weight="700" fill="{t["text"]}">{esc(line)}</text>'
        for i, line in enumerate(lines)
    ]
    eq = [
        f'<rect x="{w - 50 + i * 6}" y="{198 - bh}" width="3.5" height="{bh}" fill="{t["teal"]}" '
        f'style="transform-box: fill-box; transform-origin: bottom center; animation: eq 1.4s ease-in-out {i * 0.15:.2f}s infinite;"/>'
        for i, bh in enumerate((6, 14, 9, 16, 10))
    ]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Daily Dev Quote">
  <defs>
    <style>
      @keyframes eq {{ 0%, 100% {{ transform: scaleY(0.4); }} 50% {{ transform: scaleY(1); }} }}
      @keyframes cur {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    </style>
  </defs>
  <rect x="6" y="18" width="4" height="{h - 36}" fill="{t['accent']}"/>
  <text x="28" y="34" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['accent']}">// DAILY DEV QUOTE</text>
  <line x1="28" y1="48" x2="{w - 16}" y2="48" stroke="{t['border']}" stroke-width="1"/>
  {"".join(line_svgs)}
  <line x1="28" y1="194" x2="58" y2="194" stroke="{t['teal']}" stroke-width="2.5"/>
  <text x="68" y="198" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="1" fill="{t['teal']}">{esc(author.upper())}</text>
  <rect x="{68 + len(author) * 7.8 + 4}" y="188" width="7" height="11" fill="{t['accent']}" style="animation: cur 1s steps(1) infinite;"/>
  {"".join(eq)}
</svg>"""


# ---------------------------------------------------------------------------
# 10. TECHSTACK — Valorant Armory / Buy Phase Shelves (840x252)
# ---------------------------------------------------------------------------


def gen_techstack(t: dict[str, str]) -> str:
    w, h = 840, 252
    rows = []
    for i, (num, cat, col_key, items) in enumerate(TECH_CATEGORIES):
        ry = 62 + i * 46
        cat_col = t[col_key]
        rows.append(
            f'<g style="animation: shelfIn 0.55s ease-out {i * 0.09:.2f}s both;">'
            f'<rect x="16" y="{ry}" width="176" height="32" fill="{t["surface_alt"]}"/>'
            f'<rect x="16" y="{ry}" width="4" height="32" fill="{cat_col}" style="animation: arsenalGlow 3s ease-in-out {i * 0.5:.2f}s infinite;"/>'
            f'<text x="30" y="{ry + 20}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" fill="{cat_col}">{num}</text>'
            f'<text x="52" y="{ry + 20}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="0.9" fill="{t["text"]}">{esc(cat)}</text>'
        )
        px = 204
        for item in items:
            pw = max(58, len(item) * 7.4 + 22)
            p = chamfer_path(px, ry + 2, pw, 28, cut=5)
            rows.append(
                f'<path d="{p}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
                f'<circle cx="{px + 10}" cy="{ry + 16}" r="2.2" fill="{cat_col}"/>'
                f'<text x="{px + pw / 2 + 4}" y="{ry + 20}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["text"]}">{esc(item)}</text>'
            )
            px += pw + 7
        rows.append("</g>")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Buy Phase Arsenal">
  <defs>
    <style>
      @keyframes shelfIn {{ from {{ opacity: 0; transform: translateY(5px); }} to {{ opacity: 1; transform: translateY(0); }} }}
      @keyframes arsenalGlow {{ 0%, 100% {{ opacity: 0.7; }} 50% {{ opacity: 1; }} }}
    </style>
  </defs>
  <polygon points="0,0 {w - 22},0 {w},22 {w},42 0,42" fill="{t['header_bg']}"/>
  <rect x="0" y="39" width="110" height="3" fill="{t['accent']}" style="animation: arsenalGlow 2.6s ease-in-out infinite;"/>
  <text x="18" y="26" font-family="{FONT_MONO}" font-size="11" font-weight="900" letter-spacing="2" fill="{t['text']}">TECH STACK // ARSENAL</text>
  <text x="{w - 26}" y="26" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="800" letter-spacing="1.2" fill="{t['teal']}">26 TECHNOLOGIES</text>
  <rect x="0" y="42" width="{w}" height="{h - 42}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  {"".join(rows)}
</svg>"""


# ---------------------------------------------------------------------------
# 11. ARTICLE — Inverted Patch-Notes Diagonal Banner
# ---------------------------------------------------------------------------


def gen_featured_banner(proj: dict[str, str], t: dict[str, str]) -> str:
    """Valorant Match-History / Map-Select banner with 2x retina official map splash art."""
    w, h = 840, 120
    mode = t["mode"]
    slug = proj["slug"]
    outer = chamfer_path(1, 1, w - 2, h - 2, cut=14)
    map_uri = map_banner_uri(proj["map"])
    accent = proj["accent"]
    grad_left = "#0B1218" if mode == "dark" else "#0F1923"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(proj['name'])}">
  <defs>
    <clipPath id="feat-clip-{slug}-{mode}"><path d="{outer}"/></clipPath>
    <linearGradient id="feat-scrim-{slug}-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{grad_left}" stop-opacity="0.90"/>
      <stop offset="46%" stop-color="{grad_left}" stop-opacity="0.68"/>
      <stop offset="78%" stop-color="{grad_left}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{grad_left}" stop-opacity="0.45"/>
    </linearGradient>
    <style>
      @keyframes sheen {{ 0% {{ transform: translateX(-220px); opacity: 0; }} 20%, 80% {{ opacity: 0.14; }} 100% {{ transform: translateX({w + 180}px); opacity: 0; }} }}
      @keyframes featCta {{ 0%, 100% {{ stroke-opacity: 0.7; }} 50% {{ stroke-opacity: 1; }} }}
    </style>
  </defs>
  <g clip-path="url(#feat-clip-{slug}-{mode})">
    <image href="{map_uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#feat-scrim-{slug}-{mode})"/>
    <text x="{w - 30}" y="118" text-anchor="end" font-family="{FONT_SANS}" font-size="126" font-weight="900" letter-spacing="8" fill="none" stroke="#FFFFFF" stroke-opacity="0.11" stroke-width="1.6">{esc(proj['map_label'])}</text>
    <polygon points="0,0 120,0 60,{h} -60,{h}" fill="#FFFFFF" style="animation: sheen 7s ease-in-out infinite;"/>
    <polygon points="0,0 16,0 0,38" fill="{accent}"/>
    <rect x="0" y="0" width="5" height="{h}" fill="{accent}"/>

    <text x="26" y="30" font-family="{FONT_MONO}" font-size="9.5" font-weight="900" letter-spacing="1.6" fill="{accent}">{esc(proj['mode'])}  //  {esc(proj['map_label'])}</text>
    <text x="26" y="61" font-family="{FONT_SANS}" font-size="25" font-weight="900" letter-spacing="1.2" fill="#FFFFFF">{esc(proj['name'])}</text>
    <text x="26" y="83" font-family="{FONT_SANS}" font-size="11.5" fill="{t['text']}" opacity="0.88">{esc(proj['desc'])}</text>
    <text x="26" y="102" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1.1" fill="{t['teal']}">{esc(proj['stack'])}</text>

    <rect x="{w - 118}" y="43" width="96" height="34" fill="{t['bg']}" fill-opacity="0.84" stroke="{accent}" stroke-width="1.5" style="animation: featCta 2.6s ease-in-out infinite;"/>
    <text x="{w - 70}" y="64" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.2" fill="#FFFFFF">{esc(proj['cta'])}</text>
  </g>
  <path d="{outer}" fill="none" stroke="{t['border']}" stroke-width="1.3"/>
</svg>"""


def gen_section_header(title: str, right_tag: str, t: dict[str, str]) -> str:
    w, h = 840, 32
    line_x = len(title) * 8.6 + 22
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
  <defs>
    <style>@keyframes hdrGlow {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1; }} }}</style>
  </defs>
  <text x="4" y="20" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="2" fill="{t['accent']}">{esc(title)}</text>
  <line x1="{line_x:.0f}" y1="16" x2="{w - 4 - len(right_tag) * 7.8 - 14:.0f}" y2="16" stroke="{t['border']}" stroke-width="1" stroke-dasharray="4 4"/>
  <rect x="4" y="26" width="52" height="2" fill="{t['accent']}" style="animation: hdrGlow 2.8s ease-in-out infinite;"/>
  <text x="{w - 4}" y="20" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.4" fill="{t['muted']}">{esc(right_tag)}</text>
</svg>"""


def gen_article(t: dict[str, str]) -> str:
    w, h = 840, 108
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Patch Notes Medium Article">
  <defs>
    <clipPath id="art-clip-{t['mode']}"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>
    <style>
      @keyframes ctaPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.72; }} }}
      @keyframes artSheen {{ 0% {{ transform: translateX(-200px); opacity: 0; }} 20%, 80% {{ opacity: 0.12; }} 100% {{ transform: translateX({w + 180}px); opacity: 0; }} }}
    </style>
  </defs>
  <g clip-path="url(#art-clip-{t['mode']})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t['ink_panel']}"/>
    <polygon points="0,0 132,0 100,{h} 0,{h}" fill="#FF4655"/>
    <polygon points="0,0 110,0 55,{h} -55,{h}" fill="#FFFFFF" style="animation: artSheen 8s ease-in-out infinite;"/>
    <text x="20" y="42" font-family="{FONT_MONO}" font-size="10" font-weight="900" letter-spacing="1.5" fill="#FFFFFF">TECH</text>
    <text x="20" y="64" font-family="{FONT_SANS}" font-size="22" font-weight="900" fill="#FFFFFF">BLOG</text>
    <text x="20" y="84" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1" fill="#FCECEE">MEDIUM ↗</text>

    <text x="148" y="44" font-family="{FONT_SANS}" font-size="17" font-weight="900" fill="{t['text']}">{esc(ARTICLE_TITLE)}</text>
    <text x="148" y="70" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['muted']}">{esc(ARTICLE_SUB)}</text>

    <rect x="{w - 138}" y="36" width="114" height="36" fill="none" stroke="{t['teal']}" stroke-width="1.5" style="animation: ctaPulse 2.4s ease-in-out infinite;"/>
    <text x="{w - 81}" y="58" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.2" fill="{t['teal']}">READ ↗</text>
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# Main Runner
# ---------------------------------------------------------------------------


def write_svg(out_dir: Path, name: str, svg: str) -> None:
    (out_dir / name).write_text(svg.strip() + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Valorant-themed profile SVGs.")
    parser.add_argument("--out", default="dist", help="Output directory for generated SVGs")
    parser.add_argument("--demo", action="store_true", help="Use demo data without calling external APIs")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    token = None if args.demo else (os.environ.get("METRICS_TOKEN") or os.environ.get("GITHUB_TOKEN"))
    gh = demo_github_data() if args.demo else fetch_github_data(GITHUB_USERNAME, token)
    lc = fetch_leetcode_data(LEETCODE_USERNAME, use_demo=args.demo)

    for mode, t in THEMES.items():
        write_svg(out_dir, f"hero-{mode}.svg", gen_hero(t, gh))
        write_svg(out_dir, f"abilities-{mode}.svg", gen_abilities(t))
        write_svg(out_dir, f"social-linkedin-{mode}.svg", gen_social_pill("LINKEDIN", "↗", "#0A66C2", t))
        write_svg(out_dir, f"social-portfolio-{mode}.svg", gen_social_pill("PORTFOLIO", "↗", t["accent"], t))
        write_svg(out_dir, f"social-instagram-{mode}.svg", gen_social_pill("INSTAGRAM", "↗", "#E4405F", t))
        write_svg(out_dir, f"social-medium-{mode}.svg", gen_social_pill("MEDIUM", "↗", t["teal"], t))
        write_svg(out_dir, f"stats-{mode}.svg", gen_stats(gh, t))
        write_svg(out_dir, f"langs-{mode}.svg", gen_langs(gh, t))
        write_svg(out_dir, f"repos-{mode}.svg", gen_repos(gh, t))
        write_svg(out_dir, f"leetcode-{mode}.svg", gen_leetcode(lc, t))
        write_svg(out_dir, f"quote-{mode}.svg", gen_quote(t))
        write_svg(out_dir, f"techstack-{mode}.svg", gen_techstack(t))
        write_svg(out_dir, f"article-{mode}.svg", gen_article(t))
        for proj in FEATURED_PROJECTS:
            write_svg(out_dir, f"featured-{proj['slug']}-{mode}.svg", gen_featured_banner(proj, t))
        write_svg(out_dir, f"header-briefing-{mode}.svg", gen_section_header("// BRIEFING", "PROFILE OVERVIEW", t))
        write_svg(out_dir, f"header-deployments-{mode}.svg", gen_section_header("// FEATURED DEPLOYMENTS", "3 PROJECTS", t))
        write_svg(out_dir, f"header-grid-{mode}.svg", gen_section_header("// CONTRIBUTION GRID", "SNAKE ANIMATION", t))

    print(f"Generated {len(list(out_dir.glob('*.svg')))} SVG files in {out_dir}/")


if __name__ == "__main__":
    main()