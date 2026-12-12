# DEPLOY NOTES — release 2026.12.22 R1.5b (GAP-2026-12-11 R1.5b/R1.5c rev 3), over release 2026.12.21
Deploy ONLY over release 2026.12.21 (`cat VERSION` -> 2026.12.21, commit 1e0c74c). Upload EVERY file below in ONE
commit, flat; push main, then main:production. A partial upload fails bootstrap for every exam. VERSION becomes
2026.12.22.

Scope: Step 7 (MockCreate / TestCreate) faster with fewer review tokens; difficulty and correctness the same or better.
Six changes, each behind its own switch, FROZEN PER PAPER in batch_state['r15_flags'] (written at Create S3-16 for a new
paper). A paper started on 2026.12.21 or earlier has no record and finishes on the 2026.12.21 rules.
- G-11 EARLY-WRITE: a READY standby drafts the next batch while the current batch is reviewed (own folder
  /home/claude/fw_early/; no paper file, no spec block; every paper-writing command refuses in that mode).
- G-12 ADJ-WITH-REWRITE: an agreed key whose text must be rewritten anyway is adjudicated in the round that reviews the
  rewrite (q<n>_v<sha8>_adj), on the old version's own record and a proved snapshot of its own figures.
- G-13 SETTLE-OR-REVERT: no REPLACE / rung-3 text while a clean earlier version exists; the best clean version is
  delivered (R1.5a replay: delivered blocking findings 21 -> 5; band counts unchanged).
- G-14 JOB-PACK: one reviewer job per reviewer per round up to 10 questions; adjudicators never shrink or split it.
- G-15: paper gate SHORT (disclosure line only), hard_missed computed, paper rule on uncensored placements; a worker_turn
  timing event after every worker turn; the timing log is written under a lock.
- G-19 REPAIR: one rung-free repair of a rung-1 text that measured above every clean version but has a named defect.
No new HARD STOP; no unbounded loop; no change to the key rule, the 2-of-3 quorum, B-1, the difficulty measurement,
rendering, render parity, figure proofs, dedup, STEP A3 binding, LEAN_AGENT_DEFS (no plugin rebuild) or STEP_CONTRACTS.

SKILL: unchanged (no re-upload).

UPLOAD LIST (15 files):
CHANGELOG.md                       (2026.12.22 entry)
DEPLOY_NOTES.md                    (this file)
Framework_DeliveryFooter.md        (v1.62.0)
Framework_MockTestCreate.md        (v8.26)
Framework_MockTestOrchestrate.md   (v1.25.0)
LAW_REGISTRY.json                  (LAW-BC-2, LAW-BC-4 amended)
MANIFEST.json                      (regenerated)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.25, Orchestrate v1.24.0, DeliveryFooter v1.60.0 entries)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.22)
blueprint_core.py                  (v2.25)
bootstrap.py                       (EARLY-WRITE commands, worker_turn report, timing-log lock)
final_assembly.py                  (v1.42.0)

ROLLBACK: redeploy commit 1e0c74c (release 2026.12.21). Per switch: set the constant False in blueprint_core.py (new
papers only; a paper in progress keeps its frozen flags).

AFTER DEPLOY:
1. Reply "deployed"; Claude re-clones production and verifies byte identity.
2. Bench on a bench copy of the CSIR project (the real registry is never advanced by a bench), twice:
   `TestCreate P1 --auto-continue` (blueprint Organic Chemistry 01, Easy 0 / Medium 4 / Hard 16).
3. Attach one zip per run: batch_state, answer_key, worker_report, fw_run_timing.json, the registries, the delivered
   docx, bv_returned.txt, every job folder flattened as b<batch>_r<round>_<job>_<file>, /home/claude/fw_early/ (if any)
   and the --run-report output. Name: R1.5b_RA_run<k>_<date>.zip.

WHAT THE BENCH MUST PRINT (each run):
- Orchestrator: `EARLY-WRITE: START b2` once batch 1 is in review and the standby is READY, then the standby's
  `EARLY DRAFTS READY b2 <n> of 10`; batch 2's message carries `EARLY DRAFTS ON DISK:`.
  (Needs the orchestrator's tool to message the standby IN THE BACKGROUND. If it cannot, EARLY-WRITE is not used and
  batch 2 is written as today — the time saving of G-11 is then lost; report it.)
- Worker STEP A2: `JOBS <b>/<r>: reviewer jobs 3, ...` on every 10-question round.
- Rounds per batch: expected <= 6 (the engine cap stays 12); no `q<n>_adj`-only round while a rewrite of the same question is open (G-12).
- Footer: `DIFFICULTY SHORT (AMBER): ...` when the count rule fails (expected on this request); `Hard target missed: <n>`.
- --run-report: `TOKENS LOGGED: ... worker turns N of N ... — COMPLETE` and a `WORKER GROWTH by turn:` line.
- Gate (two-run mean): wall time <= 60.0 min, total tokens <= 2.63 M; rows 1-6 and 9-13 on each run.
