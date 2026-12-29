#!/usr/bin/env python3
"""In-house Valorant-inspired SVG generator for PranayD1807's GitHub profile.

Fetches ALL-TIME GitHub contributions (multi-year batched GraphQL) and live
LeetCode stats, rendering spacious, high-contrast dark ("Radianite") and light
("Protocol") Agent Dossier SVGs using only the Python standard library.
"""

from __future__ import annotations

import argparse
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
AGENT_ROLE = "SENTINEL // FULL-STACK"
AGENT_NO = "AGENT 07"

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
        "desc": "Reliable Kotlin & Android SDK streams in locked state.",
        "tag": "KOTLIN · BLE",
    },
    {
        "key": "E",
        "type": "SIGNATURE",
        "name": "FULL-STACK WALL",
        "desc": "Crisp web & mobile UIs with Next.js, React, Flutter & TS.",
        "tag": "WEB · MOBILE",
    },
    {
        "key": "C",
        "type": "TACTICAL",
        "name": "SERVICE MESH",
        "desc": "Low-latency gRPC APIs, Node.js, Python, Firebase & AWS.",
        "tag": "gRPC · CLOUD",
    },
    {
        "key": "X",
        "type": "ULTIMATE",
        "name": "CLUTCH DEPLOY",
        "desc": "Builds, debugs, ships prod, and queues up in one sitting.",
        "tag": "7 / 7 READY",
    },
]

ARTICLE_TITLE = "Reliable BLE Scanning in Background/Locked State on Android"
ARTICLE_SUB = "Overcoming OS restrictions to build robust background BLE scanners."

TECH_CATEGORIES: list[tuple[str, list[str]]] = [
    ("MOBILE & ANDROID", ["Kotlin", "Android", "Flutter", "Dart", "Java"]),
    ("FRONTEND & WEB", ["Next.js", "React", "TypeScript", "JavaScript", "Tailwind", "HTML5", "CSS3"]),
    ("BACKEND & CLOUD", ["Node.js", "Express", "Python", "MongoDB", "MySQL", "Firebase", "AWS", "gRPC"]),
    ("DEVOPS & TOOLS", ["Git", "GH Actions", "Docker", "Postman", "Vercel", "Figma"]),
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
# Refined Color Themes (Valorant-inspired, calm & spacious contrast)
# ---------------------------------------------------------------------------
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "mode": "dark",
        "bg": "#0B1218",
        "surface": "#111C26",
        "surface_alt": "#162330",
        "header_bg": "#101A24",
        "header_text": "#FF4655",
        "header_muted": "#7C8C99",
        "border": "#1F3040",
        "shadow": "#05090D",
        "grid": "#131F2B",
        "text": "#F1EFEA",
        "muted": "#8B9AA8",
        "accent": "#FF4655",
        "accent_soft": "#2A151B",
        "teal": "#2DD4BF",
        "teal_soft": "#0D2B2A",
        "gold": "#F5C451",
        "silver": "#B4C2CF",
        "bronze": "#D08B60",
        "green": "#34D399",
        "amber": "#FBBF24",
        "red_bar": "#FB7185",
        "bar_track": "#1A2836",
        "key_bg": "#0B1218",
        "key_text": "#F1EFEA",
    },
    "light": {
        "mode": "light",
        "bg": "#FAFAF8",
        "surface": "#FFFFFF",
        "surface_alt": "#F1EFEA",
        "header_bg": "#141E28",
        "header_text": "#FF5B69",
        "header_muted": "#A9B5C0",
        "border": "#DFDBD2",
        "shadow": "#141E28",
        "grid": "#EEEDE8",
        "text": "#141E28",
        "muted": "#52606D",
        "accent": "#DC2638",
        "accent_soft": "#FDF0F1",
        "teal": "#0D9488",
        "teal_soft": "#E6F7F5",
        "gold": "#B45309",
        "silver": "#475569",
        "bronze": "#9A4A21",
        "green": "#059669",
        "amber": "#D97706",
        "red_bar": "#DC2638",
        "bar_track": "#E6E3DC",
        "key_bg": "#141E28",
        "key_text": "#FFFFFF",
    },
}

FONT_SANS = "'Segoe UI', 'Inter', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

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


def corner_brackets(w: float, h: float, pad: float = 10, size: float = 9, color: str = "#2DD4BF") -> str:
    return (
        f'<path d="M {pad},{pad + size} L {pad},{pad} L {pad + size},{pad}" '
        f'fill="none" stroke="{color}" stroke-width="1.5" opacity="0.85"/>'
        f'<path d="M {w - pad - size},{h - pad} L {w - pad},{h - pad} L {w - pad},{h - pad - size}" '
        f'fill="none" stroke="{color}" stroke-width="1.5" opacity="0.85"/>'
    )


def tactical_card_shell(w: int, h: int, t: dict[str, str], tag: str, cut: int = 15, right_tag: str = "") -> str:
    outer = chamfer_path(1, 1, w - 6, h - 6, cut=cut)
    shadow = chamfer_path(5, 5, w - 6, h - 6, cut=cut)
    uid = abs(hash((w, h, tag, t["mode"]))) % 100000
    grid_id = f"grid-{uid}"
    clip_id = f"clip-{uid}"
    shadow_op = "0.09" if t["mode"] == "light" else "0.45"

    right_svg = ""
    if right_tag:
        right_svg = (
            f'<text x="{w - 28}" y="26" text-anchor="end" font-family="{FONT_MONO}" '
            f'font-size="10" font-weight="600" letter-spacing="1.4" fill="{t["header_muted"]}">{esc(right_tag)}</text>'
        )

    return f"""
  <defs>
    <clipPath id="{clip_id}">
      <path d="{outer}"/>
    </clipPath>
    <pattern id="{grid_id}" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
  </defs>
  <path d="{shadow}" fill="{t['shadow']}" opacity="{shadow_op}"/>
  <path d="{outer}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.3"/>
  <g clip-path="url(#{clip_id})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{grid_id})" opacity="0.5"/>
    <rect x="0" y="0" width="{w}" height="40" fill="{t['header_bg']}"/>
    <rect x="0" y="0" width="4" height="{h}" fill="{t['accent']}"/>
    <line x1="0" y1="40" x2="{w}" y2="40" stroke="{t['border']}" stroke-width="1"/>
    <rect x="24" y="39" width="44" height="2" fill="{t['accent']}"/>
  </g>
  <text x="24" y="26" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['header_text']}">{esc(tag)}</text>
  {right_svg}
  {corner_brackets(w - 5, h - 5, pad=10, size=8, color=t['teal'])}
"""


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


# ---------------------------------------------------------------------------
# Data Fetching (ALL-TIME GitHub GraphQL + LeetCode GraphQL)
# ---------------------------------------------------------------------------


def http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 25) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_streaks_from_days(day_counts: dict[str, int]) -> tuple[int, int, int]:
    """Compute (current_streak, longest_streak, total_contributions) across all-time days."""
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

    # Step 1: Fetch profile metadata, repos, languages, and all contribution years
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
          commitContributionsByRepository(maxRepositories: 20) {
            repository {
              name
              stargazerCount
              forkCount
              isPrivate
              primaryLanguage { name color }
            }
            contributions { totalCount }
          }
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

        # Step 2: Fetch every contribution year in a single aliased GraphQL query
        year_blocks = []
        for y in years:
            year_blocks.append(f"""
            y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") {{
              totalCommitContributions
              restrictedContributionsCount
              totalPullRequestContributions
              totalIssueContributions
              contributionCalendar {{
                weeks {{
                  contributionDays {{
                    date
                    contributionCount
                  }}
                }}
              }}
              commitContributionsByRepository(maxRepositories: 15) {{
                repository {{
                  name
                  stargazerCount
                  forkCount
                  isPrivate
                  primaryLanguage {{ name color }}
                }}
                contributions {{ totalCount }}
              }}
            }}
            """)

        all_time_query = f"""
        query($login: String!) {{
          user(login: $login) {{
            {"".join(year_blocks)}
          }}
        }}
        """
        at_res = http_post_json(
            "https://api.github.com/graphql",
            {"query": all_time_query, "variables": {"login": username}},
            headers,
        )
        at_user = (at_res.get("data") or {}).get("user") or {}

        total_commits = 0
        total_prs = 0
        total_issues = 0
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
                rname = repo["name"]
                if rname not in repo_agg:
                    repo_agg[rname] = {
                        "name": rname,
                        "stars": repo["stargazerCount"],
                        "forks": repo["forkCount"],
                        "commits": 0,
                        "lang": (repo.get("primaryLanguage") or {}).get("name", "Code"),
                        "lang_color": (repo.get("primaryLanguage") or {}).get("color") or "#64748B",
                    }
                repo_agg[rname]["commits"] += int(item["contributions"]["totalCount"])

        cur_streak, long_streak, cal_total = compute_streaks_from_days(day_counts)

        repos_nodes = user["repositories"]["nodes"]
        total_stars = sum(r["stargazerCount"] for r in repos_nodes)
        lang_bytes: dict[str, int] = {}
        for r in repos_nodes:
            for edge in r.get("languages", {}).get("edges", []):
                lname = edge["node"]["name"]
                lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])

        top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:6]
        total_lang_bytes = sum(b for _, b in top_langs) or 1
        langs = [
            {
                "name": name,
                "pct": round(size * 100.0 / total_lang_bytes, 1),
                "color": LANG_COLORS.get(name, "#64748B"),
            }
            for name, size in top_langs
        ]

        top_repos = sorted(repo_agg.values(), key=lambda r: r["commits"], reverse=True)[:4]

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
            "top_repos": top_repos,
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
        submitStats {
          acSubmissionNum { difficulty count }
        }
      }
    }
    """
    try:
        res = http_post_json(
            "https://leetcode.com/graphql",
            {"query": query, "variables": {"username": username}},
            {
                "Content-Type": "application/json",
                "Referer": f"https://leetcode.com/{username}/",
                "User-Agent": "Mozilla/5.0 (compatible; PranayD1807-Profile-Bot/1.0)",
            },
        )
        data = res.get("data") or {}
        mu = data.get("matchedUser")
        if not mu:
            print("[warn] LeetCode user data missing; using fallback.")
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
    except Exception as exc:
        print(f"[warn] LeetCode API failed ({exc}); using fallback.")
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
# SVG Generators (Spacious & Breathing Layout)
# ---------------------------------------------------------------------------


def gen_hero(t: dict[str, str]) -> str:
    w, h = 840, 248
    outer = chamfer_path(1, 1, w - 6, h - 6, cut=22)
    shadow = chamfer_path(5, 5, w - 6, h - 6, cut=22)
    mode = t["mode"]
    grid_id = f"hero-grid-{mode}"
    clip_id = f"hero-clip-{mode}"
    is_light = mode == "light"
    header_fill = "#141E28" if is_light else "#101A24"
    sub_meta = "#CBD5E1" if is_light else t["muted"]
    shadow_op = "0.10" if is_light else "0.45"

    role_svg_items = []
    total_dur = len(ROLE_LINES) * 3.6
    for i, line in enumerate(ROLE_LINES):
        delay = i * 3.6
        role_svg_items.append(
            f'<text x="52" y="164" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" '
            f'letter-spacing="1.4" fill="{t["teal"]}" opacity="0" '
            f'style="animation: roleCycle {total_dur:.1f}s linear {delay:.1f}s infinite;">{esc(line)}</text>'
        )

    pills = [(AGENT_NO, t["accent"]), (AGENT_ROLE, t["teal"]), ("VIGOCARE", t["border"])]
    px = 52
    pill_svgs = []
    for label, col in pills:
        pw = len(label) * 7.8 + 30
        pill_path = chamfer_path(px, 188, pw, 28, cut=6)
        text_col = t["text"] if col == t["border"] else col
        fill_col = t["surface"] if is_light else t["surface_alt"]
        pill_svgs.append(
            f'<path d="{pill_path}" fill="{fill_col}" stroke="{col}" stroke-width="1.2"/>'
            f'<text x="{px + pw / 2}" y="206" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="10" font-weight="800" letter-spacing="1.2" fill="{text_col}">{esc(label)}</text>'
        )
        px += pw + 12

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(DISPLAY_NAME)}">
  <defs>
    <clipPath id="{clip_id}"><path d="{outer}"/></clipPath>
    <pattern id="{grid_id}" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
    <linearGradient id="heroGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{'0.05' if is_light else '0.14'}"/>
      <stop offset="60%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['teal']}" stop-opacity="{'0.06' if is_light else '0.10'}"/>
    </linearGradient>
    <style>
      @keyframes roleCycle {{
        0% {{ opacity: 0; transform: translateY(5px); }}
        6% {{ opacity: 1; transform: translateY(0); }}
        28% {{ opacity: 1; transform: translateY(0); }}
        33.3% {{ opacity: 0; transform: translateY(-5px); }}
        100% {{ opacity: 0; }}
      }}
      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.3; }}
      }}
      @keyframes scanLine {{
        0% {{ transform: translateX(-180px); opacity: 0; }}
        15% {{ opacity: 0.8; }}
        85% {{ opacity: 0.8; }}
        100% {{ transform: translateX({w + 60}px); opacity: 0; }}
      }}
      @keyframes spinSlow {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes pingRing {{
        0% {{ transform: scale(0.75); opacity: 0.75; }}
        100% {{ transform: scale(1.45); opacity: 0; }}
      }}
      @keyframes radarSweep {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      .reticle-spin {{ transform-box: fill-box; transform-origin: center; animation: spinSlow 24s linear infinite; }}
      .radar-sweep {{ transform-box: fill-box; transform-origin: center; animation: radarSweep 6s linear infinite; }}
      .ping {{ transform-box: fill-box; transform-origin: center; animation: pingRing 2.6s ease-out infinite; }}
    </style>
  </defs>

  <path d="{shadow}" fill="{t['shadow']}" opacity="{shadow_op}"/>
  <path d="{outer}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.4"/>

  <g clip-path="url(#{clip_id})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{grid_id})" opacity="0.55"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#heroGrad-{mode})"/>

    <rect x="0" y="0" width="{w}" height="44" fill="{header_fill}"/>
    <rect x="0" y="42" width="{w}" height="2" fill="{t['accent']}"/>
    <rect x="0" y="0" width="6" height="{h}" fill="{t['accent']}"/>

    <text x="{w - 32}" y="220" text-anchor="end" font-family="{FONT_SANS}" font-size="68" font-weight="900" letter-spacing="10" fill="{t['border']}" opacity="{'0.22' if is_light else '0.18'}">{esc(CALLSIGN)}</text>

    <polygon points="{w - 155},44 {w - 75},44 {w},119 {w},168" fill="{t['accent']}" opacity="{'0.05' if is_light else '0.08'}"/>
    <rect x="0" y="42" width="140" height="2.5" fill="{t['teal']}" style="animation: scanLine 5.5s ease-in-out infinite;"/>
  </g>

  <g transform="translate({w - 110}, 136)">
    <!-- Subtle Valorant minimap site corridors -->
    <g opacity="{'0.22' if is_light else '0.18'}" stroke="{t['muted']}" stroke-width="1" fill="none">
      <rect x="-56" y="-44" width="30" height="22"/>
      <rect x="24" y="-36" width="26" height="26"/>
      <rect x="-18" y="18" width="38" height="20"/>
      <path d="M -26,-33 L 24,-23 M -41,-22 L -41,28 L -18,28 M 37,-10 L 37,28 L 20,28"/>
      <text x="-44" y="-29" font-family="{FONT_MONO}" font-size="8" font-weight="800" fill="{t['accent']}" stroke="none">A</text>
      <text x="34" y="-19" font-family="{FONT_MONO}" font-size="8" font-weight="800" fill="{t['teal']}" stroke="none">B</text>
    </g>
    <!-- Radar sweep cone -->
    <path d="M 0,0 L 0,-42 A 42,42 0 0 1 30,-30 Z" fill="{t['teal']}" opacity="0.14" class="radar-sweep"/>
    <circle r="44" fill="none" stroke="{t['border']}" stroke-width="1.2" opacity="0.65"/>
    <circle r="34" fill="none" stroke="{t['accent']}" stroke-width="1.4" stroke-dasharray="10 7" class="reticle-spin"/>
    <circle r="22" fill="none" stroke="{t['teal']}" stroke-width="1.3" opacity="0.75"/>
    <circle r="14" fill="none" stroke="{t['accent']}" stroke-width="1.4" class="ping"/>
    <circle r="3.5" fill="{t['accent']}"/>
    <line x1="-54" y1="0" x2="-28" y2="0" stroke="{t['accent']}" stroke-width="1.3" opacity="0.8"/>
    <line x1="28" y1="0" x2="54" y2="0" stroke="{t['accent']}" stroke-width="1.3" opacity="0.8"/>
    <line x1="0" y1="-54" x2="0" y2="-28" stroke="{t['accent']}" stroke-width="1.3" opacity="0.8"/>
    <line x1="0" y1="28" x2="0" y2="54" stroke="{t['accent']}" stroke-width="1.3" opacity="0.8"/>
  </g>

  <text x="{w - 28}" y="232" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1.4" fill="{t['muted']}" opacity="0.75">MAP: DEV_GRID // SITE A</text>

  <text x="52" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="2.2" fill="#FF5B69">// AGENT DOSSIER</text>
  <text x="206" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="1.6" fill="{sub_meta}">CALLSIGN: {esc(CALLSIGN)}</text>

  <circle cx="{w - 208}" cy="23" r="4" fill="#34D399" style="animation: pulseDot 1.8s ease-in-out infinite;"/>
  <text x="{w - 28}" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.4" fill="#34D399">AGENT SELECT · READY</text>

  <text x="50" y="118" font-family="{FONT_SANS}" font-size="48" font-weight="900" letter-spacing="2.2" fill="{t['text']}">{esc(DISPLAY_NAME)}</text>
  <rect x="52" y="132" width="120" height="3.5" fill="{t['accent']}"/>
  <rect x="178" y="132" width="28" height="3.5" fill="{t['teal']}"/>
  <rect x="212" y="132" width="8" height="3.5" fill="{t['text']}" opacity="0.35"/>

  {"".join(role_svg_items)}
  {"".join(pill_svgs)}

  {corner_brackets(w - 5, h - 5, pad=12, size=11, color=t['teal'])}
</svg>"""


def gen_abilities(t: dict[str, str]) -> str:
    w, h = 840, 228
    shell = tactical_card_shell(w, h, t, "// AGENT KIT · ABILITIES", cut=16, right_tag="Q · E · C · X LOADOUT")

    card_w = 184
    gap = 18
    start_x = 24
    slots = []
    for i, ab in enumerate(ABILITIES):
        is_ult = ab["key"] == "X"
        x = start_x + i * (card_w + gap)
        y = 60
        ch = 144
        accent = t["gold"] if is_ult else (t["accent"] if ab["key"] == "E" else t["teal"])
        border_col = accent if is_ult else t["border"]
        cp = chamfer_path(x, y, card_w, ch, cut=10)
        kp = chamfer_path(x + 14, y + 14, 28, 24, cut=4)
        desc_lines = wrap_text(ab["desc"], max_chars=21, max_lines=2)
        desc_svg = "".join(
            f'<text x="{x + 14}" y="{y + 96 + li * 15}" font-family="{FONT_SANS}" font-size="10" fill="{t["muted"]}">{esc(ln)}</text>'
            for li, ln in enumerate(desc_lines)
        )

        if is_ult:
            pip_els = [
                f'<rect x="{x + 14 + p_i * 15}" y="{y + ch - 20}" width="11" height="5" fill="{accent}" opacity="0.25" '
                f'style="animation: ultPip 2.8s ease-in-out {p_i * 0.16:.2f}s infinite;"/>'
                for p_i in range(7)
            ]
            pips_svg = "".join(pip_els)
        else:
            pips_svg = (
                f'<rect x="{x + 14}" y="{y + ch - 20}" width="{card_w - 28}" height="4" fill="{t["bar_track"]}"/>'
                f'<rect x="{x + 14}" y="{y + ch - 20}" width="84" height="4" fill="{accent}"/>'
            )

        icon_cls = ' class="ult-pulse"' if is_ult else ""
        slots.append(
            f'<path d="{cp}" fill="{t["surface"]}" stroke="{border_col}" stroke-width="{"1.5" if is_ult else "1.1"}"/>'
            f'<path d="{kp}" fill="{t["key_bg"]}"/>'
            f'<text x="{x + 28}" y="{y + 30}" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="900" fill="{t["key_text"]}">{esc(ab["key"])}</text>'
            f'<text x="{x + 50}" y="{y + 24}" font-family="{FONT_MONO}" font-size="8.5" font-weight="800" letter-spacing="1" fill="{accent}">{esc(ab["type"])}</text>'
            f'<text x="{x + 50}" y="{y + 36}" font-family="{FONT_MONO}" font-size="8" fill="{t["muted"]}">{esc(ab["tag"])}</text>'
            f'<g{icon_cls}>{ability_icon(ab["key"], x + card_w - 28, y + 29, accent)}</g>'
            f'<line x1="{x + 14}" y1="{y + 52}" x2="{x + card_w - 14}" y2="{y + 52}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<text x="{x + 14}" y="{y + 74}" font-family="{FONT_SANS}" font-size="13.5" font-weight="900" letter-spacing="0.5" fill="{t["text"]}">{esc(ab["name"])}</text>'
            f'{desc_svg}'
            f'{pips_svg}'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Agent Abilities Kit">
  <defs>
    <style>
      @keyframes ultPip {{
        0%, 100% {{ opacity: 0.25; }}
        40%, 70% {{ opacity: 1; }}
      }}
      @keyframes ultPulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.55; }}
      }}
      .ult-pulse {{ animation: ultPulse 2.2s ease-in-out infinite; }}
    </style>
  </defs>
  {shell}
  {"".join(slots)}
</svg>"""


def gen_social_pill(label: str, sub: str, accent: str, t: dict[str, str]) -> str:
    w = max(142, len(label) * 9 + 50)
    h = 36
    outer = chamfer_path(1, 1, w - 4, h - 4, cut=7)
    shadow = chamfer_path(3, 3, w - 4, h - 4, cut=7)
    shadow_op = "0.09" if t["mode"] == "light" else "0.40"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <path d="{shadow}" fill="{t['shadow']}" opacity="{shadow_op}"/>
  <path d="{outer}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="4" height="{h - 10}" fill="{accent}"/>
  <polygon points="17,13 23,18 17,23" fill="{accent}"/>
  <text x="32" y="22" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" letter-spacing="1.2" fill="{t['text']}">{esc(label)}</text>
  <text x="{w - 13}" y="22" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">{esc(sub)}</text>
</svg>"""


def gen_stats(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 252
    rank_name, rank_color = compute_rank(
        gh["total_commits"], gh["total_stars"], gh["total_prs"], gh["longest_streak"]
    )
    since = gh.get("since_year", 2021)
    shell = tactical_card_shell(w, h, t, "// 01 · COMBAT RECORD", cut=16, right_tag=f"ALL-TIME · SINCE {since}")

    metrics = [
        ("COMMITS", fmt_num(gh["total_commits"]), t["accent"]),
        ("STARS", fmt_num(gh["total_stars"]), t["gold"]),
        ("PULL REQUESTS", fmt_num(gh["total_prs"]), t["teal"]),
        ("ISSUES", fmt_num(gh["total_issues"]), t["text"]),
        ("REPOSITORIES", fmt_num(gh["total_repos"]), t["text"]),
        ("FOLLOWERS", fmt_num(gh["followers"]), t["text"]),
    ]

    cells = []
    for idx, (label, val, col) in enumerate(metrics):
        col_i = idx % 3
        row_i = idx // 3
        cx = 26 + col_i * 170
        cy = 64 + row_i * 84
        p = chamfer_path(cx, cy, 154, 68, cut=9)
        delay = idx * 0.08
        cells.append(
            f'<g style="animation: tileIn 0.6s ease-out {delay:.2f}s both;">'
            f'<path d="{p}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="{cx}" y="{cy}" width="3.5" height="30" fill="{col}"/>'
            f'<rect x="{cx + 132}" y="{cy + 10}" width="10" height="2.5" fill="{col}" opacity="0.7"/>'
            f'<text x="{cx + 16}" y="{cy + 23}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.1" fill="{t["muted"]}">{esc(label)}</text>'
            f'<text x="{cx + 16}" y="{cy + 53}" font-family="{FONT_SANS}" font-size="26" font-weight="900" fill="{t["text"]}">{esc(val)}</text>'
            f'</g>'
        )

    rx, ry, rw, rh = 544, 64, 268, 152
    rp = chamfer_path(rx, ry, rw, rh, cut=12)
    cur = gh["current_streak"]
    lng = gh["longest_streak"]
    ratio = min(1.0, cur / max(lng, 1)) if lng > 0 else 0.0
    circ = 2 * math.pi * 40
    target_offset = circ * (1.0 - ratio)
    # Score-based progress bar to next rank tier
    score = gh["total_commits"] * 0.4 + gh["total_stars"] * 15 + gh["total_prs"] * 8 + gh["longest_streak"] * 4
    rank_pct = min(1.0, max(0.12, (score % 350) / 350.0)) if score < 1500 else 1.0

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub All-Time Combat Record">
  <defs>
    <style>
      @keyframes tileIn {{
        from {{ opacity: 0; transform: translateY(6px); }}
        to {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes drawStreak {{
        from {{ stroke-dashoffset: {circ:.1f}; }}
        to {{ stroke-dashoffset: {target_offset:.1f}; }}
      }}
      @keyframes pulseLive {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.25; }}
      }}
      @keyframes barFill {{
        from {{ transform: scaleX(0); }}
        to {{ transform: scaleX(1); }}
      }}
      .streak-arc {{ animation: drawStreak 1.4s ease-out forwards; }}
      .live-dot {{ animation: pulseLive 1.8s ease-in-out infinite; }}
      .rank-bar {{ transform-box: fill-box; transform-origin: left center; animation: barFill 1.2s ease-out 0.3s both; }}
    </style>
  </defs>
  {shell}
  {"".join(cells)}

  <path d="{rp}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <!-- Subtle planted Spike emblem -->
  <g transform="translate({rx + 20}, {ry + 21})" class="live-dot">
    <polygon points="0,-6 5,0 0,6 -5,0" fill="none" stroke="{t['accent']}" stroke-width="1.4"/>
    <circle r="1.8" fill="{t['accent']}"/>
  </g>
  <text x="{rx + 32}" y="{ry + 26}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.2" fill="{t['accent']}">SPIKE · STREAK</text>
  <text x="{rx + rw - 18}" y="{ry + 26}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="900" letter-spacing="1" fill="{rank_color}">{esc(rank_name)}</text>

  <g transform="translate({rx + 68}, {ry + 88})">
    <circle r="46" fill="none" stroke="{t['border']}" stroke-width="1.2" stroke-dasharray="2 6" opacity="0.7"/>
    <circle r="40" fill="none" stroke="{t['bar_track']}" stroke-width="7"/>
    <circle r="40" fill="none" stroke="{t['accent']}" stroke-width="7"
            stroke-dasharray="{circ:.1f}" stroke-dashoffset="{target_offset:.1f}"
            transform="rotate(-90)" class="streak-arc"/>
    <text y="6" text-anchor="middle" font-family="{FONT_SANS}" font-size="25" font-weight="900" fill="{t['text']}">{cur}</text>
    <text y="22" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1" fill="{t['muted']}">DAYS</text>
  </g>

  <text x="{rx + 128}" y="{ry + 68}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">LONGEST STREAK</text>
  <text x="{rx + 128}" y="{ry + 90}" font-family="{FONT_SANS}" font-size="21" font-weight="900" fill="{t['teal']}">{lng} days</text>
  <text x="{rx + 128}" y="{ry + 114}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">ALL-TIME CONTRIBS</text>
  <text x="{rx + 128}" y="{ry + 134}" font-family="{FONT_SANS}" font-size="17" font-weight="900" fill="{t['text']}">{fmt_num(gh['cal_total'])}</text>

  <!-- Subtle bottom rank charge bar -->
  <rect x="{rx + 18}" y="{ry + rh - 10}" width="{rw - 36}" height="3" fill="{t['bar_track']}"/>
  <rect x="{rx + 18}" y="{ry + rh - 10}" width="{(rw - 36) * rank_pct:.1f}" height="3" fill="{rank_color}" class="rank-bar"/>
</svg>"""


def gen_langs(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 252
    shell = tactical_card_shell(w, h, t, "// 02 · LOADOUT", cut=14, right_tag="TOP LANGS")
    langs = gh["langs"][:6]

    bar_x, bar_y, bar_w, bar_h = 24, 62, w - 52, 10
    segs = []
    cur_x = bar_x
    for i, lg in enumerate(langs):
        sw = max(3.0, (lg["pct"] / 100.0) * bar_w)
        if i == len(langs) - 1:
            sw = max(3.0, bar_x + bar_w - cur_x)
        segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{lg["color"]}"/>')
        cur_x += sw

    rows = []
    for i, lg in enumerate(langs):
        ry = 98 + i * 25
        fill_w = max(4.0, (lg["pct"] / 100.0) * 176)
        delay = i * 0.10
        rows.append(
            f'<rect x="24" y="{ry - 9}" width="8" height="8" fill="{lg["color"]}"/>'
            f'<text x="40" y="{ry}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["text"]}">{esc(lg["name"])}</text>'
            f'<rect x="150" y="{ry - 8}" width="176" height="6.5" fill="{t["bar_track"]}"/>'
            f'<rect x="150" y="{ry - 8}" width="{fill_w:.1f}" height="6.5" fill="{lg["color"]}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: barGrow 0.9s ease-out {delay:.2f}s both;"/>'
            f'<text x="{w - 28}" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["muted"]}">{lg["pct"]:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top Languages">
  <defs>
    <style>
      @keyframes barGrow {{
        from {{ transform: scaleX(0); opacity: 0.4; }}
        to {{ transform: scaleX(1); opacity: 1; }}
      }}
    </style>
  </defs>
  {shell}
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{t['bar_track']}"/>
  {"".join(segs)}
  {"".join(rows)}
</svg>"""


def gen_trophies(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 252
    shell = tactical_card_shell(w, h, t, "// 03 · MEDALS", cut=14, right_tag="MILESTONES")

    def tier(val: int, thresholds: tuple[int, int, int, int]) -> tuple[str, str]:
        if val >= thresholds[3]:
            return "RADIANT", t["gold"]
        if val >= thresholds[2]:
            return "IMMORTAL", t["accent"]
        if val >= thresholds[1]:
            return "DIAMOND", t["teal"]
        if val >= thresholds[0]:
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

    cells = []
    for idx, (label, val, tier_name, color) in enumerate(badges):
        ci = idx % 3
        ri = idx // 3
        bx = 24 + ci * 124
        by = 62 + ri * 88
        bp = chamfer_path(bx, by, 110, 74, cut=8)
        cx, cy = bx + 55, by + 26
        hex_pts = f"{cx},{cy - 13} {cx + 11.5},{cy - 6.5} {cx + 11.5},{cy + 6.5} {cx},{cy + 13} {cx - 11.5},{cy + 6.5} {cx - 11.5},{cy - 6.5}"
        glow_cls = ' class="medal-glow"' if tier_name in ("RADIANT", "IMMORTAL") else ""
        cells.append(
            f'<path d="{bp}" fill="{t["surface"]}" stroke="{color}" stroke-width="1.2" stroke-opacity="0.85"/>'
            f'<polygon points="{hex_pts}" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-width="1.3"{glow_cls}/>'
            f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="900" fill="{color}">{esc(val)}</text>'
            f'<text x="{cx}" y="{by + 53}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="800" letter-spacing="0.8" fill="{t["text"]}">{esc(label)}</text>'
            f'<text x="{cx}" y="{by + 65}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.5" font-weight="800" letter-spacing="0.9" fill="{color}">{esc(tier_name)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Milestones">
  <defs>
    <style>
      @keyframes medalGlow {{
        0%, 100% {{ fill-opacity: 0.14; stroke-opacity: 0.75; }}
        50% {{ fill-opacity: 0.34; stroke-opacity: 1; }}
      }}
      .medal-glow {{ animation: medalGlow 2.4s ease-in-out infinite; }}
    </style>
  </defs>
  {shell}
  {"".join(cells)}
</svg>"""


def gen_repos(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 222
    shell = tactical_card_shell(w, h, t, "// 04 · TOP CONTRIBUTED OPS", cut=16, right_tag="ALL-TIME ACTIVE")
    repos = gh["top_repos"][:4] or demo_github_data()["top_repos"]

    site_tags = ["A", "B", "C", "M"]
    max_commits = max((r["commits"] for r in repos), default=1) or 1
    cards = []
    for i, r in enumerate(repos):
        ci = i % 2
        ri = i // 2
        rx = 26 + ci * 402
        ry = 62 + ri * 74
        rp = chamfer_path(rx, ry, 384, 60, cut=10)
        name = r["name"] if len(r["name"]) <= 24 else r["name"][:22] + ".."
        share_w = max(24.0, (r["commits"] / max_commits) * 352)
        delay = i * 0.12
        top_tag = "TOP FRAG" if i == 0 else "COMMITS"
        spike_mark = (
            f'<polygon points="{rx + 302},{ry + 41} {rx + 305.5},{ry + 37.5} {rx + 309},{ry + 41} {rx + 305.5},{ry + 44.5}" '
            f'fill="{t["accent"]}" opacity="0.9"/>'
            if i == 0
            else ""
        )
        cards.append(
            f'<path d="{rp}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="{rx}" y="{ry}" width="4" height="60" fill="{r["lang_color"]}"/>'
            f'<rect x="{rx + 14}" y="{ry + 13}" width="20" height="20" fill="{t["key_bg"]}"/>'
            f'<text x="{rx + 24}" y="{ry + 27}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="900" fill="{t["accent"] if i == 0 else t["teal"]}">{site_tags[i]}</text>'
            f'<text x="{rx + 42}" y="{ry + 27}" font-family="{FONT_MONO}" font-size="13.5" font-weight="800" fill="{t["text"]}">{esc(name)}</text>'
            f'<text x="{rx + 42}" y="{ry + 45}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t["muted"]}">● {esc(r["lang"])}   ★ {r["stars"]}   ⑂ {r["forks"]}</text>'
            f'<text x="{rx + 366}" y="{ry + 29}" text-anchor="end" font-family="{FONT_SANS}" font-size="18" font-weight="900" fill="{t["accent"]}">{r["commits"]}</text>'
            f'{spike_mark}'
            f'<text x="{rx + 366}" y="{ry + 44}" text-anchor="end" font-family="{FONT_MONO}" font-size="8" font-weight="800" letter-spacing="0.8" fill="{t["accent"] if i == 0 else t["muted"]}">{top_tag}</text>'
            f'<rect x="{rx + 14}" y="{ry + 54}" width="352" height="2.5" fill="{t["bar_track"]}"/>'
            f'<rect x="{rx + 14}" y="{ry + 54}" width="{share_w:.1f}" height="2.5" fill="{r["lang_color"]}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: repoBar 1s ease-out {delay:.2f}s both;"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top Contributed Repositories">
  <defs>
    <style>
      @keyframes repoBar {{
        from {{ transform: scaleX(0); }}
        to {{ transform: scaleX(1); }}
      }}
    </style>
  </defs>
  {shell}
  {"".join(cards)}
</svg>"""


def gen_leetcode(lc: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 252
    shell = tactical_card_shell(w, h, t, "// 05 · THE RANGE", cut=14, right_tag=f"LC/{lc['username']}")
    total_pct = lc["solved_all"] / max(lc["total_all"], 1)
    circ = 2 * math.pi * 44
    target_offset = circ * (1.0 - min(1.0, max(0.04, total_pct)))

    bars = [
        ("EASY", lc["easy"], lc["easy_total"], t["green"]),
        ("MEDIUM", lc["medium"], lc["medium_total"], t["amber"]),
        ("HARD", lc["hard"], lc["hard_total"], t["red_bar"]),
    ]
    bar_svgs = []
    for i, (label, solved, total, col) in enumerate(bars):
        by = 104 + i * 44
        bw = 204
        fw = max(4.0, (solved / max(total, 1)) * bw)
        delay = i * 0.14
        bar_svgs.append(
            f'<text x="176" y="{by}" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="{col}">{label}</text>'
            f'<text x="380" y="{by}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="{t["text"]}">{solved}<tspan fill="{t["muted"]}">/{total}</tspan></text>'
            f'<rect x="176" y="{by + 9}" width="{bw}" height="8" fill="{t["bar_track"]}"/>'
            f'<rect x="176" y="{by + 9}" width="{fw:.1f}" height="8" fill="{col}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: lcBar 1s ease-out {delay:.2f}s both;"/>'
        )

    rank_str = f"RANK #{fmt_num(lc['ranking'])}" if lc["ranking"] > 0 else "UNRANKED / ACTIVE"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="LeetCode Stats">
  <defs>
    <style>
      @keyframes lcArc {{
        from {{ stroke-dashoffset: {circ:.1f}; }}
        to {{ stroke-dashoffset: {target_offset:.1f}; }}
      }}
      @keyframes lcBar {{
        from {{ transform: scaleX(0); }}
        to {{ transform: scaleX(1); }}
      }}
      .lc-arc {{ animation: lcArc 1.3s ease-out forwards; }}
    </style>
  </defs>
  {shell}
  <g transform="translate(90, 146)">
    <circle r="44" fill="none" stroke="{t['bar_track']}" stroke-width="8.5"/>
    <circle r="44" fill="none" stroke="{t['teal']}" stroke-width="8.5"
            stroke-dasharray="{circ:.1f}" stroke-dashoffset="{target_offset:.1f}"
            transform="rotate(-90)" class="lc-arc"/>
    <text y="6" text-anchor="middle" font-family="{FONT_SANS}" font-size="27" font-weight="900" fill="{t['text']}">{lc['solved_all']}</text>
    <text y="24" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1" fill="{t['muted']}">SOLVED</text>
  </g>
  <text x="176" y="76" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1" fill="{t['muted']}">{esc(rank_str)}</text>
  {"".join(bar_svgs)}
</svg>"""


def gen_quote(t: dict[str, str]) -> str:
    w, h = 412, 252
    day_idx = dt.datetime.now(dt.timezone.utc).timetuple().tm_yday
    quote, author = QUOTES[day_idx % len(QUOTES)]
    shell = tactical_card_shell(w, h, t, "// 06 · COMMS", cut=14, right_tag="TAC-TIMEOUT")

    lines = wrap_text(f'"{quote}"', max_chars=34, max_lines=4)
    start_y = 118 if len(lines) <= 3 else 106
    line_svgs = [
        f'<text x="36" y="{start_y + i * 26}" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="{t["text"]}">{esc(line)}</text>'
        for i, line in enumerate(lines)
    ]

    eq_bars = [
        f'<rect x="{w - 60 + i * 6}" y="{212 - bh}" width="3.5" height="{bh}" fill="{t["teal"]}" '
        f'style="transform-box: fill-box; transform-origin: bottom center; animation: eqBounce 1.4s ease-in-out {i * 0.15:.2f}s infinite;"/>'
        for i, bh in enumerate((6, 12, 8, 14, 9))
    ]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Daily Dev Quote">
  <defs>
    <style>
      @keyframes eqBounce {{
        0%, 100% {{ transform: scaleY(0.45); }}
        50% {{ transform: scaleY(1.0); }}
      }}
      @keyframes blinkCursor {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
    </style>
  </defs>
  {shell}
  <text x="26" y="82" font-family="{FONT_MONO}" font-size="26" font-weight="900" fill="{t['accent']}">»</text>
  {"".join(line_svgs)}
  <line x1="36" y1="208" x2="70" y2="208" stroke="{t['teal']}" stroke-width="2.5"/>
  <text x="80" y="212" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="1" fill="{t['teal']}">{esc(author.upper())}</text>
  <rect x="{80 + len(author) * 7.8 + 4}" y="202" width="7" height="11" fill="{t['accent']}" style="animation: blinkCursor 1s steps(1) infinite;"/>
  {"".join(eq_bars)}
</svg>"""


def gen_techstack(t: dict[str, str]) -> str:
    w, h = 840, 260
    shell = tactical_card_shell(w, h, t, "// 07 · ARSENAL & TECH STACK", cut=16, right_tag="BUY PHASE · 26 TOOLS")

    rows = []
    for i, (cat, items) in enumerate(TECH_CATEGORIES):
        ry = 68 + i * 46
        rows.append(
            f'<text x="26" y="{ry + 18}" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1" fill="{t["accent"]}">{esc(cat)}</text>'
        )
        px = 194
        for item in items:
            pw = max(62, len(item) * 7.6 + 20)
            p = chamfer_path(px, ry, pw, 28, cut=5)
            rows.append(
                f'<path d="{p}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
                f'<text x="{px + pw / 2}" y="{ry + 18}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["text"]}">{esc(item)}</text>'
            )
            px += pw + 8

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech Stack">
  {shell}
  {"".join(rows)}
</svg>"""


def gen_article(t: dict[str, str]) -> str:
    w, h = 840, 132
    shell = tactical_card_shell(w, h, t, "// 08 · INTEL BRIEF · MEDIUM", cut=14, right_tag="READ ARTICLE ↗")
    btn_p = chamfer_path(w - 150, 68, 124, 36, cut=6)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Featured Medium Article">
  <defs>
    <style>
      @keyframes ctaPulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.78; }}
      }}
    </style>
  </defs>
  {shell}
  <text x="26" y="79" font-family="{FONT_SANS}" font-size="17.5" font-weight="900" fill="{t['text']}">{esc(ARTICLE_TITLE)}</text>
  <text x="26" y="104" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t['muted']}">{esc(ARTICLE_SUB)}</text>
  <path d="{btn_p}" fill="{t['accent']}" style="animation: ctaPulse 2.4s ease-in-out infinite;"/>
  <text x="{w - 88}" y="90" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.2" fill="#FFFFFF">OPEN INTEL</text>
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
