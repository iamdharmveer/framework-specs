# DEPLOY NOTES — release 2026.12.15 (R1.3, R1.3-TOKEN-SPEED-PLAN) over release 2026.12.14
Deploy ONLY over release 2026.12.14 (production HEAD afd7f02; `cat VERSION` -> 2026.12.14). Upload EVERY file below in
ONE commit, flat (no folders); push main, then main:production. A partial upload fails bootstrap for every exam.

Scope: waiting time and token logging only. Every question decision (key, adjudication, rewrite, band, delivery) is
exactly as 2026.12.14 makes it — proven step by step on 21,800 simulated question lives. No new deliverable, hard
stop, loop, review round or job type; no change to a hard gate, the key rule, quorum, the Hard certification rule
(B-1), BV_MAX_ROUNDS, the rewrite ladder, difficulty measurement, rendering, LEAN_AGENT_DEFS (no plugin rebuild),
SESSION_BUDGET.json, STEP_CONTRACTS.json or SKILL. A paper in progress resumes unchanged.

WHAT IT DOES (every exam):
- jobs_start prints the warm-standby test itself (O2-10): when the next batch will need a fresh worker, its read
  starts while this batch is still being reviewed (about 2 min less per paper). Never for Final Assembly, never in
  DIRECT MODE, never twice in a batch.
- `--jobs <n>` on jobs_start lets the log name any missing job token total, and how to add it late.
- S3-12f (format-to-band pairing) records what it did in batch_state (diagnostics only; never changes the plan).
- T1 "adjudicate on the delivered text" (owner Q2-B) is included but SWITCHED OFF
  (blueprint_core C_ADJ_DEFER_TO_DELIVERED = False): the final audit found cases where it would lower a band or deliver
  a key without its adjudication, which your rule forbids. It stays off until a bench measures it (R1.4).

UPLOAD LIST (12 files):
CHANGELOG.md                       (2026.12.15 entry)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.20)
Framework_MockTestOrchestrate.md   (v1.20.0)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.19 and Orchestrate v1.19.0 entries moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.15)
blueprint_core.py                  (v2.22)
bootstrap.py                       (--jobs, standby test, TOKENS line, ADJUDICATION DEFERRED line)

ROLLBACK: redeploy afd7f02 (the engine already decides as 2026.12.14).

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then run one TestCreate on
the R1.2 bench request (CSIR NET Chemical Sciences, Organic Chemistry 01, same band request) with full token logs,
so the time saved and the unchanged difficulty can be measured against the R1.2 bench, and (for R1.4) how often an
adjudicator rejects an agreed key.
