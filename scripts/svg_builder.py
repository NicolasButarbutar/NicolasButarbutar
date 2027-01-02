"""Modular SVG generator for NicolasButarbutar's GitHub Profile Portfolio.

Generates adaptive dark and light mode SVGs compatible with GitHub's Markdown
image renderer (no external scripts, no external stylesheets, valid XML).
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from html import escape
from typing import Any

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#0D1117",
        "card": "#161B22",
        "card_alt": "#1C2128",
        "border": "#30363D",
        "text": "#F0F6FC",
        "muted": "#8B949E",
        "subtle": "#484F58",
        "grid": "#21262D",
        "blue": "#58A6FF",
        "purple": "#8B5CF6",
        "cyan": "#22D3EE",
        "green": "#3FB950",
        "pill_bg": "#1F2937",
        "heat_0": "#161B22",
        "heat_1": "#0E4429",
        "heat_2": "#006D32",
        "heat_3": "#26A641",
        "heat_4": "#39D353",
    },
    "light": {
        "bg": "#FFFFFF",
        "card": "#F6F8FA",
        "card_alt": "#FFFFFF",
        "border": "#D0D7DE",
        "text": "#1F2328",
        "muted": "#656D76",
        "subtle": "#8C959F",
        "grid": "#EAEEF2",
        "blue": "#0969DA",
        "purple": "#8250DF",
        "cyan": "#0891B2",
        "green": "#1A7F37",
        "pill_bg": "#EAEFF4",
        "heat_0": "#EBEDF0",
        "heat_1": "#9BE9A8",
        "heat_2": "#40C463",
        "heat_3": "#30A14E",
        "heat_4": "#216E39",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def _clip(text: str, max_len: int) -> str:
    text = text.strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 3].rstrip() + "..."


def _pill(x: float, y: float, label: str, t: dict[str, str], accent: str | None = None) -> tuple[str, float]:
    w = max(48.0, len(label) * 7.2 + 20.0)
    stroke = accent or t["border"]
    fill_text = accent or t["text"]
    svg = (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="24" rx="6" '
        f'fill="{t["pill_bg"]}" stroke="{stroke}" stroke-width="1" stroke-opacity="0.55"/>'
        f'<text x="{x + w / 2:.1f}" y="{y + 16:.1f}" text-anchor="middle" '
        f'font-family="{FONT_MONO}" font-size="11" fill="{fill_text}">{escape(label)}</text>'
    )
    return svg, w


def render_hero(profile: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 340
    name = profile.get("display_name", "Nicolas J Grace Butarbutar")
    handle = profile.get("handle", "ikkoo")
    username = profile.get("username", "NicolasButarbutar")
    title = profile.get("title", "Information Systems Student · System Analysis & Backend Engineering")
    tagline = profile.get("tagline", "Designing structured systems, reliable backends, and practical AI workflows.")
    edu = profile.get("education", {})
    edu_line = f'{edu.get("program", "Information Systems")} · {edu.get("institution", "Institut Teknologi Del")} · {edu.get("location", "Indonesia")}'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(name)} Portfolio Hero">
  <defs>
    <linearGradient id="heroBg-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["bg"]}"/>
      <stop offset="100%" stop-color="{t["card"]}"/>
    </linearGradient>
    <linearGradient id="accentGrad-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["blue"]}"/>
      <stop offset="50%" stop-color="{t["purple"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}"/>
    </linearGradient>
    <pattern id="dotGrid-{theme_name}" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{t["grid"]}"/>
    </pattern>
    <radialGradient id="glowA-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["blue"]}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t["blue"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowB-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["purple"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/>
    </radialGradient>
    <style>
      @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.45; transform: scale(0.85); }} }}
      @keyframes floatSlow {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }} }}
      @keyframes dashFlow {{ to {{ stroke-dashoffset: -48; }} }}
      .pulse {{ transform-origin: center; animation: pulseDot 2.8s ease-in-out infinite; }}
      .float {{ animation: floatSlow 6s ease-in-out infinite; }}
      .flow {{ stroke-dasharray: 6 6; animation: dashFlow 3.5s linear infinite; }}
    </style>
  </defs>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20" fill="url(#heroBg-{theme_name})" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="19" fill="url(#dotGrid-{theme_name})"/>
  <circle cx="960" cy="110" r="210" fill="url(#glowA-{theme_name})"/>
  <circle cx="1070" cy="240" r="180" fill="url(#glowB-{theme_name})"/>
  <rect x="1" y="1" width="{w - 2}" height="3.5" rx="2" fill="url(#accentGrad-{theme_name})"/>

  <!-- Status Badge -->
  <rect x="52" y="42" width="330" height="28" rx="14" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="70" cy="56" r="4.5" fill="{t["green"]}" class="pulse"/>
  <text x="84" y="60" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.2" fill="{t["muted"]}">SYSTEMS · BACKEND · APPLIED AI</text>

  <!-- Identity -->
  <text x="52" y="122" font-family="{FONT_SANS}" font-size="38" font-weight="800" fill="{t["text"]}" letter-spacing="-0.6">{escape(name)}</text>
  <text x="52" y="156" font-family="{FONT_SANS}" font-size="17" font-weight="500" fill="{t["blue"]}">{escape(title)}</text>
  <text x="52" y="186" font-family="{FONT_MONO}" font-size="12.5" fill="{t["muted"]}">{escape(edu_line)}</text>

  <!-- Terminal / Tagline Card -->
  <rect x="52" y="212" width="740" height="52" rx="10" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="70" y="243" font-family="{FONT_MONO}" font-size="13.5" fill="{t["cyan"]}">&gt;_</text>
  <text x="98" y="243" font-family="{FONT_SANS}" font-size="14.5" fill="{t["text"]}">{escape(tagline)}</text>

  <!-- Handle Footer -->
  <text x="52" y="302" font-family="{FONT_MONO}" font-size="12" fill="{t["muted"]}">@{escape(username)}  ·  alias: {escape(handle)}  ·  github.com/{escape(username)}</text>

  <!-- Right Geometric Architecture Motif -->
  <g class="float">
    <rect x="875" y="68" width="265" height="204" rx="16" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1.2" fill-opacity="0.88"/>
    <line x1="925" y1="125" x2="1008" y2="170" stroke="{t["blue"]}" stroke-width="1.6" class="flow"/>
    <line x1="1090" y1="125" x2="1008" y2="170" stroke="{t["purple"]}" stroke-width="1.6" class="flow"/>
    <line x1="1008" y1="170" x2="1008" y2="225" stroke="{t["cyan"]}" stroke-width="1.6" class="flow"/>

    <rect x="897" y="96" width="66" height="34" rx="8" fill="{t["card"]}" stroke="{t["blue"]}" stroke-width="1.2"/>
    <text x="930" y="117" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{t["blue"]}">API</text>

    <rect x="1055" y="96" width="66" height="34" rx="8" fill="{t["card"]}" stroke="{t["purple"]}" stroke-width="1.2"/>
    <text x="1088" y="117" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{t["purple"]}">AI/RAG</text>

    <rect x="963" y="152" width="90" height="36" rx="9" fill="{t["card"]}" stroke="url(#accentGrad-{theme_name})" stroke-width="1.5"/>
    <text x="1008" y="174" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["text"]}">CORE</text>

    <rect x="955" y="220" width="106" height="32" rx="8" fill="{t["card"]}" stroke="{t["cyan"]}" stroke-width="1.2"/>
    <text x="1008" y="240" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{t["cyan"]}">DATA</text>
  </g>
</svg>'''


def render_divider(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 20
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="divGrad-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["border"]}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t["blue"]}" stop-opacity="0.65"/>
      <stop offset="50%" stop-color="{t["purple"]}" stop-opacity="0.85"/>
      <stop offset="70%" stop-color="{t["cyan"]}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t["border"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="20" y1="10" x2="{w - 20}" y2="10" stroke="url(#divGrad-{theme_name})" stroke-width="1.5"/>
  <circle cx="{w // 2}" cy="10" r="3" fill="{t["cyan"]}"/>
</svg>'''


def render_project_card(project: dict[str, Any], live_meta: dict[str, Any] | None, theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 250
    accent = project.get("accent") or t["blue"]
    if theme_name == "light":
        accent_map = {"#58A6FF": t["blue"], "#8B5CF6": t["purple"], "#22D3EE": t["cyan"]}
        accent = accent_map.get(accent, t["blue"])

    name = project.get("name", "Project")
    category = project.get("category", "Software Engineering")
    summary = project.get("summary", "")
    role = project.get("role", "Developer")
    status = project.get("status", "Active")
    visibility = project.get("visibility", "Public")
    features = project.get("features", [])[:3]
    stack = project.get("stack", [])[:5]

    stars = live_meta.get("stargazers_count", 0) if live_meta else None
    forks = live_meta.get("forks_count", 0) if live_meta else None
    lang = (live_meta.get("language") if live_meta else None) or (stack[0] if stack else "N/A")
    pushed_raw = live_meta.get("pushed_at", "") if live_meta else ""
    pushed = pushed_raw[:10] if pushed_raw else "Local / Private"

    pills_svg = ""
    px = 40.0
    for tech in stack:
        p_svg, pw = _pill(px, 200.0, tech, t)
        pills_svg += p_svg
        px += pw + 8.0

    feat_svg = ""
    for idx, feat in enumerate(features):
        fy = 122 + idx * 23
        feat_svg += (
            f'<circle cx="46" cy="{fy - 4}" r="2.5" fill="{accent}"/>'
            f'<text x="58" y="{fy}" font-family="{FONT_SANS}" font-size="13" fill="{t["muted"]}">{escape(_clip(feat, 86))}</text>'
        )

    meta_lines = [
        ("ROLE", role),
        ("STATUS", status),
        ("PRIMARY", lang),
        ("UPDATED", pushed),
    ]
    if stars is not None:
        meta_lines.append(("GITHUB", f"★ {stars}  ·  Forks {forks}"))
    else:
        meta_lines.append(("ACCESS", visibility))

    meta_svg = ""
    for idx, (k, v) in enumerate(meta_lines):
        my = 64 + idx * 32
        meta_svg += (
            f'<text x="875" y="{my}" font-family="{FONT_MONO}" font-size="10.5" letter-spacing="1" fill="{t["subtle"]}">{escape(k)}</text>'
            f'<text x="875" y="{my + 15}" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{t["text"]}">{escape(_clip(str(v), 34))}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(name)} Project Card">
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="1" y="22" width="4.5" height="{h - 44}" rx="2.2" fill="{accent}"/>

  <!-- Header -->
  <text x="40" y="42" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.4" fill="{accent}">{escape(category.upper())}</text>
  <text x="40" y="74" font-family="{FONT_SANS}" font-size="24" font-weight="700" fill="{t["text"]}">{escape(name)}</text>
  <text x="40" y="98" font-family="{FONT_SANS}" font-size="14" fill="{t["text"]}">{escape(_clip(summary, 84))}</text>

  <!-- Features -->
  {feat_svg}

  <!-- Stack Pills -->
  {pills_svg}

  <!-- Right Metadata Panel -->
  <rect x="845" y="20" width="330" height="{h - 40}" rx="12" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>
  {meta_svg}
</svg>'''


def render_skills(profile: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 380
    skills = profile.get("skills", [])[:6]
    accents = [t["blue"], t["purple"], t["cyan"], t["blue"], t["purple"], t["cyan"]]

    cards_svg = ""
    for idx, group in enumerate(skills):
        col = idx % 3
        row = idx // 3
        cx = 24 + col * 390
        cy = 68 + row * 148
        cw, ch = 372, 132
        accent = accents[idx % len(accents)]
        cat = group.get("category", "Skills")
        items = group.get("items", [])[:6]

        cards_svg += (
            f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<circle cx="{cx + 20}" cy="{cy + 24}" r="4" fill="{accent}"/>'
            f'<text x="{cx + 32}" y="{cy + 28}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="0.8" fill="{t["text"]}">{escape(cat.upper())}</text>'
        )

        px = float(cx + 16)
        py = float(cy + 46)
        for item in items:
            pw = max(46.0, len(item) * 6.9 + 18.0)
            if px + pw > cx + cw - 14:
                px = float(cx + 16)
                py += 32.0
            if py > cy + ch - 28:
                break
            cards_svg += (
                f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="24" rx="6" fill="{t["pill_bg"]}" stroke="{t["border"]}" stroke-width="1"/>'
                f'<text x="{px + pw / 2:.1f}" y="{py + 16:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{t["text"]}">{escape(item)}</text>'
            )
            px += pw + 6.0

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Technical Skills Bento Grid">
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="28" y="34" font-family="{FONT_MONO}" font-size="12" letter-spacing="2" fill="{t["blue"]}">TECHNICAL STACK &amp; CAPABILITIES</text>
  <text x="28" y="54" font-family="{FONT_SANS}" font-size="13" fill="{t["muted"]}">Verified languages, frameworks, databases, and tooling used across repositories</text>
  {cards_svg}
</svg>'''


def render_dashboard(
    metrics: dict[str, Any],
    languages: list[tuple[str, int]],
    recent_repos: list[dict[str, Any]],
    synced_at: str,
    theme_name: str,
) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 410

    kpis = [
        ("PUBLIC REPOS", str(metrics.get("repos", 0)), "Owned &amp; classroom public", t["blue"]),
        ("TOTAL STARS", str(metrics.get("stars", 0)), "Across public repositories", t["purple"]),
        (metrics.get("commit_label", "RECENT EVENTS"), str(metrics.get("commits_or_events", 0)), metrics.get("commit_scope", "Public activity (90d)"), t["cyan"]),
        ("FOLLOWERS", str(metrics.get("followers", 0)), f'Following {metrics.get("following", 0)} developers', t["green"]),
    ]

    kpi_svg = ""
    for i, (label, val, sub, accent) in enumerate(kpis):
        kx = 24 + i * 292
        kpi_svg += (
            f'<rect x="{kx}" y="68" width="276" height="96" rx="12" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="{kx}" y="68" width="276" height="3" rx="1.5" fill="{accent}"/>'
            f'<text x="{kx + 18}" y="94" font-family="{FONT_MONO}" font-size="10.5" letter-spacing="1.2" fill="{t["muted"]}">{label}</text>'
            f'<text x="{kx + 18}" y="132" font-family="{FONT_MONO}" font-size="32" font-weight="700" fill="{t["text"]}">{escape(val)}</text>'
            f'<text x="{kx + 18}" y="152" font-family="{FONT_SANS}" font-size="11.5" fill="{t["subtle"]}">{sub}</text>'
        )

    # Left panel: Languages
    lang_svg = (
        f'<rect x="24" y="182" width="564" height="186" rx="12" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>'
        f'<text x="44" y="208" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.4" fill="{t["muted"]}">PRIMARY LANGUAGES (PUBLIC REPOS)</text>'
    )
    lang_colors = [t["blue"], t["purple"], t["cyan"], t["green"], "#F59E0B", "#EC4899"]
    total_lang = sum(c for _, c in languages) or 1
    for i, (lang, count) in enumerate(languages[:5]):
        ly = 228 + i * 26
        bar_w = max(10, int(350 * count / total_lang))
        col = lang_colors[i % len(lang_colors)]
        pct = round(100 * count / total_lang)
        lang_svg += (
            f'<text x="44" y="{ly + 12}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{t["text"]}">{escape(lang)}</text>'
            f'<rect x="165" y="{ly + 3}" width="350" height="10" rx="5" fill="{t["grid"]}"/>'
            f'<rect x="165" y="{ly + 3}" width="{bar_w}" height="10" rx="5" fill="{col}"/>'
            f'<text x="568" y="{ly + 12}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{count} ({pct}%)</text>'
        )

    # Right panel: Recently updated public repos
    repo_svg = (
        f'<rect x="608" y="182" width="568" height="186" rx="12" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>'
        f'<text x="628" y="208" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.4" fill="{t["muted"]}">RECENTLY UPDATED PUBLIC REPOSITORIES</text>'
    )
    for i, repo in enumerate(recent_repos[:4]):
        ry = 232 + i * 32
        rname = _clip(repo.get("name", ""), 34)
        rlang = repo.get("language") or "Mixed"
        rpushed = (repo.get("pushed_at") or repo.get("updated_at") or "")[:10]
        repo_svg += (
            f'<circle cx="634" cy="{ry - 4}" r="3.5" fill="{t["blue"]}"/>'
            f'<text x="646" y="{ry}" font-family="{FONT_MONO}" font-size="12" font-weight="600" fill="{t["text"]}">{escape(rname)}</text>'
            f'<text x="1055" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t["cyan"]}">{escape(rlang)}</text>'
            f'<text x="1156" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{escape(rpushed)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Analytics Dashboard">
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="28" y="34" font-family="{FONT_MONO}" font-size="12" letter-spacing="2" fill="{t["blue"]}">GITHUB ANALYTICS DASHBOARD</text>
  <text x="28" y="53" font-family="{FONT_SANS}" font-size="12.5" fill="{t["muted"]}">Live metrics from GitHub public profile &amp; repository APIs</text>
  <text x="1172" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">SYNC: {escape(synced_at)}</text>
  {kpi_svg}
  {lang_svg}
  {repo_svg}
  <text x="28" y="392" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">Scope: Public repositories &amp; public GitHub events unless authenticated GraphQL contributions are available.</text>
</svg>'''


def render_activity(
    day_counts: dict[date, int],
    recent_feed: list[str],
    today: date,
    theme_name: str,
) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 300
    start = today - timedelta(days=83)
    heat_colors = [t["heat_0"], t["heat_1"], t["heat_2"], t["heat_3"], t["heat_4"]]

    cells_svg = ""
    total_units = 0
    for day_idx in range(84):
        d = start + timedelta(days=day_idx)
        val = day_counts.get(d, 0)
        total_units += val
        lvl = 0 if val == 0 else 1 if val == 1 else 2 if val <= 3 else 3 if val <= 6 else 4
        week = day_idx // 7
        weekday = day_idx % 7
        cx = 44 + week * 42
        cy = 88 + weekday * 24
        cells_svg += (
            f'<rect x="{cx}" y="{cy}" width="18" height="18" rx="4" fill="{heat_colors[lvl]}" '
            f'stroke="{t["border"]}" stroke-width="0.6">'
            f'<title>{d.isoformat()}: {val} public activity units</title></rect>'
        )

    feed_svg = ""
    for i, item in enumerate(recent_feed[:5]):
        fy = 104 + i * 34
        feed_svg += (
            f'<circle cx="604" cy="{fy - 4}" r="3" fill="{t["cyan"]}"/>'
            f'<text x="618" y="{fy}" font-family="{FONT_MONO}" font-size="12" fill="{t["text"]}">{escape(_clip(item, 72))}</text>'
        )
    if not recent_feed:
        feed_svg = f'<text x="604" y="120" font-family="{FONT_MONO}" font-size="12" fill="{t["muted"]}">No recent public events in the last 90 days.</text>'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Contribution and Recent Activity">
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>

  <rect x="24" y="24" width="540" height="252" rx="12" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="52" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.4" fill="{t["blue"]}">PUBLIC ACTIVITY · LAST 12 WEEKS</text>
  <text x="44" y="70" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">{total_units} public activity units recorded</text>
  {cells_svg}

  <rect x="582" y="24" width="594" height="252" rx="12" fill="{t["card_alt"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="602" y="52" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.4" fill="{t["purple"]}">RECENT DEVELOPMENT FEED</text>
  <text x="602" y="70" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">Filtered pushes, pull requests, and repository milestones</text>
  {feed_svg}
</svg>'''


def render_footer(synced_at: str, theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 100
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Portfolio Footer">
  <defs>
    <linearGradient id="footGrad-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["blue"]}"/>
      <stop offset="50%" stop-color="{t["purple"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="1" y="1" width="{w - 2}" height="3" rx="1.5" fill="url(#footGrad-{theme_name})"/>
  <text x="600" y="42" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" font-weight="600" fill="{t["text"]}">Nicolas J Grace Butarbutar · Institut Teknologi Del</text>
  <text x="600" y="68" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">Portfolio data last synchronized: {escape(synced_at)}</text>
</svg>'''
