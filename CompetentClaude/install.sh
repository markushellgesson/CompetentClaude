#!/usr/bin/env bash
# CompetentClaude — Installation script
# Run from the directory where you cloned/extracted the repo:
#   chmod +x install.sh && ./install.sh

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="$HOME/.claude"

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║        CompetentClaude — Install         ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# ── Create directory structure ───────────────────────────────────────────────
mkdir -p "$CLAUDE_DIR"/{agents,commands,hooks,memory,backups,research-toolkit}

# ── CLAUDE.md ────────────────────────────────────────────────────────────────
if [ -f "$CLAUDE_DIR/CLAUDE.md" ]; then
    echo "⚠️  Existing CLAUDE.md backed up as CLAUDE.md.backup"
    cp "$CLAUDE_DIR/CLAUDE.md" "$CLAUDE_DIR/CLAUDE.md.backup"
fi
cp "$SCRIPT_DIR/global-setup/CLAUDE.md" "$CLAUDE_DIR/CLAUDE.md"
echo "✅ CLAUDE.md"

# ── settings.json ────────────────────────────────────────────────────────────
if [ -f "$CLAUDE_DIR/settings.json" ]; then
    cp "$CLAUDE_DIR/settings.json" "$CLAUDE_DIR/settings.json.backup"
    echo "⚠️  Existing settings.json backed up"
fi
cp "$SCRIPT_DIR/global-setup/settings.json" "$CLAUDE_DIR/settings.json"
echo "✅ settings.json"

# ── lessons-learned.md (never overwrite existing) ────────────────────────────
if [ ! -f "$CLAUDE_DIR/lessons-learned.md" ]; then
    cp "$SCRIPT_DIR/global-setup/lessons-learned.md" "$CLAUDE_DIR/lessons-learned.md"
    echo "✅ lessons-learned.md (new)"
else
    echo "ℹ️  lessons-learned.md — already exists, not touched"
fi

# ── Agents ───────────────────────────────────────────────────────────────────
echo ""
echo "🤖 Agents:"
for f in "$SCRIPT_DIR/global-setup/agents/"*.md; do
    name=$(basename "$f")
    cp "$f" "$CLAUDE_DIR/agents/$name"
    echo "   ✅ $name"
done

# ── Commands ─────────────────────────────────────────────────────────────────
echo ""
echo "⚡ Commands:"
for f in "$SCRIPT_DIR/global-setup/commands/"*.md; do
    name=$(basename "$f" .md)
    cp "$f" "$CLAUDE_DIR/commands/$(basename "$f")"
    echo "   ✅ /$name"
done

# ── Hooks ─────────────────────────────────────────────────────────────────────
echo ""
echo "🪝 Hooks:"
for f in "$SCRIPT_DIR/global-setup/hooks/"*.sh; do
    name=$(basename "$f")
    cp "$f" "$CLAUDE_DIR/hooks/$name"
    chmod +x "$CLAUDE_DIR/hooks/$name"
    echo "   ✅ $name"
done

# ── Memory ────────────────────────────────────────────────────────────────────
if [ ! -f "$CLAUDE_DIR/memory/MEMORY.md" ]; then
    cp "$SCRIPT_DIR/global-setup/memory/MEMORY.md" "$CLAUDE_DIR/memory/MEMORY.md"
    echo "✅ memory/MEMORY.md (new)"
else
    echo "ℹ️  memory/MEMORY.md — already exists, not touched"
fi

# ── Research toolkit ──────────────────────────────────────────────────────────
echo ""
echo "🔍 Research toolkit:"
cp -r "$SCRIPT_DIR/research-toolkit/." "$CLAUDE_DIR/research-toolkit/"
echo "   ✅ Installed to $CLAUDE_DIR/research-toolkit/"

if command -v pip &>/dev/null; then
    echo "   📦 Installing Python dependencies..."
    pip install -r "$CLAUDE_DIR/research-toolkit/requirements.txt" \
        --break-system-packages -q 2>/dev/null \
        || pip install -r "$CLAUDE_DIR/research-toolkit/requirements.txt" -q 2>/dev/null \
        || echo "   ⚠️  pip install failed — run manually: pip install requests beautifulsoup4 lxml"
    echo "   ✅ requests, beautifulsoup4, lxml installed"
else
    echo "   ⚠️  pip not found. Install Python, then run:"
    echo "       pip install requests beautifulsoup4 lxml"
fi

# ── Done ──────────────────────────────────────────────────────────────────────
AGENT_COUNT=$(ls "$CLAUDE_DIR/agents/" | wc -l)

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║        ✅ Installation complete!          ║"
echo "╚══════════════════════════════════════════╝"
echo ""
echo "Installed to: $CLAUDE_DIR"
echo ""
echo "Agents available ($AGENT_COUNT):"
ls "$CLAUDE_DIR/agents/" | sed 's/\.md$//' | sed 's/^/  • /'
echo ""
echo "Next steps:"
echo "  1. Open a project:  cd /your/project && claude"
echo "  2. Run:             /new-project"
