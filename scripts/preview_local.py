#!/usr/bin/env python3
"""Quick local preview server for PranayD1807's GitHub profile README.

Usage:
  python3 scripts/preview_local.py            # Live LeetCode + GitHub token (if set)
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
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>PranayD1807 — Local Profile Preview</title>
  <style>
    :root { --page-bg:#0d1117; --border:#30363d; --text:#e6edf3; --muted:#8b949e; --accent:#FF4655; --surface:#161b22; --link:#1CE8D0; }
    html[data-theme="light"] { --page-bg:#ffffff; --border:#d0d7de; --text:#1f2328; --muted:#57606a; --accent:#D62839; --surface:#ffffff; --link:#0F766E; }
    * { box-sizing: border-box; }
    body { margin:0; padding:24px 16px 64px; background:var(--page-bg); color:var(--text); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif; transition:background .2s,color .2s; }
    .toolbar { max-width:900px; margin:0 auto 18px; display:flex; justify-content:space-between; align-items:center; padding:10px 16px; background:var(--surface); border:1px solid var(--border); border-radius:6px; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; }
    .toggle-btn { background:var(--accent); color:#fff; border:none; padding:7px 14px; font-weight:700; font-family:inherit; letter-spacing:.8px; cursor:pointer; }
    .container { max-width:900px; margin:0 auto; padding:40px 30px; background:var(--surface); border:1px solid var(--border); border-radius:10px; }
    .center { text-align:center; }
    .socials { display:flex; justify-content:center; flex-wrap:wrap; gap:12px; margin:24px 0 28px; }
    .socials img { height:34px; display:block; }
    .full { width:100%; max-width:840px; height:auto; display:block; margin:0 auto; }
    .row { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:24px; max-width:840px; margin:28px auto; }
    .row img { width:100%; height:auto; display:block; }
    @media (max-width:720px) { .row { grid-template-columns:1fr; } }
    hr { border:none; border-top:1px solid var(--border); margin:38px 0; }
    h3 { font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:14px; letter-spacing:1.2px; color:var(--accent); margin:0 0 12px; }
    ul { margin:0; padding-left:20px; line-height:1.75; font-size:14.5px; }
    a { color:var(--link); text-decoration:none; }
    a:hover { text-decoration:underline; }
    .gap { height:28px; }
    .note { text-align:center; color:var(--muted); font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; padding:12px; border:1px dashed var(--border); }
  </style>
</head>
<body>
  <div class="toolbar">
    <span>LOCAL PREVIEW: PranayD1807/README.md — Mode: <strong id="modeLabel">DARK</strong></span>
    <button class="toggle-btn" id="themeToggle">SWITCH TO LIGHT</button>
  </div>
  <div class="container">
    <div class="center">
      <img class="full" data-base="hero" alt="Hero Banner" />
      <div class="socials">
        <a href="https://linkedin.com/in/pranay-dhongade-8bb91a202" target="_blank"><img data-base="social-linkedin" alt="LinkedIn" /></a>
        <a href="https://portfolio-2-0-chi-woad.vercel.app/" target="_blank"><img data-base="social-portfolio" alt="Portfolio" /></a>
        <a href="https://instagram.com/pranay.d_mellow" target="_blank"><img data-base="social-instagram" alt="Instagram" /></a>
        <a href="https://medium.com/@pranaydhongade1234/reliable-ble-scanning-in-background-locked-state-on-android-overcoming-os-restrictions-ccf58a63f34d" target="_blank"><img data-base="social-medium" alt="Medium" /></a>
      </div>
      <img class="full" data-base="abilities" alt="Core Skills Loadout" />
    </div>
    <hr />
    <h3>// BRIEFING</h3>
    <ul>
      <li><strong>Current Mission:</strong> Junior Software Engineer at <a href="https://vigocare.com/">Vigocare</a> — building high-throughput BLE streams, Android SDKs, and Health-Tech microservices.</li>
      <li><strong>Loadout:</strong> Kotlin, Android, Flutter, Next.js, TypeScript, and MERN stack across mobile and full-stack platforms.</li>
      <li><strong>Notable Builds:</strong> <a href="https://mellow-tools.vercel.app/">Mellow Tools</a> (productivity web toolkit) and <a href="https://github.com/PranayD1807/Poketwo-Helper">Poketwo-Helper</a> (Discord utility bot, 98k+ messages processed).</li>
      <li><strong>Ask Me About:</strong> Android Development, Kotlin, BLE, gRPC, or Full-Stack Engineering.</li>
      <li><strong>Off-Duty:</strong> Code, debug, and game — all in one sitting.</li>
    </ul>
    <hr />
    <img class="full" data-base="stats" alt="GitHub Stats" />
    <div class="gap"></div>
    <img class="full" data-base="langs" alt="Top Languages" />
    <div class="gap"></div>
    <img class="full" data-base="trophies" alt="Milestones" />
    <div class="gap"></div>
    <img class="full" data-base="repos" alt="Top Repositories" />
    <div class="row">
      <a href="https://leetcode.com/u/Mellow-XD/" target="_blank"><img data-base="leetcode" alt="LeetCode Stats" /></a>
      <img data-base="quote" alt="Daily Dev Quote" />
    </div>
    <img class="full" data-base="techstack" alt="Tech Stack Arsenal" />
    <div class="gap"></div>
    <a href="https://medium.com/@pranaydhongade1234/reliable-ble-scanning-in-background-locked-state-on-android-overcoming-os-restrictions-ccf58a63f34d" target="_blank">
      <img class="full" data-base="article" alt="Featured Medium Article" />
    </a>
    <hr />
    <h3>// FEATURED DEPLOYMENTS</h3>
    <a href="https://mellow-tools.vercel.app/" target="_blank"><img class="full" data-base="featured-mellow-tools" alt="Mellow Tools" /></a>
    <div style="height:14px"></div>
    <a href="https://github.com/PranayD1807/Poketwo-Helper" target="_blank"><img class="full" data-base="featured-poketwo" alt="Poketwo-Helper" /></a>
    <div style="height:14px"></div>
    <a href="https://github.com/PranayD1807/Commit-Roaster" target="_blank"><img class="full" data-base="featured-commit-roaster" alt="Commit-Roaster" /></a>
    <hr />
    <h3>// CONTRIBUTION GRID</h3>
    __SNAKE_BLOCK__
  </div>
  <script>
    const html = document.documentElement;
    const btn = document.getElementById("themeToggle");
    const label = document.getElementById("modeLabel");
    function applyTheme(mode) {
      html.setAttribute("data-theme", mode);
      const bust = Date.now();
      document.querySelectorAll("img[data-base]").forEach(img => {
        img.src = `${img.dataset.base}-${mode}.svg?v=${bust}`;
      });
      label.textContent = mode.toUpperCase();
      btn.textContent = mode === "dark" ? "SWITCH TO LIGHT" : "SWITCH TO DARK";
    }
    btn.addEventListener("click", () => {
      applyTheme(html.getAttribute("data-theme") === "dark" ? "light" : "dark");
    });
    applyTheme("dark");
  </script>
</body>
</html>
"""


def try_extract_snake(out_dir: Path) -> bool:
    """Pull snake SVGs from origin/output if available and apply Valorant palettes."""
    palettes = {
        "github-contribution-grid-snake-dark.svg": (
            "snake-dark.svg",
            ":root{--cb:#0D1117;--cs:#FF4655;--ce:#151C25;--c0:#151C25;--c1:#0D3D38;--c2:#0F766E;--c3:#14B8A6;--c4:#1CE8D0}",
        ),
        "github-contribution-grid-snake.svg": (
            "snake-light.svg",
            ":root{--cb:#F4F1EC;--cs:#D62839;--ce:#DFD9CE;--c0:#DFD9CE;--c1:#99E6DC;--c2:#2DD4BF;--c3:#0D9488;--c4:#115E59}",
        ),
    }
    ok = True
    for src_name, (dst_name, root_css) in palettes.items():
        proc = subprocess.run(
            ["git", "show", f"origin/output:{src_name}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0 or not proc.stdout:
            ok = False
            continue
        svg = re.sub(r":root\{[^}]+\}", root_css, proc.stdout, count=1)
        (out_dir / dst_name).write_text(svg, encoding="utf-8")
    return ok


def main() -> None:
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

    has_snake = try_extract_snake(OUT_DIR)
    snake_block = (
        '<img class="full" data-base="snake" alt="GitHub Contribution Snake" />'
        if has_snake
        else '<div class="note">Snake SVGs are generated in GitHub Actions (origin/output not found locally).</div>'
    )
    (OUT_DIR / "index.html").write_text(PREVIEW_HTML.replace("__SNAKE_BLOCK__", snake_block), encoding="utf-8")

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
