# 10 — Student Platform

**Version:** 1.0 · **Effective:** 2026-12-03

Shared Equality Consultation platform. Each course is one program folder (e.g. `03_BICSI_ICT/courses/c1-bonding/`) with its own `course/program.json`.

**Changes needed (about 1 day of work):**
1. `program.json` gains `cecs` (number) and `bicsi_event_id` (string, empty until approved). The certificate prints "BICSI CEC Recognized · N CECs · Event ID X" only when the Event ID is set [A07, A08].
2. **Content lock:** store a hash of the lessons when a program is marked recognised; the tests fail if content changes without a version bump and a re-review note [A07].
3. **Audit seat:** owner can issue a free seat to BICSI [A07].
4. **Catalogue grouping:** a "CEC library" category on the main site and an annual pass covering several programs (needs pass/bundle support in seats; about 1–2 days of work).
