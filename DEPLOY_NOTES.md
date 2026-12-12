# DEPLOY NOTES — release 2026.12.23 R1.5c (safe scope), over release 2026.12.22
Deploy ONLY over release 2026.12.22 (`cat VERSION` -> 2026.12.22, commit 448474e). Upload EVERY file below in ONE
commit, flat; push main, then main:production. VERSION becomes 2026.12.23.

Scope (owner decision 2026-12-12, safe R1.5c): the room estimate no longer counts a logged worker turn twice (a phantom
60-130 k that can start the standby or a fresh worker early — latent since R1.5b); new papers freeze the new switch
C_ADJ_GROUP8 ON (up to 8 disputed
questions per adjudicator job instead of 4); a worker_turn line with no token total takes the total of the event logged
right after it. A paper started on 2026.12.22 or earlier keeps its frozen switches until delivered. No new HARD STOP; no
new loop; key rule, 2-of-3 quorum, ladder, difficulty measurement, rendering and figure proofs unchanged. Expected effect
on an R1.5b-like run: time unchanged, tokens 0 to -40 k. Not included (they would lower difficulty, weaken key checking,
or risk a fresh worker): G-16 pre-rank, tail adjudication, standby drafting batch 1, G-17; G-19 REPAIR stays ON.

SKILL, plugin (LEAN_AGENT_DEFS), Framework_MockTestOrchestrate.md and Framework_DeliveryFooter.md: unchanged.

UPLOAD LIST (13 files):
CHANGELOG.md                       (2026.12.23 entry)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.27)
LAW_REGISTRY.json                  (LAW-BC-4 amended)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.26 entry)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.23)
blueprint_core.py                  (v2.26)
bootstrap.py                       (room estimate fix, turn_backfill)
final_assembly.py                  (v1.43.0)

ROLLBACK: redeploy commit 448474e (release 2026.12.22).

AFTER DEPLOY:
1. Reply "deployed"; Claude re-clones production and verifies byte identity.
2. Bench on a bench copy of the CSIR project, twice: `TestCreate P1 --auto-continue` (a NEW paper: Organic Chemistry 01,
   Easy 0 / Medium 4 / Hard 16).
3. Attach one zip per run as before (batch_state, answer_key, worker_report, fw_run_timing.json, registries, docx,
   bv_returned.txt, job folders flattened, /home/claude/fw_early/ if any, and the --run-report output).

WHAT THE BENCH SHOULD SHOW: a round with 5-8 disputes runs ONE `g1_adj` job;
worker_turn lines followed by a jobs_start / delivered / final_assembly carrying a total show `backfilled`; keys 20/20
certified; delivered Hard >= 1.
