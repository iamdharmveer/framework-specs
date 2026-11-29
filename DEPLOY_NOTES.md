# DEPLOY NOTES — release 2026.12.08 (GAP-2026-11-28-RELEASE1-PART2 rev 2) over release 2026.12.07
Deploy ONLY over release 2026.12.07 (production HEAD 27e3eae). Upload EVERY file below in ONE commit, flat (no folders);
push main, then main:production. A partial upload fails bootstrap for every exam (MANIFEST.json / SPEC_MANIFEST.json /
SPEC_SECTIONS.json hash every engine and spec).
Before uploading: production must be exactly the 2026.12.07 bundle (`cat VERSION` -> 2026.12.07). If anything else
changed, stop — the bundle must be rebuilt on it.

WHAT IT DOES (no new deliverable, stop, loop, review round or sub-agent; nothing new is printed in the paper):
- A corrected answer key now updates every stored copy of the answer (K1), so the final audit and the next mocks'
  repeat guard check the real answer.
- A debatable answer (one that holds only by a product ratio) is caught: writers record the named rule that decides a
  selectivity question; reviewers' doubts reach the adjudicator; such a question is fixed or replaced, never re-keyed (K2).
- An open reviewer finding names its code in the chat footer and in the registry (K3).
- Reaction-scheme figures can now pass their proof: checked molecule by molecule (K4).
- The handoff's first line says SHIP or SHIP-WITH-DISCLOSURES with the questions to check; the paper stays clean,
  guarded by the auditor's A-PAPER-CLEAN warning (K5, LAW-PRINT-2).
- Step 5: a statement list printed as one paragraph is read as stem, not as an extra option (K6).

UPLOAD LIST (17 files):
CHANGELOG.md                       (2026.12.08 entry)
DEPLOY_NOTES.md                    (this file)
Framework_DeliveryFooter.md        (v1.59.0)
Framework_MockTestCreate.md        (v8.13)
LAW_REGISTRY.json                  (NEW LAW-PRINT-2)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.12 entry moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.08)
analyse_engine.py                  (v1.10)
audit_canonical.py                 (v2.49)
blueprint_core.py                  (v2.15)
figural_vision.py                  (v4)
final_assembly.py                  (v1.31.0)
handshake_audit.py                 (H-OPENF, H-PCLEAN)

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then run the bench:
TestCreate CSIR_NET_CHEMICAL_SCIENCES, Organic Chemistry 01, and share registry.json, run_report.json
(bootstrap --run-report) and fw_run_timing.json. Acceptance includes Hard delivered >= 6 of 28.
