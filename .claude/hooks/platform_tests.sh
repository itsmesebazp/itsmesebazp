#!/bin/bash
# PostToolUse: after an edit under PORTFOLIO/PLATFORM/app, run the platform tests.
f=$(python3 -c 'import json,sys;print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))')
case "$f" in *PORTFOLIO/PLATFORM/app/*) ;; *) exit 0;; esac
cd "$CLAUDE_PROJECT_DIR/PORTFOLIO/PLATFORM" || exit 0
out=$(timeout 300 python3 -m pytest -q 2>&1 | tail -15) || { echo "Platform tests FAILED after editing $f:" >&2; echo "$out" >&2; exit 2; }
exit 0
