#!/bin/bash
# PreCompact hook — körs innan kontexten komprimeras
# Sparar kritisk information som annars kan gå förlorad

SESSION_ID="${CLAUDE_SESSION_ID:-unknown}"
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M")
BACKUP_DIR="${CLAUDE_PROJECT_DIR:-.}/.claude/memory"

mkdir -p "$BACKUP_DIR"

# Backup MEMORY.md om den finns
if [ -f "$BACKUP_DIR/MEMORY.md" ]; then
    cp "$BACKUP_DIR/MEMORY.md" "$BACKUP_DIR/MEMORY.backup.md"
fi

# Skriv en compaction-marker till memory
echo "" >> "$BACKUP_DIR/MEMORY.md"
echo "---" >> "$BACKUP_DIR/MEMORY.md"
echo "[COMPACTION: $TIMESTAMP] Kontexten komprimerades automatiskt vid denna tidpunkt." >> "$BACKUP_DIR/MEMORY.md"

echo "Memory backed up before compaction at $TIMESTAMP"
