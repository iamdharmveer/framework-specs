# DEPLOY NOTES — release 2026.12.28 (table-cell pictures counted the same way on every run), over commit 4f2604f
Deploy ONLY over commit 4f2604f (`cat VERSION` -> 2026.12.26; the rollback to release 2026.12.26). Upload EVERY file below in
ONE commit, flat; push main, then main:production. VERSION becomes 2026.12.28.

What changes: audit_canonical.block_image_paras de-duplicates on the paragraph element, not on its id(). Pictures inside
table cells (match tables) are no longer skipped at random, so STEP A3 stops refusing unchanged questions.
Every Framework_*.md, SKILL and plugin: unchanged.

UPLOAD LIST (7 files):
CHANGELOG.md
DEPLOY_NOTES.md
MANIFEST.json                      (regenerated)
SHA256SUMS.txt
SPEC_MANIFEST.json                 (regenerated)
VERSION                            (2026.12.28)
audit_canonical.py                 (v2.55)

ROLLBACK: redeploy commit 4f2604f.

AFTER DEPLOY: in the M13 chat reply "deployed".
