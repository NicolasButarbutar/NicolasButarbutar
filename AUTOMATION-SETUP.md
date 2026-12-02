# IKKOO GitHub Profile — Automatic Updates

This package uses two update mechanisms:

1. **Event-driven:** each tracked public repository sends a `repository_dispatch` event to `NicolasButarbutar/NicolasButarbutar` after a push.
2. **Backup schedule:** the profile repository refreshes every 12 hours in case an event is missed.

The statistics and activity graphics are self-hosted SVGs, so they do not depend on third-party image-statistics services.

## A. Upload the profile package

Upload the package contents to the root of:

`https://github.com/NicolasButarbutar/NicolasButarbutar`

Keep the folder structure, especially:

- `.github/workflows/update-profile.yml`
- `scripts/update_profile.py`
- `templates/notify-profile.yml`
- `assets/`

Commit the files to the profile repository default branch.

## B. Create a fine-grained token

Create a fine-grained personal access token in GitHub Settings → Developer settings → Personal access tokens → Fine-grained tokens.

Use these settings:

- Token name: `ikkoo-profile-update`
- Resource owner: `NicolasButarbutar`
- Repository access: **Only select repositories**
- Selected repository: `NicolasButarbutar` (the profile repository)
- Repository permissions: **Contents — Read and write**
- Choose an expiry and renew it when needed.

This token is used only by source-repository workflows to send an update event to the profile repository. Do not paste it into chat, README files, or source code.

## C. Install the notifier in your public repositories (Windows)

The included `setup-auto-profile.ps1` script installs the notifier workflow and the `PROFILE_REPO_TOKEN` Actions secret in all owned public repositories that are not forks or archived. It excludes the profile repository to prevent an update loop.

1. Install GitHub CLI if needed: `winget install --id GitHub.cli`
2. Sign in using GitHub CLI:

   ```powershell
   gh auth login -h github.com -s repo,workflow
   ```

3. Open PowerShell in the extracted package folder.
4. Run:

   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass
   .\setup-auto-profile.ps1
   ```

5. Review the repository list and type `YES` to proceed.
6. Enter the fine-grained `PROFILE_REPO_TOKEN` when prompted.

The script stores the token as an Actions secret and installs `.github/workflows/notify-profile.yml` in each selected public repository. It changes only that workflow file and the Actions secret; it does not edit application code.

## D. Run the first refresh

Open the profile repository → **Actions** → **Update GitHub profile visuals** → **Run workflow**.

The first run populates:

- `identity.svg`
- `momentum.svg`
- `github-stats.svg`
- `top-languages.svg`
- `projects.svg`
- `activity.svg`

## E. What happens after setup?

When you push to a public repository where the notifier is installed:

1. The source repository notifier workflow runs.
2. It sends a `source_repo_updated` event to the profile repository.
3. The profile repository fetches current public profile, repository, language, and recent public-event data.
4. The SVG assets are regenerated and committed automatically.
5. The README displays the updated assets.

The profile usually refreshes shortly after both workflows finish. It is not guaranteed to be instantaneous because GitHub Actions has queue and startup time. The 12-hour schedule remains as a backup.

## Notes and limitations

- The notifier must be present on the source repository default branch.
- The profile workflow must be present on the profile repository default branch for `repository_dispatch` to trigger.
- The activity graphic is based on recent public GitHub events. Private contributions are not displayed.
- The public Events API is a recent-activity feed, not a complete lifetime contribution database. The graphic is labelled **Public activity**, not an official GitHub contribution calendar.
- Top Languages counts each repository primary language, not byte-weighted language usage.
- If the fine-grained token expires or is revoked, source workflows fail until a replacement token is created and the `PROFILE_REPO_TOKEN` secrets are updated.
- If the profile workflow cannot push generated files, check the profile repository Actions workflow permissions and allow read/write access to repository contents.
