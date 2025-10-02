#!/bin/bash

echo "Epic Task Breakdown:"
echo "===================="

total=0

for epic_dir in .claude/epics/fullstack/*/; do
    epic=$(basename "$epic_dir")

    # Count task files (001.md, 002.md, etc.)
    count=$(find "$epic_dir" -maxdepth 1 -name "[0-9][0-9][0-9].md" | wc -l)
    count=$(echo $count | tr -d ' ')

    printf "%-30s %3d tasks\n" "$epic" "$count"

    total=$((total + count))
done

echo "===================="
printf "%-30s %3d tasks\n" "TOTAL" "$total"
