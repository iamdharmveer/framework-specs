# DEPLOY NOTES — release 2026.12.24 R1.6 (PYQ variants for Hard slots), over release 2026.12.23
Deploy ONLY over release 2026.12.23 (`cat VERSION` -> 2026.12.23, commit 260bc24). Upload EVERY file below in ONE commit, flat; push
main, then main:production. VERSION becomes 2026.12.24.

What changes (new papers only; a paper started earlier keeps its frozen switches): each Hard slot is written as a
VARIANT of one real past Hard question of its subtopic (or topic) — same reasoning chain and complexity, new substance,
own stem and options. A question that reuses a past question's structures or options is sent back before review, then
rewritten from a new source; only a writer that copies at every rung ends with the copy disclosed (AMBER) in the footer. Key rule, 3 reviewers, adjudication and the difficulty measurement are unchanged.

SKILL, plugin, bootstrap.py, Framework_MockTestOrchestrate.md, Framework_DeliveryFooter.md: unchanged.

UPLOAD LIST (11 files):
CHANGELOG.md
DEPLOY_NOTES.md
Framework_MockTestCreate.md        (v8.28)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt
SPEC_HISTORY.md                    (Create v8.27 entry)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.24)
blueprint_core.py                  (v2.27)
final_assembly.py                  (v1.44.0)

ROLLBACK: redeploy commit 260bc24 (release 2026.12.23).

AFTER DEPLOY: reply "deployed"; then bench twice on a bench copy: `TestCreate P1 --auto-continue` (a NEW paper,
Organic Chemistry 01, Easy 0 / Medium 4 / Hard 16); attach one zip per run as before.

WHAT THE BENCH SHOULD SHOW: Hard-slot packets with `variant_source`; delivered concept_map entries with `variant_of`;
no G-VARIANT-COPY finding on a delivered question; keys 20/20 certified. Measure: first-draft Hard count (was 0-1 per
run), rounds per batch (was 8-10), delivered Hard (was 1).
