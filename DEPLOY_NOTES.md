# DEPLOY NOTES — release 2026.12.25 R1.7 (early drafting, Medium settle, variants on every Hard slot), over release 2026.12.24
Deploy ONLY over release 2026.12.24 (`cat VERSION` -> 2026.12.24, commit a85d1b3). Upload EVERY file below in ONE commit, flat;
push main, then main:production. VERSION becomes 2026.12.25.

What changes (new papers only; a paper started earlier keeps its frozen switches):
1. Batch-2 early drafting now starts: when the standby's token total was not logged, the check asks for it once.
2. A Medium slot whose only problem is its level settles at once (no rewrite): in 7 benches such rewrites never lifted one.
3. Every Hard slot that has a past question uses it: a first draft that ignored it is asked once; a level rewrite of a
   Hard slot is written from the NEXT past question, not the same one.
Key rule, 3 reviewers, adjudication, the copy gate and the difficulty measurement are unchanged.

SKILL, plugin, Framework_DeliveryFooter.md: unchanged.

UPLOAD LIST (13 files):
CHANGELOG.md
DEPLOY_NOTES.md
Framework_MockTestCreate.md        (v8.29)
Framework_MockTestOrchestrate.md   (v1.26.0)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt
SPEC_HISTORY.md                    (Create v8.28 and Orchestrate v1.25.0 entries)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.25)
blueprint_core.py                  (v2.28)
bootstrap.py                       (early-write token ask)
final_assembly.py                  (v1.45.0)

ROLLBACK: redeploy commit a85d1b3 (release 2026.12.24).

AFTER DEPLOY: reply "deployed"; then bench twice on a bench copy: `TestCreate P1 --auto-continue` (a NEW paper,
Organic Chemistry 01, Easy 0 / Medium 4 / Hard 16); attach one zip per run as before (include fw_run_timing.json).

WHAT THE BENCH SHOULD SHOW: timing events `early_write_start` / `early_write_end` for batch 2 and a STANDBY_READY
worker_turn with a standby total; Medium slots settled at rung 0 (no Medium rewrite); every Hard slot with a source has
`variant_of`, or bv `variant_offer` after one PRE-REVIEW G-VARIANT-MISSING; Hard level rewrites name a different
`variant_source` from the first draft's.
