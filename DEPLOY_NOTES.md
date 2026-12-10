# DEPLOY NOTES — release 2026.12.19 (R1.4 part 1), over release 2026.12.18
Deploy ONLY over release 2026.12.18 (`cat VERSION` -> 2026.12.18). Upload EVERY file below in ONE commit, flat; push main,
then main:production. A partial upload fails bootstrap for every exam. VERSION becomes 2026.12.19.

Scope: GAP-2026-12-09-R1.4 rev 2, every gap except G-01 (two batches side by side — R1.4 part 2) and G-05 (spec rules
only — R1.4 part 3). Same questions: no change to a gate's rule, quorum, BV_MAX_ROUNDS, the ladder's rungs, difficulty
measurement, rendering or images. Every engine change sits behind a named C_* constant; False restores 2026.12.18. A
paper in progress resumes with its stored budget (LAW-RESUME-AUTO).

WHAT IT DOES (every exam):
- G-02 a certain rewrite no longer waits a round for an agreed-key adjudication (the old text is adjudicated beside the
  new text's review; a defective verdict -> old version never delivered, next rewrite rung-free).
- G-03 review waves of up to 8 (P-0 probe 2026-12-09: 8 lean sub-agents in one message accepted); job sizes unchanged.
- G-04 agreed-key adjudications on a 1-in-3 sample with a kill-switch (OD-3); ADJ SAMPLE line; registry statistics.
- G-06 compact packets (-9 %). G-08 S10-2b left out of the read when the plan has no multi-part stem.
- G-09 answer keys no longer guessable by block (never three identical keys in a row); new auditor gate
  A-KPAT-STRUCT (block share = FAIL; a period repeat alone = advisory WARN, because review re-keys can make one).
- G-10 render parity reads options printed two to a line; P5 INFO; every gate reading stored.
- G-11 footer: PRECHECK / CHECK codes, single-reviewer INFO line. G-12 self-paraphrase findings dropped.
- G-13 --round-close, worker_turn logging, switches printed. G-14 batch time target 38. G-15 project-cap warning.
- G-07 (quiet worker output) is built and shipped OFF (C_WORKER_QUIET / C_SETUP_QUIET) — see AFTER DEPLOY step 3.

PLUGIN (part of this release): install or update the mtc-agents plugin to 2026.12.19 (mtc-agents-2026.12.19.zip) in
every project BEFORE running TestCreate. Agent text is unchanged; the descriptions now end "(mtc-agents 2026.12.19)".
The orchestrator records `--lean-agents yes --agents-version 2026.12.19`; an older or missing version prints
`MTC-AGENTS (AMBER)` and the run uses the slower general-purpose jobs (never a stop). Later R1.4 parts keep plugin
2026.12.19 (bootstrap.LEAN_AGENTS_VERSION) — no reinstall.

SKILL: unchanged.

UPLOAD LIST (16 files):
CHANGELOG.md                       (2026.12.19 entry)
DEPLOY_NOTES.md                    (this file)
Framework_DeliveryFooter.md        (v1.61.0)
Framework_MockTestCreate.md        (v8.23)
Framework_MockTestOrchestrate.md   (v1.23.0)
LAW_REGISTRY.json                  (LAW-ORG-7, LAW-BC-2, LAW-BC-4, LAW-BV-9, LAW-RESUME-AUTO amended)
MANIFEST.json                      (regenerated)
SESSION_BUDGET.json                (parallel_jobs_max 8, parallel_jobs_floor 6, batch_minutes_target 38, project_cap_bytes,
                                    MockCreate / TestCreate read baseline 715,793)
SHA256SUMS.txt                     (this bundle)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.19)
audit_canonical.py                 (v2.54)
blueprint_core.py                  (v2.25)
bootstrap.py                       (round close, switches, wave plan, agents version, feature cuts, setup quiet)
final_assembly.py                  (v1.39.0)
spec_sections.py                   (multipart / math feature cuts)

ROLLBACK: redeploy the 2026.12.18 commit (980de99).

AFTER DEPLOY:
1. Reply "deployed"; Claude re-clones production and verifies byte-identity against SHA256SUMS.txt.
2. Acceptance bench (GAP §"Acceptance bench"): `TestCreate P1 --auto-continue` on CSIR NET Chemical Sciences, Organic
   Chemistry 01, same band request, plugin 2026.12.19 installed (a run on the fallback does not count). Attach the new
   registry and DATA zip in the CHAT (not the Project — G-15). Part 1 alone is expected near the GAP's "G-02 + G-03 +
   small changes" rows; the full -34 % to -44 % needs part 2 (G-01).
3. G-07: the bench's `WORKER GROWTH by turn` run-report line is the P-0 measurement. Turn C_WORKER_QUIET
   (final_assembly) and C_SETUP_QUIET (bootstrap) to True in the next release only if it shows the setup / STEP A2
   turns as the growth.
4. G-14: set batch_minutes_target from that bench (median batch minutes x 1.25) and record the run in CHANGELOG.

P-0 RESULTS (recorded here as the GAP asks):
- Probe 1 (8-job wave): 2026-12-09 15:59 IST — ONE message started 8 mtc-agents:mtc-reviewer sub-agents: ACCEPTED, 8 of
  8 returned, result files written within 0.38 s of each other (3.2-4.1 s each). C_WAVE8 ON, parallel_jobs_max 8.
- Probe 2 (worker context by turn): needs the bench above (worker_turn logging ships in this release).
- Probe 3 (render parity readings): the stored send-backs of R1.3.3 (bv.prereview_log) show the trigger — options
  printed two to a line; the delivered paper's readings all pass. Fixed in rpar_segments (fixtures in _r14_self_test).
- Probe 4 (served bytes): MockCreate / TestCreate FINAL read 715,793 B at this release (spec_sections report).
