# CompetentClaude — Installation script for Windows (PowerShell)
# Run: .\install.ps1
#
# If you get an execution policy error, run this once first:
#   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ClaudeDir = "$env:USERPROFILE\.claude"

Write-Host ""
Write-Host "╔══════════════════════════════════════════╗"
Write-Host "║        CompetentClaude — Install         ║"
Write-Host "╚══════════════════════════════════════════╝"
Write-Host ""

# ── Create directory structure ───────────────────────────────────────────────
foreach ($dir in @("agents","commands","hooks","memory","backups","research-toolkit")) {
    New-Item -ItemType Directory -Force -Path "$ClaudeDir\$dir" | Out-Null
}

# ── CLAUDE.md ────────────────────────────────────────────────────────────────
if (Test-Path "$ClaudeDir\CLAUDE.md") {
    Copy-Item "$ClaudeDir\CLAUDE.md" "$ClaudeDir\CLAUDE.md.backup" -Force
    Write-Host "⚠️  Existing CLAUDE.md backed up as CLAUDE.md.backup"
}
Copy-Item "$ScriptDir\global-setup\CLAUDE.md" "$ClaudeDir\CLAUDE.md" -Force
Write-Host "✅ CLAUDE.md"

# ── settings.json ────────────────────────────────────────────────────────────
if (Test-Path "$ClaudeDir\settings.json") {
    Copy-Item "$ClaudeDir\settings.json" "$ClaudeDir\settings.json.backup" -Force
    Write-Host "⚠️  Existing settings.json backed up"
}
Copy-Item "$ScriptDir\global-setup\settings.json" "$ClaudeDir\settings.json" -Force
Write-Host "✅ settings.json"

# ── lessons-learned.md (never overwrite existing) ────────────────────────────
if (-not (Test-Path "$ClaudeDir\lessons-learned.md")) {
    Copy-Item "$ScriptDir\global-setup\lessons-learned.md" "$ClaudeDir\lessons-learned.md" -Force
    Write-Host "✅ lessons-learned.md (new)"
} else {
    Write-Host "ℹ️  lessons-learned.md — already exists, not touched"
}

# ── Agents ───────────────────────────────────────────────────────────────────
Write-Host ""; Write-Host "🤖 Agents:"
Get-ChildItem "$ScriptDir\global-setup\agents\*.md" | ForEach-Object {
    Copy-Item $_.FullName "$ClaudeDir\agents\$($_.Name)" -Force
    Write-Host "   ✅ $($_.Name)"
}

# ── Commands ─────────────────────────────────────────────────────────────────
Write-Host ""; Write-Host "⚡ Commands:"
Get-ChildItem "$ScriptDir\global-setup\commands\*.md" | ForEach-Object {
    Copy-Item $_.FullName "$ClaudeDir\commands\$($_.Name)" -Force
    Write-Host "   ✅ /$($_.BaseName)"
}

# ── Hooks ────────────────────────────────────────────────────────────────────
Write-Host ""; Write-Host "🪝 Hooks:"
Get-ChildItem "$ScriptDir\global-setup\hooks\*.sh" | ForEach-Object {
    Copy-Item $_.FullName "$ClaudeDir\hooks\$($_.Name)" -Force
    Write-Host "   ✅ $($_.Name) (requires Git Bash to run)"
}

# ── Memory ────────────────────────────────────────────────────────────────────
if (-not (Test-Path "$ClaudeDir\memory\MEMORY.md")) {
    Copy-Item "$ScriptDir\global-setup\memory\MEMORY.md" "$ClaudeDir\memory\MEMORY.md" -Force
    Write-Host "✅ memory\MEMORY.md (new)"
} else {
    Write-Host "ℹ️  memory\MEMORY.md — already exists, not touched"
}

# ── Research toolkit ─────────────────────────────────────────────────────────
Write-Host ""; Write-Host "🔍 Research toolkit:"
Copy-Item "$ScriptDir\research-toolkit\*" "$ClaudeDir\research-toolkit\" -Recurse -Force
Write-Host "   ✅ Installed to $ClaudeDir\research-toolkit\"

$pip = Get-Command pip -ErrorAction SilentlyContinue
if ($pip) {
    Write-Host "   📦 Installing Python dependencies..."
    pip install -r "$ClaudeDir\research-toolkit\requirements.txt" -q
    Write-Host "   ✅ requests, beautifulsoup4, lxml installed"
} else {
    Write-Host "   ⚠️  pip not found. Install Python, then run:"
    Write-Host "       pip install requests beautifulsoup4 lxml"
}

# ── Done ─────────────────────────────────────────────────────────────────────
$agentCount = (Get-ChildItem "$ClaudeDir\agents\*.md").Count

Write-Host ""
Write-Host "╔══════════════════════════════════════════╗"
Write-Host "║        ✅ Installation complete!          ║"
Write-Host "╚══════════════════════════════════════════╝"
Write-Host ""
Write-Host "Installed to: $ClaudeDir"
Write-Host ""
Write-Host "Agents available ($agentCount):"
Get-ChildItem "$ClaudeDir\agents\*.md" | ForEach-Object { Write-Host "  • $($_.BaseName)" }
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Open a project:  cd C:\your\project && claude"
Write-Host "  2. Run:             /new-project"
Write-Host ""
Write-Host "Note: Hooks (.sh files) require Git Bash to run."
Write-Host "      Install Git for Windows: https://git-scm.com/download/win"
