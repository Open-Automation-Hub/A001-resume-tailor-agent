#!/bin/sh
# Blocks `git commit` / `git push` while personal files are staged or tracked. Exit 2 = block.
cmd=$(cat | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null)
case "$cmd" in
  *"git commit"*|*"git push"*) ;;
  *) exit 0 ;;
esac
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
bad=$( { git diff --cached --name-only; git ls-files; } 2>/dev/null | grep -E '^(profile|data|resumes)/' | grep -v '/\.gitkeep$' | sort -u)
if [ -n "$bad" ]; then
  echo "Blocked: personal files are staged or tracked (profile/, data/, resumes/):" >&2
  echo "$bad" >&2
  exit 2
fi
exit 0
