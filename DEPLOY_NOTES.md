# DEPLOY NOTES — release 2026.12.21 (GAP-2026-12-11-RPAR-HASH-IMAGES), over release 2026.12.20
Deploy ONLY over release 2026.12.20 (`cat VERSION` -> 2026.12.20, commit 8927fba). Upload EVERY file below in ONE
commit, flat; push main, then main:production. A partial upload fails bootstrap for every exam. VERSION becomes
2026.12.21.

Scope: LAW-HASH-1 ONE-HASH-PRODUCER. A figure question repaired at STEP A3 (G-RENDER-PARITY insertion) was bound to a
hash without its picture, so the paper locked at S13-1.2 (HS:INFRA) or at a later STEP A3 ("edited outside the
ladder"). STEP A3 now hashes the repaired block with its pictures through audit_canonical's one pipeline, checks the
binding before saving (BIND-VERIFY), and heals once, on proof (H1-H6), a record the old code already wrote. No new
review round, job type, gate rule or key rule; no change to rendering, difficulty, the ladder, LEAN_AGENT_DEFS (no
plugin rebuild) or STEP_CONTRACTS.json. Switches C_BIND_VERIFY / C_HASH_HEAL: False restores 2026.12.20.

WHAT IT DOES (every exam):
- Figure questions repaired at STEP A3 bind to the auditor's own hash; S13-1.2 passes.
- A paper already stuck (S13-1.2 HS:INFRA, or STEP A3 refusing "edited outside the ladder") resumes on `continue`:
  one chat line `FRAMEWORK NOTE: Qn review binding re-hashed with its pictures (HASH-HEAL) ...`, no re-review.
- Text-only questions: hashes identical to 2026.12.20.

SKILL: unchanged (no re-upload).

UPLOAD LIST (13 files):
CHANGELOG.md                       (2026.12.21 entry)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.25)
LAW_REGISTRY.json                  (NEW LAW-HASH-1; LAW-BC-7, REVIEW-COVERAGE-LAW, LAW-PRINT-1 amended)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.24 entry)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.21)
audit_canonical.py                 (v2.54)
audit_sync.py                      (HASH-SYNC)
final_assembly.py                  (v1.41.0)

ROLLBACK: redeploy commit 8927fba (release 2026.12.20).

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then in the parked
CSIR_NET_CHEMICAL_SCIENCES chat type `continue`. Expected: S13-1.2 prints the FRAMEWORK NOTE for Q14 and the paper
reaches PAPER_DELIVERED with no question rewritten or re-reviewed.
