$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
Get-Command git,gh | Out-Null
gh auth status
if ($LASTEXITCODE -ne 0) {
    gh auth login --hostname github.com --web
    if ($LASTEXITCODE -ne 0) { throw "GitHub sign-in failed" }
}
if (!(Test-Path .git)) { git init -b main }
if (!(Test-Path .git)) { throw "Unable to initialize repository" }
git add -- .gitignore NightOwl.html NightOwl.pdf README.md analysis-requirements.txt answers.csv answers.sql app.py build.py clean.sql economics.csv experiment.csv hourly.csv report.py requirements.txt template.html Publish.ps1
if ($LASTEXITCODE -ne 0) { throw "Check the extracted files" }
git -c user.name="Night Owl Analysis" -c user.email="nightowl@users.noreply.github.com" commit -m "Add Zippto night analysis and dashboard"
gh repo create zippto-night-owl --public --source=. --remote=origin --push
if ($LASTEXITCODE -ne 0) { throw "Repository creation or push failed" }
$url = gh repo view --json url --jq .url
Write-Output $url
Write-Output "$url/blob/main/NightOwl.pdf"
Start-Process "https://share.streamlit.io/"
