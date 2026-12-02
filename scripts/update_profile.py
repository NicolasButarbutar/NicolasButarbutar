#!/usr/bin/env python3
# Generate self-hosted GitHub profile stat SVGs using the official GitHub REST API.

from collections import Counter
from datetime import date, datetime, timedelta
from html import escape
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from pathlib import Path
import json
import os
import sys

USERNAME = "NicolasButarbutar"
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
TOKEN = os.getenv("GITHUB_TOKEN", "")
API = "https://api.github.com"

def api_get(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ikkoo-github-profile-stats",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = Request(API + path, headers=headers)
    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API returned HTTP {exc.code}: {detail[:300]}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach GitHub API: {exc}") from exc

def svg_start(width, height, heading, subtitle):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#080c16"/></linearGradient>
 <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#283249" stroke-width="1" opacity=".22"/></pattern>
</defs>
<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="22" fill="url(#bg)" stroke="#27314a" stroke-width="2"/>
<rect x="2" y="2" width="{width-4}" height="{height-4}" rx="21" fill="url(#grid)"/>
<text x="38" y="42" font-family="monospace" font-size="12" letter-spacing="3" fill="#91a0bb">{escape(heading.upper())}</text>
<text x="38" y="72" font-family="monospace" font-size="13" fill="#7f8ba5">{escape(subtitle)}</text>
'''

def svg_end(width, height):
    return f'<text x="{width-28}" y="{height-18}" text-anchor="end" font-family="monospace" font-size="10" fill="#65718b">IKKOO / PUBLIC PROFILE</text></svg>'

def write_stats(profile, repos):
    stars = sum(int(repo.get("stargazers_count") or 0) for repo in repos)
    values = [
        (str(profile.get("public_repos", len(repos))), "PUBLIC REPOSITORIES"),
        (str(stars), "STARS"),
        (str(profile.get("followers", 0)), "FOLLOWERS"),
        (str(profile.get("following", 0)), "FOLLOWING"),
    ]
    svg = svg_start(1200, 270, "Live GitHub profile metrics", "Official GitHub public profile and repository metadata")
    for i, (value, label) in enumerate(values):
        x = 64 + i * 285
        svg += f'''
<text x="{x}" y="160" font-family="monospace" font-size="42" font-weight="700" fill="#e7ebf4">{escape(value)}</text>
<text x="{x}" y="194" font-family="monospace" font-size="12" fill="#91a0bb">{label}</text>
<line x1="{x}" y1="222" x2="{x+190}" y2="222" stroke="#34415d" stroke-dasharray="5 9"/>
<circle cx="{x}" cy="222" r="7" fill="#91b7e9"/>
'''
    svg += svg_end(1200, 270)
    (ASSETS / "github-stats.svg").write_text(svg, encoding="utf-8")

def write_languages(repos):
    counts = Counter(repo.get("language") for repo in repos if repo.get("language"))
    top = counts.most_common(6)
    svg = svg_start(1200, 400, "Top languages", "Primary language per public repository · repository count, not code-byte share")
    if not top:
        svg += '<text x="50" y="160" font-family="monospace" font-size="18" fill="#e7ebf4">No public language metadata found.</text>'
    else:
        total = sum(count for _, count in top)
        colors = ["#91b7e9", "#d77c82", "#8b9bd0", "#a9b7d5", "#c58cba", "#79b7aa"]
        y = 104
        for index, (language, count) in enumerate(top):
            color = colors[index % len(colors)]
            width = max(8, int(1080 * count / total))
            svg += f'''
<text x="48" y="{y+18}" font-family="sans-serif" font-size="17" font-weight="700" fill="#e7ebf4">{escape(language)}</text>
<text x="1150" y="{y+18}" text-anchor="end" font-family="monospace" font-size="13" fill="#91a0bb">{count} repos</text>
<rect x="48" y="{y+31}" width="1080" height="12" rx="6" fill="#202a3d"/>
<rect x="48" y="{y+31}" width="{width}" height="12" rx="6" fill="{color}"/>
'''
            y += 48
    svg += svg_end(1200, 400)
    (ASSETS / "top-languages.svg").write_text(svg, encoding="utf-8")

def write_activity(events):
    today = date.today()
    start = today - timedelta(days=83)
    counts = Counter()
    for event in events:
        stamp = event.get("created_at")
        if not stamp:
            continue
        try:
            event_day = datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()
            if start <= event_day <= today:
                counts[event_day] += 1
        except ValueError:
            continue

    max_count = max(counts.values(), default=0)
    colors = ["#202a3d", "#34496f", "#5474a9", "#91b7e9"]
    svg = svg_start(1200, 330, "Public activity · last 12 weeks", "Public GitHub events only · private contributions are not included")
    svg += '<text x="40" y="112" font-family="monospace" font-size="12" fill="#91a0bb">LESS</text>'
    for day_index in range(84):
        event_day = start + timedelta(days=day_index)
        week = day_index // 7
        weekday = day_index % 7
        value = counts.get(event_day, 0)
        level = 0 if value == 0 else 1 if value == 1 else 2 if value <= 3 else 3
        x = 104 + week * 78
        y = 96 + weekday * 25
        svg += f'<rect x="{x}" y="{y}" width="16" height="16" rx="4" fill="{colors[level]}" stroke="#34415d" stroke-width=".5"><title>{event_day.isoformat()}: {value} public events</title></rect>'
    svg += f'<text x="40" y="304" font-family="monospace" font-size="12" fill="#d77c82">{sum(counts.values())} public events · peak {max_count} events/day · last 12 weeks</text>'
    svg += svg_end(1200, 330)
    (ASSETS / "activity.svg").write_text(svg, encoding="utf-8")

def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    profile = api_get(f"/users/{USERNAME}")
    repos = []
    page = 1
    while True:
        batch = api_get(f"/users/{USERNAME}/repos?per_page=100&page={page}&type=owner&sort=updated")
        if not isinstance(batch, list):
            raise RuntimeError("Unexpected repositories response from GitHub.")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    events = api_get(f"/users/{USERNAME}/events/public?per_page=100")
    if not isinstance(events, list):
        events = []

    write_stats(profile, repos)
    write_languages(repos)
    write_activity(events)
    print(f"Updated {USERNAME}: {len(repos)} repositories, {len(events)} recent public events.")

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Profile stats update failed: {error}", file=sys.stderr)
        sys.exit(1)
