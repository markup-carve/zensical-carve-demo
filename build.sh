#!/usr/bin/env bash
# Build the demo with every Carve 0.2 standard extension that renders a page.
#
# The list is read from the engine rather than written down here, so an engine
# that adds an extension turns it on here, and one that removes a name cannot
# leave a stale name behind that fails the build. Left out:
# carve.tabNormalize, which expands literal TSV separators before Pygments can
# see them, and carve.inlineFootnotesToParentheses, which rewrites inline
# footnotes.
# Added: the dot and puml fence words, which 0.1 graphviz and plantuml claimed.
#
# Everything that is NOT the list lives in [tool.zensical-carve] in
# zensical.toml: the emoji map, and drawing Graphviz at build time. A flag beats
# that table, which is exactly why the list can stay dynamic here.
set -euo pipefail

# A plain assignment, so a failing python3 stops the script.
names=$(python3 -c '
import carve
skip = {"carve.tabNormalize", "carve.inlineFootnotesToParentheses"}
for name in carve.extensions():
    if name not in skip:
        print(name)
print("carve.fencedRender.dot")
print("carve.fencedRender.puml")
')
mapfile -t NAMES <<< "$names"
EXTENSIONS=()
for name in "${NAMES[@]}"; do EXTENSIONS+=(--extension "$name"); done
echo "Enabling ${#NAMES[@]} Carve extensions"

# One command, so the Carve fences on a Markdown page get the same extensions.
zensical-carve build --includes --include-root "$PWD" "${EXTENSIONS[@]}"
