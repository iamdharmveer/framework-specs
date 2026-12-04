# DEPLOY NOTES — release 2026.12.13 (R1.1, GAP-2026-12-04-R1.1-PLAN) over release 2026.12.12
Deploy ONLY over release 2026.12.12 (production HEAD 2a9bcd2; `cat VERSION` -> 2026.12.12). Upload EVERY file below in
ONE commit, flat (no folders); push main, then main:production. A partial upload fails bootstrap for every exam.

Scope: worker reuse, ROTATE handling, STEP A2 job hand-out, one soft figure gate. No new deliverable, hard stop, loop,
review round or job type; no change to a hard gate, the key rule, rendering, LEAN_AGENT_DEFS (no plugin rebuild),
SESSION_BUDGET.json or SKILL. A paper in progress resumes unchanged.

WHAT IT DOES (every exam):
- The worker-room check counts a mid-batch worker turn at its measured size, so a worker with room is reused (fix 1).
- A worker that reports ROTATE while it has room gets its message once more instead of being replaced (fix 2).
- If STEP A2 runs again before a round's jobs come back, it hands out the same jobs instead of re-asking (fix 3).
- A first-draft figure question whose wide scheme had to be shrunk to the page width is no longer sent back for a
  scale mismatch no re-render can fix (fix 4).

UPLOAD LIST (14 files):
CHANGELOG.md                       (2026.12.13 entry)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.18)
Framework_MockTestOrchestrate.md   (v1.18.0)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.17, Orchestrate v1.17.0 entries moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.13)
blueprint_core.py                  (v2.20)
bootstrap.py                       (worker room, --after-rotate)
figural_core.py                    (v6.00, self-test only)
final_assembly.py                  (v1.35.0)

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then one TestCreate on the
same request (CSIR NET Chemical Sciences, Organic Chemistry 01) with the same data-collection prompt as R1.
