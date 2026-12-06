# DEPLOY NOTES — release 2026.12.14 (R1.2, GAP-2026-12-05-R1.2-PLAN rev 2) over release 2026.12.13
Deploy ONLY over release 2026.12.13 (production HEAD cffe61f; `cat VERSION` -> 2026.12.13). Upload EVERY file below in
ONE commit, flat (no folders); push main, then main:production. A partial upload fails bootstrap for every exam.

Scope: the rewrite ladder, adjudication triggers, the STEP A2 job hand-out, an author-side pre-check, difficulty
labels, how formats are planned for each band, the writer's examples, the answer-key budget and one WARN-only audit
line. No new deliverable, hard stop, loop, review round or job type; no change to a hard gate, the key rule, the Hard
certification rule (B-1, ⌈⅔n⌉), BV_MAX_ROUNDS, rendering, LEAN_AGENT_DEFS (no plugin rebuild), SESSION_BUDGET.json,
STEP_CONTRACTS.json or SKILL. Every change sits behind a named constant that restores 2026.12.13 behaviour. A paper in
progress resumes unchanged (frozen plans are never re-paired; new fields are optional).

WHAT IT DOES (every exam):
- A question whose only open problem is its level settles after its first rewrite, in every band; the best measured
  version of the two is delivered (OD-1). Key, figure and correctness problems keep every rung.
- No adjudicator is paid when the only trigger is an assumption the question itself prints — proved by the solver's
  quote being found in the question and naming what the assumption is about (OD-2). Every other trigger is unchanged.
- A round the orchestrator never started is handed out again without spending its reprints (bounded at 4), so a round
  is no longer lost (R1 and R1.1 each lost one).
- The writer can check each question with STEP A2's own gate functions right after writing it (bounded at 2 runs).
- Two lower anchors decide an Easy / Medium label; a split leaves it to the reviewer's own band call.
- The new question is shown to rankers in exactly the past questions' template.
- A harder-than-the-exam paper plans the formats the exam's hard questions use (targets request-weighted at the
  blueprint, OD-13), and Hard slots get the Hard-typical formats (S3-12f pairing); the writer's examples match the
  slot's band AND format. Nothing changes when the exam's own measured mix was chosen.
- The answer-key budget avoids repeating key cycles (2,4,1,3,2,4,1,3,…) without touching option balance.
- A-AXIS2 reads chemistry papers on the formats the text measure can show (OD-10).
- The run report says whether its token total is complete.

UPLOAD LIST (16 files):
CHANGELOG.md                       (2026.12.14 entry)
DEPLOY_NOTES.md                    (this file)
Framework_Blueprint.md             (v1.67.0)
Framework_MockTestCreate.md        (v8.19)
Framework_MockTestOrchestrate.md   (v1.19.0)
Framework_ScopedBlueprint.md       (v1.18.0)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Blueprint v1.65.0-v1.66.1, ScopedBlueprint v1.15.0-v1.17.0, Create v8.18,
                                    Orchestrate v1.18.0 entries and Create rationale moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.14)
audit_canonical.py                 (v2.51)
blueprint_core.py                  (v2.21)
bootstrap.py                       (TOKENS LOGGED verdict)
final_assembly.py                  (v1.36.0)

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then, per the plan (§3.9, §6):
(1) the OD-15 pre-bench re-rank of R1.1's 20 stored questions (display check, ~0.25 M tokens once):
`final_assembly.od15_rerank_jobs(EXAM, N)` writes the jobs (start each as a fresh reviewer with its JOB_BRIEF.txt),
`final_assembly.od15_rerank_report(EXAM, N)` gives the verdict; (2) a MockBlueprint
refresh for the bench exam so format_band_table and the request-weighted targets are written (a blueprint made before
this release keeps today's targets and S3-12f pairs from the ladder); (3) two TestCreate runs on the same request
(CSIR NET Chemical Sciences, Organic Chemistry 01) and one regression run on a figure-free exam, with full token logs.
