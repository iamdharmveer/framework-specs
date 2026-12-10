# DEPLOY NOTES — release 2026.12.18 (R1.3.3), over release 2026.12.17
Deploy ONLY over release 2026.12.17 (`cat VERSION` -> 2026.12.17). Upload EVERY file below in ONE commit, flat (the
workflow file goes to .github/workflows/); push main, then main:production. A partial upload fails bootstrap for every
exam. VERSION becomes 2026.12.18.

Scope: fewer tokens per Step 7 run with the same questions. No new deliverable, hard stop, unbounded loop, review round
or job type; no change to a gate's rule, the key rule, quorum, BV_MAX_ROUNDS, the rewrite ladder, difficulty
measurement, rendering, LEAN_AGENT_DEFS (no plugin rebuild) or STEP_CONTRACTS.json. Every engine change sits behind a
named C_* constant; False restores 2026.12.17. A paper in progress resumes unchanged.

WHAT IT DOES (every exam):
- A fresh worker is refused when the room line said REUSE / STANDBY (the R1.3.1 05:15 extra worker).
- Reviewer packets: counting rules only where something is counted; repeated ranking texts sent once (lossless).
- The worker's read leaves out reference text it can print on demand (gate checklist list, gate catalogue, glossary)
  and, on a resume, the session-start sections the engine already ran. Every writing rule is still served.
- The auditor writes the 65-item Layer-1 gate checklist itself (--layer1-report); the worker adds two judgment lines.
- Two history passages moved to SPEC_HISTORY.md, proven by the new rule ledger (0 rules lost).
- Figure re-reads are counted (measurement only — nothing is reused).

SKILL: unchanged.

UPLOAD LIST (21 files):
.github/workflows/validate.yml     (rule-ledger step)
CHANGELOG.md                       (2026.12.18 entry)
CLAUDE.md                          (FRAMEWORK COUNTS: SPEC_MANIFEST entries 64)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.22)
Framework_MockTestOrchestrate.md   (v1.22.0)
MANIFEST.json                      (regenerated)
RULE_LEDGER.json                   (new)
SESSION_BUDGET.json                (MockCreate / TestCreate read baseline lowered to 709,907)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Appendix B, v1.0-v3.9 summary, Create v8.21, Orchestrate v1.21.0 entries)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.18)
audit_canonical.py                 (v2.53)
audit_rule_ledger.py               (new)
audit_specs_ext.py                 (SPEC-READ-GROWTH counts on-demand text)
blueprint_core.py                  (v2.24)
bootstrap.py                       (T-1 guard, read scope, --show-section text, wave merge, figure-read line)
final_assembly.py                  (v1.38.0)
spec_sections.py                   (on-demand and resume cuts)

ROLLBACK: redeploy the 2026.12.17 commit.

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then run one TestCreate on the
R1.3.1 bench request (CSIR NET Chemical Sciences, Organic Chemistry 01, same band request, `--wide-waves` on the trigger)
with full token logs; the acceptance table of the plan (§6) decides.
