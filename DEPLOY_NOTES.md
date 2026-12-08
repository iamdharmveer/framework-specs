# DEPLOY NOTES — releases 2026.12.16 (R1.3.1) + 2026.12.17 (R1.3.2), one bundle, over release 2026.12.15
Deploy ONLY over release 2026.12.15 (production HEAD c0fd298; `cat VERSION` -> 2026.12.15). Upload EVERY file below in
ONE commit, flat (no folders); push main, then main:production. A partial upload fails bootstrap for every exam.
VERSION becomes 2026.12.17 (the two releases were built and verified together; 2026.12.16 is not deployed alone).

Scope: input safety, the right option count, the standby and room rules, fewer re-asked jobs, smaller worker read.
No new deliverable, hard stop, unbounded loop, review round or job type; no change to a hard gate, the key rule,
quorum, the Hard certification rule, BV_MAX_ROUNDS, the rewrite ladder, difficulty measurement, rendering,
LEAN_AGENT_DEFS (no plugin rebuild) or STEP_CONTRACTS.json. Every engine change sits behind a named C_* constant;
False restores 2026.12.15 byte for byte. A paper in progress resumes unchanged.

WHAT IT DOES (every exam):
- Project Files that vanish for a moment no longer delete the staged inputs; an INPUT stop is healed once per run
  (the engine holds the once-only bound).
- The overlay /tmp/fw_effective is verified before any worker reads it (no more "no .verified" fresh worker).
- Statement-list questions ((A)-(D) + options 1-4) are read with the right option count (no false "7 required").
- The standby test runs for the right batch; after a ROTATE or for any message a READY standby is used.
- Pure paper-mix gates (shape / class / subject mix, axis-2) no longer bounce a question in pre-review; gates that
  name a fix of the question itself (key decided by one part, subtopic tag) still do. A changed, never-started round is
  un-asked, not re-asked alone.
- Stated assumptions are matched against figure text and all dash / separator forms (a minus sign is never erased).
- K-PAT also catches 3- and 4-key cycles (checked on 24,000 simulated key budgets: no balance failure).
- One room rule for worker and orchestrator (`ROOM CHECKED: REUSE`).
- OFF until asked: wider review waves (`--wide-waves` on the trigger; bench measurement), shared ranking-text table
  (C_RANK_TEXT_TABLE, R1.4 A/B).

SKILL: SKILL.md and mocktestframework_SKILL.md change (Step 0 verifies the overlay; rule 2a runs in
/tmp/fw_effective). Update the claude.ai skill from mocktestframework_SKILL.md after the push.

UPLOAD LIST (20 files):
CHANGELOG.md                       (2026.12.16 and 2026.12.17 entries)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.21)
Framework_MockTestOrchestrate.md   (v1.21.0)
MANIFEST.json                      (regenerated)
SESSION_BUDGET.json                (parallel_jobs_try 8 — new key, not a measurement)
SHA256SUMS.txt                     (this bundle)
SKILL.md                           (Step 0, rule 2a)
SPEC_HISTORY.md                    (O0-1 rationale, Create v8.20, Orchestrate v1.20.0 entries moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.17)
audit_canonical.py                 (v2.52)
blueprint_core.py                  (v2.23)
bootstrap.py                       (input heal, standby, room rule, overlay verify, job durations, waves)
final_assembly.py                  (v1.37.0)
input_tray.py                      (v1.1)
mocktestframework_SKILL.md         (Step 0, rule 2a)
spec_sections.py                   (stimulus / nat feature sections)
validate_framework_md.py           (CHECK AN collector list)

ROLLBACK: redeploy c0fd298.

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then run one TestCreate on the
R1.3 bench request (CSIR NET Chemical Sciences, Organic Chemistry 01, same band request) with full token logs, adding
`--wide-waves` to the trigger, so R1.3.1 + R2-2 can be measured against the R1.3 bench.
