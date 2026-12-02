# DEPLOY NOTES — release 2026.12.10 (R0.5b, GAP-2026-12-01-R05A-BENCH-R05B-PLAN rev 2) over release 2026.12.09
Deploy ONLY over release 2026.12.09 (production HEAD 404b42e). Upload EVERY file below in ONE commit, flat (no folders);
push main, then main:production. A partial upload fails bootstrap for every exam (MANIFEST.json / SPEC_MANIFEST.json /
SPEC_SECTIONS.json hash every engine and spec).
Before uploading: production must be exactly the 2026.12.09 bundle (`cat VERSION` -> 2026.12.09). If anything else
changed, stop — the bundle must be rebuilt on it.

Owner decisions (2026-12-01): OD-B-1 R0.5a bench closed; OD-B-2 best measured version; OD-B-3 option (b); OD-B-4;
OD-B-5; OD-B-6; OD-B-7; OD-B-8 / OD-B-9 work_unit_tokens 220,000. Standing: OD-R0-5 (lower anchor). No new deliverable,
hard stop, loop, review round, climb trigger or sub-agent. LEAN_AGENT_DEFS unchanged — no mtc-agents plugin rebuild, no
SKILL change. Writer and adjudicator briefs unchanged; the reviewer brief's count of ranked past questions reads "five,
six or seven" (was "five or seven"). The 2/3 win rule and its anchors are unchanged.

WHAT IT DOES (every exam):
- A question that settles below its slot is delivered as its BEST reviewed version: when an earlier clean version
  (key confirmed by >= 2 of 3, figures proven, no blocking finding named by 2) measured a higher level, it is restored
  (no new review; AMBER "delivered its earlier reviewed version"). A delivered level can only go up (B-2). Never for a
  member of a stimulus group (its shared stimulus may have changed).
- A version put back by R5b / B-2 is final: it is never rewritten again (B-8).
- A top-band ranking adds one past question at the next lower cut, so a missed Hard is MEASURED as Medium or Easy
  instead of resting on the reviewer's guess. The Hard win test is unchanged (B-1).
- No more "label too small" send-backs or "A-FIGLABELPX: DEGRADED" footer for a drawing (not a legacy raster) whose
  label size is recorded by the renderer and passes the label gate (B-3); a legacy raster is checked as before.
- The top-band complexity floor is advice only — still in the writer's packet, logged, never a send-back (B-4).
- Reviewers' packets say which printed label (I, II, …) belongs to which picture (B-5).
- A figure recorded by its bare file name is found in the session folder, so a redrawn figure is reviewed again; a
  paper already running keeps its reviews (its question binding is upgraded once) (B-6).
- Worker rotation room: work_unit_tokens 100,000 -> 220,000 (measured); the orchestrator must log worker=<W> on every
  jobs_start and replacing worker_start (B-7).
- Fixed (pre-existing, found by the release fuzz): an open key with a single-reviewer claim and no adjudicator round
  left raised an error in STEP A2.

UPLOAD LIST (15 files):
CHANGELOG.md                       (2026.12.10 entry)
DEPLOY_NOTES.md                    (this file)
Framework_MockTestCreate.md        (v8.15)
Framework_MockTestOrchestrate.md   (v1.16.3)
MANIFEST.json                      (regenerated)
SESSION_BUDGET.json                (work_unit_tokens 220,000; read_cap_tokens 365,000)
SHA256SUMS.txt                     (this bundle)
SPEC_HISTORY.md                    (Create v8.14 and Orchestrate v1.16.2 entries moved)
SPEC_MANIFEST.json                 (regenerated)
SPEC_SECTIONS.json                 (regenerated)
VERSION                            (2026.12.10)
blueprint_core.py                  (v2.17)
bootstrap.py                       (run report advice line)
figural_core.py                    (v5.99)
final_assembly.py                  (v1.33.0)

AFTER DEPLOY: reply "deployed"; Claude re-clones production and verifies byte-identity. Then run the R0.5b bench (GAP
rev 2 §8): TestCreate CSIR_NET_CHEMICAL_SCIENCES, Organic Chemistry (20 questions, Easy 0 / Medium 4 / Hard 16), with
the same evidence collection prompt as the R0.5a bench. Acceptance: figproof_at_assembly 0; figure rows without image 0;
Hard on Hard slots >= 4 of 16; keys unanimous >= 9 of 20 and D-KEY-WRONG 0; no delivered band below an earlier clean
version; no rewrite after a restore; A-FIGLABELPX AMBER 0 on native figures; review tokens and minutes <= R0.5a bench +
5 % (B-1 has its own +12 % reviewer limit); no worker above 700,000.
