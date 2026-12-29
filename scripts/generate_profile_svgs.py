#!/usr/bin/env python3
"""In-house Valorant-inspired SVG generator for PranayD1807's GitHub profile.

Generates cohesive dark ("Radianite") and light ("Protocol") SVG assets using
only the Python standard library. No third-party runtime dependencies required.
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
ROLE_LINES = [
    "JUNIOR SOFTWARE ENGINEER @ VIGOCARE",
    "KOTLIN · ANDROID · BLE · gRPC · FULL-STACK",
    "I CODE, DEBUG, AND GAME — ONE SITTING",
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
    "Kotlin": "#A97BFF",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "Java": "#B07219",
    "Dart": "#00B4AB",
    "Python": "#3572A5",
    "Go": "#00ADD8",
    "HTML": "#E34C26",
    "CSS": "#663399",
    "Shell": "#89E051",
    "C++": "#F34B7D",
    "C": "#555555",
}

# ---------------------------------------------------------------------------
# Color Themes (Valorant-inspired)
# ---------------------------------------------------------------------------
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#0F1923",
        "surface": "#15202B",
        "surface_alt": "#1A2734",
        "border": "#263848",
        "grid": "#192633",
        "text": "#ECE8E1",
        "muted": "#8B978F",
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
        "bar_track": "#1E2D3B",
    },
    "light": {
        "bg": "#ECE8E1",
        "surface": "#F7F4EE",
        "surface_alt": "#E5E0D7",
        "border": "#C5BEB2",
        "grid": "#DFD9CE",
        "text": "#0F1923",
        "muted": "#5A6570",
        "accent": "#FF4655",
        "accent_soft": "#FBE1E3",
        "teal": "#009688",
        "teal_soft": "#D3ECE8",
        "gold": "#B8820B",
        "silver": "#5F7080",
        "bronze": "#9A5530",
        "green": "#0E9F6E",
        "amber": "#C97A00",
        "red_bar": "#E03141",
        "bar_track": "#D6D0C5",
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
    """Rectangle with top-right and bottom-left 45-degree chamfered corners."""
    x2, y2 = x + w, y + h
    return (
        f"M {x},{y} L {x2 - cut},{y} L {x2},{y + cut} "
        f"L {x2},{y2} L {x + cut},{y2} L {x},{y2 - cut} Z"
    )


def corner_brackets(w: float, h: float, pad: float = 8, size: float = 10, color: str = "#FF4655") -> str:
    return (
        f'<path d="M {pad},{pad + size} L {pad},{pad} L {pad + size},{pad}" '
        f'fill="none" stroke="{color}" stroke-width="1.5" opacity="0.85"/>'
        f'<path d="M {w - pad - size},{h - pad} L {w - pad},{h - pad} L {w - pad},{h - pad - size}" '
        f'fill="none" stroke="{color}" stroke-width="1.5" opacity="0.85"/>'
    )


def tactical_card_shell(w: int, h: int, t: dict[str, str], tag: str, cut: int = 14, right_tag: str = "") -> str:
    outer = chamfer_path(1, 1, w - 2, h - 2, cut=cut)
    grid_id = f"grid-{abs(hash((w, h, tag, t['bg']))) % 100000}"
    right_svg = ""
    if right_tag:
        right_svg = (
            f'<text x="{w - 24}" y="26" text-anchor="end" font-family="{FONT_MONO}" '
            f'font-size="10" font-weight="600" letter-spacing="1.4" fill="{t["muted"]}">{esc(right_tag)}</text>'
        )
    return f"""
  <defs>
    <pattern id="{grid_id}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
  </defs>
  <path d="{outer}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>
  <path d="{outer}" fill="url(#{grid_id})" opacity="0.45"/>
  <rect x="1" y="1" width="4" height="{h - cut - 1}" fill="{t['accent']}"/>
  <line x1="20" y1="36" x2="{w - 20}" y2="36" stroke="{t['border']}" stroke-width="1"/>
  <rect x="20" y="35" width="44" height="2" fill="{t['accent']}"/>
  <text x="20" y="26" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.8" fill="{t['accent']}">{esc(tag)}</text>
  {right_svg}
  {corner_brackets(w, h, pad=8, size=8, color=t['teal'])}
"""


def compute_rank(total_commits: int, stars: int, prs: int, streak_longest: int) -> tuple[str, str]:
    score = total_commits * 0.4 + stars * 15 + prs * 8 + streak_longest * 4
    if score >= 1200:
        return "RADIANT", "#F0B94A"
    if score >= 750:
        return "IMMORTAL", "#FF4655"
    if score >= 450:
        return "ASCENDANT", "#00F0D5"
    if score >= 250:
        return "DIAMOND", "#B680FF"
    if score >= 120:
        return "PLATINUM", "#38BDF8"
    return "GOLD", "#F0B94A"


# ---------------------------------------------------------------------------
# Data Fetching (GitHub GraphQL + LeetCode GraphQL)
# ---------------------------------------------------------------------------


def http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 20) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_streaks(weeks: list[dict[str, Any]]) -> tuple[int, int, int]:
    """Return (current_streak, longest_streak, total_contributions) from GraphQL calendar weeks."""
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
        name
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
          totalCount
          nodes {
            name
            description
            stargazerCount
            forkCount
            url
            primaryLanguage { name color }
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
          totalRepositoryContributions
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
              nameWithOwner
              stargazerCount
              forkCount
              isPrivate
              primaryLanguage { name color }
              url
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
                "color": LANG_COLORS.get(name, "#8B978F"),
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
                    "lang_color": (repo.get("primaryLanguage") or {}).get("color") or "#8B978F",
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
            {"name": "Mellow-Tools", "stars": 18, "forks": 4, "commits": 146, "lang": "TypeScript", "lang_color": "#3178C6"},
            {"name": "Poketwo-Helper", "stars": 24, "forks": 7, "commits": 112, "lang": "JavaScript", "lang_color": "#F1E05A"},
            {"name": "Commit-Roaster", "stars": 12, "forks": 2, "commits": 64, "lang": "Go", "lang_color": "#00ADD8"},
            {"name": "PranayD1807", "stars": 6, "forks": 1, "commits": 39, "lang": "Python", "lang_color": "#3572A5"},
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
    w, h = 840, 210
    outer = chamfer_path(1, 1, w - 2, h - 2, cut=22)
    grid_id = f"hero-grid-{abs(hash(t['bg'])) % 10000}"

    role_svg_items = []
    total_dur = len(ROLE_LINES) * 3.6
    for i, line in enumerate(ROLE_LINES):
        delay = i * 3.6
        role_svg_items.append(
            f'<text x="48" y="138" font-family="{FONT_MONO}" font-size="14" font-weight="600" '
            f'letter-spacing="1.4" fill="{t["teal"]}" opacity="0" '
            f'style="animation: roleCycle {total_dur:.1f}s linear {delay:.1f}s infinite;">{esc(line)}</text>'
        )

    pills = [("VIGOCARE", t["accent"]), ("ANDROID · KOTLIN", t["teal"]), ("FULL-STACK", t["border"])]
    px = 48
    pill_svgs = []
    for label, col in pills:
        pw = len(label) * 8 + 26
        pill_path = chamfer_path(px, 160, pw, 26, cut=6)
        text_col = t["text"] if col == t["border"] else col
        pill_svgs.append(
            f'<path d="{pill_path}" fill="{t["surface"]}" stroke="{col}" stroke-width="1.2"/>'
            f'<text x="{px + pw / 2}" y="177" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{text_col}">{esc(label)}</text>'
        )
        px += pw + 12

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(DISPLAY_NAME)}">
  <defs>
    <pattern id="{grid_id}" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="{t['accent']}" stop-opacity="0.02"/>
      <stop offset="100%" stop-color="{t['teal']}" stop-opacity="0.08"/>
    </linearGradient>
    <style>
      @keyframes roleCycle {{
        0% {{ opacity: 0; transform: translateY(4px); }}
        6% {{ opacity: 1; transform: translateY(0); }}
        28% {{ opacity: 1; transform: translateY(0); }}
        33.3% {{ opacity: 0; transform: translateY(-4px); }}
        100% {{ opacity: 0; }}
      }}
      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      @keyframes scanLine {{
        0% {{ transform: translateX(-160px); opacity: 0; }}
        20% {{ opacity: 0.5; }}
        80% {{ opacity: 0.5; }}
        100% {{ transform: translateX({w}px); opacity: 0; }}
      }}
    </style>
  </defs>

  <path d="{outer}" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>
  <path d="{outer}" fill="url(#{grid_id})" opacity="0.6"/>
  <path d="{outer}" fill="url(#accentGrad)"/>

  <rect x="1" y="1" width="7" height="{h - 23}" fill="{t['accent']}"/>
  <polygon points="{w - 135},1 {w - 60},1 {w - 1},60 {w - 1},115" fill="{t['accent']}" opacity="0.10"/>
  <polygon points="{w - 205},{h - 1} {w - 145},{h - 1} {w - 95},{h - 52} {w - 155},{h - 52}" fill="{t['teal']}" opacity="0.12"/>
  <circle cx="{w - 90}" cy="112" r="36" fill="none" stroke="{t['border']}" stroke-width="1.2" stroke-dasharray="4 4"/>
  <circle cx="{w - 90}" cy="112" r="20" fill="none" stroke="{t['accent']}" stroke-width="1.2" opacity="0.65"/>
  <line x1="{w - 136}" y1="112" x2="{w - 44}" y2="112" stroke="{t['accent']}" stroke-width="1" opacity="0.45"/>
  <line x1="{w - 90}" y1="66" x2="{w - 90}" y2="158" stroke="{t['accent']}" stroke-width="1" opacity="0.45"/>

  <rect x="0" y="1" width="140" height="2.5" fill="{t['teal']}" style="animation: scanLine 5.5s ease-in-out infinite;"/>

  <text x="48" y="42" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="2.2" fill="{t['accent']}">// AGENT PROFILE</text>
  <text x="190" y="42" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="1.6" fill="{t['muted']}">CALLSIGN: {esc(CALLSIGN)}</text>

  <circle cx="{w - 136}" cy="38" r="4" fill="{t['green']}" style="animation: pulseDot 2s ease-in-out infinite;"/>
  <text x="{w - 126}" y="42" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.4" fill="{t['green']}">ONLINE · READY</text>

  <text x="46" y="102" font-family="{FONT_SANS}" font-size="48" font-weight="900" letter-spacing="2" fill="{t['text']}">{esc(DISPLAY_NAME)}</text>
  <rect x="48" y="112" width="110" height="3" fill="{t['accent']}"/>
  <rect x="164" y="112" width="24" height="3" fill="{t['teal']}"/>

  {"".join(role_svg_items)}
  {"".join(pill_svgs)}

  {corner_brackets(w, h, pad=10, size=12, color=t['teal'])}
</svg>"""


def gen_social_pill(label: str, sub: str, accent: str, t: dict[str, str]) -> str:
    w = max(136, len(label) * 9 + 46)
    h = 34
    outer = chamfer_path(1, 1, w - 2, h - 2, cut=7)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <path d="{outer}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="4" height="{h - 8}" fill="{accent}"/>
  <polygon points="16,12 22,17 16,22" fill="{accent}"/>
  <text x="30" y="21" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.3" fill="{t['text']}">{esc(label)}</text>
  <text x="{w - 10}" y="21" text-anchor="end" font-family="{FONT_MONO}" font-size="9" fill="{t['muted']}">{esc(sub)}</text>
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
        cx = 24 + col_i * 172
        cy = 58 + row_i * 74
        p = chamfer_path(cx, cy, 158, 60, cut=8)
        cells.append(
            f'<path d="{p}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="{cx}" y="{cy}" width="3" height="24" fill="{col}"/>'
            f'<text x="{cx + 14}" y="{cy + 20}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.1" fill="{t["muted"]}">{esc(label)}</text>'
            f'<text x="{cx + 14}" y="{cy + 47}" font-family="{FONT_SANS}" font-size="24" font-weight="800" fill="{t["text"]}">{esc(val)}</text>'
        )

    rx, ry, rw, rh = 550, 58, 266, 134
    rp = chamfer_path(rx, ry, rw, rh, cut=12)
    cur = gh["current_streak"]
    lng = gh["longest_streak"]
    ratio = min(1.0, cur / max(lng, 1)) if lng > 0 else 0.0
    circ = 2 * math.pi * 36
    dash = circ * ratio

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Combat Record">
  {shell}
  {"".join(cells)}

  <path d="{rp}" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <text x="{rx + 18}" y="{ry + 22}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="{t['accent']}">ACTIVE STREAK</text>
  <text x="{rx + rw - 16}" y="{ry + 22}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1" fill="{rank_color}">{esc(rank_name)}</text>

  <g transform="translate({rx + 66}, {ry + 78})">
    <circle r="36" fill="none" stroke="{t['bar_track']}" stroke-width="6"/>
    <circle r="36" fill="none" stroke="{t['accent']}" stroke-width="6"
            stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="butt"
            transform="rotate(-90)"/>
    <text y="6" text-anchor="middle" font-family="{FONT_SANS}" font-size="24" font-weight="900" fill="{t['text']}">{cur}</text>
    <text y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1" fill="{t['muted']}">DAYS</text>
  </g>

  <text x="{rx + 124}" y="{ry + 62}" font-family="{FONT_MONO}" font-size="9.5" fill="{t['muted']}">LONGEST STREAK</text>
  <text x="{rx + 124}" y="{ry + 83}" font-family="{FONT_SANS}" font-size="20" font-weight="800" fill="{t['teal']}">{lng} days</text>
  <text x="{rx + 124}" y="{ry + 104}" font-family="{FONT_MONO}" font-size="9.5" fill="{t['muted']}">YEARLY CONTRIBS</text>
  <text x="{rx + 124}" y="{ry + 123}" font-family="{FONT_SANS}" font-size="16" font-weight="800" fill="{t['text']}">{fmt_num(gh['cal_total'])}</text>
</svg>"""


def gen_langs(gh: dict[str, Any], t: dict[str, str]) -> str:
    w, h = 412, 224
    shell = tactical_card_shell(w, h, t, "// 02 · LOADOUT", cut=14, right_tag="TOP LANGS")
    langs = gh["langs"][:6]

    bar_x, bar_y, bar_w, bar_h = 22, 54, w - 44, 10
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
        fill_w = max(4.0, (lg["pct"] / 100.0) * 186)
        rows.append(
            f'<rect x="22" y="{ry - 9}" width="8" height="8" fill="{lg["color"]}"/>'
            f'<text x="38" y="{ry}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t["text"]}">{esc(lg["name"])}</text>'
            f'<rect x="148" y="{ry - 8}" width="186" height="6" fill="{t["bar_track"]}"/>'
            f'<rect x="148" y="{ry - 8}" width="{fill_w:.1f}" height="6" fill="{lg["color"]}"/>'
            f'<text x="{w - 22}" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["muted"]}">{lg["pct"]:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top Languages">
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
        bx = 22 + ci * 126
        by = 54 + ri * 80
        bp = chamfer_path(bx, by, 114, 68, cut=8)
        cx, cy = bx + 57, by + 23
        hex_pts = f"{cx},{cy - 12} {cx + 11},{cy - 6} {cx + 11},{cy + 6} {cx},{cy + 12} {cx - 11},{cy + 6} {cx - 11},{cy - 6}"
        cells.append(
            f'<path d="{bp}" fill="{t["surface"]}" stroke="{color}" stroke-width="1.1" stroke-opacity="0.8"/>'
            f'<polygon points="{hex_pts}" fill="{color}" fill-opacity="0.18" stroke="{color}" stroke-width="1.3"/>'
            f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="800" fill="{color}">{esc(val)}</text>'
            f'<text x="{cx}" y="{by + 48}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="0.8" fill="{t["text"]}">{esc(label)}</text>'
            f'<text x="{cx}" y="{by + 60}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.5" font-weight="700" letter-spacing="0.9" fill="{color}">{esc(tier_name)}</text>'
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
        rx = 22 + ci * 406
        ry = 54 + ri * 66
        rp = chamfer_path(rx, ry, 390, 54, cut=9)
        name = r["name"] if len(r["name"]) <= 26 else r["name"][:24] + ".."
        cards.append(
            f'<path d="{rp}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="{rx}" y="{ry}" width="3.5" height="54" fill="{r["lang_color"]}"/>'
            f'<text x="{rx + 16}" y="{ry + 24}" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{t["text"]}">{esc(name)}</text>'
            f'<text x="{rx + 16}" y="{ry + 42}" font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}">● {esc(r["lang"])}   ★ {r["stars"]}   ⑂ {r["forks"]}</text>'
            f'<text x="{rx + 374}" y="{ry + 26}" text-anchor="end" font-family="{FONT_SANS}" font-size="16" font-weight="800" fill="{t["accent"]}">{r["commits"]}</text>'
            f'<text x="{rx + 374}" y="{ry + 41}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" letter-spacing="0.8" fill="{t["muted"]}">COMMITS</text>'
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
    dash = circ * min(1.0, max(0.03, total_pct))

    bars = [
        ("EASY", lc["easy"], lc["easy_total"], t["green"]),
        ("MEDIUM", lc["medium"], lc["medium_total"], t["amber"]),
        ("HARD", lc["hard"], lc["hard_total"], t["red_bar"]),
    ]
    bar_svgs = []
    for i, (label, solved, total, col) in enumerate(bars):
        by = 86 + i * 40
        bw = 212
        fw = max(4.0, (solved / max(total, 1)) * bw)
        bar_svgs.append(
            f'<text x="172" y="{by}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{col}">{label}</text>'
            f'<text x="384" y="{by}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["text"]}">{solved}<tspan fill="{t["muted"]}">/{total}</tspan></text>'
            f'<rect x="172" y="{by + 8}" width="{bw}" height="8" fill="{t["bar_track"]}"/>'
            f'<rect x="172" y="{by + 8}" width="{fw:.1f}" height="8" fill="{col}"/>'
        )

    rank_str = f"RANK #{fmt_num(lc['ranking'])}" if lc["ranking"] > 0 else "UNRANKED / ACTIVE"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="LeetCode Stats">
  {shell}
  <g transform="translate(88, 128)">
    <circle r="42" fill="none" stroke="{t['bar_track']}" stroke-width="8"/>
    <circle r="42" fill="none" stroke="{t['teal']}" stroke-width="8"
            stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90)"/>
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

    lines = wrap_text(f'"{quote}"', max_chars=36, max_lines=4)
    start_y = 104 if len(lines) <= 3 else 92
    line_svgs = [
        f'<text x="36" y="{start_y + i * 24}" font-family="{FONT_SANS}" font-size="16" font-weight="600" fill="{t["text"]}">{esc(line)}</text>'
        for i, line in enumerate(lines)
    ]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Daily Dev Quote">
  {shell}
  <text x="26" y="72" font-family="{FONT_MONO}" font-size="26" font-weight="900" fill="{t['accent']}" opacity="0.75">»</text>
  {"".join(line_svgs)}
  <line x1="36" y1="184" x2="72" y2="184" stroke="{t['teal']}" stroke-width="2"/>
  <text x="82" y="188" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1" fill="{t['teal']}">{esc(author.upper())}</text>
</svg>"""


def gen_techstack(t: dict[str, str]) -> str:
    w, h = 840, 232
    shell = tactical_card_shell(w, h, t, "// 07 · ARSENAL & TECH STACK", cut=16, right_tag="26 TOOLS")

    rows = []
    for i, (cat, items) in enumerate(TECH_CATEGORIES):
        ry = 62 + i * 41
        rows.append(
            f'<text x="24" y="{ry + 16}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1" fill="{t["accent"]}">{esc(cat)}</text>'
        )
        px = 192
        for item in items:
            pw = max(62, len(item) * 7.6 + 20)
            p = chamfer_path(px, ry, pw, 26, cut=5)
            rows.append(
                f'<path d="{p}" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
                f'<text x="{px + pw / 2}" y="{ry + 17}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t["text"]}">{esc(item)}</text>'
            )
            px += pw + 8

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech Stack">
  {shell}
  {"".join(rows)}
</svg>"""


def gen_article(t: dict[str, str]) -> str:
    w, h = 840, 114
    shell = tactical_card_shell(w, h, t, "// 08 · INTEL BRIEF · MEDIUM", cut=14, right_tag="READ ARTICLE ↗")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Featured Medium Article">
  {shell}
  <text x="24" y="68" font-family="{FONT_SANS}" font-size="17" font-weight="800" fill="{t['text']}">{esc(ARTICLE_TITLE)}</text>
  <text x="24" y="92" font-family="{FONT_MONO}" font-size="11.5" fill="{t['muted']}">{esc(ARTICLE_SUB)}</text>
  <rect x="{w - 134}" y="58" width="110" height="32" fill="{t['accent']}"/>
  <text x="{w - 79}" y="79" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.2" fill="#FFFFFF">OPEN INTEL</text>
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
