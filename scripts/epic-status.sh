#!/bin/bash

# Epic Status Checker
# Usage: ./scripts/epic-status.sh [epic-name]

EPIC_NAME=${1:-}

if [ -z "$EPIC_NAME" ]; then
    echo "Usage: $0 <epic-name>"
    echo ""
    echo "Available epics:"
    ls -1 .claude/epics/ 2>/dev/null || echo "No epics found"
    exit 1
fi

EPIC_DIR=".claude/epics/$EPIC_NAME"

if [ ! -d "$EPIC_DIR" ]; then
    echo "Error: Epic '$EPIC_NAME' not found"
    echo ""
    echo "Available epics:"
    ls -1 .claude/epics/
    exit 1
fi

echo "Epic: $EPIC_NAME"
echo "===================="
echo ""

# Count total tasks
total_tasks=$(find "$EPIC_DIR" -maxdepth 2 -name "[0-9][0-9][0-9].md" 2>/dev/null | wc -l | tr -d ' ')

# Count completed tasks (looking for status: completed in frontmatter)
completed=0
for task_file in $(find "$EPIC_DIR" -maxdepth 2 -name "[0-9][0-9][0-9].md" 2>/dev/null); do
    if grep -q "^status: completed" "$task_file" 2>/dev/null; then
        completed=$((completed + 1))
    fi
done

echo "Total tasks:     $total_tasks"
echo "Completed:       $completed"
echo "Remaining:       $((total_tasks - completed))"
echo ""

# Show breakdown by sub-epic if they exist
if [ -d "$EPIC_DIR" ]; then
    for sub_dir in "$EPIC_DIR"/*/; do
        if [ -d "$sub_dir" ]; then
            sub_name=$(basename "$sub_dir")
            sub_count=$(find "$sub_dir" -maxdepth 1 -name "[0-9][0-9][0-9].md" 2>/dev/null | wc -l | tr -d ' ')

            if [ "$sub_count" -gt 0 ]; then
                printf "  %-30s %3d tasks\n" "$sub_name" "$sub_count"
            fi
        fi
    done
fi
