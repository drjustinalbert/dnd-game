<#
Reset Git index helper

This script will:
- verify you're inside a git repo
- unstage all staged files
- remove common unwanted tracked folders from the index (node_modules, venv, model caches)
- stage a curated list of files (so you can inspect and commit only them)

It will NOT commit. Review `git status` after running and then run `git commit` when ready.
#>

try {
    $root = (& git rev-parse --show-toplevel) 2>$null
} catch {
    Write-Error "Not a git repository (run this from inside your repo)."
    exit 1
}

Set-Location $root
Write-Host "Repository root: $root"

Write-Host "Unstaging everything..."
git reset HEAD -- .

$toUntrack = @(
    'frontend/node_modules',
    'frontend/dist',
    'local_model/.venv',
    'local_model/models',
    '.venv',
    'node_modules'
)

foreach ($p in $toUntrack) {
    if (Test-Path $p) {
        Write-Host "Removing from index: $p"
        git rm -r --cached --ignore-unmatch $p
    } else {
        Write-Host "Not present, skipping: $p"
    }
}

Write-Host "Refreshing index and staging intended files..."

# List the files you want to stage for commit. Modify this list if you need to add/remove files.
$filesToStage = @(
    '.gitignore',
    '.env.example',
    'docker-compose.yml',
    'fastapi-infer/app/main.py',
    'fastapi-infer/requirements.txt',
    'local_model/download_runner.py',
    'local_model/run_gguf.py',
    'local_model/run_sd_local.py',
    'scripts/reset_index.ps1'
)

foreach ($f in $filesToStage) {
    if (Test-Path $f) {
        git add $f
        Write-Host "Staged: $f"
    } else {
        Write-Host "Missing (not staged): $f"
    }
}

Write-Host "--- git status (staged files) ---"
git status --porcelain

Write-Host "
Now review the staged files above. If they look correct, run:
  git commit -m "Your commit message"
Then push with:
  git push
"
