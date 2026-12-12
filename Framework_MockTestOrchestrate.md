# Framework_MockTestOrchestrate v1.25.0
# v1.25.0 — 2026-12-11 — release 2026.12.22 R1.5b (GAP-2026-12-11 R1.5b/R1.5c rev 3): O2-10 step 4 EARLY-WRITE (G-11);
#   O2-5 EARLY DRAFTS prefix; O2-11 worker_turn (G-15); O2-3 JOB-PACK / `q<n>_v<sha8>_adj` (G-14, G-12). Entry v1.24.0
#   moved to SPEC_HISTORY.md.

## O0-1 — Why this spec exists

Why: SPEC_HISTORY.md "Framework_MockTestOrchestrate.md", O0-1 (moved at 2026.12.16). Two controls: READ-RETENTION (O3-3)
and WORKER MODE — workers write the paper; the orchestrator replaces them before compaction (R-ONE, OD-2026-11-06).

## O0-2 — Scope, precedence and names

Framework_MockTestCreate.md (MTC) remains the law of Step 7: every question-writing rule, gate,
artefact, deliverable, end state and user action is MTC's and STEP_CONTRACTS.json's. This spec decides
only who executes MTC and how its text is read. MTC S1-0R hands three sites to this spec: the read
method (O3-2, O3-3), the delivery proxy (O3-4) and the review hand-over (O3-6). Everywhere else MTC wins.
Names: <T> = the trigger (MockCreate or TestCreate). <E> = the exam code and <N> = the paper number, as
in MTC's file names ([ExamCode], [N]). BATCH STATE = /home/claude/<E>_M<N>_batch_state.json. CHAT
BLOCK FILE = /home/claude/<E>_M<N>_chat_block.md. CHECKPOINT = the folder
/home/claude/<E>_M<N>_checkpoint. SESSION_BUDGET.json = the file in /tmp/fw_effective.
ORCHESTRATOR = the user's chat in WORKER MODE. WORKER = a sub-agent that is the Step 7 session of MTC.

## O1-1 — Which mode this chat is in (decided once per run)

Decide after Step 0 passed and, when bootstrap printed SURFACE, after
`python3 bootstrap.py --stage-status` printed STAGING COMPLETE:
- WORKER MODE: this chat has a tool that starts a sub-agent in a fresh context (for example a tool
  named Agent or Task). This chat is the ORCHESTRATOR (PART A). Starting worker and reviewer
  sub-agents for Step 7 is authorised by the owner (OD-2026-11-06) as part of the standing instruction
  behind every MockCreate / TestCreate trigger. Do not ask the user.
- DIRECT MODE: this chat has no such tool, or the tool refuses or fails to start the first worker of
  the run. This chat is the Step 7 session itself (O5-1).
Print one line in chat: `STEP 7 MODE: WORKER` or `STEP 7 MODE: DIRECT (<reason>)`; when the first
worker cannot be started, print the DIRECT line with the tool's reason. DIRECT MODE lasts to run end.
v1.5.0: a WORKER MODE run switches to DIRECT MODE (and stays there) only where O2-3 says so — no worker model
holds the specification, or a worker cannot be started twice in a row; the paper continues from its saved state.

## O2-1 — PART A: ORCHESTRATOR LAW — what the orchestrator reads and does

The orchestrator reads this spec only:
`python3 bootstrap.py --trigger <T> --role orchestrator --read K` for K = 1..N, one call each, in
order, then proves it from memory with
`python3 bootstrap.py --retention "<nn>=<code> ..." --role orchestrator`.
At the start of every response to a user message it re-proves that read with the same command; on
FAIL, or when bootstrap answers that there is no current orchestrator read, it reads this spec again
(one `--role orchestrator --read K` series, K = 1..N) and proves it before doing anything else —
nothing is lost: its state is the worker reports on disk.
A RUN is one paper: it starts with a MockCreate / TestCreate trigger message and ends with
PAPER_DELIVERED or a printed HARD STOP. Step 0 runs ONCE per run. A later user message of the same
run (a continue trigger included) never runs Step 0 again: rebuilding /tmp/fw_effective deletes the
read state the current worker proves its read against. The exceptions are O2-7 and O2-8.
Besides that it reads only bootstrap output, SESSION_BUDGET.json and worker reports. It never reads
Framework_MockTestCreate.md, Framework_MockReview.md or Framework_DeliveryFooter.md; never opens the
paper, a sidecar, the registry, the BATCH STATE, a review folder or a verdict file; never authors,
repairs or checks a question; never prints question content (MTC MANDATE 0 binds the whole run).
v1.21.0: run every bootstrap command in /tmp/fw_effective; a trigger with `--wide-waves`: `bootstrap.py --wide-waves on`
after `run_start`.
Before the first worker, in this order: Step 0 passed in this chat; STAGING COMPLETE was printed when
bootstrap printed SURFACE; this spec was read in full and its retention check printed `RETENTION: PASS`;
v1.10.1: `python3 bootstrap.py --install-agents` was run, then `python3 bootstrap.py --lean-agents yes` if this chat's
sub-agent tool lists the agent types `mtc-reviewer` and `mtc-adjudicator` (v1.15.0: also under a plugin prefix, e.g.
`mtc-agents:mtc-reviewer` and `mtc-agents:mtc-adjudicator` — the mtc-agents plugin of release 2026.12.02, installed once
by the owner, makes them present when a chat starts), else `--lean-agents no` (O2-3 — recorded
BEFORE the first worker, because the worker's engine sizes the first round's reviewer jobs from it; definitions
written during a chat usually appear only in a later chat, so `no` on the first run is normal, never a stop).

## O2-2 — Starting a worker

Prompt = the verbatim output of
`python3 bootstrap.py --worker-prompt --trigger-text "<TRIGGER>"`
where <TRIGGER> is the user's message that started this run, verbatim, as one shell argument.
- Until a worker of this run has reported BATCH_DELIVERED, every worker (the first one and any
  replacement for it) gets this prompt as printed and no message: its prompt carries the trigger.
- After that, every new worker gets the prompt printed with `--continue` added and, after a blank
  line at the end of the prompt, the ORCHESTRATOR MESSAGE it is to handle (the message the replaced
  worker was handling, or the new one).
ORCHESTRATOR MESSAGES (closed set; each is sent exactly as written):
- `continue — delivery confirmed` — the user typed a continue trigger after BATCH_DELIVERED (O2-6).
- `FINAL ASSEMBLY` — after FINAL_BATCH_BUILT.
- `REVIEW RETURNED` followed by one line per part (O2-3).
- `GRADE RETURNED` followed by one line per job folder (O2-3, v1.3.0).
- `USER MESSAGE: <the user's message, verbatim>` (O2-6).
Model: the first entry of SESSION_BUDGET.json `worker_models` that the tool accepts and that O2-3 has
not ruled out for this run; a tool with no model choice uses its default. v1.13.0 (OD-2026-11-23-OPUS-ONLY): EVERY
sub-agent this spec starts — worker, standby, reviewer, adjudicator, `_switch` re-ask — is started with an explicit
model taken from `worker_models` and never with a model outside that list, even when the platform offers one; the
tool's default model is used only when the tool offers no model choice at all. v1.14.0 (O2-11): right before starting a
fresh worker run `python3 bootstrap.py --timing-log worker_start --agent worker --reason <why>` — <why> is one of
`first` (the run's first worker), `room` (O2-5 condition 2), `resume` (v1.22.0: O2-5 condition 1 — the tool cannot
resume the worker), `rotate` (a ROTATE report), `retention_fail`, `repair`
(the repair request failed) or `workdir_lost` (O2-7). One worker at a time does paper work, in
the foreground when the tool offers it; wait until it finishes (v1.7.0: a WARM STANDBY may read in the background
meanwhile — O2-10 — and reviewer jobs run side by side — O2-3). A message to an existing worker is sent with the tool
that resumes a sub-agent (for example one named SendMessage).

## O2-3 — Acting on a worker report

A worker's turn ends with the single line `WORKER DONE <STATE> batch K of M`. Read <E> and <N> once
per run from the newest file name listed by `ls -t /home/claude/*_worker_report.json`
(`<E>_M<N>_worker_report.json`). Then run
`python3 bootstrap.py --worker-report show --exam <E> --paper <N>`
(when its output ends with a `MORE:` line the CHAT BLOCK has several parts: run the same command
with `--part 2`, `--part 3`, ... until no `MORE:` line follows; the CHAT BLOCK is those parts joined
in order). The first line bootstrap prints (`WORKER REPORT <E> M<N> — STATE <STATE> — batch K of M`)
must carry the same STATE, K and M as the worker's final line; a difference means the report on disk
is an earlier turn's and is handled as a turn that ended without that line (below). Act on STATE:
- BATCH_DELIVERED — when FILES TO DELIVER lists files, deliver them in ONE call of this chat's
  file-delivery tool (present_files, or the name this surface gives it), in the listed order; log `delivered` (O2-11;
  v1.14.0: with `--agent-tokens "worker=<W>"`, W as in O2-5)
  and, when O2-10 calls for it, start the WARM STANDBY in the background. Then
  print the CHAT BLOCK verbatim as the last element of the response and END the response. v1.10.0 — AUTO-CONTINUE
  (opt-in): when the trigger the user typed carries `--auto-continue`, do NOT end the response: after the CHAT BLOCK
  print `AUTO-CONTINUE — the next batch starts now (type anything to pause).` and handle it exactly as a continue
  trigger (O2-6: send `continue — delivery confirmed`, O2-5 picks the worker). Every batch is still delivered with
  its files and chat block first; every gate, reviewer, adjudicator and rung is unchanged. Without the flag nothing
  changes (MTC MANDATE 1). Any user message received meanwhile is answered first and pauses the run until a continue
  trigger. DIRECT MODE ignores the flag.
- FINAL_BATCH_BUILT — when FILES TO DELIVER lists files, deliver them in ONE call. Print nothing and
  do not end the response: send `FINAL ASSEMBLY` at once (O2-5 picks the worker). This is MTC's one
  auto-advance (S4-9); the user sees one response.
- REVIEW_REQUEST — (v1.8.0: LEGACY — sent only for a paper migrating from an earlier release; a v7.0 paper never sends
  it) for each directory in REVIEW PARTS start one reviewer sub-agent whose prompt is the
  content of `<part_dir>/REVIEWER_BRIEF.txt` (print it with `cat`; the only file under /home/claude
  the orchestrator opens) and nothing else. Start several at once when the tool allows it, otherwise
  one after another; foreground; model as in O2-2. Each reviewer returns one line; a reviewer that
  errors or returns nothing counts as `REVIEW FAILED <error text>`. Retry no reviewer: the worker
  decides retries (O3-6). Then send the worker `REVIEW RETURNED` followed by one line per part:
  `<part_dir> <the reviewer's line>`.
- PAPER_DELIVERED — deliver the listed files in ONE call, in the listed order; v1.14.0: run
  `python3 bootstrap.py --run-report --exam <E> --paper <N>` and print its lines verbatim (counts only — never question
  content); then print the CHAT BLOCK verbatim; END. The run is complete.
- GRADE_REQUEST (v1.3.0; v1.4.0; v1.7.0) — the worker is writing a batch and needs its fresh blind reviewers (MTC S4-7
  STEP A2: the job folders bootstrap lists — three reviewers, each question's in jobs of SESSION_BUDGET.json
  `review_qs_per_job` questions, so every question is seen by three different fresh reviewers; v1.9.0: the engine
  sizes the jobs so that a round's reviewer jobs and adjudicator jobs together fit in ONE wave of `parallel_jobs_max` —
  bc.bv_round_job_caps; v1.25.0 G-14: one reviewer job per reviewer up to 10 questions — bc.r15_jobpack_cap; a
  `q<n>_v<sha8>_adj` folder is an adjudicator, started like any `_adj` folder). For each directory in
  GRADE JOBS start one sub-agent whose prompt is EXACTLY this one line (v1.10.0 — the brief is no longer pasted):
  `Read <job_dir>/JOB_BRIEF.txt and do exactly what it says; reply with its one result line only.` — nothing else,
  never the paper, the plan or a band. v1.10.0 LEAN SUB-AGENTS: when this chat's sub-agent tool offers the agent
  types `mtc-reviewer` and `mtc-adjudicator` (installed by `python3 bootstrap.py --install-agents`, O2-1; Read +
  Write tools only, a minimal prompt), start reviewer folders as `mtc-reviewer` and `_adj` folders as
  `mtc-adjudicator` — v1.15.0: by the exact type name the tool lists, plugin prefix included (`mtc-agents:mtc-reviewer`)
  — (recorded `--lean-agents yes` before the first worker, O2-1); when it does not offer
  them, use the general-purpose type (recorded `--lean-agents no`, O2-1 — the worker's engine then
  writes reviewer jobs of SESSION_BUDGET.json `review_qs_per_job_fallback` questions — owner decision 2026-11-15).
  Never a stop either way. v1.16.0 (Phase 1C) LEAN SAFETY FALLBACK: when a job started as a lean type ends WITHOUT its
  one result line — the tool refuses to start that type, or the sub-agent ends with an error — run
  `python3 bootstrap.py --lean-failure "<the error text>"` once for that job, before the next wave. NOT counted: a
  `REVIEW FAILED <reason>` / `ADJUDICATE FAILED <reason>` reply (the agent did its job), an error whose text names a
  usage, quota or rate limit (G-15 below), and the tool refusing several sub-agents in one message (wave halving,
  G-15). bootstrap prints what to do: `failure 1 of 2` -> keep the lean types; `DROPPED` -> from the next start on,
  start EVERY job folder of this run (reviewer, `_adj`, `_switch`) as the general-purpose type — bootstrap has recorded
  `--lean-agents no`, so the worker's engine writes the next round's jobs of `review_qs_per_job_fallback` questions.
  The failed job itself still counts as `JOB FAILED <error text>` in GRADE RETURNED; the worker decides its re-ask, as
  always. The drop lasts for this run only (O2-1 records the lean types afresh at the next run).
  Start them in waves of at most SESSION_BUDGET.json `parallel_jobs_max` (each wave in ONE message: one sub-agent
  call per job, every call in the same message) so they run at the same time, and wait for all; only when the tool
  cannot run them together, one after another. v1.24.0 (R1.5 G-02 REVIEWERS-FIRST): when a request's folders need more
  than one wave, every reviewer folder is placed in a wave before any `_adj` folder; `_adj` folders fill the slots left
  over and then the next wave. An adjudicator never pushes a reviewer job to a later wave. v1.19.0: STEP A2 reads `jobs_start` to tell an unstarted round from
  an unreturned one — a STEP A2 "NOT started" line names the SAME folders: start them. Run `python3 bootstrap.py
  --timing-log jobs_start --jobs <n> --agent-tokens "worker=<W>"` before the first wave (n = the job folders this
  request starts; v1.21.0: `worker=<W>` on the next event whenever a result or notification reported a total, never
  estimated) and `--timing-log jobs_return --agent-tokens "<kind>=<n>@<ms> ..."` after the last: one item per returned
  job, kind `reviewer`, `adjudicator` (`_adj` folder) or `switch` (`_switch` folder), n = the total tokens the tool
  reported for it (none: left out, never estimated), `@<ms>` its duration_ms. v1.21.0: a `WAVE:` line sets the wave;
  a refused wave above `parallel_jobs_max`: `--wave-refused <n>`. Measurement only (O2-5 unchanged). v1.20.0: jobs_start prints the
  O2-10 standby test — act on `ROOM standby: START` (O2-10 step 1); a `TOKENS: k of n` line after jobs_return: log each
  missing total with `--timing-log jobs_tokens --agent-tokens "<kind>=<n> ..."`. v1.22.0 (R1.3.3 T-9): `worker=<W>` is
  REQUIRED on every jobs_start whenever the platform has reported a total for the worker (its newest; never estimated),
  and a late total carries its duration as in jobs_return (`<kind>=<n>@<ms>`), so the wave's slowest job is measured. Model as in O2-2
  (v1.13.0: from `worker_models` only — with one entry, the same model as the worker, in a FRESH context); a folder
  whose name ends in `_switch` (v1.7.0; R0.5a: a job in which some question's role is asked again because its previous
  ask returned no usable record — reason `no_result`; `ASK_REASON.txt` in each job folder names every row's reason:
  first, new_role, new_content, remeasure, reread, no_result, other) gets the next model of
  `worker_models` after the one its first try used — v1.10.0: after the LAST entry it wraps around to the first entry
  that is not the model whose try returned nothing (with two models: always the other one; v1.13.0: with one model,
  that model again in a fresh context). Each returns one line; an
  error or no answer counts as `JOB FAILED <error text>` (a reviewer replies `REVIEW DONE` or `REVIEW FAILED <reason>`; a
  per-role job of release 2026.11.11 replies GRADE / SOLVE / VISION DONE). v1.8.0 (Create S0-BC LAW-BC-4): a folder whose
  name ends in `_adj` (or `_adj_switch`) is an ADJUDICATOR — its prompt is the same one line naming its `JOB_BRIEF.txt`,
  it runs in the same waves, it gets its model as in O2-2 (v1.13.0: from `worker_models` only), and it replies
  `ADJUDICATE DONE` or `ADJUDICATE FAILED <reason>`. Retry none: the worker decides. Then send
  `GRADE RETURNED` followed by one line per job: `<job_dir> <the sub-agent's line>` — to the SAME worker when
  O2-5 allows it, otherwise to a fresh worker (the batch's state is on disk). Print nothing; do not end the
  response: the batch is not delivered until the worker reports BATCH_DELIVERED.
- ROTATE (v1.3.0) — the worker's room is short and its progress is saved. v1.18.0: `bootstrap.py --worker-room <its
  message> [--w <its total>] --after-rotate`; RESEND: that message to the SAME worker, prefixed `ROOM CHECKED: RESEND`,
  then `--timing-log rotate_resend`. Else start a fresh worker (O2-2, `--continue`) with the ORCHESTRATOR MESSAGE the rotating
  worker was handling. Print nothing; never a stop. A worker that reports ROTATE twice in a row with the same
  `PROGRESS:` line (bootstrap prints the BATCH STATE's sha256 for a ROTATE report — no progress between them) is
  handled as RETENTION_FAIL; after a RESEND it starts a fresh worker instead.
- (v1.4.0) A worker that reported GRADE_REQUEST or ROTATE refreshed the CHECKPOINT first (O3-3 PLANNED
  HANDOVER); the worker that continues restores exactly that progress. Nothing is ever deleted by a handover.
- RETENTION_FAIL — v1.14.0: log `retention_fail` (O2-11). Retire that worker (never message it again) and start a fresh worker (O2-2) with
  the message the retired worker was handling. When two fresh workers in a row report RETENTION_FAIL,
  that model is ruled out for this run: continue with the next entry of `worker_models` (O2-2). When
  no entry is left (or the tool offers no model choice), v1.5.0: this chat switches to DIRECT MODE for the rest of
  the run (O5-1 — it reads the route itself and continues the paper from its saved state, with the message the
  retired worker was handling); print one line `STEP 7 MODE: DIRECT (no worker model holds the specification)`, log
  `direct_mode` (O2-11, v1.14.0) and carry on. Never a stop here.
- HARD_STOP — deliver nothing; print the CHAT BLOCK verbatim; END. v1.21.0, `STOP CODE: INPUT`: log `input_heal`, run
  `--stage-status --settle` and follow its lines (one heal per run); SETTLED: `python3 input_tray.py --build`, then
  re-send the work (O2-5), print nothing.
v1.7.0 (GAP-2026-11-13-STEP7-SPEED G-15) — A MODEL'S LIMIT IS NOT A WORKER FAULT. A sub-agent that cannot be started,
or stops, with an error whose text names a usage, quota or rate limit rules that model out for the rest of the run, for
every role (worker, standby, reviewer) at once: the next entry of `worker_models` is used. It never counts toward a
DIRECT MODE switch while another model is left, and the message is re-sent as it was. When the tool refuses to start
several sub-agents in one message, the wave size is halved (down to 1) for the rest of the run. No model left = the
NO-MODEL environment failure of O6-1 (state saved; one plain line; resume on the user's next message). v1.14.0: log
`model_limit` when a limit rules a model out and `no_model` at a NO-MODEL (O2-11).
When the turn ends without that line, or `--worker-report show` exits non-zero: send the same worker
once the sentence `Write your worker report now.` (a repair request, not an ORCHESTRATOR MESSAGE); if
that fails, start a fresh worker (O2-2) with the ORCHESTRATOR MESSAGE the failed worker was handling;
if that fails too, v1.5.0: switch to DIRECT MODE for the rest of the run (O5-1) — print
`STEP 7 MODE: DIRECT (worker failed: <what bootstrap printed>)`, log `direct_mode` (O2-11, v1.14.0) and continue the
paper from its saved state with that message. Never a stop here.

## O2-4 — Delivery failure

When the delivery tool has not returned a listed file after one retry of the same call, print the CHAT
BLOCK with one added line `❌ NOT DELIVERED — <file name> (<reason>)` directly above the footer's
first band line, and never claim that file was delivered. The file stays in /mnt/user-data/outputs;
on the user's next message, deliver the undelivered file(s) again in ONE call before anything else.
Framework_DeliveryFooter.md is the law for footers; the worker composed the footer.

## O2-5 — Reusing a worker or starting a fresh one (decided by numbers)

v1.7.0 (GAP-2026-11-13-STEP7-SPEED G-01): EVERY ORCHESTRATOR MESSAGE — `continue — delivery confirmed`,
`USER MESSAGE: ...`, `GRADE RETURNED`, `REVIEW RETURNED` and `FINAL ASSEMBLY` — goes to the CURRENT worker while ALL
of these hold (a fresh worker is never required by the message itself: it costs a whole read):
1. the tool can still resume it;
2. W + R <= SESSION_BUDGET.json `rotate_tokens`, where W = the total tokens the platform last reported
   for this worker and R = the room the message needs: `work_unit_tokens` for a batch or a correction (for the
   continue that starts the plan's LAST batch, `work_unit_tokens` + `fa_work_unit_tokens`: Final Assembly follows in
   the same response); `fa_work_unit_tokens` for `FINAL ASSEMBLY` and `REVIEW RETURNED` (v1.8.0: the deterministic
   Final Assembly of Create v7.0 — byte copy, sweep, commit, two files; no sub-agent); `GRADE RETURNED` needs
   none beyond the batch it holds (R = 0). When the platform reports no token count, this condition is instead: it
   has completed at most 1 batch since its start;
3. (retired v1.7.0 — `max_batches_per_worker` no longer replaces a Step 7 worker: room decides, condition 2);
4. its last report is not RETENTION_FAIL or HARD_STOP (v1.21.0: or HARD_STOP whose code is INPUT after an input heal).
v1.17.0: run `python3 bootstrap.py --worker-room <continue|last-continue|user-message|final-assembly|review-returned|
grade-returned> --w <W>` and follow its line (REUSE / STANDBY / FRESH; condition 1 stays yours). v1.22.0 (R1.3.3 T-1):
the `worker_start --agent worker --reason room` log call (O2-11), made before a fresh worker started for room, checks
that line: when it prints `FRESH WORKER REFUSED`, start no worker and do what it says (the message goes to the worker
on REUSE, to the READY standby on STANDBY); holding a newer worker total, run `--worker-room` again with it first. A
fresh worker because the tool cannot resume the worker (condition 1) is logged `--reason resume` and is never refused. v1.21.0: send a REUSE with
the prefix its line names (`ROOM CHECKED: REUSE …`, `INPUTS RESTORED:`).
Otherwise: for any message (v1.21.0), the WARM STANDBY when `python3 bootstrap.py --standby-status` prints `STANDBY:
READY` (O2-10); in every other case a fresh worker (O2-2) with the message: the paper's state is on disk and the worker
resumes it (O3-7).
v1.25.0 (G-11): the message for the batch the standby drafted (O2-10 step 4) goes to that standby after its `EARLY
DRAFTS READY` reply (wait for it). If `python3 bootstrap.py --early-status <K> --exam <E> --paper <N>` prints `READY`,
prefix it `EARLY DRAFTS ON DISK: ` (after any `ROOM CHECKED:`). The standby then continues as O2-10 step 2 says.

## O2-6 — The user's messages

The accepted continue triggers are MTC S4-6's, compared case-insensitively after trimming: "continue",
"go", "next", "continue.", "go ahead", "next batch", "proceed".
- A continue trigger when the last worker report is BATCH_DELIVERED: send
  `continue — delivery confirmed` (O2-5).
- After PAPER_DELIVERED the run is over. First re-deliver any file O2-4 still owes. Then: a message
  that is itself a MockCreate / TestCreate trigger starts a NEW run (Step 0, O1-1, O2-1, a first
  worker); to any other message answer in one sentence that Step 7 is complete for this paper,
  start no worker, generate nothing (MTC S4-6). The same holds after a printed HARD STOP that this
  spec says ends the run (WORKDIR-LOST, O2-7).
- A continue trigger when the last worker report is HARD_STOP: O2-8.
- Any other message, a continue trigger in any other situation included: send
  `USER MESSAGE: <the message, verbatim>` (O2-5). The worker applies MTC S4-6 to it.
The orchestrator never starts a batch without a continue trigger (Batch Stop Law, MTC S4-4 B-5) — v1.10.1: the one
exception is a run whose trigger carries `--auto-continue` (O2-3, BATCH_DELIVERED), where the orchestrator itself
sends `continue — delivery confirmed` after each delivered batch.
It prints only: the O1-1 mode line; at most one progress line while a worker runs; a CHAT BLOCK
verbatim; the O2-4 line; the O2-6 sentence; its own HARD STOP [HS:PROSE] lines. Nothing follows a
printed CHAT BLOCK.

## O2-7 — Working files removed by the platform

After a long idle period the platform may replace the container while this chat holds a paper in
progress. When a bootstrap command fails because /tmp/fw_effective is missing, run
`ls /home/claude/*_batch_state.json` (existence only; never open the file):
- a BATCH STATE is listed — only the framework folder was lost. Run Step 0 and input staging again in
  this chat (O2-1), then start a fresh worker (`--continue`) with the message being handled.
- none is listed — the paper's working files are gone, the answer-key sidecar among them, and MTC
  S4-12 has no rebuild for that file (its step 4 loads it; a worker started now would begin the
  paper again from question 1 without saying so). v1.2.0 (G-14 row 11): the orchestrator RESTARTS THE PAPER
  AUTOMATICALLY — it re-runs Step 0 and input staging, starts a fresh worker with the ORIGINAL trigger, and
  prints once: `WORKDIR-LOST — the platform removed this paper's working files; the paper is being written
  again from question 1 automatically (batches delivered earlier are superseded).` No user step; never a stop.

## O2-8 — A run parked at a HARD STOP; a newer framework release (v1.1.0, OD-2026-11-09)

When the last worker report is HARD_STOP and the user sends a continue trigger:
1. Compare the production commit with the one this run verified:
   `git ls-remote https://github.com/iamdharmveer/framework-specs.git production` and
   `git -C /tmp/fw rev-parse HEAD` (read only; never a push).
2. DIFFERENT commit — a release was deployed after the stop. Run Step 0 and input staging again in this
   chat (they never touch /home/claude/<EXAM>_M<N>_* — the paper's working files are kept), read and
   prove this spec again (O2-1), then start a fresh worker with `--continue` and
   `USER MESSAGE: continue`. Its MTC S4-12 runs the state migration (bc.migrate_paper_state) first and
   continues the paper from where it stopped; nothing is written again from question 1.
3. SAME commit — start a fresh `--continue` worker with `USER MESSAGE: continue` (the stop may have been
   an INFRA-HEAL the previous worker could not finish). A stop it raises again ends the run.
A missing /tmp/fw or /tmp/fw_effective is O2-7, which comes first.

## O2-9 — No framework question to the user during a run (v1.4.0)

The orchestrator never asks the user how to apply this spec, MTC or a worker's state — no option list, no
"how should I continue". Every hand-over has a written rule (O2-3, O3-3, O3-7, O3-9); where two rules seem to
conflict, the one that keeps the work already done (the files on disk, the CHECKPOINT as last made) applies, the
run continues, and the conflict is written as one line to the CHAT BLOCK FILE of the next delivery
("FRAMEWORK NOTE: ..."). The user is asked only what MTC itself asks the user (the continue between batches).

## O2-10 — WARM STANDBY (v1.7.0 — GAP-2026-11-13-STEP7-SPEED)

A fresh worker reads the whole route before it can work (O3-2). When that read is needed, it is done WHILE THE USER
READS the batch just delivered, never inside a batch's time:
1. v1.10.0: the standby is started as EARLY as the need is known — after the session start report and after every
   GRADE_REQUEST (v1.20.0: jobs_start prints it), as well as at BATCH_DELIVERED (whichever comes first), by the same
   test below — so its read runs
   while the current batch is being reviewed, not only while the user reads. At each of those points (v1.17.0: `bootstrap.py
   --worker-room standby --next <continue|last-continue>` prints START / NOT NEEDED): when the current worker will fail O2-5 condition 2 for the NEXT
   batch (W + R > `rotate_tokens`, R as O2-5 says for that batch — with `fa_work_unit_tokens` added when it is the
   plan's last), and no standby of this run is waiting or reading, start ONE standby IN THE BACKGROUND (the tool's
   background option — never wait for it): prompt = the verbatim output of
   `python3 bootstrap.py --worker-prompt --standby --trigger-text "<TRIGGER>"`; model as in O2-2. Then go on with the
   report that was being handled (v1.10.1), exactly as O2-3 says: at BATCH_DELIVERED deliver, print the CHAT BLOCK and END; after
   a session start report or a GRADE_REQUEST, carry on with it at once (the standby never delays a job wave and is not
   one of its `parallel_jobs_max` jobs). v1.14.0: right before starting it, log
   `python3 bootstrap.py --timing-log worker_start --agent standby` (O2-11). The standby reads under its own role (it never touches the
   current worker's read or any paper file), proves its read, and replies `STANDBY READY`; that reply needs no action
   and nothing is printed for it.
2. On the next message O2-5 does not send to the current worker: `python3 bootstrap.py --standby-status`. `STANDBY:
   READY` -> log `standby_used` (O2-11, v1.14.0), then send the ORCHESTRATOR MESSAGE to the standby (the resume tool);
   it promotes its read and continues as a
   `--continue` worker (O3-7); the previous worker is retired (never messaged again). v1.10.0: `STANDBY: READING` ->
   wait for it (poll `--standby-status` every 15 s) up to 90 s, then use it if READY; only after that a fresh worker
   (O2-2) — a standby that is mid-read is a read already paid for. Anything else -> a fresh worker (O2-2), as
   before; a standby still reading after the wait is then never used and never messaged.
3. A standby is never started for `FINAL ASSEMBLY` (it follows in the same response) and never in DIRECT MODE. It
   never shortens a read, a retention proof or a control: it only moves a read that would happen anyway out of the
   batch's time.
4. v1.25.0 EARLY-WRITE (G-11, frozen per paper). On the standby's `STANDBY READY` reply and after every jobs_start of a
   GRADE_REQUEST run `python3 bootstrap.py --early-write-check --exam <E> --paper <N>`. On `EARLY-WRITE: START b<K>`,
   only if your tool can message the standby IN THE BACKGROUND, send it the output of `python3 bootstrap.py
   --early-write-prompt <K> --exam <E> --paper <N>` and log `--timing-log early_write_start --batch <K>`; else nothing.
   Continue as O2-3 says. Reply `EARLY DRAFTS READY b<K> ...` -> log `--timing-log early_write_end --batch <K>`. A worker
   to replace meanwhile: wait for that reply, then step 2. Never in DIRECT MODE.

## O2-11 — Timing (v1.7.0 — GAP-2026-11-13-STEP7-SPEED G-14)

The orchestrator logs, with `python3 bootstrap.py --timing-log <event>` (one file per chat, never opened by hand):
`run_start` right after O1-1 decided WORKER MODE; `continue` (with `--batch <K+1>`) on each continue trigger;
`final_assembly` when it sends `FINAL ASSEMBLY`; `jobs_start` / `jobs_return` around reviewer waves (O2-3);
`delivered` after each delivery call of BATCH_DELIVERED and PAPER_DELIVERED (and after the session-start chat block).
v1.25.0 (G-15): after EVERY `WORKER DONE <STATE>` line, before acting on it, log `python3 bootstrap.py --timing-log
worker_turn --reason <STATE> --agent-tokens "worker=<W>"` (W = the tool's total for that turn; none: omit the flag); a
standby reply likewise with `standby=<W>`. INCOMPLETE token logging is a lower bound, never a stop.
Workers log `read_start` / `read_end`. `python3 bootstrap.py --timing-show` prints one line per batch and for Final
Assembly; a window over its SESSION_BUDGET.json target becomes one FRAMEWORK NOTE in the next CHAT BLOCK (the worker
adds it, O3-4). Never a stop, never a question to the user.
v1.14.0 (GAP-2026-11-23-TOKEN-TELEMETRY, Phase 1A) — USAGE. The orchestrator also logs: `worker_start --agent worker
--reason <why>` before every fresh worker (O2-2) and `worker_start --agent standby` before every warm standby (O2-10)
(v1.22.0: for `--reason room` it refuses the start when the newest room line since the last worker start decided
REUSE or STANDBY — O2-5; never a stop);
`standby_used` when a READY standby takes the message (O2-10; never `worker_start`); `retention_fail`, `model_limit`, `no_model` and
`direct_mode` when O2-3 handles them (v1.16.0: `lean_fallback` is logged by `--lean-failure` itself when it drops the
lean types — O2-3); and `--agent-tokens "<kind>=<n> ..."` (kinds worker, standby, reviewer,
adjudicator, switch; n = the total tokens the sub-agent tool reported, never an estimate) on the `delivered`,
`jobs_start` and `jobs_return` calls it already makes (O2-3). A tool that reports no totals: log the events without
`--agent-tokens`. `--timing-show` adds the USAGE lines after the TIMING lines; `--run-report --exam <E> --paper <N>`
prints the paper's quality counts (states, key certification, ladder rung, AMBER, band on plan) with the USAGE lines
(R0.5a: also pre-review first tries and gates, figure reads, asks by reason, labels across a band cut, worker totals
by event) and writes `<E>_M<N>_run_report.json` — printed at PAPER_DELIVERED (O2-3). Measurement only: never a stop, never a
question to the user, never question content.

## O3-1 — PART B: WORKER LAW — ground rules

The worker is the Step 7 session of MTC: all of MTC applies, plus O3-1 to O3-8. v1.15.0 (G6): a worker's read of this
spec (and a standby's, and a DIRECT-MODE session's) does not serve PART A, O1-1 to O2-11 — the orchestrator's law,
which the orchestrator reads whole under `--role orchestrator`; a reference to an O1 / O2 section in PART B names what
the orchestrator does and asks nothing of the worker. Never run Step 0,
never clone, never delete or change /tmp/fw or /tmp/fw_effective; the working directory is
/tmp/fw_effective. Inputs are read from /tmp/fw_inputs (Project Files + chat attachments,
built by input_tray.ensure() at the S3-1 session start — INPUT-SOURCE-LAW). Never start a sub-agent, never call a file-delivery tool, never wait for the
user: the worker's only reader is the orchestrator.
In every worker, reused or fresh, the ORCHESTRATOR MESSAGE `continue — delivery confirmed` IS the
user's continue trigger for MTC S4-6 and S4-5 CHECK 4, and `USER MESSAGE: <m>` is the user's message
<m> for S4-6.
A worker started with `--continue` that finds no BATCH STATE in /home/claude writes nothing: it
reports RESTART (WORKDIR-LOST) and the orchestrator restarts the paper automatically (O2-7, v1.2.0).

## O3-2 — Reading the route

Read with `python3 bootstrap.py --trigger <T> --progress <BATCH STATE> --read K` for K = 1..N, one
call each, in order (omit `--progress` while the BATCH STATE does not exist). bootstrap decides the
session class and the read set by MTC S1-0. Never read a spec with a sed range above 300 lines, never
read a spec any other way, never open a tool-output file the harness diverted.

## O3-3 — READ-RETENTION (binding in both modes)

Prove a read with `python3 bootstrap.py --retention "<nn>=<code> ..." --when <W>`, giving every
READ-ANCHOR code of that read from memory. Never open `.read_state`; never search earlier output for a
code. `RETENTION: PASS` is required at four points:
- (a) `--when after-read`: right after the read, before anything else;
- (b) `--when before-batch`: before authoring a batch (MTC S4-7 STEP A) or a correction (S4-6);
- (c) `--when after-batch`: after the batch's gates and report (S4-7 STEP B to D), before S4-7
  STEP E records the batch as delivered; for a correction, after S4-6 has applied and re-gated it,
  before its re-delivery;
- (d) `--when before-final`: before MTC Final Assembly (S13), for the session read and, when O3-5
  escalated, for the escalation read (add `--escalate`).
A FAIL at (a), (b) or (d): nothing was authored. WORKER MODE: report RETENTION_FAIL. DIRECT MODE: read
again (O3-2) in this chat, prove (a), continue.

A FAIL at (c): the batch (or correction) was authored without the specification in context; it is not
delivered, not recorded as completed, and is redone after a new read. NEW IN THIS SPEC — MTC S4-12 has no branch for
a batch authored but not recorded (its steps 3-4 keep the cumulative docx and answer key, which would
still hold that batch's questions while the BATCH STATE names it as current_batch). Therefore:
- WORK FILES = the regular files directly in /home/claude whose name starts with `<E>_` or matches
  `q*_*.png` or `q*_*.figspec.json` (MTC's figure files), except the CHAT BLOCK FILE and
  `<E>_M<N>_worker_report.json`; OUTPUT FILES = the regular files in /mnt/user-data/outputs whose
  name starts with `<E>_`.
- CHECKPOINT — always with `python3 bootstrap.py --checkpoint make|restore|drop --exam <E> --paper <N>` (v1.4.0:
  one command, never hand copies). `make` (right after (b) passes) empties the CHECKPOINT, then copies every WORK
  FILE into its `home/` and every OUTPUT FILE into its `outputs/`. `drop` as soon as the unit of work is safe: for
  a batch, after S4-7 STEP E has updated the BATCH STATE; for a correction, right after (c) passes.
- PLANNED HANDOVER (v1.4.0 — GAP-2026-11-12-HANDOVER-CHECKPOINT): before reporting GRADE_REQUEST or ROTATE the
  worker proves retention (`--when handover`) and runs `make` again: the CHECKPOINT now holds the progress made
  with the spec in context, so the next worker's RESTORE keeps the batch in work (written questions, grades, the
  verification state). A worker that starts on a batch in verification runs `make` right after its (a) PASS.
  (v1.3.0 restored the PRE-batch copy after a planned handover — it would have deleted the batch.)
- RESTORE (`restore`): copy every file in `home/` and `outputs/` back over its origin; remove every WORK FILE
  that is not in `home/` and every OUTPUT FILE that is not in `outputs/`; delete the CHECKPOINT.
  The unit of work the CHECKPOINT was made for is then redone from the ORCHESTRATOR MESSAGE the
  session holds (O3-7): `continue — delivery confirmed` writes the batch again from S4-5 (the user's
  continue for it was already given), `USER MESSAGE: <m>` applies the correction again.
- A session that finds the CHECKPOINT after its own (a) PASS performs RESTORE before anything else
  (a CHECKPOINT that exists at a turn's start always marks an unfinished unit: a retention failure
  or a worker that stopped mid-way). WORKER MODE: the failing worker reports RETENTION_FAIL and the
  next worker restores. DIRECT MODE: read again, prove (a), restore, redo.

## O3-4 — DELIVERY PROXY (WORKER MODE)

Where MTC calls present_files (S4-7 STEP E, the S4-6 correction re-delivery, S13-8), the worker does
not deliver. The files stay where MTC put them in /mnt/user-data/outputs, and the worker carries on
with every step MTC orders after a successful call (state updates, the STOP line, S13-9's terminal
state and handoff block, the S13-9A footer per Framework_DeliveryFooter.md with a row for each listed
file) as if the call had returned every listed file.

Everything MTC tells the session to print in chat during the turn is written, in order, to the CHAT
BLOCK FILE instead, and nothing else is written there (output of MTC's code blocks is tool output,
not chat). The worker empties the CHAT BLOCK FILE at the start of every turn, except a turn started
by `FINAL ASSEMBLY` or `REVIEW RETURNED`, which appends. The chat prints are:
- session start: the S3-18 summary and batch plan, ending with its continue line;
- a non-final batch: the S4-5 CHECK 5 figural lines (only when CHECK 5 prints them); the S4-7 STEP D
  report, carrying every S4-11 item line (S4-11 EMISSION LAW) and the audit STDOUT; the S4-7 STEP E
  STOP line; the S13-9A F1 footer. S4-8 prints nothing in chat;
- the final batch and Final Assembly: the S4-5 CHECK 5 lines; the S4-7 STEP D report; the S4-9 line
  `=== Final batch complete. Running Final Assembly... ===`; the S13-9 handoff block; the S13-9A
  footer of the type Framework_DeliveryFooter.md selects (it places the REGISTRY HANDOFF lines S13-8
  prints from `pp.handoff_footer_lines`). The final batch has no STOP line and no F1 footer (S4-7
  STEP F, S4-9, S13-9A);
- a user message: what S4-6 prints for it, and the S4-12 step 5 resume summary when S4-12 runs
  steps 5-6 (O3-7);
- a HARD STOP [HS:PROSE]: its full text (O3-8);
- v1.7.0 (O2-11): in a turn that delivers, the FRAMEWORK NOTE lines `python3 bootstrap.py --timing-show --notes-once`
  prints (a batch or Final Assembly over its time target), directly above the footer — never question content.

Then run
`python3 bootstrap.py --worker-report write --exam <E> --paper <N> --state <STATE> --batch <K> --of <M> --files "<paths>" --chat-file /home/claude/<E>_M<N>_chat_block.md`
adding `--review-parts "<dir1>,<dir2>"` for REVIEW_REQUEST and GRADE_REQUEST (the job folders). <paths> = the full paths MTC's present_files
call of this turn would have passed, in its order, comma-separated; `""` when the turn has no such
call. K = the number of batch ids in batches_completed; M = the number of batches in batch_plan (both
0 before S3-16 writes the plan). The worker's final message is the one line
`WORKER DONE <STATE> batch K of M`. STATE, by where the turn ends:
- BATCH_DELIVERED: MTC ends the response after a batch (S4-7 STEP F), after the session start
  (S3-18), after a user message (S4-6) or after the S4-12 resume summary;
- FINAL_BATCH_BUILT: the final batch reached S4-9 (O3-5);
- REVIEW_REQUEST: S13-2G phase 2 is reached (O3-6);
- GRADE_REQUEST: S4-7 STEP A2 printed JOBS OUT (O3-9; v1.3.0);
- ROTATE: the worker's remaining room is below SESSION_BUDGET.json `work_unit_tokens` (or it cannot tell and has
  finished at least one batch since its start) — its state is saved; never a HARD STOP for room (v1.3.0); never in a
  turn whose message starts `ROOM CHECKED:` (v1.21.0: the orchestrator measured its room);
- PAPER_DELIVERED: S13-9 and its footer are written;
- RETENTION_FAIL: O3-3; HARD_STOP: O3-8.

## O3-5 — One MTC response per turn; Final Assembly

A worker turn is one MTC response, cut at four points: when the final batch reaches S4-9
(FINAL_BATCH_BUILT), when S13-2G phase 2 is reached (REVIEW_REQUEST), when S4-7 STEP A2 prints JOBS OUT
(GRADE_REQUEST, v1.3.0) and when the worker's room is short (ROTATE, v1.3.0). At FINAL_BATCH_BUILT the final
batch has gone through S4-7 STEP A to E and S4-8: its questions are in the cumulative docx
`[ExamCode]_[paper_slug]_Q1to[last_q].docx` in /mnt/user-data/outputs; their answers are in the
answer-key sidecar (written per question, S4-8a ORDERING); progress.json is written when the batch had
PASSAGE questions (S4-8b); the figural manifest is updated (STEP C); the BATCH STATE lists the final
batch in batches_completed, has current_batch incremented and the ledgers refreshed (S4-8a). The
registry holds no committed question_index entry for this paper and batch_state.state is not set. On
`FINAL ASSEMBLY` goes to the worker O2-5 picks — v1.7.0: the SAME worker that built the final batch when it has the
room (O2-10 makes the worker of the last batch one that has) — which reaches S13 through S4-12's FINAL ASSEMBLY
INTERRUPTED rule; in DIRECT MODE the session proceeds into S13 as S4-9 says. v1.8.0 (Create S0-BC LAW-BC-8): the
Final Assembly path is S13-1 ASSEMBLE -> S13-2F -> S13-2P -> S13-2L.0 PAPER DIFFICULTY GATE -> S13-3 onward; it sends
NO REVIEW_REQUEST and NO GRADE_REQUEST and starts no sub-agent, so a Final Assembly turn ends only in PAPER_DELIVERED
(or ROTATE / HARD_STOP). A paper migrating from an earlier release first runs its settlement batch (Create S4-12),
which may send GRADE_REQUEST like any batch.

Before Final Assembly, a worker whose read was NON-FINAL performs MTC S1-0's one-way escalation:
`python3 bootstrap.py --trigger <T> --progress <BATCH STATE> --read K --escalate` for K = 1..N, then
`python3 bootstrap.py --retention "<nn>=<code> ..." --escalate --when before-final`.

## O3-6 — Independent review hand-over (MTC S13-2G phase 2, WORKER MODE) — LEGACY (v1.8.0: migration only)

When S13-2G phase 1 has written REVIEW_DIR/queue.json (a worker cannot start sub-agents):
1. For each part to review (at first: every part in queue.json), write `<dir>/REVIEWER_BRIEF.txt`
   holding the REVIEWER BRIEF of S13-2G phase 2 — the lines after
   `# REVIEWER BRIEF (verbatim; fill <PART_DIR>):` to the end of that block, each without its leading
   `#` and the spaces after it — with every `<PART_DIR>` replaced by the part's 'dir'. Report
   REVIEW_REQUEST with `--review-parts` = those directories, and stop.
2. On `REVIEW RETURNED`: in queue.json, for each returned part, set 'reviewer' = 'sub-agent', add 1
   to 'attempts', and set 'error' = the returned line when it does not start with `REVIEW DONE`. Then
   apply S13-2G phase 2 step 2 (CHECK) to every part: a part whose returned line does not start
   with `REVIEW DONE`, or whose verdicts.json is missing or does not parse, gets its one retry when
   'attempts' is 1 (report REVIEW_REQUEST again for exactly those
   parts) and the same-session fallback of step 3 when 'attempts' is 2. Then phase 3, in this turn.
Steps 3 to 5 of phase 2, the round-2 review after REVIEW_REPAIR and S4-12's REVIEW_RUNNING branch are
unchanged. In DIRECT MODE S13-2G runs as written.
v1.1.0: the review MODE is carried by the folder name the worker reports with `--review-parts` (the
orchestrator never opens queue.json): a folder whose name ends in `_switch` (an adjudication) or `_panel`
(a panel copy), or a folder named `switched` (a D0 re-review — the worker copies the part's
review_packet.json and *_Create.docx into '<dir>/switched/', writes the brief there with <PART_DIR> =
'<dir>/switched' and reports that folder; MTC S13-2G phase 2 step 3b) gets its reviewer on a DIFFERENT
model than the round's other reviewers — the next of SESSION_BUDGET.json worker_models; with one model
only (v1.13.0: the default), a fresh context. Every other folder is reviewed as before. Delta rounds use REVIEW_DIR names
.../delta<k>/part<n>[_switch|_panel]; nothing else differs.

## O3-9 — In-batch grading hand-over (MTC S4-7 STEP A2, WORKER MODE; v1.3.0, v1.4.0; v1.8.0 BATCH-COMPLETE)

A worker cannot start sub-agents, so the fresh reviewers and adjudicators of the batch it is writing go to the
orchestrator. MTC S4-7 STEP A2 (final_assembly.bv_batch_step over blueprint_core.bc_apply) writes the job folders of
one round, each with packet.json and JOB_BRIEF.txt:
- REVIEWER folders (`.../reviewer_k[_p<i>]`, k = 1..3; blueprint_core.bv_reviewer_jobs): every question that reviewer
  must see, with its own anchors and the band guide, the proven SMILES beside each structure figure it does not read
  back (MTC LAW-BC-5), and nothing that names a slot band, the plan, the solution or the author's counts. Reviewer k
  SOLVES every question (v1.8.0: all three are solvers of the key — MTC LAW-BC-3), counts and grades it, runs the item
  checklist (single answer, leak / paraphrase, distractors, consistency, selectivity) and transcribes the figures it
  is asked to read.
- ADJUDICATOR folders (`.../q<n>_adj`; blueprint_core.bc_adjudicator_job, v1.8.0 — MTC LAW-BC-4): one per question
  whose answer is disputed (v1.17.0: 2+ in a round share `g<k>_adj` folders, bc.bc_adjudicator_groups) — the question as a candidate sees it with its proven structure text, the author's key and
  solution, and the three solvers' answers and moves (Solver A/B/C).
The worker proves retention (`--when handover`), refreshes the CHECKPOINT (O3-3 PLANNED HANDOVER) and reports
GRADE_REQUEST with `--review-parts` = those folders (bootstrap prints them as GRADE JOBS). On `GRADE RETURNED` the
worker (the same one, or a fresh `--continue` worker after S4-12's BATCH IN VERIFICATION branch) appends the lines to
returned.txt and runs STEP A2 again: each `REVIEW DONE` result is split per question, each `ADJUDICATE DONE` result is
read, and blueprint_core.bc_apply decides every question: settled (unanimous / adjudicated / re-keyed), or one rung up
the ladder (FIX -> REPLACE -> FALLBACK), or R5b / the terminal (MTC LAW-BC-2). A job that asks a role again because its
previous ask returned no usable record has a folder name ending in `_switch` (O2-3: another model; R0.5a: any other
re-ask keeps the plain name — the round folder keeps it unique); a role is asked at most
blueprint_core.BC_ROLE_ASKS (3) times per text. A question that still lacks the minimum results is NOT carried: STEP
A2 prints `NO-MODEL [HS:ENV]`, saves state and the worker reports its turn (MTC LAW-BC-9); the next message runs STEP
A2 again, which asks again. Only when STEP A2 prints DONE and STEP A3 prints BOUND does the worker report
BATCH_DELIVERED (STEP B already ran before the first round — MTC LAW-BC-6). Nothing is left for the next batch or for
Final Assembly. In DIRECT MODE the session starts these jobs itself, all in one message, when it can start a
sub-agent; when it cannot, it appends `<job_dir> REVIEW FAILED no sub-agent tool` (an `_adj` folder: `ADJUDICATE
FAILED no sub-agent tool`) for every folder and runs STEP A2 again (LAW-BC-9 then reports NO-MODEL).

## O3-7 — A worker that starts from disk (`--continue`)

After (a) passes, the worker runs `--checkpoint restore` (O3-3; a no-op when none exists; after a planned
handover it restores exactly the saved progress). Then, in every case,
it runs MTC's session start (S3-1 loads what S4-12 step 0 relies on) and S4-12. v1.7.0 (G-10): the session start finds
the paper in progress by itself (RESUME mode — MTC S3-13 / S3-16, bootstrap ns_session_start): the saved batch state,
answer budget and figure records are kept, never regenerated; no `--resume` option is needed. NEW IN THIS SPEC — S4-12's batch recovery ends with the resume summary
and STOP (steps 5-6), which would ask the user again for a message already given. So a worker that
holds an ORCHESTRATOR MESSAGE ends S4-12's batch recovery after step 4c and applies MTC S4-6 to its
message: `continue — delivery confirmed` is a continue trigger (it satisfies S4-5 CHECK 4);
`USER MESSAGE: <m>` is <m>; `GRADE RETURNED ...` is handled by S4-12's BATCH IN VERIFICATION branch
(O3-9). S4-12's other branches are unchanged: with `FINAL ASSEMBLY` it enters S13
by its FINAL ASSEMBLY INTERRUPTED BEFORE THE REVIEW rule (O3-5); with `REVIEW RETURNED` the worker
first performs O3-6 step 2, which runs inside S4-12's REVIEW_RUNNING branch.

## O3-8 — HARD STOP inside a worker; MANDATE 0 [HS:PROSE]

A HARD STOP [HS:PROSE] raised anywhere (MTC, bootstrap, an engine) ends the turn: its full text goes
to the CHAT BLOCK FILE and the worker reports HARD_STOP. RETENTION_FAIL needs no chat block. MTC
MANDATE 0 covers the CHAT BLOCK FILE, the worker report and the final line: no question content.
v1.1.0 (MTC MANDATE 0b): an "INFRA-HEAL [HS:LADDER]", "SLOT-CHAIN [HS:LADDER]", "DELTA [HS:LADDER]" or
"REVIEW-VOID [HS:LADDER]" is NOT a stop — the worker performs what it names and continues in the same
turn. A worker never reports HARD_STOP for a stop the executed block did not raise at that point.
v1.11.0 (GAP-2026-11-19-S13-2F-LOOP): the rule covers EVERY "<CODE> [HS:LADDER]" (LADDER-REPAIR included) — an
instruction, never a stop. A worker that judges that the next instruction would break a law in LAW_REGISTRY (for
example, writing question text at Final Assembly, LAW-BC-8) does not compose a stop: it runs the step again, takes
the law-compliant branch the executed block offers, and records ONE FRAMEWORK NOTE naming the law and the site (Create
S13-2F v8.4 has no branch that writes text or opens a chain on a BATCH-COMPLETE paper, so this cannot recur there).
Only a "HARD STOP [...]" the executed block itself raises ends the turn.
v1.21.0: a message carrying `INPUTS RESTORED: <m>` (after any `ROOM CHECKED:` prefix) follows your HARD STOP [HS:INPUT]:
run the turn again from MTC S3-1 / S4-12, then <m>.
v1.12.0 (GAP-2026-11-21-A3-OMML-PARITY): "STEP A3: REFUSED ..." (MTC S4-7) is an instruction, never a stop. The worker
performs the repair each refused question names (run STEP A2; or rebuild the block from its sidecar with the S10-3
builders, then STEP B) and runs STEP A3 again in the same turn. A text mismatch is refused at most ONCE per reviewed
text — the next STEP A3 binds the question and discloses it (AMBER) — so this loop always ends. A worker never
composes "HARD STOP [HS:INFRA]" or any other stop for a STEP A3 refusal.

## O4-1 — Budgets (SESSION_BUDGET.json; never copy a value into a run)

```text
key                      used by                    meaning
bytes_per_token          bootstrap, SPEC-CAPACITY   spec bytes per token (currently 2.3)
fa_work_unit_tokens      O2-5, O2-10                room Final Assembly needs in the worker that runs it (v1.7.0)
review_qs_per_job        O2-3, O3-9                 questions per fresh reviewer job (v1.7.0)
review_qs_per_job_fallback O2-3                     questions per reviewer job when lean sub-agents are not available (v1.10.0)
parallel_jobs_max        O2-3                       sub-agents started in one wave (v1.7.0)
batch_minutes_target     O2-11                      a batch over it -> one FRAMEWORK NOTE (v1.7.0)
fa_minutes_target        O2-11                      Final Assembly over it -> one FRAMEWORK NOTE (v1.7.0)
before_batch_minutes_target O2-11                   the run's first window over it -> one FRAMEWORK NOTE (v1.7.0)
read_chunk_max_lines     bootstrap --read           lines per read call (currently 300)
read_chunk_max_bytes     bootstrap --read           bytes per read call (currently 28000)
context_baseline_tokens  SPEC-CAPACITY              a sub-agent's context before any read
compaction_floor_tokens  SPEC-CAPACITY              lowest measured silent-compaction point
rotate_tokens            O2-5                       a worker is replaced before this size
work_unit_tokens         O2-5, SPEC-CAPACITY        room one batch or correction needs
read_cap_tokens          SPEC-CAPACITY              rotate - baseline - work unit: the route cap
worker_models            O2-2                       the ONLY models any Step 7 sub-agent may run on, in preference order (v1.13.0)
max_batches_per_worker   (retired for Step 7)       v1.7.0: O2-5 condition 3 retired; kept for other uses
orchestrated             bootstrap --trigger        triggers that run under this spec
```
Values change only with a re-measurement recorded in CHANGELOG.md (SESSION_BUDGET.json `_change_rule`).

## O5-1 — DIRECT MODE

This chat is the Step 7 session. Read the whole route with
`python3 bootstrap.py --trigger <T> --progress <BATCH STATE> --read K` (O3-2); prove (a) to (d)
(O3-3: on a FAIL read again in this chat — the paper's state is on disk — then continue; a FAIL at (c)
uses RESTORE); escalate as O3-5 says; execute MTC as written: the session delivers its own files with
present_files and S13-2G runs as written. O3-1, O3-4, O3-6 and O3-7 do not apply. The limit, stated
plainly: a long paper is read again each time retention fails. When a completed read fails (a) twice
in a row in this chat, print this line and END:
`HARD STOP [HS:INFRA] MODEL-CAPACITY — this chat's model cannot hold the Step 7 specification. Select a larger-context model for this chat and type continue. Nothing was lost: the paper resumes from its saved state.`

## O6-1 — PART F (v1.2.0): FRESH-CONTEXT WORKERS (GAP-2026-11-10; Create S0-OP-5 / S0-OP-8 / S13-2R)

A control that must be INDEPENDENT of the author is never run in the author's context. The orchestrator (or,
in DIRECT MODE, a sub-agent the session starts) runs it in a FRESH context that receives ONLY the packet the
engine builds, and returns ONLY the fields named here. Each result records context 'fresh' and the packet's
sha256 (blueprint_core.dl_set_label_basis_strict refuses a grade without them).
- (v1.8.0) O-ADJUDICATE — per disputed item, INSIDE ITS BATCH (requested with GRADE_REQUEST, O3-9; folder `<q>_adj`,
  or a shared `g<k>_adj`, v1.17.0):
  ONE fresh adjudicator, model as in O2-2 (packet = blueprint_core.bc_adjudicator_job) ->
  {verdict, correct_answer, single_answer, missing_condition, reason, confidence} (MTC LAW-BC-4).
- O-GRADE — per item, INSIDE ITS BATCH (v1.3.0: requested with GRADE_REQUEST, O3-9; v1.8.0: three reviewers, each a
  grader AND a solver — MTC LAW-BC-3): two blind GRADERS (packet = blueprint_core.build_judge_input(item, <ruler anchors
  with content>); never the band, plan, obs, solution or the author's counts) -> {band, decisions, rationale};
  two blind SOLVERS (packet = stem + options only) -> {answer, confidence, assumptions[]}. Graders and solvers
  are four separate fresh contexts; models only from `worker_models` (v1.13.0). v1.3.0: a split
  between the two graders gets ONE more grader (blueprint_core.bv_decide 'tiebreak'), never a rewrite.
- O-VISION — per rendered organic figure: a fresh vision pass that never saw the SMILES transcribes the image
  -> {smiles, stereo_mode}; 2 independent reads when the answer depends on stereo, else 1
  (figural_vision.readback_compare decides the match).
- O-REFILL — (v1.8.0: LEGACY — never reached on the normal path; the in-batch ladder replaces the chains) Create
  S13-2R 'refill_session' / 'last_resort_generate': a fresh worker resumes from saved state
  and writes the entry's K candidates for the open slot only (composer + library on), each through O-GRADE and
  O-VISION; at most blueprint_core.C_REFILL_SESSIONS refill sessions per paper (batch_state counter).
- O-BACKFILL — Create S0-OP-0: PYQExplain §13A-3B on the records listed, in fresh workers; each upgraded record
  is saved into /home/claude/<E>_op_profile.json as it completes (a resumed run continues from it). When every
  listed record is done the orchestrator re-runs Create S0-OP-0 and S0-OP-2 (ruler rebuilt) before Q1.
- O-AUTHOR — the author worker of an organic slot reads blueprint_core.author_brief (<= C_BRIEF_MAX_PAGES
  pages) plus the engine call list instead of the full Create spec (G-13); the orchestrator keeps the full spec.
  (v1.7.0: not wired in this release — the worker authors; a separate writer role is a follow-up measured by O2-11.)
A platform that can start neither a sub-agent nor a worker cannot produce a fresh control: that is the
NO-MODEL environment failure — save state, print one plain instruction, resume when it returns; a same-context
result is never recorded as 'fresh' and nothing is delivered uncertified.

## O6-2 — Faults that outlive their self-heals (v1.2.0, G-14 row 7)

An INFRA fault still present after blueprint_core.INFRA_HEAL_MAX heals in one worker is retried in a FRESH
worker (at most 3 fresh workers per stop site). A fault that persists on the verified clone is a release
defect: the paper continues on the PREVIOUS verified production release (Step 0 with that commit) and a P0
framework incident naming the stop site is recorded in difficulty_state['incidents']. A worker report that is
missing, stale or for the wrong part is answered with a fresh worker that resumes the saved state.

# END OF Framework_MockTestOrchestrate v1.25.0
