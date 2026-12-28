"""Generate self-hosted Minimal Editorial Dark SVG assets for espelho-07 profile README.

Sized at 800px wide so GitHub's ~830px README column renders typography slightly
larger than 1:1 for effortless readability on both desktop and mobile.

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

# Minimal Editorial Dark (Zinc) palette — high contrast for comfortable reading
BG = "#09090b"
CARD = "#101013"
BORDER = "#27272a"
GRID = "#222227"
TEXT_PRIMARY = "#fafafa"
TEXT_SECONDARY = "#e4e4e7"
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
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="286" viewBox="0 0 800 286" role="img" aria-label="Darpan Parmar — Full-Stack, Mobile &amp; Applied AI Engineer">
  <defs>
    <pattern id="dotGrid" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1" fill="#27272a" opacity="0.6" />
    </pattern>
    <radialGradient id="topGlow" cx="50%" cy="0%" r="75%">
      <stop offset="0%" stop-color="#27272a" stop-opacity="0.55" />
      <stop offset="100%" stop-color="{BG}" stop-opacity="0" />
    </radialGradient>
  </defs>
  <rect x="0.5" y="0.5" width="799" height="285" rx="16" fill="{BG}" stroke="{BORDER}" />
  <rect x="1" y="1" width="798" height="284" rx="15" fill="url(#dotGrid)" />
  <rect x="1" y="1" width="798" height="284" rx="15" fill="url(#topGlow)" />

  <!-- Eyebrow -->
  <text x="36" y="52" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="14" font-weight="500" letter-spacing="0.4">DARSHAN UNIVERSITY · 3RD-YEAR B.TECH CSE</text>

  <!-- Availability pill -->
  <g transform="translate(526, 28)">
    <rect width="238" height="36" rx="18" fill="{CARD}" stroke="{BORDER}" />
    <circle cx="18" cy="18" r="4.5" fill="{TEXT_PRIMARY}" />
    <text x="32" y="23" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="13.5" font-weight="500">Open to internships &amp; build</text>
  </g>

  <!-- Name -->
  <text x="36" y="138" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="62" font-weight="700" letter-spacing="-1.8">{esc(stats['name'])}</text>

  <!-- Subtitle -->
  <text x="36" y="182" fill="{TEXT_SECONDARY}" font-family="{FONT_STACK}" font-size="21" font-weight="400">Full-Stack, Mobile &amp; Applied AI Engineer</text>
  <text x="36" y="209" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="16" font-weight="400">Building and shipping practical, offline-first software end-to-end.</text>

  <!-- Bottom metadata strip -->
  <line x1="36" y1="230" x2="764" y2="230" stroke="{GRID}" />
  <text x="36" y="260" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="14.5">@{esc(stats['login'])}  ·  {total} contributions  ·  {repos} repos  ·  {peak}d peak</text>
  <text x="764" y="260" text-anchor="end" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="14.5" font-weight="600">darpanparmar.me</text>
</svg>
"""


def render_dashboard(stats: dict) -> str:
    total_str = f"{stats['total_contributions']:,}"
    pub_str = f"{stats['public_commits']:,}"
    priv_str = f"{stats['private_contributions']:,}"
    repos_str = f"{stats['total_repos']}"
    stars_str = f"{stats['stars']}"

    radius = 52
    circumference = 2 * math.pi * radius
    ratio = min(max(stats["current_streak"] / max(stats["longest_streak"], 1), 0.12), 1.0)
    dash = circumference * ratio

    bar_x, bar_y, bar_w, bar_h = 28, 302, 744, 15
    total_pct = sum(p for _, p in stats["top_langs"]) or 100.0
    curr_x = float(bar_x)
    bar_rects = []
    legend_items = []
    for i, (lang, pct) in enumerate(stats["top_langs"]):
        shade = LANG_SHADES[i % len(LANG_SHADES)]
        seg_w = max((pct / total_pct) * bar_w, 4.0)
        bar_rects.append(
            f'<rect x="{curr_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{shade}" />'
        )
        curr_x += seg_w

        col = i % 3
        row = i // 3
        lx = 28 + col * 252
        ly = 356 + row * 38
        legend_items.append(
            f'<circle cx="{lx + 7}" cy="{ly - 5.5}" r="6" fill="{shade}" />'
            f'<text x="{lx + 22}" y="{ly}" fill="{TEXT_SECONDARY}" font-family="{FONT_STACK}" font-size="17" font-weight="500">{esc(lang)}</text>'
            f'<text x="{lx + 222}" y="{ly}" text-anchor="end" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="16.5" font-weight="700">{pct:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="422" viewBox="0 0 800 422" role="img" aria-label="GitHub Activity, Streak, and Language Metrics">
  <defs>
    <clipPath id="langBarClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7.5" />
    </clipPath>
  </defs>

  <!-- Card 1: Contributions -->
  <rect x="0.5" y="0.5" width="391" height="222" rx="16" fill="{CARD}" stroke="{BORDER}" />
  <text x="26" y="38" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" letter-spacing="0.8">CONTRIBUTIONS · 12M</text>
  <text x="26" y="98" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="54" font-weight="700" letter-spacing="-1.4">{total_str}</text>
  <line x1="26" y1="118" x2="365" y2="118" stroke="{GRID}" />

  <text x="26" y="146" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="14">Public</text>
  <text x="26" y="174" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="20" font-weight="700">{pub_str}</text>

  <text x="142" y="146" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="14">Private</text>
  <text x="142" y="174" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="20" font-weight="700">{priv_str}</text>

  <text x="268" y="146" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="14">Repos/Stars</text>
  <text x="268" y="174" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="20" font-weight="700">{repos_str}/{stars_str}</text>

  <text x="26" y="204" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="13">{stats['public_repos']} public · {stats['private_repos']} private repos</text>

  <!-- Card 2: Streak -->
  <rect x="408.5" y="0.5" width="391" height="222" rx="16" fill="{CARD}" stroke="{BORDER}" />
  <text x="434" y="38" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" letter-spacing="0.8">CONSISTENCY &amp; STREAK</text>

  <g transform="translate(502, 130)">
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="{GRID}" stroke-width="10" />
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="{TEXT_PRIMARY}" stroke-width="10" stroke-linecap="round"
            stroke-dasharray="{dash:.1f} {circumference:.1f}" transform="rotate(-90)" />
    <text x="0" y="7" text-anchor="middle" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="32" font-weight="700">{stats['current_streak']}d</text>
    <text x="0" y="26" text-anchor="middle" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="11.5" font-weight="600">NOW</text>
  </g>

  <text x="594" y="102" fill="{TEXT_MUTED}" font-family="{FONT_STACK}" font-size="14.5">Longest streak</text>
  <text x="594" y="142" fill="{TEXT_PRIMARY}" font-family="{FONT_STACK}" font-size="40" font-weight="700">{stats['longest_streak']} <tspan fill="{TEXT_SECONDARY}" font-size="19" font-weight="400">days</tspan></text>
  <text x="594" y="182" fill="{TEXT_SECONDARY}" font-family="{FONT_STACK}" font-size="15">Pull requests: <tspan fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-weight="700">{stats['prs']}</tspan></text>

  <!-- Card 3: Full-width Languages -->
  <rect x="0.5" y="240.5" width="799" height="181" rx="16" fill="{CARD}" stroke="{BORDER}" />
  <text x="28" y="278" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" letter-spacing="0.8">TOP LANGUAGES · BY CODE VOLUME</text>
  <text x="772" y="278" text-anchor="end" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="13.5">{repos_str} owned repos</text>

  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7.5" fill="{GRID}" />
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

    pad_l, pad_r, pad_t, pad_b = 58, 28, 74, 46
    w, h = 800, 256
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
            f'<text x="{pad_l - 12}" y="{gy + 5:.1f}" text-anchor="end" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="13.5">{val}</text>'
        )

    month_labels = []
    seen_months = set()
    for i, (date_str, _) in enumerate(weekly):
        ym = date_str[:7]
        if ym not in seen_months:
            seen_months.add(ym)
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            mx = pad_l + (i / n) * chart_w
            if i == 0 or (w - pad_r - mx) > 34:
                month_labels.append(
                    f'<text x="{mx:.1f}" y="{h - 14}" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="13">{dt.strftime("%b")}</text>'
                )

    px, py = pts[peak_idx]
    peak_label_x = min(max(px, pad_l + 78), w - pad_r - 78)
    peak_val = counts[peak_idx]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="52-week weekly contribution activity graph">
  <defs>
    <linearGradient id="areaFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{TEXT_PRIMARY}" stop-opacity="0.22" />
      <stop offset="100%" stop-color="{TEXT_PRIMARY}" stop-opacity="0.01" />
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{CARD}" stroke="{BORDER}" />

  <text x="28" y="38" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" letter-spacing="0.8">WEEKLY CONTRIBUTIONS · 52 WEEKS</text>
  <text x="{w - 28}" y="38" text-anchor="end" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="13">UPDATED {esc(stats['last_date'])}</text>

  {''.join(grid_lines)}
  <path d="{area_d}" fill="url(#areaFade)" />
  <path d="{line_d}" fill="none" stroke="{TEXT_PRIMARY}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" />

  <circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{TEXT_PRIMARY}" stroke="{CARD}" stroke-width="2.5" />
  <text x="{peak_label_x:.1f}" y="{max(py - 14, 60):.1f}" text-anchor="middle" fill="{TEXT_PRIMARY}" font-family="{MONO_STACK}" font-size="14" font-weight="700">Peak: {peak_val}/wk</text>

  {''.join(month_labels)}
</svg>
"""


def render_footer(stats: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="58" viewBox="0 0 800 58" role="img" aria-label="Footer">
  <rect x="0.5" y="0.5" width="799" height="57" rx="12" fill="{BG}" stroke="{BORDER}" />
  <text x="28" y="34" fill="{TEXT_SECONDARY}" font-family="{MONO_STACK}" font-size="14.5" font-weight="500">DARPAN PARMAR · @{esc(stats['login'])}</text>
  <text x="772" y="34" text-anchor="end" fill="{TEXT_MUTED}" font-family="{MONO_STACK}" font-size="13.5">Self-hosted SVGs · Zero downtime</text>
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
