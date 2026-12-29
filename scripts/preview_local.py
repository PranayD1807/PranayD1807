#!/usr/bin/env python3
"""Quick local preview server for PranayD1807's GitHub profile README (dark mode).

Usage:
  python3 scripts/preview_local.py            # Live LeetCode + GITHUB_TOKEN (if set)
  python3 scripts/preview_local.py --demo     # Offline demo data (no tokens required)
  python3 scripts/preview_local.py --port 9000 --no-open
"""

from __future__ import annotations

import argparse
import functools
import http.server
import os
import re
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / ".preview"

PREVIEW_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>PranayD1807 — Local Profile Preview</title>
  <style>
    * { box-sizing: border-box; }
    body { margin:0; padding:24px 16px 64px; background:#0d1117; color:#e6edf3; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif; }
    .toolbar { max-width:900px; margin:0 auto 18px; display:flex; justify-content:space-between; align-items:center; padding:10px 16px; background:#161b22; border:1px solid #30363d; border-radius:6px; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; color:#8b949e; }
    .container { max-width:900px; margin:0 auto; padding:40px 30px; background:#161b22; border:1px solid #30363d; border-radius:10px; }
    .center { text-align:center; }
    .socials { display:flex; justify-content:center; flex-wrap:wrap; gap:12px; margin:24px 0 28px; }
    .socials img { height:34px; display:block; }
    .full { width:100%; max-width:840px; height:auto; display:block; margin:0 auto; }
    .row { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:24px; max-width:840px; margin:28px auto; }
    .row img { width:100%; height:auto; display:block; }
    @media (max-width:720px) { .row { grid-template-columns:1fr; } }
    hr { border:none; border-top:1px solid #30363d; margin:38px 0; }
    h3 { font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:14px; letter-spacing:1.2px; color:#FF4655; margin:0 0 12px; }
    ul { margin:0; padding-left:20px; line-height:1.75; font-size:14.5px; }
    a { color:#1CE8D0; text-decoration:none; }
    a:hover { text-decoration:underline; }
    .gap { height:28px; }
    .note { text-align:center; color:#8b949e; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; padding:12px; border:1px dashed #30363d; }
  </style>
</head>
<body>
  <div class="toolbar">
    <span>LOCAL PREVIEW: PranayD1807/README.md (DARK MODE)</span>
    <span>__MODE_NOTE__</span>
  </div>
  <div class="container">
    <div class="center">
      <img class="full" src="hero-dark.svg?v=__BUST__" alt="Hero Banner" />
      <div class="socials">
        <a href="https://linkedin.com/in/pranay-dhongade-8bb91a202" target="_blank"><img src="social-linkedin-dark.svg?v=__BUST__" alt="LinkedIn" /></a>
        <a href="https://portfolio-2-0-chi-woad.vercel.app/" target="_blank"><img src="social-portfolio-dark.svg?v=__BUST__" alt="Portfolio" /></a>
        <a href="https://instagram.com/pranay.d_mellow" target="_blank"><img src="social-instagram-dark.svg?v=__BUST__" alt="Instagram" /></a>
        <a href="https://medium.com/@pranaydhongade1234/reliable-ble-scanning-in-background-locked-state-on-android-overcoming-os-restrictions-ccf58a63f34d" target="_blank"><img src="social-medium-dark.svg?v=__BUST__" alt="Medium" /></a>
      </div>
      <img class="full" src="abilities-dark.svg?v=__BUST__" alt="Core Skills Loadout" />
    </div>
    <hr />
    <img class="full" src="header-briefing-dark.svg?v=__BUST__" alt="// BRIEFING" />
    <div style="height:12px"></div>
    <ul>
      <li><strong>Current Mission:</strong> Junior Software Engineer at <a href="https://vigocare.com/">Vigocare</a> — building high-throughput BLE streams, Android SDKs, and Health-Tech microservices.</li>
      <li><strong>Loadout:</strong> Kotlin, Android, Flutter, Next.js, TypeScript, and MERN stack across mobile and full-stack platforms.</li>
      <li><strong>Notable Builds:</strong> <a href="https://mellow-tools.vercel.app/">Mellow Tools</a> (productivity web toolkit) and <a href="https://github.com/PranayD1807/Poketwo-Helper">Poketwo-Helper</a> (Discord utility bot, 98k+ messages processed).</li>
      <li><strong>Ask Me About:</strong> Android Development, Kotlin, BLE, gRPC, or Full-Stack Engineering.</li>
      <li><strong>Off-Duty:</strong> Code, debug, and game — all in one sitting.</li>
    </ul>
    <hr />
    <img class="full" src="stats-dark.svg?v=__BUST__" alt="GitHub Career Stats & Milestones" />
    <div class="gap"></div>
    <img class="full" src="langs-dark.svg?v=__BUST__" alt="Top Languages" />
    <div class="gap"></div>
    <img class="full" src="repos-dark.svg?v=__BUST__" alt="Top Repositories" />
    <div class="row">
      <a href="https://leetcode.com/u/Mellow-XD/" target="_blank"><img src="leetcode-dark.svg?v=__BUST__" alt="LeetCode Stats" /></a>
      <img src="quote-dark.svg?v=__BUST__" alt="Daily Dev Quote" />
    </div>
    <img class="full" src="techstack-dark.svg?v=__BUST__" alt="Tech Stack Arsenal" />
    <div class="gap"></div>
    <a href="https://medium.com/@pranaydhongade1234/reliable-ble-scanning-in-background-locked-state-on-android-overcoming-os-restrictions-ccf58a63f34d" target="_blank">
      <img class="full" src="article-dark.svg?v=__BUST__" alt="Featured Medium Article" />
    </a>
    <hr />
    <img class="full" src="header-deployments-dark.svg?v=__BUST__" alt="// FEATURED DEPLOYMENTS" />
    <div style="height:14px"></div>
    <a href="https://mellow-tools.vercel.app/" target="_blank"><img class="full" src="featured-mellow-tools-dark.svg?v=__BUST__" alt="Mellow Tools" /></a>
    <div style="height:14px"></div>
    <a href="https://github.com/PranayD1807/Poketwo-Helper" target="_blank"><img class="full" src="featured-poketwo-dark.svg?v=__BUST__" alt="Poketwo-Helper" /></a>
    <div style="height:14px"></div>
    <a href="https://github.com/PranayD1807/Commit-Roaster" target="_blank"><img class="full" src="featured-commit-roaster-dark.svg?v=__BUST__" alt="Commit-Roaster" /></a>
    <hr />
    <img class="full" src="header-grid-dark.svg?v=__BUST__" alt="// CONTRIBUTION GRID" />
    <div style="height:14px"></div>
    __SNAKE_BLOCK__
  </div>
</body>
</html>
"""


def try_extract_snake(out_dir: Path) -> bool:
    proc = subprocess.run(
        ["git", "show", "origin/output:github-contribution-grid-snake-dark.svg"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0 or not proc.stdout:
        return False
    root_css = ":root{--cb:#0D1117;--cs:#FF4655;--ce:#151C25;--c0:#151C25;--c1:#0D3D38;--c2:#0F766E;--c3:#14B8A6;--c4:#1CE8D0}"
    svg = re.sub(r":root\{[^}]+\}", root_css, proc.stdout, count=1)
    (out_dir / "snake-dark.svg").write_text(svg, encoding="utf-8")
    return True


def main() -> None:
    import time

    parser = argparse.ArgumentParser(description="Generate and serve a local preview of the profile README.")
    parser.add_argument("--demo", action="store_true", help="Use offline demo data (no API calls)")
    parser.add_argument("--port", type=int, default=8765, help="Local HTTP server port (default: 8765)")
    parser.add_argument("--no-open", action="store_true", help="Do not open browser automatically")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(ROOT / "scripts" / "generate_profile_svgs.py"), "--out", str(OUT_DIR)]
    if args.demo:
        cmd.append("--demo")
    subprocess.run(cmd, cwd=ROOT, env=os.environ.copy(), check=True)

    bust = str(int(time.time()))
    has_snake = try_extract_snake(OUT_DIR)
    snake_block = (
        f'<img class="full" src="snake-dark.svg?v={bust}" alt="GitHub Contribution Snake" />'
        if has_snake
        else '<div class="note">Snake SVG is generated in GitHub Actions (origin/output not found locally).</div>'
    )
    mode_note = "demo data" if args.demo else "live data"
    html = (
        PREVIEW_HTML.replace("__SNAKE_BLOCK__", snake_block)
        .replace("__BUST__", bust)
        .replace("__MODE_NOTE__", mode_note)
    )
    (OUT_DIR / "index.html").write_text(html, encoding="utf-8")

    url = f"http://127.0.0.1:{args.port}/index.html"
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT_DIR))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"\nServing local preview at {url}  (Press Ctrl+C to stop)")
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped preview server.")
        server.server_close()


if __name__ == "__main__":
    main()
