#!/bin/bash
# PreToolUse (Bash): before any `git push`, run the platform tests and block the push if they fail.
# Pushing claude/cool-archimedes-ef3kow deploys the live site, so nothing goes out untested.
# Tests run on the working tree (about 6 seconds). Owner request, 2026-12-23.
cmd=$(python3 -c 'import json,sys;print(json.load(sys.stdin).get("tool_input",{}).get("command",""))')
echo "$cmd" | grep -Eq '(^|[;&|(`[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+|[[:space:]]+-[^[:space:]]+)*[[:space:]]+push([[:space:]]|$)' || exit 0
cd "$CLAUDE_PROJECT_DIR/PORTFOLIO/PLATFORM" || exit 0
out=$(timeout 300 python3 -m pytest -q -p no:cacheprovider 2>&1)
rc=$?
if [ $rc -ne 0 ]; then
  echo "Push blocked: platform tests did not pass (a push to the work branch deploys the live site). Fix them, then push again." >&2
  echo "$out" | tail -25 >&2
  exit 2
fi
exit 0
