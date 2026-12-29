#!/usr/bin/env python3
"""In-house Valorant-inspired SVG generator for PranayD1807's GitHub profile.

Generates cohesive dark ("Radianite") and light ("Protocol") Agent Dossier SVGs
with tactical HUD animations using only the Python standard library.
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
        "desc": "High-throughput Kotlin & Android SDK streams in locked state.",
        "tag": "KOTLIN · ANDROID",
    },
    {
        "key": "E",
        "type": "SIGNATURE",
        "name": "FULL-STACK WALL",
        "desc": "Ships crisp web & mobile UIs with Next.js, React, Flutter & TS.",
        "tag": "NEXT.JS · FLUTTER",
    },
    {
        "key": "C",
        "type": "TACTICAL",
        "name": "MICROSERVICE MESH",
        "desc": "Low-latency gRPC APIs, Node.js, Python, Firebase & AWS.",
        "tag": "gRPC · NODE · AWS",
    },
    {
        "key": "X",
        "type": "ULTIMATE",
        "name": "CLUTCH DEPLOY",
        "desc": "Codes, debugs, ships to prod, and queues a match — one sitting.",
        "tag": "7/7 READY",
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
    "Kotlin": "#8B5CF6",
    "TypeScript": "#2563EB",
    "JavaScript": "#D9A400",
    "Java": "#C2610C",
    "Dart": "#009688",
    "Python": "#2B6CB0",
    "Go": "#0097B2",
    "HTML": "#D94626",
    "CSS": "#6B21A8",
    "Shell": "#4D7C0F",
    "C++": "#DB2777",
    "C": "#475569",
}

# ---------------------------------------------------------------------------
# Color Themes (Valorant-inspired, high-contrast Light + Dark)
# ---------------------------------------------------------------------------
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "mode": "dark",
        "bg": "#0F1923",
        "surface": "#15212E",
        "surface_alt": "#1A2837",
        "header_bg": "#15212E",
        "header_text": "#FF4655",
        "header_muted": "#8B978F",
        "border": "#26394A",
        "shadow": "#080E14",
        "grid": "#182633",
        "text": "#ECE8E1",
        "muted": "#92A0A8",
        "accent": "#FF4655",
        "accent_soft": "#3A1B24",
        "teal": "#00F0D5",
        "teal_soft": "#0D3338",
        "gold": "#F0B94A",
        "silver": "#A8B8C8",
        "bronze": "#CD7F50",
        "green": "#2CE59B",
        "amber": "#FFB649",
        "red_bar": "#FF4655",
        "bar_track": "#1E2F40",
        "key_bg": "#0F1923",
        "key_text": "#ECE8E1",
    },
    "light": {
        "mode": "light",
        "bg": "#F7F5F0",
        "surface": "#FFFFFF",
        "surface_alt": "#ECE8E1",
        "header_bg": "#0F1923",
        "header_text": "#FF4655",
        "header_muted": "#A6B2BA",
        "border": "#CEC8BE",
        "shadow": "#0F1923",
        "grid": "#E7E2D8",
        "text": "#0F1923",
        "muted": "#4E5B66",
        "accent": "#D92B3A",
        "accent_soft": "#FDE8EA",
        "teal": "#00796B",
        "teal_soft": "#D5F0EC",
        "gold": "#A16207",
        "silver": "#475569",
        "bronze": "#9A4A21",
        "green": "#047857",
        "amber": "#B45309",
        "red_bar": "#D92B3A",
        "bar_track": "#E1DCD2",
        "key_bg": "#0F1923",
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


def corner_brackets(w: float, h: float, pad: float = 8, size: float = 9, color: str = "#00F0D5") -> str:
    return (
        f'<path d="M {pad},{pad + size} L {pad},{pad} L {pad + size},{pad}" '
        f'fill="none" stroke="{color}" stroke-width="1.6" opacity="0.9"/>'
        f'<path d="M {w - pad - size},{h - pad} L {w - pad},{h - pad} L {w - pad},{h - pad - size}" '
        f'fill="none" stroke="{color}" stroke-width="1.6" opacity="0.9"/>'
    )


def tactical_card_shell(w: int, h: int, t: dict[str, str], tag: str, cut: int = 14, right_tag: str = "") -> str:
    outer = chamfer_path(1, 1, w - 5, h - 5, cut=cut)
    shadow = chamfer_path(4, 4, w - 5, h - 5, cut=cut)
    uid = abs(hash((w, h, tag, t["mode"]))) % 100000
    grid_id = f"grid-{uid}"
    clip_id = f"clip-{uid}"
    shadow_op = "0.14" if t["mode"] == "light" else "0.55"

    right_svg = ""
    if right_tag:
        right_svg = (
            f'<text x="{w - 24}" y="24" text-anchor="end" font-family="{FONT_MONO}" '
            f'font-size="10" font-weight="700" letter-spacing="1.4" fill="{t["header_muted"]}">{esc(right_tag)}</text>'
        )

    return f"""
  <defs>
    <clipPath id="{clip_id}">
      <path d="{outer}"/>
    </clipPath>
    <pattern id="{grid_id}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
  </defs>
  <path d="{shadow}" fill="{t['shadow']}" opacity="{shadow_op}"/>
  <path d="{outer}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>
  <g clip-path="url(#{clip_id})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{grid_id})" opacity="0.55"/>
    <rect x="0" y="0" width="{w}" height="35" fill="{t['header_bg']}"/>
    <rect x="0" y="0" width="5" height="{h}" fill="{t['accent']}"/>
    <line x1="0" y1="35" x2="{w}" y2="35" stroke="{t['border']}" stroke-width="1"/>
    <rect x="18" y="34" width="48" height="2.5" fill="{t['accent']}"/>
  </g>
  <text x="20" y="23" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.8" fill="{t['header_text']}">{esc(tag)}</text>
  {right_svg}
  {corner_brackets(w - 4, h - 4, pad=8, size=8, color=t['teal'])}
"""


def compute_rank(total_commits: int, stars: int, prs: int, streak_longest: int) -> tuple[str, str]:
    score = total_commits * 0.4 + stars * 15 + prs * 8 + streak_longest * 4
    if score >= 1200:
        return "RADIANT", "#F0B94A"
    if score >= 750:
        return "IMMORTAL", "#FF4655"
    if score >= 450:
        return "ASCENDANT", "#00BFA9"
    if score >= 250:
        return "DIAMOND", "#9333EA"
    if score >= 120:
        return "PLATINUM", "#0284C7"
    return "GOLD", "#CA8A04"


def ability_icon(key: str, cx: float, cy: float, color: str) -> str:
    """Clean geometric Valorant-inspired ability icons."""
    if key == "Q":  # BLE Pulse (concentric radar arcs)
        return (
            f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{color}"/>'
            f'<path d="M {cx - 7},{cy - 7} A 10,10 0 0 0 {cx - 7},{cy + 7}" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<path d="M {cx + 7},{cy - 7} A 10,10 0 0 1 {cx + 7},{cy + 7}" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="13" fill="none" stroke="{color}" stroke-width="1" stroke-dasharray="3 3" opacity="0.7"/>'
        )
    if key == "E":  # Full-Stack Wall (layered tactical slabs)
        return (
            f'<rect x="{cx - 12}" y="{cy - 10}" width="24" height="5" fill="{color}"/>'
            f'<rect x="{cx - 9}" y="{cy - 2}" width="18" height="5" fill="{color}" opacity="0.82"/>'
            f'<rect x="{cx - 6}" y="{cy + 6}" width="12" height="5" fill="{color}" opacity="0.62"/>'
        )
    if key == "C":  # Microservice Mesh (connected nodes)
        return (
            f'<line x1="{cx - 9}" y1="{cy - 6}" x2="{cx + 9}" y2="{cy - 6}" stroke="{color}" stroke-width="1.5"/>'
            f'<line x1="{cx - 9}" y1="{cy - 6}" x2="{cx}" y2="{cy + 9}" stroke="{color}" stroke-width="1.5"/>'
            f'<line x1="{cx + 9}" y1="{cy - 6}" x2="{cx}" y2="{cy + 9}" stroke="{color}" stroke-width="1.5"/>'
            f'<circle cx="{cx - 9}" cy="{cy - 6}" r="3.5" fill="{color}"/>'
            f'<circle cx="{cx + 9}" cy="{cy - 6}" r="3.5" fill="{color}"/>'
            f'<circle cx="{cx}" cy="{cy + 9}" r="3.5" fill="{color}"/>'
        )
    # X: Ultimate — Clutch Deploy (radiant diamond burst)
    return (
        f'<polygon points="{cx},{cy - 13} {cx + 11},{cy} {cx},{cy + 13} {cx - 11},{cy}" '
        f'fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="2"/>'
        f'<polygon points="{cx},{cy - 6} {cx + 5},{cy} {cx},{cy + 6} {cx - 5},{cy}" fill="{color}"/>'
    )


# ---------------------------------------------------------------------------
# Data Fetching (GitHub GraphQL + LeetCode GraphQL)
# ---------------------------------------------------------------------------


def http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 20) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_streaks(weeks: list[dict[str, Any]]) -> tuple[int, int, int]:
    days: list[tuple[str, int]] = []
    for w in weeks:
        for d in w.get("contributionDays", []):
            days.append((d["date"], int(d["contributionCount"])))
    days.sort(key=lambda x: x[0])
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

    query = """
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
          totalCommitContributions
          restrictedContributionsCount
          totalPullRequestContributions
          totalIssueContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
          commitContributionsByRepository(maxRepositories: 10) {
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
        res = http_post_json(
            "https://api.github.com/graphql",
            {"query": query, "variables": {"login": username}},
            {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "PranayD1807-Profile-Generator",
            },
        )
        user = (res.get("data") or {}).get("user")
        if not user:
            print(f"[warn] Unexpected GitHub GraphQL response: {res.get('errors')}")
            return demo_github_data()

        cc = user["contributionsCollection"]
        weeks = cc["contributionCalendar"]["weeks"]
        cur_streak, long_streak, cal_total = compute_streaks(weeks)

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

        contrib_repos = []
        for item in cc.get("commitContributionsByRepository", []):
            repo = item["repository"]
            if repo.get("isPrivate"):
                continue
            contrib_repos.append(
                {
                    "name": repo["name"],
                    "stars": repo["stargazerCount"],
                    "forks": repo["forkCount"],
                    "commits": item["contributions"]["totalCount"],
                    "lang": (repo.get("primaryLanguage") or {}).get("name", "Code"),
                    "lang_color": (repo.get("primaryLanguage") or {}).get("color") or "#64748B",
                }
            )
        contrib_repos.sort(key=lambda r: r["commits"], reverse=True)

        return {
            "total_commits": int(cc["totalCommitContributions"]) + int(cc["restrictedContributionsCount"]),
            "total_stars": total_stars,
            "total_prs": int(cc["totalPullRequestContributions"]),
            "total_issues": int(cc["totalIssueContributions"]),
            "total_repos": int(user["repositories"]["totalCount"]),
            "followers": int(user["followers"]["totalCount"]),
            "cal_total": cal_total,
            "current_streak": cur_streak,
            "longest_streak": long_streak,
            "langs": langs,
            "top_repos": contrib_repos[:4],
        }
    except Exception as exc:
        print(f"[warn] GitHub API failed ({exc}); using demo data.")
        return demo_github_data()


def demo_github_data() -> dict[str, Any]:
    return {
        "total_commits": 842,
        "total_stars": 64,
        "total_prs": 57,
        "total_issues": 31,
        "total_repos": 28,
        "followers": 42,
        "cal_total": 918,
        "current_streak": 12,
        "longest_streak": 41,
        "langs": [
            {"name": "Kotlin", "pct": 34.2, "color": LANG_COLORS["Kotlin"]},
            {"name": "TypeScript", "pct": 24.8, "color": LANG_COLORS["TypeScript"]},
            {"name": "JavaScript", "pct": 16.5, "color": LANG_COLORS["JavaScript"]},
            {"name": "Dart", "pct": 11.4, "color": LANG_COLORS["Dart"]},
            {"name": "Python", "pct": 7.6, "color": LANG_COLORS["Python"]},
            {"name": "Go", "pct": 5.5, "color": LANG_COLORS["Go"]},
        ],
        "top_repos": [
            {"name": "Mellow-Tools", "stars": 18, "forks": 4, "commits": 146, "lang": "TypeScript", "lang_color": "#2563EB"},
            {"name": "Poketwo-Helper", "stars": 24, "forks": 7, "commits": 112, "lang": "JavaScript", "lang_color": "#D9A400"},
            {"name": "Commit-Roaster", "stars": 12, "forks": 2, "commits": 64, "lang": "Go", "lang_color": "#0097B2"},
            {"name": "PranayD1807", "stars": 6, "forks": 1, "commits": 39, "lang": "Python", "lang_color": "#2B6CB0"},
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
# SVG Generators
# ---------------------------------------------------------------------------


def gen_hero(t: dict[str, str]) -> str:
    w, h = 840, 224
    outer = chamfer_path(1, 1, w - 5, h - 5, cut=22)
    shadow = chamfer_path(4, 4, w - 5, h - 5, cut=22)
    mode = t["mode"]
    grid_id = f"hero-grid-{mode}"
    clip_id = f"hero-clip-{mode}"
    is_light = mode == "light"

    # Strong dark header strip inside hero for light mode contrast
    header_fill = "#0F1923" if is_light else "#121E2A"
    sub_meta = "#DCE4EA" if is_light else t["muted"]
    shadow_op = "0.18" if is_light else "0.55"

    role_svg_items = []
    total_dur = len(ROLE_LINES) * 3.6
    for i, line in enumerate(ROLE_LINES):
        delay = i * 3.6
        role_svg_items.append(
            f'<text x="46" y="150" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" '
            f'letter-spacing="1.4" fill="{t["teal"]}" opacity="0" '
            f'style="animation: roleCycle {total_dur:.1f}s linear {delay:.1f}s infinite;">{esc(line)}</text>'
        )

    pills = [(AGENT_NO, t["accent"]), (AGENT_ROLE, t["teal"]), ("VIGOCARE", t["border"])]
    px = 46
    pill_svgs = []
    for label, col in pills:
        pw = len(label) * 7.8 + 26
        pill_path = chamfer_path(px, 172, pw, 26, cut=6)
        text_col = t["text"] if col == t["border"] else col
        fill_col = t["surface"] if is_light else t["surface_alt"]
        pill_svgs.append(
            f'<path d="{pill_path}" fill="{fill_col}" stroke="{col}" stroke-width="1.3"/>'
            f'<text x="{px + pw / 2}" y="189" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="10" font-weight="800" letter-spacing="1.2" fill="{text_col}">{esc(label)}</text>'
        )
        px += pw + 10

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(DISPLAY_NAME)}">
  <defs>
    <clipPath id="{clip_id}"><path d="{outer}"/></clipPath>
    <pattern id="{grid_id}" width="26" height="26" patternUnits="userSpaceOnUse">
      <path d="M 26 0 L 0 0 0 26" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
    <linearGradient id="heroGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{'0.08' if is_light else '0.20'}"/>
      <stop offset="60%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['teal']}" stop-opacity="{'0.10' if is_light else '0.12'}"/>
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
        15% {{ opacity: 0.85; }}
        85% {{ opacity: 0.85; }}
        100% {{ transform: translateX({w + 60}px); opacity: 0; }}
      }}
      @keyframes spinSlow {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes pingRing {{
        0% {{ transform: scale(0.75); opacity: 0.85; }}
        100% {{ transform: scale(1.45); opacity: 0; }}
      }}
      .reticle-spin {{ transform-box: fill-box; transform-origin: center; animation: spinSlow 24s linear infinite; }}
      .ping {{ transform-box: fill-box; transform-origin: center; animation: pingRing 2.4s ease-out infinite; }}
    </style>
  </defs>

  <path d="{shadow}" fill="{t['shadow']}" opacity="{shadow_op}"/>
  <path d="{outer}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>

  <g clip-path="url(#{clip_id})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{grid_id})" opacity="0.65"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#heroGrad-{mode})"/>

    <!-- Top dossier strip -->
    <rect x="0" y="0" width="{w}" height="40" fill="{header_fill}"/>
    <rect x="0" y="38" width="{w}" height="2" fill="{t['accent']}"/>
    <rect x="0" y="0" width="8" height="{h}" fill="{t['accent']}"/>

    <!-- Watermark Agent Callsign -->
    <text x="{w - 28}" y="198" text-anchor="end" font-family="{FONT_SANS}" font-size="68" font-weight="900" letter-spacing="8" fill="{t['border']}" opacity="{'0.38' if is_light else '0.32'}">{esc(CALLSIGN)}</text>

    <!-- Diagonal accents -->
    <polygon points="{w - 150},40 {w - 70},40 {w},110 {w},160" fill="{t['accent']}" opacity="{'0.08' if is_light else '0.12'}"/>
    <polygon points="{w - 220},{h} {w - 155},{h} {w - 105},{h - 52} {w - 170},{h - 52}" fill="{t['teal']}" opacity="{'0.10' if is_light else '0.14'}"/>

    <!-- Animated scanning bar -->
    <rect x="0" y="38" width="140" height="3" fill="{t['teal']}" style="animation: scanLine 5s ease-in-out infinite;"/>
  </g>

  <!-- Rotating tactical reticle -->
  <g transform="translate({w - 104}, 122)">
    <circle r="44" fill="none" stroke="{t['border']}" stroke-width="1.2" opacity="0.7"/>
    <circle r="34" fill="none" stroke="{t['accent']}" stroke-width="1.5" stroke-dasharray="10 7" class="reticle-spin"/>
    <circle r="22" fill="none" stroke="{t['teal']}" stroke-width="1.4" opacity="0.8"/>
    <circle r="14" fill="none" stroke="{t['accent']}" stroke-width="1.5" class="ping"/>
    <circle r="3.5" fill="{t['accent']}"/>
    <line x1="-54" y1="0" x2="-28" y2="0" stroke="{t['accent']}" stroke-width="1.4"/>
    <line x1="28" y1="0" x2="54" y2="0" stroke="{t['accent']}" stroke-width="1.4"/>
    <line x1="0" y1="-54" x2="0" y2="-28" stroke="{t['accent']}" stroke-width="1.4"/>
    <line x1="0" y1="28" x2="0" y2="54" stroke="{t['accent']}" stroke-width="1.4"/>
  </g>

  <!-- Top meta line -->
  <text x="46" y="25" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="2.2" fill="#FF4655">// AGENT DOSSIER</text>
  <text x="196" y="25" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="1.6" fill="{sub_meta}">CALLSIGN: {esc(CALLSIGN)}</text>

  <circle cx="{w - 144}" cy="21" r="4" fill="#2CE59B" style="animation: pulseDot 1.8s ease-in-out infinite;"/>
  <text x="{w - 134}" y="25" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.4" fill="#2CE59B">LOCKED IN · READY</text>

  <!-- Name -->
  <text x="44" y="108" font-family="{FONT_SANS}" font-size="48" font-weight="900" letter-spacing="2" fill="{t['text']}">{esc(DISPLAY_NAME)}</text>
  <rect x="46" y="119" width="124" height="3.5" fill="{t['accent']}"/>
  <rect x="176" y="119" width="28" height="3.5" fill="{t['teal']}"/>
  <rect x="210" y="119" width="8" height="3.5" fill="{t['text']}" opacity="0.4"/>

  {"".join(role_svg_items)}
  {"".join(pill_svgs)}

  {corner_brackets(w - 4, h - 4, pad=10, size=11, color=t['teal'])}
</svg>"""


def gen_abilities(t: dict[str, str]) -> str:
    """Valorant-style 4-slot Agent Abilities kit [Q] [E] [C] [X]."""
    w, h = 840, 198
    shell = tactical_card_shell(w, h, t, "// AGENT KIT · ABILITIES", cut=16, right_tag="Q · E · C · X LOADOUT")
    mode = t["mode"]

    card_w = 188
    gap = 14
    start_x = 22
    slots = []
    for i, ab in enumerate(ABILITIES):
        is_ult = ab["key"] == "X"
        x = start_x + i * (card_w + gap)
        y = 50
        ch = 128
        accent = t["gold"] if is_ult else (t["accent"] if ab["key"] == "E" else t["teal"])
        card_fill = t["surface"]
        border_col = accent if is_ult else t["border"]
        cp = chamfer_path(x, y, card_w, ch, cut=10)
        kp = chamfer_path(x + 10, y + 10, 26, 22, cut=4)
        desc_lines = wrap_text(ab["desc"], max_chars=24, max_lines=2)
        desc_svg = "".join(
            f'<text x="{x + 12}" y="{y + 84 + li * 13}" font-family="{FONT_SANS}" font-size="10.2" fill="{t["muted"]}">{esc(ln)}</text>'
            for li, ln in enumerate(desc_lines)
        )

        # Ultimate charge pips (7 segments lighting up)
        pips_svg = ""
        if is_ult:
            pip_els = []
            for p_i in range(7):
                px = x + 12 + p_i * 14
                pip_els.append(
                    f'<rect x="{px}" y="{y + ch - 18}" width="10" height="5" fill="{accent}" opacity="0.25" '
                    f'style="animation: ultPip 2.8s ease-in-out {p_i * 0.16:.2f}s infinite;"/>'
                )
            pips_svg = "".join(pip_els)
        else:
            pips_svg = (
                f'<rect x="{x + 12}" y="{y + ch - 18}" width="{card_w - 24}" height="4" fill="{t["bar_track"]}"/>'
                f'<rect x="{x + 12}" y="{y + ch - 18}" width="84" height="4" fill="{accent}"/>'
            )

        icon_cls = ' class="ult-pulse"' if is_ult else ""
        slots.append(
            f'<path d="{cp}" fill="{card_fill}" stroke="{border_col}" stroke-width="{"1.6" if is_ult else "1.2"}"/>'
            f'<path d="{kp}" fill="{t["key_bg"]}"/>'
            f'<text x="{x + 23}" y="{y + 25}" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="900" fill="{t["key_text"]}">{esc(ab["key"])}</text>'
            f'<text x="{x + 44}" y="{y + 21}" font-family="{FONT_MONO}" font-size="8.5" font-weight="800" letter-spacing="1" fill="{accent}">{esc(ab["type"])}</text>'
            f'<text x="{x + 44}" y="{y + 32}" font-family="{FONT_MONO}" font-size="7.5" fill="{t["muted"]}">{esc(ab["tag"])}</text>'
            f'<g{icon_cls}>{ability_icon(ab["key"], x + card_w - 28, y + 26, accent)}</g>'
            f'<line x1="{x + 12}" y1="{y + 46}" x2="{x + card_w - 12}" y2="{y + 46}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<text x="{x + 12}" y="{y + 66}" font-family="{FONT_SANS}" font-size="13" font-weight="900" letter-spacing="0.6" fill="{t["text"]}">{esc(ab["name"])}</text>'
            f'{desc_svg}'
            f'{pips_svg}'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Agent Abilities Kit">
  <defs>
    <style>
      @keyframes ultPip {{
        0%, 100% {{ opacity: 0.28; }}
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
    w = max(136, len(label) * 9 + 46)
    h = 34
    outer = chamfer_path(1, 1, w - 3, h - 3, cut=7)
    shadow = chamfer_path(3, 3, w - 3, h - 3, cut=7)
    shadow_op = "0.14" if t["mode"] == "light" else "0.45"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <path d="{shadow}" fill="{t['shadow']}" opacity="{shadow_op}"/>
  <path d="{outer}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="4.5" height="{h - 9}" fill="{accent}"/>
  <polygon points="16,12 22,17 16,22" fill="{accent}"/>
  <text x="30" y="21" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" letter-spacing="1.2" fill="{t['text']}">{esc(label)}</text>
  <text x="{w - 11}" y="21" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">{esc(sub)}</text>
</svg>"""


def gen_stats(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 224
    rank_name, rank_color = compute_rank(
        gh["total_commits"], gh["total_stars"], gh["total_prs"], gh["longest_streak"]
    )
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    shell = tactical_card_shell(w, h, t, "// 01 · COMBAT RECORD", cut=16, right_tag=f"SYNCED {updated}")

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
        cx = 22 + col_i * 172
        cy = 56 + row_i * 74
        p = chamfer_path(cx, cy, 158, 60, cut=8)
        cells.append(
            f'<path d="{p}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<rect x="{cx}" y="{cy}" width="3.5" height="28" fill="{col}"/>'
            f'<text x="{cx + 14}" y="{cy + 20}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.1" fill="{t["muted"]}">{esc(label)}</text>'
            f'<text x="{cx + 14}" y="{cy + 47}" font-family="{FONT_SANS}" font-size="24" font-weight="900" fill="{t["text"]}">{esc(val)}</text>'
        )

    rx, ry, rw, rh = 548, 56, 266, 134
    rp = chamfer_path(rx, ry, rw, rh, cut=12)
    cur = gh["current_streak"]
    lng = gh["longest_streak"]
    ratio = min(1.0, cur / max(lng, 1)) if lng > 0 else 0.0
    circ = 2 * math.pi * 36
    target_offset = circ * (1.0 - ratio)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Combat Record">
  <defs>
    <style>
      @keyframes drawStreak {{
        from {{ stroke-dashoffset: {circ:.1f}; }}
        to {{ stroke-dashoffset: {target_offset:.1f}; }}
      }}
      @keyframes pulseLive {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.25; }}
      }}
      .streak-arc {{ animation: drawStreak 1.4s ease-out forwards; }}
      .live-dot {{ animation: pulseLive 1.8s ease-in-out infinite; }}
    </style>
  </defs>
  {shell}
  {"".join(cells)}

  <path d="{rp}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.3"/>
  <circle cx="{rx + 18}" cy="{ry + 18}" r="3.5" fill="{t['accent']}" class="live-dot"/>
  <text x="{rx + 28}" y="{ry + 22}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.2" fill="{t['accent']}">ACTIVE STREAK</text>
  <text x="{rx + rw - 16}" y="{ry + 22}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="900" letter-spacing="1" fill="{rank_color}">{esc(rank_name)}</text>

  <g transform="translate({rx + 66}, {ry + 78})">
    <circle r="36" fill="none" stroke="{t['bar_track']}" stroke-width="7"/>
    <circle r="36" fill="none" stroke="{t['accent']}" stroke-width="7"
            stroke-dasharray="{circ:.1f}" stroke-dashoffset="{target_offset:.1f}"
            transform="rotate(-90)" class="streak-arc"/>
    <text y="6" text-anchor="middle" font-family="{FONT_SANS}" font-size="24" font-weight="900" fill="{t['text']}">{cur}</text>
    <text y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1" fill="{t['muted']}">DAYS</text>
  </g>

  <text x="{rx + 124}" y="{ry + 62}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">LONGEST STREAK</text>
  <text x="{rx + 124}" y="{ry + 83}" font-family="{FONT_SANS}" font-size="20" font-weight="900" fill="{t['teal']}">{lng} days</text>
  <text x="{rx + 124}" y="{ry + 104}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['muted']}">YEARLY CONTRIBS</text>
  <text x="{rx + 124}" y="{ry + 123}" font-family="{FONT_SANS}" font-size="16" font-weight="900" fill="{t['text']}">{fmt_num(gh['cal_total'])}</text>
</svg>"""


def gen_langs(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 224
    shell = tactical_card_shell(w, h, t, "// 02 · LOADOUT", cut=14, right_tag="TOP LANGS")
    langs = gh["langs"][:6]

    bar_x, bar_y, bar_w, bar_h = 22, 54, w - 48, 10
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
        ry = 86 + i * 21
        fill_w = max(4.0, (lg["pct"] / 100.0) * 182)
        delay = i * 0.10
        rows.append(
            f'<rect x="22" y="{ry - 9}" width="8" height="8" fill="{lg["color"]}"/>'
            f'<text x="38" y="{ry}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["text"]}">{esc(lg["name"])}</text>'
            f'<rect x="148" y="{ry - 8}" width="182" height="6.5" fill="{t["bar_track"]}"/>'
            f'<rect x="148" y="{ry - 8}" width="{fill_w:.1f}" height="6.5" fill="{lg["color"]}" '
            f'style="transform-box: fill-box; transform-origin: left center; animation: barGrow 0.9s ease-out {delay:.2f}s both;"/>'
            f'<text x="{w - 26}" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["muted"]}">{lg["pct"]:.1f}%</text>'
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
    w, h = 412, 224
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
        ("COMMITS", fmt_num(gh["total_commits"]), *tier(gh["total_commits"], (100, 300, 700, 1500))),
        ("STARS", fmt_num(gh["total_stars"]), *tier(gh["total_stars"], (10, 30, 75, 200))),
        ("PRS", fmt_num(gh["total_prs"]), *tier(gh["total_prs"], (10, 25, 60, 150))),
        ("REPOS", fmt_num(gh["total_repos"]), *tier(gh["total_repos"], (5, 15, 30, 50))),
        ("STREAK", f"{gh['longest_streak']}d", *tier(gh["longest_streak"], (7, 21, 45, 100))),
        ("FOLLOW", fmt_num(gh["followers"]), *tier(gh["followers"], (10, 25, 75, 200))),
    ]

    cells = []
    for idx, (label, val, tier_name, color) in enumerate(badges):
        ci = idx % 3
        ri = idx // 3
        bx = 22 + ci * 124
        by = 54 + ri * 80
        bp = chamfer_path(bx, by, 112, 68, cut=8)
        cx, cy = bx + 56, by + 23
        hex_pts = f"{cx},{cy - 12} {cx + 11},{cy - 6} {cx + 11},{cy + 6} {cx},{cy + 12} {cx - 11},{cy + 6} {cx - 11},{cy - 6}"
        cells.append(
            f'<path d="{bp}" fill="{t["surface"]}" stroke="{color}" stroke-width="1.3" stroke-opacity="0.9"/>'
            f'<polygon points="{hex_pts}" fill="{color}" fill-opacity="0.18" stroke="{color}" stroke-width="1.4"/>'
            f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="900" fill="{color}">{esc(val)}</text>'
            f'<text x="{cx}" y="{by + 48}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="800" letter-spacing="0.8" fill="{t["text"]}">{esc(label)}</text>'
            f'<text x="{cx}" y="{by + 60}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.5" font-weight="800" letter-spacing="0.9" fill="{color}">{esc(tier_name)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Milestones">
  {shell}
  {"".join(cells)}
</svg>"""


def gen_repos(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 840, 198
    shell = tactical_card_shell(w, h, t, "// 04 · TOP CONTRIBUTED OPS", cut=16, right_tag="ACTIVE REPOS")
    repos = gh["top_repos"][:4] or demo_github_data()["top_repos"]

    cards = []
    for i, r in enumerate(repos):
        ci = i % 2
        ri = i // 2
        rx = 22 + ci * 404
        ry = 54 + ri * 66
        rp = chamfer_path(rx, ry, 388, 54, cut=9)
        name = r["name"] if len(r["name"]) <= 26 else r["name"][:24] + ".."
        cards.append(
            f'<path d="{rp}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<rect x="{rx}" y="{ry}" width="4" height="54" fill="{r["lang_color"]}"/>'
            f'<text x="{rx + 16}" y="{ry + 24}" font-family="{FONT_MONO}" font-size="13" font-weight="800" fill="{t["text"]}">{esc(name)}</text>'
            f'<text x="{rx + 16}" y="{ry + 42}" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["muted"]}">● {esc(r["lang"])}   ★ {r["stars"]}   ⑂ {r["forks"]}</text>'
            f'<text x="{rx + 372}" y="{ry + 26}" text-anchor="end" font-family="{FONT_SANS}" font-size="17" font-weight="900" fill="{t["accent"]}">{r["commits"]}</text>'
            f'<text x="{rx + 372}" y="{ry + 41}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.8" fill="{t["muted"]}">COMMITS</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top Contributed Repositories">
  {shell}
  {"".join(cards)}
</svg>"""


def gen_leetcode(lc: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 224
    shell = tactical_card_shell(w, h, t, "// 05 · AIM LAB", cut=14, right_tag=f"LC/{lc['username']}")
    total_pct = lc["solved_all"] / max(lc["total_all"], 1)
    circ = 2 * math.pi * 42
    target_offset = circ * (1.0 - min(1.0, max(0.04, total_pct)))

    bars = [
        ("EASY", lc["easy"], lc["easy_total"], t["green"]),
        ("MEDIUM", lc["medium"], lc["medium_total"], t["amber"]),
        ("HARD", lc["hard"], lc["hard_total"], t["red_bar"]),
    ]
    bar_svgs = []
    for i, (label, solved, total, col) in enumerate(bars):
        by = 86 + i * 40
        bw = 210
        fw = max(4.0, (solved / max(total, 1)) * bw)
        delay = i * 0.14
        bar_svgs.append(
            f'<text x="172" y="{by}" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="{col}">{label}</text>'
            f'<text x="382" y="{by}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="{t["text"]}">{solved}<tspan fill="{t["muted"]}">/{total}</tspan></text>'
            f'<rect x="172" y="{by + 8}" width="{bw}" height="8" fill="{t["bar_track"]}"/>'
            f'<rect x="172" y="{by + 8}" width="{fw:.1f}" height="8" fill="{col}" '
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
  <g transform="translate(88, 128)">
    <circle r="42" fill="none" stroke="{t['bar_track']}" stroke-width="8.5"/>
    <circle r="42" fill="none" stroke="{t['teal']}" stroke-width="8.5"
            stroke-dasharray="{circ:.1f}" stroke-dashoffset="{target_offset:.1f}"
            transform="rotate(-90)" class="lc-arc"/>
    <text y="6" text-anchor="middle" font-family="{FONT_SANS}" font-size="26" font-weight="900" fill="{t['text']}">{lc['solved_all']}</text>
    <text y="23" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1" fill="{t['muted']}">SOLVED</text>
  </g>
  <text x="172" y="64" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1" fill="{t['muted']}">{esc(rank_str)}</text>
  {"".join(bar_svgs)}
</svg>"""


def gen_quote(t: dict[str, str]) -> str:
    w, h = 412, 224
    day_idx = dt.datetime.now(dt.timezone.utc).timetuple().tm_yday
    quote, author = QUOTES[day_idx % len(QUOTES)]
    shell = tactical_card_shell(w, h, t, "// 06 · COMMS", cut=14, right_tag="DAILY LOG")

    lines = wrap_text(f'"{quote}"', max_chars=35, max_lines=4)
    start_y = 104 if len(lines) <= 3 else 92
    line_svgs = [
        f'<text x="34" y="{start_y + i * 24}" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="{t["text"]}">{esc(line)}</text>'
        for i, line in enumerate(lines)
    ]

    # Tactical radio equalizer bars
    eq_bars = []
    for i, bh in enumerate((6, 12, 8, 14, 9)):
        eq_bars.append(
            f'<rect x="{w - 58 + i * 6}" y="{188 - bh}" width="3.5" height="{bh}" fill="{t["teal"]}" '
            f'style="transform-box: fill-box; transform-origin: bottom center; animation: eqBounce 1.4s ease-in-out {i * 0.15:.2f}s infinite;"/>'
        )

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
  <text x="24" y="72" font-family="{FONT_MONO}" font-size="26" font-weight="900" fill="{t['accent']}">»</text>
  {"".join(line_svgs)}
  <line x1="34" y1="184" x2="68" y2="184" stroke="{t['teal']}" stroke-width="2.5"/>
  <text x="78" y="188" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="1" fill="{t['teal']}">{esc(author.upper())}</text>
  <rect x="{78 + len(author) * 7.8 + 4}" y="178" width="7" height="11" fill="{t['accent']}" style="animation: blinkCursor 1s steps(1) infinite;"/>
  {"".join(eq_bars)}
</svg>"""


def gen_techstack(t: dict[str, str]) -> str:
    w, h = 840, 232
    shell = tactical_card_shell(w, h, t, "// 07 · ARSENAL & TECH STACK", cut=16, right_tag="26 TOOLS")

    rows = []
    for i, (cat, items) in enumerate(TECH_CATEGORIES):
        ry = 62 + i * 41
        rows.append(
            f'<text x="24" y="{ry + 16}" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1" fill="{t["accent"]}">{esc(cat)}</text>'
        )
        px = 192
        for item in items:
            pw = max(62, len(item) * 7.6 + 20)
            p = chamfer_path(px, ry, pw, 26, cut=5)
            rows.append(
                f'<path d="{p}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
                f'<text x="{px + pw / 2}" y="{ry + 17}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["text"]}">{esc(item)}</text>'
            )
            px += pw + 8

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech Stack">
  {shell}
  {"".join(rows)}
</svg>"""


def gen_article(t: dict[str, str]) -> str:
    w, h = 840, 118
    shell = tactical_card_shell(w, h, t, "// 08 · INTEL BRIEF · MEDIUM", cut=14, right_tag="READ ARTICLE ↗")
    btn_p = chamfer_path(w - 144, 58, 120, 34, cut=6)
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
  <text x="24" y="70" font-family="{FONT_SANS}" font-size="17" font-weight="900" fill="{t['text']}">{esc(ARTICLE_TITLE)}</text>
  <text x="24" y="94" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t['muted']}">{esc(ARTICLE_SUB)}</text>
  <path d="{btn_p}" fill="{t['accent']}" style="animation: ctaPulse 2.4s ease-in-out infinite;"/>
  <text x="{w - 84}" y="79" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.2" fill="#FFFFFF">OPEN INTEL</text>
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
