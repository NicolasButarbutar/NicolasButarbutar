[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$Owner = "NicolasButarbutar"
$WorkflowPath = ".github/workflows/notify-profile.yml"

Write-Host ""
Write-Host "IKKOO - GitHub Profile Auto-Update Installer" -ForegroundColor Cyan

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Host "GitHub CLI is not installed. Install it with: winget install --id GitHub.cli" -ForegroundColor Red
    exit 1
}

gh auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host "Sign in first: gh auth login -h github.com -s repo,workflow" -ForegroundColor Red
    exit 1
}

Write-Host "Reading your public repositories..."
$rawRepos = gh repo list $Owner --limit 1000 --json name,isFork,isArchived,isPrivate,defaultBranchRef
if ($LASTEXITCODE -ne 0) { throw "Could not list repositories." }

$allRepos = @($rawRepos | ConvertFrom-Json)
$targets = @($allRepos | Where-Object {
    $_.name -ne $Owner -and
    -not $_.isFork -and
    -not $_.isArchived -and
    -not $_.isPrivate -and
    $_.defaultBranchRef -and
    $_.defaultBranchRef.name
})

if ($targets.Count -eq 0) {
    Write-Host "No eligible public repositories found." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "Notifier will be installed in these public repositories:"
$targets | ForEach-Object { Write-Host " - $Owner/$($_.name) [$($_.defaultBranchRef.name)]" }
Write-Host ""
Write-Host "The profile repository is excluded to prevent update loops."
$confirm = Read-Host "Review the repository list. Type YES to continue"
if ($confirm -cne "YES") {
    Write-Host "Cancelled. No repositories were changed." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "Enter a fine-grained token restricted to the profile repository with Contents: Read and write."
Write-Host "The token is read locally and stored as an Actions secret; do not share it in chat."
$secureToken = Read-Host "PROFILE_REPO_TOKEN" -AsSecureString
$tokenPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureToken)
$plainToken = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($tokenPtr)

$workflow = @'
name: Notify GitHub profile after push

on:
  push: {}
  workflow_dispatch: {}

permissions:
  contents: read

jobs:
  notify-profile:
    runs-on: ubuntu-latest
    steps:
      - name: Send update event to profile repository
        env:
          PROFILE_REPO_TOKEN: ${{ secrets.PROFILE_REPO_TOKEN }}
          SOURCE_REPOSITORY: ${{ github.repository }}
          SOURCE_REF: ${{ github.ref }}
          SOURCE_SHA: ${{ github.sha }}
          SOURCE_ACTOR: ${{ github.actor }}
        run: |
          set -euo pipefail
          if [ -z "${PROFILE_REPO_TOKEN}" ]; then
            echo "::error::Missing PROFILE_REPO_TOKEN repository secret."
            exit 1
          fi
          payload="$(jq -n \
            --arg repository "${SOURCE_REPOSITORY}" \
            --arg ref "${SOURCE_REF}" \
            --arg sha "${SOURCE_SHA}" \
            --arg actor "${SOURCE_ACTOR}" \
            '{event_type:"source_repo_updated",client_payload:{repository:$repository,ref:$ref,sha:$sha,actor:$actor}}')"
          curl --fail-with-body --silent --show-error --retry 2 \
            --request POST \
            --url "https://api.github.com/repos/NicolasButarbutar/NicolasButarbutar/dispatches" \
            --header "Accept: application/vnd.github+json" \
            --header "Authorization: Bearer ${PROFILE_REPO_TOKEN}" \
            --header "X-GitHub-Api-Version: 2022-11-28" \
            --data "${payload}"
          echo "Profile update event sent successfully."
'@

$contentBase64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($workflow))
$success = 0
$failed = 0

try {
    foreach ($repo in $targets) {
        $fullName = "$Owner/$($repo.name)"
        $branch = $repo.defaultBranchRef.name
        Write-Host ""
        Write-Host "Configuring $fullName..." -ForegroundColor Cyan

        $plainToken | gh secret set PROFILE_REPO_TOKEN --repo $fullName
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "Could not set PROFILE_REPO_TOKEN in $fullName. Skipping."
            $failed++
            continue
        }

        $encodedBranch = [Uri]::EscapeDataString($branch)
        $existingSha = gh api "repos/$fullName/contents/$WorkflowPath`?ref=$encodedBranch" --jq ".sha" 2>$null
        $existingExit = $LASTEXITCODE

        $apiArgs = @(
            "api", "--method", "PUT",
            "repos/$fullName/contents/$WorkflowPath",
            "--field", "message=chore: add automatic profile update notifier",
            "--field", "content=$contentBase64",
            "--field", "branch=$branch"
        )
        if ($existingExit -eq 0 -and $existingSha) {
            $apiArgs += @("--field", "sha=$existingSha")
        }

        & gh @apiArgs | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "Installed: $fullName" -ForegroundColor Green
            $success++
        } else {
            Write-Warning "Workflow installation failed for $fullName."
            $failed++
        }
    }
}
finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($tokenPtr)
    $plainToken = $null
    $secureToken.Dispose()
}

Write-Host ""
Write-Host "Finished. Installed: $success | Failed/skipped: $failed" -ForegroundColor Cyan
Write-Host "Next: open the profile repository Actions tab and run 'Update GitHub profile visuals' once."
