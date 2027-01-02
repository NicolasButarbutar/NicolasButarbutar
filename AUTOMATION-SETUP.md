# NicolasButarbutar Portfolio — Automation Setup & Maintenance

This repository powers an automated, self-hosted GitHub developer portfolio using Python, custom adaptive dark/light SVGs, and GitHub Actions.

## Architecture Overview

1. **Event-driven (`repository_dispatch`)**: Tracked public repositories send a `source_repo_updated` event after each push using `templates/notify-profile.yml`.
2. **Scheduled backup (`cron: "17 */6 * * *"`)**: Refreshes every 6 hours automatically, plus manual `workflow_dispatch`.
3. **Zero external SVG dependencies**: All hero banners, project cards, skill grids, analytics dashboards, activity heatmaps, and footers are generated locally into `assets/` in both dark and light variants.
4. **Safe README synchronization**: `scripts/update_profile.py` only updates content inside `<!-- SYNC:ACTIVITY_START -->...<!-- SYNC:ACTIVITY_END -->` and `<!-- SYNC:TIMESTAMP_START -->...<!-- SYNC:TIMESTAMP_END -->`, preserving all manual sections.

## Repository Configuration

- `config/profile.json`: Personal identity, education, tagline, and categorized technical skills.
- `config/projects.json`: Featured and notable project metadata, roles, features, stack, and repository slugs.
- `scripts/svg_builder.py`: Dark/light theme tokens and SVG layout renderers.
- `scripts/update_profile.py`: GitHub REST + optional GraphQL fetcher with retry handling, local cache fallback (`data/github-cache.json`), SVG generation, and README marker updates.

## Token & Permissions

- The profile workflow uses the built-in `${{ secrets.GITHUB_TOKEN }}` with `contents: write` permission.
- Cross-repository push notifications require a fine-grained Personal Access Token (`PROFILE_REPO_TOKEN`) scoped strictly to `NicolasButarbutar/NicolasButarbutar` (`Contents: Read and write`). Never commit tokens into code or markdown.
- Use `setup-auto-profile.ps1` (with GitHub CLI `gh`) to install `templates/notify-profile.yml` and `PROFILE_REPO_TOKEN` across owned public repositories.

## Running Locally

```powershell
uv run python scripts/update_profile.py
```

If the GitHub API is unreachable or rate-limited locally, the script falls back gracefully to `data/github-cache.json` (or static defaults if no cache exists yet).

## Scope & Limitations

- Unless authenticated GraphQL contributions are available, analytics reflect **public repositories and public GitHub Events** (last 90 days for events).
- Primary language breakdown counts repositories by primary language rather than byte-level code share.
- Private or competition repositories (e.g., `BATAKGO`) are marked accordingly in `config/projects.json` and do not expose private repository URLs.
