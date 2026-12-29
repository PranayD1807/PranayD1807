#!/usr/bin/env python3
"""In-house Valorant-inspired SVG generator for PranayD1807's GitHub profile.

Every section uses a distinct Valorant UI silhouette instead of repeating one
generic card box:
  - hero:      Agent Select Dossier + geometric Agent Card portrait frame
  - abilities: Floating bottom-HUD [Q] [E] [C] [X] ability modules
  - stats:     Scoreboard rows + unmistakable animated planted SPIKE panel
  - langs:     Buy-phase armor/loadout segmented bars
  - trophies:  Act-Rank diamond/crest showcase (open layout)
  - repos:     Tactical map site route strip (A / B / C / MID)
  - leetcode:  The Range concentric target ring + difficulty bars
  - quote:     Minimal floating comms radio transmission
  - techstack: Hairline-divided Buy Phase inventory grid
  - article:   Inverted Patch-Notes / Intel Brief diagonal banner

Fetches ALL-TIME GitHub contributions (batched multi-year GraphQL) and live
LeetCode stats using only the Python standard library.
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
        "type": "BASIC",
        "name": "BLE PULSE",
        "desc": "Kotlin & Android SDK streams in locked state.",
        "tag": "KOTLIN · BLE",
    },
    {
        "key": "E",
        "type": "SIGNATURE",
        "name": "FULL-STACK WALL",
        "desc": "Web & mobile UIs with Next.js, Flutter & TS.",
        "tag": "WEB · MOBILE",
    },
    {
        "key": "C",
        "type": "TACTICAL",
        "name": "SERVICE MESH",
        "desc": "gRPC APIs, Node.js, Python, Firebase & AWS.",
        "tag": "gRPC · CLOUD",
    },
    {
        "key": "X",
        "type": "ULTIMATE",
        "name": "CLUTCH DEPLOY",
        "desc": "Builds, debugs, ships prod — queues next.",
        "tag": "7 / 7 READY",
    },
]

ARTICLE_TITLE = "Reliable BLE Scanning in Background/Locked State on Android"
ARTICLE_SUB = "Overcoming OS restrictions to build robust background BLE scanners."

TECH_CATEGORIES: list[tuple[str, str, list[str]]] = [
    ("01", "MOBILE", ["Kotlin", "Android", "Flutter", "Dart", "Java"]),
    ("02", "FRONTEND", ["Next.js", "React", "TypeScript", "JavaScript", "Tailwind", "HTML5", "CSS3"]),
    ("03", "BACKEND", ["Node.js", "Express", "Python", "MongoDB", "MySQL", "Firebase", "AWS", "gRPC"]),
    ("04", "TOOLS", ["Git", "GH Actions", "Docker", "Postman", "Vercel", "Figma"]),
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
    "Kotlin": "#9F7AEA",
    "TypeScript": "#3B82F6",
    "JavaScript": "#EAB308",
    "Java": "#EA580C",
    "Dart": "#14B8A6",
    "Python": "#3B82F6",
    "Go": "#06B6D4",
    "HTML": "#F97316",
    "CSS": "#A855F7",
    "Shell": "#65A30D",
    "C++": "#EC4899",
    "C": "#64748B",
}

# ---------------------------------------------------------------------------
# Themes
# ---------------------------------------------------------------------------
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "mode": "dark",
        "bg": "#0B1218",
        "surface": "#111C26",
        "surface_alt": "#162330",
        "header_bg": "#101A24",
        "border": "#1F3040",
        "border_soft": "#192836",
        "shadow": "#05090D",
        "grid": "#131F2B",
        "text": "#F1EFEA",
        "muted": "#8B9AA8",
        "accent": "#FF4655",
        "accent_soft": "#2D151B",
        "teal": "#2DD4BF",
        "teal_soft": "#0D2B2A",
        "gold": "#F5C451",
        "silver": "#B4C2CF",
        "bronze": "#D08B60",
        "green": "#34D399",
        "amber": "#FBBF24",
        "red_bar": "#FB7185",
        "bar_track": "#1A2836",
        "ink_panel": "#141F2B",
        "ink_text": "#F1EFEA",
        "key_bg": "#0B1218",
        "key_text": "#F1EFEA",
    },
    "light": {
        "mode": "light",
        "bg": "#FAFAF8",
        "surface": "#FFFFFF",
        "surface_alt": "#F1EFEA",
        "header_bg": "#141E28",
        "border": "#DDD8CE",
        "border_soft": "#E9E5DC",
        "shadow": "#141E28",
        "grid": "#ECEAE4",
        "text": "#141E28",
        "muted": "#52606D",
        "accent": "#DC2638",
        "accent_soft": "#FCECEE",
        "teal": "#0D9488",
        "teal_soft": "#E5F6F4",
        "gold": "#B45309",
        "silver": "#475569",
        "bronze": "#9A4A21",
        "green": "#059669",
        "amber": "#D97706",
        "red_bar": "#DC2638",
        "bar_track": "#E6E3DC",
        "ink_panel": "#141E28",
        "ink_text": "#FAFAF8",
        "key_bg": "#141E28",
        "key_text": "#FFFFFF",
    },
}

FONT_SANS = "'Segoe UI', 'Inter', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Local Valorant Game Assets (embedded as base64 so SVGs are 100% self-contained)
# ---------------------------------------------------------------------------
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def load_asset_data_uri(rel_path: str) -> str:
    p = ASSETS_DIR / rel_path
    if not p.exists():
        return ""
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def sentinel_emblem_uri() -> str:
    return load_asset_data_uri("sentinel.png")


def rank_icon_uri(rank_name: str) -> str:
    slug = rank_name.strip().lower().split()[0]
    return load_asset_data_uri(f"ranks/{slug}.png")


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}k"
    return f"{n:,}"


def wrap_text(text: str, max_chars: int, max_lines: int = 4) -> list[str]:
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


def compute_rank(total_commits: int, stars: int, prs: int, streak_longest: int) -> tuple[str, str]:
    score = total_commits * 0.4 + stars * 15 + prs * 8 + streak_longest * 4
    if score >= 1500:
        return "RADIANT", "#F5C451"
    if score >= 900:
        return "IMMORTAL", "#FF4655"
    if score >= 550:
        return "ASCENDANT", "#2DD4BF"
    if score >= 300:
        return "DIAMOND", "#A855F7"
    if score >= 150:
        return "PLATINUM", "#0EA5E9"
    return "GOLD", "#D97706"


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


def spike_graphic(cx: float, cy: float, accent: str, teal: str) -> str:
    """Exact in-game Valorant Spike HUD emblem (diamond brackets + hex core + corner triangles)."""
    return f"""
  <g transform="translate({cx}, {cy})">
    <!-- Detonation pulse rings -->
    <circle r="38" fill="none" stroke="{accent}" stroke-width="1.3" class="spike-ring-1"/>
    <circle r="28" fill="none" stroke="{teal}" stroke-width="1.1" opacity="0.6" class="spike-ring-2"/>

    <!-- 4 corner triangles -->
    <polygon points="-32,-32 -18,-28 -28,-18" fill="{teal}" opacity="0.78"/>
    <polygon points="32,-32 18,-28 28,-18" fill="{teal}" opacity="0.78"/>
    <polygon points="-32,32 -18,28 -28,18" fill="{teal}" opacity="0.78"/>
    <polygon points="32,32 18,28 28,18" fill="{teal}" opacity="0.78"/>

    <!-- 4 outer diamond chevrons -->
    <polygon points="0,-32 15,-17 10,-12 0,-22 -10,-12 -15,-17" fill="#F1EFEA"/>
    <polygon points="0,32 15,17 10,12 0,22 -10,12 -15,17" fill="#F1EFEA"/>
    <polygon points="-32,0 -17,-15 -12,-10 -22,0 -12,10 -17,15" fill="#F1EFEA"/>
    <polygon points="32,0 17,-15 12,-10 22,0 12,10 17,15" fill="#F1EFEA"/>

    <!-- Central pulsing hexagon Spike core -->
    <polygon points="0,-14 12,-7 12,7 0,14 -12,7 -12,-7" fill="none" stroke="{accent}" stroke-width="4.5" class="spike-core"/>
    <circle r="3.5" fill="{accent}" class="spike-core"/>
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
              edges {
                size
                node { name color }
              }
            }
          }
        }
        contributionsCollection {
          contributionYears
        }
      }
    }
    """
    try:
        base_res = http_post_json(
            "https://api.github.com/graphql",
            {"query": base_query, "variables": {"login": username}},
            headers,
        )
        user = (base_res.get("data") or {}).get("user")
        if not user:
            print(f"[warn] Unexpected GitHub GraphQL response: {base_res.get('errors')}")
            return demo_github_data()

        years = sorted(set(user["contributionsCollection"].get("contributionYears") or [dt.datetime.now(dt.timezone.utc).year]))
        year_blocks = [
            f"""
            y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") {{
              totalCommitContributions
              restrictedContributionsCount
              totalPullRequestContributions
              totalIssueContributions
              contributionCalendar {{
                weeks {{ contributionDays {{ date contributionCount }} }}
              }}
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
                        "lang_color": (repo.get("primaryLanguage") or {}).get("color") or "#64748B",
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
        langs = [{"name": n, "pct": round(s * 100.0 / total_b, 1), "color": LANG_COLORS.get(n, "#64748B")} for n, s in top_langs]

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
            {"name": "Poketwo-Helper", "stars": 24, "forks": 7, "commits": 295, "lang": "JavaScript", "lang_color": "#EAB308"},
            {"name": "Commit-Roaster", "stars": 12, "forks": 2, "commits": 142, "lang": "Go", "lang_color": "#06B6D4"},
            {"name": "PranayD1807", "stars": 6, "forks": 1, "commits": 88, "lang": "Python", "lang_color": "#3B82F6"},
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
            {"Content-Type": "application/json", "Referer": f"https://leetcode.com/{username}/", "User-Agent": "Mozilla/5.0"},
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
        "ranking": 0,
        "solved_all": 185,
        "total_all": 3400,
        "easy": 82,
        "easy_total": 850,
        "medium": 88,
        "medium_total": 1780,
        "hard": 15,
        "hard_total": 770,
    }


# ---------------------------------------------------------------------------
# 1. HERO — Agent Select Dossier + Stylized Vertical Agent Card
# ---------------------------------------------------------------------------


def gen_hero(t: dict[str, str]) -> str:
    w, h = 840, 268
    mode = t["mode"]
    is_light = mode == "light"
    outer = chamfer_path(2, 2, w - 4, h - 4, cut=24)

    role_svg = []
    dur = len(ROLE_LINES) * 3.6
    for i, line in enumerate(ROLE_LINES):
        role_svg.append(
            f'<text x="48" y="176" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" '
            f'letter-spacing="1.4" fill="{t["teal"]}" opacity="0" '
            f'style="animation: roleCycle {dur:.1f}s linear {i * 3.6:.1f}s infinite;">{esc(line)}</text>'
        )

    # Vertical Agent Card on the right (perfectly centered inner canvas)
    cx, cy, cw, ch = 602, 20, 212, 228
    strip_w = 26
    inner_cx = cx + strip_w + (cw - strip_w) / 2  # 721.0 exact horizontal center
    inner_cy = cy + (ch - 44) / 2                 # 112.0 exact vertical center above nameplate
    card_p = chamfer_path(cx, cy, cw, ch, cut=16)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(DISPLAY_NAME)}">
  <defs>
    <clipPath id="hero-clip-{mode}"><path d="{outer}"/></clipPath>
    <clipPath id="agent-clip-{mode}"><path d="{card_p}"/></clipPath>
    <linearGradient id="agentBg-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1E2D3D"/>
      <stop offset="55%" stop-color="#0F1923"/>
      <stop offset="100%" stop-color="#2D151B"/>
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
      .radar {{ transform-box: fill-box; transform-origin: center; animation: sweep 7s linear infinite; }}
    </style>
  </defs>

  <path d="{outer}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.4"/>

  <g clip-path="url(#hero-clip-{mode})">
    <rect x="0" y="0" width="8" height="{h}" fill="{t['accent']}"/>
    <polygon points="480,0 590,0 440,{h} 330,{h}" fill="{t['accent']}" opacity="{'0.04' if is_light else '0.06'}"/>
    <!-- Faint minimap grid lines behind left text -->
    <line x1="48" y1="62" x2="540" y2="62" stroke="{t['border_soft']}" stroke-width="1"/>
    <line x1="48" y1="216" x2="540" y2="216" stroke="{t['border_soft']}" stroke-width="1"/>
  </g>

  <!-- Left: clean Valorant typography -->
  <circle cx="52" cy="40" r="4" fill="{t['green']}" style="animation: pulseDot 1.8s ease-in-out infinite;"/>
  <text x="64" y="44" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['accent']}">AGENT {AGENT_NO}  //  {esc(CALLSIGN)}</text>
  <text x="275" y="44" font-family="{FONT_MONO}" font-size="10" font-weight="600" letter-spacing="1.4" fill="{t['muted']}">AGENT SELECT · READY</text>

  <text x="46" y="114" font-family="{FONT_SANS}" font-size="44" font-weight="900" letter-spacing="1.8" fill="{t['text']}">{esc(DISPLAY_NAME)}</text>
  <rect x="48" y="128" width="128" height="4" fill="{t['accent']}"/>
  <rect x="184" y="128" width="32" height="4" fill="{t['teal']}"/>
  <text x="48" y="150" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="2" fill="{t['muted']}">{AGENT_ROLE}  ·  VIGOCARE</text>

  {"".join(role_svg)}

  <text x="48" y="240" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.6" fill="{t['muted']}">MAP: DEV_GRID // SITE A</text>
  <text x="540" y="240" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="{t['teal']}">KOTLIN · ANDROID · NEXT.JS</text>

  <!-- Right: Stylized Valorant Player / Agent Card -->
  <path d="{card_p}" fill="url(#agentBg-{mode})" stroke="{t['accent']}" stroke-width="1.6"/>
  <g clip-path="url(#agent-clip-{mode})">
    <!-- Subtle sweeping radar centered at inner_cx, inner_cy -->
    <g transform="translate({inner_cx}, {inner_cy})">
      <circle r="72" fill="none" stroke="#2DD4BF" stroke-width="0.9" opacity="0.22"/>
      <circle r="50" fill="none" stroke="#FF4655" stroke-width="1" stroke-dasharray="6 5" opacity="0.4"/>
      <path d="M 0,0 L 0,-72 A 72,72 0 0 1 51,-51 Z" fill="#2DD4BF" opacity="0.13" class="radar"/>
    </g>
    <!-- Vertical side callsign strip centered vertically -->
    <rect x="{cx}" y="{cy}" width="{strip_w}" height="{ch}" fill="#FF4655"/>
    <text x="{cx + strip_w / 2}" y="{cy + ch / 2}" text-anchor="middle" dominant-baseline="central" transform="rotate(-90 {cx + strip_w / 2} {cy + ch / 2})" font-family="{FONT_MONO}" font-size="11" font-weight="900" letter-spacing="3.6" fill="#FFFFFF">{esc(CALLSIGN)} // {AGENT_NO}</text>

    <!-- Official Valorant Sentinel role emblem centered at inner_cx, inner_cy -->
    <g transform="translate({inner_cx}, {inner_cy})">
      <circle r="44" fill="#FF4655" opacity="0.08"/>
      <circle r="38" fill="none" stroke="#2DD4BF" stroke-width="1" opacity="0.45"/>
      <image href="{sentinel_emblem_uri()}" x="-30" y="-30" width="60" height="60" preserveAspectRatio="xMidYMid meet"/>
    </g>

    <!-- Horizontal scan line inside Agent Card -->
    <rect x="{cx + strip_w}" y="{cy}" width="{cw - strip_w}" height="2" fill="#2DD4BF" opacity="0.8" style="animation: scanBar 4.5s ease-in-out infinite;"/>

    <!-- Bottom nameplate bar centered at inner_cx -->
    <rect x="{cx + strip_w}" y="{cy + ch - 44}" width="{cw - strip_w}" height="44" fill="#0B1218" opacity="0.94"/>
    <text x="{inner_cx}" y="{cy + ch - 23}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="900" letter-spacing="2.2" fill="#F1EFEA">{esc(CALLSIGN)}</text>
    <text x="{inner_cx}" y="{cy + ch - 9}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1.6" fill="#2DD4BF">{AGENT_ROLE}</text>
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# 2. ABILITIES — Floating Bottom-HUD Modules (NO outer container box!)
# ---------------------------------------------------------------------------


def gen_abilities(t: dict[str, str]) -> str:
    w, h = 840, 272
    card_w, card_h = 408, 108
    gap_x, gap_y = 20, 16
    start_x, start_y = 2, 36
    slots = []

    for i, ab in enumerate(ABILITIES):
        is_ult = ab["key"] == "X"
        ci = i % 2
        ri = i // 2
        x = start_x + ci * (card_w + gap_x)
        y = start_y + ri * (card_h + gap_y)
        accent = t["gold"] if is_ult else (t["accent"] if ab["key"] == "E" else t["teal"])
        cp = chamfer_path(x, y, card_w, card_h, cut=12)
        kp = chamfer_path(x + 16, y + 16, 30, 26, cut=5)
        if is_ult:
            pips_svg = "".join(
                f'<rect x="{x + 16 + p_i * 22}" y="{y + card_h - 15}" width="16" height="4.5" fill="{accent}" opacity="0.25" '
                f'style="animation: ultPip 2.6s ease-in-out {p_i * 0.16:.2f}s infinite;"/>'
                for p_i in range(7)
            )
        else:
            pips_svg = (
                f'<rect x="{x + 16}" y="{y + card_h - 15}" width="120" height="3.5" fill="{accent}"/>'
                f'<rect x="{x + 142}" y="{y + card_h - 15}" width="54" height="3.5" fill="{t["bar_track"]}"/>'
            )

        icon_cls = ' class="ult-pulse"' if is_ult else ""
        slots.append(
            f'<path d="{cp}" fill="{t["surface"]}" stroke="{accent if is_ult else t["border"]}" stroke-width="{"1.6" if is_ult else "1.1"}"/>'
            f'<rect x="{x}" y="{y}" width="{card_w - 12}" height="3" fill="{accent}" opacity="{"1" if is_ult else "0.8"}"/>'
            f'<path d="{kp}" fill="{t["key_bg"]}"/>'
            f'<text x="{x + 31}" y="{y + 33}" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="900" fill="{t["key_text"]}">{esc(ab["key"])}</text>'
            f'<text x="{x + 58}" y="{y + 26}" font-family="{FONT_MONO}" font-size="9" font-weight="800" letter-spacing="1.2" fill="{accent}">{esc(ab["type"])}  ·  {esc(ab["tag"])}</text>'
            f'<text x="{x + 58}" y="{y + 45}" font-family="{FONT_SANS}" font-size="15.5" font-weight="900" letter-spacing="0.4" fill="{t["text"]}">{esc(ab["name"])}</text>'
            f'<g{icon_cls}>{ability_icon(ab["key"], x + card_w - 34, y + 34, accent)}</g>'
            f'<text x="{x + 16}" y="{y + 72}" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">{esc(ab["desc"])}</text>'
            f'{pips_svg}'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Agent Abilities HUD">
  <defs>
    <style>
      @keyframes ultPip {{ 0%, 100% {{ opacity: 0.25; }} 40%, 70% {{ opacity: 1; }} }}
      @keyframes ultPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.5; }} }}
      .ult-pulse {{ animation: ultPulse 2.2s ease-in-out infinite; }}
    </style>
  </defs>
  <text x="4" y="18" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="2" fill="{t['accent']}">// ABILITIES</text>
  <line x1="112" y1="14" x2="730" y2="14" stroke="{t['border']}" stroke-width="1" stroke-dasharray="4 4"/>
  <text x="836" y="18" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.4" fill="{t['muted']}">Q · E · C · X</text>
  {"".join(slots)}
</svg>"""


# ---------------------------------------------------------------------------
# 3. SOCIAL PILLS — Sharp angled tags
# ---------------------------------------------------------------------------


def gen_social_pill(label: str, sub: str, accent: str, t: dict[str, str]) -> str:
    w = max(142, len(label) * 9 + 50)
    h = 34
    outer = chamfer_path(1, 1, w - 2, h - 2, cut=7)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <path d="{outer}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="4" height="{h - 8}" fill="{accent}"/>
  <polygon points="16,12 22,17 16,22" fill="{accent}"/>
  <text x="31" y="21" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" letter-spacing="1.2" fill="{t['text']}">{esc(label)}</text>
  <text x="{w - 12}" y="21" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">{esc(sub)}</text>
</svg>"""


# ---------------------------------------------------------------------------
# 4. STATS — Scoreboard Table Rows + BIG Iconic Planted SPIKE Panel
# ---------------------------------------------------------------------------


def gen_stats(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 266
    rank_name, rank_color = compute_rank(gh["total_commits"], gh["total_stars"], gh["total_prs"], gh["longest_streak"])
    since = gh.get("since_year", 2021)

    rows = [
        ("ALL-TIME COMMITS", fmt_num(gh["total_commits"]), t["accent"], "TOP STAT"),
        ("PULL REQUESTS", fmt_num(gh["total_prs"]), t["teal"], "ASSISTS"),
        ("TOTAL STARS", fmt_num(gh["total_stars"]), t["gold"], "ACS"),
        ("ISSUES LOGGED", fmt_num(gh["total_issues"]), t["text"], "RECON"),
        ("PUBLIC REPOS", fmt_num(gh["total_repos"]), t["text"], "LOADOUT"),
        ("FOLLOWERS", fmt_num(gh["followers"]), t["text"], "SQUAD"),
    ]
    row_svgs = []
    for i, (label, val, col, tag) in enumerate(rows):
        ry = 64 + i * 31
        delay = i * 0.08
        row_svgs.append(
            f'<g style="animation: rowSlide 0.55s ease-out {delay:.2f}s both;">'
            f'<rect x="24" y="{ry - 18}" width="470" height="26" fill="{t["surface"] if i % 2 == 0 else "none"}"/>'
            f'<rect x="24" y="{ry - 18}" width="3" height="26" fill="{col}" opacity="0.85"/>'
            f'<text x="38" y="{ry - 1}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1" fill="{t["text"]}">{esc(label)}</text>'
            f'<text x="360" y="{ry - 1}" text-anchor="end" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1" fill="{t["muted"]}">{esc(tag)}</text>'
            f'<text x="480" y="{ry}" text-anchor="end" font-family="{FONT_SANS}" font-size="16" font-weight="900" fill="{col}">{esc(val)}</text>'
            f'</g>'
        )

    # Right: Dramatic dark obsidian SPIKE PLANTED panel
    sx, sy, sw, sh = 524, 18, 294, 230
    sp = chamfer_path(sx, sy, sw, sh, cut=18)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Scoreboard and Planted Spike Streak">
  <defs>
    <style>
      @keyframes rowSlide {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: translateX(0); }} }}
      @keyframes spikeRing {{ 0% {{ transform: scale(0.75); opacity: 0.9; }} 100% {{ transform: scale(1.6); opacity: 0; }} }}
      @keyframes spikeCore {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.55; }} }}
      .spike-ring-1 {{ transform-box: fill-box; transform-origin: center; animation: spikeRing 2s ease-out infinite; }}
      .spike-ring-2 {{ transform-box: fill-box; transform-origin: center; animation: spikeRing 2s ease-out 0.7s infinite; }}
      .spike-core {{ animation: spikeCore 1.2s ease-in-out infinite; }}
    </style>
  </defs>

  <!-- Open left scoreboard (no outer box chrome) -->
  <text x="24" y="28" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="2" fill="{t['accent']}">// SCOREBOARD</text>
  <text x="480" y="28" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">ALL-TIME · SINCE {since}</text>
  <line x1="24" y1="38" x2="494" y2="38" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="24" y="37" width="60" height="2.5" fill="{t['accent']}"/>
  {"".join(row_svgs)}
  <line x1="24" y1="244" x2="494" y2="244" stroke="{t['border']}" stroke-width="1"/>
  <text x="24" y="258" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">TOTAL CONTRIBUTIONS: <tspan fill="{t['teal']}">{fmt_num(gh['cal_total'])}</tspan></text>
  <image href="{rank_icon_uri(rank_name)}" x="{480 - len(rank_name) * 7.5 - 64}" y="246" width="16" height="16" preserveAspectRatio="xMidYMid meet"/>
  <text x="480" y="258" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" fill="{rank_color}">RANK: {esc(rank_name)}</text>

  <!-- Right: Iconic Planted SPIKE panel -->
  <path d="{sp}" fill="{t['ink_panel']}" stroke="#FF4655" stroke-width="1.5"/>
  <text x="{sx + 20}" y="{sy + 26}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.8" fill="#FF4655">SPIKE PLANTED</text>
  <text x="{sx + sw - 18}" y="{sy + 26}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.2" fill="#2DD4BF">ACTIVE</text>

  {spike_graphic(sx + sw / 2, sy + 94, "#FF4655", "#2DD4BF")}

  <line x1="{sx + 24}" y1="{sy + 150}" x2="{sx + sw - 24}" y2="{sy + 150}" stroke="#253647" stroke-width="1"/>
  <text x="{sx + sw / 2}" y="{sy + 184}" text-anchor="middle" font-family="{FONT_SANS}" font-size="30" font-weight="900" fill="#F1EFEA">{gh['current_streak']}d</text>
  <text x="{sx + sw / 2}" y="{sy + 201}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1.6" fill="#FF4655">CURRENT STREAK</text>
  <text x="{sx + sw / 2}" y="{sy + 218}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="600" fill="#8B9AA8">BEST: {gh['longest_streak']} DAYS</text>
</svg>"""


# ---------------------------------------------------------------------------
# 5. LANGS — Buy-Phase Weapon Loadout Panel
# ---------------------------------------------------------------------------


def gen_langs(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 248
    langs = gh["langs"][:6]
    bar_x, bar_y, bar_w, bar_h = 18, 56, w - 36, 12

    segs = []
    cur_x = bar_x
    for i, lg in enumerate(langs):
        sw = max(4.0, (lg["pct"] / 100.0) * bar_w)
        if i == len(langs) - 1:
            sw = max(4.0, bar_x + bar_w - cur_x)
        segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{sw - 2:.1f}" height="{bar_h}" fill="{lg["color"]}"/>')
        cur_x += sw

    rows = []
    for i, lg in enumerate(langs):
        ry = 100 + i * 24
        fw = max(6.0, (lg["pct"] / 100.0) * 190)
        rows.append(
            f'<text x="18" y="{ry}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["muted"]}">0{i + 1}</text>'
            f'<text x="42" y="{ry}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["text"]}">{esc(lg["name"])}</text>'
            f'<rect x="148" y="{ry - 8}" width="190" height="7" fill="{t["bar_track"]}"/>'
            f'<rect x="148" y="{ry - 8}" width="{fw:.1f}" height="7" fill="{lg["color"]}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: lgBar 0.9s ease-out {i * 0.1:.2f}s both;"/>'
            f'<text x="{w - 18}" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="{t["text"]}">{lg["pct"]:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Primary Loadout Languages">
  <defs>
    <style>@keyframes lgBar {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}</style>
  </defs>
  <polygon points="0,0 {w - 20},0 {w},20 {w},40 0,40" fill="{t['ink_panel']}"/>
  <rect x="0" y="37" width="84" height="3" fill="{t['teal']}"/>
  <text x="18" y="25" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['ink_text']}">PRIMARY LOADOUT</text>
  <text x="{w - 22}" y="25" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="#2DD4BF">TOP LANGS</text>

  <rect x="0" y="40" width="{w}" height="{h - 40}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1"/>
  {"".join(segs)}
  {"".join(rows)}
</svg>"""


# ---------------------------------------------------------------------------
# 6. TROPHIES — Act Rank Diamond Pyramid (Open, No Box Shell!)
# ---------------------------------------------------------------------------


def gen_trophies(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 248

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
        ("PRS", fmt_num(gh["total_prs"]), *tier(gh["total_prs"], (20, 50, 120, 250))),
        ("REPOS", fmt_num(gh["total_repos"]), *tier(gh["total_repos"], (5, 15, 30, 50))),
        ("STREAK", f"{gh['longest_streak']}d", *tier(gh["longest_streak"], (10, 30, 60, 120))),
        ("FOLLOW", fmt_num(gh["followers"]), *tier(gh["followers"], (10, 25, 75, 200))),
    ]

    # Balanced 3x2 Act-Rank medal cards filling the full 412x248 panel evenly
    cw, ch = 122, 92
    gap_x, gap_y = 11, 12
    sx, sy = 12, 46
    items = []
    for idx, (label, val, tier_name, color) in enumerate(badges):
        ci = idx % 3
        ri = idx // 3
        bx = sx + ci * (cw + gap_x)
        by = sy + ri * (ch + gap_y)
        bp = chamfer_path(bx, by, cw, ch, cut=10)
        cx = bx + cw / 2
        r_uri = rank_icon_uri(tier_name)
        cls = ' class="crest-glow"' if tier_name in ("RADIANT", "IMMORTAL") else ""
        items.append(
            f'<path d="{bp}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="{bx}" y="{by + ch - 3}" width="{cw - 10}" height="3" fill="{color}"{cls}/>'
            f'<image href="{r_uri}" x="{cx - 17}" y="{by + 10}" width="34" height="34" preserveAspectRatio="xMidYMid meet"/>'
            f'<text x="{cx}" y="{by + 61}" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" font-weight="900" fill="{t["text"]}">{esc(val)}</text>'
            f'<text x="{cx}" y="{by + 76}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.8" fill="{color}">{esc(label)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Act Rank Milestones">
  <defs>
    <style>
      @keyframes crestGlow {{ 0%, 100% {{ opacity: 0.6; }} 50% {{ opacity: 1; }} }}
      .crest-glow {{ animation: crestGlow 2.2s ease-in-out infinite; }}
    </style>
  </defs>
  <text x="12" y="24" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['accent']}">// ACT RANK · MEDALS</text>
  <line x1="170" y1="20" x2="340" y2="20" stroke="{t['border']}" stroke-width="1" stroke-dasharray="3 4"/>
  <text x="{w - 12}" y="24" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">CAREER</text>
  {"".join(items)}
</svg>"""


# ---------------------------------------------------------------------------
# 7. REPOS — Tactical Map Route Strip (Sites A -> B -> C -> MID)
# ---------------------------------------------------------------------------


def gen_repos(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 212
    repos = gh["top_repos"][:4] or demo_github_data()["top_repos"]
    sites = ["A", "B", "C", "M"]
    max_c = max((r["commits"] for r in repos), default=1) or 1
    cw, ch = 408, 76
    gap_x, gap_y = 20, 16
    sx, sy = 2, 40
    cards = []

    for i, r in enumerate(repos):
        ci = i % 2
        ri = i // 2
        rx = sx + ci * (cw + gap_x)
        ry = sy + ri * (ch + gap_y)
        name = r["name"] if len(r["name"]) <= 28 else r["name"][:26] + ".."
        site_col = t["accent"] if i == 0 else t["teal"]
        sw = max(24.0, (r["commits"] / max_c) * (cw - 32))
        cards.append(
            f'<rect x="{rx}" y="{ry}" width="{cw}" height="{ch}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="{rx}" y="{ry}" width="4" height="{ch}" fill="{r["lang_color"]}"/>'
            f'<circle cx="{rx + 28}" cy="{ry + 32}" r="13" fill="{t["key_bg"]}" stroke="{site_col}" stroke-width="1.5"/>'
            f'<text x="{rx + 28}" y="{ry + 36}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="900" fill="{site_col}">{sites[i]}</text>'
            f'<text x="{rx + 54}" y="{ry + 30}" font-family="{FONT_MONO}" font-size="13.5" font-weight="800" fill="{t["text"]}">{esc(name)}</text>'
            f'<text x="{rx + 54}" y="{ry + 49}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t["muted"]}">● {esc(r["lang"])}   ★ {r["stars"]}   ⑂ {r["forks"]}</text>'
            f'<text x="{rx + cw - 18}" y="{ry + 32}" text-anchor="end" font-family="{FONT_SANS}" font-size="20" font-weight="900" fill="{site_col}">{r["commits"]}</text>'
            f'<text x="{rx + cw - 18}" y="{ry + 48}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" font-weight="800" letter-spacing="0.8" fill="{site_col if i == 0 else t["muted"]}">{"TOP FRAG" if i == 0 else "COMMITS"}</text>'
            f'<rect x="{rx + 16}" y="{ry + ch - 11}" width="{cw - 32}" height="3" fill="{t["bar_track"]}"/>'
            f'<rect x="{rx + 16}" y="{ry + ch - 11}" width="{sw:.1f}" height="3" fill="{r["lang_color"]}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: routeBar 1s ease-out {i * 0.12:.2f}s both;"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top Contributed Repos Map Strip">
  <defs>
    <style>@keyframes routeBar {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}</style>
  </defs>
  <text x="4" y="20" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="2" fill="{t['accent']}">// MAP CALLOUTS · TOP REPOS</text>
  <text x="{w - 4}" y="20" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">ALL-TIME ACTIVE</text>
  <line x1="4" y1="29" x2="{w - 4}" y2="29" stroke="{t['border']}" stroke-width="1" stroke-dasharray="4 4"/>
  {"".join(cards)}
</svg>"""


# ---------------------------------------------------------------------------
# 8. LEETCODE — The Range Shooting Target Ring
# ---------------------------------------------------------------------------


def gen_leetcode(lc: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 232
    total_pct = lc["solved_all"] / max(lc["total_all"], 1)
    circ = 2 * math.pi * 46
    offset = circ * (1.0 - min(1.0, max(0.05, total_pct)))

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

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="The Range LeetCode Stats">
  <defs>
    <style>
      @keyframes rngArc {{ from {{ stroke-dashoffset: {circ:.1f}; }} to {{ stroke-dashoffset: {offset:.1f}; }} }}
      @keyframes rngBar {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
      .rng-arc {{ animation: rngArc 1.3s ease-out forwards; }}
    </style>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{w - 2}" height="3" fill="{t['teal']}"/>
  <text x="20" y="28" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['teal']}">// THE RANGE</text>
  <text x="{w - 20}" y="28" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">LC/{esc(lc['username'])}</text>

  <!-- Concentric Range Shooting Target -->
  <g transform="translate(92, 134)">
    <circle r="60" fill="none" stroke="{t['border_soft']}" stroke-width="1"/>
    <circle r="46" fill="none" stroke="{t['bar_track']}" stroke-width="8"/>
    <circle r="46" fill="none" stroke="{t['teal']}" stroke-width="8" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{offset:.1f}" transform="rotate(-90)" class="rng-arc"/>
    <circle r="32" fill="none" stroke="{t['accent']}" stroke-width="1" stroke-dasharray="3 4" opacity="0.6"/>
    <line x1="-66" y1="0" x2="-52" y2="0" stroke="{t['accent']}" stroke-width="1.2"/>
    <line x1="52" y1="0" x2="66" y2="0" stroke="{t['accent']}" stroke-width="1.2"/>
    <line x1="0" y1="-66" x2="0" y2="-52" stroke="{t['accent']}" stroke-width="1.2"/>
    <line x1="0" y1="52" x2="0" y2="66" stroke="{t['accent']}" stroke-width="1.2"/>
    <text y="6" text-anchor="middle" font-family="{FONT_SANS}" font-size="26" font-weight="900" fill="{t['text']}">{lc['solved_all']}</text>
    <text y="22" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1" fill="{t['muted']}">HITS</text>
  </g>
  <text x="184" y="64" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1" fill="{t['muted']}">PRACTICE ACCURACY</text>
  {"".join(bar_svgs)}
</svg>"""


# ---------------------------------------------------------------------------
# 9. QUOTE — Minimal Floating Tactical Radio Comms (NO heavy card box!)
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
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tac-Timeout Comms Quote">
  <defs>
    <style>
      @keyframes eq {{ 0%, 100% {{ transform: scaleY(0.4); }} 50% {{ transform: scaleY(1); }} }}
      @keyframes cur {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    </style>
  </defs>
  <!-- Open left-accent radio strip -->
  <rect x="6" y="18" width="4" height="{h - 36}" fill="{t['accent']}"/>
  <text x="28" y="34" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['accent']}">// TAC-TIMEOUT · COMMS</text>
  <line x1="28" y1="48" x2="{w - 16}" y2="48" stroke="{t['border']}" stroke-width="1"/>
  {"".join(line_svgs)}
  <line x1="28" y1="194" x2="58" y2="194" stroke="{t['teal']}" stroke-width="2.5"/>
  <text x="68" y="198" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="1" fill="{t['teal']}">{esc(author.upper())}</text>
  <rect x="{68 + len(author) * 7.8 + 4}" y="188" width="7" height="11" fill="{t['accent']}" style="animation: cur 1s steps(1) infinite;"/>
  {"".join(eq)}
</svg>"""


# ---------------------------------------------------------------------------
# 10. TECHSTACK — Minimal Hairline-Divided Buy Phase Grid (NO boxy chrome!)
# ---------------------------------------------------------------------------


def gen_techstack(t: dict[str, str]) -> str:
    w, h = 840, 224
    rows = []
    for i, (num, cat, items) in enumerate(TECH_CATEGORIES):
        ry = 52 + i * 44
        if i > 0:
            rows.append(f'<line x1="10" y1="{ry - 10}" x2="{w - 10}" y2="{ry - 10}" stroke="{t["border_soft"]}" stroke-width="1"/>')
        rows.append(
            f'<text x="10" y="{ry + 16}" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="{t["accent"]}">{num}</text>'
            f'<text x="38" y="{ry + 16}" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="1.2" fill="{t["text"]}">{esc(cat)}</text>'
        )
        px = 148
        for item in items:
            pw = max(62, len(item) * 7.8 + 22)
            rows.append(
                f'<rect x="{px}" y="{ry - 1}" width="{pw}" height="26" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
                f'<text x="{px + pw / 2}" y="{ry + 16}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["text"]}">{esc(item)}</text>'
            )
            px += pw + 8

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Buy Phase Tech Stack">
  <text x="10" y="20" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="2" fill="{t['accent']}">// BUY PHASE · ARSENAL</text>
  <text x="{w - 10}" y="20" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">26 TOOLS EQUIPPED</text>
  <line x1="10" y1="30" x2="{w - 10}" y2="30" stroke="{t['border']}" stroke-width="1.2"/>
  {"".join(rows)}
</svg>"""


# ---------------------------------------------------------------------------
# 11. ARTICLE — High-Contrast Inverted Patch-Notes Diagonal Banner
# ---------------------------------------------------------------------------


def gen_article(t: dict[str, str]) -> str:
    w, h = 840, 108
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Patch Notes Medium Article">
  <defs>
    <clipPath id="art-clip-{t['mode']}"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>
    <style>@keyframes ctaPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.78; }} }}</style>
  </defs>
  <g clip-path="url(#art-clip-{t['mode']})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t['ink_panel']}"/>
    <polygon points="0,0 132,0 100,{h} 0,{h}" fill="#FF4655"/>
    <text x="20" y="42" font-family="{FONT_MONO}" font-size="10" font-weight="900" letter-spacing="1.5" fill="#FFFFFF">PATCH</text>
    <text x="20" y="64" font-family="{FONT_SANS}" font-size="22" font-weight="900" fill="#FFFFFF">NOTES</text>
    <text x="20" y="84" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1" fill="#FCECEE">MEDIUM ↗</text>

    <text x="148" y="44" font-family="{FONT_SANS}" font-size="17" font-weight="900" fill="#F1EFEA">{esc(ARTICLE_TITLE)}</text>
    <text x="148" y="70" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#9FB0BE">{esc(ARTICLE_SUB)}</text>

    <rect x="{w - 138}" y="36" width="114" height="36" fill="none" stroke="#2DD4BF" stroke-width="1.5" style="animation: ctaPulse 2.4s ease-in-out infinite;"/>
    <text x="{w - 81}" y="58" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.2" fill="#2DD4BF">READ ↗</text>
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
        write_svg(out_dir, f"hero-{mode}.svg", gen_hero(t))
        write_svg(out_dir, f"abilities-{mode}.svg", gen_abilities(t))
        write_svg(out_dir, f"social-linkedin-{mode}.svg", gen_social_pill("LINKEDIN", "↗", "#0A66C2", t))
        write_svg(out_dir, f"social-portfolio-{mode}.svg", gen_social_pill("PORTFOLIO", "↗", t["accent"], t))
        write_svg(out_dir, f"social-instagram-{mode}.svg", gen_social_pill("INSTAGRAM", "↗", "#E4405F", t))
        write_svg(out_dir, f"social-medium-{mode}.svg", gen_social_pill("MEDIUM", "↗", t["teal"], t))
        write_svg(out_dir, f"stats-{mode}.svg", gen_stats(gh, t))
        write_svg(out_dir, f"langs-{mode}.svg", gen_langs(gh, t))
        write_svg(out_dir, f"trophies-{mode}.svg", gen_trophies(gh, t))
        write_svg(out_dir, f"repos-{mode}.svg", gen_repos(gh, t))
        write_svg(out_dir, f"leetcode-{mode}.svg", gen_leetcode(lc, t))
        write_svg(out_dir, f"quote-{mode}.svg", gen_quote(t))
        write_svg(out_dir, f"techstack-{mode}.svg", gen_techstack(t))
        write_svg(out_dir, f"article-{mode}.svg", gen_article(t))

    print(f"Generated {len(list(out_dir.glob('*.svg')))} SVG files in {out_dir}/")


if __name__ == "__main__":
    main()
