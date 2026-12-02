# Generate self-hosted GitHub profile SVGs using the official GitHub REST API.

from collections import Counter
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json
import os
import re
import sys

USERNAME = "NicolasButarbutar"
PROFILE_REPO = f"{USERNAME}/{USERNAME}"
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
TOKEN = os.getenv("GITHUB_TOKEN", "")
API = "https://api.github.com"

def api_get(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ikkoo-github-profile-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = Request(API + path, headers=headers)
    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API HTTP {exc.code}: {detail[:300]}") from exc
    except URLError as exc:
        raise RuntimeError(f"GitHub API connection failed: {exc}") from exc

def svg_start(width, height, heading, subtitle):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n'
        '<defs>\n'
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#080c16"/></linearGradient>\n'
        '<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#283249" stroke-width="1" opacity=".22"/></pattern>\n'
        '</defs>\n'
        f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="22" fill="url(#bg)" stroke="#27314a" stroke-width="2"/>\n'
        f'<rect x="2" y="2" width="{width-4}" height="{height-4}" rx="21" fill="url(#grid)"/>\n'
        f'<text x="38" y="42" font-family="monospace" font-size="12" letter-spacing="3" fill="#91a0bb">{escape(heading.upper())}</text>\n'
        f'<text x="38" y="72" font-family="monospace" font-size="13" fill="#7f8ba5">{escape(subtitle)}</text>\n'
    )

def svg_end(width, height):
    return f'<text x="{width-28}" y="{height-18}" text-anchor="end" font-family="monospace" font-size="10" fill="#65718b">IKKOO / PUBLIC PROFILE</text></svg>'

def get_metrics(profile, repos):
    return {
        "repos": int(profile.get("public_repos", len(repos))),
        "stars": sum(int(repo.get("stargazers_count") or 0) for repo in repos),
        "followers": int(profile.get("followers", 0)),
        "following": int(profile.get("following", 0)),
    }

def write_stats(metrics):
    values = [
        (str(metrics["repos"]), "PUBLIC REPOSITORIES"),
        (str(metrics["stars"]), "STARS"),
        (str(metrics["followers"]), "FOLLOWERS"),
        (str(metrics["following"]), "FOLLOWING"),
    ]
    svg = svg_start(1200, 270, "Live GitHub profile metrics", "Official GitHub public profile and repository metadata")
    for i, (value, label) in enumerate(values):
        x = 64 + i * 285
        svg += (
            f'<text x="{x}" y="160" font-family="monospace" font-size="42" font-weight="700" fill="#e7ebf4">{escape(value)}</text>\n'
            f'<text x="{x}" y="194" font-family="monospace" font-size="12" fill="#91a0bb">{label}</text>\n'
            f'<line x1="{x}" y1="222" x2="{x+190}" y2="222" stroke="#34415d" stroke-dasharray="5 9"/>\n'
            f'<circle cx="{x}" cy="222" r="7" fill="#91b7e9"/>\n'
        )
    svg += svg_end(1200, 270)
    (ASSETS / "github-stats.svg").write_text(svg, encoding="utf-8")

def write_momentum(metrics):
    items = [
        (metrics["repos"], "PUBLIC REPOSITORIES"),
        (metrics["stars"], "STARS"),
        (metrics["followers"], "FOLLOWERS"),
        (metrics["following"], "FOLLOWING"),
    ]
    svg = svg_start(1200, 285, "Profile signal", "Momentum, made visible")
    for i, (value, label) in enumerate(items):
        x = 80 + i * 280
        svg += (
            f'<text x="{x}" y="160" font-family="monospace" font-size="38" font-weight="700" fill="#e7ebf4">{value}</text>\n'
            f'<text x="{x}" y="190" font-family="monospace" font-size="11" fill="#91a0bb">{label}</text>\n'
            f'<line x1="{x}" y1="222" x2="{x+170}" y2="222" stroke="#34415d" stroke-dasharray="5 9"/>\n'
            f'<circle cx="{x}" cy="222" r="7" fill="#91b7e9"/>\n'
        )
    svg += svg_end(1200, 285)
    (ASSETS / "momentum.svg").write_text(svg, encoding="utf-8")

def write_identity(metrics):
    svg = svg_start(1200, 270, "Identity, with signal", "Information Systems student · Institut Teknologi Del")
    svg += (
        '<text x="44" y="124" font-family="sans-serif" font-size="28" font-weight="700" fill="#e7ebf4">Building useful things and sharing the work in public.</text>\n'
        '<text x="44" y="165" font-family="sans-serif" font-size="17" fill="#aeb8cb">System Analysis  /  Backend Development</text>\n'
        '<text x="44" y="210" font-family="monospace" font-size="13" fill="#d77c82">LEARN · BUILD · IMPROVE</text>\n'
        '<line x1="735" y1="92" x2="735" y2="224" stroke="#303a51"/>\n'
        '<text x="780" y="106" font-family="monospace" font-size="12" letter-spacing="2" fill="#8f9bb6">LIVE SIGNAL</text>\n'
    )
    values = [
        (f'{metrics["repos"]} public repositories', 145),
        (f'{metrics["stars"]} stars  ·  {metrics["followers"]} followers', 180),
        (f'{metrics["following"]} following', 215),
    ]
    for text, y in values:
        svg += f'<text x="780" y="{y}" font-family="monospace" font-size="15" fill="#e4e9f4">{escape(text)}</text>\n'
    svg += svg_end(1200, 270)
    (ASSETS / "identity.svg").write_text(svg, encoding="utf-8")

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
            svg += (
                f'<text x="48" y="{y+18}" font-family="sans-serif" font-size="17" font-weight="700" fill="#e7ebf4">{escape(language)}</text>\n'
                f'<text x="1150" y="{y+18}" text-anchor="end" font-family="monospace" font-size="13" fill="#91a0bb">{count} repos</text>\n'
                f'<rect x="48" y="{y+31}" width="1080" height="12" rx="6" fill="#202a3d"/>\n'
                f'<rect x="48" y="{y+31}" width="{width}" height="12" rx="6" fill="{color}"/>\n'
            )
            y += 48
    svg += svg_end(1200, 400)
    (ASSETS / "top-languages.svg").write_text(svg, encoding="utf-8")

def write_projects(repos):
    candidates = [
        repo for repo in repos
        if not repo.get("fork") and not repo.get("archived")
        and repo.get("full_name", "").lower() != PROFILE_REPO.lower()
    ]
    candidates.sort(key=lambda repo: repo.get("updated_at", ""), reverse=True)
    recent = candidates[:4]
    svg = svg_start(1200, 390, "Latest repositories", "Automatically selected from recently updated public projects")
    svg += '<path d="M150 220 C300 145 420 285 570 220 S850 155 1050 220" fill="none" stroke="#536a9b" stroke-width="2" stroke-dasharray="6 10" opacity=".8"/>\n'
    colors = ["#d77c82", "#91b7e9", "#8b9bd0", "#a9b7d5"]
    xs = [150, 450, 750, 1050]
    for i, x in enumerate(xs):
        if i >= len(recent):
            continue
        repo = recent[i]
        name = repo.get("name", "Repository")
        short_name = name if len(name) <= 25 else name[:22] + "..."
        language = repo.get("language") or "Mixed / N.A."
        stars = int(repo.get("stargazers_count") or 0)
        initials = "".join(part[0] for part in name.replace("_", "-").split("-") if part)[:3].upper() or "R"
        color = colors[i]
        svg += (
            f'<circle cx="{x}" cy="220" r="40" fill="#111a2c" stroke="{color}" stroke-width="2"/>\n'
            f'<circle cx="{x}" cy="220" r="29" fill="{color}" opacity=".17"/>\n'
            f'<text x="{x}" y="226" text-anchor="middle" font-family="monospace" font-size="15" font-weight="700" fill="{color}">{escape(initials)}</text>\n'
            f'<text x="{x}" y="292" text-anchor="middle" font-family="sans-serif" font-size="14" font-weight="700" fill="#e5eaf4">{escape(short_name)}</text>\n'
            f'<text x="{x}" y="316" text-anchor="middle" font-family="monospace" font-size="11" fill="#8f9bb6">{escape(language)} · ★ {stars}</text>\n'
        )
    if not recent:
        svg += '<text x="600" y="220" text-anchor="middle" font-family="monospace" font-size="18" fill="#e5eaf4">No public repositories found.</text>'
    svg += svg_end(1200, 390)
    (ASSETS / "projects.svg").write_text(svg, encoding="utf-8")

def fetch_recent_events():
    events = []
    for page in range(1, 4):
        batch = api_get(f"/users/{USERNAME}/events/public?per_page=100&page={page}")
        if not isinstance(batch, list) or not batch:
            break
        events.extend(batch)
        if len(batch) < 100:
            break
    return events

def source_commit_day():
    repo = os.getenv("SOURCE_REPOSITORY", "").strip()
    sha = os.getenv("SOURCE_SHA", "").strip()
    actor = os.getenv("SOURCE_ACTOR", "").strip()
    if not repo or not sha or actor.lower() != USERNAME.lower():
        return None
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        return None
    if repo.split("/", 1)[0].lower() != USERNAME.lower():
        return None
    if not re.fullmatch(r"[0-9a-fA-F]{40,64}", sha):
        return None
    try:
        commit = api_get(f"/repos/{repo}/commits/{sha}")
        stamp = (commit.get("commit", {}).get("committer") or {}).get("date")
        if not stamp:
            stamp = (commit.get("commit", {}).get("author") or {}).get("date")
        if stamp:
            return datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()
    except Exception as error:
        print(f"Could not read dispatched commit metadata; continuing with public events: {error}")
    return None

def write_activity(events, fallback_commit_day=None):
    today = date.today()
    start = today - timedelta(days=83)
    counts = Counter()
    for event in events:
        stamp = event.get("created_at")
        if not stamp:
            continue
        try:
            event_day = datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()
        except ValueError:
            continue
        if not start <= event_day <= today:
            continue
        event_type = event.get("type")
        payload = event.get("payload") or {}
        if event_type == "PushEvent":
            units = max(int(payload.get("size") or 0), len(payload.get("commits") or []), 1)
        else:
            units = 1
        counts[event_day] += units

    if fallback_commit_day and start <= fallback_commit_day <= today:
        counts[fallback_commit_day] = max(counts[fallback_commit_day], 1)

    colors = ["#202a3d", "#34496f", "#5474a9", "#91b7e9"]
    svg = svg_start(1200, 330, "Public activity · last 12 weeks", "Public GitHub events · recent pushes are refreshed after the event runs")
    svg += '<text x="40" y="112" font-family="monospace" font-size="12" fill="#91a0bb">LESS</text>\n'
    for day_index in range(84):
        event_day = start + timedelta(days=day_index)
        week = day_index // 7
        weekday = day_index % 7
        value = counts.get(event_day, 0)
        level = 0 if value == 0 else 1 if value == 1 else 2 if value <= 3 else 3
        x = 104 + week * 78
        y = 96 + weekday * 25
        svg += f'<rect x="{x}" y="{y}" width="16" height="16" rx="4" fill="{colors[level]}" stroke="#34415d" stroke-width=".5"><title>{event_day.isoformat()}: {value} public activity units</title></rect>\n'
    svg += f'<text x="40" y="304" font-family="monospace" font-size="12" fill="#d77c82">{sum(counts.values())} public activity units · last 12 weeks</text>\n'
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

    events = fetch_recent_events()
    commit_day = source_commit_day()
    metrics = get_metrics(profile, repos)

    write_stats(metrics)
    write_momentum(metrics)
    write_identity(metrics)
    write_languages(repos)
    write_projects(repos)
    write_activity(events, commit_day)

    source_repo = os.getenv("SOURCE_REPOSITORY", "")
    source_sha = os.getenv("SOURCE_SHA", "")
    print(f"Updated {USERNAME}: {metrics['repos']} public repositories and {metrics['stars']} stars.")
    if source_repo and source_sha:
        print(f"Triggered by push in {source_repo} at {source_sha[:12]}.")

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Profile visual update failed: {error}", file=sys.stderr)
        sys.exit(1)
