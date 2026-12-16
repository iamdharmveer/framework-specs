# DEPLOY NOTES — release 2026.12.27 R1.9 stage 1 (every band written from a real past question; bands placed by the exam's real share; false PYQ-copy reports dropped), over release 2026.12.26
Deploy ONLY over release 2026.12.26 (`cat VERSION` -> 2026.12.26, commit ff2310f). Upload EVERY file below in ONE commit, flat;
push main, then main:production. VERSION becomes 2026.12.27.

What changes (new papers only; a paper started earlier keeps its frozen switches):
1. Every band (Easy, Medium, Hard) is written FROM a real past question of its own band, as Hard already was.
2. On a new paper, each band moves to the slots whose subtopic's real past questions sit in that band most often on the
   exam's own ladder (counts per section, question-type floors and subject groups are kept).
3. A reviewer's "this is a copy of a past question" report that points at the question's OWN entry in its ranking list
   is ignored. Real copies are still blocked by G-VARIANT-COPY and G-PYQ-COPY.
4. A paper whose saved state proves it has no figure reads about 37,500 B less of the Create spec (figure-only sections).
Key rule, 3 reviewers, adjudication, the 2-of-3 quorum, the difficulty measurement, rendering and figure proofs are unchanged.

Orchestrate, DeliveryFooter, SKILL and plugin: unchanged.

UPLOAD LIST (13 files):
CHANGELOG.md
DEPLOY_NOTES.md
Framework_MockTestCreate.md        (v8.31)
MANIFEST.json                      (regenerated)
RULE_LEDGER.json                   (R1.9 proof for Framework_MockTestCreate.md)
SPEC_HISTORY.md                    (Create v8.30 entry; two superseded notes)
SPEC_MANIFEST.json                 (regenerated)
SHA256SUMS.txt
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.27)
blueprint_core.py                  (v2.30)
final_assembly.py                  (v1.47.0)
spec_sections.py                   (figure-only feature tags)

ROLLBACK: redeploy commit ff2310f (release 2026.12.26).

AFTER DEPLOY: reply "deployed"; then bench once on a bench copy: `TestCreate P1 --auto-continue` (a NEW paper, Organic
Chemistry 01, Easy 0 / Medium 4 / Hard 16), with CSIR_NET_CHEMICAL_SCIENCES_difficulty_profile.json and
CSIR_NET_CHEMICAL_SCIENCES_difficulty_ladder.json in Project Files; attach the run zip as before (include fw_run_timing.json
and the batch state).

WHAT THE BENCH SHOULD SHOW: batch_state 'r15_flags' has C_SELF_MATCH, C_VARIANT_EVERY_BAND and C_BAND_BY_SHARE true; the
session start prints "S3-12e: bands placed by the real share of each band per subtopic — N slot(s) moved"; Medium slots'
packets carry 'variant_source' where their subtopic or topic has a Medium writing-pool question, and their entries record
'variant_of'; no open D-PARAPHRASE finding names the question's own rank label.
