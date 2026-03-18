#!/bin/bash
# SessionStart hook — körs i början av varje session
# Ger Claude omedelbar kontext om projekttillståndet

echo "=== SESSION START ==="
echo "Datum: $(date '+%Y-%m-%d %H:%M')"
echo ""

# Git-status om vi är i ett repo
if git rev-parse --git-dir > /dev/null 2>&1; then
    echo "=== GIT STATUS ==="
    git status --short
    echo ""
    echo "Branch: $(git branch --show-current)"
    echo "Senaste commit: $(git log --oneline -1)"
    echo ""
fi

# Visa PROJECT.md om den finns
if [ -f ".claude/PROJECT.md" ]; then
    echo "=== PROJEKT KONTEXT (från PROJECT.md) ==="
    head -40 .claude/PROJECT.md
    echo ""
fi

# Visa om det finns lessons-learned att agera på
if [ -f "$HOME/.claude/lessons-learned.md" ]; then
    # Kolla om det finns Hög-prioritet-punkter
    HOG_COUNT=$(grep -c "Prioritet:** Hög" "$HOME/.claude/lessons-learned.md" 2>/dev/null || echo "0")
    if [ "$HOG_COUNT" -gt "0" ]; then
        echo "⚠️  LESSONS LEARNED: $HOG_COUNT Hög-prioritet punkt(er) att agera på."
        echo "Läs ~/.claude/lessons-learned.md innan du börjar."
        echo ""
    fi
fi

echo "=== KLAR ==="
