"""Generate self-hosted Minimal Editorial Dark SVG assets for espelho-07 profile README.

Sized natively for GitHub's ~830-880px README column so typography renders at crisp,
comfortable 1:1 reading scale without browser downscaling.

Usage:
    python scripts/generate_cards.py --input path/to/gh_stats.json --outdir assets
"""

from __future__ import annotations

import argparse
import collections
import html
import json
import math
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

FONT_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

# Minimal Editorial Dark (Zinc) palette — boosted contrast for readability
BG = "#09090b"
CARD = "#101013"
BORDER = "#27272a"
GRID = "#222227"
TEXT_PRIMARY = "#fafafa"
TEXT_SECONDARY = "#d4d4d8"
TEXT_MUTED = "#a1a1aa"
LANG_SHADES = ["#fafafa", "#d4d4d8", "#a1a1aa", "#71717a", "#52525b", "#3f3f46"]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def parse_stats(data: dict) -> dict:
    viewer = data["data"]["viewer"]
    cc = viewer["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    days = sorted(
        [day for w in weeks for day in w["contributionDays"]],
        key=lambda x: x["date"],
    )

    longest = cur = 0
    for day in days:
        if day["contributionCount"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0

    curr_streak = 0
    for idx, day in enumerate(reversed(days)):
        if day["contributionCount"] > 0:
            curr_streak += 1
        elif idx == 0:
            continue
        else:
            break

    nodes = viewer["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in nodes)
    pub_repos = sum(1 for r in nodes if not r["isPrivate"])
    priv_repos = sum(1 for r in nodes if r["isPrivate"])

    lang_bytes: collections.Counter[str] = collections.Counter()
    for r in nodes:
        for edge in r["languages"]["edges"]:
            lang_bytes[edge["node"]["name"]] += edge["size"]
    total_bytes = sum(lang_bytes.values()) or 1
    top_langs: List[Tuple[str, float]] = [
        (name, round(size * 100.0 / total_bytes, 1))
        for name, size in lang_bytes.most_common(6)
    ]

    weekly_totals: List[Tuple[str, int]] = []
    for w in weeks:
        w_days = w["contributionDays"]
        if not w_days:
            continue
        weekly_totals.append((w_days[0]["date"], sum(d["contributionCount"] for d in w_days)))

    return {
        "name": "Darpan Parmar",
        "login": viewer["login"],
        "total_contributions": cal["totalContributions"],
        "public_commits": cc["totalCommitContributions"],
        "private_contributions": cc["restrictedContributionsCount"],
        "prs": cc["totalPullRequestContributions"],
        "stars": stars,
        "public_repos": pub_repos,
        "private_repos": priv_repos,
        "total_repos": pub_repos + priv_repos,
        "current_streak": curr_streak,
        "longest_streak": longest,
        "top_langs": top_langs,
        "weekly_totals": weekly_totals,
        "last_date": days[-1]["date"] if days else "",
    }


def render_hero(stats: dict) -> str:
    total = f"{stats['total_contributions']:,}"
    repos = stats["total_repos"]
    peak = stats["longest_streak"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="248" viewBox="0 0 880 248" role="img" aria-label="Darpan Parmar — Full-Stack, Mobile &amp; Applied AI Engineer">
  <defs>
    <pattern id="dotGrid" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1" fill="#27272a" opacity="0.6" />
    </pattern>
    <radialGradient id="topGlow" cx="50%" cy="0%" r="75%">
      <stop offset="0%" stop-color="#27272a" stop-opacity="0.5" />
      <stop offset="100%" stop-color="{BG}" stop-opacity="0" />
    </radialGradient>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="247" rx="14" fill="{BG}" stroke="{BORDER}" />
  <rect x="1" y="1" width="878" height="246" rx="13" fill="url(#dotGrid)" />
  <rect x="1" y="1" width="878" height="246" rx="13" fill="url(#topGlow)" />

  <!-- Eyebrow -->
  <text x="40" y="54" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="13" font-weight="500" letter-spacing="0.8">DARSHAN UNIVERSITY · 3RD-YEAR B.TECH CSE · INDIA</text>

  <!-- Availability pill -->
  <g transform="translate(568, 32)">
    <rect width="272" height="34" rx="17" fill="{CARD}" stroke="{BORDER}" />
    <circle cx="18" cy="17" r="4.5" fill="{TEXT_PRIMARY}" />
    <text x="32" y="21.5" fill="{TEXT_SECONDARY}" font-family="{FONT_STACK}" font-size="13" font-weight="500">Available for internships &amp; collabs</text>
  </g>

  <!-- Name -->
  <text x="40" y="128" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="54" font-weight="700" letter-spacing="-1.6">{esc(stats['name'])}</text>

  <!-- Subtitle -->
  <text x="40" y="168" fill="{TEXT_SECONDARY}" font-family="{FONT_STACK}" font-size="19" font-weight="400">Full-Stack, Mobile &amp; Applied AI Engineer — shipping real software end-to-end.</text>

  <!-- Bottom metadata strip -->
  <line x1="40" y1="196" x2="840" y2="196" stroke="{GRID}" />
  <text x="40" y="224" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="13">@{esc(stats['login'])}  ·  {total} contributions (12m)  ·  {repos} repos  ·  {peak}d peak streak</text>
  <text x="840" y="224" text-anchor="end" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="13" font-weight="500">darpanparmar.me</text>
</svg>
"""


def render_dashboard(stats: dict) -> str:
    # 2 spacious top cards (431px each, 18px gap) + 1 full-width Languages card (880px)
    total_str = f"{stats['total_contributions']:,}"
    pub_str = f"{stats['public_commits']:,}"
    priv_str = f"{stats['private_contributions']:,}"
    repos_str = f"{stats['total_repos']}"
    stars_str = f"{stats['stars']}"

    radius = 48
    circumference = 2 * math.pi * radius
    ratio = min(max(stats["current_streak"] / max(stats["longest_streak"], 1), 0.1), 1.0)
    dash = circumference * ratio

    bar_x, bar_y, bar_w, bar_h = 32, 266, 816, 12
    total_pct = sum(p for _, p in stats["top_langs"]) or 100.0
    curr_x = float(bar_x)
    bar_rects = []
    legend_items = []
    for i, (lang, pct) in enumerate(stats["top_langs"]):
        shade = LANG_SHADES[i % len(LANG_SHADES)]
        seg_w = max((pct / total_pct) * bar_w, 3.0)
        bar_rects.append(
            f'<rect x="{curr_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{shade}" />'
        )
        curr_x += seg_w

        col = i % 3
        row = i // 3
        lx = 32 + col * 278
        ly = 312 + row * 32
        legend_items.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4.5}" r="5" fill="{shade}" />'
            f'<text x="{lx + 20}" y="{ly}" fill="{TEXT_SECONDARY}" font-family="{FONT_STACK}" font-size="15">{esc(lang)}</text>'
            f'<text x="{lx + 236}" y="{ly}" text-anchor="end" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="14.5" font-weight="600">{pct:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="368" viewBox="0 0 880 368" role="img" aria-label="GitHub Activity, Streak, and Language Metrics">
  <defs>
    <clipPath id="langBarClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" />
    </clipPath>
  </defs>

  <!-- Card 1: Contributions & Impact -->
  <rect x="0.5" y="0.5" width="430" height="190" rx="14" fill="{CARD}" stroke="{BORDER}" />
  <text x="28" y="36" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12.5" font-weight="500" letter-spacing="1">CONTRIBUTIONS · 12M</text>
  <text x="28" y="88" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="48" font-weight="700" letter-spacing="-1.2">{total_str}</text>
  <line x1="28" y1="108" x2="402" y2="108" stroke="{GRID}" />

  <text x="28" y="132" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="13">Public commits</text>
  <text x="28" y="156" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="17" font-weight="600">{pub_str}</text>

  <text x="166" y="132" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="13">Private activity</text>
  <text x="166" y="156" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="17" font-weight="600">{priv_str}</text>

  <text x="308" y="132" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="13">Repos / Stars</text>
  <text x="308" y="156" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="17" font-weight="600">{repos_str} <tspan fill="{TEXT_MUTED}" font-weight="400">/</tspan> {stars_str}</text>

  <text x="28" y="178" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="11.5">{stats['public_repos']} public · {stats['private_repos']} private owned repositories</text>

  <!-- Card 2: Streak & Consistency -->
  <rect x="449.5" y="0.5" width="430" height="190" rx="14" fill="{CARD}" stroke="{BORDER}" />
  <text x="478" y="36" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12.5" font-weight="500" letter-spacing="1">CONSISTENCY &amp; STREAK</text>

  <g transform="translate(546, 114)">
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="{GRID}" stroke-width="9" />
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="{TEXT_PRIMARY}" stroke-width="9" stroke-linecap="round"
            stroke-dasharray="{dash:.1f} {circumference:.1f}" transform="rotate(-90)" />
    <text x="0" y="6" text-anchor="middle" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="28" font-weight="700">{stats['current_streak']}d</text>
    <text x="0" y="24" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="10.5">CURRENT</text>
  </g>

  <text x="640" y="92" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="13.5">Longest streak</text>
  <text x="640" y="126" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="34" font-weight="700">{stats['longest_streak']} <tspan fill="{TEXT_SECONDARY}" font-size="17" font-weight="400">days</tspan></text>
  <text x="640" y="158" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="13.5">Pull requests: <tspan fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-weight="600">{stats['prs']}</tspan></text>

  <!-- Card 3: Full-width Languages -->
  <rect x="0.5" y="208.5" width="879" height="159" rx="14" fill="{CARD}" stroke="{BORDER}" />
  <text x="32" y="244" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12.5" font-weight="500" letter-spacing="1">TOP LANGUAGES · BY CODE VOLUME</text>
  <text x="848" y="244" text-anchor="end" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12.5">{repos_str} owned non-fork repos</text>

  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{GRID}" />
  <g clip-path="url(#langBarClip)">
    {''.join(bar_rects)}
  </g>

  {''.join(legend_items)}
</svg>
"""


def render_activity_graph(stats: dict) -> str:
    weekly = stats["weekly_totals"]
    if not weekly:
        weekly = [("2026-01-01", 0)]

    pad_l, pad_r, pad_t, pad_b = 54, 30, 66, 40
    w, h = 880, 224
    chart_w = w - pad_l - pad_r
    chart_h = h - pad_t - pad_b

    counts = [c for _, c in weekly]
    max_val = max(counts) if max(counts) > 0 else 1
    peak_idx = counts.index(max(counts))
    n = max(len(weekly) - 1, 1)

    pts = []
    for i, (_, c) in enumerate(weekly):
        x = pad_l + (i / n) * chart_w
        y = pad_t + chart_h - (c / max_val) * chart_h
        pts.append((x, y))

    line_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area_d = line_d + f" L {pts[-1][0]:.1f} {pad_t + chart_h:.1f} L {pts[0][0]:.1f} {pad_t + chart_h:.1f} Z"

    grid_lines = []
    for frac in (0.0, 0.5, 1.0):
        gy = pad_t + chart_h * (1 - frac)
        val = int(round(max_val * frac))
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" stroke="{GRID}" stroke-dasharray="3 4" />'
            f'<text x="{pad_l - 12}" y="{gy + 4.5:.1f}" text-anchor="end" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12">{val}</text>'
        )

    month_labels = []
    seen_months = set()
    for i, (date_str, _) in enumerate(weekly):
        ym = date_str[:7]
        if ym not in seen_months:
            seen_months.add(ym)
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            mx = pad_l + (i / n) * chart_w
            if i == 0 or (w - pad_r - mx) > 28:
                month_labels.append(
                    f'<text x="{mx:.1f}" y="{h - 14}" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12">{dt.strftime("%b")}</text>'
                )

    px, py = pts[peak_idx]
    peak_label_x = min(max(px, pad_l + 68), w - pad_r - 68)
    peak_val = counts[peak_idx]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="52-week weekly contribution activity graph">
  <defs>
    <linearGradient id="areaFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{TEXT_PRIMARY}" stop-opacity="0.2" />
      <stop offset="100%" stop-color="{TEXT_PRIMARY}" stop-opacity="0.01" />
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{CARD}" stroke="{BORDER}" />

  <text x="28" y="34" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12.5" font-weight="500" letter-spacing="1">WEEKLY CONTRIBUTION VELOCITY · LAST 52 WEEKS</text>
  <text x="{w - 28}" y="34" text-anchor="end" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12">UPDATED {esc(stats['last_date'])}</text>

  {''.join(grid_lines)}
  <path d="{area_d}" fill="url(#areaFade)" />
  <path d="{line_d}" fill="none" stroke="{TEXT_PRIMARY}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" />

  <circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="{TEXT_PRIMARY}" stroke="{CARD}" stroke-width="2" />
  <text x="{peak_label_x:.1f}" y="{max(py - 12, 54):.1f}" text-anchor="middle" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="12" font-weight="600">Peak: {peak_val}/wk</text>

  {''.join(month_labels)}
</svg>
"""


def render_footer(stats: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="52" viewBox="0 0 880 52" role="img" aria-label="Footer">
  <rect x="0.5" y="0.5" width="879" height="51" rx="10" fill="{BG}" stroke="{BORDER}" />
  <text x="28" y="30.5" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="13">DARPAN PARMAR · @{esc(stats['login'])}</text>
  <text x="852" y="30.5" text-anchor="end" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="12.5">Self-hosted SVGs · Zero third-party downtime</text>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Path to GraphQL JSON response")
    parser.add_argument("--outdir", default="assets", help="Output directory for SVGs")
    args = parser.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
    stats = parse_stats(data)
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    (out / "hero.svg").write_text(render_hero(stats), encoding="utf-8")
    (out / "stats-dashboard.svg").write_text(render_dashboard(stats), encoding="utf-8")
    (out / "activity-graph.svg").write_text(render_activity_graph(stats), encoding="utf-8")
    (out / "footer.svg").write_text(render_footer(stats), encoding="utf-8")
    print(f"Generated 4 SVGs in {out.resolve()}")


if __name__ == "__main__":
    main()
