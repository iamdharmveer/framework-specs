# DEPLOY NOTES — release 2026.12.26 R1.8 (every question checked against every past question's chemistry), over release 2026.12.25
Deploy ONLY over release 2026.12.25 (`cat VERSION` -> 2026.12.25, commit fa30446). Upload EVERY file below in ONE commit, flat;
push main, then main:production. VERSION becomes 2026.12.26.

What changes (new papers only; a paper started earlier keeps its frozen switches):
1. Every question is compared with EVERY past question in the exam's difficulty profile, not only the writing pool. A
   question that repeats a past question's chemistry (same starting material AND same answer, 3+ equal option
   structures, or all of a past question's structures) is sent back like a G-VARIANT-COPY copy (pre-review, then the bounded rung ladder).
2. A question that reuses a large past structure, or a variant too close to its source, is told ONCE (advice only).
3. A worker token total repeated after sub-agents returned is reported at once (USAGE STALE NOW).
Key rule, 3 reviewers, adjudication, the difficulty measurement, rendering and figure proofs are unchanged.

Orchestrate, DeliveryFooter, SKILL and plugin: unchanged.

UPLOAD LIST (13 files):
CHANGELOG.md
DEPLOY_NOTES.md
Framework_MockTestCreate.md        (v8.30)
MANIFEST.json                      (regenerated)
RULE_LEDGER.json                   (R1.8 proof for Framework_MockTestCreate.md)
SHA256SUMS.txt
SPEC_HISTORY.md                    (Create v8.29 entry; Appendix A v5.11 note)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.26)
blueprint_core.py                  (v2.29)
bootstrap.py                       (USAGE STALE NOW)
final_assembly.py                  (v1.46.0)

ROLLBACK: redeploy commit fa30446 (release 2026.12.25).

AFTER DEPLOY: reply "deployed"; then bench once on a bench copy: `TestCreate P1 --auto-continue` (a NEW paper, Organic
Chemistry 01, Easy 0 / Medium 4 / Hard 16), with CSIR_NET_CHEMICAL_SCIENCES_difficulty_profile.json in Project Files;
attach the run zip as before (include fw_run_timing.json and the batch state).

WHAT THE BENCH SHOULD SHOW: batch_state 'r15_flags' has C_PYQ_CHEM true; bv 'prereview_pyq' marks each question told
G-PYQ-REUSE (at most once each) and bv 'prereview_log' holds the advice text; no delivered question repeats a past
question's starting material and answer; any USAGE STALE NOW line appears at the jobs_start it concerns.
