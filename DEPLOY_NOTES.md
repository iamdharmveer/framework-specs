# DEPLOY NOTES — release 2026.12.09 (R0.5a, GAP-2026-11-30-R0-BASELINE rev 3.1) over release 2026.12.08
Deploy ONLY over release 2026.12.08 (production HEAD 5fcc07a). Upload EVERY file below in ONE commit, flat (no folders);
push main, then main:production. A partial upload fails bootstrap for every exam (MANIFEST.json / SPEC_MANIFEST.json /
SPEC_SECTIONS.json hash every engine and spec).
Before uploading: production must be exactly the 2026.12.08 bundle (`cat VERSION` -> 2026.12.08). If anything else
changed, stop — the bundle must be rebuilt on it.

Owner decisions (2026-12-01): OD-R0-9 R0.5 split (this is R0.5a); OD-R0-10 label rule = the reviewer's own blind band
call inside the range its ranking allows; OD-R0-11 no re-depiction step in R0.5a (the inconclusive count is measured
first). No new deliverable, hard stop, loop, review round, climb trigger or sub-agent. Writer / reviewer / adjudicator
briefs, LEAN_AGENT_DEFS (no mtc-agents plugin rebuild), the 2/3 win rule, anchors, slot plans and the ladder are
unchanged. Nothing new is printed in the paper.

WHAT IT DOES (every exam):
- Figure checks read a scheme correctly: a stem molecule read back inside a reaction or among several structures now
  matches (T1). A read that does not prove a correct drawing gets ONE more fresh read; a real disagreement still goes
  to a redraw (rung 1); an unreadable figure keeps its drawing and is disclosed (AMBER figure_readback_inconclusive).
  The final figure gate re-checks stored reads with the fixed matcher (upgrade only).
- A question whose plan grants a figure is never reviewed without its image while it can be fixed: no figure_files ->
  sent back up to 3 times on its own count (T2). A figure file recorded relative to the working folder is found
  there; a missing one is named and recorded, never replaced by another file of the same name.
- `_switch` folders only when a reviewer returned nothing; every job folder has ASK_REASON.txt (T3).
- A figure profile measured on fewer than 5 past images no longer fails the paper; it is named in a WARN (T4).
- A question that misses its slot band is labelled from the reviewers' own blind band call when its ranking crosses a
  band cut (T7a). Label only — no climb, swap or footer reads it.
- Measurement (T5): `--run-report` prints pre-review first tries and gates, figure reads / re-reads, packet files
  missing, asks by reason, labels across a band cut, worker totals by event. Nothing decides on these numbers.

UPLOAD LIST (15 files):
CHANGELOG.md                       (2026.12.09 entry)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.14)
Framework_MockTestOrchestrate.md   (v1.16.2)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.13 entry moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.09)
audit_canonical.py                 (v2.50)
blueprint_core.py                  (v2.16)
bootstrap.py                       (run report T5 lines)
figural_vision.py                  (v5)
final_assembly.py                  (v1.32.0)

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then run the bench (GAP rev 2
§6.1, kinds 1 and 3): TestCreate CSIR_NET_CHEMICAL_SCIENCES, Organic Chemistry 01 (20 questions, Easy 0 / Medium 4 /
Hard 16) and one text-only exam (e.g. SSC CGL Tier 2). Share registry.json, answer_key.json, batch_state.json,
run_report.json (bootstrap --run-report) and fw_run_timing.json, plus the *_bv job folders as a zip.
Acceptance (GAP rev 3.1 §8, all must hold): figproof_at_assembly incidents 0; figure questions reviewed without their
image 0; Hard delivered on Hard slots >= 1 of 16; keys certified unanimous >= 9 of 20 and zero D-KEY-WRONG; questions
climbed for a figure reason <= R0; A-FIGPROFILE paper FAIL from thin profiles 0; tokens per role and minutes per batch
<= R0 + 5%; every T5 report line present.
