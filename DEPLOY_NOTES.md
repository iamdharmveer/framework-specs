# DEPLOY NOTES — release 2026.12.11 (R0.5c, GAP-2026-12-02-R05B-BENCH rev 1) over release 2026.12.10
Deploy ONLY over release 2026.12.10 (production HEAD 571407f). Upload EVERY file below in ONE commit, flat (no folders);
push main, then main:production. A partial upload fails bootstrap for every exam (MANIFEST.json / SPEC_MANIFEST.json /
SPEC_SECTIONS.json hash every engine and spec).
Before uploading: production must be exactly the 2026.12.10 bundle (`cat VERSION` -> 2026.12.10). If anything else
changed, stop — the bundle must be rebuilt on it.

Scope: records, footer lines and logging. No new deliverable, hard stop, loop, review round, job, climb trigger or
sub-agent. No change to a question, gate, brief, BV_REVIEWERS, the 2/3 win rule, LEAN_AGENT_DEFS (no mtc-agents plugin
rebuild) or SKILL. A paper in progress resumes unchanged (an old record without the new fields reads as before).

WHAT IT DOES (every exam):
- A question delivered as an earlier version (B-2 best version or R5b) carries that version's OWN adjudicator ruling,
  claims and key certification. Before, the ruling of the text it replaced stayed on it: false "got no adjudicator
  verdict" lines (bench Q11) and a false "D-AMBIGUOUS (adjudicator confirmed)" disclosure (bench Q16) (D-1).
- After such a restore no new adjudicator job and no re-measure is started (no new review, as B-8 intends) (D-1).
- The R5b footer line says who confirmed the key and how many solvers reached it, e.g. "key confirmed by all three
  solvers; 3 of 3 solvers agree (R5b)" — before it always said "adjudicator; 2 of 3" (D-2).
- A version whose own adjudicator called it defective, or confirmed a reviewer's correctness report, is never chosen as
  the best version; the later clean text is delivered instead (D-7). R5b unchanged.
- The orchestrator logs a worker total only when the tool reported a new one; `--run-report` prints USAGE STALE when a
  total was repeated (D-3). The STEP A2 summary lists best-version restores apart from R5b (D-4). The paper-median RED
  line shows the digits of its shortfall (D-5).

UPLOAD LIST (13 files):
CHANGELOG.md                       (2026.12.11 entry)
DEPLOY_NOTES.md                    (this file)
Framework_DeliveryFooter.md        (v1.60.0)
Framework_MockTestCreate.md        (v8.16)
Framework_MockTestOrchestrate.md   (v1.16.4)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.15, Orchestrate v1.16.3, DeliveryFooter v1.59.0 entries moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.11)
blueprint_core.py                  (v2.18)
bootstrap.py                       (USAGE STALE line)

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. No bench is needed for this
release on its own (records and footer lines only, replayed on the R0.5b bench state); the next TestCreate (R1 bench)
checks it in passing: no claim_unverified / open finding taken from another question, R5b lines with the true solver
count, no USAGE STALE line.
