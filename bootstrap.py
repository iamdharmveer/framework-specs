#!/usr/bin/env python3
"""
LOAD-AND-VERIFY GATE  (runs inside a freshly-cloned framework repo)

Verifies the ENTIRE framework (every file in MANIFEST.json) on every run:
PRESENT + BYTE-EXACT (sha256) + expected VERSION (.md header) + WHOLE
(.md END-sentinel + exact line count). Because the whole framework is verified,
an imperfect routes.json can never cause a missing/partial dependency at runtime.

Contract:
  - Exit 0 AND write .verified  -> only when EVERY tracked file passes.
  - Exit 1 (HARD STOP)          -> on ANY failure. Caller MUST NOT proceed
                                   from memory / project knowledge.

PROJECT-FIRST OVERRIDES (2026.08.03.9)
  Specs are project-first: a Framework_*.md in the exam project's Files section
  overrides the repo copy (see spec_source.py). The resolved corpus in
  /tmp/fw_effective therefore contains specs that CANNOT match MANIFEST.json —
  the manifest describes the repo, and an override is by definition different.

  SKILL RULE 2 runs `bootstrap.py --trigger <Step>` from that overlay. Before
  2026.08.03.9 this reported the override as `sha256 MISMATCH` and hard-stopped
  for EVERY trigger, not just the overridden one, printing an instruction to
  abandon the run — contradicting SKILL rule 4 and Framework_DeliveryFooter §2A,
  which both promise a project-first run never halts.

  So: if a `.spec_provenance.json` written by spec_source.py sits beside the
  manifest, files it lists are reported as PROJECT-UNVERIFIED instead of
  MISMATCH, and do not halt.

  THIS IS NOT A BYPASS.
    - A listed file is still hashed, and must match the sha the RESOLVER
      recorded. Tampering with the overlay after resolution still HARD-STOPS.
    - Only `.md` specs may be listed. An engine can never be excused.
    - A file NOT listed that fails any check still HARD-STOPS, unchanged.
    - The completion banner says VERIFIED only when nothing was overridden;
      otherwise it says PARTIALLY VERIFIED and names every unverified spec.
  What is impossible, and is not attempted, is verifying an override against
  the repo: there is no reference to verify it against.

--trigger is optional and advisory: if given and known, the gate prints the
step's entry files SPLIT BY ROLE — .md specs are to be READ IN FULL; .py engines
are to be EXECUTED via `import` inside the spec's code blocks and must NOT be
read into context (an engine can be thousands of lines; reading it wastes the
session's context for zero benefit — the split exists because a route lists
BOTH kinds and the old single-line advisory said "read IN FULL" for all of
them). Verification always covers all files regardless of trigger.

--receipt (2026.11.02, GAP-2026-11-02-QUESTION-AND-FIGURE-FIDELITY P1) with --trigger prints
one READ RECEIPT line per routed .md spec — {spec, lines, sha256, end_sentinel} — into the
run log. Reading a spec in full is the framework's own rule; a session once worked from
"trimmed working copies" and nothing recorded it. The receipt makes the spec a run was
held to VISIBLE (the delivery footer repeats it); it cannot make skipped reading impossible.

READ CAPACITY (2026.11.06, GAP-2026-11-06-STEP7-SPEC-READ-CAPACITY). Measured 2026-11-06 on
the Claude cloud-session surface: a bash result of >= ~40,000 chars is diverted to a file the
session cannot read back whole; 300 lines / ~20 KB came back inline 43 times in a row; specs
cost 2.3 B/tok, not 4; a sub-agent holding the 870 KB Step 7 spec compacted SILENTLY at
~790,000 tok. So reading is served here, not improvised: `--read K` prints one chunk of
<= 300 lines / <= 28,000 B (spec_sections.chunk_plan) with READ-ANCHOR codes on chunk 1, every
8th and the last, and `--retention` checks that the session can still reproduce them — the
only observable sign that the spec is still in its context. The surface also has no
/mnt/project and stores attachments under /mnt/user-data/attachments: `--stage-inputs`,
`--stage-project-docs`, `--stage-doc` and `--stage-status` put the inputs where the specs read them. `--worker-report`
and `--worker-prompt` are the orchestrator/worker hand-off for Step 7 (OD-2026-11-06).
State lives in <cwd>/.read_state/. Paths are overridable for hermetic tests: FW_PROJECT_DIR,
FW_UPLOADS_DIR, FW_ATTACH_DIR, FW_HOME.

Usage:
    python3 bootstrap.py                     # verify whole framework
    python3 bootstrap.py --trigger MockDeliver
    python3 bootstrap.py --trigger MockCreate --receipt
    python3 bootstrap.py --trigger TestCreate --progress P --read K     # K = 1..N
    python3 bootstrap.py --retention "01=ABCDEFG 02=..." [--when after-read]
    python3 bootstrap.py --stage-inputs | --stage-project-docs | --stage-status | --stage-doc NAME --from PATH|--typed
    python3 bootstrap.py --self-test
"""
import argparse, hashlib, json, math, os, re, secrets, shutil, sys, time

def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def fail(msg):
    print(f"[HARD STOP] {msg}")
    print("Do NOT generate anything from memory or project knowledge. Stop here.")
    sys.exit(1)

def read_lines(path):
    with open(path, encoding="utf-8", newline="") as f:
        return [ln.rstrip("\n") for ln in f]

def ensure_compression_tools(trigger):
    """Best-effort provisioning of pngquant + optipng for TMAX (mode='max') runs.

    v2026.08.25 (GAP-2026-08-18-PYQCOMPRESS-UNDERCOMPRESSION, follow-up). The
    Framework_PYQCompress v2.0.0 governor palette-quantizes PNG output through
    corpus_io._quantize_png, which is strongest with the pngquant and optipng
    binaries and degrades gracefully to PIL FASTOCTREE without them (~10-20%
    weaker on PNG-heavy papers). The execution container resets every session,
    so the binaries must be provisioned at bootstrap or they are never there.

    THIS IS PROVISIONING, NOT VERIFICATION. It runs only AFTER the verify gate
    has passed, it is scoped to compression triggers so every other step pays
    zero wall time, and NO outcome here can change the gate's exit code or the
    .verified contract — a failed install is a quality note, never a halt,
    because the engine's PIL fallback keeps PYQCompress fully functional.
    """
    if trigger is not None and 'compress' not in trigger.lower():
        return                      # not a compression session — silent, zero cost
    import shutil as _sh
    import subprocess as _sp
    try:
        missing = [t for t in ('pngquant', 'optipng') if not _sh.which(t)]
        if not missing:
            print("[tools] pngquant + optipng present — TMAX runs at full strength")
            return
        r = _sp.run(['apt-get', 'install', '-y', '-qq'] + missing,
                    capture_output=True, timeout=180)
        if r.returncode != 0:
            _sp.run(['apt-get', 'update', '-qq'], capture_output=True, timeout=180)
            r = _sp.run(['apt-get', 'install', '-y', '-qq'] + missing,
                        capture_output=True, timeout=180)
        still = [t for t in ('pngquant', 'optipng') if not _sh.which(t)]
        if not still:
            print(f"[tools] installed {' + '.join(missing)} — TMAX runs at full strength")
        else:
            print(f"[tools] could not install {' + '.join(still)} — PYQCompress will "
                  f"run on the PIL fallback (correct output, ~10-20% weaker PNG "
                  f"compression). NOT a failure; the run proceeds.")
    except Exception as e:
        print(f"[tools] provisioning skipped ({type(e).__name__}) — PYQCompress will "
              f"run on the PIL fallback. NOT a failure; the run proceeds.")


def _session_class(progress_path, files_meta, trigger=None):
    # v2026.08.22.2 (GAP-2026-08-22-STEP9-READ-SET): Step 9's S0-3 law differs from
    # Step 5's §S8-0b on the UNKNOWN case — a fresh mock has no frozen batch plan
    # yet, and reading too little there can let a reduced read reach the end-of-mock
    # writer, so unknown -> FINAL for MockExplain/TestExplain. Step 5's fresh-corpus
    # NON-FINAL rule is unchanged.
    if trigger in ('MockExplain', 'TestExplain') and (
            not progress_path or not os.path.exists(progress_path)):
        return 'FINAL'
    # v2026.08.22.5 (GAP-1B-STEP7-READ-SET): Step 7's S1-0 law is the S0-3 shape,
    # not the §S8-0b shape — a fresh mock has no frozen batch plan yet (S3-16 builds
    # batch_state.json), and reading too little there can let a reduced read reach
    # the Final-Assembly writers, so unknown -> FINAL. With a batch_state.json the
    # plan itself decides: the session is FINAL iff the batch it will deliver is the
    # plan's last (current entry is_final, or remaining batches <= 1). A malformed
    # or schema-alien file is a corrupt state, not a fresh one -> FINAL.
    # v2026.08.22.7 (STEP6-READ-SET): Step 6's S0-READSET law. The progress
    # artefact IS blueprint.json — no file means B1 (read everything, it consumes
    # every input section AND delivers the skeleton per §14/§15); mocks complete
    # means B3 (read everything, it writes every closing output); in between is a
    # B2 batch, which works entirely from blueprint.json state -> NON-FINAL.
    # Malformed or schema-alien -> FINAL (corrupt state, not a fresh one).
    # v2026.08.23 (GAP-2026-08-23-PYQSCAN-SPECBUDGET): one-shot triggers. PYQDraft
    # and PYQApprove have no batch loop — their only session closes the books, and
    # under the generic fresh-corpus rule below (no progress file -> NON-FINAL) that
    # session would skip Framework_PYQCore.md's newly FINAL-only §11/§12 on the very
    # run that must consult them. One-shot => FINAL, unconditionally. The batched
    # PYQ routes are already safe both ways: a fresh PYQScan/PYQCount session is
    # genuinely NON-FINAL, and any session holding a scan/count progress file falls
    # to the schema-alien branch of the generic parser -> FINAL, the safe default.
    if trigger in ('PYQDraft', 'PYQApprove'):
        return 'FINAL'
    if trigger == 'MockBlueprint':
        if not progress_path or not os.path.exists(progress_path):
            return 'FINAL'
        try:
            bp = json.load(open(progress_path, encoding='utf-8'))
            n_done = len(bp['mocks'])
            n_total = int(bp['total_mocks'])
            if n_total > 0 and n_done < n_total:
                return 'NON-FINAL'
            return 'FINAL'
        except Exception:
            return 'FINAL'
    if trigger in ('MockCreate', 'TestCreate'):
        if not progress_path or not os.path.exists(progress_path):
            return 'FINAL'
        try:
            bs = json.load(open(progress_path, encoding='utf-8'))
            plan = bs['batch_plan']
            done = set(bs.get('batches_completed') or [])
            cur = bs.get('current_batch')
            remaining = [b for b in plan if b.get('batch_id') not in done]
            cur_entry = next((b for b in plan if b.get('batch_id') == cur), None)
            if len(remaining) <= 1 or (cur_entry or {}).get('is_final'):
                return 'FINAL'
            return 'NON-FINAL'
        except Exception:
            return 'FINAL'
    """FINAL vs NON-FINAL — Framework_MockTestAnalyse §S8-0b, Framework_PYQCore EC-P42.

    THE AXIS IS NOT FRESH vs RESUME. A session executes the same code whether it is
    session 1 or session 5; what decides which sections it reaches is whether it will
    CLOSE THE BOOKS. Routing on fresh/resume would leave session 1 of every one of the
    ~200 exams exactly as broken as the reference incident.

    Unknown -> FINAL. The default must be the SAFE one: reading too much costs a
    session, reading too little can let a reduced read reach a writer.
    """
    if not progress_path or not os.path.exists(progress_path):
        # FRESH CORPUS. GAP-2026-08-16, deployment review: this returned "FINAL", and
        # the model correctly followed the printed class — so session 1 of the very
        # first live run did a FULL read (552,313 B) when §S8-0b calls for the
        # NON-FINAL set. Measured on IIT_JAM_MATHEMATICS: both batches logged
        # spec_read_mode "full". The read-set fix did not engage on the session it was
        # designed for. It caused no harm only because the direct lane (EC-P43) had
        # removed all context pressure; on a connector-lane deployment session 1 would
        # be back at the original stall.
        # §S8-0b L6782 is the authority and says: "When no progress file exists the
        # corpus has not been enumerated yet, so the count is unknown; decide the class
        # immediately after PHASE A/A1b, which is the first moment it is knowable, and
        # read the NON-FINAL set until then." bootstrap now prints that instead of
        # contradicting it. The safe default is preserved where it belongs — an
        # UNREADABLE or malformed progress file still returns FINAL, because that is a
        # corrupt state rather than a fresh one.
        return "NON-FINAL"
    try:
        prog = json.load(open(progress_path, encoding="utf-8"))
    except Exception:
        # Unreadable/malformed progress file: FINAL. Reading too much costs a session;
        # reading too little can let a reduced read reach a writer.
        return "FINAL"
    meta = prog.get("_meta") or {}
    done = len(meta.get("papers_processed") or [])
    transport = meta.get("_transport") or {}
    # Tolerate the pre-v2.51.0 key for one release (EC-P38: a pre-patch progress file
    # is VALID INPUT and is never discarded).
    planned = transport.get("papers_planned", transport.get("papers_admitted")) or []
    deferred = transport.get("deferred_context") or []
    total = meta.get("total_papers") or (done + len(planned) + len(deferred))
    remaining = max(0, total - done)
    return "NON-FINAL" if remaining > 3 else "FINAL"


# ── GAP-2026-11-06-STEP7-SPEC-READ-CAPACITY ────────────────────────────────────────
# Production paths; each is overridable by environment so --self-test never touches them.
def _dir(var, default):
    return os.environ.get(var, default)

def project_dir():
    return _dir("FW_PROJECT_DIR", "/mnt/project")

def uploads_dir():
    return _dir("FW_UPLOADS_DIR", "/mnt/user-data/uploads")

def attach_dir():
    return _dir("FW_ATTACH_DIR", "/mnt/user-data/attachments")

def home_dir():
    return _dir("FW_HOME", "/home/claude")

def outputs_dir():
    return _dir("FW_OUTPUTS", "/mnt/user-data/outputs")


# ── 2026.11.12 (GAP-2026-11-12-HANDOVER-CHECKPOINT): the O3-3 CHECKPOINT as ONE deterministic command. A planned
# handover (GRADE_REQUEST, ROTATE) REFRESHES it to the current progress (`make`), so the next worker's RESTORE
# brings back exactly that progress — the batch in work survives; only a FAILED worker's unproven work is undone.
def _ckpt_work_files(exam, paper):
    import fnmatch
    h = home_dir()
    keep = (f"{exam}_M{paper}_chat_block.md", f"{exam}_M{paper}_worker_report.json")
    out = []
    if os.path.isdir(h):
        for n in sorted(os.listdir(h)):
            p = os.path.join(h, n)
            if os.path.isfile(p) and n not in keep and (n.startswith(f"{exam}_") or fnmatch.fnmatch(n, "q*_*.png")
                                                        or fnmatch.fnmatch(n, "q*_*.figspec.json")):
                out.append(n)
    return out


def _ckpt_output_files(exam):
    o = outputs_dir()
    return sorted(n for n in os.listdir(o) if os.path.isfile(os.path.join(o, n)) and n.startswith(f"{exam}_")) \
        if os.path.isdir(o) else []


def checkpoint_cmd(a):
    import shutil
    if not a.exam or not a.paper:
        return _refuse("--checkpoint needs --exam and --paper")
    ck = os.path.join(home_dir(), f"{a.exam}_M{a.paper}_checkpoint")
    if a.checkpoint == "make":
        if os.path.isdir(ck):
            shutil.rmtree(ck)
        os.makedirs(os.path.join(ck, "home"))
        os.makedirs(os.path.join(ck, "outputs"))
        w, o = _ckpt_work_files(a.exam, a.paper), _ckpt_output_files(a.exam)
        for n in w:
            shutil.copy2(os.path.join(home_dir(), n), os.path.join(ck, "home", n))
        for n in o:
            shutil.copy2(os.path.join(outputs_dir(), n), os.path.join(ck, "outputs", n))
        print(f"CHECKPOINT MADE: {len(w)} work file(s), {len(o)} output file(s) — {ck}")
        return 0
    if a.checkpoint == "restore":
        if not os.path.isdir(ck):
            print("CHECKPOINT: none — nothing to restore")
            return 0
        hw, ho = set(os.listdir(os.path.join(ck, "home"))), set(os.listdir(os.path.join(ck, "outputs")))
        for n in _ckpt_work_files(a.exam, a.paper):
            if n not in hw:
                os.remove(os.path.join(home_dir(), n))
        for n in _ckpt_output_files(a.exam):
            if n not in ho:
                os.remove(os.path.join(outputs_dir(), n))
        for n in hw:
            shutil.copy2(os.path.join(ck, "home", n), os.path.join(home_dir(), n))
        os.makedirs(outputs_dir(), exist_ok=True)
        for n in ho:
            shutil.copy2(os.path.join(ck, "outputs", n), os.path.join(outputs_dir(), n))
        shutil.rmtree(ck)
        print(f"CHECKPOINT RESTORED: {len(hw)} work file(s), {len(ho)} output file(s); checkpoint deleted")
        return 0
    if a.checkpoint == "drop":
        if os.path.isdir(ck):
            shutil.rmtree(ck)
        print("CHECKPOINT DROPPED")
        return 0
    print("CHECKPOINT: " + ("present" if os.path.isdir(ck) else "none"))
    return 0

READ_STATE_DIR = ".read_state"
STAGED_RECORD = ".staged.json"
# Fallback when SESSION_BUDGET.json is absent: the 2026-11-06 measurement (215,068 B of
# spec = 89,041 tok, 2.41 B/tok; 2.3 is the conservative divisor).
DEFAULT_BYTES_PER_TOKEN = 2.3
# Anchors: consonants only, so a code is never a word the model could "recall" by
# guessing; on chunk 1, every 8th chunk and the last, so a lost stretch of the read is
# caught wherever it falls.
ANCHOR_ALPHABET = "BCDFGHJKLMNPQRSTVWXZ"
ANCHOR_LEN = 7
ANCHOR_EVERY = 8
RETENTION_WHEN = ("after-read", "before-batch", "after-batch", "before-final", "handover")
# 2026.11.11 (GAP-2026-11-11-BATCH-VERIFICATION): GRADE_REQUEST — the worker hands the fresh blind grader /
# solver jobs of the batch it is writing to the orchestrator (a worker cannot start sub-agents), BEFORE the
# batch is delivered; ROTATE — the worker's room is short: its progress is on disk and a FRESH worker continues
# the same message (never a stop).
WORKER_STATES = ("BATCH_DELIVERED", "FINAL_BATCH_BUILT", "REVIEW_REQUEST", "GRADE_REQUEST", "ROTATE",
                 "PAPER_DELIVERED", "RETENTION_FAIL", "HARD_STOP")
WORKER_STATES_NEED_PARTS = ("REVIEW_REQUEST", "GRADE_REQUEST")
WORKER_STATES_NEED_BLOCK = ("BATCH_DELIVERED", "PAPER_DELIVERED", "HARD_STOP")
# The orchestrator prints the chat block with --worker-report show. Raised at integration
# (2026-11-06) from 400 / 30,000: the Final-Assembly response (S4-7 STEP D checklist + audit
# STDOUT + S13-9 handoff + footer) can exceed 400 lines. A tool result above ~40,000 chars is
# diverted by the harness to a file the session cannot read back whole (measured 2026-11-06),
# so `show` serves the block in PARTS of at most CHAT_BLOCK_PART_BYTES (whole lines):
# `--part P`, default 1. Every part is a normal inline result.
CHAT_BLOCK_MAX_LINES = 800
CHAT_BLOCK_MAX_BYTES = 60000
CHAT_BLOCK_PART_BYTES = 24000


def _block_parts(block):
    """Split a chat block into consecutive parts of whole lines, each <= CHAT_BLOCK_PART_BYTES
    (a single longer line is its own part). Joining the parts gives the block back exactly."""
    lines = block.splitlines(keepends=True)
    parts, cur, size = [], [], 0
    for ln in lines:
        b = len(ln.encode("utf-8"))
        if cur and size + b > CHAT_BLOCK_PART_BYTES:
            parts.append("".join(cur)); cur, size = [], 0
        cur.append(ln); size += b
    if cur or not parts:
        parts.append("".join(cur))
    return parts

# D-4: the FINAL line named Step 5's writer (section_rules.md) for EVERY trigger, so a
# Step 7 session was told it "may write section_rules.md" and nothing about Final Assembly.
FINAL_READ_MESSAGES = {
    "MockCreate": "This session may run Final Assembly and commit the registry.",
    "TestCreate": "This session may run Final Assembly and commit the registry.",
    "MockBlueprint": "This session may write the closing outputs.",
    "MockExplain": "This session may write the end-of-mock report.",
    "TestExplain": "This session may write the end-of-mock report.",
    "PYQExtract": "This session may write section_rules.md.",
}
FINAL_READ_DEFAULT = "This session may write final artefacts."

D2_TEXT = """PROJECT FILES ARE NOT MOUNTED ON THIS SURFACE. Stage them into {proj} now:
1. List the project's documents with the Projects tool (project_info).
2. Call project_read once for each document the step needs. Copy nothing by hand and do not
   re-type anything. (A .docx or .pdf held in the project is returned as extracted text only
   and cannot be staged: when the step needs that file itself, ask the user to attach it.)
3. Run  python3 bootstrap.py --stage-project-docs
   It takes every document you just read from this chat's own tool-result record and writes
   it byte for byte into {proj} (a document the tool saved as `local_file` is copied).
4. Only for a document step 3 lists under NOT STAGED:
   - the result gave `local_file`:  python3 bootstrap.py --stage-doc "<name>" --from "<local_file>"
   - the result was inline text: write that text, character for character, to
     {proj}/<name> with your file-writing tool, then
       python3 bootstrap.py --stage-doc "<name>" --typed
5. A document the user ATTACHED to this chat is already staged (listed above as STAGED
   ATTACHMENT) and wins over the project copy: do nothing for it.
6. Run  python3 bootstrap.py --stage-status  and continue only when it prints STAGING COMPLETE.
Sub-agents cannot read the project: staging is done in THIS chat, once per chat."""

# The worker prompt. Its commands, states and messages are Framework_MockTestOrchestrate.md's
# (O2-2, O3-1 to O3-8) word for word; keep the two in step. Under 60 lines.
WORKER_PROMPT = """You are a Step 7 WORKER (owner decision OD-2026-11-06): the Step 7 session of
Framework_MockTestCreate.md (MTC). You are governed by MTC AND by Framework_MockTestOrchestrate.md
PART B (O3-1 to O3-8); both are in your read. The user's trigger, verbatim:
  {trigger_text}
<T> = the trigger's step word (MockCreate or TestCreate); <E> = the exam code; <N> = the paper
number. BATCH STATE = {home}/<E>_M<N>_batch_state.json.
CHAT BLOCK FILE = {home}/<E>_M<N>_chat_block.md.

GROUND RULES (O3-1). Step 0 is ALREADY DONE: the verified, resolved framework is in
/tmp/fw_effective; work there (cd /tmp/fw_effective). Do NOT clone, do NOT re-run Step 0, do NOT
delete /tmp/fw or /tmp/fw_effective. Inputs are staged: project files in {proj}, chat
attachments in {up}. Never start a sub-agent, never call a file-delivery tool, never wait for
the user: your only reader is the orchestrator.

ORCHESTRATOR MESSAGE (O2-2). A worker that replaces another one receives, after a blank line at
the end of this prompt, the ORCHESTRATOR MESSAGE the replaced worker was handling; later messages
arrive as new messages to you. The first worker of a run receives no message: its prompt carries
the trigger. The messages (closed set, sent exactly as written):
  continue — delivery confirmed
  FINAL ASSEMBLY
  REVIEW RETURNED   (followed by one line per part: <part_dir> <the reviewer's line>)
  GRADE RETURNED    (followed by one line per job folder: <job_dir> <the reviewer's or adjudicator's line>)
  USER MESSAGE: <the user's message, verbatim>
In every worker `continue — delivery confirmed` IS the user's continue trigger (MTC S4-6, S4-5
CHECK 4) and `USER MESSAGE: <m>` is the user's message <m> for S4-6 (O3-1).

READ (O3-2). For K = 1..N, one call each, in order:
  python3 bootstrap.py --trigger <T> --progress <BATCH STATE> --read K
(omit --progress while the BATCH STATE does not exist). Never read a spec any other way, never
with a sed range above 300 lines, never open a tool-output file the harness diverted.
PYTHON (MTC S1-0R): session start `python3 bootstrap.py --session-start --exam <E> --paper <N> <trigger options>` (a paper in
progress RESUMES by itself); a `# RUN-BLOCK <ID>` block: `python3 bootstrap.py --run-section <ID> --exam <E> --paper <N>`;
any other block: save it as /home/claude/fwrun/<x>.py, run `python3 bootstrap.py --run-block <file> --exam <E> --paper <N>`.
TIMING (O3-4): `python3 bootstrap.py --timing-log read_start` before chunk 1 and `--timing-log read_end` after (a).
RETENTION (O3-3). Prove the read from memory (never open .read_state):
  python3 bootstrap.py --retention "<nn>=<code> ..." --when <W>
W = after-read (a), before-batch (b), after-batch (c), before-final (d; add --escalate for the
escalation read of O3-5), handover (before a GRADE_REQUEST or ROTATE report). CHECKPOINT (O3-3), always with the command
  python3 bootstrap.py --checkpoint make|restore|drop --exam <E> --paper <N>
`make` right after (b) passes; `drop` when the batch is recorded (S4-7 STEP E) or the correction has passed (c).
A PLANNED HANDOVER — GRADE_REQUEST or ROTATE — first proves retention (--when handover), then runs `make`
again (the checkpoint now holds the progress so far: the next worker's restore keeps the batch in work), then
reports. A FAIL at any point: report RETENTION_FAIL and stop (the next worker restores the CHECKPOINT: the work
since the last make, made without the spec in context, is undone).
{body}
END EVERY TURN (O3-4): write MTC's chat prints of this turn to the CHAT BLOCK FILE (plus, in a turn that delivers, the
lines `python3 bootstrap.py --timing-show --notes-once` prints, directly above the footer), then run
  python3 bootstrap.py --worker-report write --exam <E> --paper <N> --state <STATE> --batch <K> --of <M> --files "<paths>" --chat-file {home}/<E>_M<N>_chat_block.md
adding --review-parts "<dir1>,<dir2>" for REVIEW_REQUEST and GRADE_REQUEST (the job folders); --files ""
when the turn has no present_files call. STATE is one of BATCH_DELIVERED, FINAL_BATCH_BUILT, REVIEW_REQUEST,
GRADE_REQUEST, ROTATE, PAPER_DELIVERED, RETENTION_FAIL, HARD_STOP. Room short: save state, report ROTATE (never a
HARD STOP; {room_rule}). Final message, one line:
  WORKER DONE <STATE> batch K of M"""

WORKER_FIRST = """THIS TURN (first worker of the run): read (O3-2), prove (a), then execute MTC for ONE
response (O3-5): the session start, or one batch; a turn is cut only at FINAL_BATCH_BUILT,
REVIEW_REQUEST, GRADE_REQUEST and ROTATE. Prove (b) before authoring and (c) before S4-7 STEP E records the batch."""

WORKER_CONTINUE = """THIS TURN (--continue: the paper is in progress on disk): read (O3-2) and prove (a) first.
If {home}/<E>_M<N>_batch_state.json does not exist, write nothing and report HARD_STOP with the
WORKDIR-LOST chat block of O3-1. Otherwise O3-7: RESTORE first with `--checkpoint restore` (O3-3; a no-op when there is none; after a
planned handover it restores exactly the saved progress);
then, in every case, MTC's session start and S4-12, handling the ORCHESTRATOR MESSAGE at the end of
this prompt exactly as O3-7 says: for `continue — delivery confirmed` and `USER MESSAGE: ...`
S4-12's batch recovery ends after step 4c (no resume summary, no STOP) and MTC S4-6 is applied to
the message; `FINAL ASSEMBLY` enters S13 by S4-12's FINAL ASSEMBLY INTERRUPTED BEFORE THE REVIEW
rule; `REVIEW RETURNED` is O3-6 step 2 inside S4-12's REVIEW_RUNNING branch; `GRADE RETURNED` is S4-12's
BATCH IN VERIFICATION branch (append its lines — reviewer and `_adj` — to returned.txt, run S4-7 STEP A2 again; O3-9). Prove (b) and
(c) as in O3-3; a worker continuing a batch in verification runs `--checkpoint make` right after (a)."""


def _load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def _session_budget():
    return _load_json("SESSION_BUDGET.json") or {}


def _sha12(path):
    return sha256(path)[:12]


def _spec_sections():
    import spec_sections
    return spec_sections


def _routed_specs(trigger):
    M = _load_json("MANIFEST.json") or {}
    return [f for f in (M.get("routes") or {}).get(trigger) or [] if f.endswith(".md")]


def show_legacy_section(lid, spec_path):
    """2026.11.17 (P2b): print the LEGACY text a read does not serve (SPEC_SECTIONS legacy_ranges[id]) from the
    verified spec. 0 printed / 2 unknown id or stale map."""
    sec = _load_json("SPEC_SECTIONS.json") or {}
    name = os.path.basename(spec_path)
    info = (sec.get("files") or {}).get(name) or {}
    if not os.path.exists(spec_path) or sha256(spec_path) != info.get("sha256"):
        print(f"FW-NS: SPEC_SECTIONS.json does not describe {name} as it is on disk — run python3 bootstrap.py first.")
        return 2
    ent = next((x for x in info.get("legacy_ranges") or [] if x.get("id") == lid), None)
    if ent is None:
        print(f"FW-NS: no legacy text {lid} in {name} (known: "
              f"{[x.get('id') for x in info.get('legacy_ranges') or []]}).")
        return 2
    lines = open(spec_path, encoding="utf-8").read().split("\n")
    for a, b in ent["ranges"]:
        print(f"=== {lid} · {name} lines {a}-{b} (legacy — read only to interpret a paper begun on an earlier release) ===")
        print("\n".join(lines[a - 1:b]))
    return 0


# 2026.11.17 (P2c) — triggers whose read drops the other steps' blocks of a shared spec (SPEC_SECTIONS trigger_ranges)
# and (P2d) the paper-state features a Step 7 read may drop when the paper's own state proves them absent.
FEATURE_TRIGGERS = ("MockCreate", "TestCreate")


C_FEATURE_CUTS_R131 = True     # release 2026.12.16 R1.3.1 C1: 'stimulus' and 'nat' join 'figures' (False = 2026.12.15)


def _absent_features(trigger, progress_path):
    """P2d: the features this paper PROVES it does not have, from its own saved state; () when anything is unknown
    (no state yet, unreadable, no plan) — the default is to read. 'figures': batch_state has a batch_plan, its
    figural_qs is an empty dict, it has no organic slot (l2_sources empty), and no question in the answer key beside
    it carries a figure (figure_files / figure_dicts / figures), AND batch_state records figures_possible False (Create
    S3-16: neither a figural blueprint nor an organic exam — a paper begun on an earlier release has no such record and
    is served everything). R1.3.1 C1 — 'stimulus': batch_state features_possible.stimulus is False (Create S3-16: no
    passage and no data-interpretation set in the blueprint), stimulus_groups is {} and passage_linked_qs /
    cloze_linked_qs are empty; 'nat': features_possible.nat is False (nat_present false, declared AND derived) and no answer-key
    entry is numerical (qtype nat / numerical, or an answer_type other than option). A missing record means served."""
    if trigger not in FEATURE_TRIGGERS or not progress_path or not os.path.exists(progress_path):
        return ()
    try:
        bs = json.load(open(progress_path, encoding="utf-8"))
    except (OSError, ValueError):
        return ()
    if not isinstance(bs, dict) or not bs.get("batch_plan"):
        return ()
    cm = None
    kp = progress_path.replace("_batch_state.json", "_answer_key.json")
    if kp != progress_path and os.path.exists(kp):
        try:
            cm = (json.load(open(kp, encoding="utf-8")).get("concept_map") or {})
        except (OSError, ValueError, AttributeError):
            return ()
        if not isinstance(cm, dict):
            return ()
    out = []
    if _no_figures(bs, cm, progress_path):
        out.append("figures")
    if C_FEATURE_CUTS_R131:
        fp = bs.get("features_possible") if isinstance(bs.get("features_possible"), dict) else {}
        if (fp.get("stimulus") is False and bs.get("stimulus_groups") == {}
                and not bs.get("passage_linked_qs") and not bs.get("cloze_linked_qs")):
            out.append("stimulus")
        if fp.get("nat") is False and not any(
                isinstance(e, dict) and (str(e.get("qtype") or "").lower() in ("nat", "numerical")
                                         or str(e.get("answer_type") or "option").lower() != "option")
                for e in (cm or {}).values()):
            out.append("nat")
    return tuple(out)


# release 2026.12.18 R1.3.3 T-4 / T-6 (GAP-2026-12-08-R1.3.3-PLAN rev 2). C_ONDEMAND_R133: a MockCreate / TestCreate read
# leaves out the reference text spec_sections.ONDEMAND_CUTS names (the S4-11 hand checklist — the auditor's
# --layer1-report writes it now —, the §12 gate catalogue, the §18 glossary); --show-section <ID> / GLOSSARY:<gate> prints
# it. C_RESUME_SCOPE: a worker that RESUMES from disk is not served the session-start text spec_sections.RESUME_CUTS names
# (the engine ran it; the results are saved). Neither applies to a project-override spec (served as written), nor to an
# --escalate read (unchanged). False = the 2026.12.17 read.
C_ONDEMAND_R133 = True
C_RESUME_SCOPE = True


def _resumed_from_disk(progress_path):
    """True only when the paper's batch_state PROVES a finished session start: a batch_plan, a subtopic_by_qnum plan
    and at least one completed batch. Anything else (no file, unreadable, a first life) -> False: served in full."""
    if not progress_path or not os.path.exists(progress_path):
        return False
    try:
        bs = json.load(open(progress_path, encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return (isinstance(bs, dict) and bool(bs.get("batch_plan")) and isinstance(bs.get("subtopic_by_qnum"), dict)
            and bool(bs["subtopic_by_qnum"]) and isinstance(bs.get("batches_completed"), list)
            and bool(bs["batches_completed"]))


def _overridden_specs():
    """The spec files a project overrides in this overlay (.spec_provenance.json project_unverified)."""
    try:
        prov = json.load(open(".spec_provenance.json", encoding="utf-8")) if os.path.exists(".spec_provenance.json") else {}
        return {str((e or {}).get("file")) for e in (prov.get("project_unverified") or []) if isinstance(e, dict)}
    except (OSError, ValueError, AttributeError):
        return set()


def _read_scope(trigger, progress_path, specs):
    """R1.3.3 T-4 / T-6: the extra drop tokens of a session read — '@ondemand' and/or '@resume' — and the line that says
    so. ((), None) for another trigger, with the switches off, or when a routed spec carrying such text is overridden."""
    if trigger not in FEATURE_TRIGGERS:
        return (), None
    ss = _spec_sections()
    cut_files = set(getattr(ss, "ONDEMAND_CUTS", {})) | set(getattr(ss, "RESUME_CUTS", {}))
    if cut_files & _overridden_specs() & set(specs or ()):
        return (), "READ: a project-override spec is served as written (no on-demand / resume cut)."
    toks, say = [], []
    if C_ONDEMAND_R133 and getattr(ss, "ONDEMAND_CUTS", None):
        toks.append("@ondemand")
        say.append("the S4-11 hand checklist, the §12 gate catalogue and the §18 glossary are on demand (the auditor's "
                   "--layer1-report writes the checklist; print one with python3 bootstrap.py --show-section "
                   "S4-11 | S12 | GLOSSARY | GLOSSARY:<gate>)")
    if C_RESUME_SCOPE and getattr(ss, "RESUME_CUTS", None) and _resumed_from_disk(progress_path):
        toks.append("@resume")
        say.append("this paper resumes from disk, so the session-start sections the engine already ran are not served "
                   "(print one with --show-section <ID>, e.g. S3-18)")
    return tuple(toks), (("READ: " + "; ".join(say) + " (R1.3.3).") if say else None)


def show_text_section(sid, spec_path):
    """R1.3.3 T-4 / T-6: print reference text a read does not serve, from the verified spec. sid = an ONDEMAND id
    (S4-11, S12, GLOSSARY), GLOSSARY:<gate> (the §18 lines naming that gate: its table rows and definition paragraphs),
    or a '## ' / '### ' section id (e.g. S3-18, S0-OP-0). 0 printed / 2 unknown id or stale map. Never a stop."""
    sec = _load_json("SPEC_SECTIONS.json") or {}
    name = os.path.basename(spec_path)
    info = (sec.get("files") or {}).get(name) or {}
    if not os.path.exists(spec_path) or sha256(spec_path) != info.get("sha256"):
        print(f"FW-NS: SPEC_SECTIONS.json does not describe {name} as it is on disk — run python3 bootstrap.py first.")
        return 2
    lines = open(spec_path, encoding="utf-8").read().split("\n")
    od = info.get("ondemand_ranges") or {}
    sid = str(sid).strip()
    if sid.upper().startswith("GLOSSARY:"):
        gate = sid.split(":", 1)[1].strip().upper()
        rs = od.get("GLOSSARY") or []
        if not gate or not rs:
            print(f"FW-NS: no glossary in {name}." if not rs else "FW-NS: GLOSSARY:<gate> needs a gate, e.g. GLOSSARY:G-KEY.")
            return 2
        pat = re.compile(r"(?<![A-Z0-9-])" + re.escape(gate) + r"(?![A-Z0-9-])")
        hits = []
        for a, b in rs:
            i = a
            while i <= b:
                if pat.search(lines[i - 1]):
                    if lines[i - 1].lstrip().startswith("|"):
                        hits.append((i, i))
                    else:                                # the whole paragraph that names the gate
                        p0 = i
                        while p0 > a and lines[p0 - 2].strip():
                            p0 -= 1
                        p1 = i
                        while p1 < b and lines[p1].strip():
                            p1 += 1
                        hits.append((p0, p1))
                        i = p1
                i += 1
        if not hits:
            print(f"FW-NS: the §18 glossary has no entry for {gate} — the gate's own line in the Layer-1 report and "
                  f"--show-section S12 / S4-11 describe it.")
            return 2
        print(f"=== GLOSSARY:{gate} · {name} (§18; read only for this gate's fix) ===")
        seen = set()
        for a, b in hits:
            if (a, b) in seen:
                continue
            seen.add((a, b))
            print("\n".join(lines[a - 1:b]))
        return 0
    key = sid.upper()
    rs = next((v for k, v in od.items() if k.upper() == key), None)
    if rs is None:
        ss = _spec_sections()
        spans = info.get("sections") or []
        top = [sp for sp in spans if sp["title"].startswith("## ")]
        for sp in spans:
            if ss._title_matches(sp["title"], ("## " if sp["title"].startswith("## ") else "### ") + sid):
                if sp["title"].startswith("## "):
                    nxt = next((t["start"] for t in top if t["start"] > sp["start"]), info.get("lines", len(lines)) + 1)
                    rs = [[sp["start"], nxt - 1]]
                else:
                    rs = [[sp["start"], sp["end"]]]
                break
    if not rs:
        print(f"FW-NS: no section {sid} in {name} (on-demand ids: {sorted(od)}; or a '## ' / '### ' section id).")
        return 2
    for a, b in rs:
        print(f"=== {sid} · {name} lines {a}-{b} (reference — read when you need it) ===")
        print("\n".join(lines[a - 1:b]))
    return 0


def _no_figures(bs, cm, progress_path):
    """The 2026.11.17 'figures' proof (unchanged)."""
    if bs.get("figures_possible") is not False:        # Create S3-16 records it (figural blueprint / organic exam)
        return False
    if not (isinstance(bs.get("figural_qs"), dict) and not bs["figural_qs"]):
        return False
    if bs.get("l2_sources"):
        return False
    _bn = os.path.basename(progress_path)
    _m = re.match(r"(.+)_M\d+_batch_state\.json$", _bn)
    if _m:
        fmp = os.path.join(os.path.dirname(progress_path) or ".", f"{_m.group(1)}_fig_manifest.json")
        if os.path.exists(fmp):
            try:
                if (json.load(open(fmp, encoding="utf-8")).get("questions") or {}):
                    return False
            except (OSError, ValueError, AttributeError):
                return False
    if cm is not None and any(isinstance(e, dict) and (e.get("figure_files") or e.get("figure_dicts") or e.get("figures"))
                              for e in cm.values()):
        return False
    return True


def _plans(sec, specs, klass, trigger=None, drop_features=(), role=None):
    """{spec: [(start, end), ...]} read chunks for `klass`, or None for a spec the map
    does not describe (absent, or its sha differs: a stale map is never chunked). 2026.11.17: trigger (P2c) and
    drop_features (P2d) narrow the plan as spec_sections.read_plan describes; both default to nothing."""
    ss, out = _spec_sections(), {}
    for f in specs:
        try:
            # GAP-2026-11-13-STEP7-SPEED G-02: each entry is ONE read call — a list of segments packed within the caps
            # 2026.12.02 (Phase 1B — G6): a role cut (SPEC_SECTIONS role_ranges) drops text only another role executes
            out[f] = ss.pack_chunks(f, ss.chunk_plan(sec, f, klass, '.', trigger, drop_features, role))
        except (KeyError, ValueError, OSError):
            out[f] = None
    return out


def _attachments():
    """Regular, non-dot files under FW_ATTACH_DIR, recursively — ONE path per attachment
    name: when the user attached the same name more than once, the newest copy wins (an
    older copy is never staged over it and never re-raises the SURFACE notice)."""
    newest = {}
    for root, dirs, files in os.walk(attach_dir()):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in sorted(files):
            if f.startswith("."):
                continue
            p = os.path.join(root, f)
            if not os.path.isfile(p):
                continue
            name = _attachment_name(p)
            if name not in newest or os.path.getmtime(p) >= os.path.getmtime(newest[name]):
                newest[name] = p
    return sorted(newest.values())


def _attachment_name(path):
    # Measured 2026-11-06: chat attachments land as <session>/<8 hex>-<name>.
    return re.sub(r"^[0-9a-f]{8}-", "", os.path.basename(path))


def _unstaged_attachments():
    up = uploads_dir()
    return [p for p in _attachments()
            if not os.path.isfile(os.path.join(up, _attachment_name(p)))
            or sha256(os.path.join(up, _attachment_name(p))) != sha256(p)]


def surface_notice(trigger=None):
    """D1. Printed after a successful verify; never a stop."""
    if not os.path.isdir(project_dir()) or _unstaged_attachments():
        print("SURFACE: project files are not mounted on this surface (no /mnt/project) and/or "
              "attachments are\nstored under /mnt/user-data/attachments. RUN NOW, before "
              "reading any spec:\n  python3 bootstrap.py --stage-inputs --trigger "
              + (trigger or "<Step>   (the step the user asked for, e.g. TestCreate)"))


def _staged_record(proj):
    """The staging record of `proj`: a dict ({} when there is none yet), or None when the
    file exists but does not parse — a corrupt record must never be read as "nothing was
    attached" (the attachment-wins rule depends on it)."""
    path = os.path.join(proj, STAGED_RECORD)
    if not os.path.exists(path):
        return {}
    rec = _load_json(path)
    return rec if isinstance(rec, dict) else None


def _held(proj):
    """The staged files of `proj`: regular entries whose name does not start with a dot."""
    return sorted(f for f in (os.listdir(proj) if os.path.isdir(proj) else [])
                  if not f.startswith("."))


def _plain_name(name):
    """True for a bare file name — never a path, never '.', '..' or empty."""
    return bool(name) and name not in (".", "..") and os.path.basename(name) == name \
        and "/" not in name and "\\" not in name


def _copy_replacing(src, dst):
    """Byte copy; a read-only target is unlinked first (re-staging must never wedge)."""
    if os.path.exists(dst) and not os.access(dst, os.W_OK):
        os.unlink(dst)
    shutil.copyfile(src, dst)


def stage_inputs(trigger=None):
    proj, up = project_dir(), uploads_dir()
    os.makedirs(proj, exist_ok=True)
    os.makedirs(up, exist_ok=True)
    if _staged_record(proj) is None:
        # Corrupt record: drop it. Every attachment is recorded again just below.
        os.unlink(os.path.join(proj, STAGED_RECORD))
        print("NOTICE: the staging record was unreadable and has been rebuilt.")
    bad = []
    for src in _attachments():
        name = _attachment_name(src)
        dst = os.path.join(up, name)
        try:
            if not os.path.isfile(dst) or sha256(dst) != sha256(src):
                _copy_replacing(src, dst)
            print(f"STAGED ATTACHMENT {name} {os.path.getsize(dst)} B sha256 {_sha12(dst)}")
            # An attached file WINS over the project copy (the registry lane rule, applied to
            # every input): it is also placed in the project dir, byte for byte, so no step
            # needs the Projects tool for a file the user attached.
            if stage_doc(name, dst, False, mode="attachment", quiet=True) != 0:
                bad.append(name)
        except OSError as e:
            print(f"NOTICE: could not stage attachment {name} ({type(e).__name__}: {e}); "
                  f"continuing.")
    if bad:
        print(f"STAGING STOPPED: the attached file(s) {', '.join(bad)} failed the check printed "
              f"above. Ask the user to attach a correct copy; do not continue.")
        return 2
    held = _held(proj)
    rec = _staged_record(proj) or {}
    if all(rec.get(f, {}).get("mode") == "attachment" for f in held):
        print(D2_TEXT.format(proj=proj, up=up))
        pats = (_session_budget().get("project_inputs") or {}).get(trigger or "")
        if pats:
            print(f"THIS STEP ({trigger}) reads only these project documents — call "
                  f"project_read only for names matching:\n  " + "  ".join(pats)
                  + "\n  and skip any of them already listed above as STAGED ATTACHMENT.")
        else:
            print("Skip any document already listed above as STAGED ATTACHMENT. (Run "
                  "--stage-inputs with --trigger <Step> to see which documents the step reads.)")
    if any(f.startswith("Framework_") and f.endswith(".md") for f in held):
        print(f"NEXT: python3 spec_source.py --resolve --repo-dir /tmp/fw --project-dir {proj} "
              f"--overlay-dir /tmp/fw_effective && cd /tmp/fw_effective")
    else:
        print("NEXT: continue with rule 2a (bootstrap.py --trigger <Step>)")
    return 0


def _stage_invalid(name, reason):
    print(f"HARD STOP [HS:INPUT] STAGE-INVALID {name}: {reason} — re-read the document and "
          f"write it again.")
    return 2


def transcript_glob():
    return os.environ.get("FW_TRANSCRIPT_GLOB") or os.path.join(
        os.path.expanduser("~"), ".claude", "projects", "*", "*.jsonl")


def _project_read_results(obj):
    """Yield every Projects-tool `project_read` result found anywhere inside one transcript
    record: a JSON string {"method":"project_read","path":...,"content"|"local_file":...}."""
    if isinstance(obj, str):
        s = obj.lstrip()
        if s.startswith("{") and '"project_read"' in s[:80]:
            try:
                d = json.loads(s)
            except ValueError:
                return
            if isinstance(d, dict) and d.get("method") == "project_read" and d.get("path"):
                yield d
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _project_read_results(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _project_read_results(v)


def stage_project_docs():
    """GAP-2026-11-06 (measured): on a surface with no /mnt/project the Projects tool returns a
    document either as `local_file` (large) or INLINE in the tool result (seen up to 111,528
    chars). Re-typing an inline document is slow and can alter it. The session's own
    tool-result record on disk holds each result exactly, so the documents are staged from
    it byte for byte. The newest result per document wins. No record -> NOT STAGED (the
    session falls back to --stage-doc)."""
    import glob as _glob
    found = {}
    files = sorted(_glob.glob(transcript_glob()), key=os.path.getmtime)
    for f in files:
        try:
            fh = open(f, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                if "project_read" not in line:
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                for d in _project_read_results(rec):
                    found[d["path"]] = d
    if not found:
        print(f"NOT STAGED: no project_read result was found in this chat's tool-result "
              f"record ({transcript_glob()}). Use --stage-doc for each document (see "
              f"--stage-inputs).")
        return 2
    proj = project_dir()
    os.makedirs(proj, exist_ok=True)
    bad = []
    staged_rec = _staged_record(proj)
    if staged_rec is None:
        print("HARD STOP [HS:INPUT] STAGE-RECORD — the staging record is unreadable. Run "
              "python3 bootstrap.py --stage-inputs (it rebuilds the record), then this "
              "command again.")
        return 2
    for name in sorted(found):
        d = found[name]
        base = os.path.basename(name)
        if not _plain_name(base):
            print(f"NOT STAGED {name!r}: not a file name.")
            bad.append(repr(name))
            continue
        if staged_rec.get(base, {}).get("mode") == "attachment":
            print(f"KEPT ATTACHMENT {base} (the file attached to this chat wins over the "
                  f"project copy)")
            continue
        is_blob = d.get("file_kind") == "blob" and d.get("local_file")
        if not is_blob and base.lower().endswith((".docx", ".pdf", ".xlsx", ".pptx")):
            print(f"SKIPPED {base} (only its extracted text is available; when the step needs "
                  f"the file itself, ask the user to attach it)")
            continue
        if isinstance(d.get("content"), str) and not is_blob:
            tmp = os.path.join(proj, f".incoming_{secrets.token_hex(4)}")
            try:
                with open(tmp, "w", encoding="utf-8", newline="") as fh:
                    fh.write(d["content"])
                rc = stage_doc(base, tmp, False, mode="project-record")
            finally:
                if os.path.exists(tmp):
                    os.unlink(tmp)
        elif d.get("local_file") and os.path.isfile(d["local_file"]):
            rc = stage_doc(base, d["local_file"], False, mode="file")
        else:
            print(f"NOT STAGED {base}: its local_file is gone — call project_read for it again.")
            rc = 2
        if rc != 0:
            bad.append(base)
    if bad:
        print(f"NOT STAGED: {', '.join(bad)}")
        return 2
    return 0


def stage_doc(name, src, typed, mode=None, quiet=False):
    proj = project_dir()
    if not _plain_name(name):
        return _stage_invalid(name, "the name must be a plain file name, not a path")
    dst = os.path.join(proj, name)
    if os.path.isdir(dst):
        return _stage_invalid(name, f"{dst} is a directory")
    forced = mode
    if typed:
        mode = "typed"
        if not os.path.isfile(dst):
            return _stage_invalid(name, f"not found in {proj} — write it there first")
    else:
        if not src or not os.path.isfile(src):
            return _stage_invalid(name, f"source {src!r} not found")
        up = os.path.realpath(uploads_dir())
        mode = forced or ("attachment" if os.path.realpath(src).startswith(up + os.sep)
                          else "file")
    check = dst if typed else src
    data = open(check, "rb").read()
    if not data.strip():
        return _stage_invalid(name, "file is empty")
    if name.endswith(".json"):
        try:
            json.loads(data.decode("utf-8"))
        except ValueError as e:
            return _stage_invalid(name, f"not valid JSON ({e})")
    if name.endswith(".py"):
        try:
            compile(data, name, "exec")
        except (SyntaxError, ValueError) as e:
            return _stage_invalid(name, f"does not compile ({e})")
    os.makedirs(proj, exist_ok=True)
    if not typed:
        _copy_replacing(src, dst)
    rec_path = os.path.join(proj, STAGED_RECORD)
    rec = _staged_record(proj) or {}
    rec[name] = {"name": name, "mode": mode, "bytes": os.path.getsize(dst),
                 "sha256": sha256(dst)}
    with open(rec_path, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2)
    if not quiet:
        print(f"STAGED {mode} {name} {os.path.getsize(dst)} B sha256 {_sha12(dst)}")
    return 0


# R1.3.1 P-A2 (GAP-2026-12-07-R1.3.1-PLAN rev 2, D11) — the orchestrator heals an input stop once: --stage-status
# --settle waits (bounded) until the Project Files folder is SETTLED: not empty, the same listing at two polls in a row,
# and every Project Files name the input tray staged is back. stage_status() alone says COMPLETE on ONE file (the R1.3
# bench refilled 21 files in about a minute, twice). Never a stop by itself: NOT SETTLED -> Orchestrate O2-3 today's END.
C_INPUT_HEAL = True
SETTLE_POLL_S = 10
SETTLE_POLLS = 12          # at most 120 s


def _settle_listing(proj):
    out = {}
    for f in _held(proj):
        try:
            st = os.stat(os.path.join(proj, f))
        except OSError:
            continue
        out[f] = (st.st_size, st.st_mtime_ns)
    return out


def _tray_project_names():
    """The Project Files names the input tray staged last ({} when there is no tray record)."""
    try:
        import input_tray as _it
        rec = _load_json(os.path.join(_it.input_dir(), _it.RECORD_NAME)) or {}
        return {n for n, v in (rec.get("files") or {}).items() if isinstance(v, dict) and v.get("lane") == "project"}
    except Exception:                                   # noqa: BLE001
        return set()


def _input_heals_this_run(event="input_heal"):
    """`event` events logged since this run's last run_start (0 when there is no timing log). Never raises."""
    try:
        ev = [e for e in ((_load_json(_timing_path()) or {}).get("events") or []) if isinstance(e, dict)]
        last = max([i for i, e in enumerate(ev) if e.get("event") == "run_start"], default=-1)
        return sum(1 for e in ev[last + 1:] if e.get("event") == event)
    except Exception:                                   # noqa: BLE001
        return 0


def _note_restage():
    """Log input_restage in the run's timing log (only when one exists). True when written. Never raises."""
    try:
        p = _timing_path()
        log = _load_json(p)
        if not (isinstance(log, dict) and isinstance(log.get("events"), list)):
            return False
        log["events"].append({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": "input_restage"})
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(log, fh, indent=1)
        os.replace(tmp, p)
        return True
    except Exception:                                   # noqa: BLE001
        return False


def stage_status_settle(sleep=None, polls=None, poll_s=None):
    if not C_INPUT_HEAL:
        print("STAGE-STATUS: --settle is switched off in this release (C_INPUT_HEAL); use --stage-status.")
        return 2
    # once per run, held by the engine (Orchestrate O2-3 logs input_heal BEFORE --settle; a second heal is refused)
    if _input_heals_this_run() > 1:
        print("INPUT HEAL: already used in this run — Orchestrate O2-3: deliver nothing, print the CHAT BLOCK, END.")
        return 2
    sleep = time.sleep if sleep is None else sleep
    polls = SETTLE_POLLS if polls is None else polls
    poll_s = SETTLE_POLL_S if poll_s is None else poll_s
    proj, want = project_dir(), _tray_project_names()
    prev, why = None, "not polled"
    for i in range(max(1, int(polls))):
        if i:
            sleep(poll_s)
        cur = _settle_listing(proj)
        missing = sorted(want - set(cur))
        if not cur:
            why = f"{proj} holds no file"
        elif prev is None or cur != prev:
            why = f"{len(cur)} file(s), listing still changing"
        elif missing:
            why = f"{len(cur)} file(s); not back yet: {', '.join(missing)}"
        else:
            print(f"STAGING SETTLED — {len(cur)} file(s) in {proj} (stable over {poll_s} s"
                  + (f"; every one of the {len(want)} staged input name(s) is back" if want else "") + ")")
            return 0
        prev = cur
    rec = _staged_record(proj)
    if rec and _input_heals_this_run("input_restage") == 0 and _note_restage():
        # this chat staged its inputs itself (never a mounted Projects folder): stage them again ONCE per run (logged
        # input_restage; no timing log = no restage), then settle again
        print(f"STAGING NOT SETTLED after {max(1, int(polls))} poll(s) — {why}. This chat staged its inputs: run "
              f"python3 bootstrap.py --stage-inputs --trigger <Step>, follow it, then --stage-status --settle once more.")
        return 2
    print(f"STAGING NOT SETTLED after {max(1, int(polls))} poll(s) — {why}. Orchestrate O2-3: deliver nothing, print "
          f"the CHAT BLOCK, END.")
    return 2


def stage_status():
    proj = project_dir()
    held = _held(proj)
    if not held:
        print(f"HARD STOP [HS:INPUT] STAGING-EMPTY — {proj} holds no file. Run "
              f"python3 bootstrap.py --stage-inputs and follow it.")
        return 2
    rec = _staged_record(proj) or {}
    for f in held:
        print(f"  {f}  ({rec.get(f, {}).get('mode', 'present')})")
    typed = sum(1 for f in held if rec.get(f, {}).get("mode") == "typed")
    print(f"STAGING COMPLETE — {len(held)} file(s) in {proj} ({typed} typed from inline "
          f"project text)")
    return 0


# ── READ / RETENTION ──────────────────────────────────────────────────────────────
def _state_path(read_id):
    return os.path.join(READ_STATE_DIR, f"{read_id}.json")


def _pointer(role, escalate):
    return os.path.join(READ_STATE_DIR, f"current_{role}" + ("_escalate" if escalate else ""))


def _load_read(role, escalate, read_id):
    rid = read_id
    if not rid and os.path.exists(_pointer(role, escalate)):
        rid = open(_pointer(role, escalate), encoding="utf-8").read().strip()
    return _load_json(_state_path(rid)) if rid else None


def _save_read(st):
    with open(_state_path(st["read_id"]), "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2)


def _anchor_ks(n):
    return sorted({1, n} | {k for k in range(ANCHOR_EVERY, n, ANCHOR_EVERY)})


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _reread_cmd(st):
    cmd = f"python3 bootstrap.py --trigger {st['trigger']}"
    if st.get("progress"):
        cmd += f" --progress {st['progress']}"
    if st["role"] != "session":
        cmd += f" --role {st['role']}"
    return cmd + " --read 1" + (" --escalate" if st.get("escalate") else "")


def _new_read(args, role):
    """K=1: decide the class exactly as the budget block does, plan the chunks, mint the
    anchors and persist the read. Returns (state, None) or (None, exit_code)."""
    budget = _session_budget()
    sec = _load_json("SPEC_SECTIONS.json") or {}
    ss = _spec_sections()
    if role == "orchestrator":
        orch = ((budget.get("orchestrated") or {}).get(args.trigger) or {}).get("orchestrator_spec")
        if not orch:
            print(f"READ: trigger '{args.trigger}' is not orchestrated (SESSION_BUDGET.json); "
                  f"use the session read.")
            return None, 2
        specs, klass = [orch], "FINAL"
    else:
        specs = _routed_specs(args.trigger)
        klass = _session_class(args.progress, {}, trigger=args.trigger)
    if args.escalate:
        # One-way escalation: the class that matters is the one the session READ with,
        # not today's — by Final Assembly the plan says FINAL and would hide the omission.
        prior = _load_read("session", False, None)
        if not prior or prior.get("trigger") != args.trigger:
            print(f"ESCALATION: there is no session read for '{args.trigger}' to escalate — "
                  f"run the session read first (--read 1 without --escalate).")
            return None, 2
        klass = prior["class"]
        sfiles = sec.get("files") or {}

        def _merged(rs):
            out = []
            for a, b in sorted(tuple(r) for r in rs):
                if out and a <= out[-1][1] + 1:
                    out[-1][1] = max(out[-1][1], b)
                else:
                    out.append([a, b])
            return [tuple(r) for r in out]
        plans = {}
        for f in specs:
            info = sfiles.get(f)
            if not info or not os.path.exists(f) or sha256(f) != info.get("sha256"):
                plans[f] = None
                continue
            rs = (_merged(info.get("final_only_ranges") or [])
                  if klass == "NON-FINAL" and info.get("has_read_set") else [])
            # G-02: code run by bootstrap (ENGINE-RUN / RUN-BLOCK bodies) is never served, escalation included
            rs = ss._minus(rs, list(info.get("engine_ranges") or []) + list(info.get("run_block_ranges") or [])
                           + [r for x in (info.get("legacy_ranges") or []) for r in x["ranges"]])
            plans[f] = ss.pack_chunks(f, ss.chunk_ranges(f, rs))
    else:
        _drop = _absent_features(args.trigger, args.progress)
        if _drop:
            print(f"READ: this paper has no {', '.join(_drop)} (its saved state proves it) — the "
                  f"{', '.join(_drop)} sections are not served (P2d).")
        if role != "orchestrator":                      # R1.3.3 T-4 / T-6: on-demand text, resume scope
            _scope, _say = _read_scope(args.trigger, args.progress, specs)
            if _say:
                print(_say)
            _drop = tuple(_drop) + tuple(_scope)
        plans = _plans(sec, specs, klass, args.trigger, _drop, role)
    stale = [f for f in specs if plans[f] is None]
    if stale:
        fail(f"SPEC_SECTIONS.json does not describe {stale} as they are on disk. Re-run "
             f"python3 bootstrap.py (and spec_source.py --resolve in an overlay).")
    chunks = [{"file": f, "start": sg[0][0], "end": sg[-1][1], "segs": [list(x) for x in sg],
               "sha256": hashlib.sha256(ss.chunk_text_segs(f, sg).encode("utf-8")).hexdigest()}
              for f in specs for sg in plans[f]]
    if not chunks:
        if args.escalate:
            print("ESCALATION: nothing to read — this session read everything.")
            return None, 0
        print(f"READ: trigger '{args.trigger}' routes no spec.")
        return None, 2
    for k, c in enumerate(chunks, 1):
        c["k"] = k
    n = len(chunks)
    anchors = {f"{i:02d}": "".join(secrets.choice(ANCHOR_ALPHABET) for _ in range(ANCHOR_LEN))
               for i, _ in enumerate(_anchor_ks(n), 1)}
    st = {"read_id": args.read_id or secrets.token_hex(4), "trigger": args.trigger,
          "role": role, "class": klass, "escalate": bool(args.escalate),
          "progress": args.progress, "files": {f: sha256(f) for f in specs},
          "chunks": chunks, "anchor_chunks": _anchor_ks(n), "anchors": anchors,
          "served": [], "started": _now(), "finished": None, "checks": []}
    os.makedirs(READ_STATE_DIR, exist_ok=True)
    _save_read(st)
    with open(_pointer(role, args.escalate), "w", encoding="utf-8") as fh:
        fh.write(st["read_id"])
    return st, None


def _chunk_segs(c):
    """The segments of a read chunk (G-02 packed chunks carry 'segs'; an older read state has start..end only)."""
    return [tuple(x) for x in (c.get("segs") or [[c["start"], c["end"]]])]


def _chunk_body(c):
    return _spec_sections().chunk_text_segs(c["file"], _chunk_segs(c))


def cmd_read(args):
    if not args.trigger:
        print("READ: --read needs --trigger.")
        return 2
    if (not os.path.exists(".verified") and C_ENSURE_EFFECTIVE_VERIFIED
            and os.path.realpath(os.getcwd()) == os.path.realpath(_overlay_dir())):
        ensure_effective_verified()                     # R1.3.1 P-A4: verification, not Step 0 (O3-1 respected)
    if not os.path.exists(".verified"):
        fail("no .verified in this directory — run  python3 bootstrap.py --trigger "
             f"{args.trigger}  first; reads are served from the verified corpus only.")
    role = args.role
    if args.read == 1:
        st, rc = _new_read(args, role)
        if st is None:
            return rc
    else:
        st = _load_read(role, args.escalate, args.read_id)
        if st is None or st["trigger"] != args.trigger:
            print(f"READ: no current {role} read for '{args.trigger}' — start with --read 1.")
            return 2
    n, k = len(st["chunks"]), args.read
    if not 1 <= k <= n:
        print(f"READ: unknown chunk {k} — this read has chunks 1..{n}.")
        return 2
    expected = (st["served"][-1] + 1) if st["served"] else 1
    if k != expected and k not in st["served"]:
        print(f"WARNING READ ORDER: expected chunk {expected}")
    c = st["chunks"][k - 1]
    body = _chunk_body(c)
    if hashlib.sha256(body.encode("utf-8")).hexdigest() != c["sha256"]:
        fail(f"{c['file']} lines {c['start']}-{c['end']} changed since this read began. "
             f"Re-read from chunk 1: {_reread_cmd(st)}")
    sys.stdout.write(f"=== READ {st['read_id']} · chunk {k} of {n} · {c['file']} lines "
                     f"{c['start']}-{c['end']} ===\n")
    sys.stdout.write(body if body.endswith("\n") else body + "\n")
    print(f"=== END chunk {k} of {n} ===")
    if k in st["anchor_chunks"]:
        nn = f"{st['anchor_chunks'].index(k) + 1:02d}"
        print(f"<<READ-ANCHOR {nn} {st['anchors'][nn]} — remember this code; you will be "
              f"asked for it>>")
    if k not in st["served"]:
        st["served"].append(k)
    if k == n:
        st["finished"] = _now()
        tot = sum(len(_chunk_body(x).encode("utf-8")) for x in st["chunks"])
        role_flag = "" if role == "session" else f" --role {role}"
        esc_flag = " --escalate" if st["escalate"] else ""
        print(f"READ COMPLETE {st['read_id']}: {n} chunks, {tot} B. Now run:\n"
              f"  python3 bootstrap.py --retention \"<nn>=<code> ...\"{role_flag}{esc_flag}   "
              f"(all {len(st['anchors'])} anchors, from memory)")
    _save_read(st)
    return 0


def cmd_retention(args):
    st = _load_read(args.role, args.escalate, args.read_id)
    if st is None:
        print(f"RETENTION: no current {args.role} read — start one with --read 1.")
        return 2
    pairs = re.findall(r"(?<![0-9A-Z])(\d{2})=([A-Z]+)", args.retention.upper())
    given = {}
    for nn, code in pairs:
        # The same anchor given twice with different codes is a guess, not a recall.
        given[nn] = code if given.get(nn, code) == code else None
    wrong = sum(1 for nn, code in st["anchors"].items() if given.get(nn) != code)
    unread = len([c for c in st["chunks"] if c["k"] not in st["served"]])
    ok = wrong == 0 and unread == 0
    st["checks"].append({"when": args.when, "ts": _now(), "result": "PASS" if ok else "FAIL"})
    _save_read(st)
    m, n = len(st["anchors"]), len(st["chunks"])
    if ok:
        print(f"RETENTION: PASS {st['read_id']} ({m}/{m} anchors, {n}/{n} chunks) [{args.when}]")
        return 0
    never = f", {unread} chunk(s) never read" if unread else ""
    print(f"RETENTION: FAIL {st['read_id']} — {wrong} anchor(s) wrong or missing{never}. The "
          f"spec text is no longer (or was never fully) in this context. Re-read: "
          f"{_reread_cmd(st)} ... then continue from disk state (S4-12).")
    return 3


def cmd_read_receipts(args):
    st = _load_read(args.role, args.escalate, args.read_id)
    if st is None:
        print(f"READ RECEIPT: no current {args.role} read.")
        return 2
    res = [c["result"] for c in st["checks"]]
    ret = ("none" if not res else "FAIL" if res[-1] == "FAIL"
           else f"PASS {res.count('PASS')}×")
    for f in st["files"]:
        mine = [c for c in st["chunks"] if c["file"] == f]
        if not mine:
            continue
        spans = []
        for c in mine:
            for a, b in _chunk_segs(c):
                if spans and a == spans[-1][1] + 1:
                    spans[-1][1] = b
                else:
                    spans.append([a, b])
        print(f"READ RECEIPT {f} lines {','.join(f'{a}-{b}' for a, b in spans)} chunks "
              f"{mine[0]['k']}-{mine[-1]['k']} sha256 {st['files'][f][:12]} read_id "
              f"{st['read_id']} retention {ret}")
    return 0


# ── WORKER HAND-OFF (OD-2026-11-06) ───────────────────────────────────────────────
def _report_path(exam, paper):
    return os.path.join(home_dir(), f"{exam}_M{paper}_worker_report.json")


def _refuse(msg):
    print(f"WORKER REPORT REFUSED: {msg}")
    return 2


def _split_paths(text):
    """Comma-separated file paths. A file NAME may itself hold a comma (a paper slug built
    from a section name such as "Reasoning, General Intelligence"): pieces are joined back
    with their comma for as long as the joined text is not yet an existing file, so such a
    path is never cut in two. Paths that do not exist come back as their plain pieces."""
    pieces = [p for p in text.split(",")]
    out, i = [], 0
    while i < len(pieces):
        joined, j = pieces[i], i
        while not os.path.isfile(joined.strip()) and j + 1 < len(pieces):
            j += 1
            joined += "," + pieces[j]
        if os.path.isfile(joined.strip()):
            out.append(joined.strip()); i = j + 1
        else:
            if pieces[i].strip():
                out.append(pieces[i].strip())
            i += 1
    return out


# R1.3.1 P-A3 (GAP-2026-12-07-R1.3.1-PLAN rev 2, D10) — a worker whose last report is HARD_STOP [HS:INPUT] may take its
# work again after the orchestrator healed the inputs (Orchestrate O2-3 input heal, logged input_heal after the report):
# O2-5 condition 4 is met; rooms are decided as always. The re-sent work is prefixed INPUTS RESTORED: (O3-8).
C_INPUT_STOP_REUSE = True
_HS_TAG_RE = re.compile(r"\[HS:([A-Z]+)\]")


def _stop_code(block):
    """The LAST [HS:<CODE>] tag of a chat block (the worker appends its stop text after earlier lines), else None."""
    tags = _HS_TAG_RE.findall(str(block or ""))
    return tags[-1] if tags else None


def worker_report_write(a):
    if a.state not in WORKER_STATES:
        return _refuse(f"state {a.state!r} is not one of {', '.join(WORKER_STATES)}")
    absent = [n for n in ("exam", "paper", "batch", "of") if getattr(a, n) in (None, "")]
    if absent:
        return _refuse("missing " + ", ".join("--" + n for n in absent))
    paths = [os.path.abspath(p) for p in _split_paths(a.files or "")]
    missing = [p for p in paths if not os.path.isfile(p)]
    if missing:
        return _refuse(f"listed file(s) do not exist: {missing}")
    if a.chat_file and not os.path.isfile(a.chat_file):
        return _refuse(f"chat file {a.chat_file!r} does not exist")
    block = open(a.chat_file, encoding="utf-8", newline="").read() if a.chat_file else ""
    parts_given = [d.strip() for d in (a.review_parts or "").split(",") if d.strip()]
    if a.state in WORKER_STATES_NEED_PARTS and not parts_given:
        return _refuse(f"state {a.state} needs --review-parts")
    no_dir = [d for d in parts_given if not os.path.isdir(d)]
    if no_dir:
        return _refuse(f"review part folder(s) do not exist: {no_dir}")
    if len(block.splitlines()) > CHAT_BLOCK_MAX_LINES or len(block.encode("utf-8")) > CHAT_BLOCK_MAX_BYTES:
        return _refuse(f"chat block exceeds {CHAT_BLOCK_MAX_LINES} lines or "
                       f"{CHAT_BLOCK_MAX_BYTES:,} B")
    if not block.strip() and a.state in WORKER_STATES_NEED_BLOCK:
        return _refuse(f"chat block is empty; state {a.state} must carry one")
    rep = {"exam": a.exam, "paper": a.paper, "state": a.state, "batch": a.batch, "of": a.of,
           "files": [{"path": p, "exists": True, "bytes": os.path.getsize(p),
                      "sha256": sha256(p)} for p in paths],
           "chat_block": block,
           "review_parts": parts_given,
           "tokens_note": a.tokens_note, "written": _now()}
    if C_INPUT_STOP_REUSE and a.state == "HARD_STOP":
        rep["stop_code"] = _stop_code(block)              # R1.3.1 P-A3: the LAST [HS:<CODE>] tag, or None
    if a.state == "ROTATE":
        # 2026.11.11: the orchestrator never opens the BATCH STATE — bootstrap records its sha so two ROTATE
        # reports with no progress between them are visible (O2-3: handled as RETENTION_FAIL, never a loop)
        _bsp = os.path.join(home_dir(), f"{a.exam}_M{a.paper}_batch_state.json")
        rep["progress_sha"] = sha256(_bsp) if os.path.isfile(_bsp) else "none"
    os.makedirs(home_dir(), exist_ok=True)
    with open(_report_path(a.exam, a.paper), "w", encoding="utf-8", newline="") as fh:
        json.dump(rep, fh, indent=2, ensure_ascii=False)
    print(f"WORKER REPORT written: {_report_path(a.exam, a.paper)} — {a.state} batch "
          f"{a.batch} of {a.of}")
    return 0


def worker_report_show(a):
    path = _report_path(a.exam, a.paper)
    if a.exam in (None, "") or a.paper in (None, ""):
        print("HARD STOP [HS:INFRA] WORKER-REPORT-MISSING — --exam and --paper are required.")
        return 2
    rep = _load_json(path)
    newest = max((os.path.getmtime(f["path"]) for f in (rep or {}).get("files", [])
                  if os.path.exists(f["path"])), default=0)
    if rep is None or os.path.getmtime(path) < newest:
        print(f"HARD STOP [HS:INFRA] WORKER-REPORT-MISSING — {path} is absent or older than "
              f"a file it lists. The worker did not finish its turn; do not deliver.")
        return 2
    changed = [f["path"] for f in rep["files"]
               if not os.path.isfile(f["path"]) or sha256(f["path"]) != f["sha256"]]
    if changed:
        print(f"HARD STOP [HS:INFRA] WORKER-REPORT-STALE — file(s) the report lists are "
              f"missing or no longer the ones it recorded: {changed}. Do not deliver.")
        return 2
    print(f"WORKER REPORT {rep['exam']} M{rep['paper']} — STATE {rep['state']} — batch "
          f"{rep['batch']} of {rep['of']}")
    if C_INPUT_STOP_REUSE and rep["state"] == "HARD_STOP" and rep.get("stop_code"):
        print(f"STOP CODE: {rep['stop_code']}")
    print("FILES TO DELIVER (in this order):")
    for f in rep["files"]:
        print(f"  {f['path']}  ({f['bytes']} B)")
    if rep["state"] == "REVIEW_REQUEST":
        print(f"REVIEW PARTS: {', '.join(rep['review_parts'])}")
    if rep["state"] == "GRADE_REQUEST":
        print(f"GRADE JOBS: {', '.join(rep['review_parts'])}")
        _ww = _wide_wave_size()                         # R1.3.2 R2-2 (only after --wide-waves on in this run)
        if _ww and len(rep["review_parts"]) > int(_session_budget().get("parallel_jobs_max", 6) or 6):
            print(f"WAVE: start these {len(rep['review_parts'])} jobs in waves of up to {_ww} (R1.3.2 R2-2)")
    if rep["state"] == "ROTATE":
        print(f"PROGRESS: {rep.get('progress_sha', 'none')}")
    block = rep["chat_block"]
    if not block.endswith("\n"):
        block += "\n"
    parts = _block_parts(block)
    want = getattr(a, "part", None) or 1
    if want < 1 or want > len(parts):
        print(f"HARD STOP [HS:INFRA] WORKER-REPORT-PART — part {want} does not exist "
              f"(this chat block has {len(parts)} part(s)).")
        return 2
    print(f"----- CHAT BLOCK part {want} of {len(parts)} (print verbatim, nothing added, "
          f"nothing removed) -----")
    sys.stdout.write(parts[want - 1])
    print(f"----- END CHAT BLOCK part {want} of {len(parts)} -----")
    if want < len(parts):
        print(f"MORE: run the same command with --part {want + 1} and print that part "
              f"directly after this one, as one continuous block.")
    return 0


WORKER_STANDBY = """THIS TURN (STANDBY — Orchestrate O2-10): read (O3-2) with `--role standby` added to every --read call, prove
(a) with `--retention "<codes>" --role standby --when after-read`, run `python3 bootstrap.py --standby-ready`, reply
the one line `STANDBY READY` and wait. Touch nothing else: no session start, no checkpoint, no file under {home}.
A message starting `EARLY-WRITE b<K>`: do not promote; follow it, reply its one line, wait (R1.5b G-11). Any other
message: run `python3 bootstrap.py --promote-standby` (your read becomes the session read), prove (a) again (`--when
after-read`), then handle it as a --continue worker (`EARLY DRAFTS ON DISK:` = write your drafts, Create S4-7 STEP A):"""


# R1.3.1 P-A4 (GAP-2026-12-07-R1.3.1-PLAN rev 2, D4 / T8) — every worker reads in /tmp/fw_effective, but spec_source
# copies the repo there WITHOUT .verified (deliberately: an overlay is re-verified) and Step 0 verifies only /tmp/fw. The
# R1.3 bench's first worker read nothing ("no .verified in this directory"): 58,612 tokens, 51 s. The overlay is now
# verified (the full gate, provenance overrides included) before a worker prompt is printed and when a read in the
# overlay finds no marker — under an exclusive lock, because a verify run deletes .verified first and writes it last.
C_ENSURE_EFFECTIVE_VERIFIED = True


def _overlay_dir():
    return os.environ.get("FW_OVERLAY_DIR") or "/tmp/fw_effective"


def ensure_effective_verified(out=print):
    """0 when the overlay holds .verified (or verifies now, or does not exist — O2-7 decides that), 1 when its
    verification fails (Step 0's own stop for that condition, moved earlier). Never raises."""
    if not C_ENSURE_EFFECTIVE_VERIFIED:
        return 0
    ov = _overlay_dir()
    try:
        if not os.path.isdir(ov) or os.path.exists(os.path.join(ov, ".verified")):
            return 0
        import fcntl, subprocess
        with open(ov.rstrip("/") + ".verify.lock", "a") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            try:
                if os.path.exists(os.path.join(ov, ".verified")):
                    return 0                            # another process verified it while this one waited
                _bs = os.path.join(ov, "bootstrap.py")      # the overlay's own gate (a copy of this release's)
                r = subprocess.run([sys.executable, _bs if os.path.isfile(_bs) else os.path.abspath(__file__)],
                                   cwd=ov, capture_output=True, text=True, timeout=900)
                if r.returncode == 0 and os.path.exists(os.path.join(ov, ".verified")):
                    try:
                        fv = (_load_json(os.path.join(ov, ".verified")) or {}).get("framework_version")
                    except Exception:                   # noqa: BLE001
                        fv = None
                    out(f"VERIFY: {ov} had no .verified — verified now ({fv})")
                    return 0
                out((r.stdout or "")[-3000:] + (r.stderr or "")[-1000:])
                out(f"STEP 0: {ov} failed verification — run Step 0 again (SKILL rule 1)")
                return 1
            finally:
                fcntl.flock(lk, fcntl.LOCK_UN)
    except Exception as e:                              # noqa: BLE001
        out(f"VERIFY: could not verify {ov} ({type(e).__name__}: {e}) — run Step 0 again (SKILL rule 1)")
        return 1


def worker_prompt(trigger_text, cont, standby=False):
    if ensure_effective_verified() != 0:
        return 2
    body = (WORKER_STANDBY.format(home=home_dir()) + "\n" + WORKER_CONTINUE.format(home=home_dir())
            .replace("THIS TURN (--continue: the paper is in progress on disk): read (O3-2) and prove (a) first.\n", "")
            if standby else WORKER_CONTINUE.format(home=home_dir()) if cont else WORKER_FIRST)
    print(WORKER_PROMPT.format(trigger_text=trigger_text, proj=project_dir(), up=uploads_dir(),
                               home=home_dir(), body=body,
                               room_rule=("a message starting ROOM CHECKED: has room for this whole turn — carry it out "
                                          "and never report ROTATE for room in it" if C_ROOM_ONE_RULE
                                          else "a message starting ROOM CHECKED: RESEND has room — carry it out")))
    return 0


# ── WARM STANDBY (GAP-2026-11-13-STEP7-SPEED; Orchestrate O2-10) ────────────────────────────────────────────────
# A replacement worker reads the route WHILE the user reads the batch just delivered, so its read never adds to a
# batch's time. Its read is kept under the role 'standby' (its own pointer), so it can never replace the current
# worker's session read; --promote-standby makes it the session read when the orchestrator hands it the message.
STANDBY_FILE = "standby.json"



# ── R1.5b G-11 EARLY-WRITE (Orchestrate O2-10 step 4; Create S4-7 STEP A EARLY DRAFTS). A READY standby drafts batch b+1
# while batch b is in its STEP A2 loop; it runs no spec block and writes only its own drafts folder (final_assembly
# early_*). Every command here prints one line and returns 0; none is a stop. Frozen switch: bc.C_EARLY_WRITE.
EARLY_LOOP_UNIT_TOKENS = 94000     # one review loop of a standby turned worker (measured R0.5a loop; GAP rev 2 G-11 step 6)
EARLY_ENV = "FW_EARLY_WRITE"       # set by the standby on every command of its EARLY-WRITE turn (the batch it drafts)


def early_write_decide(bs, events, standby_ready, status, standby_tokens=None):
    """G-11 step 1 — {'decision': 'START' | 'NOT NEEDED', 'batch', 'line'}. START only when ALL hold: the paper froze
    C_EARLY_WRITE on; its difficulty mode is not 'br1'; batch b (current_batch) is not completed and is in its STEP A2
    loop (bv.batch == b and bv.round >= 1); batch b+1 exists in batch_plan; a standby of this run is READY; no early-write
    was started for b+1 in this run (timing event early_write_start); no valid drafts for b+1 are on disk (status);
    and the ROOM test: standby total (else ROOM_UNKNOWN_READ) + ROOM_AUTHORING_TOKENS + EARLY_LOOP_UNIT_TOKENS (+
    fa_work_unit_tokens when b+1 is the plan's last batch) <= rotate_tokens. Pure; never raises."""
    def no(why, k=None):
        return {"decision": "NOT NEEDED", "batch": k, "line": f"EARLY-WRITE: NOT NEEDED ({why})"}
    try:
        bs = bs if isinstance(bs, dict) else {}
        if not _r15_on(bs.get("r15_flags"), "C_EARLY_WRITE"):
            return no("switch off for this paper")
        if str(bs.get("difficulty_mode") or "br1") == "br1":
            return no("difficulty mode br1")
        plan = [b for b in (bs.get("batch_plan") or []) if isinstance(b, dict)]
        ids = [str(b.get("batch_id")) for b in plan]
        b = str(bs.get("current_batch") or "")
        done = {str(x) for x in (bs.get("batches_completed") or [])}
        if b not in ids or b in done:
            return no("no batch in work")
        i = ids.index(b)
        if i + 1 >= len(ids):
            return no("batch in work is the plan's last")
        k = ids[i + 1]
        bv = bs.get("bv") if isinstance(bs.get("bv"), dict) else {}
        if str(bv.get("batch")) != b or int(bv.get("round") or 0) < 1:
            return no(f"batch {b} is not in its review loop yet", k)
        if not standby_ready:
            return no("no READY standby", k)
        evs = [e for e in (events or []) if isinstance(e, dict)]
        last = max([j for j, e in enumerate(evs) if e.get("event") == "run_start"], default=-1)
        if any(e.get("event") == "early_write_start" and str(e.get("batch")) == k for e in evs[last + 1:]):
            return no(f"already started for batch {k}", k)
        if str(status or "NONE").startswith("READY"):
            return no(f"drafts for batch {k} are on disk ({status})", k)
        if standby_tokens is None and _r15_on(bs.get("r15_flags"), "C_EARLY_TOKEN_ASK") \
                and not _early_total_asked(evs):
            # R1.7: the R1.6 bench logged no standby total, so the room test priced the standby at ROOM_UNKNOWN_READ
            # (440,000 + 130,000 + 94,000 + 60,000 > 660,000) and EARLY-WRITE never started. Asked ONCE per standby:
            # the next check (logged with or without a total) decides exactly as R1.6 does.
            return {"decision": "ASK", "batch": k,
                    "line": f"EARLY-WRITE: TOKENS NEEDED b{k} — log `python3 bootstrap.py --timing-log worker_turn "
                            f"--reason STANDBY_READY --agent-tokens \"standby=<W>\"` (W = the standby's total your tool "
                            f"reported; none reported: omit --agent-tokens), then run `python3 bootstrap.py "
                            f"--early-write-check --exam <E> --paper <N>` once more"}
        bud = _session_budget()
        rot = int(bud.get("rotate_tokens", 660000) or 660000)
        fa = int(bud.get("fa_work_unit_tokens", 60000) or 60000) if i + 2 == len(ids) else 0
        w = int(standby_tokens) if standby_tokens is not None else ROOM_UNKNOWN_READ
        need = w + ROOM_AUTHORING_TOKENS + EARLY_LOOP_UNIT_TOKENS + fa
        if need > rot:
            return no(f"room: standby {w:,} + {ROOM_AUTHORING_TOKENS:,} + {EARLY_LOOP_UNIT_TOKENS:,}"
                      + (f" + {fa:,}" if fa else "") + f" > rotate {rot:,}", k)
        return {"decision": "START", "batch": k,
                "line": f"EARLY-WRITE: START b{k} — send the standby, IN THE BACKGROUND, the output of `python3 bootstrap.py "
                        f"--early-write-prompt {k} --exam <E> --paper <N>`, then log `--timing-log early_write_start "
                        f"--batch {k}` (room {need:,} <= {rot:,})"}
    except Exception as ex:                             # noqa: BLE001
        return no(f"not decided: {type(ex).__name__}")


def _early_total_asked(events):
    """R1.7 — True when a standby reply (worker_turn, reason STANDBY_*) was logged after the newest standby
    worker_start of this run, with or without a total: the TOKENS NEEDED ask is never repeated for that standby. Pure."""
    try:
        evs = [e for e in (events or []) if isinstance(e, dict)]
        last = max([j for j, e in enumerate(evs) if e.get("event") == "run_start"], default=-1)
        st = max([j for j, e in enumerate(evs) if j > last and e.get("event") == "worker_start"
                  and str(e.get("agent")) == "standby"], default=last)
        return any(e.get("event") == "worker_turn"
                   and str(e.get("reason") or "").upper().replace(" ", "_").startswith("STANDBY")
                   for e in evs[st + 1:])
    except Exception:                                   # noqa: BLE001
        return True


def _early_standby_tokens(events):
    """The newest standby total logged in this run (after the last standby worker_start), else None. Pure."""
    evs = [e for e in (events or []) if isinstance(e, dict)]
    last = max([j for j, e in enumerate(evs) if e.get("event") == "run_start"], default=-1)
    w = None
    for e in evs[last + 1:]:
        if e.get("event") == "worker_start" and str(e.get("agent")) == "standby":
            w = None
        for kk, nn in (e.get("agents") or []):
            if kk == "standby":
                try:
                    w = int(nn)
                except (TypeError, ValueError):
                    pass
    return w


def _early_ctx(exam, paper):
    bs = _load_json(os.path.join(home_dir(), f"{exam}_M{paper}_batch_state.json")) or {}
    evs = (_load_json(_timing_path()) or {}).get("events") or []
    return bs, evs


def early_write_check(exam, paper, out=print):
    try:
        import final_assembly as _fa11
        bs, evs = _early_ctx(exam, paper)
        _ready = bool(_standby_state()[0])
        k0 = early_write_decide(bs, evs, True, "NONE").get("batch")
        st = _fa11.early_status(exam, paper, k0, home_dir()) if k0 else "NONE"
        d = early_write_decide(bs, evs, _ready, st, _early_standby_tokens(evs))
        out(d["line"].replace("<E>", str(exam)).replace("<N>", str(paper)))
    except Exception as ex:                             # noqa: BLE001
        out(f"EARLY-WRITE: NOT NEEDED (not decided: {type(ex).__name__})")
    return 0


EARLY_WRITE_PROMPT = """EARLY-WRITE b{k} — Orchestrate O2-10 step 4 / Create S4-7 STEP A EARLY DRAFTS. This is NOT an ORCHESTRATOR MESSAGE:
do NOT run --promote-standby, do NOT run a session start, a checkpoint, a worker report or any --run-section. You
draft batch {k} ONLY, from the specification you have read, while batch {b} is being reviewed by another worker.
Start EVERY command of this turn with `{env}={k} ` (for example `{env}={k} python3 bootstrap.py ...`); never `export` it.
1. `{env}={k} python3 bootstrap.py --early-write-brief {k} --exam {exam} --paper {paper}` prints each slot of batch {k}:
   its q, subtopic, band, planned shape, key position, figure grant and author packet (the S4-7.1 packet).
2. For each slot, in order: author the question exactly as Create S4-7 STEP A asks (one question against its packet;
   the key at its key position; a figure slot's figure as the structure specification STEP A will render — never a
   rendered file), as ONE JSON object holding everything STEP A will write for it, saved to a file of your own under
   /home/claude/fw_early/, then `{env}={k} python3 bootstrap.py --early-draft-save {k} --q <q> --draft-file <that file>
   --exam {exam} --paper {paper}`.
3. Write nothing else: never the batch state, the answer key, the docx, the registry, a figure under /home/claude, a
   job folder or the timing log (MANDATE 0: no question content in your reply).
4. Reply the one line `EARLY DRAFTS READY b{k} <saved> of <slots>` and wait. The next message is an ORCHESTRATOR
   MESSAGE: handle it as your standby prompt says (promote, then the --continue worker); STEP A then writes your valid
   drafts through the normal path (`--early-drafts {k}`).
A command that refuses (EARLY-WRITE: ... AMBER) is never a stop: save what you can and reply."""


def early_write_prompt(k, exam, paper, out=print):
    bs, _evs = _early_ctx(exam, paper)
    b = str(bs.get("current_batch") or "?")
    out(EARLY_WRITE_PROMPT.format(k=k, b=b, env=EARLY_ENV, exam=exam, paper=paper))
    return 0


def early_env_refusal(cmd):
    """G-11 step 4 — a command a standby in EARLY-WRITE mode must never run: one AMBER line (never a stop) when the
    environment carries FW_EARLY_WRITE; None otherwise."""
    if os.environ.get(EARLY_ENV):
        return (f"EARLY-WRITE: {cmd} refused in EARLY-WRITE mode ({EARLY_ENV}={os.environ.get(EARLY_ENV)}) — "
                f"drafts go only through --early-draft-save; outside the EARLY-WRITE turn run `unset {EARLY_ENV}` "
                f"and repeat the command (AMBER, never a stop)")
    return None


def early_cmd(args, out=print):
    """--early-write-brief / --early-draft-save / --early-drafts / --early-status. Each prints and returns 0 or 3 (a
    refusal is AMBER, never a stop)."""
    import final_assembly as _fa11
    exam, paper, home = args.exam, str(args.paper or "").lstrip("Mm"), home_dir()
    if not exam or not paper.isdigit():
        out("EARLY-WRITE: --exam <E> and --paper <N> are required (AMBER)")
        return 3
    if args.early_write_brief is not None or args.early_draft_save is not None:
        k = str(args.early_write_brief if args.early_write_brief is not None else args.early_draft_save)
        if os.environ.get(EARLY_ENV) != k:
            out(f"EARLY-WRITE: refused — run it as `{EARLY_ENV}={k} python3 bootstrap.py ...` (AMBER, never a stop)")
            return 3
        if args.early_write_brief is not None:
            man = _load_json(os.path.join(home, f"{exam}_subtopic_manifest.json")) or {}
            r = _fa11.early_write_brief(exam, paper, k, home, manifest=man)
            out(json.dumps(r, ensure_ascii=False, default=str) if r.get("ok")
                else f"EARLY-WRITE: no brief ({r.get('why')}) — reply `EARLY DRAFTS READY b{k} 0 of 0` (AMBER)")
            return 0 if r.get("ok") else 3
        try:
            rec = json.load(open(args.draft_file, encoding="utf-8"))
        except (OSError, ValueError, TypeError) as ex:
            out(f"EARLY-WRITE: draft file not read ({type(ex).__name__}) (AMBER)")
            return 3
        ok, line = _fa11.early_draft_save(exam, paper, k, str(args.q), rec, home)
        out(line + ("" if ok else " (AMBER)"))
        return 0 if ok else 3
    if args.early_drafts is not None:
        v = _fa11.early_drafts_valid(exam, paper, str(args.early_drafts), home)
        out(v["line"])
        if v["valid"]:
            out(json.dumps(v["valid"], ensure_ascii=False, default=str))
        return 0
    out(f"EARLY-STATUS b{args.early_status}: {_fa11.early_status(exam, paper, str(args.early_status), home)}")
    return 0


def standby_ready(args):
    st = _load_read("standby", False, None)
    ok = bool(st) and len(set(st.get("served") or [])) >= len(st.get("chunks") or []) and bool(st.get("chunks")) \
        and [c.get("result") for c in (st.get("checks") or [])][-1:] == ["PASS"]
    if not ok:
        print("STANDBY: NOT READY — the standby read is missing, incomplete or not proved (RETENTION: PASS).")
        return 3
    os.makedirs(READ_STATE_DIR, exist_ok=True)
    with open(os.path.join(READ_STATE_DIR, STANDBY_FILE), "w", encoding="utf-8") as fh:
        json.dump({"read_id": st["read_id"], "class": st.get("class"), "ready": _now()}, fh)
    print(f"STANDBY READY {st['read_id']} ({st.get('class')} read)")
    return 0


def _read_state_dirs():
    """B1 — where a standby's read state can be: this folder's .read_state, then the overlay's (the orchestrator may run
    in /tmp/fw while every worker and standby reads in /tmp/fw_effective). Switched off: this folder only."""
    dirs = [READ_STATE_DIR]
    if C_STANDBY_HINT_K_FIX:
        ov = os.path.join(_overlay_dir(), READ_STATE_DIR)
        if os.path.realpath(ov) != os.path.realpath(READ_STATE_DIR):
            dirs.append(ov)
    return dirs


def _standby_state():
    """(ready, pointer_exists, rec) for the warm standby, from the first read-state folder that knows it."""
    pointer, first = False, None
    for d in _read_state_dirs():
        rec = _load_json(os.path.join(d, STANDBY_FILE))
        p = os.path.join(d, "current_standby")
        rid = open(p, encoding="utf-8").read().strip() if os.path.exists(p) else None
        pointer = pointer or bool(rid)
        st = _load_json(os.path.join(d, f"{rid}.json")) if rid else None
        if rec and st and st.get("read_id") == rec.get("read_id"):
            return True, pointer, rec
        first = first or rec
    return False, pointer, None


def standby_status(args):
    _ready, _ptr, rec = _standby_state()
    if _ready and rec:
        print(f"STANDBY: READY {rec['read_id']} ({rec.get('class')} read, ready {rec.get('ready')})")
        return 0
    print("STANDBY: NONE")
    return 1


def promote_standby(args):
    rec = _load_json(os.path.join(READ_STATE_DIR, STANDBY_FILE))
    st = _load_read("standby", False, None)
    if not (rec and st and st.get("read_id") == rec.get("read_id")):
        print("STANDBY: nothing to promote — read the route as a --continue worker does (O3-2).")
        return 2
    st["role"] = "session"
    _save_read(st)
    with open(_pointer("session", False), "w", encoding="utf-8") as fh:
        fh.write(st["read_id"])
    for f in (_pointer("standby", False), os.path.join(READ_STATE_DIR, STANDBY_FILE)):
        if os.path.exists(f):
            os.remove(f)
    print(f"STANDBY PROMOTED: {st['read_id']} is the session read ({st.get('class')}).")
    return 0


# ── TIMING (GAP-2026-11-13-STEP7-SPEED G-14) ────────────────────────────────────────────────────────────────────
# One event log per paper, /home/claude/<E>_M<N>_timing.json, appended by the orchestrator (sub-agent start/return,
# user continue, delivery) and by the worker (read, review rounds); --timing-show turns it into one line per batch
# and names the slowest phase of a batch or Final Assembly over its SESSION_BUDGET.json target. Never a stop.
TIMING_FILE = "fw_run_timing.json"     # one Step 7 run at a time per chat (Orchestrate O2-1)


def _timing_path():
    return os.path.join(home_dir(), TIMING_FILE)


def timing_log(args):
    """R1.5b (G-11 E11-15): one timing-log write at a time — the read-modify-write below runs under an exclusive lock on
    <log>.lock, so two processes (the orchestrator and a background job) can never lose an event. Never a stop."""
    _lk15 = None
    try:
        import fcntl as _fc15
        _lk15 = open(_timing_path() + ".lock", "a")
        _fc15.flock(_lk15, _fc15.LOCK_EX)
    except (OSError, ImportError):                      # no lock possible (no home yet): write as before
        if _lk15 is not None:
            _lk15.close()
        _lk15 = None
    try:
        return _timing_log_body(args)
    finally:
        if _lk15 is not None:
            try:
                _fc15.flock(_lk15, _fc15.LOCK_UN)
            finally:
                _lk15.close()


def _timing_log_body(args):
    p = _timing_path()
    log = _load_json(p) or {"events": []}
    ev = {"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": args.timing_log}
    if args.batch is not None:
        ev["batch"] = args.batch
    if args.tokens is not None:
        ev["tokens"] = args.tokens
    # 2026.12.01 (Phase 1A, GAP-2026-11-23-TOKEN-TELEMETRY): which sub-agent an event is about, why a worker started,
    # and the token totals the sub-agent tool reported — logged on calls the orchestrator already makes. Never a stop.
    if getattr(args, "agent", None):
        ev["agent"] = args.agent
    if getattr(args, "reason", None):
        ev["reason"] = str(args.reason)
    _ms = []
    _ag, _bad = parse_agent_tokens(getattr(args, "agent_tokens", None), _ms)
    if _ag:
        ev["agents"] = _ag
    if _ms:
        ev["agent_ms"] = _ms                            # R1.3.2 R2-4: per-job durations (measurement only)
    if _bad:
        print(f"TIMING: ignored --agent-tokens item(s) {_bad} (expected <kind>=<tokens>, kind one of "
              f"{', '.join(USAGE_AGENT_KINDS)}) — logged the rest; never a stop.")
    if (C_ROTATE_CARRY_TOTAL and ev["event"] == "worker_start" and str(ev.get("reason") or "") == "rotate"
            and not _ag and str(ev.get("agent") or "worker") != "standby"):
        # R1.3.1 B6.2: the rotated-out worker reported no final total — carry its newest known one (printed "≥")
        try:
            _ct = None
            _evs_b6 = [e for e in (log.get("events") or []) if isinstance(e, dict)]
            _last_b6 = max([i for i, e in enumerate(_evs_b6) if e.get("event") == "run_start"], default=0)
            for _e in _room_life(_evs_b6[_last_b6:]):
                _w = _room_worker_total(_e)
                if _w is not None:
                    _ct = _w
            if _ct is not None:
                ev["carried_total"], ev["basis"] = _ct, "last_known"
        except Exception:                               # noqa: BLE001
            pass
    if (C_ROOM_FRESH_GUARD and ev["event"] == "worker_start" and str(ev.get("reason") or "") == "room"
            and str(ev.get("agent") or "worker") != "standby"):
        _dec = fresh_guard_decision(log.get("events") or [])
        if _dec in ("REUSE", "STANDBY"):                # R1.3.3 T-1: the numbers did not ask for a fresh worker
            log.setdefault("events", []).append({"t": ev["t"], "event": "fresh_refused", "decision": _dec})
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(log, fh, indent=1)
            _to = ("send the message to the worker (O2-5)" if _dec == "REUSE"
                   else "send the message to the READY standby (O2-10)")
            print(f"FRESH WORKER REFUSED: the room line said {_dec} — start no worker; {_to}. Holding a newer worker "
                  f"total? Run python3 bootstrap.py --worker-room <message> --w <it> first and follow that line. The "
                  f"worker can no longer be resumed (O2-5 condition 1)? Log --reason resume instead and start the fresh "
                  f"worker — never refused. (Orchestrate O2-11; never a stop)")
            return 0
    _nj = _jobs_count(getattr(args, "jobs", None))      # R1.3 T6: the jobs this request started (jobs_start only)
    if _nj is not None and ev["event"] == "jobs_start":
        ev["jobs"] = _nj
    if C_TURN_BACKFILL:
        turn_backfill(log.setdefault("events", []), ev)
    log.setdefault("events", []).append(ev)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(log, fh, indent=1)
    print(f"TIMING logged: {ev['event']} {ev['t']}")
    try:                                                # R1.3 T6 / T5 — report lines only; never a stop
        if ev["event"] == "jobs_return":
            for _ln in jobs_tokens_check(log.get("events") or []):
                print(_ln)
        elif ev["event"] == "jobs_start":
            if C_STALE_NOW:                             # R1.8: say it when it happens, not only in the run report
                _stl = worker_total_stale_now(log.get("events") or [])
                if _stl:
                    print(_stl)
            standby_hint(log.get("events") or [])
    except Exception:                                   # noqa: BLE001
        pass
    return 0


C_STALE_NOW = True              # R1.8 (release 2026.12.26): a jobs_start whose worker total repeats the previous jobs_start's
#                                 after sub-agents returned prints one USAGE STALE NOW line at once (R1.7 bench: 350,256 logged
#                                 at 6 jobs_start events; the run report saw it only at the end). Report line only.


def worker_total_stale_now(events):
    """R1.8 — one line when the NEWEST event is a jobs_start whose worker total equals the previous jobs_start's total of
    the same worker life with a jobs_return in between (worker_totals_stale's rule, for the event just logged); else
    None. Pure; never raises."""
    try:
        evs = [e for e in (events or []) if isinstance(e, dict)]
        if not evs or str(evs[-1].get("event") or "") != "jobs_start":
            return None
        w = _room_worker_total(evs[-1])
        if w is None:
            return None
        ret, seen_js = False, False                     # ret: a jobs_return since the PREVIOUS jobs_start (any)
        for e in reversed(evs[:-1]):
            ev = str(e.get("event") or "")
            if ev in ("worker_start", "standby_used", "run_start"):
                return None
            if ev == "jobs_return" and not seen_js:
                ret = True
                continue
            if ev == "jobs_start":
                seen_js = True
                p = _room_worker_total(e)
                if p is None:
                    continue                            # the compared total is the newest one logged (as the report)
                if p == w and ret:
                    return (f"USAGE STALE NOW: worker total {w:,} repeats the previous jobs_start's after sub-agents "
                            f"returned — log the total the tool reported for the worker's LAST turn (Orchestrate O2-3; "
                            f"kept as logged, never a stop)")
                return None
        return None
    except Exception:                                   # noqa: BLE001
        return None


C_TURN_BACKFILL = True          # R1.5c (release 2026.12.23): a worker_turn logged with no total takes the worker total of
#                                 the jobs_start / delivered / final_assembly that follows it (R1.5b bench: 13 of 22
#                                 worker_turn lines had no total while the next event carried one). Log annotation only.
TURN_BACKFILL_MAX_S = 300


def turn_backfill(events, ev):
    """R1.5c — when ev (about to be logged) is a jobs_start / delivered / final_assembly carrying a worker total and the
    newest logged event is a worker_turn with no agents logged at most TURN_BACKFILL_MAX_S earlier, copy that total onto
    the worker_turn (agents worker=<W>, backfilled=<ev's event>). Changes only that worker_turn; returns True when it did.
    Never raises."""
    try:
        if not isinstance(ev, dict) or ev.get("event") not in ("jobs_start", "delivered", "final_assembly"):
            return False
        w = _room_worker_total(ev)
        if w is None or not events or not isinstance(events[-1], dict):
            return False
        last = events[-1]
        if last.get("event") != "worker_turn" or last.get("agents"):
            return False
        if not _room_worker_turn(last):
            return False                                # R1.7: a standby / early-draft reply never takes the worker's total
        age = _ev_age_s(last, _ev_epoch(ev.get("t")))
        if age is None or age < 0 or age > TURN_BACKFILL_MAX_S:
            return False
        last["agents"], last["backfilled"] = [["worker", int(w)]], str(ev.get("event"))
        return True
    except Exception:                                   # noqa: BLE001
        return False


def _ev_epoch(t):
    """An event time 'YYYY-MM-DDTHH:MM:SSZ' as epoch seconds, or None. Pure."""
    try:
        import calendar as _cal
        return float(_cal.timegm(time.strptime(str(t), "%Y-%m-%dT%H:%M:%SZ")))
    except Exception:                                   # noqa: BLE001
        return None


def _jobs_count(v):
    """R1.3 T6 — --jobs as a non-negative int, else None. Pure."""
    try:
        n = int(str(v).strip())
        return n if n >= 0 else None
    except (TypeError, ValueError):
        return None


def jobs_tokens_check(events):
    """R1.3 T6 — [line]: when the newest jobs_return lists fewer job totals than its jobs_start said were started
    (--jobs), name the gap at once, so the missing totals can still be logged (`--timing-log jobs_tokens
    --agent-tokens ...`, counted by the run report like jobs_return). A jobs_start without --jobs: [] (today). Pure; never raises."""
    evs = [e for e in (events if isinstance(events, list) else []) if isinstance(e, dict)]
    if not evs or evs[-1].get("event") != "jobs_return":
        return []
    st = next((e for e in reversed(evs[:-1]) if e.get("event") in ("jobs_start", "jobs_return")), None)
    if not isinstance(st, dict) or st.get("event") != "jobs_start" or _jobs_count(st.get("jobs")) is None:
        return []
    want = _jobs_count(st.get("jobs"))
    _ag = evs[-1].get("agents")
    got = sum(1 for a in (_ag if isinstance(_ag, list) else [])
              if isinstance(a, (list, tuple)) and a and a[0] in ("reviewer", "adjudicator", "switch"))
    if got >= want:
        return []
    return [f"TOKENS: {got} of {want} job total(s) logged for this request — log each missing one now: "
            f"python3 bootstrap.py --timing-log jobs_tokens --agent-tokens \"reviewer=<n> ...\" (Orchestrate O2-3; a "
            f"job the tool reported no total for stays out). Measurement only; never a stop."]


def standby_hint(events, out=print):
    """R1.3 T5 — at every jobs_start, the O2-10 warm-standby test for the NEXT batch, run by the engine itself (R1.2:
    the test never ran mid-batch, so the last batch's fresh worker read its spec inside the batch's time). The next
    batch comes from the newest worker report ('batch' K of 'of' M) — only when it is this run's GRADE_REQUEST (written
    after run_start): none after the last batch, none in DIRECT MODE, none when this batch's test already said START.
    Prints the same `ROOM standby: START | NOT NEEDED` line `--worker-room standby` prints (and logs its room_check);
    a standby already reading or READY is never started twice (worker_room_decide). The decision reads the run's timing
    file (as --worker-room does); `events` only tells a DIRECT MODE run. Never raises; never a stop."""
    try:
        evs = [e for e in (events or []) if isinstance(e, dict)]
        last = max([i for i, e in enumerate(evs) if e.get("event") == "run_start"], default=0)
        if any(e.get("event") == "direct_mode" for e in evs[last:]):
            return None
        b0 = max([i for i, e in enumerate(evs) if i >= last and e.get("event") in ("run_start", "continue", "delivered")],
                 default=last)
        _win = evs[b0:]
        for _i, _e in enumerate(_win):
            if _e.get("event") == "room_check" and str(_e.get("message")) == "standby" and _e.get("decision") == "START":
                # never twice in a batch — R1.3.1 B1: unless that standby was since used (B2 promoted it mid-batch)
                if not (C_STANDBY_HINT_K_FIX and any(x.get("event") == "standby_used" for x in _win[_i + 1:])):
                    return None
        import glob as _gl
        fs = sorted(_gl.glob(os.path.join(home_dir(), "*_worker_report.json")), key=os.path.getmtime)
        rep = _load_json(fs[-1]) if fs else None
        if str((rep or {}).get("state") or "").strip().upper() != "GRADE_REQUEST":
            return None                                 # not this batch's own request: no test (2026.12.14)
        t0 = str(evs[last].get("t") or "") if evs and evs[last].get("event") == "run_start" else ""
        if t0:
            import calendar as _cal
            if os.path.getmtime(fs[-1]) + 1 < _cal.timegm(time.strptime(t0, "%Y-%m-%dT%H:%M:%SZ")):
                return None                             # a report older than this run: never trusted
        k, m = int(str((rep or {}).get("batch"))), int(str((rep or {}).get("of")))
        if C_STANDBY_HINT_K_FIX:
            # R1.3.1 B1: K = batches COMPLETED (O3-4), so this batch is K + 1 and the next one K + 2
            c = k + 1
            if c + 1 > m:
                return None
            nm = "last-continue" if c + 1 == m else "continue"
        else:
            if not (1 <= k < m):
                return None
            nm = "last-continue" if k + 1 == m else "continue"
        worker_room("standby", None, nm, out=out)
        return nm
    except Exception:                                   # noqa: BLE001
        return None


# ── LEAN SUB-AGENTS (2026.11.19 — GAP-2026-11-15-RUN-ANALYSIS S3) ──────────────────────────────────────────────────
# A Step 7 reviewer / adjudicator only reads its job folder and writes result.json. A general-purpose sub-agent starts
# with ~65k tokens of harness prompt and tool definitions before it reads a byte (measured: 116 sub-agents, ~7.5M
# tokens per 40-question paper). These definitions give it Read + Write only and a short prompt. The orchestrator uses
# them when its sub-agent tool lists them, the general-purpose type otherwise (Orchestrate O2-3) — never a stop.
LEAN_AGENT_DEFS = {
    "mtc-reviewer": ("A fresh, blind reviewer of exam questions for the mock-test framework (Step 7 STEP A2 job "
                     "folders). Use only for a JOB_BRIEF.txt the orchestrator names.",
                     "You are a FRESH, INDEPENDENT reviewer. Your prompt names one JOB_BRIEF.txt. Read it, then read "
                     "every file it names inside its own job folder (packet.json and the figure images), and do exactly "
                     "what it says. Never open any other folder, never guess a value you were not given, and write only "
                     "the result.json the brief asks for. Reply with the brief's ONE result line and nothing else."),
    "mtc-adjudicator": ("A fresh adjudicator of one disputed exam question for the mock-test framework (Step 7 "
                        "STEP A2 '_adj' job folders). Use only for a JOB_BRIEF.txt the orchestrator names.",
                        "You are a FRESH, INDEPENDENT adjudicator. Your prompt names one JOB_BRIEF.txt. Read it, then read "
                        "every file it names inside its own job folder, and decide exactly as it says, from the question "
                        "as a candidate sees it and the solutions given. Never open any other folder and write only the "
                        "result.json the brief asks for. Reply with the brief's ONE result line and nothing else."),
}
LEAN_AGENTS_FILE = "fw_lean_agents.json"


def install_agents(target_dir=None, out=print):
    """Write the lean sub-agent definitions (LEAN_AGENT_DEFS) as <target>/<name>.md (default ~/.claude/agents).
    Returns 0; a write error is printed and returns 0 too (the orchestrator then uses the general-purpose type)."""
    d = target_dir or os.path.join(os.path.expanduser("~"), ".claude", "agents")
    try:
        os.makedirs(d, exist_ok=True)
        for name, (desc, body) in LEAN_AGENT_DEFS.items():
            with open(os.path.join(d, f"{name}.md"), "w", encoding="utf-8") as fh:
                fh.write(f"---\nname: {name}\ndescription: {desc}\nmodel: opus\ntools: Read, Write\n---\n\n{body}\n")  # OD-2026-11-23-OPUS-ONLY
        out(f"AGENTS: {', '.join(sorted(LEAN_AGENT_DEFS))} written to {d} (Read + Write only). The orchestrator uses "
            f"them when its sub-agent tool lists them (Orchestrate O2-3).")
    except OSError as ex:
        out(f"AGENTS: could not write {d} ({ex}) — the general-purpose sub-agent type is used (no stop).")
    return 0


def lean_agents_record(value, out=print):
    """--lean-agents yes|no: what this run's orchestrator found (Orchestrate O2-3). The engine reads it to size reviewer
    jobs (final_assembly.bv_review_qs_per_job). Returns 0 / 2 on a bad value."""
    v = str(value or "").strip().lower()
    if v not in ("yes", "no"):
        out("AGENTS: --lean-agents takes yes or no.")
        return 2
    with open(os.path.join(home_dir(), LEAN_AGENTS_FILE), "w", encoding="utf-8") as fh:
        json.dump({"available": v == "yes", "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, fh)
    out(f"AGENTS: lean sub-agents {'available' if v == 'yes' else 'NOT available'} — recorded.")
    return 0


# 2026.12.03 (Phase 1C, GAP-2026-11-23-TOKEN-TELEMETRY — LEAN SAFETY FALLBACK). A lean type that is listed but cannot
# do its job (a broken or mis-installed plugin) failed every review job, and the run paused at NO-MODEL on every
# message. The orchestrator now reports each such failure here; at LEAN_FAILURE_LIMIT this run drops the lean types:
# the record says available false (the engine then writes jobs of review_qs_per_job_fallback, as for --lean-agents no)
# and every later job starts as the general-purpose type — what ran before release 2026.11.19. Never a stop.
LEAN_FAILURE_LIMIT = 2


def _timing_append(ev):
    """Append one event dict to this chat's timing log (the --timing-log writer, for engine-side events)."""
    p = _timing_path()
    log = _load_json(p) or {"events": []}
    ev = dict({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, **ev)
    log.setdefault("events", []).append(ev)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(log, fh, indent=1)


def lean_failure(text, out=print):
    """--lean-failure "<error text>": one job started as a lean type (mtc-reviewer / mtc-adjudicator, any plugin prefix)
    ended without its result line for a reason that is not a usage / quota / rate limit (Orchestrate O2-3 v1.16.0).
    Counts it in this run's fw_lean_agents.json; at LEAN_FAILURE_LIMIT the lean types are DROPPED for the rest of the
    run (available false + a lean_fallback timing event). Prints the instruction for the next job. Always 0."""
    p = os.path.join(home_dir(), LEAN_AGENTS_FILE)
    rec = _load_json(p)
    rec = rec if isinstance(rec, dict) else {}
    why = " ".join(str(text or "no error text").split())[:200]
    if rec.get("dropped"):
        out("AGENTS: lean types already DROPPED for this run — start every job as the general-purpose type.")
        return 0
    fails = [f for f in (rec.get("failures") or []) if isinstance(f, str)] + [why]
    rec["failures"] = fails
    if len(fails) >= LEAN_FAILURE_LIMIT:
        rec.update({"available": False, "dropped": True,
                    "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        _timing_append({"event": "lean_fallback", "reason": why})
        msg = (f"AGENTS: lean types DROPPED for this run after {len(fails)} failures (last: {why}) — start every job, "
               f"re-asks included, as the general-purpose type from now on (recorded: lean sub-agents NOT available).")
    else:
        msg = (f"AGENTS: lean-type failure {len(fails)} of {LEAN_FAILURE_LIMIT} recorded ({why}) — keep using the lean "
               f"types.")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(rec, fh)
    out(msg)
    return 0


TIMING_PHASES = (("read", "read_start", "read_end"), ("review", "jobs_start", "jobs_return"),
                 ("worker_start", "worker_start", "worker_running"))


def timing_summary(events, budget):
    """[line] — per batch window (from one 'continue' / 'run_start' / 'final_assembly' event to the next
    'delivered' event): total minutes and the minutes in each phase; a FRAMEWORK NOTE for a window over target."""
    from datetime import datetime
    def _t(e):
        try:
            return datetime.strptime(e["t"], "%Y-%m-%dT%H:%M:%SZ")
        except (KeyError, ValueError, TypeError):
            return None
    out, start, label, open_ph, ph = [], None, None, {}, {}
    for e in events or []:
        t, ev = _t(e), str(e.get("event") or "")
        if t is None:
            continue
        if ev in ("run_start", "continue", "final_assembly"):
            _lab = ("Final Assembly" if ev == "final_assembly" else "Before Batch" if ev == "run_start"
                    else f"batch {e.get('batch') or '?'}")
            if start is not None and _lab == label:
                continue                    # 2026.11.19 (D4): the same window opened twice (a repeated log line)
            if start is not None:
                # 2026.11.19 (D4): a window still open when the next one starts (the last batch runs straight into Final
                # Assembly, with no 'delivered' between) is CLOSED here, so its minutes are reported, not lost
                out.extend(_timing_close(label, start, t, ph, budget))
            start, label, open_ph, ph = t, _lab, {}, {}
            continue
        for name, a, b in TIMING_PHASES:
            if ev == a:
                open_ph.setdefault(name, []).append(t)
            elif ev == b and open_ph.get(name):
                ph[name] = ph.get(name, 0.0) + (t - open_ph[name].pop()).total_seconds() / 60.0
        if ev == "delivered" and start is not None:
            out.extend(_timing_close(label, start, t, ph, budget))
            start = None
    return out


def _timing_close(label, start, t, ph, budget):
    """The TIMING line (and the FRAMEWORK NOTE over target) of one window that ends at t."""
    out = []
    tot = (t - start).total_seconds() / 60.0
    parts = ", ".join(f"{k} {v:.1f}" for k, v in sorted(ph.items()))
    out.append(f"TIMING {label}: total {tot:.1f} min" + (f" ({parts})" if parts else ""))
    tgt = float(budget.get("fa_minutes_target" if label == "Final Assembly" else
                           "before_batch_minutes_target" if label == "Before Batch" else
                           "batch_minutes_target") or 0)
    if tgt and tot > tgt:
        slow = max(ph.items(), key=lambda kv: kv[1])[0] if ph else "writing and scripts"
        out.append(f"FRAMEWORK NOTE: {label} took {tot:.0f} min (target {tgt:.0f}); slowest phase: {slow}.")
    return out


def timing_show(args):
    log = _load_json(_timing_path()) or {"events": []}
    evs = list(log.get("events") or [])
    last = max([i for i, e in enumerate(evs) if e.get("event") == "run_start"], default=0)
    lines = timing_summary(evs[last:], _session_budget())
    if getattr(args, "notes_once", False):
        # the worker puts each over-target note into ONE chat block (the next delivery), never twice
        done = set(log.get("noted") or [])
        new = [x for x in lines if x.startswith("FRAMEWORK NOTE") and x not in done]
        log["noted"] = sorted(done | set(new))
        with open(_timing_path(), "w", encoding="utf-8") as fh:
            json.dump(log, fh, indent=1)
        print("\n".join(new))
        return 0
    _u = usage_summary(evs[last:])
    print("\n".join(lines + _u) if (lines or _u) else "TIMING: no complete window yet.")
    return 0


# ── USAGE + RUN REPORT (2026.12.01 — Phase 1A, GAP-2026-11-23-TOKEN-TELEMETRY) ──────────────────────────────────────
# What a run spent, per role, and how its questions came out — the baseline every later token cut is judged against
# (no cut ships unless these numbers hold). Read-only, counts only (MANDATE 0: never a question's content), never a stop.
USAGE_AGENT_KINDS = ("worker", "standby", "reviewer", "adjudicator", "switch")
USAGE_EVENTS = ("worker_start", "standby_used", "retention_fail", "model_limit", "no_model", "direct_mode",
                "lean_fallback")
RUN_REPORT_FILE = "{exam}_M{n}_run_report.json"


C_JOB_MS = True     # release 2026.12.17 R1.3.2 R2-4: 'kind=<tokens>@<duration_ms>' also logs the job's duration


def parse_agent_tokens(text, ms_out=None):
    """'worker=486000 reviewer=65000 reviewer=71000' -> ([[kind, n], ...], [bad items]). Kinds: USAGE_AGENT_KINDS;
    a count is a non-negative integer (a thousands separator ',' or '_' is accepted). R1.3.2 R2-4: 'reviewer=65000@182000'
    also appends [kind, ms] to ms_out (a list) — the token row stays two items (usage_summary, worker_totals_by_event and
    _room_worker_total unpack pairs). Never raises."""
    good, bad = [], []
    for it in str(text or "").replace(";", " ").split():
        k, _, v = it.partition("=")
        ms = None
        if C_JOB_MS and "@" in v:
            v, _, ms = v.partition("@")
            ms = ms.strip().replace(",", "").replace("_", "")
        k, v = k.strip().lower(), v.strip().replace(",", "").replace("_", "")
        if k in USAGE_AGENT_KINDS and v.isdigit() and (ms is None or ms.isdigit()):
            good.append([k, int(v)])
            if ms is not None and isinstance(ms_out, list):
                ms_out.append([k, int(ms)])
        else:
            bad.append(it)
    return good, bad


def usage_summary(events):
    """[line] — the USAGE of one run (events from its run_start on): workers started (and why) with the peak total the
    platform reported for each, standbys started / used / unused, reviewer / adjudicator / _switch jobs with their
    reported tokens, and the counts of retention failures, model limits, NO-MODEL and DIRECT MODE. Pure."""
    workers, cur, stand_started, stand_used, lean_why = [], None, 0, 0, None
    jobs = {"reviewer": [], "adjudicator": [], "switch": []}
    counts = {e: 0 for e in USAGE_EVENTS[2:]}
    for e in events or []:
        ev = str(e.get("event") or "")
        prev = cur                                      # R0.5a T5: worker=<W> on worker_start is the replaced worker's
        if ev == "worker_start" and e.get("carried_total") is not None and prev is not None:
            prev["peak"] = max(prev["peak"] or 0, int(e["carried_total"]))     # R1.3.1 B6.2: a lower bound
            prev["ge"] = True
        if ev == "worker_start":
            if str(e.get("agent") or "worker") == "standby":
                stand_started += 1
                workers.append({"kind": "standby", "reason": e.get("reason") or "standby", "peak": None})
            else:
                workers.append({"kind": "worker", "reason": e.get("reason") or "?", "peak": None})
                cur = workers[-1]
        elif ev == "standby_used":
            stand_used += 1
            for w in reversed(workers):
                if w["kind"] == "standby" and not w.get("used"):
                    w["used"] = True
                    cur = w
                    break
        elif ev in counts:
            counts[ev] += 1
            if ev == "lean_fallback":
                lean_why = str(e.get("reason") or "")
        for k, n in e.get("agents") or []:
            if k in ("worker", "standby"):
                _tw = prev if ev == "worker_start" else cur
                if _tw is not None:
                    _tw["peak"] = max(_tw["peak"] or 0, int(n))
            elif k in jobs:
                jobs[k].append(int(n))
    out = []
    if not workers and not any(jobs.values()) and not any(counts.values()):
        return out
    fresh = [w for w in workers if w["kind"] == "worker"]
    _why = {}
    for w in fresh:
        _why[w["reason"]] = _why.get(w["reason"], 0) + 1
    _pk = [w["peak"] for w in workers if w.get("peak")]
    _pk_txt = [("≥ " if w.get("ge") else "") + f"{w['peak']:,}" for w in workers if w.get("peak")]
    out.append(f"USAGE workers: {len(fresh)} fresh started"
               + (f" ({', '.join(f'{k} {v}' for k, v in sorted(_why.items()))})" if _why else "")
               + f"; standbys {stand_started} started, {stand_used} used, {max(stand_started - stand_used, 0)} unused"
               + (f"; peak reported tokens {', '.join(_pk_txt)}" if _pk else "; no token totals logged"))
    for k in ("reviewer", "adjudicator", "switch"):
        v = jobs[k]
        if v:
            out.append(f"USAGE {k} jobs: {len(v)} with tokens logged, total {sum(v):,}, average {sum(v) // len(v):,}")
    out.append("USAGE events: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    if lean_why is not None:
        out.append(f"USAGE lean reviewers: DROPPED this run after {LEAN_FAILURE_LIMIT} failures (last: {lean_why}) — "
                   f"jobs ran as the general-purpose type; check the mtc-agents plugin.")
    return out


def _rr_load(p):
    try:
        d = json.load(open(p, encoding="utf-8"))
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def run_report_data(bs, kd):
    """The quality numbers of one paper from its BATCH STATE (bs) and answer key (kd): per-question state, how its key
    was certified, the ladder rung it settled on, its AMBER marks, its final band against the planned band. Pure;
    counts only."""
    cm = (kd or {}).get("concept_map") or {}
    items = (((bs or {}).get("bv") or {}).get("items") or {})
    tgt = {str(k): v for k, v in ((bs or {}).get("difficulty_plan_target") or (bs or {}).get("difficulty_plan")
                                   or {}).items()}
    rungs = ("first", "fix", "replace", "fallback")
    d = {"questions": 0, "state": {}, "key": {}, "rung": {r: 0 for r in rungs}, "amber_questions": 0,
         "amber_kinds": {}, "band": {"planned": 0, "on_plan": 0, "off_plan": 0}, "final_bands": {}}
    for q in sorted((x for x in cm if str(x).isdigit()), key=int):
        e = cm.get(q) if isinstance(cm.get(q), dict) else {}
        it = items.get(q) if isinstance(items.get(q), dict) else {}
        d["questions"] += 1
        st = it.get("state") or e.get("bv_state") or "unknown"
        d["state"][st] = d["state"].get(st, 0) + 1
        kv = it.get("key") if isinstance(it.get("key"), dict) else (e.get("key_votes") if isinstance(e.get("key_votes"), dict) else {})
        cb = kv.get("certified_by") or "unknown"
        d["key"][cb] = d["key"].get(cb, 0) + 1
        try:
            r = int(it.get("rung") or 0)
        except (TypeError, ValueError):
            r = 0
        d["rung"][rungs[min(max(r, 0), 3)]] += 1
        am = [str(a) for a in (it.get("amber") or [])]
        if am:
            d["amber_questions"] += 1
            for a in am:
                k = a.split(":")[0].strip()[:40]
                d["amber_kinds"][k] = d["amber_kinds"].get(k, 0) + 1
        fb = e.get("difficulty")
        if fb:
            d["final_bands"][str(fb)] = d["final_bands"].get(str(fb), 0) + 1
        if tgt.get(q):
            d["band"]["planned"] += 1
            d["band"]["on_plan" if str(fb) == str(tgt[q]) else "off_plan"] += 1
    return d


def worker_totals_by_event(events):
    """R0.5a T5 — [line]: the worker / standby totals the platform reported, by the event they were logged on (count
    and largest). Pure; [] when none was logged."""
    by = {}
    for e in events or []:
        try:                                            # a malformed log line is skipped — a report, never a stop
            ev = str(e.get("event") or "?")
            for k, n in e.get("agents") or []:
                if k in ("worker", "standby"):
                    v = int(n)
                    b = by.setdefault(ev, [0, 0])
                    b[0] += 1
                    b[1] = max(b[1], v)
        except (AttributeError, TypeError, ValueError):
            continue
    if not by:
        return []
    return ["USAGE worker totals by event: " + ", ".join(f"{k} {c} (largest {m:,})" for k, (c, m) in sorted(by.items()))]


def worker_totals_stale(events):
    """R0.5c D-3 — [line]: worker totals that were NOT refreshed. A `jobs_start` whose worker total equals the one
    logged at the previous `jobs_start` of the same worker life, after sub-agents returned in between, repeats an old
    value (the R0.5b bench logged 381,032 at six jobs_start events and 528,639 at six): the room test of O2-5 then ran
    on a stale number. A worker life ends at any `worker_start`, `standby_used` or `run_start`. Pure; [] when none."""
    rep, n, prev, ret, vals = 0, 0, None, False, []
    for e in events or []:
        try:
            ev = str(e.get("event") or "")
            if ev in ("worker_start", "standby_used", "run_start"):
                prev, ret = None, False
                continue
            if ev == "jobs_return":
                ret = True
                continue
            if ev != "jobs_start":
                continue
            w = next((int(x) for k, x in (e.get("agents") or []) if k == "worker"), None)
            n += 1
            if w is not None and prev is not None and w == prev and ret:
                rep += 1
                vals.append(w)
            if w is not None:
                prev = w
            ret = False
        except (AttributeError, TypeError, ValueError):
            continue
    if not rep:
        return []
    top = max(set(vals), key=vals.count)
    return [f"USAGE STALE: {rep} of {n} jobs_start worker total(s) repeated the previous total after sub-agents returned "
            f"(e.g. {top:,}) — not refreshed; log only a total the tool reported after the worker's last return "
            f"(Orchestrate O2-3)"]


# ── R1-9 (release 2026.12.12, GAP-2026-12-03-R1-PLAN rev 7): WORKER ROOM — Orchestrate O2-5 / O2-10 decided by the
# logged numbers. The R0.5c bench started two fresh workers (~345,000 tokens each) where O2-5 said reuse (07:45:
# 378,745 + 220,000 = 598,745; 08:18: 478,805 + 60,000 = 538,805, both <= 660,000). This prints the O2-5 answer; it
# decides nothing itself (the orchestrator follows the line) and it never under-counts: W is the newest TRUSTED total of
# the current worker life plus one work unit for every later worker return logged without a trusted total.
ROOM_MESSAGES = ("continue", "last-continue", "user-message", "final-assembly", "review-returned", "grade-returned",
                 "standby")
ROOM_UNKNOWN_READ = 440000      # read_cap_tokens 365,000 + context_baseline_tokens 75,000: a worker after its read


def _room_life(events):
    """The events of the CURRENT worker life: after the last run_start, standby_used or worker_start of a worker
    (a standby's own worker_start starts no life — it reads in the background). Pure."""
    evs = [e for e in (events or []) if isinstance(e, dict)]
    cut = 0
    for i, e in enumerate(evs):
        ev = str(e.get("event") or "")
        if ev in ("run_start", "standby_used") or (ev == "worker_start" and str(e.get("agent") or "worker") != "standby"):
            cut = i + 1
    return evs[cut:]


def _room_worker_total(e):
    try:
        return next((int(n) for k, n in (e.get("agents") or []) if k == "worker"), None)
    except (TypeError, ValueError, AttributeError):
        return None


ROOM_TURN_TOKENS = 60000        # R1.1 fix 1: one unlogged mid-batch worker turn (R1 bench: +22,622 measured; 2.6x margin)
ROOM_AUTHORING_TOKENS = 130000  # R1.1 fix 1: the first turn after a continue / batch start / standby use, or the first
#                                 turn of a worker life with no total (SESSION_BUDGET _work_unit: authoring ~129,000)
ROOM_AUTHORING_AFTER = ("continue", "batch_start", "standby_used", "user_message", "run_start")
# R1.3.1 (GAP-2026-12-07-R1.3.1-PLAN rev 2) — B1 (D12 / T5-fix): the standby test names the right batch (K is batches
# COMPLETED), a promoted standby is no longer "reading", and the read state is found in the overlay; B2: a READY standby
# takes ANY message after a ROTATE; B6.1: the room line prints the amount actually added. False = 2026.12.15.
C_STANDBY_HINT_K_FIX = True
C_STANDBY_AFTER_ROTATE = True
C_ROOM_LINE_FIX = True
# release 2026.12.17 R1.3.2 R2-1 (GAP-2026-12-07-R1.3.2-PLAN rev 2; R1.3.1 OD-5): ONE room rule. A GRADE RETURNED turn
# needs one worker turn of room (ROOM_TURN_TOKENS — the same charge the estimate adds for an unlogged turn; plain turns
# measured on the R1.3 bench +2k..+31k), not 0; and a REUSE by the numbers is sent prefixed "ROOM CHECKED: REUSE (W … + R
# … <= …)": the worker then never ROTATEs for room on its own guess (R1.3 bench 06:09: the room line said REUSE at W
# 512,751 and the worker rotated anyway). 130,000 was rejected: the R1 bench's three needless fresh workers (R1.1 fix 1)
# would come back (566,913 + 130,000 > 660,000). rotate 660,000 + one turn stays far under compaction_floor_tokens
# 780,000. A READY standby takes any message the numbers send to a fresh worker. False = release 2026.12.16.
C_ROOM_ONE_RULE = True
ROOM_GRADE_TURN_TOKENS = ROOM_TURN_TOKENS
C_ROTATE_CARRY_TOTAL = True      # B6.2: a rotated-out worker's newest known total is carried on the replacing worker_start
# release 2026.12.18 R1.3.3 T-1 (GAP-2026-12-08-R1.3.3-PLAN rev 2): a fresh worker "for room" (worker_start --reason room)
# is REFUSED while the newest room line since the last worker start says REUSE or STANDBY (R1.3.1 bench 05:15:12 REUSE ->
# 05:15:21 a fresh worker anyway: one spec read, ~0.34 M). Refused = nothing logged but the refusal (fresh_refused), one
# line naming what to do; never a stop. Every other reason (first, rotate, repair, retention_fail, workdir_lost), a
# standby start and a start with no room line are never refused. False = release 2026.12.17.
C_ROOM_FRESH_GUARD = True
STANDBY_START_GRACE_S = 120      # a standby started this recently may not have reached its first read yet


def _room_add_text(wt, k, we, unit):
    """B6.1 — the estimate's added part as the line prints it."""
    if C_ROOM_LINE_FIX:
        return f"{wt:,} + {we - wt:,} for {k} unlogged return(s)"
    return f"{wt:,} + {k} x {unit:,}"


def _ev_age_s(e, now=None):
    try:
        import calendar as _cal
        return (time.time() if now is None else now) - _cal.timegm(time.strptime(str(e.get("t")), "%Y-%m-%dT%H:%M:%SZ"))
    except Exception:                                   # noqa: BLE001
        return None


C_ROOM_TURN_EVENTS = True       # R1.5c (release 2026.12.23): worker_turn lines are the returns the room estimate counts


def _room_worker_turn(e):
    """R1.5c — True for a `worker_turn` line of the WORKER (not a standby's reply: agents standby=, or a STANDBY / EARLY
    reason). Pure; never raises."""
    try:
        if not isinstance(e, dict) or e.get("event") != "worker_turn":
            return False
        if any(k == "standby" for k, _n in (e.get("agents") or [])):
            return False
        r = str(e.get("reason") or "").upper().replace(" ", "_")
        return not (r.startswith("STANDBY") or r.startswith("EARLY"))
    except Exception:                                   # noqa: BLE001
        return False


def worker_room_estimate(events, w_given=None):
    """R1-9 (R1.1 fix 1) — (W_t, k, W_est, basis) for the current worker life. W_t: the newest trusted worker total (a
    total equal to the previous one is stale — totals only grow — and skipped); k: the worker returns logged after it
    (jobs_start / delivered) without a trusted total. Each adds ROOM_AUTHORING_TOKENS when it is the first return after a
    continue / batch start / standby use (or the life's first, with no total yet), else ROOM_TURN_TOKENS; what is added
    between two `delivered` events never exceeds work_unit_tokens (one batch). Before release 2026.12.13 every such
    return added a whole work unit — the R1 bench started three needless fresh workers on it (816,913 / 717,618 /
    696,885 estimated against true totals of ~0.40-0.53 M). w_given (the total the tool just reported) counts as the
    newest when it is a new number. No trusted total in this life: W_t = ROOM_UNKNOWN_READ. Pure; never raises."""
    unit = int(_session_budget().get("work_unit_tokens", 220000) or 220000)
    life = _room_life(events)
    trusted, prev = [], None
    for i, e in enumerate(life):
        w = _room_worker_total(e)
        if w is None:
            continue
        # a worker's total only grows: the same number on a LATER logged return is stale (R0.5c D-3), never trusted
        if prev is None or w != prev:
            trusted.append((i, w))
        prev = w
    if w_given is not None:
        try:
            wg = int(str(w_given).replace(",", "").replace("_", ""))
            # a new number is the total just reported; the number already logged adds nothing to the log's estimate
            if wg != prev:
                return wg, 0, wg, "reported now"
        except ValueError:
            pass
    i0, w0 = trusted[-1] if trusted else (-1, ROOM_UNKNOWN_READ)
    k, add, in_batch, auth_next = 0, 0, 0, not trusted
    # R1.5c (C_ROOM_TURN_EVENTS): a worker turn logged on its `worker_turn` line WITH a trusted total (Orchestrate O2-11)
    # is already accounted for by that total, so the jobs_start / delivered the same turn logs next is not one more
    # unlogged return (before: +60 k / +130 k phantom on the room line). Every other case counts exactly as before.
    covered = False
    for i, e in enumerate(life):
        ev = str(e.get("event") or "")
        if ev == "worker_turn":
            covered = bool(C_ROOM_TURN_EVENTS and _room_worker_turn(e) and _room_worker_total(e) is not None
                           and (i, _room_worker_total(e)) in trusted)
            if i <= i0 and _room_worker_total(e) is not None:
                auth_next = False
            continue
        if ev in ("jobs_start", "delivered") and covered:
            covered = False
            auth_next = False                           # as any return; the turn's growth is in its trusted total
            if ev == "delivered":
                in_batch = 0
            continue
        if ev in ROOM_AUTHORING_AFTER:
            covered = False
        if i <= i0:
            if ev in ROOM_AUTHORING_AFTER:
                auth_next = True
            elif ev in ("jobs_start", "delivered") or _room_worker_total(e) is not None:
                auth_next = False                       # any logged worker total marks a worker return
            continue
        if ev in ROOM_AUTHORING_AFTER:
            auth_next = True
            continue
        if ev not in ("jobs_start", "delivered"):
            continue
        if _room_worker_total(e) is None or (i, _room_worker_total(e)) not in trusted:
            step = ROOM_AUTHORING_TOKENS if auth_next else ROOM_TURN_TOKENS
            step = max(0, min(step, unit - in_batch))
            k, add, in_batch = k + 1, add + step, in_batch + step
        auth_next = False
        if ev == "delivered":
            in_batch = 0
    return w0, k, w0 + add, ("logged" if trusted else "no total in this worker life")


def worker_room_decide(events, message, last_state=None, w_given=None, standby_ready=False, next_message=None,
                       after_rotate=False, standby_pointer=None, now=None):
    """R1-9 — the O2-5 (or, for message 'standby', the O2-10 start) decision as a dict {'decision', 'line', ...}.
    decision: REUSE / STANDBY / FRESH for a message; START / NOT NEEDED for 'standby'. Pure; never raises."""
    b = _session_budget()
    unit = int(b.get("work_unit_tokens", 220000) or 220000)
    fa = int(b.get("fa_work_unit_tokens", 60000) or 60000)
    rot = int(b.get("rotate_tokens", 660000) or 660000)
    room_r = {"continue": unit, "user-message": unit, "last-continue": unit + fa, "final-assembly": fa,
              "review-returned": fa, "grade-returned": ROOM_GRADE_TURN_TOKENS if C_ROOM_ONE_RULE else 0}
    msg = str(message or "").strip().lower()
    evs = [e for e in (events or []) if isinstance(e, dict)]
    any_total = any(_room_worker_total(e) is not None for e in evs) or w_given is not None
    if msg not in ROOM_MESSAGES:
        return {"decision": "FRESH", "line": f"ROOM: FRESH — unknown message {message!r} (one of {', '.join(ROOM_MESSAGES)})"}
    if msg == "standby":
        nm = str(next_message or "continue").strip().lower()
        r = room_r.get(nm, unit)
        wt, k, we, basis = worker_room_estimate(evs, w_given)
        life = _room_life(evs)
        _sb = [e for e in life if str(e.get("event")) == "worker_start" and str(e.get("agent")) == "standby"]
        if C_STANDBY_HINT_K_FIX and standby_pointer is not None:
            # B1: a standby worker_start (life starts after the last standby_used, so none was used since) counts as
            # reading only while its read pointer exists, or while it is too young to have reached its first read
            reading = any(standby_pointer or ((_ev_age_s(e, now) is not None) and _ev_age_s(e, now) < STANDBY_START_GRACE_S)
                          for e in _sb)
        else:
            reading = bool(_sb)
        if standby_ready or reading:
            return {"decision": "NOT NEEDED", "line": "ROOM standby: NOT NEEDED — a standby of this run is already "
                                                      + ("READY" if standby_ready else "reading")}
        if not any_total:
            return {"decision": "NOT NEEDED", "line": "ROOM standby: NOT NEEDED — the platform reports no totals "
                                                      "(O2-5 no-count rule decides at the next message)"}
        need = we + r > rot
        return {"decision": "START" if need else "NOT NEEDED", "W_t": wt, "k": k, "W_est": we, "R": r,
                "line": f"ROOM standby: {'START' if need else 'NOT NEEDED'} — W {we:,} ({basis}: "
                        f"{_room_add_text(wt, k, we, unit)}) + R {r:,} ({nm}) {'>' if need else '<='} rotate {rot:,}"}
    _ls, _healed = _room_last_norm(last_state), False
    if _ls["state"] == "HARD_STOP" and C_INPUT_STOP_REUSE and _ls["stop_code"] == "INPUT" \
            and _input_heal_after(evs, _ls["mtime"]):
        _healed = True                                  # R1.3.1 P-A3: O2-5 condition 4 met after an input heal
    elif _ls["state"] in ("RETENTION_FAIL", "HARD_STOP"):
        return {"decision": "FRESH", "line": f"ROOM: FRESH — the worker's last report is {_ls['state']} "
                                             "(O2-5 condition 4)"}
    r = room_r[msg]
    if after_rotate:
        d = _after_rotate_decide(evs, msg, r, b, any_total, w_given)
        if d["decision"] == "FRESH" and C_STANDBY_AFTER_ROTATE and standby_ready:
            d = dict(d, decision="STANDBY", line=d["line"].replace("ROOM after ROTATE: FRESH", "ROOM after ROTATE: STANDBY", 1)
                     + " — a READY standby takes this message (R1.3.1 B2): log standby_used, send it to the standby")
        return d
    return _room_decide_message(evs, msg, r, b, unit, rot, any_total, w_given, standby_ready, _healed)


def _after_rotate_decide(evs, msg, r, b, any_total, w_given):
    """R1.1 fix 2 (unchanged; moved out of worker_room_decide for R1.3.1 B2): RESEND or FRESH after a ROTATE."""
    # R1.1 fix 2: the worker reported ROTATE. With room by the numbers it gets the same message ONCE more
    # (RESEND); a second ROTATE of the same worker life — or no room — starts a fresh worker as before.
    if any(str(e.get("event")) == "rotate_resend" for e in _room_life(evs)):
        return {"decision": "FRESH", "line": "ROOM after ROTATE: FRESH — this worker was already given its message "
                                             "once more after a ROTATE (Orchestrate O2-3)"}
    if not any_total:
        return {"decision": "FRESH", "line": "ROOM after ROTATE: FRESH — no token totals reported in this run"}
    wt, k, we, basis = worker_room_estimate(evs, w_given)
    if basis != "reported now":
        k, we = k + 1, we + ROOM_TURN_TOKENS        # the ROTATE turn itself is never logged with a total
    ok = we + r <= int(b.get("rotate_tokens", 660000) or 660000)
    return {"decision": "RESEND" if ok else "FRESH", "W_t": wt, "k": k, "W_est": we, "R": r,
            "line": f"ROOM after ROTATE: {'RESEND' if ok else 'FRESH'} — W {we:,} ({basis}: {wt:,} + {k} return(s)) "
                    f"+ R {r:,} ({msg}) {'<=' if ok else '>'} rotate {int(b.get('rotate_tokens', 660000) or 660000):,}"
                    + ("; send the same message to the SAME worker once, then log rotate_resend" if ok else "")}


def _room_decide_message(evs, msg, r, b, unit, rot, any_total, w_given, standby_ready, _healed):
    if not any_total:
        done = sum(1 for e in _room_life(evs) if str(e.get("event")) == "delivered")
        ok = done <= 1
        dec = "REUSE" if ok else ("STANDBY" if (standby_ready and msg in ("continue", "last-continue", "user-message"))
                                  else "FRESH")
        return _room_healed({"decision": dec, "line": f"ROOM: {dec} — no token totals reported in this run: O2-5 "
                                                      f"no-count rule ({done} batch(es) completed since this worker "
                                                      f"started; reuse allows 1)"}, _healed)
    wt, k, we, basis = worker_room_estimate(evs, w_given)
    if we + r <= rot:
        dec = "REUSE"
    elif standby_ready and (msg in ("continue", "last-continue", "user-message") or C_ROOM_ONE_RULE):
        dec = "STANDBY"                                 # R1.3.2 R2-1: a READY standby takes any message
    else:
        dec = "FRESH"
    return _room_healed({"decision": dec, "W_t": wt, "k": k, "W_est": we, "R": r,
                         "line": f"ROOM: {dec} — W {we:,} ({basis}: {_room_add_text(wt, k, we, unit)}) + R {r:,} ({msg}) "
                                 f"{'<=' if we + r <= rot else '>'} rotate {rot:,}; O2-5 condition 1 (the tool can "
                                 f"still resume this worker) is yours to check — if it cannot, start a fresh worker"
                                 + (f" — send as: ROOM CHECKED: REUSE (W {we:,} + R {r:,} <= {rot:,})"
                                    if C_ROOM_ONE_RULE and dec == "REUSE" else "")},
                        _healed)


def _room_last_state(exam=None, paper=None):
    """The newest worker report as {'state', 'stop_code', 'mtime'} (R1.3.1 P-A3), or None. Never raises."""
    try:
        if exam and paper:
            p = _report_path(exam, str(paper).lstrip("Mm"))
        else:
            import glob as _gl
            fs = sorted(_gl.glob(os.path.join(home_dir(), "*_worker_report.json")), key=os.path.getmtime)
            p = fs[-1] if fs else None
        rep = _load_json(p) if p else None
        if not isinstance(rep, dict):
            return None
        return {"state": rep.get("state"), "stop_code": rep.get("stop_code"),
                "mtime": os.path.getmtime(p) if os.path.exists(p) else None}
    except Exception:                                   # noqa: BLE001
        return None


def _room_last_norm(last_state):
    """last_state as a string (before 2026.12.16) or the _room_last_state dict -> {'state', 'stop_code', 'mtime'}."""
    if isinstance(last_state, dict):
        return {"state": str(last_state.get("state") or "").upper(), "stop_code": last_state.get("stop_code"),
                "mtime": last_state.get("mtime")}
    return {"state": str(last_state or "").upper(), "stop_code": None, "mtime": None}


def _input_heal_after(events, mtime):
    """True when an input_heal event (Orchestrate O2-3) was logged at or after the report's mtime. Event times are
    whole UTC seconds, so one second of tolerance (as standby_hint). Never raises."""
    try:
        import calendar as _cal
        if mtime is None:
            return False
        for e in events or []:
            if isinstance(e, dict) and e.get("event") == "input_heal" and e.get("t"):
                if _cal.timegm(time.strptime(str(e["t"]), "%Y-%m-%dT%H:%M:%SZ")) + 1 >= float(mtime):
                    return True
        return False
    except Exception:                                   # noqa: BLE001
        return False


def _room_healed(d, healed):
    """After an input heal (P-A3), a REUSE carries the INPUTS RESTORED: prefix the worker law (O3-8) names."""
    if healed and d.get("decision") == "REUSE":
        if "send as: ROOM CHECKED: REUSE (" in d["line"]:
            # both prefixes: ONE send-as string, ROOM CHECKED first (O3-4 reads the message's start), then the heal's
            d = dict(d, healed=True, line=d["line"] + " INPUTS RESTORED: <the work> (input heal, O3-8; a worker with no "
                                                      "message yet: <the work> = run the turn again)")
        else:
            d = dict(d, healed=True, line=d["line"] + " — input heal: send the work prefixed INPUTS RESTORED: (O3-8; a "
                                                      "worker with no message yet: INPUTS RESTORED: run the turn again)")
    return d


def worker_room(message, w_given=None, next_message=None, exam=None, paper=None, out=print, after_rotate=False):
    """--worker-room <message> [--w N] [--next <message>]: prints ONE line (R1-9) and logs a room_check event.
    Always returns 0 — it never stops anything; a missing or unreadable timing file is today's no-count rule."""
    try:
        log = _load_json(_timing_path()) or {"events": []}
        evs = list(log.get("events") or [])
        last = max([i for i, e in enumerate(evs) if isinstance(e, dict) and e.get("event") == "run_start"], default=0)
        evs = evs[last:]
    except Exception:                                   # noqa: BLE001
        evs = []
    ready, pointer, _rec = _standby_state()
    d = worker_room_decide(evs, message, None if after_rotate else _room_last_state(exam, paper), w_given, ready,
                           next_message, after_rotate=after_rotate,
                           standby_pointer=pointer if C_STANDBY_HINT_K_FIX else None)
    out(d["line"])
    try:
        _timing_append({"event": "room_check", "message": str(message), "decision": d["decision"]})
    except Exception:                                   # noqa: BLE001
        pass
    return 0


def fresh_guard_decision(events):
    """R1.3.3 T-1 — the decision of the newest room line (room_check, message other than 'standby') logged after the
    last worker start (worker_start of any agent, or standby_used) and the run's start; None when there is none. Pure;
    never raises."""
    try:
        dec = None
        for e in events or []:
            if not isinstance(e, dict):
                continue
            ev = str(e.get("event") or "")
            if ev in ("worker_start", "standby_used", "run_start"):     # a new run never inherits a room line
                dec = None
            elif ev == "room_check" and str(e.get("message")) != "standby":
                dec = str(e.get("decision") or "") or None
        return dec
    except Exception:                                   # noqa: BLE001
        return None


def rotate_check(events):
    """R1-9 — [line]: fresh workers started for room (worker_start reason room) and standbys started, set against the
    newest room_check before each: started where the helper said REUSE / NOT NEEDED, or with no check at all. A report
    line; never blocks. Pure."""
    fresh_bad = stand_bad = unchecked = 0
    last = {}
    for e in events or []:
        if not isinstance(e, dict):
            continue
        ev = str(e.get("event") or "")
        if ev == "room_check":
            last["standby" if str(e.get("message")) == "standby" else "msg"] = str(e.get("decision"))
            continue
        if ev == "worker_start" and str(e.get("agent") or "worker") == "standby":
            if last.get("standby") is None:
                unchecked += 1
            elif last.get("standby") == "NOT NEEDED":
                stand_bad += 1
            last.pop("standby", None)
        elif ev == "worker_start" and str(e.get("reason") or "") == "room":
            if last.get("msg") is None:
                unchecked += 1
            elif last.get("msg") == "REUSE":
                fresh_bad += 1
            last.pop("msg", None)
    if not (fresh_bad or stand_bad or unchecked) and not any(isinstance(e, dict) and e.get("event") == "room_check"
                                                             for e in events or []):
        return []
    resent = sum(1 for e in events or [] if isinstance(e, dict) and e.get("event") == "rotate_resend")
    refused = sum(1 for e in events or [] if isinstance(e, dict) and e.get("event") == "fresh_refused")
    return [f"ROTATE CHECK: {fresh_bad} fresh start(s) and {stand_bad} standby start(s) where the room line said "
            f"REUSE / NOT NEEDED; {unchecked} start(s) with no room line (Orchestrate O2-5 / O2-10)"
            + (f"; {resent} ROTATE(s) given the message once more (R1.1)" if resent else "")
            + (f"; {refused} fresh start(s) refused (R1.3.3 T-1)" if refused else "")]


def tokens_logged(bs, events):
    """R1 F-4 — [line]: jobs issued per kind (batch_state jobs_log + current jobs, every batch) against the job totals
    logged on jobs_return (Orchestrate O2-3). A group adjudicator job counts once. A report line; never blocks."""
    try:
        bs = bs if isinstance(bs, dict) else {}
        snaps = [v for _, v in sorted((bs.get("bv_history") or {}).items(), key=lambda kv: str(kv[0]))
                 if isinstance(v, dict)] + ([bs["bv"]] if isinstance(bs.get("bv"), dict) else [])
        dirs = {}
        for sn in snaps:
            for j in list(sn.get("jobs_log") or []) + list(sn.get("jobs") or []):
                if isinstance(j, dict) and j.get("dir"):
                    dirs[str(j["dir"])] = j
        issued = {"reviewer": 0, "adjudicator": 0, "switch": 0}
        for dname in dirs:
            base = dname.rstrip("/").rsplit("/", 1)[-1]
            kind = "switch" if base.endswith("_switch") else ("adjudicator" if base.endswith("_adj") else "reviewer")
            issued[kind] += 1
        logged = {"reviewer": 0, "adjudicator": 0, "switch": 0}
        for e in events or []:
            if isinstance(e, dict) and e.get("event") in ("jobs_return", "jobs_tokens"):   # R1.3 T6: late totals
                for k, _n in e.get("agents") or []:
                    if k in logged:
                        logged[k] += 1
        if not any(issued.values()):
            return []
        # R1.2 F-T6 (GAP-2026-12-05-R1.2-PLAN rev 2): the worker's own turns (jobs_start / delivered) with a total, and
        # one verdict — a run whose total is a lower bound says so (R1.1: 9 reviewer and 2 adjudicator totals missing,
        # ~0.38 M tokens unseen). A report line only; never a stop.
        wt = [e for e in events or [] if isinstance(e, dict) and e.get("event") in ("jobs_start", "delivered")]
        # R1.5b G-15 step 4 (C_WORKER_TURN_LOG, frozen per paper): the orchestrator logs `worker_turn` after EVERY worker
        # turn — those events are the worker turns counted (one with no total names the run INCOMPLETE)
        _wt15 = [e for e in events or [] if isinstance(e, dict) and e.get("event") == "worker_turn"
                 and not any(k == "standby" for k, _n in (e.get("agents") or []))]     # a standby reply is its own life
        if _wt15 and _r15_on(bs.get("r15_flags"), "C_WORKER_TURN_LOG"):
            wt = _wt15
        wl = sum(1 for e in wt if _room_worker_total(e) is not None)
        full = all(logged[k] >= issued[k] for k in issued) and wl == len(wt)
        return ["TOKENS LOGGED: " + ", ".join(f"{k} {logged[k]} of {issued[k]} job(s)" for k in issued)
                + f"; worker turns {wl} of {len(wt)} with a total"
                + " (Orchestrate O2-3: every returned job's total on jobs_return)"
                + (" — COMPLETE" if full else " — INCOMPLETE: the run's token total is a LOWER BOUND (RED; never a stop)")]
    except Exception:                                   # noqa: BLE001
        return []


def _r15_on(flags, name):
    """R1.5b — a switch as FROZEN in the paper's batch_state['r15_flags'] (blueprint_core.r15_on; no record = OFF). Pure."""
    return bool(isinstance(flags, dict) and flags.get(name) is True)


def worker_turn_report(events):
    """R1.5b G-15 step 4 (R1.4 G-13 code, reused alone) — [line]: the worker's context growth by turn type from
    `worker_turn` events (reason = the worker report STATE; agents worker=<W>): per type the turns and the median growth
    over the previous logged total of the same worker life. [] when none is logged. Pure; never raises."""
    try:
        prev, by = None, {}
        for e in events or []:
            if not isinstance(e, dict):
                continue
            if e.get("event") == "worker_start":
                prev = None
                continue
            if e.get("event") != "worker_turn":
                continue
            w = _room_worker_total(e)
            if w is None:
                continue
            if prev is not None and w >= prev:
                by.setdefault(str(e.get("reason") or "?"), []).append(w - prev)
            prev = w
        if not by:
            return []
        parts = []
        for k, v in sorted(by.items()):
            sv = sorted(v)
            parts.append(f"{k} {len(v)} turn(s), median +{sv[len(sv) // 2]:,}")
        return ["WORKER GROWTH by turn: " + "; ".join(parts) + " (R1.5b G-15 measurement)"]
    except Exception:                                   # noqa: BLE001
        return []


def adj_deferred_report(bs):
    """R1.3 T1 — [line]: reviewed texts that were rewritten with their (agreed) key's adjudication deferred — none spent
    on a text that was replaced — and restored versions whose deferred adjudication ran (or, with no round left, did
    not) before delivery. From the question records (bv.items; every batch's are kept). Pure; never raises."""
    try:
        items = ((bs or {}).get("bv") or {}).get("items") or {}
        n_def = n_run = n_unrun = 0
        for it in items.values() if isinstance(items, dict) else []:
            if not isinstance(it, dict):
                continue
            n_def += sum(1 for v in (it.get("versions") or []) if isinstance(v, dict) and v.get("adj_deferred"))
            k = it.get("key") if isinstance(it.get("key"), dict) else {}
            n_unrun += 1 if k.get("adj_unrun") else 0
            n_run += 1 if k.get("adj_on_restore") else 0
        n_def += n_run + n_unrun                        # a restored version was itself a deferred text
        if not n_def:
            return []
        return [f"ADJUDICATION DEFERRED (R1.3 T1): {n_def} agreed text(s) rewritten without an adjudication; restored "
                f"versions adjudicated before delivery {n_run}, delivered with no round left {n_unrun}"]
    except Exception:                                   # noqa: BLE001
        return []


def shallow_report(bs):
    """R1 R1-1 / R1-4 — [line]: questions given the rung-free shallow-draft FIX, and (shadow, no action) texts of a
    lower-band slot whose round-1 solvers showed the same shallow signals. Pure; never raises."""
    try:
        bs = bs if isinstance(bs, dict) else {}
        labs = [str(x) for x in (bs.get("difficulty_labels") or [])]
        tgt = bs.get("difficulty_plan_target") if isinstance(bs.get("difficulty_plan_target"), dict) else {}
        snaps = [v for _, v in sorted((bs.get("bv_history") or {}).items(), key=lambda kv: str(kv[0]))
                 if isinstance(v, dict)] + ([bs["bv"]] if isinstance(bs.get("bv"), dict) else [])
        fixed, shadow = set(), set()
        for sn in snaps:
            for q, it in (sn.get("items") or {}).items():
                if not isinstance(it, dict):
                    continue
                if it.get("shallow_fix_used"):
                    fixed.add(str(q))
                if not labs or str(tgt.get(str(q))) == labs[-1]:
                    continue
                sv = [x for x in (it.get("solvers") or {}).values() if isinstance(x, dict)]
                one = sum(1 for x in sv if x.get("settled_by_one_fact") is True) >= 2
                ds = sorted(x["depth"] for x in sv if isinstance(x.get("depth"), int))
                shallow = one or (len(ds) >= 2 and ds[len(ds) // 2] < 2) \
                    or sum(1 for x in sv if x.get("stem_gives_step") is True) >= 2
                if shallow:
                    shadow.add(str(q))
        if not fixed and not shadow:
            return []
        return [f"RUN REPORT shallow drafts: rung-free FIX given to {len(fixed)} top-band question(s)"
                + (f" ({', '.join('Q' + x for x in sorted(fixed, key=lambda v: int(v) if v.isdigit() else 0))})" if fixed else "")
                + f"; shadow (no action): {len(shadow)} lower-band text(s) with the same signals"]
    except Exception:                                   # noqa: BLE001
        return []


RR_T5_KEYS = ("timing", "ask_reasons", "jobs_log", "prereview_log", "floor_advice", "render_missing")


def run_report_t5(bs, kd):
    """R0.5a T5 — the measurement numbers of one paper (GAP-2026-11-30-R0-BASELINE §5.5): first-try pre-review pass,
    send-backs by gate code, figure read-back outcomes, re-reads, packet files missing, asks by reason, labels whose
    ranking crossed a band cut. From batch_state bv (this batch) and bv_history (earlier batches) and the answer key.
    Counts only; pure; never raises — a state written before release 2026.12.09 gives {'recorded': False}."""
    try:
        bs = bs if isinstance(bs, dict) else {}
        bv = bs.get("bv") if isinstance(bs.get("bv"), dict) else {}
        hist = bs.get("bv_history") if isinstance(bs.get("bv_history"), dict) else {}
        snaps = [v for _, v in sorted(hist.items(), key=lambda kv: str(kv[0])) if isinstance(v, dict)] + [bv]
        if not any(isinstance(sn.get(k), (dict, list)) for sn in snaps for k in RR_T5_KEYS):
            return {"recorded": False}
        cm = (kd or {}).get("concept_map") if isinstance((kd or {}).get("concept_map"), dict) else {}
        qs = sorted((str(x) for x in cm if str(x).isdigit()), key=int)
        items = bv.get("items") if isinstance(bv.get("items"), dict) else {}
        d = {"recorded": True, "questions": len(qs), "first_try_back": 0, "gates": {}, "reasons": {},
             "packet_missing": 0, "fig": {"first": 0, "reread": 0, "inconclusive": 0, "not_proven": 0},
             "rereads": 0, "label_cross": 0, "label_call": 0, "label_cross_qs": 0, "floor_advice": 0,
             "render_missing": 0}
        back0 = set()
        for sn in snaps:
            pl = sn.get("prereview_log") if isinstance(sn.get("prereview_log"), dict) else {}
            for q, by_r in pl.items():
                by_r = by_r if isinstance(by_r, dict) else {}
                if by_r.get("0"):
                    back0.add(str(q))
                for tries in by_r.values():
                    for t in tries if isinstance(tries, list) else []:
                        for g in (t.get("gaps") if isinstance(t, dict) else None) or []:
                            c = (str(g).split(":", 1)[0].split() or ["?"])[0][:40]
                            d["gates"][c] = d["gates"].get(c, 0) + 1
            for k, v in (sn.get("ask_reasons") if isinstance(sn.get("ask_reasons"), dict) else {}).items():
                try:
                    d["reasons"][str(k)] = d["reasons"].get(str(k), 0) + int(v)
                except (TypeError, ValueError):
                    pass
            pm = sn.get("packet_missing")
            d["packet_missing"] += len(pm) if isinstance(pm, list) else 0
            # R0.5b B-4 / B-6 (advice and telemetry only)
            fa = sn.get("floor_advice") if isinstance(sn.get("floor_advice"), dict) else {}
            d["floor_advice"] += sum(1 for by_r in fa.values() if isinstance(by_r, dict) for v in by_r.values() if v)
            rm = sn.get("render_missing")
            d["render_missing"] += len(rm) if isinstance(rm, list) else 0
        d["first_try_back"] = len(back0 & set(qs))
        for q in qs:
            it = items.get(q) if isinstance(items.get(q), dict) else {}
            frr = it.get("fig_reread") if isinstance(it.get("fig_reread"), dict) else {}
            for v in frr.values():
                try:
                    d["rereads"] += int(v)
                except (TypeError, ValueError):
                    pass
            e = cm.get(q) if isinstance(cm.get(q), dict) else {}
            if it.get("vision") or it.get("vision_history"):
                for i, pr in enumerate(e.get("figures") or [], 1):
                    if not isinstance(pr, dict):
                        continue
                    if pr.get("vision_ok"):
                        d["fig"]["reread" if str(i) in frr else "first"] += 1
                    elif pr.get("vision_inconclusive"):
                        d["fig"]["inconclusive"] += 1
                    else:
                        d["fig"]["not_proven"] += 1
            po = it.get("pooled") if isinstance(it.get("pooled"), dict) else {}
            try:
                lc, ll = int(po.get("label_cross") or 0), int(po.get("label_call") or 0)
            except (TypeError, ValueError):
                lc, ll = 0, 0
            d["label_cross"] += lc
            d["label_call"] += ll
            d["label_cross_qs"] += 1 if lc else 0
        return d
    except Exception as ex:                             # noqa: BLE001 — a report, never a stop
        return {"recorded": False, "error": type(ex).__name__}


def run_report_t5_lines(t):
    """[line] for run_report_t5(...). Pure."""
    t = t if isinstance(t, dict) else {}
    if not t.get("recorded"):
        return ["RUN REPORT measurement: not recorded (paper state written before release 2026.12.09"
                + (f"; {t['error']}" if t.get("error") else "") + ")."]
    n = t.get("questions") or 0
    ok = n - (t.get("first_try_back") or 0)
    out = [f"RUN REPORT pre-review: first try passed {ok}/{n}" + (f" ({100.0 * ok / n:.0f}%)" if n else "")
           + "; sent back by gate: " + (", ".join(f"{k} {v}" for k, v in sorted(t["gates"].items(), key=lambda kv: (-kv[1], kv[0])))
                                        or "none")]
    f = t["fig"]
    out.append(f"RUN REPORT figures: proven on the first read {f['first']}, after a re-read {f['reread']}, "
               f"inconclusive (kept, disclosed) {f['inconclusive']}, not proven {f['not_proven']}; re-reads asked "
               f"{t['rereads']}; packet files missing {t['packet_missing']}")
    out.append("RUN REPORT asks by reason: " + (", ".join(f"{k} {v}" for k, v in sorted(t["reasons"].items(), key=lambda kv: (-kv[1], kv[0])))
                                                or "none recorded"))
    out.append(f"RUN REPORT labels: {t['label_cross']} placement(s) in {t['label_cross_qs']} question(s) crossed a band "
               f"cut; {t['label_call']} labelled by the reviewer's own band call")
    out.append(f"RUN REPORT advice: {t.get('floor_advice', 0)} top-band text(s) under their content floor (advice, never "
               f"sent back); {t.get('render_missing', 0)} figure file(s) not found for the question binding")
    return out


def run_report_lines(d):
    """[line] for run_report_data(...). Pure."""
    n = d.get("questions") or 0
    if not n:
        return ["RUN REPORT: no question found in this paper's answer key."]
    pc = lambda v: f"{v} ({100.0 * v / n:.0f}%)"                      # noqa: E731
    out = [f"RUN REPORT questions: {n} — " + ", ".join(f"{k} {pc(v)}" for k, v in sorted(d["state"].items()))]
    out.append("RUN REPORT keys: " + ", ".join(f"{k} {pc(v)}" for k, v in sorted(d["key"].items(), key=lambda kv: -kv[1])))
    out.append("RUN REPORT ladder: settled at " + ", ".join(f"{k} {pc(v)}" for k, v in d["rung"].items()))
    _ak = sorted(d["amber_kinds"].items(), key=lambda kv: -kv[1])[:6]
    out.append(f"RUN REPORT AMBER: {pc(d['amber_questions'])} questions"
               + (f" ({', '.join(f'{k} {v}' for k, v in _ak)})" if _ak else ""))
    b = d["band"]
    out.append("RUN REPORT difficulty: final bands " + ", ".join(f"{k} {v}" for k, v in sorted(d["final_bands"].items()))
               + (f"; on the planned band {b['on_plan']}/{b['planned']} ({100.0 * b['on_plan'] / b['planned']:.0f}%)"
                  if b["planned"] else "; no planned band recorded"))
    return out


def run_report(exam, paper, home=None, out=print):
    """--run-report --exam E --paper N: the RUN REPORT (quality, counts only) and the USAGE lines of this chat's run;
    also written to <home>/<E>_M<N>_run_report.json. Always returns 0 (a report, never a stop)."""
    home = home or home_dir()
    if not exam or not paper:
        out("RUN REPORT: needs --exam <E> --paper <N>.")
        return 0
    try:
        n = int(str(paper).lstrip("Mm"))
    except ValueError:
        out(f"RUN REPORT: --paper {paper} is not a number.")
        return 0
    bs = _rr_load(os.path.join(home, f"{exam}_M{n}_batch_state.json"))
    kd = _rr_load(os.path.join(home, f"{exam}_M{n}_answer_key.json"))
    lines = []
    t5 = None
    if bs is None or kd is None:
        lines.append(f"RUN REPORT: the paper state of {exam} M{n} is not on disk — quality numbers not available.")
        d = None
    else:
        d = run_report_data(bs, kd)
        lines.extend(run_report_lines(d))
        t5 = run_report_t5(bs, kd)                      # R0.5a T5 (measurement only)
        lines.extend(run_report_t5_lines(t5))
    log = _load_json(_timing_path()) or {"events": []}
    evs = list(log.get("events") or [])
    last = max([i for i, e in enumerate(evs) if e.get("event") == "run_start"], default=0)
    u = usage_summary(evs[last:])
    lines.extend(u or ["USAGE: nothing logged for this run."])
    lines.extend(worker_totals_by_event(evs[last:]))
    lines.extend(worker_totals_stale(evs[last:]))          # R0.5c D-3
    lines.extend(rotate_check(evs[last:]))                 # R1-9
    lines.extend(tokens_logged(bs, evs[last:]))            # R1 F-4
    lines.extend(worker_turn_report(evs[last:]))           # R1.5b G-15 step 4 (report only)
    lines.extend(shallow_report(bs))                       # R1 R1-1 / R1-4
    lines.extend(adj_deferred_report(bs))                  # R1.3 T1
    lines.extend(wave_report(evs[last:]))                  # R1.3.2 R2-4
    lines.extend(fig_read_report(bs))                      # R1.3.3 T-8 (measure only)
    for x in lines:
        out(x)
    try:
        with open(os.path.join(home, RUN_REPORT_FILE.format(exam=exam, n=n)), "w", encoding="utf-8") as fh:
            json.dump({"exam": exam, "paper": n, "quality": d, "measurement": t5, "lines": lines,
                       "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, fh, indent=1)
    except OSError:
        pass
    return 0


# release 2026.12.18 R1.3.3 T-9: a wave's late job totals (`jobs_tokens ... @<ms>`, Orchestrate O2-3) join the wave's
# line, so "slowest" is the real slowest (R1.3.1 bench: every wave showed n-1 durations — the late job was the slow one).
C_WAVE_MERGE = True


def fig_read_report(bs):
    """R1.3.3 T-8 — [line]: figure reads logged (bv.fig_read_log, every batch) and how many repeat an image the same
    reviewer was already given for that question (same SHA-256) — the measurement that decides whether a proven read
    may ever be reused. [] when nothing is logged. Pure; never raises."""
    try:
        b = bs if isinstance(bs, dict) else {}
        logs = [((b.get("bv") or {}).get("fig_read_log") or [])]
        for h in ((b.get("bv_history") or {}).values() if isinstance(b.get("bv_history"), dict) else []):
            if isinstance(h, dict):
                logs.append(h.get("fig_read_log") or [])
        n = rep_n = 0
        for lg in logs:
            seen = set()
            for e in lg if isinstance(lg, list) else []:
                if not isinstance(e, dict) or not e.get("sha"):
                    continue
                n += 1
                k = (str(e.get("role")), str(e.get("q")), e["sha"])
                if k in seen:
                    rep_n += 1
                seen.add(k)
        if not n:
            return []
        return [f"FIGURE READS: {n} figure transcription(s) asked; {rep_n} of them repeat an image the same reviewer "
                f"already read for that question (identical bytes) — measurement only (R1.3.3 T-8)."]
    except Exception:                                   # noqa: BLE001
        return []


def wave_report(events):
    """R1.3.2 R2-4 — [line] per review wave that logged job durations (kind=<tokens>@<ms>): the jobs started (jobs_start
    --jobs), the durations logged, the slowest and the median job. A report line; never blocks. Pure."""
    out, started, wave_t, ms = [], None, None, []

    def _flush():
        if ms:
            sm = sorted(ms)
            out.append(f"WAVE {wave_t or '?'}: {started if started is not None else '?'} job(s) started, "
                       f"{len(sm)} duration(s) — slowest {sm[-1] / 60000:.1f} min, median "
                       f"{sm[len(sm) // 2] / 60000:.1f} min")
    try:
        for e in events or []:
            if not isinstance(e, dict):
                continue
            if e.get("event") == "jobs_start":
                if C_WAVE_MERGE:                        # R1.3.3 T-9: one line per wave, late totals included
                    _flush()
                    ms, wave_t = [], None
                started = _jobs_count(e.get("jobs"))
            elif e.get("event") in ("jobs_return", "jobs_tokens") and isinstance(e.get("agent_ms"), list):
                got = [int(x[1]) for x in e["agent_ms"] if isinstance(x, (list, tuple)) and len(x) == 2
                       and str(x[1]).isdigit()]
                if not C_WAVE_MERGE:                    # release 2026.12.17: one line per event
                    ms, wave_t = got, e.get("t", "?")
                    _flush()
                    ms = []
                    continue
                if got:
                    ms += got
                    wave_t = wave_t or e.get("t", "?")
        if C_WAVE_MERGE:
            _flush()
    except Exception:                                   # noqa: BLE001
        return out
    return out


# R1.3.2 R2-2 — the wider review wave is a RUN choice: `--wide-waves on` (Orchestrate O2-1, when the trigger carries
# --wide-waves) writes <home>/fw_wave.json after this run's run_start; final_assembly.bv_wave_size reads it. A refused
# wave steps down by one (`--wave-refused <n>`), never below parallel_jobs_max (then O2-3 G-15's halving applies).
WAVE_FILE = "fw_wave.json"


def wide_waves(on, out=print):
    b = _session_budget()
    pmax = int(b.get("parallel_jobs_max", 6) or 6)
    tr = int(b.get("parallel_jobs_try", pmax) or pmax)
    rec = {"enabled": bool(on), "size": tr, "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        os.makedirs(home_dir(), exist_ok=True)
        with open(os.path.join(home_dir(), WAVE_FILE), "w", encoding="utf-8") as fh:
            json.dump(rec, fh)
    except OSError as e:
        out(f"WAVE: not recorded ({e}) — waves of {pmax} (today's rule); never a stop.")
        return 0
    out(f"WAVE: wide waves {'ON — a round may use waves of up to ' + str(tr) if on else 'OFF — waves of ' + str(pmax)} "
        f"(R1.3.2 R2-2; this run only)")
    return 0


def wave_refused(n, out=print):
    b = _session_budget()
    pmax = int(b.get("parallel_jobs_max", 6) or 6)
    try:
        n = int(str(n))
    except ValueError:
        out("WAVE: --wave-refused needs the number of jobs the tool refused to start together.")
        return 0
    if n <= pmax:
        out(f"WAVE: {n} <= parallel_jobs_max {pmax} — Orchestrate O2-3 G-15 applies (halve the wave for this run).")
        return 0
    rec = _load_json(os.path.join(home_dir(), WAVE_FILE)) or {}
    size = max(pmax, n - 1)
    rec.update({"size": size})
    try:
        with open(os.path.join(home_dir(), WAVE_FILE), "w", encoding="utf-8") as fh:
            json.dump(rec, fh)
    except OSError:
        pass
    out(f"WAVE: the tool refused {n} at once — start the same jobs again in waves of {size} (R1.3.2 R2-2).")
    return 0


def _wide_wave_size():
    """The wave size bootstrap prints with GRADE JOBS: final_assembly's rule (this run's fw_wave.json), else None."""
    try:
        if (_load_json(os.path.join(home_dir(), WAVE_FILE)) or {}).get("enabled") is not True:
            return None                                 # cheap path: no wide waves this run (no engine import)
        import final_assembly as _fa
        w = _fa.bv_wave_size(home_dir())
        pmax = int(_session_budget().get("parallel_jobs_max", 6) or 6)
        return w if w > pmax else None
    except Exception:                                   # noqa: BLE001
        return None


PROGRESS_HELP = ("the step's progress file — decides SESSION CLASS and the read plan. "
                 "PYQExtract: [ExamCode]_analysis_progress.json; MockBlueprint: "
                 "[ExamCode]_blueprint.json; MockCreate/TestCreate: "
                 "/home/claude/[ExamCode]_M[N]_batch_state.json; MockExplain/TestExplain: "
                 "that step's state file")


def orchestrated_notice(trigger):
    """D5: the orchestrated notice for a trigger listed in SESSION_BUDGET.orchestrated, else
    None. Printed FIRST in the --trigger block and again as the LAST lines of the output
    (an older installed SKILL reads the end of the block)."""
    orch = ((_session_budget().get("orchestrated") or {}).get(trigger) or {}).get(
        "orchestrator_spec")
    if not orch:
        return None
    sec = _load_json("SPEC_SECTIONS.json") or {}
    n_orch = len((_plans(sec, [orch], "FINAL")[orch]) or [])
    return (f"STEP 7 RUNS ORCHESTRATED (owner decision OD-2026-11-06). In THIS chat read ONLY\n"
            f"{orch}:  python3 bootstrap.py --trigger {trigger} --role orchestrator "
            f"--read 1 ...  (K = 1..{n_orch})\n"
            f"and follow it. Do NOT read the other Step 7 specs in this chat unless that spec "
            f"sends you to DIRECT MODE.")


def budget_block(args, specs, files_meta):
    """--trigger advisory: what the session must read, priced on the measured basis."""
    # ── GAP-2026-08-16-STEP5-SESSION-EXHAUSTION / Fix A1 ─────────────────
    # DISCLOSE THE COST BEFORE IT IS PAID. SKILL Rule 2 is a hard, unbounded
    # obligation and nothing anywhere priced it. This is a DISCLOSURE BLOCK, NOT A
    # GATE — same precedent as Framework_DeliveryFooter §2A. It never blocks a run.
    # 2026-11-06 (GAP-2026-11-06-STEP7-SPEC-READ-CAPACITY): tokens are bytes/2.3 (was
    # bytes/4, ~40% low) and "read calls" are the chunks --read serves (the old
    # 150,000-char bash call is diverted to an unreadable file on the cloud surface).
    sec = _load_json("SPEC_SECTIONS.json") or {}
    sfiles = sec.get("files", {})
    budget = _session_budget()
    bpt = float(budget.get("bytes_per_token") or DEFAULT_BYTES_PER_TOKEN)
    klass = _session_class(args.progress, files_meta, trigger=args.trigger)
    notice = orchestrated_notice(args.trigger)
    if notice:
        print("\n" + notice)
    plans = _plans(sec, specs, klass, role="session")     # 2026.12.02 (Phase 1B — G6): the worker's read calls
    print(f"\nEntry-point spec(s) for '{args.trigger}' — READ IN FULL "
          f"(subject to SESSION CLASS below):")
    tot_l = tot_b = tot_t = tot_calls = 0
    for f in specs:
        meta, info = files_meta.get(f, {}), sfiles.get(f, {})
        ln = info.get("lines") or meta.get("lines") or 0
        by = info.get("bytes") or meta.get("bytes") or 0
        use_b = (info.get("reduced_bytes", by)
                 if klass == "NON-FINAL" and info.get("has_read_set") else info.get("final_read_bytes", by))
        _rr = (info.get("role_ranges") or {}).get("session") or []
        if _rr and os.path.exists(f):       # 2026.12.02 (Phase 1B — G6): text only the orchestrator reads is not priced
            _lb = [len(x.encode("utf-8")) + 1 for x in open(f, encoding="utf-8").read().split("\n")]
            use_b -= sum(sum(_lb[a - 1:b]) for a, b in _rr)
        calls = len(plans[f]) if plans[f] is not None else -(-use_b // 28000)
        tok = math.ceil(use_b / bpt)
        tot_l += ln; tot_b += use_b; tot_t += tok; tot_calls += calls
        tag = ""
        if klass == "NON-FINAL" and info.get("has_read_set"):
            tag = f"  [reduced from {by:,} B — {len(info.get('final_only_titles', []))} section(s) skipped]"
        if plans[f] is None:
            tag += "  [SPEC_SECTIONS.json does not describe this file]"
        print(f"  {f:<34} {ln:>6} lines  {use_b:>9,} B  ~{tok:>8,} tok"
              f"  ~{calls} read call(s){tag}")
    print(f"  {'-' * 96}")
    print(f"  {'PRE-WORK READ BUDGET':<34} {tot_l:>6} lines  {tot_b:>9,} B  "
          f"~{tot_t:>8,} tok  ~{tot_calls} read call(s)")
    print(f"  SESSION CLASS: {klass}")
    if (klass == "NON-FINAL" and not args.progress
            and args.trigger not in ("MockExplain", "TestExplain",
                                     "MockCreate", "TestCreate",
                                     "MockBlueprint")):
        print("    FRESH CORPUS — the paper count is not knowable until PHASE A/A1b.")
        print("    Read the NON-FINAL set now and re-decide the class there (§S8-0b).")
        print("    If A1b shows papers_remaining <= BATCH_SIZE, escalate to a FULL read")
        print("    BEFORE run_synthesise(). Escalation is MANDATORY and ONE-WAY.")
    elif klass == "NON-FINAL" and args.trigger in ("MockCreate", "TestCreate"):
        print("    Reduced read is permitted: the batch this session delivers is not the last of")
        print("    the frozen batch plan, so it never reaches Final Assembly (MTC S1-0).")
        print("    ESCALATION IS MANDATORY AND ONE-WAY (MTC S1-0) — before Final Assembly read the")
        print("    omitted Final-Assembly sections with  --read K --escalate  (below), then prove them")
        print("    with  --retention ... --escalate --when before-final.")
    elif klass == "NON-FINAL":
        print("    Reduced read is permitted: this session cannot clear the corpus, so it")
        print("    never reaches synthesis, QV, the summary or the schema/xlsx writers.")
        print("    ESCALATION IS MANDATORY AND ONE-WAY — if this session turns out to be")
        print("    final, read the omitted sections BEFORE run_synthesise(). §S8-0b.")
    else:
        print("    FULL READ REQUIRED — no exception. "
              + FINAL_READ_MESSAGES.get(args.trigger, FINAL_READ_DEFAULT))
    if klass == "NON-FINAL":
        print(f"    Escalation read (the omitted sections only):  python3 bootstrap.py "
              f"--trigger {args.trigger} --read K --escalate")
    prog = f" --progress {args.progress}" if args.progress else ""
    print(f"READ METHOD (measured 2026-11-06): read with  python3 bootstrap.py --trigger "
          f"{args.trigger}{prog} --read K\n"
          f"for K = 1..{tot_calls}, one call each, in order. Do NOT read specs with sed ranges "
          f"above 300 lines, and never\n"
          f"open a tool-output file the harness diverted. Then prove retention:  --retention "
          f"(the last chunk prints the exact command).")


def _regenerated_map_ok(fname):
    """A SPEC_SECTIONS.json that spec_source.py rebuilt for a project override is
    accepted only if it is EXACTLY what spec_sections derives from the files on disk
    now — re-derived here, never trusted from the record alone."""
    ss = _spec_sections()
    return open(fname, encoding="utf-8").read() == ss.render(ss.build("."))



# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════
# PYTHON SESSION OF A STEP 7 PAPER (release 2026.11.13 — GAP-2026-11-13-RUN-NOT-READ; MTC S1-0R PYTHON SESSION)
#   python3 bootstrap.py --session-start --exam <E> --paper <N> [--level L] [--subject S] [--topic T] [--resume]
#   python3 bootstrap.py --run-block <file.py> --exam <E> --paper <N>
# Framework_MockTestCreate.md runs its python blocks in ONE namespace per paper; a shell starts a fresh python for
# every call, so a worker had to read every block (the session-start code of section 3 and the helper libraries of
# sections 6-11: ~235 KB, ~102,000 tokens) and type it out again in each new worker. The namespace is now kept on
# disk (/home/claude/<E>_M<N>_session_ns.pkl — a WORK FILE, so the O3-3 CHECKPOINT carries it). --session-start
# runs, in file order, every block whose first line is the ENGINE-RUN marker, from the verified spec (those block
# bodies are never served by --read: spec_sections.engine_ranges). --run-block runs one block the session wrote in
# the same namespace. Values are pickled one by one (a value that cannot be is LISTED on the next load, never lost
# silently); functions / classes are rebuilt from the logged source of the defs; modules are re-imported by name.
# A block's SystemExit (the spec's stop lines) prints its message and exits with its code; any other exception
# prints the spec line and the traceback and exits 1. Lives here (not in a new file) so it is verified with
# bootstrap itself and the skill's script inventory is unchanged.
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════
import ast as _ns_ast
import pickle as _ns_pickle
import textwrap as _ns_textwrap
import traceback as _ns_traceback
import types as _ns_types

NS_VERSION = '1.0'
NS_ENGINE_MARK = '# ENGINE-RUN'
NS_SPEC_DEFAULT = 'Framework_MockTestCreate.md'
NS_NAME = 'fw_ns_session'
_NS_SKIP = {'__builtins__', '__name__', '__doc__', '__loader__', '__spec__', '__package__', '__file__',
         '__cached__', '__annotations__'}


def ns_home_dir():
    return os.environ.get('FW_HOME', '/home/claude')


def ns_path(exam, paper):
    return os.path.join(ns_home_dir(), f'{exam}_M{paper}_session_ns.pkl')


def ns_engine_blocks(spec_path=NS_SPEC_DEFAULT):
    """[(line, source)] — every ```python block whose first body line starts with ENGINE_MARK, dedented, in file
    order. `line` is the 1-based line of the opening fence. Pure (reads the file only)."""
    with open(spec_path, encoding='utf-8') as fh:
        lines = fh.read().split('\n')
    out, cur = [], None
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if cur is None:
            if s.startswith('```python'):
                cur = (i, [])
            continue
        if s.startswith('```'):
            body = cur[1]
            first = next((b for b in body if b.strip()), '')
            if first.strip().startswith(NS_ENGINE_MARK):
                out.append((cur[0], _ns_textwrap.dedent('\n'.join(body))))
            cur = None
            continue
        cur[1].append(ln)
    return out


NS_RUN_MARK = '# RUN-BLOCK'          # GAP-2026-11-13-STEP7-SPEED G-02 (spec_sections.RUN_MARK)
NS_RUN_HEAD = ('# PARAMS:', '# DEFINES:')


def ns_run_blocks(spec_path=NS_SPEC_DEFAULT):
    """{ID: (line, source, params)} — every ```python block whose first body line is `# RUN-BLOCK <ID> ...`, dedented
    (header lines included: they are comments), in file order; params = the names its PARAMS line declares.
    Pure (reads the file only)."""
    with open(spec_path, encoding='utf-8') as fh:
        lines = fh.read().split('\n')
    out, cur = {}, None
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if cur is None:
            if s.startswith('```python'):
                cur = (i, [])
            continue
        if s.startswith('```'):
            body = cur[1]
            nb = [b.strip() for b in body if b.strip()]
            if nb and nb[0].startswith(NS_RUN_MARK):
                bid = nb[0][len(NS_RUN_MARK):].split()[0] if len(nb[0]) > len(NS_RUN_MARK) else ''
                pl = next((b for b in nb[1:3] if b.startswith('# PARAMS:')), '# PARAMS: none')
                pn = pl[len('# PARAMS:'):].split('(')[0].strip()
                params = [] if pn in ('', 'none') else [x.strip() for x in pn.split(',') if x.strip()]
                out[bid] = (cur[0], _ns_textwrap.dedent('\n'.join(body)), params)
            cur = None
            continue
        cur[1].append(ln)
    return out


def _ns_spec_trusted(spec_path):
    """The spec a --run-section runs from must be the verified one: its sha256 equals the MANIFEST.json entry, or the
    file the current session read proved (an overlay that resolved a project copy)."""
    try:
        h = sha256(spec_path)
    except OSError:
        return False
    man = (_load_json("MANIFEST.json") or {}).get("files") or {}
    ent = man.get(os.path.basename(spec_path)) if isinstance(man, dict) else None
    if isinstance(ent, dict) and ent.get("sha256") == h:
        return True
    st = _load_read("session", False, None) or {}
    return (st.get("files") or {}).get(os.path.basename(spec_path)) == h


def ns_run_section(bid, exam, paper, sets=None, spec_path=NS_SPEC_DEFAULT, out=print, trust=None):
    """GAP-2026-11-13-STEP7-SPEED G-02 — run the RUN-BLOCK <bid> of the verified spec in the paper's namespace, with
    the values `sets` {name: value} bound first. Every PARAMS name must be in the namespace or in sets: a missing one
    is reported (exit 2) and nothing runs. Returns (rc, ns)."""
    blocks = ns_run_blocks(spec_path)
    if bid not in blocks:
        out(f'FW-NS: no RUN-BLOCK {bid} in {os.path.basename(spec_path)} (known: {", ".join(sorted(blocks)) or "none"}).')
        return 2, {}
    if not (trust if trust is not None else _ns_spec_trusted(spec_path)):
        out(f'FW-NS: {os.path.basename(spec_path)} is not the verified file (sha256 differs from MANIFEST.json and from '
            f'the session read) — run Step 0 again; nothing was run.')
        return 2, {}
    line, src, params = blocks[bid]
    ns, meta = ns_load(exam, paper, out=out)
    ns.update({'EXAM': exam, 'N': int(paper)})          # the command's own exam and paper, as --session-start binds them
    for k, v in (sets or {}).items():
        ns[k] = v
    for p in [p for p in params if p not in ns]:
        try:                                    # a module a block uses without importing it (json, os, re, ...)
            import importlib as _ns_il
            if p.isidentifier() and p in sys.stdlib_module_names:
                ns[p] = _ns_il.import_module(p)
        except (ImportError, AttributeError):
            pass
    missing = [p for p in params if p not in ns]
    if missing:
        out(f'FW-NS: RUN-BLOCK {bid} needs {", ".join(missing)} — not in the paper\'s session. Run the step that binds '
            f'it first, or give it with --set NAME=<json> / --set-file NAME=<path>. Nothing was run.')
        return 2, ns
    src = src.replace('"[ExamCode]"', repr(exam)).replace("'[ExamCode]'", repr(exam))
    res = _ns_exec_block(src, f'<{os.path.basename(spec_path)}:{line} RUN-BLOCK {bid}>', ns, meta)
    ns_save(ns, meta, exam, paper)
    if res is None:
        return 0, ns
    if res[0] == 'exit':
        if res[1] not in (None, 0):
            out(str(res[1]))
        return (res[1] if isinstance(res[1], int) else 1) or 0, ns
    out(res[1])
    out(f'FW-NS: RUN-BLOCK {bid} raised — the error above is the report (python3 bootstrap.py --show-section {bid} '
        f'prints its code when a repair needs it).')
    return 1, ns


def ns_block_free_names(src):
    """The names a block READS that it never binds and that are not builtins — what its PARAMS line declares."""
    import builtins as _bi
    tree = _ns_ast.parse(src)
    bound, used = set(), set()
    for nd in _ns_ast.walk(tree):
        if isinstance(nd, _ns_ast.Name):
            (bound if isinstance(nd.ctx, (_ns_ast.Store, _ns_ast.Del)) else used).add(nd.id)
        elif isinstance(nd, (_ns_ast.FunctionDef, _ns_ast.AsyncFunctionDef, _ns_ast.ClassDef)):
            bound.add(nd.name)
        elif isinstance(nd, (_ns_ast.Import, _ns_ast.ImportFrom)):
            for a in nd.names:
                bound.add((a.asname or a.name).split('.')[0])
        elif isinstance(nd, _ns_ast.arg):
            bound.add(nd.arg)
        elif isinstance(nd, _ns_ast.ExceptHandler) and nd.name:
            bound.add(nd.name)
    return sorted(used - bound - set(dir(_bi)))


def ns_parse_sets(pairs, files):
    """--set NAME=<json> (a bare word that is not JSON is taken as a string) and --set-file NAME=<path to .json>."""
    out = {}
    for p in pairs or []:
        k, _, v = str(p).partition('=')
        try:
            out[k.strip()] = json.loads(v)
        except ValueError:
            out[k.strip()] = v
    for p in files or []:
        k, _, v = str(p).partition('=')
        with open(v.strip(), encoding='utf-8') as fh:
            out[k.strip()] = json.load(fh)
    return out


def _ns_defs_source(src):
    """The top-level import / def / class statements of `src`, as source, in order (what a reload re-executes)."""
    try:
        tree = _ns_ast.parse(src)
    except SyntaxError:
        return []
    out = []
    for node in tree.body:
        if isinstance(node, (_ns_ast.Import, _ns_ast.ImportFrom, _ns_ast.FunctionDef, _ns_ast.AsyncFunctionDef, _ns_ast.ClassDef)):
            seg = _ns_ast.get_source_segment(src, node)
            if seg:
                if getattr(node, 'decorator_list', None):
                    deco = '\n'.join('@' + _ns_ast.get_source_segment(src, d) for d in node.decorator_list)
                    seg = deco + '\n' + seg
                out.append(seg)
    return out


def ns_new():
    """A fresh session namespace — the __dict__ of a module registered as NS_NAME, so an instance of a class a
    block defined pickles by reference and loads again once the class is re-defined."""
    mod = _ns_types.ModuleType(NS_NAME)
    sys.modules[NS_NAME] = mod
    ns = mod.__dict__
    ns['__builtins__'] = __builtins__
    return ns


def ns_load(exam, paper, out=print):
    """The saved namespace of the paper (a fresh one when none is saved). Never raises."""
    ns = ns_new()
    p = ns_path(exam, paper)
    if not os.path.exists(p):
        return ns, {'defs': [], 'lost': []}
    try:
        with open(p, 'rb') as fh:
            rec = _ns_pickle.load(fh)
    except Exception as ex:                                   # noqa: BLE001
        out(f'FW-NS: the saved session {os.path.basename(p)} does not load ({type(ex).__name__}: {ex}) — '
            f'starting a fresh namespace; run --session-start again.')
        return ns, {'defs': [], 'lost': []}
    for k, modname in (rec.get('modules') or {}).items():
        try:
            ns[k] = __import__(modname, fromlist=['_'])
        except Exception:                                     # noqa: BLE001
            pass
    # two passes: a def whose default argument names a saved value, and a saved instance of a class a block
    # defined, each need the other first — defs, values, then whatever failed of both, once more
    failed_defs, failed_vals = [], []
    for src in rec.get('defs') or []:
        try:
            exec(compile(src, '<session reload>', 'exec'), ns)
        except Exception:                                     # noqa: BLE001
            failed_defs.append(src)
    for k, blob in (rec.get('values') or {}).items():
        try:
            ns[k] = _ns_pickle.loads(blob)
        except Exception:                                     # noqa: BLE001
            failed_vals.append((k, blob))
    for src in failed_defs:
        try:
            exec(compile(src, '<session reload>', 'exec'), ns)
        except Exception:                                     # noqa: BLE001
            pass
    for k, blob in failed_vals:
        try:
            ns[k] = _ns_pickle.loads(blob)
        except Exception:                                     # noqa: BLE001
            rec.setdefault('lost', []).append(k)
    if rec.get('lost'):
        out(f"FW-NS: not restored (could not be saved): {sorted(set(rec['lost']))} — a block that needs one of them "
            f"rebuilds it from the paper's files.")
    return ns, {'defs': list(rec.get('defs') or []), 'lost': list(rec.get('lost') or [])}


def _ns_dedupe_defs(defs):
    """The definition log without repeats: the LAST occurrence of an identical source is kept (its position is
    where it was last run, so a later re-definition still wins)."""
    seen, out = set(), []
    for src in reversed(list(defs or [])):
        if src in seen:
            continue
        seen.add(src)
        out.append(src)
    return list(reversed(out))


def ns_save(ns, meta, exam, paper):
    """Persist `ns` (values pickled one by one; functions / classes as their logged source). Returns the names
    that could not be saved. Never raises."""
    values, modules, lost = {}, {}, []
    # 2026.11.14: a function / class the definition log cannot rebuild (made by an exec() inside a block, a
    # factory, ...) is LISTED as not saved — never dropped silently
    _logged = set()
    for _src in meta.get('defs') or []:
        try:
            for _nd in _ns_ast.parse(_src).body:
                if isinstance(_nd, (_ns_ast.FunctionDef, _ns_ast.AsyncFunctionDef, _ns_ast.ClassDef)):
                    _logged.add(_nd.name)
        except SyntaxError:
            pass
    for k, v in list(ns.items()):
        if k in _NS_SKIP:
            continue
        if isinstance(v, _ns_types.ModuleType):
            modules[k] = v.__name__
            continue
        if isinstance(v, (_ns_types.FunctionType, type)) and getattr(v, '__module__', None) == NS_NAME \
                and getattr(v, '__name__', None) == k:
            if k not in _logged:
                lost.append(k)
            continue                                         # rebuilt from the logged source (an alias is pickled
            #                                                  by reference below; a lambda is listed as not saved)
        if isinstance(v, (_ns_types.BuiltinFunctionType, _ns_types.FunctionType, type)) and getattr(v, '__module__', None) \
                not in (None, NS_NAME):
            mod = getattr(v, '__module__', None)
            try:
                if getattr(sys.modules.get(mod), getattr(v, '__name__', ''), None) is v:
                    values[k] = _ns_pickle.dumps(v)
                    continue
            except Exception:                                 # noqa: BLE001
                pass
        try:
            values[k] = _ns_pickle.dumps(v)
        except Exception:                                     # noqa: BLE001
            lost.append(k)
    rec = {'version': NS_VERSION, 'values': values, 'modules': modules, 'defs': _ns_dedupe_defs(meta.get('defs')),
           'lost': lost}
    p = ns_path(exam, paper)
    tmp = p + '.tmp'
    try:
        with open(tmp, 'wb') as fh:
            _ns_pickle.dump(rec, fh)
        os.replace(tmp, p)
    except OSError as ex:
        print(f'FW-NS: could not save the session ({ex}).')
    return lost


def _ns_exec_block(src, label, ns, meta):
    """Run one block in ns, logging its defs. Returns None, or ('exit', code) / ('error', text)."""
    meta.setdefault('defs', []).extend(_ns_defs_source(src))
    try:
        exec(compile(src, label, 'exec'), ns)
    except SystemExit as ex:
        _ns_log_nested_defs(src, label, ns, meta)
        return ('exit', ex.code)
    except Exception:                                         # noqa: BLE001
        _ns_log_nested_defs(src, label, ns, meta)
        return ('error', _ns_traceback.format_exc())
    _ns_log_nested_defs(src, label, ns, meta)
    return None


def _ns_log_nested_defs(src, label, ns, meta):
    """2026.11.14: a module-level function defined INSIDE an if / try / with / for block of a block (e.g. S3-13's
    _q_span) is not a top-level statement, so _ns_defs_source missed it and the session lost it on the next call.
    Its source is found by name and first line in the block's own AST and logged dedented, so a reload rebuilds it
    (its globals are the session namespace, exactly as when the block ran)."""
    try:
        tree = _ns_ast.parse(src)
    except SyntaxError:
        return
    top = {id(nd) for nd in tree.body}
    nodes = {}
    for nd in _ns_ast.walk(tree):
        if isinstance(nd, (_ns_ast.FunctionDef, _ns_ast.AsyncFunctionDef, _ns_ast.ClassDef)) and id(nd) not in top:
            nodes.setdefault(nd.name, []).append(nd)
    for k, v in list(ns.items()):
        if not isinstance(v, (_ns_types.FunctionType, type)) or getattr(v, '__module__', None) != NS_NAME:
            continue
        code = getattr(v, '__code__', None)
        if code is not None and code.co_filename != label:
            continue
        for nd in nodes.get(getattr(v, '__name__', ''), []):
            if code is not None and nd.lineno != code.co_firstlineno and not getattr(nd, 'decorator_list', None):
                continue
            seg = _ns_ast.get_source_segment(src, nd)
            if seg:
                first = src.split('\n')[nd.lineno - 1]
                ind = len(first) - len(first.lstrip())
                body = '\n'.join(ln[ind:] if ln[:ind].strip() == '' else ln for ln in (' ' * ind + seg).split('\n'))
                meta.setdefault('defs', []).append(_ns_textwrap.dedent(body))
                break


def ns_paper_in_progress(exam, paper, home=None):
    """GAP-2026-11-13-STEP7-SPEED G-10: True when /home/claude/<E>_M<N>_batch_state.json parses to a dict with a
    non-empty batch_plan and its state is not DELIVERED (same test as final_assembly.paper_in_progress)."""
    home = home or os.environ.get('FW_HOME') or '/home/claude'
    try:
        with open(os.path.join(home, f'{exam}_M{int(paper)}_batch_state.json'), encoding='utf-8') as fh:
            d = json.load(fh)
    except (OSError, ValueError, TypeError):
        return False
    return isinstance(d, dict) and bool(d.get('batch_plan')) and str(d.get('state') or '') != 'DELIVERED'


def ns_session_start(exam, paper, level=None, subject=None, topic=None, resume=False, grader_model=None,
                  spec_path=NS_SPEC_DEFAULT, out=print):
    """Run every ENGINE-RUN block of the spec, in file order, in the paper's namespace. Returns (rc, ns).
    GAP-2026-11-13-STEP7-SPEED G-10: a paper already in progress on disk runs in RESUME mode whatever the flag — the
    worker prompt never had to add --resume, and a session start without it rewrote the batch state."""
    if not resume and ns_paper_in_progress(exam, paper):
        resume = True
        out('FW-NS: existing paper found — RESUME mode (the saved paper state is kept; nothing is regenerated).')
    ns, meta = ns_load(exam, paper, out=out)
    # the definitions earlier blocks made stay (a helper a non-engine block defined is still there for the next
    # worker); the engine blocks' definitions are logged again after them, so the verified text wins
    ns.update({'EXAM': exam, 'N': int(paper), 'RESUME_TRIGGER': bool(resume)})
    # the trigger's scope: a later session start that omits an option keeps the value the paper started with
    # (a continuing worker never turns a subject test into a full mock by leaving --level out)
    for _k, _v in (('LEVEL', level), ('SCOPE_SUBJECT', subject), ('SCOPE_TOPIC', topic)):
        if _v is not None or _k not in ns:
            ns[_k] = _v
    if grader_model:
        ns['GRADER_MODEL_ID'] = grader_model
    blocks = ns_engine_blocks(spec_path)
    if not blocks:
        out(f'FW-NS: {spec_path} has no ENGINE-RUN block — nothing to run (read the spec as before).')
        return 2, ns
    for line, src in blocks:
        src = src.replace('"[ExamCode]"', repr(exam)).replace("'[ExamCode]'", repr(exam))
        if 'RESUME = False' in src and resume:
            src = src.replace('RESUME = False', 'RESUME = True', 1)
        res = _ns_exec_block(src, f'<{os.path.basename(spec_path)}:{line}>', ns, meta)
        if res is not None:
            lost = ns_save(ns, meta, exam, paper)
            if res[0] == 'exit':
                if res[1] not in (None, 0):
                    out(str(res[1]))
                out(f'FW-NS: session start stopped in the block at {os.path.basename(spec_path)} line {line}.')
                return (res[1] if isinstance(res[1], int) else 1) or 0, ns
            out(res[1])
            out(f'FW-NS: the block at {os.path.basename(spec_path)} line {line} raised — session start stopped; '
                f'the error above is the report.')
            return 1, ns
    lost = ns_save(ns, meta, exam, paper)
    out(f'FW-NS SESSION READY {exam} M{paper}: {len(blocks)} engine blocks run'
        + (f'; not saved: {sorted(lost)}' if lost else '') + '.')
    return 0, ns


def ns_run_file(path, exam, paper, out=print):
    """Run one block file in the paper's namespace and save it. Returns (rc, ns)."""
    ns, meta = ns_load(exam, paper, out=out)
    try:
        with open(path, encoding='utf-8') as fh:
            src = fh.read()
    except OSError as ex:
        out(f'FW-NS: cannot read {path} ({ex}).')
        return 2, ns
    res = _ns_exec_block(src, f'<{os.path.basename(path)}>', ns, meta)
    lost = ns_save(ns, meta, exam, paper)
    if res is None:
        return 0, ns
    if res[0] == 'exit':
        if res[1] not in (None, 0):
            out(str(res[1]))
        return (res[1] if isinstance(res[1], int) else 1) or 0, ns
    out(res[1])
    return 1, ns


def ns_self_test():
    import tempfile
    ok, bad = [], []

    def check(name, cond):
        (ok if cond else bad).append(name)
    with tempfile.TemporaryDirectory() as d:
        os.environ['FW_HOME'] = d
        spec = os.path.join(d, 'S.md')
        open(spec, 'w', encoding='utf-8').write(
            '# S\n\n  ```python\n  # ENGINE-RUN S3-1\n  import json, re\n  EXAM = "[ExamCode]"\n  RESUME = False\n'
            '  LEDGER = globals().get("LEDGER", set())\n  def helper(x):\n      return f"{EXAM}:{x}:{len(LEDGER)}"\n'
            '  PAT = re.compile("a+")\n  class Box:\n      def __init__(self, v):\n          self.v = v\n'
            '  ```\n\n  ```python\n  not_engine = 1\n  ```\n\n  ```python\n  # ENGINE-RUN S10-3\n'
            '  def fmt(s):\n      return helper(s).upper()\n  ```\n')
        bl = ns_engine_blocks(spec)
        check('engine_blocks_marked_only_in_order', [b[0] for b in bl] == [3, 21] and 'not_engine' not in str(bl))
        rc, ns = ns_session_start('EX', 1, level='subject', resume=True, spec_path=spec, out=lambda *a: None)
        check('session_start_binds_and_runs', rc == 0 and ns['EXAM'] == 'EX' and ns['RESUME'] is True
              and ns['fmt']('q') == 'EX:Q:0' and ns['N'] == 1 and ns['LEVEL'] == 'subject')
        blk = os.path.join(d, 'b.py')
        open(blk, 'w').write('LEDGER.add("k1")\nB = Box(3)\nVAL = helper("z")\nimport math\nR = math.sqrt(16)\n')
        rc2, ns2 = ns_run_file(blk, 'EX', 1, out=lambda *a: None)
        msgs = []
        open(blk, 'w').write('OUT = (fmt("w"), sorted(LEDGER), VAL, R, PAT.match("aa") is not None, math.pi > 3)\n')
        rc3, ns3 = ns_run_file(blk, 'EX', 1, out=msgs.append)
        check('state_survives_processes', rc2 == 0 and rc3 == 0
              and ns3['OUT'] == ('EX:W:1', ['k1'], 'EX:z:1', 4.0, True, True) and ns3['B'].v == 3)
        open(blk, 'w').write('GEN = (i for i in range(3))\n')
        ns_run_file(blk, 'EX', 1, out=lambda *a: None)
        m3b = []
        ns3b, _ = ns_load('EX', 1, out=m3b.append)
        check('unpicklable_is_listed_never_silent', any("'GEN'" in m for m in m3b) and 'GEN' not in ns3b)
        open(blk, 'w').write('raise SystemExit("HARD STOP [HS:INPUT]: x missing")\n')
        m4 = []
        rc4, _ = ns_run_file(blk, 'EX', 1, out=m4.append)
        check('hard_stop_surfaces_message_and_code', rc4 == 1 and any('HARD STOP' in m for m in m4))
        open(blk, 'w').write('1/0\n')
        m5 = []
        rc5, _ = ns_run_file(blk, 'EX', 1, out=m5.append)
        check('error_reports_traceback', rc5 == 1 and any('ZeroDivisionError' in m for m in m5))
        open(blk, 'w').write('OUT2 = sorted(LEDGER)\n')
        rc6, ns6 = ns_run_file(blk, 'EX', 1, out=lambda *a: None)
        check('state_kept_after_a_failed_block', rc6 == 0 and ns6['OUT2'] == ['k1'])
        open(blk, 'w').write('DEFAULT_SEP = "|"\ndef joiner(a, b, sep=DEFAULT_SEP):\n    return a + sep + b\n')
        ns_run_file(blk, 'EX', 1, out=lambda *a: None)
        rc7, ns7 = ns_session_start('EX', 1, spec_path=spec, out=lambda *a: None)
        open(blk, 'w').write('J = joiner("a", "b")\nALIAS = joiner\nLAM = lambda x: x\n')
        rc7b, ns7b = ns_run_file(blk, 'EX', 1, out=lambda *a: None)
        check('block_helpers_survive_a_session_start_and_defaults_reload', rc7b == 0 and ns7b['J'] == 'a|b')
        m7 = []
        ns7c, _ = ns_load('EX', 1, out=m7.append)
        check('alias_kept_lambda_listed', ns7c['ALIAS']('x', 'y') == 'x|y' and any("'LAM'" in m for m in m7))
        open(blk, 'w').write('exec("def MADE(x):\\n    return x * 2")\n')
        ns_run_file(blk, 'EX', 1, out=lambda *a: None)
        m8b = []
        ns8b, _ = ns_load('EX', 1, out=m8b.append)
        check('indirect_definition_is_listed_never_silent', any("'MADE'" in m for m in m8b))
        open(blk, 'w').write('if True:\n    def NESTED(x):\n        return x + 1\n')
        ns_run_file(blk, 'EX', 1, out=lambda *a: None)
        m8c = []
        ns8c, _ = ns_load('EX', 1, out=m8c.append)
        check('nested_module_level_definition_survives', callable(ns8c.get('NESTED')) and ns8c['NESTED'](1) == 2
              and not any("'NESTED'" in m for m in m8c))
        check('session_start_again_keeps_state_idempotent', rc7 == 0 and sorted(ns7['LEDGER']) == ['k1']
              and ns7['RESUME'] is False and ns7['LEVEL'] == 'subject')
        open(os.path.join(d, 'EX_M1_session_ns.pkl'), 'wb').write(b'garbage')
        m8 = []
        ns8, _ = ns_load('EX', 1, out=m8.append)
        check('corrupt_session_is_reported_and_fresh', any('does not load' in m for m in m8) and 'LEDGER' not in ns8)
        # GAP-2026-11-13-STEP7-SPEED G-10 (t_resume_autodetect): a paper in progress on disk -> RESUME whatever the flag;
        # a DELIVERED paper or a file without a plan -> a fresh start (the same paper number may be written again)
        _bs3 = os.path.join(d, 'EX_M3_batch_state.json')
        json.dump({'batch_plan': [{'batch_id': 1}], 'current_batch': 2}, open(_bs3, 'w'))
        _b3 = open(_bs3, 'rb').read()
        m10 = []
        rc10, ns10 = ns_session_start('EX', 3, spec_path=spec, out=m10.append)
        json.dump({'batch_plan': [{'batch_id': 1}], 'state': 'DELIVERED'}, open(os.path.join(d, 'EX_M4_batch_state.json'), 'w'))
        open(os.path.join(d, 'EX_M5_batch_state.json'), 'w').write('{not json')
        rc11, ns11 = ns_session_start('EX', 4, spec_path=spec, out=lambda *a: None)
        rc12, ns12 = ns_session_start('EX', 5, spec_path=spec, out=lambda *a: None)
        check('t_resume_autodetect', rc10 == 0 and ns10['RESUME'] is True and any('RESUME mode' in m for m in m10)
              and open(_bs3, 'rb').read() == _b3 and ns11['RESUME'] is False and ns12['RESUME'] is False)
        # GAP-2026-11-13-STEP7-SPEED G-02 (RUN-BLOCK-INTEGRITY / handshake): a RUN-BLOCK runs by ID from the verified file,
        # with its PARAMS from the session or --set; a missing PARAM runs nothing; its DEFINES survive for later blocks
        _rs = os.path.join(d, 'R.md')
        open(_rs, 'w', encoding='utf-8').write(
            '# R\n\n  ```python\n  # RUN-BLOCK S9-1 — not in the read\n  # PARAMS: LIMIT, json\n  # DEFINES: twice(x)\n'
            '  CODE = "[ExamCode]"\n  def twice(x):\n      return 2 * x\n  OUTR = json.dumps(twice(LIMIT))\n  ```\n')
        m13 = []
        rc13, _ = ns_run_section('S9-1', 'EX', 6, {}, spec_path=_rs, out=m13.append, trust=True)
        rc14, ns14 = ns_run_section('S9-1', 'EX', 6, ns_parse_sets(['LIMIT=21'], []), spec_path=_rs,
                                    out=lambda *a: None, trust=True)
        open(blk, 'w').write('OUT3 = twice(5)\n')
        rc15, ns15 = ns_run_file(blk, 'EX', 6, out=lambda *a: None)
        rc16, _ = ns_run_section('S9-1', 'EX', 6, {}, spec_path=_rs, out=lambda *a: None, trust=False)
        rc17, _ = ns_run_section('NOPE', 'EX', 6, {}, spec_path=_rs, out=lambda *a: None, trust=True)
        check('t_run_section', rc13 == 2 and any('needs LIMIT' in m for m in m13) and rc14 == 0 and ns14['N'] == 6
              and ns14['OUTR'] == '42' and ns14['CODE'] == 'EX' and rc15 == 0 and ns15['OUT3'] == 10
              and rc16 == 2 and rc17 == 2 and ns_run_blocks(_rs)['S9-1'][2] == ['LIMIT', 'json']
              and ns_parse_sets(['A=[1, 2]', 'B=word'], []) == {'A': [1, 2], 'B': 'word'})
        open(spec, 'w').write('# S\n```python\nx = 1\n```\n')
        rc9, _ = ns_session_start('EX', 2, spec_path=spec, out=lambda *a: None)
        check('no_engine_block_is_reported', rc9 == 2)
        os.environ.pop('FW_HOME', None)
    return ok, bad




def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trigger", default=None, help="optional step trigger, e.g. MockDeliver")
    ap.add_argument("--progress", default=None, help=PROGRESS_HELP)
    ap.add_argument("--manifest", default="MANIFEST.json")
    ap.add_argument("--receipt", action="store_true",
                    help="with --trigger: print a READ RECEIPT per routed spec (P1)")
    ap.add_argument("--read", type=int, default=None, metavar="K",
                    help="with --trigger: serve read chunk K (K=1 starts a new read)")
    ap.add_argument("--role", choices=("session", "orchestrator", "standby"), default="session")
    ap.add_argument("--standby", action="store_true", help="with --worker-prompt: the WARM STANDBY prompt (O2-10)")
    ap.add_argument("--standby-ready", action="store_true")
    ap.add_argument("--standby-status", action="store_true")
    ap.add_argument("--install-agents", action="store_true")
    ap.add_argument("--lean-agents", default=None, metavar="yes|no")
    ap.add_argument("--lean-failure", default=None, metavar='"<error text>"',
                    help="a lean-type job failed for a non-limit reason (Orchestrate O2-3 v1.16.0, Phase 1C)")
    # 2026.11.19: the trigger's optional --auto-continue (Create S2-1) is the ORCHESTRATOR's flag; a worker that passes
    # "the trigger's options" to --session-start must not be refused for it — accepted and ignored here
    ap.add_argument("--auto-continue", action="store_true")
    ap.add_argument("--promote-standby", action="store_true")
    ap.add_argument("--timing-log", default=None, metavar="EVENT")
    ap.add_argument("--timing-show", action="store_true")
    ap.add_argument("--notes-once", action="store_true", help="with --timing-show: only new FRAMEWORK NOTE lines")
    ap.add_argument("--tokens", type=int, default=None)
    ap.add_argument("--agent", choices=("worker", "standby"), default=None,
                    help="with --timing-log worker_start: a fresh worker or a warm standby (Phase 1A)")
    ap.add_argument("--reason", default=None, help="with --timing-log worker_start: why it was started (Phase 1A)")
    ap.add_argument("--jobs", default=None, metavar="N",
                    help="R1.3: with --timing-log jobs_start, the number of jobs this request starts")
    ap.add_argument("--agent-tokens", default=None, metavar='"worker=N reviewer=N ..."',
                    help="with --timing-log: token totals the sub-agent tool reported (Phase 1A)")
    ap.add_argument("--run-report", action="store_true", help="quality + usage report of a paper (Phase 1A)")
    ap.add_argument("--worker-room", default=None, metavar="MESSAGE",
                    help="R1-9: the O2-5 / O2-10 room decision for continue | last-continue | user-message | "
                         "final-assembly | review-returned | grade-returned | standby")
    ap.add_argument("--w", default=None, metavar="TOKENS", help="with --worker-room: the worker total just reported")
    ap.add_argument("--wide-waves", choices=("on", "off"), nargs="?", const="on", default=None,
                    help="R1.3.2 R2-2: this run may use review waves of up to parallel_jobs_try (Orchestrate O2-1)")
    ap.add_argument("--wave-refused", default=None, metavar="N",
                    help="R1.3.2 R2-2: the tool refused N jobs at once — step the wave down by one")
    ap.add_argument("--after-rotate", action="store_true",
                    help="with --worker-room: the worker just reported ROTATE (R1.1 fix 2) — prints RESEND or FRESH")
    ap.add_argument("--next", dest="next_message", default=None, metavar="MESSAGE",
                    help="with --worker-room standby: the next batch's message (continue | last-continue)")
    ap.add_argument("--read-id", default=None)
    ap.add_argument("--escalate", action="store_true",
                    help="read / check the sections the NON-FINAL read skipped")
    ap.add_argument("--retention", default=None, metavar='"01=CODE 02=CODE ..."')
    ap.add_argument("--when", choices=RETENTION_WHEN, default="after-read")
    ap.add_argument("--read-receipts", action="store_true")
    ap.add_argument("--stage-inputs", action="store_true")
    ap.add_argument("--make-cache", default=None, metavar="OUT.zip",
                    help="2026.11.10 (G-14): write a project-cacheable copy of THIS verified release (every "
                         "MANIFEST file + MANIFEST.json); SKILL Step 0 uses it only when primary and mirror fail")
    ap.add_argument("--stage-doc", default=None, metavar="NAME")
    ap.add_argument("--from", dest="from_path", default=None, metavar="PATH")
    ap.add_argument("--typed", action="store_true")
    ap.add_argument("--stage-status", action="store_true")
    ap.add_argument("--settle", action="store_true",
                    help="R1.3.1 P-A2: with --stage-status, wait (at most 120 s) until the Project Files folder is settled")
    ap.add_argument("--stage-project-docs", action="store_true")
    ap.add_argument("--worker-report", choices=("write", "show"), default=None)
    ap.add_argument("--checkpoint", choices=("make", "restore", "drop", "status"), default=None,
                    help="2026.11.12: the O3-3 CHECKPOINT (make = refresh to the current progress)")
    ap.add_argument("--part", type=int, default=1,
                    help="--worker-report show: which part of the chat block (default 1)")
    ap.add_argument("--exam", default=None)
    ap.add_argument("--paper", default=None)
    ap.add_argument("--state", default=None)
    ap.add_argument("--batch", default=None)
    ap.add_argument("--of", default=None)
    ap.add_argument("--files", default=None)
    ap.add_argument("--chat-file", default=None)
    ap.add_argument("--review-parts", default=None)
    ap.add_argument("--tokens-note", default=None)
    ap.add_argument("--worker-prompt", action="store_true")
    ap.add_argument("--trigger-text", default="")
    ap.add_argument("--continue", dest="cont", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    # 2026.11.13 — the python session of a Step 7 paper (MTC S1-0R PYTHON SESSION)
    ap.add_argument("--session-start", action="store_true",
                    help="2026.11.13: run every ENGINE-RUN block of the verified spec in the paper's namespace")
    ap.add_argument("--run-block", default=None, metavar="FILE",
                    help="2026.11.13: run one block file in the paper's namespace (kept on disk)")
    # R1.5b G-11 EARLY-WRITE (Orchestrate O2-10 step 4; Create S4-7 STEP A EARLY DRAFTS)
    ap.add_argument("--early-write-check", action="store_true")
    ap.add_argument("--early-write-prompt", default=None, metavar="K")
    ap.add_argument("--early-write-brief", default=None, metavar="K")
    ap.add_argument("--early-draft-save", default=None, metavar="K")
    ap.add_argument("--early-drafts", default=None, metavar="K")
    ap.add_argument("--early-status", default=None, metavar="K")
    ap.add_argument("--draft-file", default=None)
    ap.add_argument("--q", default=None)
    ap.add_argument("--run-section", default=None, metavar="ID",
                    help="GAP-2026-11-13-STEP7-SPEED: run the RUN-BLOCK <ID> of the verified spec in the paper's namespace")
    ap.add_argument("--show-section", default=None, metavar="ID",
                    help="print the code of RUN-BLOCK <ID> (only when a repair of its failure needs the code); R1.3.3: "
                         "or reference text a read leaves out — S4-11, S12, GLOSSARY, GLOSSARY:<gate>, or a section id")
    ap.add_argument("--set", dest="sets", action="append", default=[], metavar="NAME=JSON")
    ap.add_argument("--set-file", dest="set_files", action="append", default=[], metavar="NAME=PATH")
    ap.add_argument("--level", default=None)
    ap.add_argument("--subject", default=None)
    ap.add_argument("--topic", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--grader-model", default=None)
    ap.add_argument("--spec", default=None, metavar="FILE")
    args = ap.parse_args()
    # R1.3.2 R2-2 (review 2026-12-07): --wide-waves / --wave-refused are commands of their OWN. Copied onto another
    # command (a trigger's options pasted into --session-start / --trigger) they are ignored with one line, never
    # taking that command's place and never an argument error.
    _ww_own = {"--wide-waves", "--wave-refused", "on", "off"}
    if (args.wide_waves is not None or args.wave_refused is not None) and not all(
            a in _ww_own or a.isdigit() for a in sys.argv[1:]):
        print("WAVE: --wide-waves / --wave-refused run on their own (Orchestrate O2-1, O2-3) — ignored in this command.")
        args.wide_waves = args.wave_refused = None
    if args.make_cache:
        # 2026.11.10 (G-14 row 1): the project-cached verified release — every top-level file of this clone (what a
        # git clone gives: specs, engines, bootstrap, manifests; never .git / caches); Step 0 extracts it and this
        # same bootstrap re-verifies every hash against the MANIFEST.json inside it
        import zipfile as _zf
        _here = os.path.dirname(os.path.abspath(__file__))
        _man = json.load(open(os.path.join(_here, args.manifest), encoding="utf-8"))
        _names = sorted(n for n in os.listdir(_here) if os.path.isfile(os.path.join(_here, n))
                        and not n.startswith('.') and not n.endswith('.pyc'))
        with _zf.ZipFile(args.make_cache, "w", _zf.ZIP_DEFLATED) as _z:
            for _n in _names:
                _p = os.path.join(_here, _n)
                if os.path.isfile(_p):
                    _z.write(_p, _n)
        print(f"CACHE written: {args.make_cache} ({len(_names)} files, release {_man.get('framework_version')})")
        sys.exit(0)

    # Sub-commands that are not the verification gate; each returns its exit code.
    for _c11, _on11 in (("--run-section", args.run_section), ("--session-start", args.session_start),
                        ("--run-block", args.run_block), ("--checkpoint", args.checkpoint),
                        ("--worker-report write", args.worker_report == "write"),
                        ("--promote-standby", getattr(args, "promote_standby", False)),
                        ("--timing-log", getattr(args, "timing_log", None))):
        if _on11 and early_env_refusal(_c11):           # R1.5b G-11: a standby in EARLY-WRITE mode writes no paper file
            print(early_env_refusal(_c11))
            sys.exit(3)
    if args.self_test:
        sys.exit(0 if self_test() else 1)
    if args.stage_inputs:
        sys.exit(stage_inputs(args.trigger))
    if args.stage_doc:
        sys.exit(stage_doc(args.stage_doc, args.from_path, args.typed))
    if args.stage_project_docs:
        sys.exit(stage_project_docs())
    if args.stage_status:
        sys.exit(stage_status_settle() if args.settle else stage_status())
    if args.checkpoint:
        sys.exit(checkpoint_cmd(args))
    if args.show_section:
        if str(args.show_section).startswith('LEGACY:'):
            sys.exit(show_legacy_section(args.show_section, args.spec or NS_SPEC_DEFAULT))
        _blk = ns_run_blocks(args.spec or NS_SPEC_DEFAULT).get(args.show_section)
        if _blk is None:                                # R1.3.3 T-4 / T-6: reference text by id
            sys.exit(show_text_section(args.show_section, args.spec or NS_SPEC_DEFAULT))
        print(_blk[1])
        sys.exit(0)
    if args.early_write_check or args.early_write_prompt is not None:
        if not args.exam or not args.paper:
            print("EARLY-WRITE: --exam <E> and --paper <N> are required (AMBER)")
            sys.exit(3)
        _p11 = str(args.paper).lstrip("Mm")
        sys.exit(early_write_check(args.exam, _p11) if args.early_write_check
                 else early_write_prompt(args.early_write_prompt, args.exam, _p11))
    if any(getattr(args, _a11) is not None for _a11 in ("early_write_brief", "early_draft_save", "early_drafts",
                                                         "early_status")):
        sys.exit(early_cmd(args))
    if args.run_section:
        if not args.exam or not args.paper or not str(args.paper).isdigit():
            print("FW-NS: --exam <ExamCode> and --paper <N> are required.")
            sys.exit(2)
        try:
            _sets = ns_parse_sets(args.sets, args.set_files)
        except (OSError, ValueError) as _e:
            print(f"FW-NS: --set-file could not be read ({_e}); nothing was run.")
            sys.exit(2)
        sys.exit(ns_run_section(args.run_section, args.exam, int(args.paper), _sets,
                                spec_path=args.spec or NS_SPEC_DEFAULT)[0])
    if args.session_start or args.run_block:
        if not args.exam or not args.paper or not str(args.paper).isdigit():
            print("FW-NS: --exam <ExamCode> and --paper <N> are required.")
            sys.exit(2)
        if args.session_start:
            sys.exit(ns_session_start(args.exam, int(args.paper), args.level, args.subject, args.topic, args.resume,
                                      args.grader_model, spec_path=args.spec or NS_SPEC_DEFAULT)[0])
        sys.exit(ns_run_file(args.run_block, args.exam, int(args.paper))[0])
    if args.worker_report == "write":
        sys.exit(worker_report_write(args))
    if args.worker_report == "show":
        sys.exit(worker_report_show(args))
    if args.worker_prompt:
        sys.exit(worker_prompt(args.trigger_text, args.cont, standby=args.standby))
    if args.standby_ready:
        sys.exit(standby_ready(args))
    if args.standby_status:
        sys.exit(standby_status(args))
    if args.install_agents:
        sys.exit(install_agents())
    if args.lean_agents is not None:
        sys.exit(lean_agents_record(args.lean_agents))
    if args.lean_failure is not None:
        sys.exit(lean_failure(args.lean_failure))
    if args.promote_standby:
        sys.exit(promote_standby(args))
    if args.run_report:
        sys.exit(run_report(args.exam, args.paper))
    if args.wide_waves is not None:
        sys.exit(wide_waves(args.wide_waves == "on"))
    if args.wave_refused is not None:
        sys.exit(wave_refused(args.wave_refused))
    if args.worker_room is not None:
        sys.exit(worker_room(args.worker_room, args.w, args.next_message, args.exam, args.paper,
                             after_rotate=bool(args.after_rotate)))
    if args.timing_log:
        sys.exit(timing_log(args))
    if args.timing_show:
        sys.exit(timing_show(args))
    if args.retention is not None:
        sys.exit(cmd_retention(args))
    if args.read_receipts:
        sys.exit(cmd_read_receipts(args))
    if args.read is not None:
        sys.exit(cmd_read(args))

    # A verify that fails must not leave an earlier pass behind: --read is served only
    # where .verified exists.
    if os.path.exists(".verified"):
        os.remove(".verified")
    if not os.path.exists(args.manifest):
        fail("MANIFEST.json missing from clone (partial/failed clone?)")
    try:
        M = json.load(open(args.manifest, encoding="utf-8"))
    except Exception as e:
        fail(f"MANIFEST.json is not valid JSON: {e}")

    prov_path = os.path.join(os.path.dirname(os.path.abspath(args.manifest)),
                             ".spec_provenance.json")
    prov, overrides, regen = None, {}, {}
    if os.path.exists(prov_path):
        try:
            prov = json.load(open(prov_path, encoding="utf-8"))
        except Exception as e:
            fail(f".spec_provenance.json is not valid JSON: {e}")
        for entry in prov.get("project_unverified", []):
            fname = entry.get("file", "")
            if not fname.endswith(".md"):
                fail(f".spec_provenance.json lists a non-spec file '{fname}'. Only "
                     f".md specs may be project-sourced; an engine is never excused "
                     f"from manifest verification.")
            if not entry.get("sha256"):
                fail(f".spec_provenance.json entry for '{fname}' has no sha256 — the "
                     f"record is unusable and cannot excuse the file.")
            overrides[fname] = entry["sha256"]
        # GAP-2026-11-06 D-5: with a project spec laid over the repo, spec_source.py
        # rebuilds SPEC_SECTIONS.json so the read ranges describe the file actually read.
        # Only that one generated map may be listed, and it is re-derived below.
        for entry in prov.get("regenerated", []):
            if entry.get("file") != "SPEC_SECTIONS.json" or not entry.get("sha256"):
                fail(f".spec_provenance.json lists '{entry.get('file')}' as regenerated. Only "
                     f"SPEC_SECTIONS.json (with its sha256) may be; nothing else is excused.")
            regen[entry["file"]] = entry["sha256"]

    files_meta = M.get("files", {})
    routes = M.get("routes", {})
    fw_version = M.get("framework_version", "?")
    if not files_meta:
        fail("MANIFEST.json has no files listed")

    verified, unverified, regenerated = [], [], []
    for fname, meta in sorted(files_meta.items()):
        if not os.path.exists(fname):
            fail(f"{fname}: file absent in clone (partial clone / deleted file)")
        actual = sha256(fname)
        if fname in overrides:
            # Deliberately overridden by the project. No repo reference exists, so
            # manifest comparison is meaningless — but the file must still be the one
            # the resolver inspected and approved (P1-P5).
            if actual != overrides[fname]:
                fail(f"{fname}: listed as a project override, but its sha256 does not "
                     f"match the resolver's record\n  resolver saw {overrides[fname]}"
                     f"\n  on disk now  {actual}\n"
                     f"The overlay was modified after resolution. Re-run "
                     f"spec_source.py --resolve.")
            unverified.append(fname)
            continue
        if fname in regen:
            if actual != regen[fname] or not _regenerated_map_ok(fname):
                fail(f"{fname}: listed as regenerated by spec_source.py, but it is not the "
                     f"map the effective specs on disk derive. Re-run spec_source.py --resolve.")
            regenerated.append(fname)
            continue
        if actual != meta["sha256"]:
            fail(f"{fname}: sha256 MISMATCH\n  expected {meta['sha256']}\n  actual   {actual}")
        lines = read_lines(fname)
        if len(lines) != meta["lines"]:
            fail(f"{fname}: line count {len(lines)} != manifest {meta['lines']}")
        if fname.endswith(".md"):
            if not lines or lines[0].rstrip() != meta["version_header"].rstrip():
                fail(f"{fname}: version header mismatch\n  expected '{meta['version_header']}'\n  actual   '{(lines[0] if lines else '')}'")
            nonblank = [l for l in lines if l.strip() != ""]
            if not nonblank or nonblank[-1] != meta["end_sentinel"]:
                fail(f"{fname}: END sentinel not last line -> possible truncation. "
                     f"Expected: '{meta['end_sentinel']}'")
        verified.append(fname)

    token = {"framework_version": fw_version, "files": verified,
             "project_unverified": unverified,
             "read_rule": "Read each .md IN FULL to its END-sentinel line; line counts are exact."}
    if regenerated:
        token["regenerated"] = regenerated
    with open(".verified", "w", encoding="utf-8") as f:
        json.dump(token, f, indent=2)

    if unverified:
        print(f"[OK] FRAMEWORK {fw_version} PARTIALLY VERIFIED — "
              f"{len(verified)}/{len(files_meta)} files pass all checksum/version/whole-file "
              f"checks; {len(unverified)} spec(s) are PROJECT-UNVERIFIED and cannot be "
              f"checked against the manifest:")
        for fname in unverified:
            print(f"  [PROJECT-UNVERIFIED] {fname} — sourced from the project Files "
                  f"section. Integrity unknown; it may be stale or out of step with the "
                  f"repo engines. Disclose in the delivery footer (§2A).")
        for fname in regenerated:
            print(f"  [REGENERATED] {fname} — rebuilt by spec_source.py from the effective "
                  f"specs and re-derived here: it describes the files actually read.")
        print("This is NOT a failure and does NOT halt the run (SKILL rule 4, "
              "Framework_DeliveryFooter §2A).")
    else:
        print(f"[OK] FRAMEWORK {fw_version} VERIFIED — {len(verified)}/{len(files_meta)} files, "
              f"all checksums/versions/whole-file checks PASS")
    surface_notice(args.trigger)

    if args.trigger:
        entry = routes.get(args.trigger)
        if entry:
            specs = [f for f in entry if f.endswith(".md")]
            engines = [f for f in entry if f.endswith(".py")]
            budget_block(args, specs, files_meta)
            if engines:
                print(f"Routed engine(s) for '{args.trigger}' — EXECUTE via `import` inside the "
                      f"spec's code blocks; do NOT read these into context: {engines}")
            if args.receipt:
                # P1 (GAP-2026-11-02): the exact spec bytes this run is held to.
                for f in specs:
                    if not os.path.exists(f):
                        continue
                    _ls = read_lines(f)
                    _nb = [l for l in _ls if l.strip() != ""]
                    print("READ RECEIPT " + json.dumps(
                        {"spec": f, "lines": len(_ls), "sha256": sha256(f),
                         "end_sentinel": (_nb[-1] if _nb else ""),
                         # the spec's own "# END OF <spec> vX" line (None when it has none):
                         # a reader that reached it has read the whole spec body
                         "end_marker": next((l for l in reversed(_nb)
                                             if l.startswith("# END OF")), None)},
                        ensure_ascii=False))
                print("READ RULE: trimmed, summarised or partial working copies of a spec "
                      "are PROHIBITED; a run that declares one records finding A-READ in its "
                      "delivery footer.")
        else:
            print(f"[note] trigger '{args.trigger}' not in advisory routes; "
                  f"read the spec whose header matches your step. All files are verified & present.")
    ensure_compression_tools(args.trigger)
    print(".verified written. Read the needed spec(s) (.md) in full; engines (.py) are "
          "executed, not read.")
    notice = orchestrated_notice(args.trigger) if args.trigger else None
    if notice:
        print("\n" + notice)


def _r133_self_test(check, fx, tmp, env, run):
    """R1.3.3 (GAP-2026-12-08-R1.3.3-PLAN rev 2): T-1 fresh-worker guard, T-9 job durations, T-4 read scopes."""
    import subprocess
    global C_ROOM_FRESH_GUARD
    td = os.path.join(tmp, "r133")
    os.makedirs(td, exist_ok=True)
    old_home = os.environ.get("FW_HOME")
    try:
        # T-1: the newest room line since the last worker start decides; refused = only a fresh_refused event
        ev0 = [{"event": "run_start"}, {"event": "worker_start", "agent": "worker", "reason": "first"},
               {"event": "room_check", "message": "standby", "decision": "START"},
               {"event": "room_check", "message": "grade-returned", "decision": "REUSE"}]
        check("r133 T-1: fresh_guard_decision reads the newest non-standby room line since the last worker start",
              fresh_guard_decision(ev0) == "REUSE"
              and fresh_guard_decision(ev0 + [{"event": "standby_used"}]) is None
              and fresh_guard_decision(ev0 + [{"event": "room_check", "message": "continue", "decision": "FRESH"}])
              == "FRESH" and fresh_guard_decision([]) is None and fresh_guard_decision(None) is None
              and fresh_guard_decision([None, 3, "x"]) is None
              and fresh_guard_decision([{"event": "room_check", "message": "continue", "decision": "REUSE"},
                                        {"event": "run_start"}]) is None)
        hm = os.path.join(td, "home"); os.makedirs(hm)
        e2 = dict(env, FW_HOME=hm)

        def _tl(*a):
            p = subprocess.run([sys.executable, os.path.abspath(__file__), "--timing-log", *a], capture_output=True,
                               text=True, env=e2)
            return p.returncode, p.stdout

        def _evs():
            return [e.get("event") for e in (_load_json(os.path.join(hm, TIMING_FILE)) or {}).get("events", [])]
        json.dump({"events": ev0}, open(os.path.join(hm, TIMING_FILE), "w"))
        r1, o1 = _tl("worker_start", "--agent", "worker", "--reason", "room")
        r2, o2 = _tl("worker_start", "--agent", "worker", "--reason", "rotate")
        refused_then = _evs()
        json.dump({"events": ev0 + [{"event": "room_check", "message": "grade-returned", "decision": "STANDBY"}]},
                  open(os.path.join(hm, TIMING_FILE), "w"))
        r3, o3 = _tl("worker_start", "--agent", "worker", "--reason", "room")
        json.dump({"events": ev0 + [{"event": "room_check", "message": "grade-returned", "decision": "FRESH"}]},
                  open(os.path.join(hm, TIMING_FILE), "w"))
        r4, o4 = _tl("worker_start", "--agent", "worker", "--reason", "room")
        json.dump({"events": [{"event": "run_start"}]}, open(os.path.join(hm, TIMING_FILE), "w"))
        r5, o5 = _tl("worker_start", "--agent", "worker", "--reason", "room")      # no room line at all: allowed
        json.dump({"events": ev0}, open(os.path.join(hm, TIMING_FILE), "w"))
        r6, o6 = _tl("worker_start", "--agent", "standby")                        # a standby start: never refused
        json.dump({"events": ev0}, open(os.path.join(hm, TIMING_FILE), "w"))
        r7, o7 = _tl("worker_start", "--agent", "worker", "--reason", "resume")   # O2-5 condition 1: never refused
        C_ROOM_FRESH_GUARD = False
        try:
            off = fresh_guard_decision(ev0)              # pure helper is unchanged; the switch only gates timing_log
        finally:
            C_ROOM_FRESH_GUARD = True
        check("r133 T-1: a room fresh start is refused after REUSE / STANDBY (one fresh_refused event, no worker_start), "
              "allowed after FRESH or with no room line; rotate / standby starts are never refused",
              r1 == 0 and "FRESH WORKER REFUSED: the room line said REUSE" in o1 and "send the message to the worker"
              in o1 and refused_then.count("fresh_refused") == 1 and refused_then.count("worker_start") == 2
              and r2 == 0 and "TIMING logged: worker_start" in o2
              and r3 == 0 and "READY standby" in o3 and "TIMING logged" not in o3
              and r4 == 0 and "TIMING logged: worker_start" in o4
              and r5 == 0 and "TIMING logged: worker_start" in o5
              and r6 == 0 and "TIMING logged: worker_start" in o6 and off == "REUSE"
              and r7 == 0 and "TIMING logged: worker_start" in o7 and "--reason resume" in o1)
        rc_lines = rotate_check(ev0 + [{"event": "fresh_refused", "decision": "REUSE"}])
        check("r133 T-1: ROTATE CHECK counts the refusals",
              rc_lines and "1 fresh start(s) refused (R1.3.3 T-1)" in rc_lines[0])
        # T-9: a late total with @ms joins its wave's line; off = release 2026.12.17's line per event
        global C_WAVE_MERGE
        _w9 = [{"event": "jobs_start", "jobs": 3},
               {"event": "jobs_return", "t": "T1", "agent_ms": [["reviewer", 60000], ["reviewer", 90000]]},
               {"event": "jobs_tokens", "t": "T2", "agent_ms": [["reviewer", 240000]]},
               {"event": "jobs_start", "jobs": 1},
               {"event": "jobs_return", "t": "T3", "agent_ms": [["adjudicator", 30000]]},
               {"event": "jobs_start", "jobs": 2}]
        _m9 = wave_report(_w9)
        C_WAVE_MERGE = False
        try:
            _o9 = wave_report(_w9)
        finally:
            C_WAVE_MERGE = True
        _bs8 = {"bv": {"fig_read_log": [{"role": "reviewer_1", "q": "1", "sha": "a"},
                                         {"role": "reviewer_1", "q": "1", "sha": "a"},
                                         {"role": "reviewer_2", "q": "1", "sha": "a"}, {"sha": None}]},
                "bv_history": {"1": {"fig_read_log": [{"role": "reviewer_1", "q": "1", "sha": "a"}]}, "2": "x"}}
        check("r133 T-8: FIGURE READS counts reads and same-reviewer repeats of identical images, per batch; nothing "
              "logged -> no line; bad input -> no line",
              fig_read_report(_bs8) == ["FIGURE READS: 4 figure transcription(s) asked; 1 of them repeat an image the "
                                        "same reviewer already read for that question (identical bytes) — measurement "
                                        "only (R1.3.3 T-8)."]
              and fig_read_report({}) == [] and fig_read_report(None) == [] and fig_read_report({"bv": "x"}) == [])
        check("r133 T-9: one WAVE line per wave with the late jobs_tokens duration included (the real slowest); a wave "
              "with no durations prints nothing; off -> one line per event as in 2026.12.17",
              _m9 == ["WAVE T1: 3 job(s) started, 3 duration(s) — slowest 4.0 min, median 1.5 min",
                      "WAVE T3: 1 job(s) started, 1 duration(s) — slowest 0.5 min, median 0.5 min"]
              and _o9 == ["WAVE T1: 3 job(s) started, 2 duration(s) — slowest 1.5 min, median 1.5 min",
                          "WAVE T2: 3 job(s) started, 1 duration(s) — slowest 4.0 min, median 4.0 min",
                          "WAVE T3: 1 job(s) started, 1 duration(s) — slowest 0.5 min, median 0.5 min"]
              and wave_report(None) == [] and wave_report([None, {"event": "jobs_tokens", "agent_ms": "x"}]) == [])
        # T-4: resume proof and read scope
        global C_ONDEMAND_R133, C_RESUME_SCOPE
        _rb = os.path.join(td, "EX_M1_batch_state.json")
        _full = {"batch_plan": [{"batch_id": 1}, {"batch_id": 2}], "subtopic_by_qnum": {"1": "s1"},
                 "batches_completed": [1]}

        def _res(bs_):
            if bs_ is None:
                if os.path.exists(_rb):
                    os.remove(_rb)
            elif isinstance(bs_, str):
                open(_rb, "w").write(bs_)
            else:
                json.dump(bs_, open(_rb, "w"))
            return _resumed_from_disk(_rb)
        check("r133 T-4: a resume is proven only by a batch plan, a placement plan and a completed batch",
              _res(_full) is True and _res(dict(_full, batches_completed=[])) is False
              and _res(dict(_full, subtopic_by_qnum={})) is False and _res(dict(_full, batch_plan=[])) is False
              and _res({k: v for k, v in _full.items() if k != "batches_completed"}) is False
              and _res(dict(_full, batches_completed="1")) is False and _res("{not json") is False
              and _res(None) is False and _resumed_from_disk(None) is False and _res([1, 2]) is False)
        _cwd = os.getcwd()
        _ov = os.path.join(td, "ov"); os.makedirs(_ov)
        os.chdir(_ov)
        try:
            _res(_full)
            _sp = ["Framework_MockTestCreate.md", "Framework_DeliveryFooter.md"]
            _a = _read_scope("TestCreate", _rb, _sp)
            _b = _read_scope("MockCreate", None, _sp)
            _c = _read_scope("PYQScan", _rb, _sp)
            C_RESUME_SCOPE = False
            _d = _read_scope("TestCreate", _rb, _sp)
            C_ONDEMAND_R133 = False
            _e = _read_scope("TestCreate", _rb, _sp)
            C_ONDEMAND_R133 = C_RESUME_SCOPE = True
            json.dump({"project_unverified": [{"file": "Framework_MockTestCreate.md", "sha256": "x"}]},
                      open(".spec_provenance.json", "w"))
            _f = _read_scope("TestCreate", _rb, _sp)
            _g = _read_scope("TestCreate", _rb, ["Framework_DeliveryFooter.md"])
            open(".spec_provenance.json", "w").write("{bad")
            _h = _read_scope("TestCreate", _rb, _sp)
        finally:
            C_ONDEMAND_R133 = C_RESUME_SCOPE = True
            os.chdir(_cwd)
        check("r133 T-4: read scope — on-demand on every Create read, resume only when proven, never for another step, "
              "nothing for a project-override Create spec, each switch off on its own",
              _a[0] == ("@ondemand", "@resume") and "resumes from disk" in _a[1] and "GLOSSARY:<gate>" in _a[1]
              and _b[0] == ("@ondemand",) and "resumes" not in _b[1] and _c == ((), None)
              and _d[0] == ("@ondemand",) and _e == ((), None)
              and _f[0] == () and "project-override" in _f[1] and _g[0] == ("@ondemand", "@resume")
              and _h[0] == ("@ondemand", "@resume"))
    finally:
        if old_home is None:
            os.environ.pop("FW_HOME", None)
        else:
            os.environ["FW_HOME"] = old_home


def _r131_self_test(check, fx, tmp, env, run):
    """R1.3.1 P-A2 (settle), P-A3 (stop code, reuse after an input heal), P-A4 (overlay verified before a worker)."""
    import subprocess
    global C_INPUT_HEAL, C_INPUT_STOP_REUSE, C_ENSURE_EFFECTIVE_VERIFIED, C_ROOM_ONE_RULE
    old = {k: os.environ.get(k) for k in ("FW_PROJECT_DIR", "FW_INPUT_DIR", "FW_HOME", "FW_OVERLAY_DIR")}
    td = os.path.join(tmp, "r131")
    os.makedirs(td, exist_ok=True)
    try:
        # P-A2: --stage-status --settle
        pj, tray = os.path.join(td, "proj"), os.path.join(td, "tray")
        os.makedirs(pj); os.makedirs(tray)
        os.environ.update(FW_PROJECT_DIR=pj, FW_INPUT_DIR=tray)
        out = []
        import contextlib as _cl, io as _io

        def settle(sleep, polls=4):
            buf = _io.StringIO()
            with _cl.redirect_stdout(buf):
                rc = stage_status_settle(sleep=sleep, polls=polls, poll_s=0)
            return rc, buf.getvalue()
        rc0, o0 = settle(lambda _x: None)
        names = ["EX_a.json", "EX_b.md", "EX_c.json", "EX_d.md"]
        for n in names:
            open(os.path.join(pj, n), "w").write("{}")
        rc1, o1 = settle(lambda _x: None)
        for n in names[2:]:
            os.remove(os.path.join(pj, n))
        step = []

        def halves(_x):
            step.append(1)
            if len(step) == 2:
                for n in names[2:]:
                    open(os.path.join(pj, n), "w").write("{}")
        json.dump({"files": {n: {"lane": "project"} for n in names}}, open(os.path.join(tray, ".input_sources.json"), "w"))
        rc2, o2 = settle(halves, polls=6)
        os.remove(os.path.join(pj, "EX_d.md"))
        rc3, o3 = settle(lambda _x: None)
        C_INPUT_HEAL = False
        rc4, o4 = settle(lambda _x: None)
        C_INPUT_HEAL = True
        check("R1.3.1 P-A2: --settle — empty is NOT SETTLED; a stable full folder SETTLED; a refill in halves settles "
              "only when whole and stable; a tray name still missing is NOT SETTLED; switched off refuses",
              rc0 == 2 and "NOT SETTLED" in o0 and rc1 == 0 and "STAGING SETTLED — 4 file(s)" in o1
              and rc2 == 0 and len(step) >= 3 and "every one of the 4" in o2
              and rc3 == 2 and "EX_d.md" in o3 and rc4 == 2 and "switched off" in o4)
        # review 2026-12-07: once per run and the one restage are held by the engine (never by the orchestrator's memory)
        hm = os.path.join(td, "home_heal"); os.makedirs(hm)
        os.environ["FW_HOME"] = hm
        for n in os.listdir(pj):
            os.remove(os.path.join(pj, n))
        rc5, o5 = settle(lambda _x: None)                           # no timing log, no record: END line
        json.dump({"EX_a.json": {"name": "EX_a.json", "mode": "attachment"}}, open(os.path.join(pj, STAGED_RECORD), "w"))
        rc6, o6 = settle(lambda _x: None)                           # record but no timing log: no restage
        tl = os.path.join(hm, TIMING_FILE)
        json.dump({"events": [{"t": "2026-12-07T07:00:00Z", "event": "input_heal"},
                              {"t": "2026-12-07T07:01:00Z", "event": "run_start"},
                              {"t": "2026-12-07T07:15:00Z", "event": "input_heal"}]}, open(tl, "w"))
        rc7, o7 = settle(lambda _x: None)                           # first NOT SETTLED this run: restage once
        rc8, o8 = settle(lambda _x: None)                           # again: END
        _l = json.load(open(tl))
        _l["events"].append({"t": "2026-12-07T07:20:00Z", "event": "input_heal"})
        json.dump(_l, open(tl, "w"))
        rc9, o9 = settle(lambda _x: None)                           # a second heal this run: refused before polling
        check("review: --settle — the restage instruction comes once per run (input_restage logged), only for a chat-"
              "staged record with a timing log; a second input_heal this run is refused; every other end is the END line",
              rc5 == 2 and "CHAT BLOCK, END" in o5 and "--stage-inputs" not in o5
              and rc6 == 2 and "--stage-inputs" not in o6
              and rc7 == 2 and "--stage-inputs --trigger <Step>" in o7
              and sum(1 for e in json.load(open(tl))["events"] if e.get("event") == "input_restage") == 1
              and rc8 == 2 and "CHAT BLOCK, END" in o8 and "--stage-inputs" not in o8
              and rc9 == 2 and "already used in this run" in o9 and "NOT SETTLED" not in o9
              and _input_heals_this_run() == 2)
        # P-A3: stop code + reuse after an input heal
        os.environ["FW_HOME"] = td
        blk = os.path.join(td, "blk.md")
        open(blk, "w").write("earlier line [HS:PROSE] note\nHARD STOP [HS:INPUT] (INPUT-SOURCE-LAW) — 4 files\n")
        import argparse as _ap
        ns = _ap.Namespace(state="HARD_STOP", exam="EXA", paper="1", batch="2", of="2", files="", chat_file=blk,
                           review_parts=None, tokens_note=None)
        with _cl.redirect_stdout(_io.StringIO()):
            worker_report_write(ns)
            buf = _io.StringIO()
            with _cl.redirect_stdout(buf):
                worker_report_show(_ap.Namespace(exam="EXA", paper="1", part=1))
        shown = buf.getvalue()
        rep_ = json.load(open(_report_path("EXA", "1")))
        mt = os.path.getmtime(_report_path("EXA", "1"))
        tstr = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(mt))
        base = [{"event": "run_start"}, {"event": "worker_start", "agent": "standby"}, {"event": "standby_used"},
                {"event": "jobs_return", "agents": [["worker", 535428]]}]
        heal = base + [{"event": "input_heal", "t": tstr}]
        ls = _room_last_state("EXA", "1")
        d_heal = worker_room_decide(heal, "final-assembly", ls, w_given=566282)
        d_noheal = worker_room_decide(base, "final-assembly", ls, w_given=566282)
        d_infra = worker_room_decide(heal, "final-assembly", dict(ls, stop_code="INFRA"), w_given=566282)
        d_none = worker_room_decide(heal, "final-assembly", dict(ls, stop_code=None), w_given=566282)
        d_old = worker_room_decide(heal, "final-assembly", "HARD_STOP", w_given=566282)
        d_before = worker_room_decide(base + [{"event": "input_heal", "t": "2001-01-01T00:00:00Z"}],
                                      "final-assembly", ls, w_given=566282)
        d_full = worker_room_decide(heal, "continue", ls, w_given=566282)
        C_INPUT_STOP_REUSE = False
        d_off = worker_room_decide(heal, "final-assembly", ls, w_given=566282)
        C_INPUT_STOP_REUSE = True
        C_ROOM_ONE_RULE = False
        try:
            d_heal_r1 = worker_room_decide(heal, "final-assembly", ls, w_given=566282)
        finally:
            C_ROOM_ONE_RULE = True
        _hl = d_heal["line"]
        check("review: both prefixes form ONE send-as string, ROOM CHECKED first, then INPUTS RESTORED; without the "
              "room prefix the heal line names INPUTS RESTORED alone",
              "send as: ROOM CHECKED: REUSE (" in _hl and " — input heal:" not in _hl
              and _hl.index("INPUTS RESTORED:") > _hl.index("ROOM CHECKED:")
              and "ROOM CHECKED" not in d_heal_r1["line"] and "prefixed INPUTS RESTORED:" in d_heal_r1["line"])
        check("R1.3.1 P-A3: stop_code is the LAST [HS:] tag and STOP CODE is shown after the STATE line; a healed "
              "INPUT stop with room REUSEs (INPUTS RESTORED:); no heal / a heal before the report / INFRA / no code / "
              "an old string state / the switch off -> FRESH; no room -> not REUSE",
              rep_.get("stop_code") == "INPUT" and shown.splitlines()[1] == "STOP CODE: INPUT"
              and d_heal["decision"] == "REUSE" and "INPUTS RESTORED:" in d_heal["line"]
              and d_noheal["decision"] == "FRESH" and d_infra["decision"] == "FRESH"
              and d_none["decision"] == "FRESH" and d_old["decision"] == "FRESH" and d_before["decision"] == "FRESH"
              and d_full["decision"] != "REUSE" and d_off["decision"] == "FRESH"
              and _stop_code("no tag") is None)
        # P-A4: the overlay is verified before a worker prompt and before a read inside it
        ov = os.path.join(td, "fw_effective")
        shutil.copytree(fx, ov, ignore=shutil.ignore_patterns(".verified", ".read_state", "__pycache__"))
        env2 = dict(env, FW_OVERLAY_DIR=ov)

        def run2(cwd, *argv):
            r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "bootstrap.py")]
                               + list(argv), cwd=cwd, env=env2, capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr
        rcp, op = run2(tmp, "--worker-prompt", "--trigger-text", "TestCreate EX M2")
        ok_p = rcp == 0 and "verified now" in op and "TestCreate EX M2" in op and os.path.exists(os.path.join(ov, ".verified"))
        rcq, oq = run2(tmp, "--worker-prompt", "--trigger-text", "TestCreate EX M2")
        os.remove(os.path.join(ov, ".verified"))
        rcr, orr = run2(ov, "--trigger", "TestCreate", "--read", "1")
        ok_r = rcr == 0 and "verified now" in orr and "[HARD STOP]" not in orr and "=== READ " in orr
        os.remove(os.path.join(ov, ".verified"))
        ps = [subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "bootstrap.py"),
                                "--worker-prompt", "--trigger-text", "T"], cwd=tmp, env=env2,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for _ in range(2)]
        outs = [p.communicate()[0] for p in ps]
        ok_c = all(p.returncode == 0 for p in ps) and sum(o.count("verified now") for o in outs) == 1
        os.remove(os.path.join(ov, ".verified"))
        with open(os.path.join(ov, "Framework_MockTestCreate.md"), "a", encoding="utf-8") as fh:
            fh.write("tamper\n")
        rct, ot = run2(tmp, "--worker-prompt", "--trigger-text", "T")
        ok_t = rct == 2 and "failed verification" in ot and "Step 7 WORKER" not in ot \
            and not os.path.exists(os.path.join(ov, ".verified"))
        env2["FW_OVERLAY_DIR"] = os.path.join(td, "absent")
        rca, oa = run2(tmp, "--worker-prompt", "--trigger-text", "T")
        check("R1.3.1 P-A4: --worker-prompt verifies an overlay without .verified first; a read inside it verifies "
              "then serves; two at once verify once; a tampered overlay fails like Step 0 and prints no prompt; no "
              "overlay is O2-7's (prompt printed)",
              ok_p and rcq == 0 and "verified now" not in oq and ok_r and ok_c and ok_t and rca == 0 and "T" in oa)
        C_ENSURE_EFFECTIVE_VERIFIED = False
        check("R1.3.1 P-A4: switched off -> a no-op", ensure_effective_verified(out=lambda *_: None) == 0)
        C_ENSURE_EFFECTIVE_VERIFIED = True
    finally:
        C_INPUT_HEAL, C_INPUT_STOP_REUSE, C_ENSURE_EFFECTIVE_VERIFIED = True, True, True
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def self_test():
    """Hermetic (D11): a tiny fixture corpus in a temp dir — its own routes.json,
    SPEC_SECTIONS.json built by spec_sections, SESSION_BUDGET.json and a MANIFEST.json
    from gen_manifest.py — and FW_* overrides pointing at temp dirs, so nothing under
    /mnt or /home/claude and no network is touched. Every sub-command runs as a
    subprocess exactly as a session runs it."""
    import subprocess, tempfile
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import spec_sections as ss
    passed, fails = 0, []

    def check(name, cond):
        nonlocal passed
        if cond:
            passed += 1
        else:
            fails.append(name)

    tmp = tempfile.mkdtemp(prefix="bootstrap_st_")
    env = dict(os.environ, FW_PROJECT_DIR=os.path.join(tmp, "project"),
               FW_UPLOADS_DIR=os.path.join(tmp, "uploads"),
               FW_ATTACH_DIR=os.path.join(tmp, "attach"), FW_HOME=os.path.join(tmp, "home"),
               FW_OVERLAY_DIR=os.path.join(tmp, "no_overlay"))   # R1.3.1 P-A4: never the session's real overlay

    def run(cwd, *argv):
        r = subprocess.run([sys.executable, os.path.join(here, "bootstrap.py")] + list(argv),
                           cwd=cwd, env=env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    # ── fixture corpus: a Step 7 spec named as the real one so its read set applies ──
    fx = os.path.join(tmp, "repo")
    os.makedirs(fx)
    mtc = ["# Framework_MockTestCreate v9.0", "# v9.0 — 2026-11-06 — fixture",
           "# MANDATE 0 — NO QUESTION CONTENT IN CHAT", "# MANDATE 1 — BATCH STOP LAW",
           "## S1-0 — SESSION CLASS", "class law",
           "## S4-1 — BATCH LAW"] + [f"batch rule line {i:05d}" for i in range(4300)] + [
           "## S13-1 — Final Assembly trigger", "fa",
           "## S13-2F — PRE-COMMIT ITEM SWEEP", "sweep",
           "## S13-2G — INDEPENDENT REVIEW", "review",
           "## S13-9A — Post-delivery footer", "footer law",
           "## S17-2 — Downstream handoff", "handoff", "# ═══════",
           "# §18 — AUDIT GATE GLOSSARY", "glossary law", "  | G-KEY | key entry per Q | YES | add it |",
           "# ═══════", "# §19 — EDGE-CASE CHECKLIST", "edge law",
           "# END OF Framework_MockTestCreate v9.0", ""]
    files = {"Framework_MockTestCreate.md": "\n".join(mtc),
             "Framework_MockTestOrchestrate.md":
                 "# Framework_MockTestOrchestrate v1.0.0\n# v1.0.0 — 2026-11-06 — fixture\n"
                 "## O0-1 — orchestrator law\nPART A\n# END OF Framework_MockTestOrchestrate v1.0.0\n",
             "Framework_Footer.md": "# Framework_Footer v1.0\n## F-1 — footer\nfooter\n"
                                    "# END OF Framework_Footer v1.0\n"}
    for name, text in files.items():
        with open(os.path.join(fx, name), "w", encoding="utf-8") as fh:
            fh.write(text)
    route = ["Framework_MockTestCreate.md", "Framework_MockTestOrchestrate.md",
             "Framework_Footer.md"]
    with open(os.path.join(fx, "routes.json"), "w", encoding="utf-8") as fh:
        json.dump({"TestCreate": route, "PYQScan": ["Framework_Footer.md"],
                   "PYQDraft": ["Framework_Footer.md"]}, fh)
    with open(os.path.join(fx, "SESSION_BUDGET.json"), "w", encoding="utf-8") as fh:
        json.dump({"bytes_per_token": 2.3, "orchestrated": {"TestCreate": {
            "orchestrator_spec": "Framework_MockTestOrchestrate.md"}}}, fh)
    with open(os.path.join(fx, "SPEC_SECTIONS.json"), "w", encoding="utf-8") as fh:
        fh.write(ss.render(ss.build(fx)))
    subprocess.run([sys.executable, os.path.join(here, "gen_manifest.py")], cwd=fx, env=env,
                   capture_output=True, check=True)
    sec = json.load(open(os.path.join(fx, "SPEC_SECTIONS.json"), encoding="utf-8"))
    bs_path = os.path.join(fx, "batch_state.json")
    with open(bs_path, "w", encoding="utf-8") as fh:
        json.dump({"batch_plan": [{"batch_id": "B1"}, {"batch_id": "B2"}, {"batch_id": "B3"}],
                   "batches_completed": [], "current_batch": "B1"}, fh)

    # D1 + D5: verify passes; surface notice when the project dir is absent; budget block
    rc, out = run(fx, "--trigger", "TestCreate")
    # R1.3.3 T-4 / T-6: a TestCreate read leaves the on-demand text out (the §18 glossary of this fixture)
    final_n = sum(len(ss.pack_chunks(os.path.join(fx, f), ss.chunk_plan(sec, f, "FINAL", fx, "TestCreate",
                                                                        ("@ondemand",)))) for f in route)
    _odl = {(f, j) for f in route for rs in ((sec["files"][f].get("ondemand_ranges") or {}).values())
            for a, b in rs for j in range(a, b + 1)}
    check("verify passes on the fixture corpus", rc == 0 and "VERIFIED" in out)
    check("D1 surface notice when the project dir is absent",
          "SURFACE: project files are not mounted" in out and "--stage-inputs" in out)
    check("D5 orchestrated notice precedes the budget block",
          "STEP 7 RUNS ORCHESTRATED (owner decision OD-2026-11-06)" in out
          and out.index("STEP 7 RUNS ORCHESTRATED") < out.index("PRE-WORK READ BUDGET"))
    check("D5 Step 7 FINAL wording and measured read method",
          "FULL READ REQUIRED — no exception. This session may run Final Assembly and commit "
          "the registry." in out and "READ METHOD (measured 2026-11-06)" in out
          and f"for K = 1..{final_n}," in out and "188,024" not in out
          and "section_rules.md" not in out)
    check("D5 orchestrated notice is also the LAST lines of the output",
          out.rstrip().endswith("sends you to DIRECT MODE.")
          and out.count("STEP 7 RUNS ORCHESTRATED") == 2)
    with open(os.path.join(fx, "bs_adv.json"), "w", encoding="utf-8") as fh:
        json.dump({"batch_plan": [{"batch_id": "B1"}, {"batch_id": "B2"}],
                   "batches_completed": [], "current_batch": "B1"}, fh)
    rc, out = run(fx, "--trigger", "TestCreate", "--progress", "bs_adv.json")
    check("D5 Step 7 NON-FINAL advisory names the escalation read, not Step 5's writer",
          rc == 0 and "SESSION CLASS: NON-FINAL" in out and "run_synthesise" not in out
          and "--read K --escalate" in out and "Final Assembly (MTC S1-0)" in out)
    os.remove(os.path.join(fx, "bs_adv.json"))
    rc, out = run(fx, "--trigger", "PYQDraft")
    check("D5 generic FINAL wording never names a Step 5 writer",
          "FULL READ REQUIRED — no exception. This session may write final artefacts." in out
          and "section_rules" not in out and "STEP 7 RUNS ORCHESTRATED" not in out)

    # D6/D7: FINAL session read, chunk by chunk
    def read_all(*extra, n=None):
        outs, k = [], 1
        while True:
            rc, out = run(fx, "--trigger", "TestCreate", "--read", str(k), *extra)
            if rc != 0:
                return outs, rc, out
            outs.append(out)
            m = re.search(r"chunk \d+ of (\d+)", out)
            if k == int(m.group(1)) or k == n:
                return outs, 0, out
            k += 1

    def bodies(outs):
        return "".join(re.search(r"===\n(.*)=== END chunk", o, re.S).group(1) for o in outs)

    def state(role="session", esc=False):
        p = os.path.join(fx, READ_STATE_DIR, f"current_{role}" + ("_escalate" if esc else ""))
        rid = open(p, encoding="utf-8").read().strip()
        return json.load(open(os.path.join(fx, READ_STATE_DIR, rid + ".json"), encoding="utf-8"))

    def codes(st):
        return " ".join(f"{nn}={c}" for nn, c in st["anchors"].items())

    outs, rc, last = read_all()
    st = state()
    whole = "".join("\n".join(ln for j, ln in enumerate(open(os.path.join(fx, f), encoding="utf-8").read().split("\n"), 1)
                              if (f, j) not in _odl) for f in route)
    _cutnote = re.compile(r"        ⋯ \(lines \d+-\d+: [^\n]*\n")
    check("FINAL read serves every routed spec whole, byte for byte (R1.3.3: but its on-demand text)",
          rc == 0 and len(outs) == final_n and _cutnote.sub("", bodies(outs)) == whole and len(_odl) == 4
          and "glossary law" not in bodies(outs) and "edge law" in bodies(outs))
    rc, out = run(fx, "--show-section", "GLOSSARY:G-KEY", "--spec", "Framework_MockTestCreate.md")
    rc2, out2 = run(fx, "--show-section", "GLOSSARY", "--spec", "Framework_MockTestCreate.md")
    rc3, out3 = run(fx, "--show-section", "GLOSSARY:G-NOPE", "--spec", "Framework_MockTestCreate.md")
    rc4, out4 = run(fx, "--show-section", "S13-9A", "--spec", "Framework_MockTestCreate.md")
    rc5, out5 = run(fx, "--show-section", "S99-9", "--spec", "Framework_MockTestCreate.md")
    check("R1.3.3 --show-section prints on-demand text, one gate's glossary rows, a section; unknown -> exit 2",
          rc == 0 and "| G-KEY |" in out and "glossary law" not in out
          and rc2 == 0 and "glossary law" in out2 and "edge law" not in out2
          and rc3 == 2 and "no entry for G-NOPE" in out3 and rc4 == 0 and "footer law" in out4
          and "## S17-2" not in out4 and rc5 == 2)
    check("every chunk within 300 lines and 28,000 B",
          all(c["end"] - c["start"] + 1 <= 300 for c in st["chunks"])
          and all(len(re.search(r"===\n(.*)=== END", o, re.S).group(1).encode()) <= 28000
                  for o in outs))
    akt = [k for k, o in enumerate(outs, 1) if "<<READ-ANCHOR" in o]
    check("anchors on chunk 1, every 8th and the last",
          final_n > 16 and akt == sorted({1, final_n} | set(range(8, final_n, 8)))
          and outs[0].rstrip().endswith("you will be asked for it>>"))
    check("READ COMPLETE after the last chunk names the retention command",
          "READ COMPLETE" in last and "--retention" in last)
    rc, out = run(fx, "--retention", codes(st))
    check("retention PASS with every anchor", rc == 0 and "RETENTION: PASS" in out)
    bad = codes(st).replace(st["anchors"]["01"], "BBBBBBB")
    rc, out = run(fx, "--retention", bad, "--when", "before-batch")
    check("retention FAIL (exit 3) on one wrong code, never printing the codes",
          rc == 3 and "1 anchor(s) wrong or missing" in out
          and all(c not in out for c in st["anchors"].values()))
    rc, out = run(fx, "--read-receipts")
    check("read receipts name lines, chunks, sha and retention",
          "READ RECEIPT Framework_MockTestCreate.md lines 1-" in out
          and f"retention FAIL" in out and st["read_id"] in out)
    rc, out = run(fx, "--trigger", "TestCreate", "--read", "1")
    rc2, out2 = run(fx, "--trigger", "TestCreate", "--read", "3")
    check("an out-of-order chunk is served with a READ ORDER warning",
          rc2 == 0 and "READ ORDER: expected chunk 2" in out2)
    rc, out = run(fx, "--retention", codes(state()))
    check("retention FAIL when a chunk was never read",
          rc == 3 and "chunk(s) never read" in out)
    rc, out = run(fx, "--trigger", "TestCreate", "--read", "999")
    check("unknown chunk exits 2", rc == 2)

    # NON-FINAL read: exactly the plan; preamble + banner read; S13-2F/2G not; escalation
    outs, rc, _ = read_all("--progress", bs_path)
    nf = state()
    lines = open(os.path.join(fx, "Framework_MockTestCreate.md"), encoding="utf-8").read().split("\n")
    served = {(c["file"], j) for c in nf["chunks"] for a, b in _chunk_segs(c) for j in range(a, b + 1)}
    plan = {(f, j) for f in route for a, b in ss.read_plan(sec, f, "NON-FINAL", "TestCreate", ("@ondemand",))
            for j in range(a, b + 1)}
    text = bodies(outs)
    check("NON-FINAL read covers exactly read_plan(NON-FINAL)",
          rc == 0 and nf["class"] == "NON-FINAL" and served == plan)
    check("NON-FINAL read serves the MANDATES and the §19 banner (R1.3.3: §18 on demand), not S13-2F/2G",
          "# MANDATE 0" in text and "# MANDATE 1" in text and "# §19 — EDGE" in text and "# §18 — AUDIT" not in text
          and "## S13-2F" not in text and "## S13-2G" not in text and "footer law" in text)
    outs_e, rc, _ = read_all("--progress", bs_path, "--escalate")
    esc = state(esc=True)
    eserved = {(c["file"], j) for c in esc["chunks"] for a, b in _chunk_segs(c) for j in range(a, b + 1)}
    check("escalation serves exactly the complement, as its own read",
          rc == 0 and esc["read_id"] != nf["read_id"] and not (eserved & served)
          and eserved | served == {(f, j) for f in route for j in range(1, sec["files"][f]["lines"] + 1)} - _odl
          and "## S13-2F" in bodies(outs_e) and "# MANDATE 0" not in bodies(outs_e))
    rc, out = run(fx, "--retention", codes(esc), "--escalate", "--when", "before-final")
    check("escalation retention checks the escalation read",
          rc == 0 and esc["read_id"] in out and "[before-final]" in out)
    os.remove(bs_path)
    for f in os.listdir(os.path.join(fx, READ_STATE_DIR)):
        if f.startswith("current_session"):
            os.remove(os.path.join(fx, READ_STATE_DIR, f))
    rc, out = run(fx, "--trigger", "TestCreate", "--read", "1", "--escalate")
    check("escalation without a session read is refused (exit 2), never 'nothing to read'",
          rc == 2 and "no session read" in out and "nothing to read" not in out)
    run(fx, "--trigger", "TestCreate", "--read", "1")
    rc, out = run(fx, "--trigger", "TestCreate", "--read", "1", "--escalate")
    check("escalation from a FINAL session reads nothing",
          rc == 0 and "ESCALATION: nothing to read" in out)

    # 2026.11.17 (P2d): a feature section is dropped only when the paper's own state PROVES the feature absent
    _af = os.path.join(tmp, "af")
    os.makedirs(_af)
    _afb = os.path.join(_af, "EX_M1_batch_state.json")
    _afk = os.path.join(_af, "EX_M1_answer_key.json")

    def _afw(bs_, cm_=None, fm_=None):
        json.dump(bs_, open(_afb, "w", encoding="utf-8"))
        if cm_ is None:
            if os.path.exists(_afk):
                os.remove(_afk)
        else:
            json.dump({"concept_map": cm_}, open(_afk, "w", encoding="utf-8"))
        _fmp = os.path.join(_af, "EX_fig_manifest.json")
        if fm_ is None:
            if os.path.exists(_fmp):
                os.remove(_fmp)
        else:
            json.dump(fm_, open(_fmp, "w", encoding="utf-8"))
        return _absent_features("TestCreate", _afb)
    _plan1 = [{"batch_id": 1}]
    _nf = {"batch_plan": _plan1, "figural_qs": {}, "figures_possible": False}
    check("P2d figures dropped only on proof (no plan / unknown / any figure trace -> served)",
          _afw(dict(_nf, l2_sources={}), {"1": {"stem_text": "x"}}) == ("figures",)
          and _afw(dict(_nf)) == ("figures",)
          and _afw({"batch_plan": _plan1, "figural_qs": {}}) == ()
          and _afw(dict(_nf, figures_possible=True)) == ()
          and _afw({"figural_qs": {}, "figures_possible": False}) == ()
          and _afw({"batch_plan": _plan1, "figures_possible": False}) == ()
          and _afw(dict(_nf, figural_qs={"3": {}})) == ()
          and _afw(dict(_nf, l2_sources={"4": "x"})) == ()
          and _afw(dict(_nf), {"2": {"figure_files": ["a.png"]}}) == ()
          and _afw(dict(_nf), None, {"questions": {"9": {}}}) == ()
          and _afw(dict(_nf), None, {"questions": {}}) == ("figures",)
          and _absent_features("PYQScan", _afb) == () and _absent_features("TestCreate", None) == ()
          and _absent_features("TestCreate", os.path.join(_af, "missing.json")) == ())
    # R1.3.1 C1: stimulus and NAT, each on its own proof
    global C_FEATURE_CUTS_R131
    _fp = {"batch_plan": _plan1, "figures_possible": True, "stimulus_groups": {}, "passage_linked_qs": [],
           "cloze_linked_qs": [], "features_possible": {"nat": False, "stimulus": False}}
    _c1_both = _afw(dict(_fp), {"1": {"qtype": "mcq", "answer_type": "option"}, "2": {"stem_text": "x"}})
    _c1_nat_item = _afw(dict(_fp), {"1": {"qtype": "nat"}})
    _c1_numeric = _afw(dict(_fp), {"1": {"qtype": "mcq", "answer_type": "numerical"}})
    _c1_group = _afw(dict(_fp, stimulus_groups={"G1": [1, 2]}))
    _c1_linked = _afw(dict(_fp, passage_linked_qs=[3]))
    _c1_norec = _afw({k: v for k, v in _fp.items() if k != "features_possible"})
    _c1_true = _afw(dict(_fp, features_possible={"nat": True, "stimulus": True}))
    _c1_nogroups = _afw({k: v for k, v in _fp.items() if k != "stimulus_groups"})
    _c1_all = _afw(dict(_fp, figures_possible=False, figural_qs={}), {"1": {"stem_text": "x"}})
    C_FEATURE_CUTS_R131 = False
    _c1_off = _afw(dict(_fp, figures_possible=False, figural_qs={}), {"1": {"stem_text": "x"}})
    C_FEATURE_CUTS_R131 = True
    check("R1.3.1 C1: stimulus / NAT left out only on proof (record False, no group or linked item, no numerical "
          "answer); unknown / True / missing stimulus_groups -> served; off -> figures only",
          _c1_both == ("stimulus", "nat") and _c1_nat_item == ("stimulus",) and _c1_numeric == ("stimulus",)
          and _c1_group == ("nat",) and _c1_linked == ("nat",) and _c1_norec == () and _c1_true == ()
          and _c1_nogroups == ("nat",) and _c1_all == ("figures", "stimulus", "nat") and _c1_off == ("figures",))
    open(_afb, "w").write("{not json")
    check("P2d an unreadable state serves everything", _absent_features("MockCreate", _afb) == ())

    # orchestrator role: only the orchestrator spec, whole
    outs, rc, _ = read_all("--role", "orchestrator")
    check("orchestrator role reads only the orchestrator spec",
          rc == 0 and bodies(outs) == files["Framework_MockTestOrchestrate.md"]
          and {c["file"] for c in state("orchestrator")["chunks"]}
          == {"Framework_MockTestOrchestrate.md"})
    o_st = state("orchestrator")
    rc, out = run(fx, "--retention", codes(o_st), "--role", "orchestrator")
    check("orchestrator retention without --trigger checks the orchestrator read",
          rc == 0 and f"RETENTION: PASS {o_st['read_id']}" in out)
    rc, out = run(fx, "--retention", "01=BBBBBBB", "--role", "orchestrator")
    check("orchestrator retention FAIL names the orchestrator re-read",
          rc == 3 and "--role orchestrator --read 1" in out)
    rc, out = run(fx, "--trigger", "PYQScan", "--role", "orchestrator", "--read", "1")
    check("orchestrator role refuses a trigger that is not orchestrated", rc == 2)
    # 2026.12.02 (Phase 1B — G6): on the REAL corpus, a worker-side read plan (session / standby) skips Orchestrate
    # PART A (O1-1 .. O2-11); the orchestrator's plan serves it whole (bootstrap._plans carries the role through)
    _cwd_g6 = os.getcwd()
    try:
        os.chdir(here)
        _sec_g6 = _load_json("SPEC_SECTIONS.json") or {}
        _of = "Framework_MockTestOrchestrate.md"

        def _g6_lines(role):
            pl = _plans(_sec_g6, [_of], "FINAL", "TestCreate", (), role).get(_of) or []
            return {j for call in pl for a, b in call for j in range(a, b + 1)}
        _g6_ol = open(_of, encoding="utf-8").read().split("\n") if os.path.exists(_of) else []
        _g6_o, _g6_w, _g6_s = _g6_lines("orchestrator"), _g6_lines("session"), _g6_lines("standby")
        _g6_cut = _g6_o - _g6_w
        check("worker-side read plan skips Orchestrate PART A (O1-1 .. O2-11); the orchestrator's keeps it",
              bool(_g6_ol) and _g6_w == _g6_s and _g6_cut and _g6_w < _g6_o
              and _g6_ol[min(_g6_cut) - 1].startswith("## O1-1 ") and _g6_ol[max(_g6_cut)].startswith("## O3-1 ")
              and any(_g6_ol[j - 1].startswith("## O3-1 ") for j in _g6_w))
    finally:
        os.chdir(_cwd_g6)

    # D2-D4 staging
    att = os.path.join(tmp, "attach", "sess1")
    os.makedirs(att)
    with open(os.path.join(att, "0a1b2c3d-My_Notes.json"), "w", encoding="utf-8") as fh:
        fh.write('{"a": 1}')
    up = env["FW_UPLOADS_DIR"]
    os.makedirs(up)
    with open(os.path.join(up, "My_Notes.json"), "w", encoding="utf-8") as fh:
        fh.write("stale")
    os.chmod(os.path.join(up, "My_Notes.json"), 0o444)
    rc, out = run(fx, "--stage-inputs")
    check("stage-inputs strips the 8-hex prefix and replaces a read-only target",
          rc == 0 and "STAGED ATTACHMENT My_Notes.json 8 B" in out
          and open(os.path.join(up, "My_Notes.json"), encoding="utf-8").read() == '{"a": 1}')
    check("stage-inputs prints the project-doc procedure while the project dir is empty",
          "PROJECT FILES ARE NOT MOUNTED ON THIS SURFACE" in out
          and "NEXT: continue with rule 2a" in out)
    rc, out = run(fx, "--trigger", "TestCreate")
    check("D1 notice is silent once the project dir exists and attachments are staged",
          rc == 0 and "SURFACE:" not in out)
    proj = env["FW_PROJECT_DIR"]
    src = os.path.join(tmp, "Framework_X.md")
    with open(src, "w", encoding="utf-8") as fh:
        fh.write("# Framework_X v1\n")
    rc, out = run(fx, "--stage-doc", "Framework_X.md", "--from", src)
    check("stage-doc --from copies and records mode file",
          rc == 0 and out.startswith("STAGED file Framework_X.md 17 B sha256 "))
    rc, out = run(fx, "--stage-doc", "My_Notes.json", "--from", os.path.join(up, "My_Notes.json"))
    check("stage-doc from the uploads dir records mode attachment",
          rc == 0 and out.startswith("STAGED attachment My_Notes.json"))
    with open(os.path.join(proj, "cfg.json"), "w", encoding="utf-8") as fh:
        fh.write('{"ok": true}')
    rc, out = run(fx, "--stage-doc", "cfg.json", "--typed")
    check("stage-doc --typed validates in place", rc == 0 and out.startswith("STAGED typed cfg.json"))
    txd = os.path.join(fx, "tx"); os.makedirs(txd, exist_ok=True)
    big_doc = '{\n  "exam_code": "EX",\n  "v": "' + "é—x" * 9000 + '"\n}'
    lf = os.path.join(fx, "lf.txt")
    with open(lf, "w", encoding="utf-8") as fh:
        fh.write("# rules\nline two\n")
    recs = [
        {"type": "user", "message": {"content": [{"type": "tool_result", "content": [
            {"type": "text", "text": json.dumps({"method": "project_read", "path": "EX_old.json",
                                                 "content": '{"v": 1}'})}]}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "content": json.dumps(
            {"method": "project_read", "path": "EX_big.json", "content": big_doc})}]}},
        {"toolUseResult": json.dumps({"method": "project_read", "path": "EX_old.json",
                                      "content": '{"v": 2}'})},
        {"x": json.dumps({"method": "project_read", "path": "EX_rules.md", "local_file": lf,
                          "size_bytes": 18})},
        {"x": json.dumps({"method": "project_read", "path": "EX Syllabus.docx",
                          "content": "text"})},
        {"x": json.dumps({"method": "project_read", "path": "EX_bad.json", "content": "{nope"})},
    ]
    with open(os.path.join(txd, "s.jsonl"), "w", encoding="utf-8") as fh:
        for r in recs:
            fh.write(json.dumps(r) + "\n")
    env["FW_TRANSCRIPT_GLOB"] = os.path.join(txd, "*.jsonl")
    rc, out = run(fx, "--stage-project-docs")
    pj = env["FW_PROJECT_DIR"]
    check("stage-project-docs stages inline results byte-exact, newest wins, copies local_file, "
          "skips document uploads and reports an invalid one (exit 2)",
          rc == 2 and open(os.path.join(pj, "EX_big.json"), encoding="utf-8").read() == big_doc
          and open(os.path.join(pj, "EX_old.json")).read() == '{"v": 2}'
          and open(os.path.join(pj, "EX_rules.md")).read() == "# rules\nline two\n"
          and "SKIPPED EX Syllabus.docx" in out and "NOT STAGED: EX_bad.json" in out
          and "STAGED project-record EX_big.json" in out
          and not os.path.exists(os.path.join(pj, "EX Syllabus.docx")))
    env["FW_TRANSCRIPT_GLOB"] = os.path.join(txd, "none", "*.jsonl")
    rc, out = run(fx, "--stage-project-docs")
    check("stage-project-docs without any record says NOT STAGED (exit 2)",
          rc == 2 and out.startswith("NOT STAGED: no project_read result"))
    for _n in ("EX_big.json", "EX_old.json", "EX_rules.md"):
        os.unlink(os.path.join(pj, _n))
    _rp = os.path.join(pj, STAGED_RECORD)
    _r = _load_json(_rp) or {}
    for _n in ("EX_big.json", "EX_old.json", "EX_rules.md"):
        _r.pop(_n, None)
    with open(_rp, "w", encoding="utf-8") as fh:
        json.dump(_r, fh, indent=2)
    with open(os.path.join(proj, "bad.json"), "w", encoding="utf-8") as fh:
        fh.write('{"ok": tru')
    rc, out = run(fx, "--stage-doc", "bad.json", "--typed")
    check("stage-doc refuses invalid JSON (exit 2, HS:INPUT)",
          rc == 2 and "HARD STOP [HS:INPUT] STAGE-INVALID bad.json: not valid JSON" in out)
    with open(os.path.join(proj, "eng.py"), "w", encoding="utf-8") as fh:
        fh.write("def f(:\n")
    rc, out = run(fx, "--stage-doc", "eng.py", "--typed")
    check("stage-doc refuses python that does not compile", rc == 2 and "does not compile" in out)
    rc, out = run(fx, "--stage-inputs")
    check("stage-inputs points at spec_source once a project spec is staged",
          "NEXT: python3 spec_source.py --resolve" in out and "PROJECT FILES ARE NOT" not in out)
    rc, out = run(fx, "--stage-status")
    check("stage-status reports STAGING COMPLETE with the typed count",
          rc == 0 and "STAGING COMPLETE — 5 file(s)" in out and "(1 typed" in out)
    env["FW_PROJECT_DIR"] = os.path.join(tmp, "empty_project")
    rc, out = run(fx, "--stage-status")
    check("stage-status on an empty project dir is STAGING-EMPTY (exit 2)",
          rc == 2 and "HARD STOP [HS:INPUT] STAGING-EMPTY" in out)
    env["FW_PROJECT_DIR"] = proj

    # Edge cases (final review 2026-11-06), in their own directories.
    keep = {k: env[k] for k in ("FW_PROJECT_DIR", "FW_UPLOADS_DIR", "FW_ATTACH_DIR")}
    e_att = os.path.join(tmp, "e_attach")
    env.update(FW_PROJECT_DIR=os.path.join(tmp, "e_project"),
               FW_UPLOADS_DIR=os.path.join(tmp, "e_uploads"), FW_ATTACH_DIR=e_att)
    os.makedirs(os.path.join(e_att, "s1")); os.makedirs(os.path.join(e_att, "s2"))
    _old = os.path.join(e_att, "s2", "ffffffff-EX_registry.json")
    _new = os.path.join(e_att, "s1", "00000000-EX_registry.json")
    with open(_old, "w", encoding="utf-8") as fh:
        fh.write('{"v": "old"}')
    with open(_new, "w", encoding="utf-8") as fh:
        fh.write('{"v": "new"}')
    os.utime(_old, (time.time() - 500, time.time() - 500))
    rc, out = run(fx, "--stage-inputs", "--trigger", "TestCreate")
    rcv, outv = run(fx, "--trigger", "PYQDraft")
    check("the newest attachment of a name wins, lands in uploads and project, and the "
          "SURFACE notice goes silent",
          rc == 0 and out.count("STAGED ATTACHMENT EX_registry.json") == 1
          and open(os.path.join(env["FW_UPLOADS_DIR"], "EX_registry.json")).read() == '{"v": "new"}'
          and open(os.path.join(env["FW_PROJECT_DIR"], "EX_registry.json")).read() == '{"v": "new"}'
          and "SURFACE:" not in outv)
    _blob = os.path.join(tmp, "blob.bin")
    with open(_blob, "wb") as fh:
        fh.write(b"PK\x03\x04\x00\xff binary")
    with open(os.path.join(txd, "e.jsonl"), "w", encoding="utf-8") as fh:
        for r in ({"x": json.dumps({"method": "project_read", "path": "EX_registry.json",
                                    "content": '{"v": "project"}'})},
                  {"x": json.dumps({"method": "project_read", "path": "EX Pattern.xlsx",
                                    "file_kind": "blob", "local_file": _blob})}):
            fh.write(json.dumps(r) + "\n")
    env["FW_TRANSCRIPT_GLOB"] = os.path.join(txd, "e.jsonl")
    rc, out = run(fx, "--stage-project-docs")
    check("stage-project-docs never replaces an attached file and stages a blob byte for byte",
          rc == 0 and "KEPT ATTACHMENT EX_registry.json" in out
          and open(os.path.join(env["FW_PROJECT_DIR"], "EX_registry.json")).read() == '{"v": "new"}'
          and open(os.path.join(env["FW_PROJECT_DIR"], "EX Pattern.xlsx"), "rb").read()
          == open(_blob, "rb").read())
    with open(os.path.join(e_att, "s1", "11111111-EX_cfg.json"), "w", encoding="utf-8") as fh:
        fh.write('{"cut": ')
    rc, out = run(fx, "--stage-inputs")
    check("an attached JSON that does not parse stops staging (exit 2)",
          rc == 2 and "STAGE-INVALID EX_cfg.json" in out and "STAGING STOPPED" in out
          and "NEXT:" not in out)
    env.update(keep)
    env["FW_TRANSCRIPT_GLOB"] = os.path.join(txd, "none", "*.jsonl")

    # Blind-review fixes (2026-11-06).
    rc, out = run(fx, "--stage-doc", "../escape.md", "--from", src)
    check("stage-doc refuses a name that is a path",
          rc == 2 and "plain file name" in out
          and not os.path.exists(os.path.join(os.path.dirname(proj), "escape.md")))
    with open(os.path.join(txd, "p.jsonl"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"x": json.dumps({"method": "project_read", "path": "dir/",
                                              "content": "T"})}) + "\n")
        fh.write(json.dumps({"x": json.dumps({"method": "project_read", "path": "EX_ok.md",
                                              "content": "ok\n"})}) + "\n")
    env["FW_TRANSCRIPT_GLOB"] = os.path.join(txd, "p.jsonl")
    rc, out = run(fx, "--stage-project-docs")
    check("stage-project-docs survives a path that is not a file name and leaves no temp file",
          rc == 2 and "not a file name" in out and "STAGED project-record EX_ok.md" in out
          and not [f for f in os.listdir(proj) if f.startswith(".incoming_")])
    with open(os.path.join(proj, STAGED_RECORD), "w", encoding="utf-8") as fh:
        fh.write("{oops")
    rc, out = run(fx, "--stage-project-docs")
    rc2, out2 = run(fx, "--stage-inputs")
    check("a corrupt staging record stops project staging and is rebuilt by stage-inputs",
          rc == 2 and "STAGE-RECORD" in out and rc2 == 0 and "has been rebuilt" in out2
          and (_load_json(os.path.join(proj, STAGED_RECORD)) or {}).get(
              "My_Notes.json", {}).get("mode") == "attachment")
    os.remove(os.path.join(proj, "EX_ok.md"))
    env["FW_TRANSCRIPT_GLOB"] = os.path.join(txd, "none", "*.jsonl")
    run(fx, "--trigger", "TestCreate")
    with open(os.path.join(fx, "Framework_Footer.md"), "a", encoding="utf-8") as fh:
        fh.write("x\n")
    rc, out = run(fx, "--trigger", "TestCreate")
    rc2, out2 = run(fx, "--trigger", "TestCreate", "--read", "1")
    check("a failed verify removes .verified, so no read is served afterwards",
          rc == 1 and rc2 == 1 and "no .verified" in out2
          and not os.path.exists(os.path.join(fx, ".verified")))
    with open(os.path.join(fx, "Framework_Footer.md"), "w", encoding="utf-8") as fh:
        fh.write(files["Framework_Footer.md"])
    run(fx, "--trigger", "TestCreate")
    orch_st = None
    run(fx, "--trigger", "TestCreate", "--role", "orchestrator", "--read", "1")
    orch_st = json.load(open(os.path.join(fx, READ_STATE_DIR, open(os.path.join(
        fx, READ_STATE_DIR, "current_orchestrator")).read().strip() + ".json")))
    _a1 = orch_st["anchors"]["01"]
    rc, out = run(fx, "--role", "orchestrator", "--retention", "1" + "01=" + _a1)
    rc2, out2 = run(fx, "--role", "orchestrator", "--retention", "01=BBBBBBB 01=" + _a1)
    rc3, out3 = run(fx, "--role", "orchestrator", "--retention", "01=" + _a1)
    check("retention ignores a code glued to other digits and refuses two different codes "
          "for one anchor", rc == 3 and rc2 == 3 and rc3 == 0)

    # A reader that closes the pipe early never produces a traceback, and the command
    # still does its work (here: .verified is written).
    if os.path.exists(os.path.join(fx, ".verified")):
        os.remove(os.path.join(fx, ".verified"))
    rp = subprocess.run(f'"{sys.executable}" "{os.path.join(here, "bootstrap.py")}" '
                        f'--trigger TestCreate | head -1', shell=True, cwd=fx, env=env,
                        capture_output=True, text=True)
    check("output cut by `| head` gives no traceback and the verify still completes",
          "Traceback" not in rp.stderr and "BrokenPipe" not in rp.stderr
          and rp.stdout.startswith("[OK] FRAMEWORK")
          and os.path.exists(os.path.join(fx, ".verified")))

    # D9/D10 worker hand-off
    chat = os.path.join(tmp, "chat.txt")
    with open(chat, "w", encoding="utf-8") as fh:
        fh.write("Batch 1 delivered.\n")
    common = ["--worker-report", "write", "--exam", "EX", "--paper", "2", "--batch", "1",
              "--of", "4", "--chat-file", chat]
    rc, out = run(fx, *common, "--state", "BATCH_DELIVERED", "--files", src + ",/nope/x.docx")
    check("worker-report refuses a listed file that does not exist", rc == 2)
    rc, out = run(fx, *common, "--state", "DONE", "--files", src)
    check("worker-report refuses a state outside the closed set", rc == 2)
    comma = os.path.join(tmp, "EX_SUBJ_Reasoning, General Intelligence_01_Q1to10.docx")
    with open(comma, "w", encoding="utf-8") as fh:
        fh.write("docx")
    rc, out = run(fx, "--worker-report", "write", "--exam", "EXC", "--paper", "1", "--batch",
                  "1", "--of", "2", "--chat-file", chat, "--state", "BATCH_DELIVERED",
                  "--files", comma + ", " + src)
    rcs, outs = run(fx, "--worker-report", "show", "--exam", "EXC", "--paper", "1")
    check("worker-report keeps a file name that holds a comma whole",
          rc == 0 and rcs == 0 and f"  {comma}  (4 B)" in outs and f"  {src}  (17 B)" in outs)
    big = os.path.join(tmp, "big.txt")
    with open(big, "w", encoding="utf-8") as fh:
        fh.write("x\n" * 801)
    rc, out = run(fx, *(common[:-1] + [big]), "--state", "BATCH_DELIVERED", "--files", src)
    with open(big, "w", encoding="utf-8") as fh:
        fh.write("x\n" * 800)
    rc2, out2 = run(fx, "--worker-report", "write", "--exam", "EX800", "--paper", "1",
                    "--batch", "1", "--of", "1", "--chat-file", big,
                    "--state", "BATCH_DELIVERED", "--files", src)
    with open(big, "w", encoding="utf-8") as fh:
        fh.write(("y" * 99 + "\n") * 600 + "z\n")
    rc3, out3 = run(fx, *(common[:-1] + [big]), "--state", "BATCH_DELIVERED", "--files", src)
    check("worker-report refuses a chat block over 800 lines or 60,000 B and accepts exactly 800",
          rc == 2 and rc2 == 0 and rc3 == 2)
    rc_all = [run(fx, "--worker-report", "write", "--exam", "EXF", "--paper", "1", "--batch",
                  "0", "--of", "0", "--chat-file", chat, "--state", s_, "--files", "",
                  *(["--review-parts", tmp] if s_ in WORKER_STATES_NEED_PARTS else []))[0]
              for s_ in WORKER_STATES]
    rc_m = run(fx, "--worker-report", "write", "--state", "BATCH_DELIVERED", "--files", "",
               "--chat-file", chat)[0]
    rc_r = run(fx, "--worker-report", "write", "--exam", "EXF", "--paper", "1", "--batch", "5",
               "--of", "5", "--chat-file", chat, "--state", "REVIEW_REQUEST", "--files", "")[0]
    rc_g = run(fx, "--worker-report", "write", "--exam", "EXF", "--paper", "1", "--batch", "2",
               "--of", "5", "--chat-file", chat, "--state", "GRADE_REQUEST", "--files", "")[0]
    check("worker-report refuses missing --exam/--paper/--batch/--of and a REVIEW_REQUEST / GRADE_REQUEST "
          "without job folders", rc_m == 2 and rc_r == 2 and rc_g == 2)
    rc_g2, _ = run(fx, "--worker-report", "write", "--exam", "EXF", "--paper", "1", "--batch", "2",
                   "--of", "5", "--chat-file", chat, "--state", "GRADE_REQUEST", "--files", "",
                   "--review-parts", tmp)
    rc_gs, out_gs = run(fx, "--worker-report", "show", "--exam", "EXF", "--paper", "1")
    check("worker-report GRADE_REQUEST shows its job folders",
          rc_g2 == 0 and rc_gs == 0 and ("GRADE JOBS: " + tmp) in out_gs)
    rc_rt, _ = run(fx, "--worker-report", "write", "--exam", "EXF", "--paper", "1", "--batch", "2",
                   "--of", "5", "--chat-file", chat, "--state", "ROTATE", "--files", "")
    rc_rs, out_rs = run(fx, "--worker-report", "show", "--exam", "EXF", "--paper", "1")
    check("worker-report ROTATE prints the BATCH STATE progress sha", rc_rt == 0 and rc_rs == 0 and "PROGRESS: " in out_rs)
    # 2026.11.12 GAP-2026-11-12-HANDOVER-CHECKPOINT: a planned handover refreshes the checkpoint — the next
    # worker's restore keeps the batch in work; a failed worker's work since the last make is undone
    _h = env["FW_HOME"]
    env["FW_OUTPUTS"] = os.path.join(tmp, "outputs")
    os.makedirs(_h, exist_ok=True); os.makedirs(env["FW_OUTPUTS"], exist_ok=True)
    def _w(n, t):
        open(os.path.join(_h, n), "w").write(t)
    _w("CKX_M1_answer_key.json", "pre-batch"); _w("CKX_M1_batch_state.json", "b0")
    rc_c1, _ = run(fx, "--checkpoint", "make", "--exam", "CKX", "--paper", "1")             # (b) passed
    _w("CKX_M1_answer_key.json", "10 questions + grades"); _w("CKX_M1_batch_state.json", "b1-verifying")
    _w("q3_problem.png", "fig")
    rc_c2, _ = run(fx, "--checkpoint", "make", "--exam", "CKX", "--paper", "1")             # planned handover
    rc_c3, out_c3 = run(fx, "--checkpoint", "restore", "--exam", "CKX", "--paper", "1")     # the fresh worker
    kept = open(os.path.join(_h, "CKX_M1_answer_key.json")).read() == "10 questions + grades" \
        and os.path.exists(os.path.join(_h, "q3_problem.png"))
    rc_c4, _ = run(fx, "--checkpoint", "make", "--exam", "CKX", "--paper", "1")
    _w("CKX_M1_answer_key.json", "unproven work"); _w("CKX_stray.json", "x")
    rc_c5, _ = run(fx, "--checkpoint", "restore", "--exam", "CKX", "--paper", "1")         # after a RETENTION_FAIL
    undone = open(os.path.join(_h, "CKX_M1_answer_key.json")).read() == "10 questions + grades" \
        and not os.path.exists(os.path.join(_h, "CKX_stray.json"))
    rc_c6, out_c6 = run(fx, "--checkpoint", "status", "--exam", "CKX", "--paper", "1")
    check("checkpoint: a planned handover keeps the batch in work; a failed worker's unproven work is undone",
          (rc_c1, rc_c2, rc_c3, rc_c4, rc_c5, rc_c6) == (0, 0, 0, 0, 0, 0) and kept and undone
          and "RESTORED" in out_c3 and "none" in out_c6)
    rc_h, out_h = run(fx, "--retention", "01=XXXX", "--when", "handover")
    check("retention accepts --when handover", "invalid choice" not in out_h and "RETENTION" in out_h)
    check("worker-report accepts --files \"\" (no files) for every state",
          rc_all == [0] * len(WORKER_STATES))
    empty = os.path.join(tmp, "empty.txt")
    open(empty, "w").close()
    rc, out = run(fx, *(common[:-1] + [empty]), "--state", "PAPER_DELIVERED", "--files", src)
    check("worker-report refuses an empty chat block for PAPER_DELIVERED", rc == 2)
    rc, out = run(fx, "--worker-report", "show", "--exam", "EX", "--paper", "2")
    check("worker-report show without a report is WORKER-REPORT-MISSING (exit 2)",
          rc == 2 and "HARD STOP [HS:INFRA] WORKER-REPORT-MISSING" in out)
    rc, out = run(fx, *common, "--state", "BATCH_DELIVERED", "--files", src)
    rc2, out2 = run(fx, "--worker-report", "show", "--exam", "EX", "--paper", "2")
    check("worker-report show prints the files and the chat block verbatim",
          rc == 0 and rc2 == 0
          and out2.startswith("WORKER REPORT EX M2 — STATE BATCH_DELIVERED — batch 1 of 4")
          and f"  {src}  (17 B)" in out2
          and "-----\nBatch 1 delivered.\n----- END CHAT BLOCK part 1 of 1 -----" in out2)
    os.utime(src, (time.time() + 60, time.time() + 60))
    rc, out = run(fx, "--worker-report", "show", "--exam", "EX", "--paper", "2")
    check("worker-report show refuses a report older than a file it lists", rc == 2)
    gone = os.path.join(tmp, "gone.docx")
    with open(gone, "w", encoding="utf-8") as fh:
        fh.write("v1")
    run(fx, "--worker-report", "write", "--exam", "EXG", "--paper", "1", "--batch", "1", "--of",
        "2", "--chat-file", chat, "--state", "BATCH_DELIVERED", "--files", gone)
    os.utime(gone, (time.time() - 100, time.time() - 100))
    with open(gone, "w", encoding="utf-8") as fh:
        fh.write("v2")
    os.utime(gone, (time.time() - 100, time.time() - 100))
    rc, out = run(fx, "--worker-report", "show", "--exam", "EXG", "--paper", "1")
    os.remove(gone)
    rc2, out2 = run(fx, "--worker-report", "show", "--exam", "EXG", "--paper", "1")
    check("worker-report show refuses a listed file that changed or is gone (WORKER-REPORT-STALE)",
          rc == 2 and "WORKER-REPORT-STALE" in out and rc2 == 2 and "WORKER-REPORT-STALE" in out2)
    big = os.path.join(fx, "big_block.md")
    with open(big, "w", encoding="utf-8") as fh:
        fh.write("".join(f"line {i:04d} " + "x" * 90 + "\n" for i in range(500)))
    run(fx, "--worker-report", "write", "--exam", "EXP", "--paper", "1", "--batch", "1",
        "--of", "2", "--state", "BATCH_DELIVERED", "--files", "", "--chat-file", big)
    got, k, n_parts, ok_sz = "", 1, None, True
    while True:
        rc, out = run(fx, "--worker-report", "show", "--exam", "EXP", "--paper", "1",
                      "--part", str(k))
        m = re.search(r"----- CHAT BLOCK part (\d+) of (\d+)", out)
        if rc != 0 or not m:
            break
        n_parts = int(m.group(2))
        body = out.split(" -----\n", 1)[1].split("----- END CHAT BLOCK part", 1)[0]
        got += body
        ok_sz = ok_sz and len(out) < 40000
        if k >= n_parts:
            break
        k += 1
    check("worker-report show serves a large chat block in inline-sized parts that join exactly",
          n_parts is not None and n_parts > 1 and ok_sz and got == open(big, encoding="utf-8").read())
    rc, out = run(fx, "--worker-report", "show", "--exam", "EXP", "--paper", "1", "--part", "99")
    check("worker-report show refuses a part that does not exist", rc == 2)
    rc, out = run(fx, "--worker-prompt", "--trigger-text", "TestCreate EX M2")
    check("worker prompt carries the trigger and the fixed worker rules",
          rc == 0 and "TestCreate EX M2" in out and "do NOT re-run Step 0" in out
          and "do NOT\ndelete /tmp/fw" in out and "--worker-report write" in out
          and out.rstrip().endswith("WORKER DONE <STATE> batch K of M")
          and len(out.splitlines()) < 64)   # 2026.11.13: +2 lines (the PYTHON SESSION rule)
    check("worker prompt names Orchestrate PART B, the read, retention and O2-2 messages",
          "Framework_MockTestOrchestrate.md\nPART B (O3-1 to O3-8)" in out
          and "python3 bootstrap.py --trigger <T> --progress <BATCH STATE> --read K" in out
          and 'python3 bootstrap.py --retention "<nn>=<code> ..." --when <W>' in out
          and "after a blank line at\nthe end of this prompt" in out
          and all(m in out for m in ("continue — delivery confirmed", "FINAL ASSEMBLY",
                                     "REVIEW RETURNED", "USER MESSAGE: <the user's message, verbatim>")))
    rc, out = run(fx, "--worker-prompt", "--trigger-text", "TestCreate EX M2", "--continue")
    check("--continue prompt makes a fresh worker read, restore and apply S4-6",
          rc == 0 and "read (O3-2) and prove (a) first" in out and "RESTORE" in out
          and "S4-6" in out and len(out.splitlines()) < 64)   # 2026.11.13: +2 lines (PYTHON SESSION)
    # GAP-2026-11-13-STEP7-SPEED (Orchestrate O2-10): the WARM STANDBY reads under its own role — the current
    # worker's session read is untouched — and becomes the session read only when promoted
    rc, out = run(fx, "--worker-prompt", "--trigger-text", "TestCreate EX M2", "--standby")
    check("standby prompt: read as standby, ready, wait, promote, then act as a --continue worker",
          rc == 0 and "--role standby" in out and "--standby-ready" in out and "--promote-standby" in out
          and "RESTORE" in out and "read (O3-2) and prove (a) first" not in out and len(out.splitlines()) < 70)
    _sess_before = state()["read_id"]
    _so, _src, _sl = read_all("--role", "standby")
    _sst = state("standby")
    rc_nr = run(fx, "--standby-ready")[0]
    rc_ret = run(fx, "--retention", codes(_sst), "--role", "standby", "--when", "after-read")[0]
    rc_ready, out_ready = run(fx, "--standby-ready")
    rc_stat, out_stat = run(fx, "--standby-status")
    _sess_mid = state()["read_id"]
    rc_pro, out_pro = run(fx, "--promote-standby")
    rc_after, out_after = run(fx, "--retention", codes(_sst), "--when", "after-read")
    rc_stat2, out_stat2 = run(fx, "--standby-status")
    check("standby read never replaces the session read; promote makes it the session read",
          _src == 0 and rc_nr == 3 and rc_ret == 0 and rc_ready == 0 and "STANDBY READY" in out_ready
          and rc_stat == 0 and "STANDBY: READY" in out_stat and _sess_mid == _sess_before != _sst["read_id"]
          and rc_pro == 0 and state()["read_id"] == _sst["read_id"] and rc_after == 0 and "RETENTION: PASS" in out_after
          and rc_stat2 == 1 and run(fx, "--promote-standby")[0] == 2)
    # G-14: the timing log turns events into one line per window and a FRAMEWORK NOTE over the target
    _tl = timing_summary([{"t": "2026-11-13T10:00:00Z", "event": "continue", "batch": "2"},
                          {"t": "2026-11-13T10:01:00Z", "event": "jobs_start"},
                          {"t": "2026-11-13T10:04:00Z", "event": "jobs_return"},
                          {"t": "2026-11-13T10:12:00Z", "event": "delivered"},
                          {"t": "2026-11-13T10:12:00Z", "event": "final_assembly"},
                          {"t": "2026-11-13T10:17:00Z", "event": "delivered"}],
                         {"batch_minutes_target": 10, "fa_minutes_target": 10})
    check("timing summary: per window, phases, note only over target",
          _tl[0] == "TIMING batch 2: total 12.0 min (review 3.0)" and _tl[1].startswith("FRAMEWORK NOTE: batch 2 took 12 min")
          and _tl[2] == "TIMING Final Assembly: total 5.0 min" and len(_tl) == 3)
    # 2026.11.19 (D4): the last batch runs straight into Final Assembly (no 'delivered' between) -> that batch is closed,
    # not lost; a second 'final_assembly' opener in the same window is ignored
    _tl4 = timing_summary([{"t": "2026-11-13T10:00:00Z", "event": "continue", "batch": "4"},
                           {"t": "2026-11-13T10:06:00Z", "event": "final_assembly"},
                           {"t": "2026-11-13T10:08:00Z", "event": "final_assembly"},
                           {"t": "2026-11-13T10:09:00Z", "event": "jobs_start"},
                           {"t": "2026-11-13T10:11:00Z", "event": "jobs_return"},
                           {"t": "2026-11-13T10:15:00Z", "event": "delivered"}],
                          {"batch_minutes_target": 10, "fa_minutes_target": 10})
    check("timing summary: an open window is closed by the next opener; a duplicate opener is ignored",
          _tl4 == ["TIMING batch 4: total 6.0 min", "TIMING Final Assembly: total 9.0 min (review 2.0)"]
          and timing_summary([{"t": "2026-11-13T10:00:00Z", "event": "continue", "batch": "2"},
                              {"t": "2026-11-13T10:03:00Z", "event": "continue", "batch": "2"},
                              {"t": "2026-11-13T10:05:00Z", "event": "delivered"}], {}) == ["TIMING batch 2: total 5.0 min"])
    # 2026.11.19: the trigger's --auto-continue is accepted (and ignored) by the worker's command line
    _ac1, _ao1 = run(fx, "--timing-show")
    _ac2, _ao2 = run(fx, "--timing-show", "--auto-continue")
    check("--auto-continue accepted on the worker command line (never an argparse refusal)",
          _ac1 == _ac2 and "unrecognized arguments" not in _ao2)
    # 2026.11.19 (S3): lean sub-agent definitions and the per-run record
    _ag = os.path.join(tmp, "agents_out")
    _agl = []
    rc_ag = install_agents(_ag, out=_agl.append)
    _rv = open(os.path.join(_ag, "mtc-reviewer.md"), encoding="utf-8").read()
    check("install-agents: both definitions, Read + Write only, front matter first",
          rc_ag == 0 and sorted(os.listdir(_ag)) == ["mtc-adjudicator.md", "mtc-reviewer.md"]
          and _rv.startswith("---\nname: mtc-reviewer\n") and "\ntools: Read, Write\n---\n" in _rv
          and "ONE result line" in _rv and _agl and _agl[0].startswith("AGENTS:"))
    _home_old = os.environ.get("FW_HOME")
    os.environ["FW_HOME"] = tmp
    try:
        _lo = []
        rc_bad = lean_agents_record("maybe", out=_lo.append)
        rc_no = lean_agents_record("No", out=_lo.append)
        _rec = json.load(open(os.path.join(tmp, LEAN_AGENTS_FILE), encoding="utf-8"))
        check("lean-agents: yes|no recorded, anything else refused",
              rc_bad == 2 and rc_no == 0 and _rec.get("available") is False)
        # 2026.12.03 (Phase 1C): two lean-type failures drop the lean types for the run; --lean-agents yes resets
        _lf = []
        lean_agents_record("yes", out=_lf.append)
        _tlp = os.path.join(tmp, TIMING_FILE)
        if os.path.exists(_tlp):
            os.remove(_tlp)
        _timing_append({"event": "run_start"})
        rc_f1 = lean_failure("Agent type 'mtc-agents:mtc-reviewer' failed to start", out=_lf.append)
        _r1 = json.load(open(os.path.join(tmp, LEAN_AGENTS_FILE), encoding="utf-8"))
        rc_f2 = lean_failure("  tool error:\n  agent crashed  ", out=_lf.append)
        _r2 = json.load(open(os.path.join(tmp, LEAN_AGENTS_FILE), encoding="utf-8"))
        rc_f3 = lean_failure("x", out=_lf.append)
        _r3 = json.load(open(os.path.join(tmp, LEAN_AGENTS_FILE), encoding="utf-8"))
        _evs = (json.load(open(_tlp, encoding="utf-8")).get("events") or [])
        _usl = usage_summary(_evs)
        lean_agents_record("yes", out=_lf.append)
        _r4 = json.load(open(os.path.join(tmp, LEAN_AGENTS_FILE), encoding="utf-8"))
        check("lean failure: 1 of 2 keeps the lean types; 2 drops them (available false, one lean_fallback event, USAGE "
              "line); a 3rd changes nothing; --lean-agents yes starts a new run clean",
              rc_f1 == rc_f2 == rc_f3 == 0 and _r1.get("available") is True and not _r1.get("dropped")
              and _r1["failures"] == ["Agent type 'mtc-agents:mtc-reviewer' failed to start"]
              and "failure 1 of 2" in _lf[1]
              and _r2.get("available") is False and _r2.get("dropped") is True and _r2["failures"][1] == "tool error: agent crashed"
              and "DROPPED" in _lf[2] and "general-purpose" in _lf[2]
              and _r3 == _r2 and "already DROPPED" in _lf[3]
              and [e["event"] for e in _evs] == ["run_start", "lean_fallback"]
              and _evs[1]["reason"] == "tool error: agent crashed"
              and _usl[-2].endswith("lean_fallback 1")
              and _usl[-1].startswith("USAGE lean reviewers: DROPPED this run after 2 failures (last: tool error: agent crashed)")
              and _r4.get("available") is True and "failures" not in _r4)
    finally:
        if _home_old is None:
            os.environ.pop("FW_HOME", None)
        else:
            os.environ["FW_HOME"] = _home_old

    # 2026.12.01 (Phase 1A, GAP-2026-11-23-TOKEN-TELEMETRY): per-role usage and the run report
    _pa, _pb = parse_agent_tokens("worker=486,000 reviewer=65000 reviewer=71_000 adjudicator=70000 bogus=1 reviewer=x")
    check("usage: --agent-tokens parsed, bad items reported, never raised",
          _pa == [["worker", 486000], ["reviewer", 65000], ["reviewer", 71000], ["adjudicator", 70000]]
          and _pb == ["bogus=1", "reviewer=x"] and parse_agent_tokens(None) == ([], []))
    _us = usage_summary([{"event": "run_start"},
                         {"event": "worker_start", "agent": "worker", "reason": "first"},
                         {"event": "jobs_start", "agents": [["worker", 480000]]},
                         {"event": "jobs_return", "agents": [["reviewer", 65000], ["reviewer", 71000],
                                                             ["adjudicator", 70000], ["switch", 60000]]},
                         {"event": "delivered", "agents": [["worker", 560000]]},
                         {"event": "worker_start", "agent": "standby"},
                         {"event": "standby_used"},
                         {"event": "delivered", "agents": [["worker", 500000]]},
                         {"event": "worker_start", "agent": "standby"},
                         {"event": "retention_fail"}, {"event": "no_model"}])
    check("usage: workers / standbys / jobs / events summarised per role",
          _us[0] == "USAGE workers: 1 fresh started (first 1); standbys 2 started, 1 used, 1 unused; "
                    "peak reported tokens 560,000, 500,000"
          and "USAGE reviewer jobs: 2 with tokens logged, total 136,000, average 68,000" in _us
          and "USAGE adjudicator jobs: 1 with tokens logged, total 70,000, average 70,000" in _us
          and "USAGE switch jobs: 1 with tokens logged, total 60,000, average 60,000" in _us
          and _us[-1] == "USAGE events: retention_fail 1, model_limit 0, no_model 1, direct_mode 0, lean_fallback 0"
          and usage_summary([{"event": "run_start"}]) == [])
    _rbs = {"difficulty_plan_target": {"1": "Easy", "2": "Hard", "3": "Medium"},
            "bv": {"items": {"1": {"state": "settled", "rung": 0, "key": {"certified_by": "unanimous"}},
                             "2": {"state": "settled", "rung": 1, "key": {"certified_by": "adjudicated"},
                                   "amber": ["level: settled at measured band"]},
                             "3": {"state": "disclosed", "rung": 3, "key": {"certified_by": "disclosed"},
                                   "amber": ["fallback", "level: x"]}}}}
    _rkd = {"concept_map": {"1": {"difficulty": "Easy"}, "2": {"difficulty": "Medium"}, "3": {"difficulty": "Medium"},
                            "notes": {}}}
    _rd = run_report_data(_rbs, _rkd)
    _rl = run_report_lines(_rd)
    check("run report: states, keys, ladder, AMBER and band-on-plan counted (counts only)",
          _rd["questions"] == 3 and _rd["state"] == {"settled": 2, "disclosed": 1}
          and _rd["key"] == {"unanimous": 1, "adjudicated": 1, "disclosed": 1}
          and _rd["rung"] == {"first": 1, "fix": 1, "replace": 0, "fallback": 1}
          and _rd["amber_questions"] == 2 and _rd["amber_kinds"] == {"level": 2, "fallback": 1}
          and _rd["band"] == {"planned": 3, "on_plan": 2, "off_plan": 1}
          and _rl[0] == "RUN REPORT questions: 3 — disclosed 1 (33%), settled 2 (67%)"
          and _rl[-1].endswith("on the planned band 2/3 (67%)")
          and run_report_lines(run_report_data({}, {})) == ["RUN REPORT: no question found in this paper's answer key."])
    _rro = []
    _rh = os.path.join(tmp, "rr_home")
    os.makedirs(_rh)
    json.dump(_rbs, open(os.path.join(_rh, "EX_M1_batch_state.json"), "w"))
    json.dump(_rkd, open(os.path.join(_rh, "EX_M1_answer_key.json"), "w"))
    rc_rr = run_report("EX", "1", home=_rh, out=_rro.append)
    rc_rr2 = run_report("EX", "7", home=_rh, out=_rro.append)
    check("run report: written beside the paper, missing state is a line not a stop",
          rc_rr == 0 and rc_rr2 == 0 and os.path.exists(os.path.join(_rh, "EX_M1_run_report.json"))
          and any(x.startswith("RUN REPORT: the paper state of EX M7 is not on disk") for x in _rro))

    # R0.5a T5 (GAP-2026-11-30-R0-BASELINE rev 3.1 §5.5): worker totals by event; a worker_start's worker=<W> belongs to
    # the worker being replaced; the measurement lines of a paper; an old state is a line, never a stop
    _us5 = usage_summary([{"event": "run_start"},
                          {"event": "worker_start", "agent": "worker", "reason": "first"},
                          {"event": "jobs_start", "agents": [["worker", 400000]]},
                          {"event": "worker_start", "agent": "worker", "reason": "rotate", "agents": [["worker", 610000]]},
                          {"event": "jobs_start", "agents": [["worker", 300000]]}])
    _wt5 = worker_totals_by_event([{"event": "jobs_start", "agents": [["worker", 400000]]},
                                   {"event": "worker_start", "agents": [["worker", 610000]]},
                                   {"event": "jobs_start", "agents": [["worker", 300000], ["reviewer", 9]]},
                                   {"event": "delivered"}])
    check("usage (R0.5a T5): worker_start total credited to the replaced worker; totals by event",
          _us5[0].endswith("peak reported tokens 610,000, 300,000")
          and _wt5 == ["USAGE worker totals by event: jobs_start 2 (largest 400,000), worker_start 1 (largest 610,000)"]
          and worker_totals_by_event([{"event": "x"}]) == []
          and worker_totals_by_event(["junk", {"event": "d", "agents": [["worker", "x"]]}, {"agents": 5}]) == [])
    # R0.5c D-3: a worker total repeated across a review round is reported as not refreshed (R0.5b bench: 381,032 x6)
    _st6 = [{"event": "run_start"}, {"event": "worker_start", "agent": "worker"}]
    for _i in range(6):
        _st6 += [{"event": "jobs_start", "agents": [["worker", 381032]]}, {"event": "jobs_return", "agents": [["reviewer", 9]]}]
    check("usage (R0.5c D-3): stale worker totals reported; fresh, first and replaced ones are not",
          worker_totals_stale(_st6) == ["USAGE STALE: 5 of 6 jobs_start worker total(s) repeated the previous total "
                                        "after sub-agents returned (e.g. 381,032) — not refreshed; log only a total "
                                        "the tool reported after the worker's last return (Orchestrate O2-3)"]
          and worker_totals_stale([{"event": "jobs_start", "agents": [["worker", 1]]}, {"event": "jobs_return"},
                                   {"event": "jobs_start", "agents": [["worker", 2]]}]) == []
          and worker_totals_stale([{"event": "jobs_start", "agents": [["worker", 5]]},
                                   {"event": "worker_start", "agents": [["worker", 5]]},
                                   {"event": "jobs_start", "agents": [["worker", 5]]}]) == []
          and worker_totals_stale([{"event": "jobs_start", "agents": [["worker", 5]]},
                                   {"event": "jobs_start", "agents": [["worker", 5]]}]) == []
          and worker_totals_stale(["junk", {"event": "jobs_start", "agents": [["worker", "x"]]}, None]) == []
          and worker_totals_stale(None) == [])
    # R1-9 (release 2026.12.12): the worker-room line — O2-5 / O2-10 by the numbers, never an under-count
    _w0 = [{"event": "run_start"}, {"event": "worker_start", "agent": "worker", "reason": "first"}]
    _c4a = _w0 + [{"event": "jobs_start", "agents": [["worker", 300000]]}, {"event": "jobs_return"},
                  {"event": "delivered", "agents": [["worker", 378745]]}]
    _c4b = _w0 + [{"event": "delivered", "agents": [["worker", 478805]]}]
    check("worker room (R1-9): the R0.5c bench's two needless fresh starts say REUSE",
          worker_room_decide(_c4a, "continue")["decision"] == "REUSE"
          and worker_room_decide(_c4a, "continue")["W_est"] == 378745
          and worker_room_decide(_c4b, "final-assembly")["decision"] == "REUSE"
          and worker_room_decide(_c4a, "last-continue")["decision"] == "REUSE"
          and worker_room_decide(_c4b, "last-continue")["decision"] == "FRESH")
    _over = _w0 + [{"event": "delivered", "agents": [["worker", 520000]]}]
    global C_ROOM_ONE_RULE
    C_ROOM_ONE_RULE = False                             # the 2026.12.16 rule (R1.3.2 R2-1 below)
    _r19_old = worker_room_decide(_w0 + [{"event": "jobs_start", "agents": [["worker", 700000]]}], "grade-returned",
                                  standby_ready=True)["decision"]
    _r19_r0 = worker_room_decide(_w0 + [{"event": "jobs_start", "agents": [["worker", 655000]]}], "grade-returned")
    C_ROOM_ONE_RULE = True
    _r21_sb = worker_room_decide(_w0 + [{"event": "jobs_start", "agents": [["worker", 700000]]}], "grade-returned",
                                 standby_ready=True)["decision"]
    _r21_r = worker_room_decide(_w0 + [{"event": "jobs_start", "agents": [["worker", 655000]]}], "grade-returned")
    _r21_ok = worker_room_decide(_w0 + [{"event": "jobs_start", "agents": [["worker", 512751]]}], "grade-returned")
    _r21_nc = worker_room_decide(_w0 + [{"event": "delivered"}], "grade-returned")
    check("R1.3.2 R2-1: GRADE RETURNED needs one turn (60,000; 2026.12.16: 0); a REUSE by the numbers carries the ROOM "
          "CHECKED: REUSE prefix (none under the no-count rule); a READY standby takes any message",
          _r19_old == "FRESH" and _r19_r0["decision"] == "REUSE" and "ROOM CHECKED" not in _r19_r0["line"]
          and _r21_sb == "STANDBY" and _r21_r["decision"] == "FRESH" and _r21_r["R"] == 60000
          and _r21_ok["decision"] == "REUSE" and "send as: ROOM CHECKED: REUSE (W 512,751 + R 60,000 <= 660,000)"
          in _r21_ok["line"] and _r21_nc["decision"] == "REUSE" and "ROOM CHECKED" not in _r21_nc["line"])
    check("worker room (R1-9): over the room -> STANDBY when one is ready for a continue, else FRESH; GRADE RETURNED R=0",
          worker_room_decide(_over, "continue")["decision"] == "FRESH"
          and worker_room_decide(_over, "continue", standby_ready=True)["decision"] == "STANDBY"
          and worker_room_decide(_over, "user-message", standby_ready=True)["decision"] == "STANDBY"
          and worker_room_decide(_over, "final-assembly", standby_ready=True)["decision"] == "REUSE"
          and _r19_old == "FRESH"
          and worker_room_decide(_over, "grade-returned")["decision"] == "REUSE")
    _stale = _w0 + [{"event": "jobs_start", "agents": [["worker", 381032]]}, {"event": "jobs_return"},
                    {"event": "jobs_start", "agents": [["worker", 381032]]}, {"event": "jobs_return"},
                    {"event": "delivered", "agents": [["worker", 381032]]}]
    _ws = worker_room_estimate(_stale)
    _rep = _w0 + [{"event": "delivered", "agents": [["worker", 378745]]}, {"event": "room_check"},
                  {"event": "delivered", "agents": [["worker", 378745]]}]
    check("worker room (R1-9): the same total on a later delivered is stale — one turn added, never trusted",
          worker_room_estimate(_rep) == (378745, 1, 378745 + ROOM_TURN_TOKENS, "logged")
          and worker_room_decide(_rep, "last-continue")["decision"] == "FRESH"
          and worker_room_estimate(_rep, w_given=378745) == (378745, 1, 378745 + ROOM_TURN_TOKENS, "logged")
          and worker_room_estimate(_rep, w_given=401000)[2] == 401000)
    check("worker room (R1-9, R1.1 fix 1): a stale total is skipped and every later return adds a turn",
          _ws[0] == 381032 and _ws[1] == 2 and _ws[2] == 381032 + 2 * ROOM_TURN_TOKENS
          and worker_room_decide(_stale, "continue")["decision"] == "FRESH"
          and worker_room_decide(_stale, "grade-returned")["decision"] == "REUSE"
          and worker_room_estimate(_stale, w_given=381032)[2] == 381032 + 2 * ROOM_TURN_TOKENS
          and worker_room_estimate(_stale, w_given=455000) == (455000, 0, 455000, "reported now")
          and worker_room_estimate(_w0 + [{"event": "jobs_start"}])[2] == ROOM_UNKNOWN_READ + ROOM_AUTHORING_TOKENS)
    _life = [{"event": "run_start"}, {"event": "delivered", "agents": [["worker", 900000]]},
             {"event": "worker_start", "agent": "standby"}, {"event": "jobs_start", "agents": [["worker", 950000]]},
             {"event": "standby_used"}, {"event": "delivered", "agents": [["worker", 420000]]}]
    check("worker room (R1-9): only the current worker life counts; a standby's own start begins no life",
          worker_room_estimate(_life)[0] == 420000
          and worker_room_estimate(_life[:4])[0] == 950000
          and worker_room_decide(_life, "continue")["decision"] == "REUSE"
          and worker_room_estimate([{"event": "delivered", "agents": [["worker", 300000]]},
                                    {"event": "worker_start", "agent": "worker", "reason": "room"},
                                    {"event": "jobs_start"}]) == (ROOM_UNKNOWN_READ, 1,
                                                                  ROOM_UNKNOWN_READ + ROOM_AUTHORING_TOKENS,
                                                                  "no total in this worker life")
          and worker_room_estimate([{"event": "delivered", "agents": [["worker", 300000]]},
                                    {"event": "worker_start", "agent": "standby"},
                                    {"event": "jobs_start"}]) == (300000, 1, 300000 + ROOM_TURN_TOKENS, "logged")
          and worker_room_decide(_w0 + [{"event": "delivered", "agents": [["worker", 440000]]}], "continue")["decision"]
          == "REUSE"
          and worker_room_decide(_w0 + [{"event": "delivered", "agents": [["worker", 440001]]}], "continue")["decision"]
          == "FRESH")
    check("worker room (R1-9): RETENTION_FAIL / HARD_STOP -> FRESH; no totals in the run -> O2-5 no-count rule",
          worker_room_decide(_c4a, "continue", last_state="RETENTION_FAIL")["decision"] == "FRESH"
          and worker_room_decide(_c4a, "grade-returned", last_state="hard_stop")["decision"] == "FRESH"
          and worker_room_decide(_w0 + [{"event": "delivered"}], "continue")["decision"] == "REUSE"
          and worker_room_decide(_w0 + [{"event": "delivered"}] * 2, "continue")["decision"] == "FRESH"
          and worker_room_decide(_w0 + [{"event": "delivered"}] * 2, "continue", standby_ready=True)["decision"]
          == "STANDBY"
          and worker_room_decide([], "continue")["decision"] == "REUSE"
          and worker_room_decide(None, "bogus")["decision"] == "FRESH"
          and worker_room_decide(["junk", None, {"agents": 5}], "continue")["decision"] in ("REUSE", "FRESH"))
    check("worker room (R1-9): O2-10 standby start test",
          worker_room_decide(_over, "standby")["decision"] == "START"
          and worker_room_decide(_c4a, "standby")["decision"] == "NOT NEEDED"
          and worker_room_decide(_c4a, "standby", next_message="last-continue")["decision"] == "NOT NEEDED"
          and worker_room_decide(_c4b, "standby", next_message="last-continue")["decision"] == "START"
          and worker_room_decide(_over, "standby", standby_ready=True)["decision"] == "NOT NEEDED"
          and worker_room_decide(_over + [{"event": "worker_start", "agent": "standby"}], "standby")["decision"]
          == "NOT NEEDED"
          and worker_room_decide(_w0, "standby")["decision"] == "NOT NEEDED")
    # R1.1 fix 1: the R1 bench (2026-12-04, Organic Chemistry 01) — its three FRESH lines become REUSE; the batch's
    # first turn counts as authoring, later turns as one turn each, never more than a work unit per batch
    _b1 = [{"event": "run_start"}, {"event": "worker_start", "agent": "worker", "reason": "first"},
           {"event": "delivered", "agents": [["worker", 376913]]}, {"event": "continue", "batch": "1"},
           {"event": "jobs_start"}, {"event": "worker_start", "agent": "standby"},
           {"event": "jobs_return", "agents": [["reviewer", 54191]]}, {"event": "jobs_start"},
           {"event": "jobs_return", "agents": [["adjudicator", 25454]]}]
    _b2 = [{"event": "run_start"}, {"event": "standby_used"}, {"event": "batch_start"},
           {"event": "jobs_return", "agents": [["worker", 474996]]}, {"event": "jobs_start"},
           {"event": "jobs_return", "agents": [["worker", 497618]]}, {"event": "jobs_start"},
           {"event": "jobs_return", "agents": [["reviewer", 60068]]}]
    _b3 = [{"event": "run_start"}, {"event": "worker_start", "agent": "worker", "reason": "rotate"},
           {"event": "jobs_start", "agents": [["worker", 476885]]}, {"event": "jobs_return"}, {"event": "jobs_start"},
           {"event": "jobs_return"}]
    check("worker room (R1.1 fix 1): the R1 bench's three needless FRESH lines say REUSE, with the measured turn sizes",
          worker_room_estimate(_b1) == (376913, 2, 376913 + ROOM_AUTHORING_TOKENS + ROOM_TURN_TOKENS, "logged")
          and worker_room_decide(_b1, "grade-returned")["decision"] == "REUSE"
          and worker_room_estimate(_b2)[2] == 497618 + ROOM_TURN_TOKENS
          and worker_room_decide(_b2, "grade-returned")["decision"] == "REUSE"
          and worker_room_estimate(_b3)[2] == 476885 + ROOM_TURN_TOKENS
          and worker_room_decide(_b3, "grade-returned")["decision"] == "REUSE"
          and worker_room_decide(_b1, "continue")["decision"] == "FRESH")
    _cap = [{"event": "run_start"}, {"event": "worker_start", "agent": "worker"},
            {"event": "delivered", "agents": [["worker", 300000]]}, {"event": "continue"}]
    _cap += [{"event": "jobs_start"}] * 6
    _cap2 = _cap + [{"event": "delivered"}, {"event": "continue"}, {"event": "jobs_start"}]
    _jr = [{"event": "run_start"}, {"event": "standby_used"}, {"event": "batch_start"},
           {"event": "jobs_return", "agents": [["worker", 474996]]}, {"event": "jobs_start"}]
    check("worker room (R1.1 fix 1): a total logged on jobs_return marks a return — the next turn is a turn, not authoring",
          worker_room_estimate(_jr) == (474996, 1, 474996 + ROOM_TURN_TOKENS, "logged"))
    check("worker room (R1.1 fix 1): what one batch adds is capped at a work unit; a new batch starts with authoring",
          worker_room_estimate(_cap) == (300000, 6, 300000 + 220000, "logged")
          and worker_room_estimate(_cap2) == (300000, 8, 300000 + 220000 + 0 + ROOM_AUTHORING_TOKENS, "logged"))
    _ar = [{"event": "run_start"}, {"event": "worker_start", "agent": "worker"},
           {"event": "jobs_start", "agents": [["worker", 436536]]}]
    check("worker room (R1.1 fix 2): a ROTATE with room gets its message ONCE more; then, or without room, FRESH",
          worker_room_decide(_ar, "grade-returned", after_rotate=True)["decision"] == "RESEND"
          and worker_room_decide(_ar + [{"event": "rotate_resend"}], "grade-returned", after_rotate=True)["decision"]
          == "FRESH"
          and worker_room_decide(_ar + [{"event": "rotate_resend"}, {"event": "worker_start", "agent": "worker"},
                                        {"event": "jobs_start", "agents": [["worker", 400000]]}],
                                 "grade-returned", after_rotate=True)["decision"] == "RESEND"
          and worker_room_decide(_ar, "continue", w_given=600000, after_rotate=True)["decision"] == "FRESH"
          and worker_room_decide(_ar, "continue", w_given=440000, after_rotate=True)["decision"] == "RESEND"
          and worker_room_decide([], "grade-returned", after_rotate=True)["decision"] == "FRESH"
          and worker_room_decide(_ar, "bogus", after_rotate=True)["decision"] == "FRESH"
          and worker_room_decide(_ar, "continue", after_rotate=True)["W_est"] == 436536 + ROOM_TURN_TOKENS
          and worker_room_decide(_ar, "continue", after_rotate=True)["decision"] == "FRESH"
          and worker_room_decide(_ar, "continue", w_given=430000, after_rotate=True)["decision"] == "RESEND"
          and rotate_check([{"event": "room_check", "message": "grade-returned", "decision": "REUSE"},
                            {"event": "rotate_resend"}])[0].endswith("; 1 ROTATE(s) given the message once more (R1.1)"))
    _rc = [{"event": "room_check", "message": "continue", "decision": "REUSE"},
           {"event": "worker_start", "agent": "worker", "reason": "room"},
           {"event": "room_check", "message": "continue", "decision": "FRESH"},
           {"event": "worker_start", "agent": "worker", "reason": "room"},
           {"event": "room_check", "message": "standby", "decision": "NOT NEEDED"},
           {"event": "worker_start", "agent": "standby"},
           {"event": "worker_start", "agent": "worker", "reason": "room"},
           {"event": "worker_start", "agent": "worker", "reason": "rotate"}]
    check("rotate check (R1-9): starts against the room line before them",
          rotate_check(_rc) == ["ROTATE CHECK: 1 fresh start(s) and 1 standby start(s) where the room line said "
                                "REUSE / NOT NEEDED; 1 start(s) with no room line (Orchestrate O2-5 / O2-10)"]
          and rotate_check([{"event": "worker_start", "agent": "worker", "reason": "first"}]) == []
          and rotate_check(None) == [] and rotate_check(["junk"]) == [])
    _tbs = {"bv_history": {"1": {"jobs_log": [{"dir": "/h/b1/r1/reviewer_1"}, {"dir": "/h/b1/r1/reviewer_2"},
                                              {"dir": "/h/b1/r2/g1_adj"}, {"dir": "/h/b1/r3/q2_adj_switch"}]}},
            "bv": {"jobs": [{"dir": "/h/b2/r1/q4_adj"}, {"dir": "/h/b2/r1/reviewer_1"}],
                   "jobs_log": [{"dir": "/h/b2/r1/reviewer_1"}]}}
    _tev = [{"event": "jobs_return", "agents": [["reviewer", 9], ["reviewer", 8], ["adjudicator", 7]]},
            {"event": "jobs_return", "agents": [["switch", 5], ["worker", 1]]}]
    check("tokens logged (R1 F-4): jobs issued per kind vs totals logged; a report line only",
          tokens_logged(_tbs, _tev) == ["TOKENS LOGGED: reviewer 2 of 3 job(s), adjudicator 1 of 2 job(s), switch 1 of "
                                        "1 job(s); worker turns 0 of 0 with a total (Orchestrate O2-3: every returned "
                                        "job's total on jobs_return) — INCOMPLETE: the run's token total is a LOWER BOUND "
                                        "(RED; never a stop)"]
          and tokens_logged({}, _tev) == [] and tokens_logged(None, None) == [])
    # R1.2 F-T6: every job and every worker turn logged -> COMPLETE; one worker turn without a total -> INCOMPLETE
    _tbs2 = {"bv": {"jobs": [{"dir": "/h/b1/r1/reviewer_1"}, {"dir": "/h/b1/r1/q2_adj"}]}}
    _tev2 = [{"event": "jobs_start", "agents": [["worker", 300000]]},
             {"event": "jobs_return", "agents": [["reviewer", 30000], ["adjudicator", 20000]]}]
    check("tokens logged (R1.2 F-T6): COMPLETE only when every job and worker turn has its total",
          tokens_logged(_tbs2, _tev2)[0].endswith("— COMPLETE")
          and "worker turns 1 of 1" in tokens_logged(_tbs2, _tev2)[0]
          and "INCOMPLETE" in tokens_logged(_tbs2, _tev2 + [{"event": "delivered"}])[0]
          and "worker turns 1 of 2" in tokens_logged(_tbs2, _tev2 + [{"event": "delivered"}])[0])
    _sbs = {"difficulty_labels": ["Easy", "Medium", "Hard"], "difficulty_plan_target": {"1": "Hard", "2": "Medium", "3": "Medium"},
            "bv": {"items": {"1": {"shallow_fix_used": {"content_sha": "x"}},
                             "2": {"solvers": {"solver_1": {"settled_by_one_fact": True}, "solver_2": {"settled_by_one_fact": True}}},
                             "3": {"solvers": {"solver_1": {"depth": 3}, "solver_2": {"depth": 2}}}}}}
    check("shallow report (R1 R1-1 / R1-4): rung-free FIXes and the lower-band shadow count",
          shallow_report(_sbs) == ["RUN REPORT shallow drafts: rung-free FIX given to 1 top-band question(s) (Q1); "
                                   "shadow (no action): 1 lower-band text(s) with the same signals"]
          and shallow_report({}) == [] and shallow_report(None) == [])
    _bs5 = {"bv_history": {"1": {"prereview_log": {"1": {"0": [{"try": 1, "gaps": ["G-FIG-MISSING: q1", "G-X y"]}]}},
                                 "ask_reasons": {"first": 6, "no_result": 1}, "packet_missing": [{"q": "1"}]}},
            "bv": {"timing": {"2": {"0": {"seen": "t"}}}, "ask_reasons": {"first": 3, "reread": 1},
                   "prereview_log": {"2": {"1": [{"try": 1, "gaps": ["G-FIG-MISSING: q2"]}]}},
                   "items": {"1": {"vision": {"vision_1_1": {}}, "fig_reread": {"1": 1},
                                   "pooled": {"label_cross": 2, "label_call": 1}},
                             "2": {"vision": {"vision_1_1": {}}}, "3": {}}}}
    _kd5 = {"concept_map": {"1": {"figures": [{"vision_ok": True}, {"vision_inconclusive": True}]},
                            "2": {"figures": [{"vision_ok": True}, {"vision_ok": False}]}, "3": {}}}
    _t5 = run_report_t5(_bs5, _kd5)
    _l5 = run_report_t5_lines(_t5)
    check("run report (R0.5a T5): pre-review, gates, figures, re-reads, missing files, reasons, crossed labels",
          _t5["recorded"] and _t5["first_try_back"] == 1 and _t5["gates"] == {"G-FIG-MISSING": 2, "G-X": 1}
          and _t5["fig"] == {"first": 1, "reread": 1, "inconclusive": 1, "not_proven": 1} and _t5["rereads"] == 1
          and _t5["packet_missing"] == 1 and _t5["reasons"] == {"first": 9, "no_result": 1, "reread": 1}
          and (_t5["label_cross"], _t5["label_call"], _t5["label_cross_qs"]) == (2, 1, 1)
          and _l5[0] == "RUN REPORT pre-review: first try passed 2/3 (67%); sent back by gate: G-FIG-MISSING 2, G-X 1"
          and _l5[3] == "RUN REPORT labels: 2 placement(s) in 1 question(s) crossed a band cut; 1 labelled by the "
                        "reviewer's own band call")
    _bs6 = {"bv_history": {"1": {"floor_advice": {"1": {"0": ["CONTENT FLOOR x"], "1": []}}}},
            "bv": {"floor_advice": {"2": {"0": ["CONTENT FLOOR y"]}, "3": "junk"}, "render_missing": [{"q": "2"}],
                   "items": {}}}
    _t6 = run_report_t5(_bs6, {"concept_map": {"1": {}, "2": {}}})
    check("run report (R0.5b B-4 / B-6): advice and unbound figure files counted, never a raise",
          _t6["recorded"] and _t6["floor_advice"] == 2 and _t6["render_missing"] == 1
          and run_report_t5_lines(_t6)[-1] == "RUN REPORT advice: 2 top-band text(s) under their content floor (advice, "
                                              "never sent back); 1 figure file(s) not found for the question binding"
          and _l5[-1].startswith("RUN REPORT advice: 0 top-band"))
    check("run report (R0.5a T5): an older state or garbage is one line, never a raise",
          run_report_t5(_rbs, _rkd) == {"recorded": False}
          and run_report_t5_lines(run_report_t5(None, None))[0].startswith("RUN REPORT measurement: not recorded")
          and run_report_t5({"bv": {"timing": {}, "items": 5}}, {"concept_map": {"1": 7}})["recorded"] is True
          and run_report_t5({"bv": {"ask_reasons": {"x": "y"}, "timing": {}}}, None)["reasons"] == {}
          and any(x.startswith("RUN REPORT measurement:") for x in _rro))

    # E: an overlay with a project spec carries a regenerated map that verifies
    import spec_source
    shutil.copy(os.path.join(here, "spec_sections.py"), fx)
    pj = os.path.join(tmp, "pj")
    os.makedirs(pj)
    with open(os.path.join(pj, "Framework_Footer.md"), "w", encoding="utf-8") as fh:
        fh.write("# Framework_Footer v1.1\n## F-1 — footer\nnew footer\nmore\n"
                 "# END OF Framework_Footer v1.1\n")
    ov = os.path.join(tmp, "overlay")
    spec_source.resolve(fx, pj, ov)
    rc, out = run(ov, "--trigger", "TestCreate")
    check("overlay with a regenerated map verifies (PARTIALLY, REGENERATED listed)",
          rc == 0 and "[REGENERATED] SPEC_SECTIONS.json" in out)
    with open(os.path.join(ov, "SPEC_SECTIONS.json"), "a", encoding="utf-8") as fh:
        fh.write(" ")
    rc, out = run(ov, "--trigger", "TestCreate")
    check("a tampered regenerated map is a HARD STOP", rc == 1 and "HARD STOP" in out)

    # session class unchanged for the existing cases
    def sc(trigger, obj):
        p = None
        if obj is not None:
            p = os.path.join(tmp, "prog.json")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(obj if isinstance(obj, str) else json.dumps(obj))
        return _session_class(p, {}, trigger=trigger)
    plan3 = [{"batch_id": b} for b in ("B1", "B2", "B3")]
    table = [
        ("MockExplain", None, "FINAL"), ("TestExplain", None, "FINAL"),
        ("PYQDraft", None, "FINAL"), ("PYQApprove", None, "FINAL"),
        ("MockBlueprint", None, "FINAL"),
        ("MockBlueprint", {"mocks": [1], "total_mocks": 3}, "NON-FINAL"),
        ("MockBlueprint", {"mocks": [1, 2, 3], "total_mocks": 3}, "FINAL"),
        ("MockBlueprint", "{bad", "FINAL"),
        ("TestCreate", None, "FINAL"),
        ("MockCreate", {"batch_plan": plan3, "batches_completed": [], "current_batch": "B1"},
         "NON-FINAL"),
        ("MockCreate", {"batch_plan": plan3, "batches_completed": ["B1", "B2"],
                        "current_batch": "B3"}, "FINAL"),
        ("MockCreate", {"batch_plan": [{"batch_id": "B1"}, {"batch_id": "B2", "is_final": True},
                                       {"batch_id": "B3"}],
                        "batches_completed": ["B1"], "current_batch": "B2"}, "FINAL"),
        ("MockCreate", {"no_plan": 1}, "FINAL"),
        ("PYQExtract", None, "NON-FINAL"),
        ("PYQExtract", {"_meta": {"papers_processed": [1], "total_papers": 10}}, "NON-FINAL"),
        ("PYQExtract", {"_meta": {"papers_processed": [1, 2], "total_papers": 5}}, "FINAL"),
        ("PYQExtract", "{bad", "FINAL"),
    ]
    got = [(t, sc(t, o)) for t, o, _ in table]
    check("session class unchanged for every existing case",
          got == [(t, want) for t, _, want in table])

    # ── R1.3.2 R2-2 / R2-4 ──
    _ms = []
    _ag24, _bad24 = parse_agent_tokens("reviewer=36554@182000 adjudicator=1 reviewer=2@x worker=500000", _ms)
    _ag24b, _ = parse_agent_tokens("reviewer=36554@182000")
    global C_JOB_MS
    C_JOB_MS = False
    _ag24o, _bad24o = parse_agent_tokens("reviewer=36554@182000", [])
    C_JOB_MS = True
    _evw = [{"event": "jobs_start", "jobs": 3}, {"event": "jobs_return", "t": "T1", "agents": [["reviewer", 1]],
                                                   "agent_ms": [["reviewer", 60000], ["reviewer", 180000], ["adjudicator", 30000]]}]
    _wl = wave_report(_evw)
    check("R1.3.2 R2-4: kind=<tokens>@<ms> logs the duration apart (token rows stay pairs); a bad @ is refused; off -> "
          "refused as before; the run report prints the slowest / median job per wave",
          _ag24 == [["reviewer", 36554], ["adjudicator", 1], ["worker", 500000]] and _bad24 == ["reviewer=2@x"]
          and _ms == [["reviewer", 182000]] and _ag24b == [["reviewer", 36554]]
          and _ag24o == [] and _bad24o == ["reviewer=36554@182000"]
          and _wl == ["WAVE T1: 3 job(s) started, 3 duration(s) — slowest 3.0 min, median 1.0 min"]
          and worker_room_estimate([{"event": "run_start"}, {"event": "jobs_return", "agents": [["worker", 400000]],
                                     "agent_ms": [["worker", 9]]}])[0] == 400000)
    _old_h22 = os.environ.get("FW_HOME")
    _h22 = os.path.join(tmp, "home22")
    os.makedirs(_h22, exist_ok=True)
    os.environ["FW_HOME"] = _h22
    try:
        _o22 = []
        wide_waves(True, out=_o22.append)
        _r1 = _load_json(os.path.join(_h22, WAVE_FILE))
        wave_refused(8, out=_o22.append)
        _r2 = _load_json(os.path.join(_h22, WAVE_FILE))
        wave_refused(7, out=_o22.append)
        _r3 = _load_json(os.path.join(_h22, WAVE_FILE))
        wave_refused(6, out=_o22.append)
        check("R1.3.2 R2-2: --wide-waves on records this run's choice; a refused wave steps down by one, never below "
              "parallel_jobs_max; at 6 the O2-3 halving applies",
              _r1.get("enabled") is True and _r1.get("size") == 8 and _r2.get("size") == 7 and _r3.get("size") == 6
              and "halve" in _o22[-1] and "waves of 7" in _o22[1])
        # review 2026-12-07: a bare --wide-waves means on; pasted onto another command it is ignored with one line
        _e22 = dict(os.environ, FW_HOME=_h22)
        _p1 = subprocess.run([sys.executable, os.path.abspath(__file__), "--wide-waves"], capture_output=True, text=True,
                             env=_e22)
        _p2 = subprocess.run([sys.executable, os.path.abspath(__file__), "--timing-log", "probe22", "--wide-waves", "off"],
                             capture_output=True, text=True, env=_e22)
        _r4 = _load_json(os.path.join(_h22, WAVE_FILE))
        check("review: a bare --wide-waves is ON; copied onto another command it is ignored (one line, that command runs, "
              "no argument error)",
              _p1.returncode == 0 and "wide waves ON" in _p1.stdout and _p2.returncode == 0
              and "ignored in this command" in _p2.stdout and "TIMING logged: probe22" in _p2.stdout
              and _r4.get("enabled") is True)
    finally:
        if _old_h22 is None:
            os.environ.pop("FW_HOME", None)
        else:
            os.environ["FW_HOME"] = _old_h22
    # ── R1.3.1 Part A (GAP-2026-12-07-R1.3.1-PLAN rev 2), on the fixture corpus before it is removed ──
    _r131_self_test(check, fx, tmp, env, run)
    _r133_self_test(check, fx, tmp, env, run)
    shutil.rmtree(tmp, ignore_errors=True)
    # 2026.11.13 — the python session (--session-start / --run-block)
    _ns_ok, _ns_bad = ns_self_test()
    for _n in _ns_ok:
        check("NS " + _n, True)
    for _n in _ns_bad:
        check("NS " + _n, False)
    rc_ns = subprocess.run([sys.executable, os.path.abspath(__file__), "--session-start", "--exam", "EX"],
                           capture_output=True, text=True).returncode
    check("NS --session-start without --paper is refused (exit 2)", rc_ns == 2)
    # GAP-2026-11-13-STEP7-SPEED G-02 RUN-BLOCK-INTEGRITY: in the real Step 7 spec every RUN-BLOCK has a unique ID and
    # a PARAMS line that names exactly the free names of its code (a spec edit cannot drift from what it declares)
    _mtc_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), NS_SPEC_DEFAULT)
    if os.path.exists(_mtc_p):
        _txt = open(_mtc_p, encoding="utf-8").read()
        _ids = re.findall(r"^\s*# RUN-BLOCK (\S+)", _txt, re.M)
        _rb = ns_run_blocks(_mtc_p)
        _drift = [b for b, (_l, _src, _pa) in _rb.items() if sorted(_pa) != ns_block_free_names(_src)]
        check("RUN-BLOCK-INTEGRITY: unique IDs, PARAMS = the code's free names",
              len(_ids) == len(set(_ids)) == len(_rb) >= 30 and not _drift)
    # R1.3 T6: a request's jobs_return listing fewer totals than its jobs_start --jobs names the gap at once; late
    # totals logged as jobs_tokens count in the run report; no --jobs = today (nothing printed)
    _js = [{"event": "jobs_start", "jobs": 3}, {"event": "jobs_return", "agents": [["reviewer", 1], ["worker", 9]]}]
    check("R1.3 T6: jobs_return short of jobs_start --jobs is named; complete or no --jobs is silent",
          len(jobs_tokens_check(_js)) == 1 and jobs_tokens_check(_js)[0].startswith("TOKENS: 1 of 3 job total(s)")
          and jobs_tokens_check([{"event": "jobs_start", "jobs": 2},
                                 {"event": "jobs_return", "agents": [["reviewer", 1], ["adjudicator", 2]]}]) == []
          and jobs_tokens_check([{"event": "jobs_start"}, {"event": "jobs_return"}]) == []
          and jobs_tokens_check([{"event": "jobs_return", "agents": []}]) == []
          and jobs_tokens_check([{"event": "jobs_start", "jobs": 2}, {"event": "delivered"}]) == []
          and jobs_tokens_check(None) == [] and jobs_tokens_check(["junk"]) == []
          and (jobs_tokens_check([{"event": "jobs_start", "jobs": 3},
                                  {"event": "jobs_return", "agents": [["reviewer"], "x", [], ["switch", 1]]}])
               or [""])[0].startswith("TOKENS: 2 of 3") and jobs_tokens_check({"event": "jobs_return"}) == []
          and _jobs_count("4") == 4 and _jobs_count("-1") is None and _jobs_count("x") is None and _jobs_count(None) is None)
    _tbs7 = {"bv": {"jobs": [{"dir": "/h/b1/r1/reviewer_1"}, {"dir": "/h/b1/r1/reviewer_2"}]}}
    check("R1.3 T6: a late jobs_tokens total counts like a jobs_return total",
          "reviewer 1 of 2" in tokens_logged(_tbs7, [{"event": "jobs_return", "agents": [["reviewer", 5]]}])[0]
          and "reviewer 2 of 2" in tokens_logged(_tbs7, [{"event": "jobs_return", "agents": [["reviewer", 5]]},
                                                         {"event": "jobs_tokens", "agents": [["reviewer", 6]]}])[0])
    # R1.3 T1: the deferred-adjudication report line
    _bsd = {"bv": {"items": {"1": {"versions": [{"adj_deferred": True}, {}]},
                             "2": {"key": {"adj_on_restore": True}, "versions": [{}]},
                             "3": {"key": {"adj_unrun": True}}, "4": "junk"}}}
    check("R1.3 T1: deferred adjudications counted (a report line only)",
          adj_deferred_report(_bsd) == ["ADJUDICATION DEFERRED (R1.3 T1): 3 agreed text(s) rewritten without an "
                                        "adjudication; restored versions adjudicated before delivery 1, delivered with no "
                                        "round left 1"]
          and adj_deferred_report({"bv": {"items": {"1": {"versions": [{}]}}}}) == []
          and adj_deferred_report(None) == [] and adj_deferred_report({"bv": "x"}) == [])
    # R1.3 T5: the O2-10 standby test runs at every jobs_start (next batch from the newest worker report)
    import tempfile as _tf13
    _old_home = os.environ.get("FW_HOME")
    _old_ov13 = os.environ.get("FW_OVERLAY_DIR")
    _td13 = _tf13.mkdtemp()
    global C_STANDBY_HINT_K_FIX
    try:
        os.environ["FW_HOME"] = _td13
        os.environ["FW_OVERLAY_DIR"] = os.path.join(_td13, "no_overlay")
        C_STANDBY_HINT_K_FIX = False                    # the R1.3 T5 checks below are the 2026.12.15 rule
        _ev13 = [{"event": "run_start"}, {"event": "worker_start", "agent": "worker", "reason": "first"},
                 {"event": "delivered", "agents": [["worker", 381944]]}, {"event": "continue", "batch": "1"},
                 {"event": "jobs_start"}]
        with open(os.path.join(_td13, TIMING_FILE), "w", encoding="utf-8") as _fh13:
            json.dump({"events": _ev13}, _fh13)

        def _rep13(k, m, st="GRADE_REQUEST"):
            with open(os.path.join(_td13, "EX_M1_worker_report.json"), "w", encoding="utf-8") as _fh:
                json.dump({"state": st, "batch": str(k), "of": str(m)}, _fh)
        _out13 = []
        _rep13(1, 2)
        _n1 = standby_hint(_ev13, out=_out13.append)
        _l1 = list(_out13)
        _out13.clear()
        with open(os.path.join(_td13, TIMING_FILE), "w", encoding="utf-8") as _fh13:
            json.dump({"events": _ev13 + [{"event": "worker_start", "agent": "standby"}]}, _fh13)
        _n2 = standby_hint(_ev13, out=_out13.append)
        with open(os.path.join(_td13, TIMING_FILE), "w", encoding="utf-8") as _fh13:
            json.dump({"events": _ev13}, _fh13)
        _l2 = list(_out13)
        _out13.clear()
        _rep13(2, 2)
        _n3 = standby_hint(_ev13, out=_out13.append)
        _rep13(1, 3)
        _n4 = standby_hint(_ev13 + [{"event": "direct_mode"}], out=_out13.append)
        _n5 = standby_hint(_ev13, out=_out13.append)
        _rep13(1, 3, "BATCH_DELIVERED")
        _n6 = standby_hint(_ev13, out=_out13.append)
        _rep13(1, 3)
        _n7 = standby_hint([{"event": "run_start", "t": "2099-01-01T00:00:00Z"}] + _ev13[1:], out=_out13.append)
        _n8 = standby_hint([{"event": "run_start", "t": "2001-01-01T00:00:00Z"}] + _ev13[1:], out=_out13.append)
        _n9 = standby_hint(_ev13[:-1] + [{"event": "room_check", "message": "standby", "decision": "START"},
                                         {"event": "jobs_start"}], out=_out13.append)
        _n10 = standby_hint([{"event": "room_check", "message": "standby", "decision": "START"}] + _ev13,
                            out=_out13.append)
        check("R1.3 T5: standby test at jobs_start — START before the last batch, never twice, none after the last "
              "batch or in DIRECT MODE",
              _n1 == "last-continue" and len(_l1) == 1 and _l1[0].startswith("ROOM standby: START")
              and _n2 == "last-continue" and _l2 and _l2[0].startswith("ROOM standby: NOT NEEDED")
              and _n3 is None and _n4 is None and _n5 == "continue" and _n6 is None and _n7 is None
              and _n8 == "continue" and _n9 is None and _n10 == "continue")
        # ── R1.3.1 B1: K = batches completed; a used START does not block; a promoted standby is not "reading" ──
        C_STANDBY_HINT_K_FIX = True
        _o = []
        _rep13(0, 2); _k02 = standby_hint(_ev13, out=_o.append)
        _rep13(1, 2); _k12 = standby_hint(_ev13, out=_o.append)
        _rep13(0, 3); _k03 = standby_hint(_ev13, out=_o.append)
        _rep13(1, 3); _k13 = standby_hint(_ev13, out=_o.append)
        _rep13(0, 1); _k01 = standby_hint(_ev13, out=_o.append)
        _rep13(0, 2)
        _used = _ev13[:-1] + [{"event": "room_check", "message": "standby", "decision": "START"},
                              {"event": "standby_used"}, {"event": "jobs_start"}]
        _kus = standby_hint(_used, out=_o.append)
        _unused = _ev13[:-1] + [{"event": "room_check", "message": "standby", "decision": "START"}, {"event": "jobs_start"}]
        _kun = standby_hint(_unused, out=_o.append)
        _t_old = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3600))
        _t_new = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 30))
        _prom = [{"event": "run_start"}, {"event": "delivered", "agents": [["worker", 443620]]},
                 {"event": "standby_used"}, {"event": "worker_start", "agent": "standby", "t": _t_old},
                 {"event": "jobs_return", "agents": [["worker", 471906]]}]
        _d_prom = worker_room_decide(_prom, "standby", next_message="continue", standby_pointer=False)
        _d_young = worker_room_decide(_prom[:3] + [{"event": "worker_start", "agent": "standby", "t": _t_new}],
                                      "standby", next_message="continue", standby_pointer=False)
        _d_ptr = worker_room_decide(_prom, "standby", next_message="continue", standby_pointer=True)
        _d_legacy = worker_room_decide(_prom, "standby", next_message="continue")
        check("R1.3.1 B1: K of M is batches completed — K 0 of 2 tests for last-continue, K 1 of 2 (the last batch) and "
              "a 1-batch paper are silent, K 0 / 1 of 3 test continue / last-continue; a START whose standby was used "
              "tests again; a promoted standby (old worker_start, no read pointer) is not reading, a young one or one "
              "with a pointer is",
              _k02 == "last-continue" and _k12 is None and _k03 == "continue" and _k13 == "last-continue"
              and _k01 is None and _kus == "last-continue" and _kun is None
              and "already reading" not in _d_prom["line"] and "already reading" in _d_young["line"]
              and "already reading" in _d_ptr["line"] and "already reading" in _d_legacy["line"])
        # B1: the orchestrator in another folder still sees the overlay's READY standby
        _ovd = os.path.join(_td13, "ovl", READ_STATE_DIR)
        os.makedirs(_ovd)
        os.environ["FW_OVERLAY_DIR"] = os.path.join(_td13, "ovl")
        with open(os.path.join(_ovd, STANDBY_FILE), "w") as _fh:
            json.dump({"read_id": "r9", "class": "NON-FINAL", "ready": "x"}, _fh)
        with open(os.path.join(_ovd, "current_standby"), "w") as _fh:
            _fh.write("r9")
        with open(os.path.join(_ovd, "r9.json"), "w") as _fh:
            json.dump({"read_id": "r9"}, _fh)
        _cwd13 = os.getcwd()
        os.chdir(_td13)
        try:
            _rdy = _standby_state()
            C_STANDBY_HINT_K_FIX = False
            _rdy_off = _standby_state()
            C_STANDBY_HINT_K_FIX = True
        finally:
            os.chdir(_cwd13)
        check("R1.3.1 B1: the overlay's READY standby is seen from another working folder (off: not seen)",
              _rdy[0] is True and _rdy[1] is True and _rdy_off[0] is False)
        # B2: after a ROTATE, a READY standby takes ANY message; B6.1: the line prints what was added
        _rot = [{"event": "run_start"}, {"event": "delivered", "agents": [["worker", 382751]]}, {"event": "continue"},
                {"event": "jobs_start"}, {"event": "jobs_return"}, {"event": "rotate_resend"}]
        _b2 = worker_room_decide(_rot, "grade-returned", standby_ready=True, after_rotate=True)
        _b2n = worker_room_decide(_rot, "grade-returned", standby_ready=False, after_rotate=True)
        global C_STANDBY_AFTER_ROTATE, C_ROOM_LINE_FIX
        C_STANDBY_AFTER_ROTATE = False
        _b2o = worker_room_decide(_rot, "grade-returned", standby_ready=True, after_rotate=True)
        C_STANDBY_AFTER_ROTATE = True
        _ln = worker_room_decide(_rot[:5], "standby", next_message="last-continue")["line"]
        C_ROOM_LINE_FIX = False
        _ln_off = worker_room_decide(_rot[:5], "standby", next_message="last-continue")["line"]
        C_ROOM_LINE_FIX = True
        check("R1.3.1 B2 / B6.1: ROTATE + READY standby -> STANDBY (none -> FRESH; switch off -> FRESH); the room line "
              "prints the 130,000 actually added (off: the 2026.12.15 'x 220,000' text)",
              _b2["decision"] == "STANDBY" and _b2n["decision"] == "FRESH" and _b2o["decision"] == "FRESH"
              and "382,751 + 130,000 for 1 unlogged return(s)" in _ln and "382,751 + 1 x 220,000" in _ln_off)
    finally:
        C_STANDBY_HINT_K_FIX = True
        if _old_ov13 is None:
            os.environ.pop("FW_OVERLAY_DIR", None)
        else:
            os.environ["FW_OVERLAY_DIR"] = _old_ov13
        if _old_home is None:
            os.environ.pop("FW_HOME", None)
        else:
            os.environ["FW_HOME"] = _old_home
        shutil.rmtree(_td13, ignore_errors=True)
    # ── R1.5b (release 2026.12.22, GAP-2026-12-11 rev 3): G-11 EARLY-WRITE decision, refusals, prompt; G-15 worker turns ──
    _fl15 = {"C_EARLY_WRITE": True, "C_WORKER_TURN_LOG": True}
    _bs15 = {"r15_flags": _fl15, "difficulty_mode": "ladder", "current_batch": 1, "batches_completed": [],
             "batch_plan": [{"batch_id": 1}, {"batch_id": 2}], "bv": {"batch": 1, "round": 1}}
    _d15 = early_write_decide(_bs15, [{"event": "run_start"}], True, "NONE", 297758)
    check("r15b_g11_start_when_all_hold", _d15["decision"] == "START" and _d15["batch"] == "2"
          and "--early-write-prompt 2" in _d15["line"])
    check("r15b_g11_not_needed_cases",
          early_write_decide(dict(_bs15, r15_flags=None), [], True, "NONE", 1)["decision"] == "NOT NEEDED"
          and "switch off" in early_write_decide(dict(_bs15, r15_flags={}), [], True, "NONE", 1)["line"]
          and "br1" in early_write_decide(dict(_bs15, difficulty_mode="br1"), [], True, "NONE", 1)["line"]
          and "review loop" in early_write_decide(dict(_bs15, bv={"batch": 1, "round": 0}), [], True, "NONE", 1)["line"]
          and "last" in early_write_decide(dict(_bs15, current_batch=2), [], True, "NONE", 1)["line"]
          and "no batch in work" in early_write_decide(dict(_bs15, batches_completed=[1]), [], True, "NONE", 1)["line"]
          and "READY standby" in early_write_decide(_bs15, [], False, "NONE", 1)["line"]
          and "already started" in early_write_decide(_bs15, [{"event": "run_start"}, {"event": "early_write_start",
                                                                                     "batch": "2"}], True, "NONE", 1)["line"]
          and "on disk" in early_write_decide(_bs15, [], True, "READY 10 of 10", 1)["line"]
          and "room" in early_write_decide(_bs15, [], True, "NONE", 600000)["line"]
          and early_write_decide(None, None, True, None)["decision"] == "NOT NEEDED")
    # R1.7 C_EARLY_TOKEN_ASK: no standby total -> ask ONCE; after a logged reply (total or none) -> R1.6 decision
    _bs17 = dict(_bs15, r15_flags=dict(_fl15, C_EARLY_TOKEN_ASK=True))
    _ev17 = [{"event": "run_start"}, {"event": "worker_start", "agent": "standby"}]
    _a17 = early_write_decide(_bs17, _ev17, True, "NONE", None)
    _ev17b = _ev17 + [{"event": "worker_turn", "reason": "STANDBY_READY"}]
    _ev17c = _ev17 + [{"event": "worker_turn", "reason": "STANDBY_READY", "agents": [["standby", 300000]]}]
    check("r17_early_token_ask_once",
          _a17["decision"] == "ASK" and _a17["batch"] == "2" and "TOKENS NEEDED b2" in _a17["line"]
          and "--early-write-check" in _a17["line"]
          and early_write_decide(_bs17, _ev17b, True, "NONE", None)["decision"] == "NOT NEEDED"
          and "room" in early_write_decide(_bs17, _ev17b, True, "NONE", None)["line"]
          and early_write_decide(_bs17, _ev17c, True, "NONE", _early_standby_tokens(_ev17c))["decision"] == "START"
          and early_write_decide(_bs15, _ev17, True, "NONE", None)["decision"] == "NOT NEEDED"
          and early_write_decide(_bs17, _ev17, False, "NONE", None)["decision"] == "NOT NEEDED"
          and early_write_decide(_bs17, _ev17 + [{"event": "early_write_start", "batch": "2"}], True, "NONE", None)[
              "decision"] == "NOT NEEDED"
          and _early_total_asked(_ev17b) and not _early_total_asked(_ev17)
          and not _early_total_asked(_ev17b + [{"event": "worker_start", "agent": "standby"}])
          and _early_total_asked(None) is False)
    _bf17 = [{"event": "run_start"}, {"event": "worker_turn", "reason": "GRADE_REQUEST", "agents": [["worker", 420000]]},
             {"event": "jobs_start", "agents": [["worker", 420000]]}, {"event": "worker_start", "agent": "standby"},
             {"t": "2026-12-13T08:00:00Z", "event": "worker_turn", "reason": "STANDBY_READY"}]
    _js17 = {"t": "2026-12-13T08:00:05Z", "event": "jobs_start", "agents": [["worker", 470000]]}
    _ok17 = turn_backfill(_bf17, _js17)
    _er17 = [{"t": "2026-12-13T08:00:00Z", "event": "worker_turn", "reason": "EARLY DRAFTS READY"}]
    check("r17_standby_reply_never_backfilled",
          not _ok17 and "agents" not in _bf17[-1] and worker_room_estimate(_bf17 + [_js17])[1:3] == (0, 470000)
          and not turn_backfill(_er17, _js17) and "agents" not in _er17[0])
    # R1.8 C_STALE_NOW: a jobs_start repeating the previous jobs_start's worker total after returns is said at once
    _sn = [{"event": "run_start"}, {"event": "jobs_start", "agents": [["worker", 350256]]},
           {"event": "jobs_return", "agents": [["reviewer", 50000]]}, {"event": "jobs_start", "agents": [["worker", 350256]]}]
    _sn_ok = [{"event": "run_start"}, {"event": "jobs_start", "agents": [["worker", 350256]]},
              {"event": "jobs_return"}, {"event": "jobs_start", "agents": [["worker", 380000]]}]
    _sn_noret = [{"event": "run_start"}, {"event": "jobs_start", "agents": [["worker", 350256]]},
                 {"event": "jobs_start", "agents": [["worker", 350256]]}]
    _sn_life = [{"event": "jobs_start", "agents": [["worker", 350256]]}, {"event": "jobs_return"},
                {"event": "standby_used"}, {"event": "jobs_start", "agents": [["worker", 350256]]}]
    check("r18_stale_now_said_at_once",
          C_STALE_NOW is True and "USAGE STALE NOW: worker total 350,256" in (worker_total_stale_now(_sn) or "")
          and worker_total_stale_now(_sn_ok) is None and worker_total_stale_now(_sn_noret) is None
          and worker_total_stale_now(_sn_life) is None and worker_total_stale_now(_sn[:-1]) is None
          and worker_total_stale_now(_sn + [{"event": "jobs_return"}]) is None
          and worker_total_stale_now([{"event": "jobs_start"}]) is None and worker_total_stale_now(None) is None
          and worker_total_stale_now(["junk", {"event": "jobs_start", "agents": [["worker", "x"]]}]) is None
          and bool(worker_totals_stale(_sn)))
    # the same verdict as the run report (worker_totals_stale) on every prefix of these logs
    _sn_mid = [{"event": "run_start"}, {"event": "jobs_start", "agents": [["worker", 350256]]}, {"event": "jobs_return"},
               {"event": "jobs_start"}, {"event": "jobs_start", "agents": [["worker", 350256]]}]
    _sn_two = _sn + [{"event": "jobs_return"}, {"event": "jobs_start", "agents": [["worker", 350256]]}]

    def _rep_n(evs):
        _l = worker_totals_stale(evs)
        return int(_l[0].split("USAGE STALE: ")[1].split(" of")[0]) if _l else 0
    _agree = all((worker_total_stale_now(L[:i]) is not None) == (_rep_n(L[:i]) > _rep_n(L[:i - 1]))
                 for L in (_sn, _sn_ok, _sn_noret, _sn_life, _sn_mid, _sn_two) for i in range(1, len(L) + 1)
                 if str(L[i - 1].get("event")) == "jobs_start")
    check("r18_stale_now_matches_report", _agree and worker_total_stale_now(_sn_mid) is None
          and worker_total_stale_now(_sn_two) is not None)
    check("r15b_g11_standby_tokens_from_log",
          _early_standby_tokens([{"event": "run_start"}, {"event": "jobs_return", "agents": [["standby", 297758]]}]) == 297758
          and _early_standby_tokens([{"event": "run_start"}]) is None)
    _old_e15 = os.environ.pop(EARLY_ENV, None)
    try:
        _n15 = early_env_refusal("--run-section")
        os.environ[EARLY_ENV] = "2"
        _y15 = early_env_refusal("--run-section")
    finally:
        os.environ.pop(EARLY_ENV, None)
        if _old_e15 is not None:
            os.environ[EARLY_ENV] = _old_e15
    check("r15b_g11_env_refusal", _n15 is None and _y15 and "AMBER" in _y15 and "HARD STOP" not in _y15)
    _env15 = dict(env, **{EARLY_ENV: "2"})
    _r15a = subprocess.run([sys.executable, os.path.join(here, "bootstrap.py"), "--run-section", "S4-7.1", "--exam", "EX",
                            "--paper", "1"], cwd=tempfile.gettempdir(), env=_env15, capture_output=True, text=True)
    _r15b = subprocess.run([sys.executable, os.path.join(here, "bootstrap.py"), "--early-draft-save", "2", "--q", "3",
                            "--draft-file", "/nonexistent", "--exam", "EX", "--paper", "1"], cwd=tempfile.gettempdir(), env=env,
                           capture_output=True, text=True)
    _r15c = subprocess.run([sys.executable, os.path.join(here, "bootstrap.py"), "--checkpoint", "make", "--exam", "EX",
                            "--paper", "1"], cwd=tempfile.gettempdir(), env=_env15, capture_output=True, text=True)
    check("r15b_g11_cli_refusals_never_a_stop", _r15a.returncode == 3 and "refused in EARLY-WRITE mode" in _r15a.stdout
          and _r15b.returncode == 3 and "refused" in _r15b.stdout and _r15c.returncode == 3
          and "HARD STOP" not in _r15a.stdout + _r15b.stdout + _r15c.stdout)
    check("r15b_g11_prompt_and_standby_text", "EARLY-WRITE b2" in EARLY_WRITE_PROMPT.format(k=2, b=1, env=EARLY_ENV, exam="E",
                                                                                         paper=1)
          and "EARLY-WRITE b<K>" in WORKER_STANDBY and "EARLY DRAFTS ON DISK:" in WORKER_STANDBY)
    _wt15 = [{"event": "run_start"}, {"event": "worker_start"},
             {"event": "worker_turn", "reason": "SETUP", "agents": [["worker", 344937]]},
             {"event": "jobs_start", "agents": [["worker", 360000]]},
             {"event": "worker_turn", "reason": "GRADE_REQUEST", "agents": [["worker", 360000]]},
             {"event": "worker_turn", "reason": "BATCH_DELIVERED"},
             {"event": "worker_turn", "reason": "STANDBY READY", "agents": [["standby", 297758]]}]
    _tl_on = tokens_logged({"r15_flags": _fl15, "bv": {"jobs": [{"dir": "/x/reviewer_1"}]}}, _wt15)
    _tl_off = tokens_logged({"bv": {"jobs": [{"dir": "/x/reviewer_1"}]}}, _wt15)
    check("r15b_g15_worker_turns_counted", _tl_on and "worker turns 2 of 3" in _tl_on[0] and "INCOMPLETE" in _tl_on[0]
          and _tl_off and "worker turns 1 of 1" in _tl_off[0])
    _wr15 = worker_turn_report(_wt15)
    check("r15b_g15_growth_report", _wr15 and "GRADE_REQUEST 1 turn(s), median +15,063" in _wr15[0]
          and worker_turn_report([]) == [] and worker_turn_report(None) == [])
    _old_h15 = os.environ.get("FW_HOME")
    _td15 = tempfile.mkdtemp(prefix="r15b_tl_")
    try:
        os.environ["FW_HOME"] = _td15

        class _A15:
            batch = None; tokens = None; agent = None; reason = "SETUP"; agent_tokens = "worker=1000"; jobs = None
        for _i15 in range(3):
            _A15.timing_log = "worker_turn"
            timing_log(_A15)
        _ev15 = (_load_json(_timing_path()) or {}).get("events") or []
        check("r15b_g15_timing_log_locked_writes", len(_ev15) == 3 and all(e.get("event") == "worker_turn" for e in _ev15)
              and os.path.exists(_timing_path() + ".lock"))
    finally:
        if _old_h15 is None:
            os.environ.pop("FW_HOME", None)
        else:
            os.environ["FW_HOME"] = _old_h15
        shutil.rmtree(_td15, ignore_errors=True)
    # R1.5c room estimate: a worker_turn carrying a trusted total already accounts for its turn — the jobs_start /
    # delivered of that turn is no second return (the R1.5b log shape: no phantom +60 k / +130 k)
    _rl0 = [{"event": "standby_used"}, {"event": "continue"},
            {"event": "worker_turn", "reason": "GRADE_REQUEST", "agents": [["worker", 465370]]},
            {"event": "jobs_start", "agents": [["worker", 465370]], "jobs": 3}]
    _rl1 = [dict(e) for e in _rl0]
    _rl1[3] = {"event": "jobs_start", "jobs": 3}
    _rl2 = _rl0 + [{"event": "jobs_return"}, {"event": "worker_turn", "reason": "GRADE_REQUEST"}, {"event": "jobs_start"}]
    _rl3 = [{"event": "standby_used"}, {"event": "continue"}, {"event": "delivered", "agents": [["worker", 400000]]},
            {"event": "continue"}, {"event": "jobs_start"}]
    _rl4 = _rl0[:2] + [{"event": "worker_turn", "reason": "STANDBY_READY", "agents": [["standby", 465370]]},
                        {"event": "jobs_start", "agents": [["worker", 465370]]}, {"event": "worker_turn", "reason": "GRADE_REQUEST"},
                        {"event": "delivered"}]
    check("r15c_room_no_phantom_after_logged_turn",
          worker_room_estimate(_rl0)[1:3] == (0, 465370) and worker_room_estimate(_rl1)[1:3] == (0, 465370)
          and worker_room_estimate(_rl2)[1:3] == (1, 465370 + ROOM_TURN_TOKENS))
    check("r15c_room_unchanged_without_turn_total",
          worker_room_estimate(_rl3)[1:3] == (1, 400000 + ROOM_AUTHORING_TOKENS)
          and worker_room_estimate(_rl4)[1:3] == (1, 465370 + ROOM_TURN_TOKENS)
          and not _room_worker_turn({"event": "worker_turn", "reason": "EARLY DRAFTS READY"})
          and not _room_worker_turn({"event": "worker_turn", "agents": [["standby", 1]]})
          and _room_worker_turn({"event": "worker_turn", "reason": "GRADE_REQUEST"}) and not _room_worker_turn(None))
    # R1.5c token-log backfill: a worker_turn with no total takes the next jobs_start / delivered / final_assembly total
    _t0 = "2026-12-12T05:27:37Z"
    _bf = [{"t": _t0, "event": "worker_turn", "reason": "GRADE_REQUEST"}]
    _ok1 = turn_backfill(_bf, {"t": "2026-12-12T05:27:43Z", "event": "jobs_start", "agents": [["worker", 465370]]})
    check("r15c_backfill_copies_total", _ok1 and _bf[0]["agents"] == [["worker", 465370]] and _bf[0]["backfilled"] == "jobs_start"
          and _room_worker_total(_bf[0]) == 465370)
    _bf2 = [{"t": _t0, "event": "worker_turn", "reason": "X", "agents": [["worker", 1]]}]
    _bf3 = [{"t": _t0, "event": "worker_turn", "reason": "X"}]
    _bf4 = [{"t": _t0, "event": "worker_turn", "reason": "X"}, {"t": _t0, "event": "room_check"}]
    _bf5 = [{"t": _t0, "event": "worker_turn", "reason": "STANDBY_READY", "agents": [["standby", 299812]]}]
    check("r15c_backfill_only_when_safe",
          not turn_backfill(_bf2, {"t": _t0, "event": "jobs_start", "agents": [["worker", 9]]}) and _bf2[0]["agents"] == [["worker", 1]]
          and not turn_backfill(_bf3, {"t": _t0, "event": "jobs_start"}) and "agents" not in _bf3[0]
          and not turn_backfill(_bf3, {"t": _t0, "event": "jobs_return", "agents": [["reviewer", 5]]}) and "agents" not in _bf3[0]
          and not turn_backfill(_bf3, {"t": "2026-12-12T05:40:00Z", "event": "jobs_start", "agents": [["worker", 9]]})
          and "agents" not in _bf3[0]
          and not turn_backfill(_bf4, {"t": _t0, "event": "jobs_start", "agents": [["worker", 9]]}) and "agents" not in _bf4[0]
          and not turn_backfill(_bf5, {"t": _t0, "event": "delivered", "agents": [["worker", 9]]})
          and _bf5[0]["agents"] == [["standby", 299812]]
          and not turn_backfill([], {"t": _t0, "event": "jobs_start", "agents": [["worker", 9]]})
          and not turn_backfill(None, None) and not turn_backfill([{"t": "bad", "event": "worker_turn"}],
                                                                  {"t": _t0, "event": "delivered", "agents": [["worker", 9]]}))
    _bf6 = [{"t": _t0, "event": "worker_turn", "reason": "FINAL_BATCH_BUILT"}]
    check("r15c_backfill_final_and_delivered",
          turn_backfill(_bf6, {"t": _t0, "event": "final_assembly", "agents": [["worker", 7]]}) and _bf6[0]["backfilled"] == "final_assembly"
          and tokens_logged({"r15_flags": {"C_WORKER_TURN_LOG": True}, "bv": {"jobs": [{"dir": "/x/reviewer_1"}]}},
                            [{"event": "jobs_return", "agents": [["reviewer", 5]]}] + _bf6)[0].endswith("COMPLETE"))
    print(f"SELF-TEST: {passed}/{passed + len(fails)} PASS")
    if fails:
        print("FAILED: " + "; ".join(fails))
    return not fails


class _PipeSafe:
    """A reader that closes the pipe early (`bootstrap.py ... | head -5`) must not turn a
    finished or half-finished command into a Python traceback: the work goes on, the rest of
    the output is dropped."""
    def __init__(self, stream):
        self._s = stream

    def _drop(self):
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), self._s.fileno())
        except (OSError, ValueError):
            pass

    def write(self, text):
        try:
            return self._s.write(text)
        except BrokenPipeError:
            self._drop()
            return len(text)

    def flush(self):
        try:
            self._s.flush()
        except BrokenPipeError:
            self._drop()

    def __getattr__(self, name):
        return getattr(self._s, name)


if __name__ == "__main__":
    sys.stdout = _PipeSafe(sys.stdout)
    try:
        main()
    finally:
        sys.stdout.flush()
