#!/usr/bin/env python3
"""PreToolUse guard: block writes that contain the owner's phone number or street address.
Only SHA-256 fingerprints are stored here, never the values (this repo is public)."""
import hashlib, json, re, sys
BLOCKED = {"e4ad5671855a16b1df5c136834fca7979a64f181e2d6d611300414a686eb966d": "owner's phone number", "2956596eeb86260e10c942bb915826699241fecba0e8cacc2bf1768ce6c82cc1": "owner's postal address"}
def h(s): return hashlib.sha256(s.encode()).hexdigest()
data = json.load(sys.stdin)
ti = data.get("tool_input", {})
path = str(ti.get("file_path", ""))
text = " ".join(str(ti.get(k, "")) for k in ("content", "new_string", "command"))
for e in ti.get("edits", []) or []: text += " " + str(e.get("new_string", ""))
if data.get("tool_name") == "Bash" and not re.search(r"(>|tee |git commit|sed -i|cat <<)", text):
    sys.exit(0)  # only shell commands that write
digits = re.sub(r"\D", "", text)
hits = set()
for i in range(len(digits) - 9):
    if h(digits[i:i+10]) in BLOCKED: hits.add(BLOCKED[h(digits[i:i+10])])
norm = re.sub(r"[^a-z0-9]", "", text.lower())
for m in re.finditer(r"\d{3,5}[a-z]{4,10}", norm):
    for j in range(len(m.group()) - 1, 3, -1):
        if h(m.group()[:j]) in BLOCKED: hits.add(BLOCKED[h(m.group()[:j])])
if hits:
    print(f"Blocked: this write contains the {', '.join(sorted(hits))}. Keep it out of the repo (Railway variables or Gmail only).", file=sys.stderr)
    sys.exit(2)
