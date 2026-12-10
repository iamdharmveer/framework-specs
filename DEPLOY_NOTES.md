# DEPLOY NOTES — release 2026.12.20 (R1.5a), over release 2026.12.18
Deploy ONLY over release 2026.12.18 (`cat VERSION` -> 2026.12.18, commit cf575af). Upload EVERY file below in ONE
commit, flat; push main, then main:production. A partial upload fails bootstrap for every exam. VERSION becomes
2026.12.20.

Scope: stage 1 of GAP-2026-12-10 R1.5 rev 2 — the fixes that change no question decision. No new deliverable, hard
stop, unbounded loop, review round or job type; no change to a gate's rule, the key rule, quorum, BV_MAX_ROUNDS, the
rewrite ladder, difficulty measurement, rendering, LEAN_AGENT_DEFS (no plugin rebuild) or STEP_CONTRACTS.json. Every
engine change sits behind a named C_* constant; False restores 2026.12.18. A paper in progress resumes unchanged.

WHAT IT DOES (every exam):
- Start of run: one AMBER STRETCH line per section when the requested Hard share is above the exam's harder view
  (for example CSIR Organic Chemistry 01: 80 % vs 27 %, harder 48 %). The footer repeats it. Nothing else changes.
- Organic parity: a missing author decision tag is counted as unmeasured, not as zero — no false parity FAIL.
- Review waves: when a round needs two waves, reviewers always go first; adjudicators never push a reviewer back.

SKILL: unchanged (no re-upload).

UPLOAD LIST (11 files):
CHANGELOG.md                       (2026.12.20 entry)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.24)
Framework_MockTestOrchestrate.md   (v1.24.0)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.22, Orchestrate v1.22.0 entries)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.20)
final_assembly.py                  (v1.40.0)

ROLLBACK: redeploy commit cf575af (release 2026.12.18).

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then run one TestCreate on
the R-A request (CSIR NET Chemical Sciences, Organic Chemistry 01, `TestCreate P1 --auto-continue`) on a bench copy
of the project and attach the run zip (batch_state, fw_run_timing.json, worker report, job folders). Expected: the
STRETCH line at start, the same questions behaviour as 2026.12.18, no parity FAIL from missing tags.

NEXT STAGES (separate releases, each measured on a production run before the next):
- R1.5b: G-05 EARLY-WRITE (batch 2 written during batch 1 review, -9 to -12 min) and G-06 ADJ-EARLY.
- R1.5c: G-08 ruler probe, then G-09 PRE-RANK with two independent rankers (a draft goes back only when both
  place it below its band).
