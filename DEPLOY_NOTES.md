# DEPLOY NOTES — release 2026.12.12 (R1, GAP-2026-12-03-R1-PLAN rev 7) over release 2026.12.11
Deploy ONLY over release 2026.12.11 (production HEAD 7bce855). Upload EVERY file below in ONE commit, flat (no folders);
push main, then main:production. A partial upload fails bootstrap for every exam (MANIFEST.json / SPEC_MANIFEST.json /
SPEC_SECTIONS.json hash every engine and spec).
Before uploading: production must be exactly the 2026.12.11 bundle (`cat VERSION` -> 2026.12.11). If anything else
changed, stop — the bundle must be rebuilt on it.

Scope: decisions of the question ladder, adjudicator job grouping, a worker-room helper and report lines. No new
deliverable, hard stop, loop, review round, job type or climb trigger. No change to a gate, the key rule, quorum,
BV_MAX_ROUNDS, LEAN_AGENT_DEFS (no mtc-agents plugin rebuild), SESSION_BUDGET.json or SKILL. A paper in progress resumes
unchanged (old records read as before; an old single `q<N>_adj` folder is still read).

WHAT IT DOES (every exam):
- A shallow first draft of a Hard slot (round 1's solvers find it settled by one fact, too shallow, or giving the step
  away) gets one FIX that does not use up a rung, so the rewrite still has the full ladder ahead (R1-1).
- A Hard-slot question that measured exactly Medium at rung 1, with nothing else wrong, settles there (disclosed) instead
  of a REPLACE that never raised such a question on three benches; an earlier version that measured Hard is still
  delivered first (S-1). Medium slots and Easy-in-Hard keep REPLACE.
- Writers of Hard slots are told to write the decision chain first; rewrite briefs name the shortcut a solver used and
  forbid fixing an ambiguity by stating the deciding fact (R1-2, R1-3).
- Two or more disputed questions in a round share adjudicator jobs (`g1_adj` ...), each judged on its own and bound to
  its own text; one dispute is handled exactly as today (S-2).
- The orchestrator runs `bootstrap.py --worker-room ...` before reusing or replacing a worker and follows the printed line
  — no more needless fresh workers (~345,000 tokens each) (R1-9).
- A rewritten question no longer carries the old text's reviewer claims; "keep this version" keeps its true key
  certification (F-1, F-2). Run report adds ROTATE CHECK, TOKENS LOGGED and the shallow-draft line.

UPLOAD LIST (13 files):
CHANGELOG.md                       (2026.12.12 entry)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.17)
Framework_MockTestOrchestrate.md   (v1.17.0)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.16, Orchestrate v1.16.0 .. v1.16.4 entries moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.12)
blueprint_core.py                  (v2.19)
bootstrap.py                       (--worker-room, run report lines)
final_assembly.py                  (v1.34.0)

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then Stage-2: one TestCreate on
the bench request (CSIR NET Chemical Sciences, Organic Chemistry 01). Blocking: no wrong key, no new stop, rounds <= 12
per batch, every batch delivered. Measured: non-read tokens per batch <= R0.5c -3 %, ROTATE CHECK 0, Hard >= 4 of 20.
