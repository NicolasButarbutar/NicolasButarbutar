"""Automated GitHub profile portfolio generator for NicolasButarbutar.

Fetches public profile, repository metadata, and recent activity from the
GitHub REST (and optional GraphQL) API, caches a snapshot, renders adaptive
dark/light SVG assets, and updates bounded marker sections in README.md.
"""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import sys
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from svg_builder import (  # noqa: E402
    render_activity,
    render_dashboard,
    render_divider,
    render_footer,
    render_hero,
    render_project_card,
    render_skills,
)

ROOT = SCRIPT_DIR.parent
CONFIG_DIR = ROOT / "config"
ASSETS_DIR = ROOT / "assets"
CACHE_FILE = ROOT / "data" / "github-cache.json"
README_FILE = ROOT / "README.md"

USERNAME = "NicolasButarbutar"
PROFILE_REPO = f"{USERNAME}/{USERNAME}"
API_BASE = "https://api.github.com"
GRAPHQL_URL = "https://api.github.com/graphql"
TOKEN = os.getenv("GITHUB_TOKEN", "").strip()


def _headers(extra: dict[str, str] | None = None) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "NicolasButarbutar-Profile-Automation",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    if extra:
        headers.update(extra)
    return headers


def api_get(path: str, retries: int = 3) -> Any:
    url = path if path.startswith("http") else f"{API_BASE}{path}"
    last_err: Exception | None = None
    for attempt in range(retries):
        req = Request(url, headers=_headers())
        try:
            with urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            if exc.code in (403, 429) and "rate limit" in detail.lower():
                last_err = RuntimeError(f"GitHub API rate limit ({exc.code}): {detail[:200]}")
                break
            if exc.code >= 500 and attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                last_err = exc
                continue
            raise RuntimeError(f"GitHub API HTTP {exc.code} for {path}: {detail[:240]}") from exc
        except URLError as exc:
            last_err = exc
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise RuntimeError(f"GitHub API connection error for {path}: {exc}") from exc
    raise RuntimeError(f"GitHub API failed for {path}: {last_err}")


def fetch_graphql_contributions(username: str) -> int | None:
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = Request(GRAPHQL_URL, data=payload, headers=_headers({"Content-Type": "application/json"}))
    try:
        with urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        coll = (((data or {}).get("data") or {}).get("user") or {}).get("contributionsCollection") or {}
        commits = coll.get("totalCommitContributions")
        if isinstance(commits, int):
            return commits
    except Exception:
        return None
    return None


def fetch_all_repos(username: str) -> list[dict[str, Any]]:
    repos: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = api_get(f"/users/{username}/repos?per_page=100&page={page}&type=owner&sort=updated")
        if not isinstance(batch, list):
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def fetch_recent_events(username: str) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for page in range(1, 4):
        batch = api_get(f"/users/{username}/events/public?per_page=100&page={page}")
        if not isinstance(batch, list) or not batch:
            break
        events.extend(batch)
        if len(batch) < 100:
            break
    return events


def source_commit_day() -> date | None:
    repo = os.getenv("SOURCE_REPOSITORY", "").strip()
    sha = os.getenv("SOURCE_SHA", "").strip()
    actor = os.getenv("SOURCE_ACTOR", "").strip()
    if not repo or not sha or actor.lower() != USERNAME.lower():
        return None
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        return None
    if not re.fullmatch(r"[0-9a-fA-F]{40,64}", sha):
        return None
    try:
        commit = api_get(f"/repos/{repo}/commits/{sha}")
        stamp = (commit.get("commit", {}).get("committer") or {}).get("date") or (
            commit.get("commit", {}).get("author") or {}
        ).get("date")
        if stamp:
            return datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()
    except Exception as exc:
        print(f"Warning: could not resolve dispatched commit {repo}@{sha[:8]}: {exc}")
    return None


def summarize_events(events: list[dict[str, Any]], today: date, fallback_day: date | None) -> tuple[dict[date, int], list[str]]:
    start = today - timedelta(days=83)
    counts: Counter[date] = Counter()
    feed: list[str] = []
    seen_feed: set[str] = set()

    for ev in events:
        stamp = ev.get("created_at") or ""
        try:
            ev_date = datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()
        except ValueError:
            continue

        ev_type = ev.get("type", "")
        repo_name = ((ev.get("repo") or {}).get("name") or "").strip()
        payload = ev.get("payload") or {}

        if start <= ev_date <= today:
            if ev_type == "PushEvent":
                units = max(int(payload.get("size") or 0), len(payload.get("commits") or []), 1)
            else:
                units = 1
            counts[ev_date] += units

        if len(feed) < 5 and repo_name:
            label = None
            if ev_type == "PushEvent":
                label = f"{ev_date.isoformat()} · Pushed to {repo_name}"
            elif ev_type == "PullRequestEvent":
                action = payload.get("action", "updated")
                label = f"{ev_date.isoformat()} · PR {action} in {repo_name}"
            elif ev_type == "CreateEvent":
                ref_type = payload.get("ref_type", "repository")
                label = f"{ev_date.isoformat()} · Created {ref_type} in {repo_name}"
            elif ev_type == "ReleaseEvent":
                label = f"{ev_date.isoformat()} · Published release in {repo_name}"

            if label and label not in seen_feed:
                seen_feed.add(label)
                feed.append(label)

    if fallback_day and start <= fallback_day <= today:
        counts[fallback_day] = max(counts[fallback_day], 1)

    return dict(counts), feed


def replace_marker_block(text: str, marker: str, new_body: str) -> str:
    start_tag = f"<!-- SYNC:{marker}_START -->"
    end_tag = f"<!-- SYNC:{marker}_END -->"
    pattern = re.compile(re.escape(start_tag) + r".*?" + re.escape(end_tag), re.DOTALL)
    replacement = f"{start_tag}\n{new_body}\n{end_tag}"
    if pattern.search(text):
        return pattern.sub(replacement, text, count=1)
    return text


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_svg(rel_path: str, content: str) -> None:
    out = ASSETS_DIR / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main() -> None:
    profile_cfg = load_json(CONFIG_DIR / "profile.json")
    projects_cfg = load_json(CONFIG_DIR / "projects.json")
    now_utc = datetime.now(timezone.utc)
    synced_str = now_utc.strftime("%Y-%m-%d %H:%M UTC")
    today = now_utc.date()

    live_data: dict[str, Any] = {}
    used_cache = False

    try:
        user_profile = api_get(f"/users/{USERNAME}")
        owned_repos = fetch_all_repos(USERNAME)
        events = fetch_recent_events(USERNAME)
        graphql_commits = fetch_graphql_contributions(USERNAME)

        repo_map: dict[str, dict[str, Any]] = {
            r["full_name"].lower(): r for r in owned_repos if r.get("full_name")
        }
        # Fetch metadata for collaborative public repos listed in projects.json
        for proj in projects_cfg.get("featured", []) + projects_cfg.get("notable", []):
            repo_slug = (proj.get("repo") or "").strip()
            if repo_slug and repo_slug.lower() not in repo_map:
                try:
                    repo_map[repo_slug.lower()] = api_get(f"/repos/{repo_slug}")
                except Exception:
                    pass

        live_data = {
            "synced_at": synced_str,
            "user_profile": user_profile,
            "owned_repos": owned_repos,
            "repo_map": repo_map,
            "events": events,
            "graphql_commits": graphql_commits,
        }
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        CACHE_FILE.write_text(json.dumps(live_data, indent=2), encoding="utf-8")
    except Exception as exc:
        print(f"Warning: GitHub API fetch failed ({exc}). Checking local cache...")
        if CACHE_FILE.exists():
            live_data = load_json(CACHE_FILE)
            synced_str = live_data.get("synced_at", synced_str)
            used_cache = True
        else:
            print("No local cache available; generating SVGs with static fallback metadata.")
            live_data = {
                "synced_at": synced_str,
                "user_profile": {"public_repos": 22, "followers": 2, "following": 2},
                "owned_repos": [],
                "repo_map": {},
                "events": [],
                "graphql_commits": None,
            }

    user_profile = live_data.get("user_profile") or {}
    owned_repos = live_data.get("owned_repos") or []
    if isinstance(owned_repos, dict):
        owned_repos = [owned_repos]
    repo_map = live_data.get("repo_map") or {}
    events = live_data.get("events") or []
    if isinstance(events, dict):
        events = [events]
    graphql_commits = live_data.get("graphql_commits")

    day_counts, recent_feed = summarize_events(events, today, None if used_cache else source_commit_day())

    lang_counts = Counter(r.get("language") for r in owned_repos if r.get("language"))
    top_languages = lang_counts.most_common(6)

    recent_repos = [
        r
        for r in owned_repos
        if not r.get("fork") and not r.get("archived") and (r.get("full_name") or "").lower() != PROFILE_REPO.lower()
    ]
    recent_repos.sort(key=lambda r: r.get("pushed_at") or r.get("updated_at") or "", reverse=True)

    metrics = {
        "repos": int(user_profile.get("public_repos", len(owned_repos))),
        "stars": sum(int(r.get("stargazers_count") or 0) for r in owned_repos),
        "followers": int(user_profile.get("followers", 0)),
        "following": int(user_profile.get("following", 0)),
        "commit_label": "YEARLY COMMITS" if graphql_commits is not None else "PUBLIC EVENTS (90D)",
        "commits_or_events": graphql_commits if graphql_commits is not None else sum(day_counts.values()),
        "commit_scope": "Authenticated GraphQL (12m)" if graphql_commits is not None else "Public Events API (90d)",
    }

    for theme in ("dark", "light"):
        write_svg(f"banners/hero-{theme}.svg", render_hero(profile_cfg, theme))
        write_svg(f"dividers/divider-{theme}.svg", render_divider(theme))
        write_svg(f"analytics/skills-{theme}.svg", render_skills(profile_cfg, theme))
        write_svg(
            f"analytics/dashboard-{theme}.svg",
            render_dashboard(metrics, top_languages, recent_repos, synced_str, theme),
        )
        write_svg(
            f"analytics/activity-{theme}.svg",
            render_activity(day_counts, recent_feed, today, theme),
        )
        write_svg(f"footer/footer-{theme}.svg", render_footer(synced_str, theme))

        for proj in projects_cfg.get("featured", []):
            slug = (proj.get("repo") or "").lower()
            meta = repo_map.get(slug) if slug else None
            write_svg(f"projects/{proj['id']}-{theme}.svg", render_project_card(proj, meta, theme))

    if README_FILE.exists():
        readme = README_FILE.read_text(encoding="utf-8")
        activity_md = "\n".join(f"- `{line}`" for line in recent_feed[:5]) or "- `No recent public events recorded.`"
        readme = replace_marker_block(readme, "ACTIVITY", activity_md)
        readme = replace_marker_block(
            readme,
            "TIMESTAMP",
            f"<sub>Portfolio data last synchronized: `{synced_str}` · Scope: Public GitHub API</sub>",
        )
        README_FILE.write_text(readme, encoding="utf-8")

    print(f"Profile assets updated (cache={used_cache}, repos={metrics['repos']}, stars={metrics['stars']}).")


if __name__ == "__main__":
    main()
