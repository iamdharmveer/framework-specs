#!/usr/bin/env python3
# ============================================================================
# [ExamCode]_mock_test_audit.py
# UNIVERSAL, EXAM-AGNOSTIC Part-A machine-gate auditor.
# RUNNER (2026.08.03.6): Step 7 (MockCreate / TestCreate) — via the per-exam copy
# [ExamCode]_mock_test_audit.py at S4-7 STEP B and S13-4c. Canonical Step 8, which
# formerly ran it mandatorily, was retired in 2026.08.03.5. This is now the ONLY
# machine auditor in the mock/scoped pipeline.
# (originally CreateAudit v2.6 Appendix A; that spec was retired 2026-08-03 and this
# file is now the sole home of the A-* catalogue).
#
# Zero hardcoded exam values: every expected value (question/section counts,
# q_ranges, options_count, option label format, language, OMML-required
# subtopics, figural/linked maps) is read at runtime from blueprint.json /
# section_rules.md / subtopic_manifest.json / registry.json. The SAME script
# audits any exam with valid Step 0/1/2 outputs.
#
# v2.53 — 2026-12-08 — GAP-2026-12-08-R1.3.3-PLAN rev 2 (release 2026.12.18 R1.3.3): T-9 — A-DUP on the first paper of
#   a series (no earlier paper in papers_completed, this paper's own id aside) is OK "no earlier paper in this series",
#   not the "stem_texts empty" WARN (R1.3.1 bench). Switch C_ADUP_FIRST_PAPER (False = v2.52). T-6 (owner OD-8): NEW
#   --layer1-report PATH — the Create S4-11 Layer-1 checklist (LAYER1_ITEMS, 65 items, S4-11 order) written from THIS
#   audit run to the STEP D gate report file, then the auditor's own lines: twin items take their gate's verdict (a WARN
#   is quoted; NOT RUN when the line is absent — never a pass), own checks G-BOLD, G-BLANK (per question), G-OPTLABEL
#   (one label form, with A-OPTLABEL / A-OPTIONS), G-KEY, G-SELFCOUNT, G-FIGSEM, G-PROG, G-CONCEPTDUP, G-ALLOC /
#   G-ALLOC-SUBTOPIC (placement plan), G-GROUPMANDATE, G-MINCOUNT, G-ALTGROUP, G-FORMATDUP, G-UNIQUE (recorded part),
#   G-COUNT-X-UNIQUE, G-MSQ-SET / G-MSQ-CARD, G-NAT-ANSWER; SESSION / SOFT / WORKER / RECORD items named. Never raises,
#   never changes the exit code. Switch C_LAYER1_ENGINE (False = no report).
# v2.52 — 2026-12-07 — GAP-2026-12-07-R1.3.1-PLAN rev 2 (release 2026.12.16 R1.3.1): P-A5 — every option gate reads the
#   option rows by the ONE trailing-set rule (block_option_rows; A-DISTRACTOR, A-ITEMRULE, A-OPTDISTINCT text path,
#   A-OPTREF, A-MATCH-TABLE; A-NAT-NOOPT counts option-family labels only), so statement lines are never options;
#   C2 — a LAW-BC-8 escalation already seen in batch pre-review says so; C3 — A-DUP reports cross-paper dedup by the
#   series registry when the legacy stem ledger is empty. Switches C_OPTION_ROWS_TRAILING, C_ESCALATION_WORDING,
#   C_DEDUP_REPORT_SERIES (False = v2.51).
# v2.51 — 2026-12-05 — GAP-2026-12-05-R1.2-PLAN rev 2 (release 2026.12.14 R1.2, OD-10; with blueprint_core v2.21):
#   A-AXIS2 compares a chemistry subject (or any subject whose targets name an organic-only ask format) in the one
#   normalised vocabulary, on the formats the text measure can detect (bc.nf_axis2_measurable) — an organic-only target
#   such as forward_product never reads 'short' (R1.1: every format read short by its full target). WARN-level gate.
# v2.50 — 2026-12-01 — GAP-2026-11-30-R0-BASELINE rev 3.1 (release 2026.12.09 R0.5a; with blueprint_core v2.16):
#   A-FIGPROFILE prints a WARN naming each thin figure profile (fewer analysed images than a dominant type needs)
#   that blueprint_core now SKIPs instead of failing; a real FAIL is unchanged.
# v2.49 — 2026-12-08 — GAP-2026-11-28-RELEASE1-PART2 rev 2 (release 2026.12.08; with blueprint_core v2.15,
#   final_assembly v1.31.0): A-DISTRACTOR skips its key-relative checks (record count, c2, c) for a question whose
#   record carries rekey_refresh (the mechanism record describes the author's key; (a), (b), (f) still run) and names
#   it; NEW A-PAPER-CLEAN (WARN only, never an item finding — LAW-PRINT-2: framework text in the paper); _QQ_V590_FIELDS
#   += deciding_rule, open_findings, rekey_refresh.
# v2.48 — 2026-12-04 — GAP-2026-11-26-RENDER-PARITY (release 2026.12.04; with final_assembly v1.30.0, blueprint_core
#   v2.14). --item-texts adds, per question, 'body' (the structure-preserving reading of the block's own paragraphs, table
#   cells excluded), 'rows' (every table row as [{'t': cell reading, 'pic': bool}]) and 'pictures' (inline pictures in
#   the block, table cells included). 'text' and 'paras' are unchanged byte for byte. NEW WARN gate A-RENDER-PARITY
#   (S13-4c): every block re-checked with bc.render_parity against its sidecar record (--key); a finding on a block that
#   is neither bound nor disclosed is the only FAIL (a producer defect, unreachable through STEP A3).
# v2.47 — 2026-11-28 — GAP-2026-11-21-A3-OMML-PARITY (release 2026.11.28; with final_assembly v1.29.0, blueprint_core
#   v2.13). --item-texts now writes, per question, {'text': the earlier fused reading, 'paras': the structure-preserving
#   reading of every paragraph of the block in document order — table-cell paragraphs after, merged cells once —
#   (bc.omml_struct_text)}. STEP A3 reads 'paras' with the SAME reader it applies to the sidecar's rendered *_src, so
#   an equation is never read as '12' on one side and '(1)/(2)' on the other. No gate changes.
# v2.46 — 2026-11-27 — GAP-2026-11-21-MATH-TYPESET C-E10 (release 2026.11.27; paired with Framework_MockTestCreate v8.6).
#   NEW A-TYPESET (an 'AMBER — ' WARN, carried to the footer as a certificate amber note — never a FAIL): per STRICT subject of the paper's frozen
#   plan (batch_state['math_typeset'], Create S3-16), the share of questions carrying an equation object, objects per
#   question and displayed equations against the exam's own MATH_TYPESET_PROFILE (bc.typeset_shortfall, tolerance
#   max(1 question, 15 %)). Final paper only; dormant when the paper carries no plan (a paper begun earlier, every
#   chemistry subject, every subject measured 'off') — A-OMML / A-OMML-FLOOR unchanged everywhere.
# v2.45 — 2026-11-19 — GAP-2026-11-19-S13-2F-LOOP + GAP-2026-11-19-FIGURE-LOSS (paired with Framework_MockTestCreate v8.4,
#   LAW-FA-TERM-1 / LAW-PLAN-CHECK-1 / LAW-RECORD-READER-1). A-QINDEX check 9 is MODE-AWARE (not applicable to count-free
#   rows of modes ladder / counted; --difficulty-mode); the S13-2F worklist states every finding's DISPOSITION and every
#   FAIL line's structured 'qs'; an accepted (settled) item accepts every finding on it; a disclosed composition gate's
#   items are accepted; --escalate-early honours the engine's early escalation; A-SHAPEMIX uses the planner's effective
#   targets and vocabulary, honours plan relief and reports AMBER — DISCLOSED once disclosed; A-CLASSMIX is dormant in
#   partial-paper mode; A-AXIS1 does not count a fallback whose figure grant moved and discloses the figure floor.
# v2.44 — 2026-11-23 — GAP-2026-11-17-CERT-DISCLOSED-CONTRACT (paired with Framework_MockTestCreate v8.2, LAW-CERT-1).
#   ONE certificate contract: cert_contract() is the ONLY reading of the S13-2F certificate; the writer
#   (write_item_outputs) validates its own certificate with it before writing, and A-CERT (gate_cert at S13-4c)
#   reads with it. Fixes the HARD STOP at S13-4c: A-CERT read only uncertified_items and rejected every certificate
#   whose accepted findings sit on DISCLOSED / ESCALATED items (disclosed_items, written since v2.39). States:
#   CERTIFIED | CERTIFIED_WITH_DISCLOSURES (OK) | NOT_CERTIFIED (WARN, unchanged) | INVALID (FAIL "contract
#   violated"). Certificate schema 3 (schema 2 still read): accepted_findings [{q, gate, disposition}] with
#   disposition uncertified | disclosed | escalated, escalated_items, auditor = AUDITOR_ID (was a stale literal
#   'audit_canonical v2.36'). The determinism half of A-CERT (gate_cert_late) now runs AFTER every item gate and
#   both reconciles (it ran before them) and keeps ONE A-CERT line. An UNRESOLVED item whose finding no longer fires
#   is still NOT CERTIFIED (never INVALID). Per-batch audits of a CURRENT paper no longer print the false label
#   'pre-2026.11.03 paper, EC-V18': producer detection reads the sidecar / batch_state producer_release and the
#   quality_readiness record (only a >= 2026.11.03 Create writes it); verdict LEVELS are unchanged (owner decision
#   2026-11-17: in-batch handling unchanged). Self-tests CERTGAP-1..CERTGAP-30.
# v2.43 — 2026-11-19 — GAP-2026-11-15-RUN-ANALYSIS D3: --item-findings also writes 'amber_findings' (per-question
#   AMBER findings of the figure gates — A-FIGLABELPX, A-FIGLABEL, ... — and the A-OPTDISTINCT stereo-ambiguous pair
#   warning) so Create S4-7 STEP A2 can send them back to the author before any reviewer is paid. Verdicts unchanged.
# v2.42 — 2026-11-16 — GAP-2026-11-14-BATCH-COMPLETE (paired with blueprint_core v2.6, final_assembly v1.22,
#   Framework_MockTestCreate v7.0; OD-2026-11-14 R1–R13). A-REVIEW strict branch: a key is valid when the author and
#   THREE fresh solvers agree (certified_by 'unanimous'), or the in-batch decider settled it ('adjudicated' / 'rekey':
#   key_votes.adjudicated and decided_key = the delivered key); 'disclosed' (R5b / terminal) is AMBER; a two-solver
#   unanimous record passes only with key_votes.rule 'BV1' (migration) or no rule (a 2026.11.10-15 paper — verdicts of
#   delivered papers unchanged). NEW A-FIGRECORD (Layer-2 twin of G-FIGRECORD; dormant before BATCH-COMPLETE).
#   NEW --item-texts OUT (STEP A3 binder). A-AXIS1 counts a figure slot delivered as the rung-3 text fallback at its
#   planned format (disclosed). A-QINDEX check 8 accepts a measured_majority label with recipe_note (via
#   bc.verify_difficulty_label).
# v2.40 — 2026-11-10 — GAP-2026-11-10-ORGANIC-QUESTION-PARITY + DIFFICULTY-INTEGRITY (paired with blueprint_core
#   v2.0, figural_core v5.97, final_assembly v1.16, Framework_MockTestCreate v6.0). On a paper whose
#   qindex_cert.framework_release >= 2026.11.10 (or any LB2 row): A-QINDEX check 8 runs on EVERY row and accepts ONLY
#   the measured_exact / last_resort bases (LAW-ORG-5 — obs / l2 / none / dr3 / swap / forced / held rejected);
#   A-REVIEW requires a unanimous key (author + 2 blind solvers, concept_map[q].key_votes — LAW-ORG-7) and treats
#   panel / majority / re-key / NOT_RUN as item defects (the slot is replaced). NEW item gate A-ORGPROOF (figural_core
#   G-ORGPROOF: identity_ok + vision_ok + gates_ok on every organic figure — LAW-ORG-8). Legacy papers unchanged.
# v2.39 — 2026-11-09 — GAP-2026-11-08-DR3-QINDEX-CONFLICT + GAP-2026-11-08-UNCERTIFIED-DELIVERY (paired with
#   blueprint_core v1.34, Framework_MockTestCreate v5.96; owner decision OD-2026-11-09). A-QINDEX check 8 verifies
#   every label against the basis that SET it (bc.verify_difficulty_label: review / forced / legacy dr3 / l2 /
#   obs — LABEL-BASIS-LAW); check 6 counts each row at bc.qindex_count_band (a legacy DR3 row at its slot);
#   checks 7 and 8 emit per-question item findings A-QINDEX-FLOOR / A-QINDEX-LABEL (ladder RL / R2), so a
#   label defect is always repairable. A-CONTENTLEVEL accepts 'dl_swap' / 'dl_forced'. NEW --item-hashes OUT
#   (bc.item_hash of every delivered question block — the producer never declares it) and A-REVIEW coverage
#   (REVIEW-COVERAGE-LAW: on a 2026.11.09 paper a review record bound to a stale item_hash is an item finding
#   A-REVIEW-COVERAGE, ladder RV = a delta review); A-REVIEW accepts certified_by 'panel' (re-derived majority)
#   and 'majority' (the dispute chain proven exhausted). DISCLOSED items (quality_status 'DISCLOSED(...)' whose
#   recorded slot chain is exhausted) never block the certificate — listed as amber notes, paper certified.
#   NEW --escalate-paper GATES --sweep N: at the S13-2F sweep cap a non-INFRA paper-level FAIL is reported as an
#   AMBER WARN (never a stop, OD-2026-11-09).
# v2.38 — 2026-11-08 — GAP-2026-11-07-ORGANIC-DIFFICULTY-RULER (paired with blueprint_core v1.33,
#   Framework_MockTestCreate v5.94). A-CONTENTLEVEL accepts the v5.94 difficulty decisions:
#   'carried_below' (CHECK 3c carried a below-slot item to the independent review at its slot
#   band), 'dl_agree' (the review measured it at or above its slot) and 'dl_dr3' (accepted at
#   the measured band after two review rounds — the one disclosed relabel); label == final band
#   is still required. NEW A-DIFFGATE (WARN-only, no certificate effect): re-counts the paper
#   from the committed items against the TARGET plan Create recorded
#   (difficulty_state.paper_gate.target_plan, S13-2L) with bc.dl_gate_items + bc.difficulty_paper_gate
#   (the same builder Create used: each label lowered to its latest independent measurement) — WARN when
#   a slot sits below its target band without DR3, when the recorded gate disagrees with the
#   re-count, or when the target plan's band counts differ from schedule_original; OK with the
#   delivered-vs-target counts and the DR3 list otherwise; dormant without a record.
# v2.37 — 2026-11-05 — GAP-2026-11-05-DIFFICULTY-FIDELITY (paired with blueprint_core v1.32,
#   Framework_MockTestCreate v5.92). Stage 1 (every exam): A-QINDEX check 8 names the rule
#   (r1 / r2 / L1) a disagreeing item was judged under (G1; the verdict itself still comes
#   from bc.verify_difficulty_obs, which takes the level path first); A-DGATE reads the
#   record's window_rule / assessed_frac and WARNS 'Step 9: k/n assessed' below 80 %
#   coverage (DL-53; the verdict is never rewritten); A-DIFFSRC WARNS 'ratio outside
#   measured guardrail' when a replayed ratio mode sits outside bc.dp_guardrail_bounds
#   (DL-35); A-DPROFILE prints the DL-20 coverage line and accepts record_version-2 records.
#   Stage 2 (drawn chemistry): WARN-only A-LEVEL (independent re-measure of every level
#   item from its stored vector against bc.level_model_for_scope rebuilt from the profile),
#   A-FIGCOMPLEX (paper vector median vs PYQ p50), A-CLOSENESS (Hard-band mean closeness vs
#   PYQ Hard median; unmeasured -> DORMANT, never 0.0), A-AXIS2 (per-paper ask-format floors,
#   never written into shape_target_per_paper); A-SHAPEMIX reads s1 targets only (G4);
#   G5: a QQ FAIL resting on a QUALITY key stamped `rule.<key>: q2` / `shape_rule: s2` is a
#   WARN for this release cycle. QQ_GATE_IDS / QQ_GATE_CONTROL UNCHANGED (S2; fixture).
# v2.36 — 2026-11-04 — GAP-2026-11-04-STEP7-CONTRACT-RESTORE (paired with blueprint_core
#   v1.31, final_assembly v1.13, Framework_MockTestCreate v5.91). A-TEMPLATE counts PER
#   (subtopic, fingerprint) against THAT subtopic's measured cap (the unit Step 5 measures;
#   order-independent), never a default: an unmeasured fingerprint is not checked, nothing
#   measured -> DORMANT, an infeasible unit -> reported OK INFEASIBLE (bc.template_feasible_caps);
#   R4/R4' exempt only on the engine's S13-2F terminal stamp (ladder.terminal_sweep).
#   Readiness rule (_qq_readiness + bc.readiness_dormant, inside gate_template): G-TEMPLATE
#   MISSING / STALE / N/A makes the FINGERPRINT caps DORMANT; concept caps and every other
#   gate keep their 2026.11.03 behaviour; the per-batch audit reads readiness from the
#   sidecar's sibling batch_state. A-REVIEW / A-QUALITYSTATUS are dormant in a per-batch
#   audit (no registry entry yet). Feasibility is judged on the items whose fingerprint HAS
#   a measured cap. _paper_is_qq also recognises a v5.90 paper by its `fingerprint` records,
#   so a per-batch audit reports the SAME level as the pre-commit sweep (no AMBER-then-FAIL).
#   A-REVIEW: a NOT_RUN review record is a WARN naming the reason; a missing record is an
#   S13-2G binding defect [HS:INFRA] — the message names no user step (no new chat, no
#   --resume). Incident: SSC GD Tier 1 TestCreate P2 — 35 of 50 items UNRESOLVED by the
#   default cap of 2 on a project without measured caps; fixtures replay it.
# v2.35 — 2026-11-03 — GAP-2026-11-03-QUESTION-AND-OPTION-QUALITY (paired with
#   blueprint_core v1.30 Cluster QQ, corpus_io v1.18, figural_core v5.90, figure_types
#   v1.2, analyse_engine v1.2, final_assembly v1.12, Framework_MockTestCreate v5.90,
#   Framework_MockTestAnalyse v2.59, Framework_MockReview v1.0). Owner decisions
#   2026-11-03 OD-1..OD-14 + Q-A. Fifteen gates, every [D] verdict RECOMPUTED from the
#   delivered docx / the renderer-written figure records / section_rules, never from an
#   author declaration: A-OPTDISTINCT (two options ONE entity — the Q32 incident),
#   A-MEDIAREUSE (one media part under two questions — Q12/Q36, Q24/Q38), A-ENTITYLEAK
#   (key of one item is the given/option of another — Q5->Q12/Q36, Q14->Q3, Q13/Q40),
#   A-STEMLEAK (named reaction / named drawn substrate / non-agent annotation / unasked
#   "-> P"), A-STEMFORM (pattern_key + length bound), A-DISTRACTOR (class SMARTS, stated
#   formula, element inventory + MCS, mechanism-consistent formula, near-isomers),
#   A-CONSIST (stem agents vs figure agents; stereo-count object), A-STEREODECL (author
#   SMILES vs declared descriptors), A-ITEMRULE (LONGEST_KEY / MIDDLE_VALUE_KEY hard,
#   suspended only by MEASURED PYQ rate), A-SHAPEMIX (floors AND caps), A-TEMPLATE,
#   A-REVIEW (independent review record mandatory, final phase), A-QUALITYSTATUS
#   (UNRESOLVED items -> certificate.uncertified_items, NOT CERTIFIED), A-READINESS
#   (DEGRADED list, advisory — OD-1) and A-PYQBENCH (INFO bench card). OD-10: HARD only
#   on a paper whose qindex_cert.producer_release >= 2026.11.03; older papers AMBER.
#   Certificate schema 2 (uncertified_items, certified); A-CERT accepts a NOT CERTIFIED
#   paper as a WARN. Nothing here stops a run (OD-1 / OD-9).
# v2.34 — 2026-11-02 — GAP-2026-11-02-QUESTION-AND-FIGURE-FIDELITY (paired with
#   figural_core v5.89, corpus_io v1.17, blueprint_core v1.29, analyse_engine v1.1,
#   figure_types v1.1, Framework_MockTestCreate v5.89). (1) G1: an AMBER figure finding is a
#   WARN line (it was a FAIL, which made S13-4c stop the run in contradiction of Q8b
#   "ALWAYS complete"); VOID_ITEM is "repair through the ladder", never "drop". (2) New
#   gates A-FIGMARK, A-FIGOVERPRINT(+LEGACY), A-FIGBONDORDER(+LEGACY), A-FIGLABELRASTER
#   (figural_core v5.89), A-OPTKEEP (option label bound to its picture by w:keepNext),
#   A-CONTENTLEVEL (difficulty decision record), A-FIGFORMAT (ask-type mix, advisory),
#   A-DIFFSRC (difficulty schedule recomputed from its provenance), A-CERT (item-sweep
#   certificate). (3) --phase precommit + --item-findings + --write-certificate: the
#   S13-2F pre-commit item sweep; --certificate: S13-4c confirms the docx is the one
#   certified. (4) G3: A-FIGTYPE-KIND looks up every q{N}_problem_{k} panel.
# v2.33 — 2026-11-01 — GAP-2026-11-01 final review (same release; paired with final_assembly
#   v1.10, MockTestCreate v5.88). (1) LAW F2 stamp: a figure record carrying record_schema
#   (commit_registry v1.10) is CURRENT — a legacy annotation on it is a FAIL, never a skip;
#   'legacy_unlabelled' (E15 resume) is a WARN, disclosed. (2) options_only questions: the
#   option objects are audited against the label (was WARN 'NOT AUDITED' → S13-4c tripwire).
#   (3) auditor twin of V4: REACTION needs '>>', STRUCTURE must not. (4) A-FIGPROFILE prints
#   a reason for every text_disclosed fallback subtopic and FAILs one that carries figures.
#   (5) --fig-manifest WINS over a registry entry (the live batch is audited) and reads only
#   this manifest's q<N>_*.figspec.json sidecars. +10 fixtures (49o–49s).
# v2.32 — 2026-11-01 — GAP-2026-11-01-FIGURE-TYPE-COVERAGE-AND-RECORD-INTEGRITY (paired
#   with figure_types v1.0, blueprint_core v1.28, final_assembly v1.9, corpus_io v1.16,
#   paper_pipeline v5.40, Framework_MockTestCreate v5.88). A delivered scoped paper with
#   36 figural questions and NO figure record audited exit_0/SHIP: A-FIGPROFILE's
#   data-absent branch reported _ok('dormant') while the same file's engine-degraded
#   branch states the rule it broke ("not _ok — the gate DID NOT RUN"). And a registry
#   carrying 287 'reaction_scheme' labels over STRUCTURE objects passed A-FIGPROFILE,
#   because the gate compared a label the generator wrote about itself with the profile
#   and never with the object beside it. Three changes, every one evidence-first:
#   (1) EVIDENCE-AWARE DORMANCY (LAW F3.3): before A-FIGPROFILE or A-FIGSPECLABEL
#       reports dormant, the paper's own evidence is consulted — image-bearing question
#       blocks in the docx, the registry figural_qs set, axis1_paper[pid].FIGURAL. If
#       figures exist and the record is absent → _warn('... NOT AUDITED'), which forces
#       the F1 AMBER footer. _ok is reserved for a paper with no figures.
#   (2) A-FIGTYPE-KIND (LAW F2.1), new gate: for every figural question the recorded
#       object_type's registry row (figure_types) must admit the problem semantic
#       object's kind AND the FigureSpec class. A mismatch is a FAIL — a false record.
#       An UNREGISTERED type is a WARN naming it (not verifiable), never silence. The
#       verdict is delegated to bc.check_figural_conformance(records, …) with the
#       figure_types checkers INJECTED (thin core), so Step 7 and the auditor share
#       one rule. Three-layer guard as v2.12 (import / capability / call site).
#   (3) --fig-manifest PATH (edge case E19): on a batch run (--through-q) the paper is
#       not yet committed, so the figure record is read from the Step-7 sidecar and
#       A-FIGPROFILE / A-FIGTYPE-KIND run per batch, not only at S13-4c. Registry entry
#       wins when present. +14 fixtures, each tagged [v2.31-FAILS].
# v2.31 — 2026-10-09 — GAP-2026-10-09-PAPER-SIZE-SERIES-AGNOSTIC (paired with
#   final_assembly v1.8, Framework_MockTestCreate v5.86, Framework_MockTestExplain
#   v1.51.1). The registry is SHARED by every series (MOCK / SUBJ / TOPIC / SUBTOPIC)
#   and every paper size; four places assumed every registry paper had the size and
#   series of the paper under audit. (1) A-DGATE checked EVERY difficulty_gate record's
#   band sum and rework range against THIS paper's total_questions: the first 40-Q
#   scoped paper audited beside a mock with a DISCLOSED verdict (bands = 120) HARD
#   STOPPED at S13-2/S13-4c (measured, CSIR_NET_MATHEMATICAL_SCIENCES SUBJ:UNIT 1:01 vs
#   MOCK:M13). Each record is now checked against its own paper's size (session_log
#   questions_added → question_index length → same series: this blueprint → unknown:
#   size checks skipped and named). (2) A-DPROFILE compared the EXAM-LEVEL difficulty
#   profile (full sittings, exam sections) with a SCOPED blueprint's size and sections:
#   every scoped paper of an exam holding a profile FAILED from batch 1. A scoped paper
#   now certifies the profile on its own terms. (3) A-DUP always dropped the last
#   total_questions stems as "this paper" — true only after S13-4; on every batch run
#   and at S13-2 it hid the PREVIOUS paper's last stems (a whole mock at S13-2). Now a
#   not-yet-committed paper is compared with ALL stems; a committed one drops exactly
#   its own slice. (4) rc/di/figural manifests were read by `mock == N` on lists shared
#   by every series; now by THIS paper's paper_id (legacy no-paper_id entries =
#   MOCK:M<mock>). Also: a --profile path to an absent file (the profile is optional;
#   Step 7 passes the flag on every run) crashed the auditor with FileNotFoundError; it
#   now means "not supplied". (5) A-QINDEX FAILed the FINAL batch's whole-paper run (no
#   --through-q) of every paper of every exam, because S13-4 had not written the index
#   yet; a paper not yet in the commit ledgers is now dormant there (S13-4c still arms
#   it). No --mockN, or a registry without commit ledgers → every gate keeps its v2.30
#   behaviour. +32 fixtures; each one tagged [v2.30-FAILS] fails on v2.30.
# v2.30 — 2026-09-21 — GAP-2026-09-21-LINKED-PLACEMENT (paired with blueprint_core
#   Cluster SG, Framework_MockTestCreate v5.85, Framework_MockTestAnalyse v2.57.2,
#   final_assembly v1.7). NEW gates A-BLOCK / A-BLOCK-STIMULUS / A-BLOCK-ORDER: a
#   question SET (RC passage, cloze paragraph, DI table) must be consecutive, match
#   the sets blueprint_core.sg_expected_groups recomputes from --stimulus-profile, carry
#   ONE shared stimulus of their own (not shared with another set or a single question;
#   a common instruction line is not mistaken for the stimulus) and ask numbered blanks
#   in increasing order (only the members that name a blank). Dormant on a LEGACY paper
#   (records carry no stimulus_group_id). Without --stimulus-profile the plan comparison
#   is dormant and the structural checks still run (Step 7's tripwire refuses a
#   'dormant' A-BLOCK on a set-placed paper). The plan is recomputed from the snapshot's
#   _paper.mock_entry when present (scoped papers), else --blueprint + --mockN. A-CLUSTER: (1) a
#   set-placed paper is measured by blueprint_core.sg_audit_placement — the planner's
#   own function; (2) RC-3 — linked_group_size is no longer filled from --rules, so a
#   phantom block can no longer hide a real adjacency the placer (manifest-only meta)
#   could not avoid. q->subtopic resolution moved verbatim into _q2s_sources, shared
#   by both gates. New flag --stimulus-profile. +13 fixtures, each failing on its
#   defect.
# v2.25 — 2026-08-30 — GAP-2026-08-30-FITTER-ASPECT (paired with figural_core v5.81,
#   Framework_MockTestCreate v5.81). gate_images printed verdict lines for 13 figure
#   gates and DROPPED the rest: G-FIGFIT / G-FIGCOLLIDE / G-FIGINK (v5.55/v5.57,
#   BLOCKING-class) and the five v5.80 colour-role gates were evaluated by
#   figural_core.audit_figure() and never reported — delivered Mock02 carried 16
#   G-FIGFIT + 4 G-FIGINK findings Step 8 never printed. Eleven explicit
#   _fig_verdict() lines added (roster 13 -> 24). The three SET-level gates
#   (G-FIGOPTUNIF / G-FIGOPTWINDOW / G-FIGOPTELEM) had vacuous verdicts — nothing
#   ever called them — and are now evaluated per question on the option set.
#   Fixtures 56b/56c fail on v2.24.
# v2.24 — 2026-08-29 — GAP-2026-08-29-DIFFICULTY-HARDER-PRESET + GAP-2026-08-29-
#   PROFILE-UNSCORED-QUESTIONS (paired with blueprint_core Cluster DP, Blueprint v1.58.0,
#   PYQExplain v2.20, MockDeliver v1.19.0). A-DPROFILE: difficulty_source.mode gains
#   'profile_harder' (the framework's +30% preset — never carries CONFIRM overrides, so
#   overrides_confirmed must be empty, as for 'profile'); a profile paper's q_total is
#   now its POSITION count and still must equal total_questions; NEW consistency checks
#   on the additive paper keys — q_scored == len(questions), unscored keys disjoint from
#   questions, every unscored position inside 1..total_questions, q_scored + len(unscored)
#   == q_total (all skipped on a pre-v2.24 paper that lacks the keys). +8 fixtures.
#   Nothing else changes.
# v2.23 — 2026-08-28 — GAP-2026-08-28-PLACEMENT-UNSPECIFIED (paired with
#   blueprint_core Cluster Q place_subtopics/min_possible_adjacent/audit_placement,
#   Framework_MockTestCreate v5.77 S3-12b). NEW GATE A-CLUSTER: R19/G-CLUSTER
#   promoted to the auditor exactly as G-QINDEX was promoted to A-QINDEX and for
#   the same reason — a spec-inline checklist item is session-executed and its
#   execution is unverifiable; MOCK:M02 shipped Q.1-Q.3 same-concept_group with a
#   clean gate report because G-CLUSTER was one of five checklist items with no
#   auditor equivalent. A-CLUSTER reads q->subtopic_id from --registry
#   question_index (else --key concept_map), concept_group/presentation_family/
#   linked_group_size from --manifest (else --rules per-subtopic blocks), and
#   FAILs when adjacent same-concept_group pairs exceed blueprint_core.
#   min_possible_adjacent() over the section's cg-aggregated allocation, or a
#   presentation_family run exceeds 3; WARN at run == 3 (R19(b) escape) and at
#   subject run > 3 (secondary objective, not an R19 rule); adjacency strictly
#   inside a linked-stimulus block is exempt; dormant-but-reported without a
#   subtopic source. PARTIAL-PAPER MODE (GAP-2026-08-28-AUDIT-PARTIAL-PAPER):
#   new --through-q N scopes A-COUNT/A-SEQ to 1..N, clips section expectations
#   (A-SECCOUNT reports 'x/y (partial)' for the section in progress; axis and
#   MSQ/NAT expectation gates skip sections not yet complete), and A-QINDEX/
#   A-DGATE report dormant (Final-Assembly gates) — so a healthy intermediate
#   batch prints RESULT: PASS and a FAIL means something, instead of six
#   structural FAILs training the operator to read red as normal.
#   MOCKN GUARD (GAP-2026-08-28-AUDIT-MOCKN-GUARD): options_by_q legacy-key
#   resolution no longer calls int(None) when --mockN is omitted; a docx audit
#   without --mockN prints a NOTE naming the gates that stay dormant.
#   Fixtures +11 (A-CLUSTER x7 incl. partial-mode source order, partial-mode x2, mockN-guard x1, key-source x1).
# v2.22 — 2026-08-27 — REPAIR-RETIRED-2026-08-27 (paired with paper_pipeline v5.76,
#   blueprint_core DIFFICULTY_GATE_MAX_REPAIR_ROUNDS 1 → 0). The four *Repair triggers
#   are RETIRED and the difficulty gate discloses instead of blocking. A-DGATE: the
#   legal mirror is PENDING/0 DORMANT/0 PASSED/0 DISCLOSED/0 plus the legacy repaired
#   pairs PASSED/1 DISCLOSED/1; status 'FAILED' is RETIRED and FAILS with the fleet-scan
#   remedy; a DISCLOSED/0 record carries bands (totals = total_questions) and a
#   non-empty in-range rework_qs; the snapshot checks (old 5) are DROPPED — the
#   snapshot fields are inert. Fixtures re-keyed (+3).
# v2.21 — 2026-08-27 — GAP-2026-08-27-DIFFICULTY-PROFILE (paired with blueprint_core Cluster
#   DP, Blueprint v1.57.0, PYQExplain v2.18). NEW gate A-DPROFILE: certifies the exam's
#   difficulty profile (--profile: engine contract, score→band re-check under current edges,
#   section map parity, excluded-vs-q_total) and blueprint.json difficulty_source (closed mode
#   set, chosen mixes sum to 100, by_section sums = paper counts). Dormant without inputs.
#   +14 fixtures. Nothing else changes.
# v2.20 — 2026-08-26 — GAP-2026-08-25-DIFFICULTY-GATE-WINDOWS follow-up (paired with
#   paper_pipeline v5.73). A-DGATE check 5 binds rework_stem_hashes to rework_qs ONLY
#   on a FAILED record (where §7A-R R3 consumes it). A PASSED/DISCLOSED record after the
#   repair round legitimately carries the round's snapshot beside a smaller or empty
#   remaining rework_qs (partial-success repair); v2.19 wrongly failed those, and would
#   have failed every retired-rule paper re-judged by TestExplain. +1 fixture (278).
# v2.19 — 2026-08-25 — GAP-2026-08-25-DIFFICULTY-GATE-ROUND-COUNTER (paired with
#   paper_pipeline v5.71 Cluster DG, final_assembly v5.58, MockTestExplain v1.44.0,
#   MockTestCreate v5.71, MockDeliver v1.14.0). NEW GATE A-DGATE: the
#   registry.difficulty_gate record was read by four steps and written by three
#   and audited by NOTHING — a TestCreateRepair session wrote repair_rounds_used=1
#   on a still-FAILED record and the corruption surfaced only when a later
#   preflight refused with the wrong remedy. A-DGATE certifies EVERY record in
#   --registry: (1) (status, repair_rounds_used) is one of the six legal pairs
#   (DG-INVARIANT: FAILED ⇒ 0); (2) DORMANT carries a recognised dormant_reason;
#   (3) FAILED/DISCLOSED carry bands whose totals sum to blueprint.total_questions
#   (when a blueprint is supplied); (4) FAILED carries a non-empty rework_qs
#   within 1..total; (5) rework_stem_hashes, when present on a FAILED record, keys exactly rework_qs and
#   baseline_stem_hashes, when present, covers them;
#   (6) a scoped paper_id is never PENDING (it is born DORMANT). Armed by
#   --registry alone (the S13-4c re-sweep supplies it); dormant-but-reported
#   otherwise. SELF-CONTAINED — the legal-state table is mirrored here, not
#   imported, so the per-exam copy has zero new deps; the self-test asserts the
#   mirror equals pp.DG_LEGAL_STATES when paper_pipeline is importable. Eight
#   fixtures, one per FAIL arm, so the mutation auditor kills every mutant.
# v2.18 — 2026-08-25 — GAP-2026-08-25-BLUEPRINT-PHASE1 DEF-06 (paired with
#   Framework_Blueprint v1.56.0 §8-5 Step 8A). --self-test now PROBES
#   `import blueprint_core` FIRST and ABORTS (exit 2, "SELF-TEST: ABORT") when the
#   engine is not importable, instead of silently registering fewer fixtures and
#   failing the two A-QINDEX obs fixtures (253/255 from an outputs directory vs
#   261/261 inside the clone — same bytes). A shrinking fixture count was the real
#   signal and nothing checked it; a degraded run is now impossible to mistake for
#   a gate failure. Audit behaviour (WARN-degrade on checks 8/9) is unchanged.
# v2.17 — 2026-08-24 — GAP-2026-08-24-MATH-RESIDUE-SHIPPED (paired with
#   Framework_MockTestCreate v5.70). NEW GATE A-SUBFLAT (FAIL) in the A-FRAC
#   family: flat ASCII subscripts (single-letter symbol + underscore — e_g, d_xy,
#   t_2g) and HALF-UNICODE subscripts (a Unicode subscript digit followed by a
#   LOWERCASE letter — t₂g, C₂v) anywhere in a question block (stem OR options)
#   are the flat dialect R-MATH-OMML bans; measured driver: IIT_JAM_CHEMISTRY M01
#   Q.12/Q.46 shipped 0-OMML flat-underscore orbital labels and every machine gate
#   passed, because no arm scanned for them. The lowercase-letter condition is the
#   false-positive guard: H₂O/N₂/CO₂ (subscript then UPPERCASE element or nothing)
#   stay legal plain Unicode. Scans the FULL block (options included — the M01
#   defect lived in all four options), unconditional like the caret arm (a
#   single-letter+underscore token has no legitimate prose reading; underline
#   blanks '____' never match — the lookahead requires alnum). Two self-test
#   fixtures: A-SUBFLAT-catch (planted flat + half-Unicode forms) and
#   A-SUBFLAT-clean (H₂O formula must pass).
# v2.16 — 2026-08-24 — GAP-2026-08-24-OPTIONS-BY-Q-SERIES-COLLISION (paired with
#   final_assembly v5.56). load_sources read registry.options_by_q[str(N)] — the
#   ordinal key that a scoped paper of the same ordinal overwrites. Now reads the
#   paper_id key first (the v5.56 authority) and falls back to str(N) for a
#   pre-v5.56 mock registry. Self-test fixture OBQ-PAPERID-KEY locks the order.
# v2.15 — 2026-08-21 — GAP-2026-08-21-DIFFICULTY-STICKER-LABELS. A-QINDEX gains
#   check 7 (STRUCTURAL FLOOR — the bottom difficulty band on an MSQ/NAT position is
#   provably-wrong data under the shared rubric's qtype floors; FAILs on every
#   registry, legacy included) and check 8 (OBS CONSISTENCY — label must equal
#   bc.verify_difficulty_obs of its own recorded derivation evidence; evidence-
#   bearing entries only, legacy entries skip, engine-unavailable degrades to WARN).
#   Measured driver: IIT_JAM_CHEMISTRY M01 — 14/60 labels agreed with the rubric,
#   4 'Easy' labels sat on MSQ/NAT positions, and every count-based gate passed.
# v2.14 — 2026-08-20 — GAP-2026-08-20-AUDITOR-OPTN-DIAGNOSIS (run-report F4). A-OPTN
# run without --registry on a NAT-bearing paper still FAILS (ND6: no contract, no
# certificate) but now SAYS so — 'NOT ASSESSABLE without the option contract … re-run
# with --registry --blueprint --rules --manifest --mockN' — instead of the plain
# 'wrong count: Q41:0 …' that was indistinguishable from a defective paper. Verdict
# LEVEL unchanged; only the diagnosis. Fixtures 3b.
# v2.6 — adds the S5-1A COMPLETION GATE (--audit-state): after Part A, validates
# the Phase-2 audit_state ledger (C1-C7) and the on-disk evidence artefacts each
# stamp names, so a skipped/collapsed Phase 2 fails LOUDLY instead of shipping.
# The self-test is FIXTURE-BASED (MANDATE A / P1): a constant-print stub is not a
# valid auditor.
#
# Dependencies: python-docx + Python stdlib ONLY.
#
# Usage:
#   python3 [ExamCode]_mock_test_audit.py PAPER.docx \
#       --blueprint BP.json --rules RULES.md --manifest MAN.json \
#       --registry REG.json --mockN N [--final] [--audit-state STATE.json]
#   python3 [ExamCode]_mock_test_audit.py --self-test
#
# Exit code: 0 if no FAIL AND (when --audit-state) COMPLETION-GATE PASS, else 1.
# WARNs name a MECHANICAL remedy or declare dormancy (v2.22.0 SELF-ADJUDICATION:
# no gate may instruct a human to look at something and decide) and do not change the
# exit code; the caller's certification gate (spec §12-2) decides whether a fixable
# WARN blocks delivery.
# ============================================================================
import sys, os, re, json, hashlib, zipfile, argparse, tempfile, unicodedata, glob
import io, zlib, struct, random          # v2.13 — stdlib PNG fixtures (D4); no PIL needed
import ast                               # v2.24.0 — SELF-ADJUDICATION scans
import copy                              # v2.35 — _qq_cm overlay
                                         # EMITTED message literals, not raw lines
import inspect                           # v2.21.9 — the CLEAN-SHAPE MATRIX (5g)
                                         # DISCOVERS gates instead of listing them
from pathlib import Path
from collections import Counter, defaultdict

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.document import Document as _DocClass
from docx.shared import Inches          # v2.21.9 — shape fixtures run before the
                                        # local import that used to own this name

# ---- OOXML namespaces ------------------------------------------------------
W  = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M  = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
A  = 'http://schemas.openxmlformats.org/drawingml/2006/main'
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
def W_(t):  return f'{{{W}}}{t}'
def M_(t):  return f'{{{M}}}{t}'

# ---- v2.6 constants (MANDATE A / S5-1A) ------------------------------------
AUTH_GATE_FLOOR   = 84    # P1: the self-test must exercise >= this many fixtures.
                          # RATCHET ONLY (never lowered). 35 -> 84 with the v2.26
                          # style twins (GAP-2026-08-29 §6.5.6): A-STYLE x6,
                          # A-PYQDIST x5, A-ITEM x4, wiring/CLI x4.
EVIDENCE_MIN_BYTES = 100  # S5-1A C6: a montage evidence file must be a real raster.

# ---- result accumulator ----------------------------------------------------
RESULTS = []   # list of (level, code, message)
def _ok(c, m):   RESULTS.append(('OK',   c, m))
def _warn(c, m): RESULTS.append(('WARN', c, m))
def _fail(c, m): RESULTS.append(('FAIL', c, m))
def _reset():
    RESULTS.clear()
    ITEM_FINDINGS.clear()
    AMBER_ITEM_FINDINGS.clear()   # v2.43
    UNCERTIFIED_ITEMS.clear()     # v2.35
    DISCLOSED_ITEMS.clear()       # v2.39
    ESCALATED_ITEMS.clear()       # v2.44


_FIGRECORD_STRUCT = re.compile(r'struct|reaction|scheme|molecule|chair|newman|fischer|haworth|sawhorse|conform|projection', re.I)


def gate_figrecord(src):
    """A-FIGRECORD (GAP-2026-11-14-BATCH-COMPLETE B-05; the Layer-2 twin of Create S4-11 G-FIGRECORD) — on a paper
    produced under BATCH-COMPLETE (any key_votes / review record with rule 'BC1'), every ORGANIC question that places a
    STRUCTURE picture (fig_manifest object_type, else its figure files) carries its figure_dicts record (file + smiles
    per structure) — without it the blind read-back and the figure proof are dormant for that picture. Older papers:
    dormant (their verdicts are unchanged)."""
    cm = _qq_cm(src)
    if not any(isinstance(e, dict) and (((e.get('key_votes') or {}).get('rule') == 'BC1')
                                        or ((e.get('review') or {}).get('rule') == 'BC1')
                                        or ((e.get('bv') or {}).get('rule') == 'BC1')) for e in cm.values()):
        _ok('A-FIGRECORD', 'dormant — paper not produced under BATCH-COMPLETE (release 2026.11.16).')
        return
    fm = src.get('fig_manifest_sidecar') if isinstance(src.get('fig_manifest_sidecar'), dict) else {}
    fq = fm.get('questions') if isinstance(fm.get('questions'), dict) else {}
    _ot_all = src.get('figural_object_types') if isinstance(src.get('figural_object_types'), dict) else {}
    n, bad = 0, []
    for q, e in cm.items():
        if not isinstance(e, dict) or e.get('organic') is not True:
            continue
        _ot = str(((fq.get(str(q)) or {}) if isinstance(fq.get(str(q)), dict) else {}).get('object_type') or
                  _ot_all.get(str(q)) or e.get('object_type') or '')
        pics = list(e.get('figure_files') or [])
        if not pics or (_ot and not _FIGRECORD_STRUCT.search(_ot)):
            continue
        n += 1
        fds = [f for f in (e.get('figure_dicts') or []) if isinstance(f, dict) and f.get('file') and f.get('smiles')]
        if not fds:
            bad.append(f'Q{q}')
            _item('A-FIGRECORD', q, f'A-FIGRECORD: Q{q} places a structure picture without its figure_dicts record '
                                    f'(file, smiles, stereo_mode, answer_depends_on_stereo) — record it (S0-OP-8)',
                  'VOID_ITEM')
    if bad:
        _fail('A-FIGRECORD', 'structure picture(s) without a figure_dicts record: ' + _flist(bad)
              + ' — record each when it is rendered (Create S4-7 STEP A / S4-11 G-FIGRECORD).')
    elif n:
        _ok('A-FIGRECORD', f'{n} organic structure question(s) carry their figure records.')
    else:
        _ok('A-FIGRECORD', 'no organic structure picture on this paper.')


# v2.34 (GAP-2026-11-02 G1) — ITEM-QUALITY findings, one record per question, for
# the S13-2F pre-commit sweep: [{'gate', 'q', 'finding', 'severity'}]. These gates
# read only the docx, its FigureSpec sidecars, the concept_map/key and the
# difficulty profile — never the registry — so they are deterministic on identical
# inputs and a certificate over them is meaningful.
ITEM_FINDINGS = []
# v2.43 (GAP-2026-11-15-RUN-ANALYSIS D3): AMBER per-question findings of the figure gates and the option-distinctness
# reviewer warning, written beside item_findings (key 'amber_findings') so Create S4-7 STEP A2 can send them back to
# the author BEFORE any reviewer is paid. They stay AMBER here (never a FAIL, never an exit code).
AMBER_ITEM_FINDINGS = []


def _amber_item(gate, q, finding):
    AMBER_ITEM_FINDINGS.append({'gate': gate, 'q': (str(q) if q is not None else None), 'finding': str(finding),
                                'severity': 'AMBER'})
UNCERTIFIED_ITEMS = set()   # v2.35 (OD-9): items whose findings survived R5; filled by gate_qualitystatus
DISCLOSED_ITEMS = set()     # v2.39 (OD-2026-11-09): exhausted-chain items delivered with an AMBER disclosure
ESCALATED_ITEMS = set()     # v2.44: the subset of DISCLOSED_ITEMS stamped ESCALATED (LAW-BC-8) — certificate disposition
ITEM_GATE_IDS = ('A-FIGLABEL', 'A-FIGLABELPX', 'A-FIGLABELRASTER', 'A-FIGCOLLIDE', 'A-ORGPROOF',
                 'A-FIGOVERPRINT', 'A-FIGBONDORDER', 'A-FIGMARK', 'A-FIGFIT',
                 'A-FIGINK', 'A-FIGOPTUNIF', 'A-FIGOPTWINDOW', 'A-FIGMONO',
                 'A-FIGOPTELEM', 'A-FIGSCALE', 'A-FIGDPI', 'A-FIGDEGEN',
                 'A-OPTKEEP', 'A-CONTENTLEVEL',
                 # v2.35 — GAP-2026-11-03 quality item gates (ladder entry per bc.LADDER_ENTRY_RUNG)
                 'A-OPTDISTINCT', 'A-MEDIAREUSE', 'A-ENTITYLEAK', 'A-STEMLEAK', 'A-STEMFORM',
                 'A-DISTRACTOR', 'A-CONSIST', 'A-STEREODECL', 'A-ITEMRULE', 'A-REVIEW',
                 'A-SHAPEMIX', 'A-TEMPLATE',
                 # v2.41 (GAP-2026-11-11) Cluster NF item gates
                 'A-ALLOC', 'A-OPTPART', 'A-INTRADUP', 'A-KEYLEAK', 'A-STEMFIG',
                 # v2.42 (GAP-2026-11-14-BATCH-COMPLETE B-05) the Layer-2 twin of G-FIGRECORD
                 'A-FIGRECORD')


def _item(gate, q, finding, severity='VOID_ITEM'):
    ITEM_FINDINGS.append({'gate': gate, 'q': (str(q) if q is not None else None),
                          'finding': str(finding), 'severity': severity})

# ---- block model -----------------------------------------------------------
QNUM_RE = re.compile(r'^\s*Q\.?\s*(\d+)\b')

class Block:
    __slots__ = ('qnum', 'items', 'paras', 'tables', 'images')
    def __init__(self, qnum):
        self.qnum = qnum
        self.items = []       # ordered ('p',Paragraph) / ('t',Table)
        self.paras = []       # Paragraph objects in this block
        self.tables = []      # Table objects in this block
        # v2.13 (GAP-2026-08-01-FIGSPEC-TRANSPORT D1): POPULATED by
        # attach_block_images() — one dict per inline image in this block, in
        # document order:
        #   {'name': docPr/@name, 'rid': r:embed, 'descr': docPr/@descr,
        #    'part': media part basename, 'path': extracted PNG path|None}
        # It was declared '# reserved' from v1.0 and never appended to anywhere,
        # so the twelve v2.11 figure-conformance gates iterated an always-empty
        # list and printed "0 figure(s) conform." on every paper in every exam.
        self.images = []


def iter_block_items(doc):
    """Yield Paragraph and Table objects in true document order."""
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn('w:p'):
            yield ('p', Paragraph(child, doc))
        elif child.tag == qn('w:tbl'):
            yield ('t', Table(child, doc))


def para_text(p):
    """Readable text of a paragraph, merging normal text (w:t) and math (m:t)
    in document order so a math-bearing or pure-OMML stem is never seen empty."""
    out = []
    for node in p._element.iter():
        if node.tag == W_('t') or node.tag == M_('t'):
            out.append(node.text or '')
    return ''.join(out)


def para_images(p):
    """Return [(docPr_name, blip_rEmbed)] for inline images in this paragraph."""
    imgs = []
    el = p._element
    names = el.findall(f'.//{{{WP}}}docPr')
    blips = el.findall(f'.//{{{A}}}blip')
    embeds = [b.get(qn('r:embed')) for b in blips]
    for i, emb in enumerate(embeds):
        nm = names[i].get('name') if i < len(names) else None
        imgs.append((nm, emb))
    return imgs


def para_images_ext(p):
    """v2.13 — the STRUCTURED form of para_images(): one dict per inline image,
    carrying its docPr name, its r:embed rid and its docPr alt text (@descr).

    Walks each <w:drawing> as a UNIT and reads that drawing's own docPr + blip,
    rather than zipping two flat document-order lists as para_images() does. The
    zip is correct while every drawing has exactly one docPr and one blip, but a
    paragraph mixing an inline drawing with an anchored one, or a blip carrying
    a <a:blip r:link> alternate, misaligns it. A-FIGALT reads @descr, so a
    misalignment here would attribute one figure's alt text to another.

    para_images() is left BYTE-UNCHANGED: it is read at six call sites that need
    only presence/naming, and its behaviour is fixture-locked.
    """
    out = []
    for dr in p._element.findall(f'.//{W_("drawing")}'):
        nm = dr.find(f'.//{{{WP}}}docPr')
        bl = dr.find(f'.//{{{A}}}blip')
        if bl is None:
            continue
        out.append({'name': (nm.get('name') if nm is not None else None) or '',
                    'descr': (nm.get('descr') if nm is not None else None) or '',
                    'rid': bl.get(qn('r:embed'))})
    return out


def block_image_paras(b):
    """Every paragraph of a block that can carry an inline image, INCLUDING the
    paragraphs inside its tables. Figural options are placed one-per-paragraph
    (S10-8), but a DI chart or a figure/option fusion table puts drawings inside
    table cells, and a block-level paras scan would miss those entirely."""
    seen = set()
    for p in b.paras:
        if id(p._element) not in seen:
            seen.add(id(p._element)); yield p
    for t in b.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if id(p._element) not in seen:
                        seen.add(id(p._element)); yield p


def extract_media(docx_path, media_map):
    """v2.13 — extract every referenced media part to a temp dir and return
    {rid: absolute path}. The thirteen figure-conformance gates are arithmetic
    over the saved PNG, so they need a real file on disk; a docx part is a ZIP
    member and PIL cannot open it in place.

    NEVER raises (RA-9 / CLAUDE.md): an unreadable archive degrades to an empty
    map, which the caller reports as a coverage WARN. A figure gate must never
    be the reason a run dies — that is the exact defect class v2.12 closed.
    """
    paths = {}
    try:
        d = tempfile.mkdtemp(prefix='auditmedia_')
        with zipfile.ZipFile(docx_path) as z:
            names = set(z.namelist())
            for rid, base in media_map.items():
                for cand in (f'word/media/{base}', f'media/{base}'):
                    if cand in names:
                        dst = os.path.join(d, f'{rid}_{base}')
                        with open(dst, 'wb') as fh:
                            fh.write(z.read(cand))
                        paths[rid] = dst
                        break
    except Exception:
        return paths
    return paths


def attach_block_images(blocks, media_map, media_paths):
    """v2.13 (D1) — fill Block.images. Returns (declared, resolved): how many
    inline images the paper physically carries, and how many of those have a
    usable PNG on disk. The two are reported separately because 'no figures'
    and 'figures I could not open' are opposite facts, and printing OK for the
    second is the vacuous-pass defect this release exists to close."""
    declared = resolved = 0
    for b in blocks:
        for p in block_image_paras(b):
            for im in para_images_ext(p):
                rid = im.get('rid')
                pth = media_paths.get(rid)
                declared += 1
                if pth:
                    resolved += 1
                b.images.append({'name': im.get('name') or '',
                                 'rid': rid,
                                 'descr': im.get('descr') or '',
                                 'part': media_map.get(rid, ''),
                                 'path': pth})
    return declared, resolved


def resolve_figure_spec(img, specs):
    """v2.13 (D2) — find this image's FigureSpec in the registry-borne map.

    Step 7 stamps every drawing with its canonical name at S10-8
    (_name_last_drawing -> 'q{N}_problem.png' / 'q{N}_opt{i}.png'), and
    write_spec_sidecar() names the sidecar after the same PNG, so the docPr name
    IS the key. Fall back to the extension-stripped form and to the media part
    name so a re-emitted or renamed drawing (CP-IMGNAME) still resolves.

    An unresolved lookup returns {} — which fc.is_legacy() reads as pre-v5.33
    output and EC-V18 then treats leniently. That is the CORRECT default: an
    absent spec must degrade, never fabricate a verdict.
    """
    if not specs:
        return {}
    for k in (img.get('name'), img.get('part')):
        if not k:
            continue
        if k in specs:
            return specs[k] or {}
        stem = os.path.splitext(k)[0]
        if stem in specs:
            return specs[stem] or {}
        if (stem + '.png') in specs:
            return specs[stem + '.png'] or {}
    return {}


# ============================================================================
# D7 — A FINDINGS LIST MAY NEVER TRUNCATE SILENTLY (v2.17)
#
# WHY. Gates printed `_flist(x)`. On a real 60-Q paper
# A-FIGCOMP had 27 findings and printed 12 — 15 vanished with no trace. Worse,
# `sorted()` is LEXICOGRAPHIC on 'Q1'/'Q10'/'Q3', so the printed set looked
# arbitrary (Q3 after Q28) and a reviewer reasonably concluded the gate was
# non-deterministic and filed it as unreproducible. It was neither: it was
# under-reporting, in numeric-blind order.
#
# A finding that exists and is not shown is the same false-clean this corpus has
# now hit six times. Every list therefore states its TOTAL, marks suppression
# explicitly, and sorts Q-numbers as NUMBERS.
# ============================================================================
FINDING_LIST_CAP = 12


def _qsort_key(x):
    """Numeric-aware sort so Q3 precedes Q10 and a truncated head is the LOWEST
    Q-numbers, not a lexicographic accident."""
    t = str(x)
    m = re.search(r'\d+', t)
    return (0, int(m.group()), t) if m else (1, 0, t)


def _flist(items, cap=FINDING_LIST_CAP, sep=' '):
    """Render a findings list. NEVER silently truncates: suppression is named and
    the total is always printed, so a reader can tell 'this is all of them' from
    'this is the first twelve of twenty-seven'."""
    if isinstance(items, str):
        items = [items]
    u = sorted({str(i) for i in items}, key=_qsort_key)
    head = sep.join(u[:cap])
    if len(u) > cap:
        return f'{head}{sep}... [+{len(u) - cap} MORE NOT SHOWN; {len(u)} TOTAL]'
    return head


def _fcount(items):
    """The honest count for a message prefix."""
    return len({str(i) for i in (items or [])})


# ============================================================================
# D1 — MANDATE 0's FIRST MACHINE CHECK (v2.18)
#
# MANDATE 0 declares itself absolute and had NO gate of any kind. S5-1A C1-C7
# assert ledger completeness and evidence existence; S14-2 scans output FILENAMES
# for banned substrings. Nothing ever inspected what Claude actually WROTE. A
# violation was therefore structurally invisible to every check in the framework —
# which is exactly how one occurred: a structure-inspection script printed p.text
# while building a block index and surfaced ~6 questions into the transcript.
#
# This does not police the transcript (it cannot see it). It polices the PATTERN
# rule 2 forbids: printing a content-bearing expression from operator code. Static,
# cheap, and it makes the difference between "printing p.text is a violation" being
# prose and being enforced.
# ============================================================================
_M0_CONTENT_EXPR = re.compile(
    r'print\s*\(.*?\b('
    r'p\.text|para_text\s*\(|\.stem\b|stem_text|opt_text|option_text|'
    r'\.opts\b|passage|cell\.text|\.runs\b'
    r')', re.S)


def mandate0_scan(code_text):
    """True if this source line/snippet PRINTS question content (MANDATE 0 rule 2).
    Counting is fine — `print(len(b.images))` and `print(f'Q{n}: {len(opts)}')` are
    correct and must not trip; printing the text itself is the violation."""
    for m in _M0_CONTENT_EXPR.finditer(code_text or ''):
        seg = code_text[m.start():m.end()]
        if re.search(r'\blen\s*\(\s*$', seg[:seg.rfind(m.group(1))] or ''):
            continue
        if re.search(r'len\s*\(\s*[^)]*' + re.escape(m.group(1).rstrip('(')), seg):
            continue
        if '__name__' in code_text:
            continue
        return True
    return False


def parse_blocks(doc):
    """Split the document body into per-question blocks. Items before the first
    Q.<n> are the title/instruction block (returned separately)."""
    blocks, title_items = [], []
    cur = None
    for kind, obj in iter_block_items(doc):
        if kind == 'p':
            mobj = QNUM_RE.match(para_text(obj))
            if mobj:
                cur = Block(int(mobj.group(1)))
                blocks.append(cur)
        if cur is None:
            title_items.append((kind, obj))
            continue
        cur.items.append((kind, obj))
        if kind == 'p':
            cur.paras.append(obj)
        else:
            cur.tables.append(obj)
    return title_items, blocks


# ---- source-file parsing (exam-agnostic) -----------------------------------
def cat_c(rules_txt, key, default=None):
    mobj = re.search(rf'^[ \t]*{re.escape(key)}[ \t]*[:=][ \t]*(.+?)[ \t]*$',
                     rules_txt, re.M | re.I)
    return mobj.group(1).strip() if mobj else default


# ── v2.31 PAPER IDENTITY HELPERS (GAP-2026-10-09-PAPER-SIZE-SERIES-AGNOSTIC) ─────
# The registry is SHARED by every series (MOCK / SUBJ / TOPIC / SUBTOPIC), and papers
# of different series have different sizes (a 120-Q mock beside a 40-Q unit test, a
# 25-Q topic test, a 10-Q subtopic drill). Four gates assumed every registry paper was
# the size and series of the paper under audit. These helpers name the paper under
# audit and any registry entry's paper WITHOUT importing paper_pipeline (the per-exam
# copy stays self-contained); _ac_prefix / _ac_number mirror pp.paper_prefix /
# pp.paper_number exactly, degraded to None instead of raising.
def _ac_prefix(pid):
    """Series of a paper_id: MOCK:M07 -> 'MOCK'; SUBJ:Physics:03 -> 'SUBJ:Physics'."""
    if not pid or not isinstance(pid, str):
        return None
    if pid.startswith('MOCK:M'):
        return 'MOCK'
    return pid.rsplit(':', 1)[0] if ':' in pid else None


def _ac_number(pid):
    """Paper number of a paper_id within its series; None when unparseable."""
    if not pid or not isinstance(pid, str):
        return None
    try:
        if pid.startswith('MOCK:M'):
            return int(pid[len('MOCK:M'):])
        return int(pid.rsplit(':', 1)[1]) if ':' in pid else None
    except ValueError:
        return None


def _ac_entry_pid(e):
    """paper_id of a registry ledger / manifest entry. A LEGACY entry (no paper_id)
    is MOCK:M<mock> — the convention A-QINDEX and final_assembly already use."""
    if not isinstance(e, dict):
        return None
    if e.get('paper_id'):
        return e['paper_id']
    try:
        return f"MOCK:M{int(e.get('mock')):02d}"
    except (TypeError, ValueError):
        return None


def _this_paper_id(src):
    """The paper this run certifies: blueprint.mocks[N].paper_id, else MOCK:M<N>
    (A-QINDEX's rule). None when no paper number is known (--mockN absent): every
    caller then keeps its pre-v2.31 behaviour unchanged."""
    N = src.get('_mockN')
    if N is None:
        N = src.get('mock_n')
    if N is None:
        return None
    try:
        N = int(N)
    except (TypeError, ValueError):
        return None
    _tp = next((mk for mk in ((src.get('blueprint') or {}).get('mocks') or [])
                if isinstance(mk, dict) and mk.get('mock') == N), None)
    return (_tp or {}).get('paper_id') or f"MOCK:M{N:02d}"


def _pick_paper_entry(entries, pid, N):
    """THIS paper's entry in an rc/di/figural manifest list (v2.31). An entry that
    names its paper_id wins; a legacy entry (no paper_id) is accepted only as
    MOCK:M<mock>. Pre-v2.31 this was `mock == N` on a list shared by every series,
    so a scoped paper read the mock's manifest (or the mock read the scoped one) —
    whichever was listed first. pid None (no --mockN) → the pre-v2.31 rule."""
    entries = [x for x in (entries or []) if isinstance(x, dict)]
    if pid is None:
        return next((x for x in entries if x.get('mock') == N), None)
    hit = next((x for x in entries if x.get('paper_id') == pid), None)
    if hit is not None:
        return hit
    hit = next((x for x in entries if not x.get('paper_id') and _ac_entry_pid(x) == pid), None)
    if hit is None and _ac_prefix(pid) == 'MOCK' and _ac_number(pid) is None:
        # a MOCK paper whose id does not parse (a renamed id such as MOCK:M01-CORRECTED):
        # its legacy entry can only be found by the ordinal — the v2.30 rule, MOCK only
        hit = next((x for x in entries if not x.get('paper_id') and x.get('mock') == N), None)
    return hit


def _paper_committed(reg, pid):
    """v2.31 — has paper `pid` been committed (S13-4) into this registry? True / False
    from the commit ledgers (papers_completed, session_log, legacy mocks_completed for
    the MOCK series); None when pid is unknown or the registry carries none of those
    ledgers at all (a bare / pre-ledger registry) — callers then keep their v2.30 rule."""
    reg = reg if isinstance(reg, dict) else {}
    if pid is None or not any(isinstance(reg.get(k), list)
                              for k in ('papers_completed', 'session_log', 'mocks_completed')):
        return None
    if pid in (reg.get('papers_completed') or []):
        return True
    if any(_ac_entry_pid(e) == pid for e in (reg.get('session_log') or [])):
        return True
    _n = _ac_number(pid)
    if _ac_prefix(pid) != 'MOCK' or _n is None:
        return False
    for _m in (reg.get('mocks_completed') or []):
        try:
            if int(_m) == _n:
                return True
        except (TypeError, ValueError):
            continue
    return False


def load_sources(args):
    src = {}
    src['blueprint'] = json.load(open(args.blueprint, encoding='utf-8')) if args.blueprint else {}
    src['registry']  = json.load(open(args.registry,  encoding='utf-8')) if args.registry  else {}
    src['manifest']  = json.load(open(args.manifest,  encoding='utf-8')) if args.manifest  else {}
    src['rules_txt'] = open(args.rules, encoding='utf-8').read() if args.rules else ''
    # v2.35 — subtopic sig_fig sensitivity (A-OPTDISTINCT numeric identity): read from the
    # blueprint subtopic_list / manifest entries that declare `sig_fig_sensitive`; no
    # producer writes it today, so this is {} (0.5 == 1/2) until one does — documented.
    _sf = {}
    for _e in ((src['blueprint'].get('subtopic_list') or []) if isinstance(src['blueprint'], dict) else []):
        if isinstance(_e, dict) and _e.get('subtopic_id') and _e.get('sig_fig_sensitive') is not None:
            _sf[str(_e['subtopic_id'])] = bool(_e['sig_fig_sensitive'])
    for _k, _e in (src['manifest'].items() if isinstance(src['manifest'], dict) else []):
        if isinstance(_e, dict) and _e.get('sig_fig_sensitive') is not None:
            _sf[str(_e.get('subtopic_id') or _k)] = bool(_e['sig_fig_sensitive'])
    src['subtopic_sig_fig'] = _sf
    # v2.31: the difficulty profile is OPTIONAL (written by PYQExplain S7A-6; absent on
    # an exam that has not run it), yet Step 7 passes --profile on EVERY run. A path to
    # an absent file crashed the whole auditor with FileNotFoundError; it now means
    # "not supplied" (A-DPROFILE reports dormant and says so) — the stimulus-profile rule.
    _pf = getattr(args, 'profile', None)
    src['profile']   = json.load(open(_pf, encoding='utf-8')) if _pf and os.path.exists(_pf) else {}
    src['profile_path_absent'] = bool(_pf) and not os.path.exists(_pf)
    src['style_profile'] = (json.load(open(args.style_profile, encoding='utf-8'))
                            if getattr(args, 'style_profile', None) else None)
    src['pyq_index'] = (json.load(open(args.pyq_index, encoding='utf-8'))
                        if getattr(args, 'pyq_index', None) else None)
    # v2.30 (GAP-2026-09-21-LINKED-PLACEMENT): the stimulus profile A-BLOCK recomputes
    # the planned question sets from. Absent file path = not supplied (None).
    src['stimulus_profile'] = (json.load(open(args.stimulus_profile, encoding='utf-8'))
                               if getattr(args, 'stimulus_profile', None)
                               and os.path.exists(args.stimulus_profile) else None)
    bp = src['blueprint']
    src['total_questions'] = bp.get('total_questions')
    src['sections'] = bp.get('sections', [])
    # v2.24 (GAP-2026-08-06-AXIS1) — the Axis-1/Axis-3 budgets. Present since blueprint
    # v1.23 and, until this release, read by NOTHING: not by Step 7, not by any gate.
    # Two real papers shipped at 26 and 30 figures against a budget of 4 and were
    # certified clean, because no gate had ever been asked to count.
    src['axis_schedule'] = bp.get('axis_schedule', {}) or {}
    # figural_reducible per subtopic — an irreducible question (its OPTIONS are images)
    # is granted a figure even over budget, so the expectation rises with it instead of
    # a finding being raised. Read from section_rules; absent ⇒ every subtopic reducible,
    # which is the STRICTER reading and therefore the safe default for an auditor.
    src['figural_reducible'] = {}
    for _m in re.finditer(r'subtopic_id:\s*(\S+)((?:(?!subtopic_id:).)*?)'
                          r'figural_reducible:\s*(true|false)',
                          src.get('rules_txt') or '', re.DOTALL | re.I):
        src['figural_reducible'][_m.group(1)] = (_m.group(3).lower() == 'true')
    rt = src['rules_txt']
    src['language']      = (cat_c(rt, 'language', 'english') or 'english').lower()
    src['options_count'] = int(cat_c(rt, 'options_count', '4'))
    src['opt_label_fmt'] = cat_c(rt, 'option_label_format', '1/2/3/4')
    src['font_family']   = cat_c(rt, 'font_family', 'Calibri')
    # OMML-required subtopics present at all?
    src['omml_required_present'] = bool(re.search(r'OMML_required\s*[:=]\s*(true|yes|1)',
                                                  rt, re.I))
    # mock-scoped maps from registry
    N = args.mockN
    reg = src['registry']
    # v2.31: matched by THIS paper's paper_id (legacy no-paper_id entries = MOCK:M<mock>),
    # never by the bare ordinal — the manifest lists are shared by every series.
    _cur_pid = _this_paper_id({'blueprint': bp, '_mockN': N})
    rc  = _pick_paper_entry(reg.get('rc_manifests', []), _cur_pid, N)
    src['passage_linked'] = set(rc.get('passage_linked', [])) if rc else set()
    src['cloze_linked']   = set(rc.get('cloze_linked', []))   if rc else set()
    fig = _pick_paper_entry(reg.get('figural_manifests', []), _cur_pid, N)
    src['figural_qs'] = set(int(q) for q in fig.get('figural_qs', [])) if fig else set()
    # v2.45 (release 2026.11.24, FG-2/FG-3): the paper's figure plan travels in its manifest record — the target per
    # section and every recorded shortfall (capacity); a slot that settled without its figure carries fig_short
    src['figure_plan'] = fig.get('plan') if fig and isinstance(fig.get('plan'), dict) else None
    # v2.24.1 — PRESENCE, NOT EMPTINESS. "no figural manifest for this mock" and "a
    # manifest saying zero figures" are OPPOSITE FACTS, and an empty set represents both.
    # A-AXIS1 must not read a missing record as a paper with no figures: that turns an
    # unknown into a hard shortfall FAIL. Same distinction gate_images already draws
    # between `declared` and `resolved`.
    src['figural_manifest_present'] = fig is not None
    src['rc_manifest_present'] = rc is not None
    # v2.28 — WHICH mock this is, so gate_axis1 can read THIS paper's target out of the
    # rotating axis1_target_series. Without it the series is inert in production: the
    # fixture passed while the gate silently kept using the flat mean, which is the
    # "well-fixtured but unwired" shape audit_callgraph exists to catch on the engine
    # side and nothing catches on the loader side.
    src['mock_n'] = N
    _mf = src.get('manifest')
    src['unkeyed_questions_by_class'] = ((_mf or {}).get('unkeyed_questions_by_class')
                                         if isinstance(_mf, dict) else {}) or {}
    # v2.25 (GAP-2026-08-06-DI) — the DI producer record. Closes the last hole in
    # A-AXIS1: DI was the one budgeted stimulus class with no trace anywhere, so it
    # could only ever be reported UNESTABLISHED. It cannot be recovered from the docx —
    # G-MATCH-TABLE mandates a real Word table for every MATCH question, so on a real
    # paper (IIT_JAM_BIOTECHNOLOGY 15-Feb-2026) table-presence finds 3 candidates where
    # exactly 1 is DI. Only the generator knows which it built; Step 7 v5.42 records it.
    _di = _pick_paper_entry(reg.get('di_manifests', []), _cur_pid, N)
    src['di_qs'] = set(int(q) for q in _di.get('di_qs', [])) if _di else set()
    src['di_manifest_present'] = _di is not None
    # v2.10 (GAP-2026-07-26-003 D2): A-FIGPROFILE needs the object_type Step 7 v5.31
    # recorded per figural question, plus that question's subtopic_id. Both travel in
    # the registry figural_manifest, which Step 8 DOES receive — unlike the answer_key
    # sidecar (S0-1), so no concept_map is required. A pre-v5.31 registry simply has
    # neither key and the gate goes dormant.
    src['figural_object_types'] = (fig.get('object_types') or {}) if fig else {}
    src['figural_subtopics'] = (fig.get('subtopic_ids') or {}) if fig else {}
    # v2.32 — the semantic objects beside the labels (A-FIGTYPE-KIND reads both).
    src['figural_semantic_objects'] = (fig.get('semantic_objects') or {}) if fig else {}
    src['figural_record_integrity'] = (fig.get('record_integrity') or {}) if fig else {}
    # v2.33 — the LAW F2 stamp (final_assembly v1.10). An UNSTAMPED entry is a legacy
    # record and its record_integrity annotations are honoured; a STAMPED entry is a
    # current record, and an annotation on it other than 'legacy_unlabelled' (E15
    # resume) is itself a defect A-FIGTYPE-KIND must FAIL, never skip.
    src['figural_record_schema'] = (fig.get('record_schema') or None) if fig else None
    # v2.32 (E19) — --fig-manifest: the Step-7 sidecar for THIS batch. v2.33: the sidecar
    # is the LIVE state of the paper being authored, so when it is passed it WINS over a
    # registry entry (a re-generated paper must be audited on what was just drawn, not on
    # a stale commit); the override is printed once.
    src['fig_manifest_sidecar'] = None
    if getattr(args, 'fig_manifest', None):
        try:
            _fm = json.load(open(args.fig_manifest, encoding='utf-8'))
        except (OSError, ValueError) as _e:
            _fm = None
            print(f'[note] --fig-manifest {args.fig_manifest}: not readable ({_e}); ignored.')
        if isinstance(_fm, dict) and isinstance(_fm.get('questions'), dict):
            src['fig_manifest_sidecar'] = _fm
            if fig is not None:
                print(f'[note] --fig-manifest overrides the committed figure record for '
                      f'{_cur_pid or N} (v2.33: the live batch state is audited).')
            if True:
                _qs = _fm['questions']
                src['figural_object_types'] = {str(q): v.get('object_type') for q, v in _qs.items()
                                               if isinstance(v, dict) and v.get('object_type')}
                src['figural_subtopics'] = {str(q): v.get('subtopic_id') for q, v in _qs.items()
                                            if isinstance(v, dict) and v.get('subtopic_id')}
                src['figural_semantic_objects'] = {str(q): v.get('semantic_objects') or []
                                                   for q, v in _qs.items() if isinstance(v, dict)}
                src['figural_record_integrity'] = {str(q): v.get('record_integrity') for q, v in _qs.items()
                                                   if isinstance(v, dict) and v.get('record_integrity')}
                src['figural_record_schema'] = 'sidecar'      # live record: never a legacy skip
                # v2.33: the sidecar IS the paper's figural set (a stale registry entry for
                # the same paper_id must not drive A-FIGCOMP / A-AXIS1 / figure_evidence)
                src['figural_qs'] = set(int(q) for q in _qs if str(q).isdigit())
                # figure_specs sidecars beside the manifest (write_spec_sidecar names them
                # after the PNG) — the registry channel is absent before S13-4. v2.33: only
                # the sidecars of THIS manifest's questions are read (q<N>_*.figspec.json),
                # so a leftover q7 sidecar from an earlier paper in the same directory can
                # never be attributed to this paper's Q7-less record.
                _fsd = os.path.dirname(os.path.abspath(args.fig_manifest))
                _fs = {}
                for _qn in sorted(str(q) for q in _qs):
                    for _p in sorted(glob.glob(os.path.join(_fsd, f'q{_qn}_*.figspec.json'))):
                        try:
                            _fs[os.path.basename(_p)[:-len('.figspec.json')] + '.png'] = \
                                json.load(open(_p, encoding='utf-8'))
                        except (OSError, ValueError):
                            pass
                src['_figure_specs_from_sidecar'] = _fs
    # v2.13 (GAP-2026-08-01-FIGSPEC-TRANSPORT D2): the FigureSpec sidecars, keyed
    # by canonical PNG name. figural_core.write_spec_sidecar() drops these beside
    # each PNG in the STEP-7 session's working dir; that dir is internal and is
    # never delivered (S0-1), so without a transport channel Step 8 saw spec=={}
    # on every figure and EC-V18 downgraded every BLOCKING verdict on output that
    # was not, in fact, legacy. The registry is the sanctioned channel — exactly
    # the precedent object_types/subtopic_ids set at v5.31. Absent key => {} =>
    # every figure reads as legacy, which is the correct pre-v5.34 behaviour.
    src['figure_specs'] = (fig.get('figure_specs') or {}) if fig else {}
    if src.get('fig_manifest_sidecar') is not None:
        src['figure_specs'] = src.get('_figure_specs_from_sidecar') or {}   # v2.33: sidecar wins
    # v2.4: section_rules full text for image_role lookups in gate_images
    src['section_rules_text'] = rt   # already loaded at src['rules_txt']
    # v2.4: concept_map — Step 8 does NOT receive the answer_key sidecar (S0-1),
    # so concept_map is unavailable by default. If the answer_key is available
    # (e.g., passed via --key), load it; otherwise empty dict (gate_images falls
    # back to default image_role='stem_and_options' per subtopic).
    src['concept_map'] = {}
    src['answers'] = {}
    # v2.17 TIER A — the dossier feeds the SAME consumer path --key has fed since
    # v2.4. Nothing downstream changes shape; what changes is that the path is
    # finally supplied in normal operation instead of being permanently empty.
    src['dossier'] = None
    src['dossier_why'] = 'not supplied'
    if getattr(args, 'dossier', None):
        try:
            # v2.20 — PASS THE EXAM CODE. load_dossier() has accepted an `exam`
            # argument since v2.17 and the call site never supplied it, so ONE
            # THIRD OF THE DECLARED IDENTITY TRIPLE (exam_code / mock / paper_md5)
            # was never checked in production: a dossier from another exam was
            # ACCEPTED. paper_md5 made it unreachable in practice — a different
            # exam's paper cannot share this paper's hash — but a documented
            # binding that never executes is the same dead-parameter class this
            # corpus keeps finding, and defence in depth is worth nothing if one
            # of the layers is not wired. blueprint.exam_code is the authority
            # (P2 already asserts it equals the trigger, RS-5).
            _qs, _man = load_dossier(args.dossier, docx_path=args.docx,
                                     exam=(bp.get('exam_code') or None),
                                     mockN=getattr(args, 'mockN', None))
            src['dossier'] = _qs
            src['dossier_manifest'] = _man
            # Adopt Tier-A facts. answers stays EMPTY: the dossier carries no
            # judgment, and A-DOSSIER cross-checks every fact against the paper.
            src['concept_map'] = {q: dict(e) for q, e in _qs.items()}
        except DossierError as e:
            src['dossier_why'] = str(e)
    if getattr(args, 'key', None) and Path(args.key).exists():
        _key_data = json.load(open(args.key, encoding='utf-8'))
        src['concept_map'] = _key_data.get('concept_map', {})
        src['rpar_from_key'] = True                    # v2.48: A-RENDER-PARITY reads the sidecar record (N-12)
        src['answers'] = _key_data.get('answers', {})
        src['nf_disclosed'] = _key_data.get('nf_disclosed', {}) if isinstance(_key_data.get('nf_disclosed'), dict) else {}  # v2.41
        # GAP-2026-11-04 B5/B6: the paper's S3-2e quality_readiness record reaches the
        # PER-BATCH audit too (no registry entry exists before S13-4) — from the sidecar if
        # it carries one, else from the sibling batch_state the Create session keeps beside
        # it ([ExamCode]_M[N]_answer_key.json -> [ExamCode]_M[N]_batch_state.json).
        if C_ESCALATION_WORDING:                       # v2.52 C2: the batch pre-review record (sibling batch_state)
            _bs_c2 = str(args.key).replace('_answer_key.json', '_batch_state.json')
            if _bs_c2 != str(args.key) and Path(_bs_c2).exists():
                try:
                    src['prereview_seen'] = prereview_seen_from_state(json.load(open(_bs_c2, encoding='utf-8')) or {})
                except (OSError, ValueError):
                    pass
        _rd_k = _key_data.get('quality_readiness')
        if not isinstance(_rd_k, dict):
            _bs_p = str(args.key).replace('_answer_key.json', '_batch_state.json')
            if _bs_p != str(args.key) and Path(_bs_p).exists():
                try:
                    _rd_k = (json.load(open(_bs_p, encoding='utf-8')) or {}).get('quality_readiness')
                except (OSError, ValueError):
                    _rd_k = None
        if isinstance(_rd_k, dict):
            src['quality_readiness'] = _rd_k
        # v2.44 (GAP-2026-11-17-CERT-DISCLOSED-CONTRACT G4): the release that PRODUCED this paper — Create S3-14 /
        # S3-16 write it once (never on resume) into the sidecar and batch_state. Read for producer detection only.
        _pr_k = _key_data.get('producer_release')
        if not _pr_k:
            _bs_p2 = str(args.key).replace('_answer_key.json', '_batch_state.json')
            if _bs_p2 != str(args.key) and Path(_bs_p2).exists():
                try:
                    _pr_k = (json.load(open(_bs_p2, encoding='utf-8')) or {}).get('producer_release')
                except (OSError, ValueError):
                    _pr_k = None
        if _pr_k:
            src['producer_release'] = str(_pr_k)
        # v2.46 (GAP-2026-11-21 C-E10): the paper's frozen Phase 1 plan and slot map, for A-TYPESET (absent = dormant)
        _bs_p3 = str(args.key).replace('_answer_key.json', '_batch_state.json')
        if _bs_p3 != str(args.key) and Path(_bs_p3).exists():
            try:
                _bs3 = json.load(open(_bs_p3, encoding='utf-8')) or {}
            except (OSError, ValueError):
                _bs3 = {}
            if isinstance(_bs3, dict) and isinstance(_bs3.get('math_typeset'), dict):
                src['math_typeset'] = _bs3['math_typeset']
                src['subtopic_by_qnum'] = _bs3.get('subtopic_by_qnum') if isinstance(
                    _bs3.get('subtopic_by_qnum'), dict) else {}

    # v1.2 — MSQ re-derivation (INDEPENDENT of any Step-7 self-report). Dormant when the
    # blueprint declares no multi subtopics (every value below is empty/zero ⇒ the MSQ
    # gates pass vacuously and behave exactly as v1.1).
    src['multi_present'] = bool(bp.get('multi_present', bp.get('msq_present', False)))  # Phase-0 back-compat
    multi_ids = {s.get('subtopic_id') for s in bp.get('subtopic_list', [])
                 if s.get('answer_cardinality', s.get('answer_mode')) == 'multi'}
    src['multi_subtopic_ids'] = multi_ids
    # expected count of multi-mode questions per section, from THIS mock's allocations.
    mock_entry = next((m for m in bp.get('mocks', []) if m.get('mock') == N), None)

    # v2.9 POSITION-BASED QUESTION TYPE (GAP-2026-07-22-001 §6 FIX, mirrors Step 7 v5.30
    # and Step 11 v1.7 dual-mode pattern):
    # For question-type sections (IIT JAM: Section A=MCQ, B=MSQ, C=NAT), per-subtopic
    # answer_cardinality/answer_type is unreliable — multi_ids/nat_ids from subtopic_list
    # would be empty or incomplete because no single subtopic has majority MSQ/NAT
    # observations. The marking_scheme is authoritative: if it defines >1 distinct
    # question_type, derive expected MSQ/NAT counts from Q-position ranges directly.
    #
    # MODE SELECTION (identical to Step 7/Step 11):
    #   > 1 distinct question_type in marking_scheme → POSITION-BASED
    #   0 or 1 distinct type → SUBTOPIC-BASED (unchanged behavior)
    #
    # For POSITION-BASED mode:
    #   expected_multi_by_section = count of Qs in each section whose marking_scheme says MSQ
    #   expected_nat_by_section = count of Qs in each section whose marking_scheme says NAT
    #   multi_subtopic_ids = ALL subtopics that appear in MSQ ranges (for Part B checks)
    #   nat_subtopic_ids = ALL subtopics that appear in NAT ranges (for A-FIGCOMP stem_only)
    #
    # Backward compatible: 0 or 1 distinct type → exact pre-v2.9 behavior. Covers all
    # existing exams (SSC CGL, MPPSC, etc.) and legacy blueprints with no marking_scheme.
    _bp_ms = bp.get('marking_scheme', [])
    _audit_distinct_q_types = {ms.get('question_type') for ms in _bp_ms
                               if ms.get('question_type')}
    _audit_position_based = len(_audit_distinct_q_types) > 1

    def _audit_type_for_q(qnum):
        """Return question_type for a given Q number from marking_scheme."""
        for ms in _bp_ms:
            qr = ms.get('q_range', [0, 0])
            if qr[0] <= qnum <= qr[1]:
                return ms.get('question_type', 'MCQ')
        return 'MCQ'

    exp = {}
    if _audit_position_based and mock_entry:
        # POSITION-BASED: expected counts from marking_scheme Q-ranges per section
        for sec in mock_entry.get('sections', []):
            sec_name = sec.get('section_name')
            qr = sec.get('q_range', [0, 0])
            msq_count = sum(1 for q in range(qr[0], qr[1] + 1)
                            if _audit_type_for_q(q) == 'MSQ')
            if msq_count:
                exp[sec_name] = msq_count
        # Augment multi_subtopic_ids: for position-based exams, ANY subtopic in an MSQ
        # range is effectively MSQ — add all subtopics allocated to MSQ sections.
        for sec in mock_entry.get('sections', []):
            qr = sec.get('q_range', [0, 0])
            if any(_audit_type_for_q(q) == 'MSQ' for q in range(qr[0], qr[1] + 1)):
                for sa in sec.get('subtopic_allocations', []):
                    sid = sa.get('subtopic_id')
                    if sid:
                        multi_ids.add(sid)
        src['multi_subtopic_ids'] = multi_ids
    elif mock_entry and multi_ids:
        # SUBTOPIC-BASED: unchanged pre-v2.9 behavior
        for sec in mock_entry.get('sections', []):
            c = sum(sa.get('q_count', 0) for sa in sec.get('subtopic_allocations', [])
                    if sa.get('subtopic_id') in multi_ids)
            if c:
                exp[sec.get('section_name')] = c
    src['expected_multi_by_section'] = exp
    # MSQ config (section_rules / blueprint) — read where needed, never from a sidecar.
    mc = bp.get('msq_contract', {})
    src['msq_k_mode'] = mc.get('msq_k_mode', 'variable')
    src['msq_k']      = mc.get('msq_k', None)
    src['msq_allow_aota'] = bool(re.search(r'^\s*msq_allow_aota\s*:\s*true\s*$', rt, re.I | re.M))
    # select-instruction phrases: exam's own (section_rules msq_instruction[_hi]) + universal.
    phrases = []
    for m in re.finditer(r'^\s*msq_instruction(?:_hi)?\s*:\s*(.+?)\s*$', rt, re.I | re.M):
        phrases.append(m.group(1).strip().strip('()'))
    src['msq_instruction_phrases'] = phrases + [
        'one or more', 'may be correct', 'select two', 'select three',
        'select all that apply', 'एक या अधिक']

    # v1.4 — NAT re-derivation (INDEPENDENT of any Step-7 self-report). Dormant when the
    # blueprint declares no numerical subtopics (every value below empty/zero ⇒ the NAT
    # gates pass vacuously and behave exactly as v1.3).
    src['nat_present'] = bool(bp.get('nat_present', False))
    nat_ids = {s.get('subtopic_id') for s in bp.get('subtopic_list', [])
               if s.get('answer_type', 'option') == 'numerical'}
    src['nat_subtopic_ids'] = nat_ids
    # expected count of numerical questions per section, from THIS mock's allocations.
    nexp = {}
    if _audit_position_based and mock_entry:
        # POSITION-BASED: expected NAT counts from marking_scheme Q-ranges per section
        for sec in mock_entry.get('sections', []):
            sec_name = sec.get('section_name')
            qr = sec.get('q_range', [0, 0])
            nat_count = sum(1 for q in range(qr[0], qr[1] + 1)
                            if _audit_type_for_q(q) == 'NAT')
            if nat_count:
                nexp[sec_name] = nat_count
        # Augment nat_subtopic_ids: for position-based exams, ANY subtopic in a NAT
        # range is effectively NAT — add all subtopics allocated to NAT sections.
        # This ensures A-FIGCOMP correctly treats figural NAT Qs as stem_only (line ~4505).
        for sec in mock_entry.get('sections', []):
            qr = sec.get('q_range', [0, 0])
            if any(_audit_type_for_q(q) == 'NAT' for q in range(qr[0], qr[1] + 1)):
                for sa in sec.get('subtopic_allocations', []):
                    sid = sa.get('subtopic_id')
                    if sid:
                        nat_ids.add(sid)
        src['nat_subtopic_ids'] = nat_ids
    elif mock_entry and nat_ids:
        # SUBTOPIC-BASED: unchanged pre-v2.9 behavior
        for sec in mock_entry.get('sections', []):
            c = sum(sa.get('q_count', 0) for sa in sec.get('subtopic_allocations', [])
                    if sa.get('subtopic_id') in nat_ids)
            if c:
                nexp[sec.get('section_name')] = c
    src['expected_nat_by_section'] = nexp
    # v1.4 (ND6): per-question EXPECTED option count from the registry (Step-7 delivery
    # contract, NOT a self-audit sidecar). 0 marks a NAT question. Used to SKIP the option
    # gates for NAT Qs; A-NAT-NOOPT then independently verifies each claimed-NAT Q truly
    # renders 0 options (and A-OPTN still fires if a claimed-MCQ Q renders 0) — so a
    # mislabelled options_by_q cannot let a defect through either direction. {} ⇒ inert.
    # v2.16: paper_id key is the authority (final_assembly v5.56); str(N) is the
    # legacy MOCK-series key and is consulted only when the paper_id key is absent.
    _obq_all = reg.get('options_by_q', {}) if isinstance(reg.get('options_by_q'), dict) else {}
    # v2.23 (GAP-2026-08-28-AUDIT-MOCKN-GUARD): N is None whenever --mockN is
    # omitted (the flag has no default and is not required); int(None) here was
    # a live TypeError that killed the whole audit instead of one lookup.
    _obq_pid = (mock_entry or {}).get('paper_id') or \
               (f"MOCK:M{int(N):02d}" if N is not None else None)
    _obq_sel = _obq_all.get(_obq_pid) if _obq_pid else None
    if _obq_sel is None and N is not None:
        _obq_sel = _obq_all.get(str(N), {})
    src['options_by_q'] = {str(k): v for k, v in (_obq_sel or {}).items()}
    # NAT config (blueprint nat_contract) — read where needed, never from a sidecar.
    nc = bp.get('nat_contract', {})
    src['nat_answer_type'] = nc.get('nat_answer_type', 'real')
    src['nat_tolerance']   = nc.get('nat_tolerance', '0')
    # numerical-entry instruction phrases: exam's own (section_rules nat_instruction[_hi]) + universal.
    nphrases = []
    for m in re.finditer(r'^\s*nat_instruction(?:_hi)?\s*:\s*(.+?)\s*$', rt, re.I | re.M):
        nphrases.append(m.group(1).strip().strip('()'))
    src['nat_instruction_phrases'] = nphrases + [
        'numerical value', 'enter your answer', 'enter the value', 'numerical answer',
        'संख्यात्मक मान']
    # figural stem-cue keywords: exam's own (section_rules figural_cue_keywords) if
    # declared, else a universal default set. RA-9: these are never hardcoded in the gate.
    fcue_m = re.search(r'^\s*figural_cue_keywords\s*[:=]\s*(.+?)\s*$', rt, re.I | re.M)
    if fcue_m:
        src['figural_cue_keywords'] = [k.strip().lower() for k in fcue_m.group(1).split(',')]
    # else: gate_images falls back to a built-in default list (see gate_images)
    # escape-reference phrases: if the whole phrase appears in a stem, it references
    # the escape option the phrase implies. Read from section_rules (RA-9);
    # gate_optref falls back to English defaults when absent.
    eref_m = re.search(r'^\s*escape_reference_phrases\s*[:=]\s*(.+?)\s*$', rt, re.I | re.M)
    if eref_m:
        src['escape_reference_phrases'] = [t.strip() for t in eref_m.group(1).split(',')]
    # figure-reference prose phrases (A-FIGTEXT-PROSE): exam's own, read from
    # section_rules. RA-9 — the gate previously HARDCODED an English pattern with
    # reasoning-exam shape nouns (triangles/squares/circles). On a non-English paper
    # it matched NOTHING and the gate printed a clean OK, so the detector was
    # silently vacuous for every non-English exam in the estate while reporting
    # conformance. v2.21.8.
    fref_m = re.search(r'^\s*figure_reference_phrases\s*[:=]\s*(.+?)\s*$', rt, re.I | re.M)
    if fref_m:
        src['figure_reference_phrases'] = [t.strip() for t in fref_m.group(1).split(',')
                                           if t.strip()]
    # stimulus detection cues: exam's own (section_rules stimulus_cue_patterns) if
    # declared; gate_stimorphan merges them with the built-in English cues. RA-9.
    scue_m = re.search(r'^\s*stimulus_cue_patterns\s*[:=]\s*(.+?)\s*$', rt, re.I | re.M)
    if scue_m:
        src['stimulus_cue_patterns'] = [c.strip() for c in scue_m.group(1).split(',')]
    # mock title keyword: exam's own (section_rules mock_title_keyword) if declared,
    # else default 'mock'. RA-9: gate_header reads from src.
    src['mock_title_keyword'] = cat_c(rt, 'mock_title_keyword', 'mock')
    # v2.7: paper_header_block opt-in (gate_header / A-HEADER dormancy). Default OFF — no
    # current section_rules declares it, so the pre-Q.1 body-block ban is absolute.
    src['paper_header_block'] = str(cat_c(rt, 'paper_header_block', '')).strip().lower() \
        in ('true', '1', 'yes', 'on')
    # ── v2.23 PARTIAL-PAPER MODE (GAP-2026-08-28-AUDIT-PARTIAL-PAPER) ──────
    # --through-q N: the cumulative docx is complete through Q.N. Scope every
    # structural expectation to 1..N HERE, once, so every gate downstream
    # measures against the partial truth instead of each inventing a scope:
    #   * total_questions -> min(total, N)  (A-COUNT / A-SEQ)
    #   * sections: clipped to 1..N; a section cut mid-range carries
    #     '_partial': True (A-SECCOUNT prints 'x/y (partial)'; _axis_sections
    #     and the MSQ/NAT expectation maps skip it — a per-paper budget cannot
    #     be graded against a section that is not finished); sections entirely
    #     beyond N are dropped and NAMED via src['through_q_dropped'].
    #   * expected_multi/nat_by_section: kept only for sections fully within
    #     1..N (position-based exams re-clip exactly by marking_scheme range).
    # A-QINDEX and A-DGATE read src['through_q'] and report dormant — they are
    # Final-Assembly gates (question_index is written at S13-4).
    _thq = getattr(args, 'through_q', None)
    src['through_q'] = _thq
    src['through_q_dropped'] = []
    if _thq:
        if isinstance(src.get('total_questions'), int):
            src['total_questions'] = min(src['total_questions'], _thq)
        else:
            src['total_questions'] = _thq
        _clip = []
        _complete = set()
        for _s in (src.get('sections') or []):
            try:
                _lo, _hi = int(_s['q_range'][0]), int(_s['q_range'][1])
            except (KeyError, TypeError, ValueError, IndexError):
                _clip.append(_s)
                continue
            _nm = _s.get('name') or _s.get('section_name')
            if _lo > _thq:
                src['through_q_dropped'].append(str(_nm))
                continue
            if _hi <= _thq:
                _complete.add(_nm)
                _clip.append(_s)
                continue
            _s2 = dict(_s)
            _s2['q_range'] = [_lo, _thq]
            _s2['total_qs'] = _thq - _lo + 1
            _s2['_partial'] = True
            _s2['_full_total_qs'] = _s.get('total_qs', _hi - _lo + 1)
            _clip.append(_s2)
        src['sections'] = _clip
        for _k in ('expected_multi_by_section', 'expected_nat_by_section'):
            _m = src.get(_k) or {}
            src[_k] = {sec: n for sec, n in _m.items() if sec in _complete}

    return src


def option_label_family(fmt):
    first = (fmt or '1/2/3/4').split('/')[0].strip().strip('()').strip('.').strip(')')
    if first.isdigit():                         return 'num'
    if re.fullmatch(r'[ivxIVX]+', first):       return 'roman'
    if len(first) == 1 and first.isalpha():     return 'alpha'
    return 'num'

# v2.21.7 — OPT_RE RETIRED with option_paras(); see the note above _label_paras.
# bare-or-full option label (figural options are a bare '1.' label paragraph
# followed by an image paragraph; text options are 'label. text').
OPT_LABEL_RE = re.compile(r'^\s*\(?\s*([0-9]+|[A-Za-z]|[ivxIVX]+)\s*\)?\s*[.)](\s|$)')

# v2.21.7 — option_paras() RETIRED. It was the last wrapper around OPT_RE, and
# both of its remaining consumers (gate_optref, gate_qnfirst) have been moved onto
# _label_paras()/OPT_LABEL_RE. Keeping a second option predicate alive with no
# caller is drift waiting for an author: the next person needing "the options of a
# block" would have found two helpers and picked one. There is now exactly ONE
# option-label predicate in this file (S5-2 "ONE STRUCTURAL QUESTION, ONE ANSWER"),
# so the divergence class that produced GAP-2026-08-02 is structurally impossible
# rather than merely absent. validate_framework_md.py CHECK AN still guards the
# reintroduction of a second one.


def block_stem_text(block):
    """All non-option paragraph text in the block, with the leading 'Q.<n>'
    token stripped. In the Step-7 format the stem lives ON the Q.<n> line
    (e.g. 'Q.74  Study the following table ...'), so the Q.<n> paragraph must
    be INCLUDED (prefix removed), not excluded."""
    parts = []
    for p in block.paras:
        t = para_text(p)
        if OPT_LABEL_RE.match(t):
            continue
        t = QNUM_RE.sub('', t, count=1).strip()
        if t:
            parts.append(t)
    return ' '.join(parts)


# ============================================================================
# GATES
# ============================================================================
STIMULUS_CUES = re.compile(
    r'\b(the passage|the table|the graph|the chart|the given data|the following '
    r'(table|passage|graph|chart|bar|pie|line|data)|blank\s*\(|according to the '
    r'passage|read the (passage|following passage))\b', re.I)
CROSSREF_RE = re.compile(r'Q\.?\s*\d+\s*(and|to|&|–|-)\s*Q?\.?\s*\d+', re.I)
UNDERLINE_REF = re.compile(r'\bunderlin(e|ed)\b', re.I)
FAKE_UNDERLINE = re.compile(r'\(\s*underlin(e|ed)[^)]*:', re.I)
ESCAPE_TOKENS_DEFAULT = [
    r'no error', r'no improvement', r'none of (these|the above|them)',
    r'all of the above', r'both .+ and ', r'neither .+ nor ']
MATH_TOKEN_NAME = re.compile(r'_(e\d+|eqn|expr|frac|math)\b', re.I)
CANON_IMG_NAME = re.compile(r'^q\d+_(problem|opt\d+|stim)', re.I)
ASCII_CARET = re.compile(r'[A-Za-z0-9]\s*\^\s*[0-9A-Za-z]')
SLASH_FRAC  = re.compile(r'(?<![A-Za-z0-9])\d+\s*/\s*\d+(?![A-Za-z0-9])')
# v2.17 (GAP-2026-08-24-MATH-RESIDUE-SHIPPED) — A-SUBFLAT signals. FLAT_SUB is the
# single-letter-symbol underscore form (e_g, d_xy, t_2g; lookbehind excludes
# word_word, lookahead excludes '____' blanks). UNI_SUB_RUN is the half-Unicode
# form: subscript digit + LOWERCASE letter (t₂g, C₂v); H₂O/N₂ (uppercase or
# nothing after the subscript) deliberately never match — legal per Step 7
# S10-4 rule 2.
FLAT_SUB    = re.compile(r'(?<![A-Za-z0-9_])[A-Za-z]_(?=[A-Za-z0-9{(])')
UNI_SUB_RUN = re.compile(r'[\u2080-\u2089][a-z]')


def gate_structure(blocks, src):
    tq = src['total_questions']
    _part = ' [partial: through Q.%d]' % src['through_q'] \
        if src.get('through_q') else ''
    nums = [b.qnum for b in blocks]
    if tq is not None:
        (_ok if len(blocks) == tq else _fail)(
            'A-COUNT', f'{len(blocks)} question blocks (expected {tq}).{_part}')
        expected = set(range(1, tq + 1))
        got = set(nums)
        if got == expected:
            _ok('A-SEQ', f'Q-numbers complete 1..{tq}.{_part}')
        else:
            miss = sorted(expected - got); extra = sorted(got - expected)
            _fail('A-SEQ', f'missing={_flist(miss)} extra={_flist(extra)}.')
    else:
        _warn('A-COUNT', 'blueprint.total_questions absent; count check skipped.')
    if nums == sorted(nums) and len(nums) == len(set(nums)):
        _ok('A-MONO', 'Q-numbers strictly increasing.')
    else:
        _fail('A-MONO', 'Q-numbers not strictly increasing in document order.')


def gate_seccount(blocks, src):
    secs = src['sections']
    if not secs:
        _warn('A-SECCOUNT', 'blueprint.sections absent; section-count check skipped.')
        return
    nums = set(b.qnum for b in blocks)
    bad = []
    for s in secs:
        lo, hi = s['q_range']
        cnt = sum(1 for q in nums if lo <= q <= hi)
        if cnt != s.get('total_qs', hi - lo + 1):
            _tag = ' (partial)' if s.get('_partial') else ''
            bad.append(f"{s.get('name','?')}:{cnt}/{s.get('total_qs', hi-lo+1)}{_tag}")
    _pnote = ''
    if src.get('through_q'):
        _pp = [f"{s.get('name','?')}: "
               f"{sum(1 for q in nums if s['q_range'][0] <= q <= s['q_range'][1])}"
               f"/{s.get('_full_total_qs', s.get('total_qs'))} (partial)"
               for s in secs if s.get('_partial')]
        _dropped = src.get('through_q_dropped') or []
        _pnote = (' ' + '; '.join(_pp) if _pp else '') + \
                 ('; not yet reached: ' + ', '.join(_dropped) if _dropped else '')
    (_ok if not bad else _fail)('A-SECCOUNT',
        ('section counts match q_ranges.' + _pnote) if not bad
        else 'mismatch ' + '; '.join(bad) + _pnote)


def _label_paras(block):
    """All option-label paragraphs in the block (bare '1.' or full '1. text'),
    in document order, as (token, full_text, text_after_label)."""
    out = []
    for p in block.paras:
        t = para_text(p)
        if QNUM_RE.match(t):
            continue
        m = OPT_LABEL_RE.match(t)
        if m:
            out.append((m.group(1), t, t[m.end():].strip()))
    return out


def _fam_of(l):
    if l.isdigit():
        return 'num'
    if re.fullmatch(r'[ivxIVX]+', l):
        return 'roman'
    return 'alpha'


def _idx_of(l, fam):
    if l.isdigit():
        return int(l)
    if fam == 'roman':
        seq = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']
        return seq.index(l.lower()) + 1 if l.lower() in seq else 0
    return ord(l.lower()) - ord('a') + 1


def gate_options(blocks, src):
    oc = src['options_count']; fam = option_label_family(src['opt_label_fmt'])
    obq = src.get('options_by_q', {})   # v1.4: per-Q expected option count (0 = NAT)
    bad_n, bad_lab, bad_ord, bad_uni = [], [], [], []
    for b in blocks:
        # v1.4 NAT: a numerical question expects 0 options — the option gates (A-OPTN/
        # A-OPTLABEL/A-OPTORDER/A-OPTUNIQUE) DO NOT APPLY to it. Skip when the registry
        # marks it 0-option; A-NAT-NOOPT separately verifies it truly renders no options.
        if str(b.qnum) in obq and obq[str(b.qnum)] == 0:
            continue
        labs = _label_paras(b)
        # Options are the TRAILING oc label-paragraphs (Step-7 puts the option
        # block last). A stray earlier label (e.g. an enumerated passage point
        # '1. ...') is ignored, so it never inflates the count; a genuinely short
        # option set (< oc labels) still FAILs.
        if len(labs) < oc:
            bad_n.append(f'Q{b.qnum}:{len(labs)}')
            continue
        opt_labs = labs[-oc:]
        tokens = [x[0] for x in opt_labs]
        texts  = [x[2].casefold() for x in opt_labs]
        if any(_fam_of(t) != fam for t in tokens):
            bad_lab.append(f'Q{b.qnum}')
        idxs = [_idx_of(t, fam) for t in tokens]
        # v2.21.3 — ANCHORED AT 1, not merely consecutive. The S5-2 catalogue row
        # for this gate has always read "options appear in document order
        # 1..OPTIONS_COUNT", but the check was `range(idxs[0], idxs[0] + oc)`,
        # which accepts ANY consecutive run: a block labelled 2,3,4,5 passed
        # A-OPTORDER *and* A-OPTLABEL and certified clean. That is not cosmetic.
        # A-KINT derives the key as an int in 1..OPTIONS_COUNT, so on such a paper
        # key "option 1" refers to an option that DOES NOT EXIST and keys 2..oc
        # each point one place off — every answer for that question is wrong on
        # the delivered paper. _idx_of() normalises all three families to 1-based
        # (num 1.., alpha a=1.., roman i=1..), so anchoring at 1 is family-agnostic
        # and no legitimate option_label_format starts anywhere else.
        if idxs != list(range(1, oc + 1)):
            bad_ord.append(f'Q{b.qnum}')
        # text-uniqueness applies only when options are TEXT (figural options are
        # bare labels followed by images → empty text → uniqueness checked in §7).
        nonempty = [x for x in texts if x]
        if len(nonempty) == oc and len(set(nonempty)) != oc:
            bad_uni.append(f'Q{b.qnum}')
    # v2.14 (GAP-2026-08-20-AUDITOR-OPTN-DIAGNOSIS, run-report F4). Without
    # --registry there is no options_by_q, so NAT questions are NOT skipped and
    # this gate FAILS on every one of them. That FAIL is DELIBERATE (ND6: a run
    # that cannot see the option contract must not certify a NAT paper) and it
    # stays a FAIL — but it was indistinguishable from a defective paper: an
    # operator spot-checking a clean 60-question paper saw "A-OPTN FAIL: Q41..Q60
    # wrong count" and nothing else. The verdict now SAYS which case it is.
    # Only a ZERO-option Q is ambiguous without the contract (NAT renders 0;
    # a short MCQ renders some). A paper with no zero-option Qs keeps the plain
    # 'wrong count' verdict — it is short options, contract or not.
    _no_contract = (not obq) and any(x.endswith(':0') for x in bad_n)
    _zero_only = _no_contract and all(x.endswith(':0') for x in bad_n)
    if _no_contract:
        _msg = ('NOT ASSESSABLE without the option contract — no --registry '
                'supplied, so per-question expected counts (options_by_q) are '
                'unknown; ' + ('every flagged Q renders 0 options, the NAT shape' if
                _zero_only else 'some flagged Qs render 0 options (NAT shape), '
                'others too few') + '. Re-run '
                'with --registry --blueprint --rules --manifest --mockN (the S13-4c '
                're-sweep invocation). Flagged: ' + _flist(bad_n))
        _fail('A-OPTN', _msg)
    else:
        (_ok if not bad_n else _fail)('A-OPTN',
            f'every Q has {oc} options.' if not bad_n else 'wrong count: ' + _flist(bad_n))
    (_ok if not bad_lab else _fail)('A-OPTLABEL',
        'labels match format.' if not bad_lab else 'bad label family: ' + _flist(bad_lab))
    (_ok if not bad_ord else _fail)('A-OPTORDER',
        'options in order.' if not bad_ord else 'out of order: ' + _flist(bad_ord))
    (_ok if not bad_uni else _fail)('A-OPTUNIQUE',
        'options distinct within Q.' if not bad_uni else 'dup options: ' + _flist(bad_uni))


def gate_qnfirst(blocks):
    """Q.N-FIRST (R14): nothing may precede a block's Q.<n>. Because the parser
    starts a block at Q.<n>, the violation manifests as stimulus content (table /
    image / long passage) sitting AFTER the previous block's last option and
    BEFORE the next block's Q.<n> — i.e. a lead-in orphaned ahead of its Q.N.
    It is attributed to the block whose Q.<n> it precedes."""
    viol = []
    for k, b in enumerate(blocks):
        last_opt = -1
        opt_idxs = []
        for idx, (kind, obj) in enumerate(b.items):
            # v2.21.7 (SEC-1) — OPT_LABEL_RE, not OPT_RE. The anchor is "where does
            # this block's option set END", and an IMAGE option is a BARE label
            # paragraph followed by a picture: OPT_RE requires a visible glyph after
            # the label and matched NONE of them, so last_opt stayed -1 on every
            # figural block and the `continue` below SKIPPED THE WHOLE CHECK. The
            # gate printed ok regardless, so the shortfall was invisible: measured
            # 25 of 60 blocks unchecked on a real paper. An identical orphaned
            # lead-in was CAUGHT after a text block and MISSED after a figural one.
            # Same predicate split as GAP-2026-08-02; this was its last consumer.
            if kind != 'p':
                continue
            _t = para_text(obj)
            if QNUM_RE.match(_t):          # never the Q.<n> line itself
                continue
            if OPT_LABEL_RE.match(_t):
                last_opt = idx
                opt_idxs.append(idx)
        if last_opt < 0 or k + 1 >= len(blocks):
            continue
        # v2.21.9 (GAP-2026-08-02-QNFIRST-IMAGE-OPTION) — IMAGE-BOUND OPTIONS.
        # last_opt is the index of the last option LABEL. An IMAGE option is a
        # BARE label paragraph FOLLOWED BY its picture (R-FIGURAL / G-FIGURAL-
        # COMPOSITE: "problem image + one separate image per option, bound 1:1 to
        # labels"), so the final option's OWN picture NECESSARILY sits after the
        # last label. Flagging it made this gate FAIL every conformant
        # stem_and_options figural paper in the estate while A-FIGCOMP, A-OPTN,
        # A-OPTUNIQUE and A-DOSSIER all passed the SAME block — two gates, one
        # block, contradictory verdicts, which is the v2.21 A-DOSSIER signature.
        # v2.21.7 introduced it: moving the anchor to OPT_LABEL_RE correctly fixed
        # a false NEGATIVE (figural blocks were skipped entirely) and, unmeasured,
        # opened this false POSITIVE.
        # THE ALLOWANCE IS MEASURED FROM THE BLOCK, NEVER ASSUMED (RA-9). Count the
        # pictures bound to each NON-FINAL option (between consecutive labels); the
        # same number is allowed to trail the final label. A TEXT-option block
        # measures 0 and behaves EXACTLY as before, so the genuine orphan catch —
        # a stimulus belonging to the NEXT question stranded at the end of this one
        # — is preserved at full strength (fixture 5a parity).
        _bound = []
        for _a, _bnext in zip(opt_idxs, opt_idxs[1:]):
            _bound.append(sum(1 for _kd, _ob in b.items[_a + 1:_bnext]
                              if _kd == 'p' and para_images(_ob)))
        _img_allow = max(_bound) if _bound else 0
        for kind, obj in b.items[last_opt + 1:]:
            if kind == 't':
                viol.append(f'Q{blocks[k+1].qnum}'); break
            if kind == 'p':
                if para_images(obj):
                    if _img_allow > 0:
                        _img_allow -= 1      # the final option's own image
                        continue
                    viol.append(f'Q{blocks[k+1].qnum}'); break
                if len(para_text(obj).split()) >= 35:
                    viol.append(f'Q{blocks[k+1].qnum}'); break
    (_ok if not viol else _fail)('A-QNFIRST',
        'every block opens with Q.<n> (no orphaned lead-in).' if not viol else
        'stimulus orphaned before Q.<n>: ' + _flist(viol))


def gate_blanksep(doc, blocks):
    # blank separator: at least one empty paragraph between the last option of a
    # block and the next block's Q.<n>. Approx: count empty paragraphs overall vs blocks.
    empties = sum(1 for kind, obj in iter_block_items(doc)
                  if kind == 'p' and not para_text(obj).strip()
                  and not para_images(obj))
    (_ok if empties >= max(0, len(blocks) - 1) else _warn)('A-BLANKSEP',
        f'{empties} blank separators for {len(blocks)} blocks.'
        if empties >= len(blocks) - 1 else
        f'only {empties} blank separators for {len(blocks)} blocks (some missing).')


def gate_font(doc, src):
    fam = src['font_family']
    bad = set()
    for kind, obj in iter_block_items(doc):
        if kind != 'p':
            continue
        for r in obj.runs:
            nm = r.font.name
            if nm not in (None, fam):
                bad.add(nm)
    (_ok if not bad else _fail)('A-FONT',
        f'all runs {fam}.' if not bad else f'non-{fam} fonts present: {_flist(bad)}')


def gate_sechdr(blocks, doc, src):
    # v1.5 — two detectors, over ALL body paragraphs (not only within question blocks, so a
    # heading before Q.1 or between blocks is seen too):
    #   (a) KEYWORD form — text opening with "section"/"part N"/rule characters;
    #   (b) SECTION-NAME form (the realistic case the keyword pattern MISSED): a standalone
    #       paragraph that IS a declared section name ("Quantitative Aptitude", "Technical",
    #       "General Awareness"). PROVENANCE-BASED — matched against the blueprint's own
    #       section names (src['sections']), not a generic word list, so it flags exactly the
    #       headings this paper's sections would produce and stays exam-agnostic.
    # A questions-only paper (R8, Q.N-first) has no standalone non-Q/non-option paragraph, so
    # any body line equal to a section name is a leaked header, never legitimate content.
    pat = re.compile(r'^\s*(section\b|part\s+[IVXA-D0-9]+\b|=====|─────|-----)', re.I)
    sec_names = set()
    for s in src.get('sections', []):
        nm = (s.get('name') or s.get('section_name') or '').strip().lower()
        if nm:
            sec_names.add(nm)
    hits = []
    for kind, obj in iter_block_items(doc):
        if kind != 'p':
            continue
        t = para_text(obj).strip()
        if not t or QNUM_RE.match(t):        # blank or a Q.<n> stem line — never a stray header
            continue
        if (pat.match(t) and len(t) < 60) or (t.lower() in sec_names):
            hits.append(t[:40])
    (_ok if not hits else _fail)('A-SECHDR',
        'no body section headers.' if not hits else 'section-header text in body: ' + _flist(hits, sep=' | '))


def gate_anskey(doc):
    full = '\n'.join(para_text(obj) for kind, obj in iter_block_items(doc) if kind == 'p')
    # v1.2: the last pattern now matches SET-valued keys ("Q.1 → 1,2,4"), not just a
    # single trailing digit/letter — mirrors Step 7 G-ANSWERKEY. A leaked MSQ key is a
    # comma/space list of option positions; the v1.1 single-token pattern missed it.
    pats = [r'\banswer\s*key\b', r'\banswers?\s*:', r'^\s*key\s*:',
            r'Q\.?\s*\d+\s*[:\-–>]+\s*[\(]?[1-9a-dA-D][\)]?(?:\s*[,\s]\s*[\(]?[1-9a-dA-D][\)]?)*\s*$',
            # v1.4: NAT numerical-value answer-key lines ("Q.5 → 47" / "→ 0" / "→ -3" /
            # "→ 3.14"). The option-position pattern above only matches 1-9/a-d, so a leaked
            # NAT key (incl. 0/negative/decimal) slipped through. Mirrors Step 7 v4.7.
            r'Q\.?\s*\d+\s*[:\-–>]+\s*-?\d+(?:\.\d+)?\s*$']
    hit = [p for p in pats if re.search(p, full, re.I | re.M)]
    (_ok if not hit else _fail)('A-ANSKEY',
        'no answer key/markers in body.' if not hit else f'answer-key signal(s): {hit}')


def gate_msq_instr(blocks, src):
    # v1.2 — A-MSQ-INSTR (machine, MULTI only). INDEPENDENT of any Step-7 self-report:
    # the EXPECTED number of multi-mode questions per section is re-derived from the
    # blueprint allocations (src['expected_multi_by_section']); the OBSERVED number is
    # the count of Q blocks in that section's q_range whose stem line carries a select-
    # instruction phrase. A mismatch means a multi Q is missing its instruction (or a
    # single Q wrongly carries one). Pinpointing WHICH Q is refined in Part B (semantic),
    # where the question's subtopic is known from content. Fully dormant when the blueprint
    # declares no multi subtopics (expected map empty ⇒ pass).
    exp = src.get('expected_multi_by_section', {})
    if not exp:
        return _ok('A-MSQ-INSTR', 'no multi-mode subtopics in this mock (dormant).')
    phrases = [p.lower() for p in src.get('msq_instruction_phrases', [])]
    sec_of = src.get('section_of_qnum', {})    # {qnum: section_name} if available
    secs   = src.get('sections', [])
    def section_for(qnum):
        if qnum in sec_of:
            return sec_of[qnum]
        for s in secs:                          # fall back to q_range membership
            lo, hi = (s.get('q_range') or [0, 0])[:2]
            if lo <= qnum <= hi:
                return s.get('section_name') or s.get('name')   # blueprint uses 'name'
        return None
    observed = {}
    for b in blocks:
        stem = para_text(b.paras[0]) if getattr(b, 'paras', None) else getattr(b, 'stem', '')
        if any(ph in stem.lower() for ph in phrases):
            observed[section_for(b.qnum)] = observed.get(section_for(b.qnum), 0) + 1
    bad = [f'{sec}: expected {n} multi, saw {observed.get(sec, 0)} instruction-carrying'
           for sec, n in exp.items() if observed.get(sec, 0) != n]
    (_ok if not bad else _fail)('A-MSQ-INSTR',
        'observed multi instruction counts match the blueprint per section.' if not bad
        else 'multi instruction-count mismatch — ' + ' | '.join(bad))


def _axis_sections(src):
    """Well-formed (name, lo, hi) triples, plus the names that could not be bucketed.

    Hardened after fuzzing (v2.24.1): `sections` arriving as None or a string, a section
    that is not a dict, a q_range that is a string or holds non-numeric entries, and a
    reversed range were all live crashes. _safe_gate would have caught them as
    A-GATEERROR — but a gate that dies takes its whole finding set with it (the defect
    class v2.12 closed), and A-AXIS1 dying is indistinguishable from A-AXIS1 passing to
    anyone reading a summary. A malformed section is SKIPPED and NAMED, never fatal.
    """
    good, bad = [], []
    secs = src.get('sections')
    if not isinstance(secs, (list, tuple)):
        return good, bad
    for sec in secs:
        if not isinstance(sec, dict):
            bad.append('<malformed section>')
            continue
        name = sec.get('name') or sec.get('section_name')
        rng = sec.get('q_range')
        if not isinstance(rng, (list, tuple)) or len(rng) < 2:
            bad.append(str(name))
            continue
        try:
            lo, hi = int(rng[0]), int(rng[1])
        except (TypeError, ValueError):
            bad.append(str(name))
            continue
        if hi < lo:
            bad.append(str(name))
            continue
        if sec.get('_partial'):
            # v2.23 partial-paper mode: a per-paper axis budget cannot be
            # graded against a section that is not finished — skip and NAME.
            bad.append('%s (partial — not yet complete through --through-q)'
                       % name)
            continue
        good.append((name, lo, hi))
    return good, bad


def _gate_axis1_core(blocks, src):
    """v2.24 — A-AXIS1 + A-AXIS-UNGATED (machine, per PAPER).

    THE GATE THAT WAS MISSING. Step 6 has written axis1_target_per_mock into
    blueprint.json since v1.23; until this release nothing spent it and nothing checked
    it. Measured cost on a real exam (IIT_JAM_BIOTECHNOLOGY, 2026-08-06): a budget of 4
    figural questions per 60-question paper, two delivered papers carrying 26 and 30,
    and a clean bill of health from all 24 existing gates. The exam itself averages 4.4
    figures per paper over five years, so those mocks trained candidates on a paper that
    does not exist.

    OBSERVED is counted from the registry figural manifest (the producer's OWN record of
    what it drew), bucketed into sections by q_range. TEXT is the residual and is never
    audited — it absorbs all rounding by construction.

    THE VERDICT IS DELEGATED to bc.check_axis_conformance(), the SAME engine function
    Step 7 spends against, so the generator and its auditor cannot drift apart. That is
    the identical discipline A-FIGPROFILE already applies to figure TYPE; this gate asks
    the COUNT question that one never asked.

    IRREDUCIBLE OVERAGE IS SILENT, NOT WARNED. A question whose OPTIONS are images has no
    text form, so it is granted a figure even over budget and the EXPECTATION RISES with
    it. Excess that irreducibles fully explain is a clean PASS; excess they do not is a
    FAIL. Without that second half the exemption would be the hole the gate leaks through.

    Fully dormant on a pre-v1.23 blueprint (no axis_schedule ⇒ SKIP), which is what keeps
    ~200 deployed exams passing un-remeasured.
    """
    sched = src.get('axis_schedule')
    if not isinstance(sched, dict) or not sched:
        return _ok('A-AXIS1', 'no axis_schedule in blueprint (pre-v1.23) — dormant.')
    # ENGINE GUARD, DELIBERATELY NON-FATAL (v2.24.1). The conformance VERDICT is
    # delegated to blueprint_core so generator and auditor cannot drift; without it the
    # verdict is honestly NOT ESTABLISHED. But the COVERAGE report below is set
    # arithmetic over blueprint keys and needs no engine at all — and it is the MOST
    # valuable line precisely when something is missing, because it says what could not
    # be checked. An early return here would have silenced it exactly then. (Same defect
    # shape as A-AXIS-UNGATED, which had to be lifted out of this gate for this reason.)
    try:
        import blueprint_core as bc
    except Exception:
        bc = None

    fig = set()
    for _q in (src.get('figural_qs') or set()):
        try:
            fig.add(int(_q))
        except (TypeError, ValueError):
            pass                      # a non-numeric qnum is unbucketable, not fatal
    # v2.42 (GAP-2026-11-14-BATCH-COMPLETE, OD-2026-11-14 R5a): a FIGURE slot whose question ended as the rung-3 TEXT
    # fallback (concept_map[q].bc_fallback.from_figure) is counted at its PLANNED format — the shortfall is the
    # disclosed fallback (footer INFORMATIONAL line), never an Axis-1 defect
    _fb_fig = set()
    for _q, _e in ((src.get('concept_map') or {}).items() if isinstance(src.get('concept_map'), dict) else []):
        if isinstance(_e, dict) and isinstance(_e.get('bc_fallback'), dict) and _e['bc_fallback'].get('from_figure') \
                and not _e['bc_fallback'].get('regranted_to'):
            # v2.45 (GAP-2026-11-19-FIGURE-LOSS F5): a fallback whose grant MOVED to a later slot is not counted at its
            # planned format — the figure is delivered by the slot it moved to (never counted twice)
            try:
                _fb_fig.add(int(_q))
            except (TypeError, ValueError):
                pass
    fig |= _fb_fig
    # v2.45 (release 2026.11.24, FG-3): a planned figure slot that settled without its figure for a RECORDED reason
    # (concept_map[q].fig_short — G-FIG-MISSING after its pre-review tries) is counted at its planned format,
    # disclosed in the footer; a slot that disappears with no record is still a FAIL
    _fs_fig = set()
    for _q, _e in ((src.get('concept_map') or {}).items() if isinstance(src.get('concept_map'), dict) else []):
        if isinstance(_e, dict) and isinstance(_e.get('fig_short'), dict):
            try:
                _fs_fig.add(int(_q))
            except (TypeError, ValueError):
                pass
    fig |= _fs_fig
    _cap_short = {}
    for _sn, _sp in ((src.get('figure_plan') or {}).items() if isinstance(src.get('figure_plan'), dict) else []):
        for _sh in ((_sp or {}).get('short') or []) if isinstance(_sp, dict) else []:
            if isinstance(_sh, dict) and _sh.get('reason') == 'capacity':
                try:
                    _cap_short[str(_sn)] = _cap_short.get(str(_sn), 0) + max(0, int(_sh.get('n') or 0))
                except (TypeError, ValueError):
                    pass
    red_map = src.get('figural_reducible')
    red_map = red_map if isinstance(red_map, dict) else {}
    _so = src.get('figural_subtopics')
    sub_of = {str(k): v for k, v in _so.items()} if isinstance(_so, dict) else {}


    # WHAT THIS AUDITOR CAN ACTUALLY SEE (v2.24.1). FIGURAL comes from the registry
    # figural manifest and PASSAGE from the rc manifest — both are the PRODUCER'S OWN
    # record, which is why they are trustworthy. DI has no such record anywhere, and it
    # CANNOT be inferred from the docx: a MATCH question renders a real Word table too
    # (G-MATCH-TABLE mandates it), so "block contains a table" would misread every MATCH
    # question as DI. Guessing there would trade a silent miss for a confident wrong
    # answer, so DI is reported UNESTABLISHED instead.
    observable = set()
    if src.get('figural_manifest_present', bool(fig)):
        observable.add('FIGURAL')
    if src.get('rc_manifest_present', False):
        observable.add('PASSAGE')
    if src.get('di_manifest_present', False):
        observable.add('DI')          # v2.25 — producer record, never inferred

    # No usable q_range ⇒ no way to bucket questions into a section ⇒ every count would
    # be a fabricated zero. Such sections are SKIPPED and NAMED; never audited blind.
    _secs, skipped = _axis_sections(src)
    findings, unest, audited = [], set(), 0
    for name, lo, hi in _secs:
        ss = sched.get(name)
        ss = ss if isinstance(ss, dict) else {}
        target = ss.get('axis1_target_per_mock')
        if not isinstance(target, dict) or not target:
            continue
        sec_qs = hi - lo + 1
        obs_fig = [q for q in fig if lo <= q <= hi]
        # Irreducible questions were granted OVER budget by design; count them so the
        # expectation can rise rather than a finding be raised.
        irr = sum(1 for q in obs_fig
                  if red_map.get(str(sub_of.get(str(q), ''))) is False)
        _pn = _axis1_count_in(src.get('passage_linked'), lo, hi)
        observed = _axis1_observed(sec_qs, obs_fig, _pn, src.get('di_qs'), lo, hi)
        if _cap_short.get(str(name)):
            # FG-3: fewer FIGURAL-capable slots than the target, recorded by the plan — counted at the planned format
            observed['FIGURAL'] = int(observed.get('FIGURAL', 0)) + _cap_short[str(name)]
        if bc is None:
            unest |= {c for c in observable if int(target.get(c, 0) or 0) > 0}
            continue
        # v2.27 — hand the gate the exam's OWN observed spread and, when the blueprint
        # carries a rotating series, THIS mock's target rather than a flat mean. A fixed
        # band rejected four of the reference exam's five real papers.
        _spread = (sched.get(name) or {}).get('axis1_observed_figural')
        _series = (sched.get(name) or {}).get('axis1_target_series')
        _tgt = dict(target)
        if isinstance(_series, (list, tuple)) and _series and src.get('mock_n'):
            try:
                _tgt['FIGURAL'] = int(_series[(int(src['mock_n']) - 1) % len(_series)])
            except (TypeError, ValueError, IndexError):
                pass
        verdict, fs, un = bc.check_axis_conformance(observed, _tgt, irreducible=irr,
                                                    axis='axis1', observable=observable,
                                                    observed_spread=_spread)
        audited += 1
        unest |= set(un)
        if verdict == 'FAIL':
            findings += [f'{name} — {f}' for f in fs]

    # Figural questions the registry lists but no section claims. Silent loss here would
    # under-count the very quantity the gate exists to police.
    # v2.26 — ORPHAN CHECK COVERS EVERY STIMULUS CLASS, not just figures. A DI or
    # passage question belonging to no section leaves the denominator just as silently
    # as a figural one does, and the budget then looks satisfied because part of the
    # paper stopped existing. Figures were checked here since v2.24.1; the other two
    # were not, purely because they had no producer record to check at the time.
    _orphan_by = {}
    for _cls, _qs in (('FIGURAL', fig),
                      ('PASSAGE', src.get('passage_linked') if src.get('rc_manifest_present') else None),
                      ('DI', src.get('di_qs') if src.get('di_manifest_present') else None)):
        if _qs is None:
            continue
        _o = []
        for _q in (_qs if isinstance(_qs, (set, list, tuple)) else ()):
            try:
                _qi = int(_q)
            except (TypeError, ValueError):
                continue
            if not any(lo <= _qi <= hi for _n, lo, hi in _secs):
                _o.append(_qi)
        if _o:
            _orphan_by[_cls] = sorted(_o)
    orphan = sorted(_orphan_by.get('FIGURAL', []))

    if bc is None:
        _warn('A-AXIS1', 'blueprint_core not importable — Axis-1 conformance NOT '
                         'ESTABLISHED (coverage below still reported).')
    elif not audited:
        _ok('A-AXIS1', 'no Axis-1 target in any section (dormant).')
    else:
        (_ok if not findings else _fail)('A-AXIS1',
            f'Axis-1 stimulus mix within budget across {audited} section(s).'
            + (f' ({len(_fb_fig)} figure slot(s) delivered as the rung-3 text fallback counted at their planned '
               f'format — disclosed in the footer)' if _fb_fig else '')
            + (f' ({len(_fs_fig) + sum(_cap_short.values())} planned figure slot(s) recorded as short (figure plan, '
               f'FG-3) counted at their planned format — disclosed in the footer)' if (_fs_fig or _cap_short) else '')
            if not findings else
            'Axis-1 stimulus mix breaches the blueprint budget — ' + ' | '.join(findings))

    # COVERAGE IS REPORTED SEPARATELY FROM CONFORMANCE. "within budget" and "I could not
    # check" are different claims and must never be collapsed into one green line.
    cov = []
    if unest:
        # The reason differs per class, so name the right one. A generic parenthetical
        # that blamed DI regardless was printed even when FIGURAL was the missing class,
        # which sends the reader to fix the wrong thing.
        _why = {'DI': 'the registry carries no di_manifest for this mock (Step 7 '
                      'pre-v5.42); DI is never inferred from table presence, because '
                      'G-MATCH-TABLE makes every MATCH question render a real table too',
                'FIGURAL': 'the registry carries no figural manifest for this mock — '
                           'absent record, which is NOT the same fact as zero figures',
                'PASSAGE': 'the registry carries no rc manifest for this mock'}
        cov.append('no observation source for '
                   + '; '.join(f'{c} ({_why.get(c, "no producer record")})'
                               for c in sorted(unest)))
    if skipped:
        cov.append('section(s) with no usable q_range skipped: ' + ', '.join(skipped))
    for _cls, _o in sorted(_orphan_by.items()):
        cov.append(f'{len(_o)} {_cls} Q(s) fall outside every section q_range: '
                   + ', '.join(f'Q{q}' for q in _o[:10]))
    # v2.29 — UPSTREAM KEY LOSS. Step 5 counts stimulus questions carrying NO
    # subtopic_id; they are excluded from the quota, so the series comes out short by
    # exactly that many and the paper reads as a generator shortfall when the real cause
    # is a corpus that lost keys between steps. Written since v2.45 and read by nothing
    # — a diagnostic nobody surfaces is a diagnostic that does not exist.
    _uk = {}
    for _k, _v in (src.get('unkeyed_questions_by_class') or {}).items() \
            if isinstance(src.get('unkeyed_questions_by_class'), dict) else ():
        try:
            if int(_v) > 0:
                _uk[str(_k)] = int(_v)
        except (TypeError, ValueError):
            pass
    if _uk:
        cov.append('upstream questions with no subtopic_id, excluded from the quota: '
                   + ', '.join(f'{k}={v}' for k, v in sorted(_uk.items()))
                   + ' — a shortfall of this size is a corpus keying problem upstream, '
                     'not a generator fault')
    (_ok if not cov else _warn)('A-AXIS1-COVERAGE',
        'every targeted Axis-1 class was observable and every section bucketed.'
        if not cov else 'Axis-1 verdict is PARTIAL — ' + ' | '.join(cov))

def _axis1_count_in(qs, lo, hi):
    """Questions from an iterable that fall inside [lo, hi]. Non-numeric entries are
    skipped rather than fatal — a manifest is written by another step and may carry
    anything."""
    if isinstance(qs, str) or not hasattr(qs, '__iter__'):
        return 0
    n = 0
    for q in qs:
        try:
            n += 1 if lo <= int(q) <= hi else 0
        except (TypeError, ValueError):
            pass
    return n


def _axis1_observed(sec_qs, fig_in_sec, passage_n, di_qs, lo, hi):
    """The per-section Axis-1 observed vector. EXTRACTED so it can be unit-tested.

    v2.28 — this arithmetic was inline and therefore UNPINNED: reverting the TEXT
    residual to `sec_qs - figural` left all 221 fixtures green, because TEXT is the
    residual class and check_axis_conformance() skips it, so no verdict depends on the
    value. Code that no assertion can reach is code that will drift silently — the
    residual is the one place an over-produced DI could hide (the false-PASS half of the
    v2.24 defect), so its arithmetic is worth pinning even though nothing audits it yet.
    Extracting it makes the value assertable directly rather than only through a verdict.
    """
    di_n = _axis1_count_in(di_qs, lo, hi)
    fig_n = len(fig_in_sec) if hasattr(fig_in_sec, '__len__') else 0
    return {'FIGURAL': fig_n, 'PASSAGE': int(passage_n or 0), 'DI': di_n,
            'TEXT': max(0, int(sec_qs or 0) - fig_n - int(passage_n or 0) - di_n)}


def gate_axis1(blocks, src):
    """A-AXIS1 (see _gate_axis1_core) + v2.45 (GAP-2026-11-19-FIGURE-LOSS F7, OD-F): a section delivering fewer figure
    questions than its floor (bc.figure_floor: max(target - 1, ceil(0.75 x target))) is DISCLOSED as an AMBER line
    naming the recorded reasons — never a FAIL, never a stop."""
    _gate_axis1_core(blocks, src)
    try:
        import blueprint_core as _bcf
        for _ln in _bcf.figure_floor_lines(src.get('figure_plan'), src.get('concept_map')):
            _warn('A-AXIS1', 'AMBER — DISCLOSED ' + _ln)
    except Exception:                                   # noqa: BLE001 — a disclosure never breaks the gate
        pass


def gate_axis1_overlap(blocks, src):
    """v2.26 — A-AXIS1-OVERLAP. THE STIMULUS CLASSES MUST PARTITION THE PAPER.

    Axis-1 classes are MUTUALLY EXCLUSIVE by definition: a question carries exactly one
    stimulus, which is the whole reason axis1_target_per_mock is declared to sum to
    sec_qs. Nothing enforced that. Three separate producer records — figural_manifests,
    rc_manifests, di_manifests — are written by three different code paths, and if any
    two ever claimed the same question (a chart WITH a data table being the obvious
    candidate), A-AXIS1 counted it twice and said nothing.

    MEASURED ON THE v2.25 BUILD: 60 questions recorded in BOTH the figural and DI
    manifests of a 60-question section — 120 stimuli in 60 slots, an arithmetic
    impossibility — returned A-AXIS1 = OK and A-AXIS1-COVERAGE = OK. The residual guard
    (max(0, ...)) stopped TEXT going negative, which is exactly what made the nonsense
    survivable and therefore silent.

    Low likelihood, deliberately gated anyway. It requires Step 7 to double-record, which
    it should never do — and "should never happen" is the assumption class that produced
    every other defect in this release series. The 26-figure paper shipped because nobody
    checked a budget everyone assumed would be honoured.

    TWO INDEPENDENT CHECKS, because they fail differently:
      OVERLAP  — two manifests naming the same question. Points at the producer.
      OVERFLOW — a section's non-residual classes exceeding its own question count.
                 Catches the same corruption arriving via counts rather than identity,
                 e.g. manifest entries for questions that are not in this section.

    DELIBERATELY ENGINE-FREE. Pure set arithmetic over the producer records; no
    blueprint_core, no axis_schedule. An integrity check that goes dormant whenever
    something else is missing is worth very little — the lesson of A-AXIS-UNGATED, which
    had to be lifted out of gate_axis1 for exactly this reason.
    """
    def _qset(v):
        out = set()
        for q in (v if isinstance(v, (set, list, tuple)) else ()):
            try:
                out.add(int(q))
            except (TypeError, ValueError):
                pass
        return out

    present = {}
    if src.get('figural_manifest_present'):
        present['FIGURAL'] = _qset(src.get('figural_qs'))
    if src.get('rc_manifest_present'):
        present['PASSAGE'] = _qset(src.get('passage_linked'))
    if src.get('di_manifest_present'):
        present['DI'] = _qset(src.get('di_qs'))

    if len(present) < 2:
        # Fewer than two records ⇒ nothing can overlap. Say so rather than passing
        # silently, so a reader can tell "no conflict" from "nothing to compare".
        return _ok('A-AXIS1-OVERLAP',
                   f'{len(present)} stimulus manifest(s) present — nothing to cross-check.')

    findings = []
    names = sorted(present)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = sorted(present[a] & present[b])
            if both:
                findings.append(
                    f'{a} and {b} both claim ' + ', '.join(f'Q{q}' for q in both[:10])
                    + (f' (+{len(both) - 10} more)' if len(both) > 10 else '')
                    + ' — a question carries ONE stimulus, so one of the two producer '
                      'records is wrong and A-AXIS1 has been counting it twice')

    # NO SEPARATE "MORE STIMULI THAN SLOTS" ARM. It was written, then PROVED
    # UNREACHABLE and removed: once the sets are disjoint and every counted element
    # lies inside [lo, hi], their counts sum to |union| <= sec_qs, so overflow cannot
    # occur without an overlap the arm above has already reported. Verified by
    # exhaustive search over 20,000 randomised disjoint configurations — zero hits.
    # Keeping it would have meant shipping a branch that can never fire inside the very
    # gate written to stop silent non-checking, which is the defect, not the fix.

    (_ok if not findings else _fail)('A-AXIS1-OVERLAP',
        f'stimulus manifests are disjoint across {len(present)} class(es); '
        'Axis-1 classes partition every section.' if not findings else
        'Axis-1 stimulus classes do not partition the paper — ' + ' | '.join(findings))


def gate_axis_ungated(blocks, src):
    """v2.24 — A-AXIS-UNGATED. THE RULE THAT STOPS THIS RETURNING AS AXIS-4.

    Any axis the blueprint marks enforcement:"hard" MUST have a gate in this auditor.
    An enforced budget with no gate is exactly the state Axis-1 and Axis-3 sat in for
    four releases — Step 6 wrote the target, Step 7 never read it, no gate ever counted
    it — and nothing in the framework was capable of noticing. Two mocks shipped at 26
    and 30 figures against a budget of 4 and were certified clean by 24 green gates.

    DELIBERATELY ENGINE-FREE. This is set arithmetic over blueprint keys and nothing
    else. It was originally written inside gate_axis1, behind that gate's
    blueprint_core import guard, which meant the one check whose entire purpose is
    catching an un-audited budget went silent in precisely the degraded environment
    where checks go missing. A meta-gate that can be disabled by an unrelated import
    failure is not a meta-gate.
    """
    sched = src.get('axis_schedule')
    if not isinstance(sched, dict) or not sched:
        return _ok('A-AXIS-UNGATED', 'no axis_schedule in blueprint (pre-v1.23) — dormant.')
    gated = {'axis1', 'axis3'}          # the axes THIS auditor actually counts
    hard = set()
    for sec in sched.values():
        if not isinstance(sec, dict):
            continue
        for k, v in sec.items():
            if k.endswith('_enforcement') and str(v).lower() == 'hard':
                hard.add(k[:-len('_enforcement')])
    miss = sorted(hard - gated)
    (_ok if not miss else _fail)('A-AXIS-UNGATED',
        f'every hard-enforced axis {sorted(hard) or "(none)"} has a gate.' if not miss else
        f'blueprint enforces {miss} but this auditor has no gate for it — an unspent, '
        'unchecked budget is how GAP-2026-08-06-AXIS1 shipped twice.')


def gate_axis3(blocks, src):
    """v2.24 — A-AXIS3 (machine, per PAPER). Axis-3 = answer mechanism (MCQ/MSQ/NAT).

    The IDENTICAL defect as Axis-1 — budgeted by Step 6, spent by nobody
    (`grep axis3 Framework_MockTestCreate.md` → 0 hits) — and masked on exams whose
    SECTIONS are defined per mechanism, where the section structure enforced it by
    accident. On any exam that mixes mechanisms inside a section it was as unenforced as
    Axis-1 was, and would have failed the same way given the same trigger.

    OBSERVED is read from the registry options_by_q: 0 options ⇒ NAT; otherwise the
    stem's select-instruction decides MSQ vs MCQ. MCQ is the residual and is not audited.
    """
    sched = src.get('axis_schedule')
    if not isinstance(sched, dict) or not sched:
        return _ok('A-AXIS3', 'no axis_schedule in blueprint (pre-v1.23) — dormant.')
    try:
        import blueprint_core as bc
    except Exception:
        bc = None                       # verdict degrades; coverage below still runs

    obq = src.get('options_by_q')
    obq = obq if isinstance(obq, dict) else {}
    phrases = [p.lower() for p in (src.get('msq_instruction_phrases') or [])]

    # OBSERVABILITY (v2.24.1). NAT is established from the registry options_by_q (0
    # options ⇒ NAT); MSQ from the select-instruction in the stem. Each depends on
    # evidence that can simply be absent — a pre-v1.4 registry carries no options_by_q,
    # and an exam with no multi-select subtopics contributes no phrases. Auditing
    # against absent evidence would report "produced 0, budget 4" on a paper that may
    # hold exactly four, i.e. a hard FAIL derived from having looked at nothing. MCQ is
    # the residual and is never audited.
    observable = set()
    if obq:
        observable.add('NAT')
    if phrases and any(getattr(b, 'paras', None) for b in blocks):
        observable.add('MSQ')

    def _mech(b):
        if str(obq.get(str(b.qnum), '')) == '0':
            return 'NAT'
        stem = para_text(b.paras[0]) if getattr(b, 'paras', None) else ''
        return 'MSQ' if any(p in stem.lower() for p in phrases) else 'MCQ'

    _secs, skipped = _axis_sections(src)
    findings, unest, audited = [], set(), 0
    for name, lo, hi in _secs:
        _ss = sched.get(name)
        target = (_ss if isinstance(_ss, dict) else {}).get('axis3_target_per_mock')
        if not isinstance(target, dict) or not target:
            continue
        observed = {}
        for b in blocks:
            if lo <= b.qnum <= hi:
                m = _mech(b)
                observed[m] = observed.get(m, 0) + 1
        if bc is None:
            unest |= {c for c in observable if int(target.get(c, 0) or 0) > 0}
            continue
        verdict, fs, un = bc.check_axis_conformance(observed, target, axis='axis3',
                                                    observable=observable)
        audited += 1
        unest |= set(un)
        if verdict == 'FAIL':
            findings += [f'{name} — {f}' for f in fs]

    if bc is None:
        _warn('A-AXIS3', 'blueprint_core not importable — Axis-3 conformance NOT '
                         'ESTABLISHED (coverage below still reported).')
    elif not audited:
        _ok('A-AXIS3', 'no Axis-3 target in any section (dormant).')
    else:
        (_ok if not findings else _fail)('A-AXIS3',
            f'Axis-3 mechanism mix within budget across {audited} section(s).'
            if not findings else
            'Axis-3 mechanism mix breaches the blueprint budget — ' + ' | '.join(findings))

    cov = []
    if unest:
        cov.append('no observation source for ' + ', '.join(sorted(unest))
                   + ' (NAT needs registry options_by_q; MSQ needs stem text + '
                     'instruction phrases)')
    if skipped:
        cov.append('section(s) with no usable q_range skipped: ' + ', '.join(skipped))
    (_ok if not cov else _warn)('A-AXIS3-COVERAGE',
        'every targeted Axis-3 class was observable and every section bucketed.'
        if not cov else 'Axis-3 verdict is PARTIAL — ' + ' | '.join(cov))


def gate_nat(blocks, src):
    # v1.4 — A-NAT-NOOPT + A-NAT-INSTR (machine, NUMERICAL only). INDEPENDENT of any
    # Step-7 self-report. Fully dormant when the blueprint declares no numerical subtopics.
    obq = src.get('options_by_q', {})
    nat_present = src.get('nat_present', False)
    # A-NAT-NOOPT: every question the registry marks 0-option (NAT) must render ZERO
    # option-label paragraphs. A-OPTN covers the inverse (a claimed-MCQ Q with too few
    # options) — and if options_by_q is absent, NAT Qs are NOT skipped there, so A-OPTN
    # fails LOUD, surfacing the missing ND6 contract rather than silently passing.
    if nat_present and obq:
        bad_opt = []
        _fam_nat = option_label_family(src.get('opt_label_fmt'))
        for b in blocks:
            # v2.52 P-A5: only labels of the OPTION family count — '(A)' statements under numeric options are not
            # options; a statement family equal to the option family still counts (a NAT item never shows options)
            _nl = [x for x in _label_paras(b) if (not C_OPTION_ROWS_TRAILING or _fam_of(x[0]) == _fam_nat)]
            if obq.get(str(b.qnum)) == 0 and len(_nl) != 0:
                bad_opt.append(f'Q{b.qnum}:{len(_nl)}')
        (_ok if not bad_opt else _fail)('A-NAT-NOOPT',
            'every numerical Q renders zero options.' if not bad_opt
            else 'numerical Q carries options: ' + _flist(bad_opt))
    else:
        _ok('A-NAT-NOOPT', 'no numerical subtopics in this mock (dormant).')
    # v2.8 — A-NAT-GRADE (machine, NUMERICAL only): self-consistency backstop for the
    # portal grading transform (S7-NEW-C). Re-runs derive_nat_grading() on the SIDECAR's
    # OWN recorded (nat_value, ca_range) and checks the result matches the sidecar's OWN
    # recorded (nat_grading_type, nat_grading_value) EXACTLY. This does NOT re-derive the
    # math value from the stem (that is A-NAT-ANSWER's Claude-derivation job, run
    # separately in Phase 2) — it only proves Step 7's own execution of the SAME function
    # this file also embeds actually ran correctly and wasn't hand-edited or bypassed.
    # PINNED: this function body MUST stay byte-identical to Framework_MockTestCreate.md
    # §S7-NEW-C derive_nat_grading() — never re-implemented independently (anti-drift).
    # NOTE: placed BEFORE A-NAT-INSTR deliberately — A-NAT-INSTR has an early `return` on
    # its own dormant path, which would silently skip any code placed after it.
    from decimal import Decimal, ROUND_HALF_UP
    _NAT_GRADE_CHARSET = frozenset('0123456789.-')
    _NAT_INTEGRAL_EPS = Decimal('1e-9')
    def _fmt_portal_number(value, precision=None):
        d = Decimal(str(value))
        if precision is not None:
            q = Decimal(1).scaleb(-precision)
            d = d.quantize(q, rounding=ROUND_HALF_UP)
            s = format(d, 'f')
        else:
            if abs(d - d.to_integral_value()) <= _NAT_INTEGRAL_EPS:
                s = str(int(d.to_integral_value()))
            else:
                s = format(d.normalize(), 'f')
        if re.fullmatch(r'-0(\.0+)?', s):
            s = s.lstrip('-')
        return s
    def _fmt_portal_range(lo, hi, precision=None):
        lo_s = _fmt_portal_number(lo, precision); hi_s = _fmt_portal_number(hi, precision)
        if lo_s.startswith('-') or hi_s.startswith('-'):
            raise ValueError(f'NOT SUPPORTED negative-bound range lo={lo_s} hi={hi_s}')
        if Decimal(lo_s) > Decimal(hi_s):
            raise ValueError(f'lo>hi {lo_s} {hi_s}')
        return f'{lo_s}-{hi_s}'
    def _derive_nat_grading(value, ca_range=None, stem_precision=None):
        if stem_precision is not None:
            if ca_range is not None:
                lo, hi = ca_range
                return ('range', _fmt_portal_range(lo, hi, precision=stem_precision))
            return ('decimal_fixed', _fmt_portal_number(value, precision=stem_precision))
        if ca_range is not None:
            lo, hi = ca_range
            return ('range', _fmt_portal_range(lo, hi, precision=None))
        d = Decimal(str(value))
        if abs(d - d.to_integral_value()) <= _NAT_INTEGRAL_EPS:
            v_int = int(d.to_integral_value())
            return (('positive_integer', str(v_int)) if v_int >= 0 else ('integer', str(v_int)))
        return ('decimal', _fmt_portal_number(value, precision=None))
    if not nat_present:
        _ok('A-NAT-GRADE', 'no numerical subtopics in this mock (dormant).')
    elif not src.get('answers'):
        # v2.17: was `not concept_map`. The check re-runs derive_nat_grading() over
        # the KEYED VALUE, so it needs answers — a Tier-A dossier (facts only) is
        # not enough. Conflating the two made the gate FAIL on every NAT question
        # the moment the dossier landed. It becomes live with the sealed key
        # channel (Tier B), not before.
        _ok('A-NAT-GRADE', 'answer values not available (Tier-A dossier carries no '
                           'answers; supply --key) — dormant.')
    elif not src.get('concept_map'):
        # Step 8 does not receive the answer_key sidecar by default (S0-1) — this
        # self-consistency backstop is only checkable when --key is supplied,
        # exactly like the concept_map-dependent parts of gate_images.
        _ok('A-NAT-GRADE', 'answer_key sidecar not supplied via --key (dormant).')
    else:
        cmap = src.get('concept_map', {})
        answers = src.get('answers', {})
        bad_grade = []
        for b in blocks:
            entry = cmap.get(str(b.qnum), {})
            if entry.get('qtype') != 'nat':
                continue
            nat_value = answers.get(str(b.qnum))
            ca_range = entry.get('ca_range')
            g_type = entry.get('nat_grading_type'); g_val = entry.get('nat_grading_value')
            if nat_value is None:
                bad_grade.append(f'Q{b.qnum}: nat_value missing from sidecar answers'); continue
            if g_val is None:
                bad_grade.append(f'Q{b.qnum}: nat_grading_value missing from sidecar'); continue
            bad_chars = sorted(set(str(g_val)) - _NAT_GRADE_CHARSET)
            if bad_chars:
                bad_grade.append(f'Q{b.qnum}: nat_grading_value {g_val!r} has banned chars {bad_chars}')
                continue
            try:
                re_type, re_val = _derive_nat_grading(
                    nat_value, tuple(ca_range) if ca_range is not None else None,
                    stem_precision=entry.get('stem_precision'))
            except ValueError as e:
                bad_grade.append(f'Q{b.qnum}: re-derivation raised: {e}'); continue
            if (re_type, re_val) != (g_type, g_val):
                bad_grade.append(f'Q{b.qnum}: sidecar says ({g_type!r},{g_val!r}), '
                                  f're-derived ({re_type!r},{re_val!r})')
        (_ok if not bad_grade else _fail)('A-NAT-GRADE',
            'every NAT grading value is self-consistent and charset-pure.' if not bad_grade
            else 'grading value defect(s): ' + _flist(bad_grade, sep=' | '))
    # A-NAT-INSTR: per-section EXPECTED NAT count (re-derived from blueprint allocations,
    # src['expected_nat_by_section']) vs OBSERVED count of Q blocks whose stem carries a
    # numerical-entry instruction phrase. Mismatch ⇒ a NAT Q missing its instruction (or a
    # non-NAT Q wrongly carrying one). Mirrors A-MSQ-INSTR. Dormant when the map is empty.
    exp = src.get('expected_nat_by_section', {})
    if not exp:
        return _ok('A-NAT-INSTR', 'no numerical subtopics in this mock (dormant).')
    phrases = [p.lower() for p in src.get('nat_instruction_phrases', [])]
    secs   = src.get('sections', [])
    sec_of = src.get('section_of_qnum', {})
    def section_for(qnum):
        if qnum in sec_of:
            return sec_of[qnum]
        for s in secs:
            lo, hi = (s.get('q_range') or [0, 0])[:2]
            if lo <= qnum <= hi:
                return s.get('section_name') or s.get('name')
        return None
    observed = {}
    for b in blocks:
        stem = para_text(b.paras[0]) if getattr(b, 'paras', None) else getattr(b, 'stem', '')
        if any(ph in stem.lower() for ph in phrases):
            observed[section_for(b.qnum)] = observed.get(section_for(b.qnum), 0) + 1
    bad = [f'{sec}: expected {n} NAT, saw {observed.get(sec, 0)} instruction-carrying'
           for sec, n in exp.items() if observed.get(sec, 0) != n]
    (_ok if not bad else _fail)('A-NAT-INSTR',
        'observed numerical instruction counts match the blueprint per section.' if not bad
        else 'numerical instruction-count mismatch — ' + ' | '.join(bad))





def gate_stimorphan(blocks, src):
    linked = src['passage_linked'] | src['cloze_linked']
    # Merge section_rules stimulus cues (if declared) with the built-in English set (RA-9).
    extra_pats = src.get('stimulus_cue_patterns', [])
    cue_re = STIMULUS_CUES
    if extra_pats:
        combined = STIMULUS_CUES.pattern + '|' + '|'.join(r'\b' + p + r'\b' for p in extra_pats)
        cue_re = re.compile(combined, re.I)
    orphan, crossref = [], []
    bynum = {b.qnum: b for b in blocks}
    for b in blocks:
        stem = block_stem_text(b)
        if CROSSREF_RE.search(' '.join(para_text(p) for p in b.paras)):
            crossref.append(f'Q{b.qnum}')
        refs_stim = bool(cue_re.search(stem)) or (b.qnum in linked)
        if refs_stim:
            has_tbl = len(b.tables) > 0
            has_img = any(para_images(p) for p in b.paras)
            has_long = any(len(para_text(p).split()) >= 35 for p in b.paras)
            if not (has_tbl or has_img or has_long):
                orphan.append(f'Q{b.qnum}')
    (_ok if not orphan else _fail)('A-STIMORPHAN',
        'linked members carry their stimulus.' if not orphan else
        'orphaned stimulus (no embedded table/image/passage): ' + _flist(orphan))
    if crossref:
        _fail('A-STIMORPHAN-XREF', 'cross-question reference in stem: ' + _flist(crossref))
    else:
        _ok('A-STIMORPHAN-XREF', 'no "Q.x and Q.y" cross-references.')


# ── self-contained MATCH detector for the machine gate (v2.7.1) ────────────────
# The runnable audit.py (this block) is standalone and does NOT import the S6-1b spec
# classifier, so A-MATCH-TABLE carries its OWN detector. It MIRRORS the S6-1b classifier's
# MATCH rules EXACTLY (keyword rules + cross-domain label-pair option shape) — both live in
# THIS file (S6-1b + here); if one changes the other MUST match. Kept minimal: only the
# MATCH decision is needed here, not the full 8-class ladder.
_MT_PAIR_RE = re.compile(r'\(?\s*([A-Za-z]{1,4}|\d{1,2})\s*\)?\s*[-\u2010-\u2015:\u2192>]+\s*'
                         r'\(?\s*([A-Za-z]{1,4}|\d{1,2})\s*\)?')
_MT_SUB = (r'\(?\s*(?:[A-Za-z]{1,4}|\d{1,2})\s*\)?\s*[-\u2010-\u2015:\u2192>]+\s*'
           r'\(?\s*(?:[A-Za-z]{1,4}|\d{1,2})\s*\)?')
_MT_OPT_RE = re.compile(r'^\s*' + _MT_SUB + r'(?:[,;\s]+' + _MT_SUB + r'){1,}\s*$')

def _mt_family(tokens):
    low = [x.lower() for x in tokens if x]
    if not low:
        return 'other'
    if all(re.fullmatch(r'\d{1,2}', x) for x in low):
        return 'digit'
    romanish = all(re.fullmatch(r'[ivxlcdm]+', x) for x in low)
    if romanish and any(len(x) > 1 for x in low):
        return 'roman'
    if all(re.fullmatch(r'[a-z]', x) for x in low):
        return 'roman' if set(low) <= {'i', 'v', 'x'} else 'alpha'
    if romanish:
        return 'roman'
    if all(re.fullmatch(r'[a-z]{1,4}', x) for x in low):
        return 'alpha'
    return 'other'

def _opts_match_pairs(opts):
    if not opts:
        return False
    hits = 0
    for o in opts:
        s = (o or '').strip()
        if not s or not _MT_OPT_RE.match(s):
            continue
        pairs = _MT_PAIR_RE.findall(s)
        if len(pairs) < 2:
            continue
        lf = _mt_family([p[0] for p in pairs])
        rf = _mt_family([p[1] for p in pairs])
        if lf == rf or 'other' in (lf, rf):
            continue
        hits += 1
    return hits >= max(2, (len(opts) + 1) // 2)

def _block_is_match(stem, opts):
    # Mirror the S6-1b ladder precedence: ASSERTION_REASON outranks MATCH, so an
    # assertion/reason stem is NOT a match even if its options look like pairs. (LINKED also
    # outranks MATCH; the gate skips linked members via src, below.)
    s = (stem or '').lower()
    if re.search(r'\bassertion\b', s) and re.search(r'\breason\b', s):
        return False
    if re.search(r'\bmatch\b', s) and re.search(r'\b(following|list|column|set)\b', s):
        return True
    if re.search(r'list[\s\-]*i\b|column[\s\-]*(i|a)\b', s):
        return True
    return _opts_match_pairs(opts)


def gate_match_table(blocks, src):
    """A-MATCH-TABLE (v2.7.1) — executable promotion of the S7-3 'MATRICES & MATCH-THE-COLUMN
    must be a REAL grid' checklist item. For every block re-derived as Axis-2 MATCH by the
    SHARED classifier (S6-1b — the SAME functions Step 5 and Step 7 use), the List columns
    MUST render as a real <w:tbl>. A match rendered as plain text lines (or space/tab pseudo-
    columns) is a format-fidelity defect: S6-6 still counts the MATCH format PRESENT while the
    skill is left un-rehearsed — a false readiness signal. Exam-agnostic: the MATCH signal is
    language-independent (keyword OR cross-domain option shape), never a hardcoded exam label."""
    if not blocks:
        return
    oc = src.get('options_count', 4)
    linked = src.get('passage_linked', set()) | src.get('cloze_linked', set())
    missing = []
    for b in blocks:
        if b.qnum in linked:          # LINKED outranks MATCH (S6-1b); A-STIMORPHAN covers it
            continue
        opts = [x[2] for x in (block_option_rows(b, oc) if C_OPTION_ROWS_TRAILING   # v2.52: the shared rule
                               else (lambda _l: _l[-oc:] if len(_l) >= oc else _l)(_label_paras(b)))]
        if _block_is_match(block_stem_text(b), opts):
            if not b.tables:
                missing.append(f'Q{b.qnum}')
    (_ok if not missing else _fail)('A-MATCH-TABLE',
        'every MATCH question renders its List columns as a real table.' if not missing else
        'MATCH question(s) rendered without a <w:tbl> grid (S7-3 defect — rebuild the List '
        'body as a real table, never text/space columns): ' + _flist(missing))


def gate_underline(blocks):
    missing, fake = [], []
    for b in blocks:
        whole = ' '.join(para_text(p) for p in b.paras)
        if FAKE_UNDERLINE.search(whole):
            fake.append(f'Q{b.qnum}')
        if UNDERLINE_REF.search(' '.join(para_text(p) for p in b.paras[:3])):
            # require a real w:u run somewhere in the block
            has_u = False
            for p in b.paras:
                for u in p._element.iter(W_('u')):
                    val = u.get(W_('val'))
                    if val not in ('none',):
                        has_u = True
                        break
                if has_u:
                    break
            if not has_u:
                missing.append(f'Q{b.qnum}')
    (_ok if not missing else _fail)('A-UNDERLINE',
        'underline-class Qs use real <w:u>.' if not missing else
        'no real underline run: ' + _flist(missing))
    if fake:
        _fail('A-UNDERLINE-FAKE', '"(underlined: X)" annotation present: ' + _flist(fake))
    else:
        _ok('A-UNDERLINE-FAKE', 'no faked-underline annotations.')


def gate_omml(doc, src, final):
    nfrac_bad, yearfrac = [], []
    n_omath = 0
    for kind, obj in iter_block_items(doc):
        if kind != 'p':
            continue
        for om in obj._element.iter(M_('oMath')):
            n_omath += 1
        for f in obj._element.iter(M_('f')):
            num = f.find(M_('num')); den = f.find(M_('den'))
            num_t = ''.join(t.text or '' for t in (num.iter(M_('t')) if num is not None else []))
            den_t = ''.join(t.text or '' for t in (den.iter(M_('t')) if den is not None else []))
            if not num_t.strip() or not den_t.strip():
                nfrac_bad.append('empty-frac')
            if re.fullmatch(r'\s*20\d\d\s*', num_t) and re.fullmatch(r'\s*\d{2}\s*', den_t):
                yearfrac.append(f'{num_t.strip()}/{den_t.strip()}')
    (_ok if not nfrac_bad else _fail)('A-OMML',
        f'{n_omath} oMath; all fractions well-formed.' if not nfrac_bad else
        f'{len(nfrac_bad)} fraction(s) with empty num/den.')
    if yearfrac:
        _warn('A-OMML-YEAR', f'year-range rendered as stacked fraction: {_flist(yearfrac)}')
    if final and src['omml_required_present'] and n_omath == 0:
        _warn('A-OMML-FLOOR',
              'OMML_required subtopic(s) declared but ZERO <m:oMath> in paper — '
              'built-up math may be hiding as ASCII/raster; investigate (S7-5).')
    elif final and src['omml_required_present']:
        _ok('A-OMML-FLOOR', f'OMML floor satisfied ({n_omath} oMath).')


def gate_render_parity(blocks, src, final):
    """v2.48 A-RENDER-PARITY (GAP-2026-11-26-RENDER-PARITY, LAW-PRINT-1). Final paper, sidecar (--key) record only:
    every block is re-checked with bc.render_parity against its reviewed record, the record read by STEP A3's own
    reader (final_assembly.a3_reading; else the linear form), figure labels from the --fig-manifest semantic objects.
    STEP A3 has already repaired or disclosed every finding, so this gate is a WARN ('AMBER — ') that names the
    question — never a FAIL, never a repair, never a stop. Dormant without --key, before the final phase, or when
    blueprint_core cannot be imported (one WARN says so)."""
    if not final or not src.get('rpar_from_key'):
        return
    try:
        import blueprint_core as _bcr
    except Exception:                                   # noqa: BLE001
        _warn('A-RENDER-PARITY', 'blueprint_core not importable — print parity NOT re-checked')
        return
    try:
        import final_assembly as _far
        _rdr = _far.a3_reading
    except Exception:                                   # noqa: BLE001
        def _rdr(x):
            return _bcr.a3_canon(_bcr.math_linear(str(x or '')))
    cm = src.get('concept_map') or {}
    fm = src.get('fig_manifest_sidecar') if isinstance(src.get('fig_manifest_sidecar'), dict) else {}
    fq = fm.get('questions') if isinstance(fm.get('questions'), dict) else {}
    bad = []
    for b in blocks:
        e = cm.get(str(b.qnum)) if b.qnum is not None else None
        if not isinstance(e, dict):
            continue
        rd = dict({'paras': _block_struct_paras(b)}, **_block_struct_detail(b))
        so = (fq.get(str(b.qnum)) or {}).get('semantic_objects') if isinstance(fq.get(str(b.qnum)), dict) else None
        labs, known = _bcr.rpar_figure_labels(e, so if isinstance(so, list) else None, None)
        f = _bcr.render_parity(e, rd, reader=_rdr, figure_labels=labs, labels_known=known)
        if f:
            bad.append(f'Q{b.qnum}: ' + '; '.join(x.replace('G-RENDER-PARITY ', '') for x in f[:3]))
    if bad:
        _warn('A-RENDER-PARITY', 'AMBER — the printed block differs from the reviewed record (STEP A3 repaired or '
                                 'disclosed it in the delivery footer): ' + ' | '.join(bad[:12]))
    else:
        _ok('A-RENDER-PARITY', 'every printed block shows its reviewed record')


def gate_typeset(blocks, src, final):
    """v2.46 A-TYPESET (GAP-2026-11-21-MATH-TYPESET C-E10). Per STRICT subject of the paper's frozen plan
    (src['math_typeset']): questions carrying an equation object, objects per question and displayed equations
    against the exam's MATH_TYPESET_PROFILE (bc.typeset_shortfall). A shortfall is a WARN whose message starts
    'AMBER — ', so the S13-2F certificate carries it to the footer (amber_notes) — never a FAIL, never a repair.
    Final paper only; dormant without a plan."""
    plan = src.get('math_typeset')
    if not final or not isinstance(plan, dict):
        return
    try:
        import blueprint_core as _bct
    except Exception:                                   # noqa: BLE001
        _warn('A-TYPESET', 'blueprint_core not importable — typeset maths density NOT measured')
        return
    sbq = src.get('subtopic_by_qnum') or {}
    cm = src.get('concept_map') or {}
    per_q = {}
    for b in blocks:
        om = dp = 0
        for kind, obj in b.items:
            el = obj._element if kind == 'p' else getattr(obj, '_tbl', None)
            if el is None:
                continue
            om += sum(1 for _ in el.iter(M_('oMath')))
            dp += sum(1 for _ in el.iter(M_('oMathPara')))
        sid = sbq.get(str(b.qnum)) or (cm.get(str(b.qnum)) or {}).get('subtopic_id')
        per_q[str(b.qnum)] = {'omath': om, 'display': dp, 'subtopic_id': sid,
                              'subject': (cm.get(str(b.qnum)) or {}).get('subject')}
    bad, info = [], []
    for _sj, ln in _bct.typeset_shortfall(plan, per_q):
        if ln[:5] == 'WARN ':
            bad.append(ln[5:])
        else:
            info.append(ln[5:])
    for ln in bad:
        _warn('A-TYPESET', 'AMBER — ' + ln + ' — disclosed (composition; never a repair)')
    for ln in info:
        _ok('A-TYPESET', ln)


def gate_frac_ascii(blocks, src):
    caret, slash, subflat = [], [], []
    omml_ctx = src['omml_required_present']
    for b in blocks:
        stem = block_stem_text(b)
        # v2.17: A-SUBFLAT scans the FULL block (stem + options) — the measured
        # defect (IIT_JAM_CHEMISTRY M01 Q.12) lived in all four option lines.
        body = ' '.join(para_text(p) for p in b.paras)
        if ASCII_CARET.search(stem):
            caret.append(f'Q{b.qnum}')
        if omml_ctx and SLASH_FRAC.search(stem):
            slash.append(f'Q{b.qnum}')
        if FLAT_SUB.search(body) or UNI_SUB_RUN.search(body):
            subflat.append(f'Q{b.qnum}')
    (_ok if not caret else _fail)('A-FRAC',
        'no ASCII caret exponents.' if not caret else 'ASCII "^" exponent: ' + _flist(caret))
    # v2.17 (GAP-2026-08-24-MATH-RESIDUE-SHIPPED): flat/half-Unicode subscript
    # notation is the R-MATH-OMML flat dialect — FAIL, unconditional like the
    # caret arm. MECHANICAL REMEDY: re-emit through Step 7 S10-4 render_mock_text
    # with ⟦MATH:…⟧ (e.g. ⟦MATH:t_{2g}⟧, ⟦MATH:e_{g}⟧, ⟦MATH:d_{x^{2}-y^{2}}⟧).
    (_ok if not subflat else _fail)('A-SUBFLAT',
        'no flat/half-Unicode subscript notation.' if not subflat
        else 'flat or half-Unicode subscript (e_g / d_xy / t\u2082g-style) in stem or options: '
             + _flist(subflat))
    if slash:
        _warn('A-FRAC-SLASH', 'slash fraction in a math-context stem; R-MATH-OMML requires built-up structures as native OMML. MECHANICAL REMEDY: re-emit these stems through Step 7 S10-4 add_math_stem: '
              + _flist(slash))


def figure_evidence(src, img_blocks=0):
    """v2.32 (LAW F3.3) — does THIS paper have figures? {'n': int, 'why': str}.
    Witnesses, any one suffices: image-bearing question blocks in the docx; the
    registry figural_qs set for this paper; axis1_paper[pid].FIGURAL (Step 7's own
    Axis-1 snapshot, persisted at S13-4). Pure; never raises."""
    n_reg = len(src.get('figural_qs') or ())
    pid = _this_paper_id(src)
    n_ax = 0
    a1 = ((src.get('registry') or {}).get('axis1_paper') or {}).get(pid) if pid else None
    if isinstance(a1, dict):
        for _k, _v in a1.items():
            if isinstance(_v, dict):
                try:
                    n_ax += int(_v.get('FIGURAL', 0) or 0)
                except (TypeError, ValueError):
                    pass
            elif _k == 'FIGURAL':
                try:
                    n_ax += int(_v or 0)
                except (TypeError, ValueError):
                    pass
    n = max(int(img_blocks or 0), n_reg, n_ax)
    why = []
    if img_blocks:
        why.append(f'{img_blocks} image-bearing block(s) in the docx')
    if n_reg:
        why.append(f'registry figural_qs={n_reg}')
    if n_ax:
        why.append(f'axis1_paper FIGURAL={n_ax}')
    return {'n': n, 'why': '; '.join(why) or 'no witness'}


def gate_figtype_kind(src, fig_types, evidence):
    """A-FIGTYPE-KIND (v2.32, LAW F2.1). See gate_images for the rationale."""
    if not fig_types:
        if (evidence or {}).get('n', 0) > 0:
            _warn('A-FIGTYPE-KIND',
                  f'paper has {evidence["n"]} figural question(s) but no figure record — '
                  f'TYPE↔KIND consistency NOT AUDITED (v2.32, LAW F3.3).')
        else:
            _ok('A-FIGTYPE-KIND', 'no figural questions — dormant.')
        return
    try:
        import figure_types as _ft                                   # L1
    except Exception as _e:
        _warn('A-FIGTYPE-KIND', 'figure_types registry unavailable — TYPE↔KIND consistency '
                                f'NOT CHECKED (dependency degraded: {type(_e).__name__}: {_e}).')
        return
    try:
        import blueprint_core as _bc                                  # L1
    except Exception as _e:
        _warn('A-FIGTYPE-KIND', 'blueprint_core engine unavailable — TYPE↔KIND consistency '
                                f'NOT CHECKED (dependency degraded: {type(_e).__name__}: {_e}).')
        return
    _need = ('kind_consistent', 'class_consistent', 'lookup')
    _miss = [f for f in _need if not hasattr(_ft, f)]                 # L2
    if _miss or not hasattr(_bc, 'check_figural_conformance'):
        _warn('A-FIGTYPE-KIND', 'stale engine — missing ' + ', '.join(_miss or ['check_figural_conformance'])
                                + '; TYPE↔KIND consistency NOT CHECKED.')
        return
    sem = src.get('figural_semantic_objects') or {}
    specs = src.get('figure_specs') or {}
    legacy = src.get('figural_record_integrity') or {}
    stamped = bool(src.get('figural_record_schema'))          # v2.33 — LAW F2 stamp
    records, unreg, skipped, unlabelled, v4 = [], [], [], [], []
    for q, ot in sorted(fig_types.items(), key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else 0):
        q = str(q)
        if q in legacy:
            if legacy[q] == 'legacy_unlabelled':             # E15 resumed question — disclosed
                unlabelled.append(f'Q{q}')
                continue
            if stamped:
                _fail('A-FIGTYPE-KIND', f'Q{q} is a CURRENT (LAW F2-stamped) figure record carrying the '
                                        f'legacy annotation {legacy[q]!r} — a current record is audited, '
                                        f'never annotated; the record is false or was edited outside S13-4.')
                return
            skipped.append(f'Q{q}({legacy[q]})')
            continue
        _all = [o for o in (sem.get(q) or []) if isinstance(o, dict)]
        objs = [o for o in _all if str(o.get('role', '')).startswith('problem')]
        # v2.33 — options_only question: the label describes the OPTION figures, so each
        # option object is audited against it (no problem object is not "no object").
        opt_objs = [] if objs else [o for o in _all if str(o.get('role', '')).startswith('option')]
        for o in _all:                                          # auditor twin of V4 (F2.2)
            _k, _c = o.get('kind'), str(o.get('canonical', '') or '')
            if _k == 'REACTION' and _c.count('>') != 2:
                v4.append(f'Q{q}:REACTION without reactant>>product')
            elif _k == 'STRUCTURE' and '>' in _c:
                v4.append(f'Q{q}:STRUCTURE carrying a reaction arrow')
        spec = specs.get(f'q{q}_problem.png') or specs.get(f'q{q}_problem') or {}
        # v2.34 (GAP-2026-11-02 G3): a multi-panel problem figure is stored as
        # q{N}_problem_{k}.png; the v2.33 lookup saw only the single-panel name,
        # so the class leg was skipped for every two-panel figure. Every panel
        # is now looked up and audited.
        _panels = [v for k, v in sorted(specs.items())
                   if isinstance(v, dict)
                   and re.fullmatch(rf'q{q}_problem(_\d+)?(\.png)?', str(k))]
        if not spec and _panels:
            spec = _panels[0]
        cls = spec.get('class') if isinstance(spec, dict) else None
        if _ft.lookup(ot)['status'] == 'unregistered':
            unreg.append(f'Q{q}:{_ft.lookup(ot)["type"]}')
        if opt_objs:
            for i, o in enumerate(opt_objs, 1):
                _k = str(o.get('role', '')).split(':', 1)[1] if ':' in str(o.get('role', '')) else ''
                _k = _k if _k.isdigit() else str(i)          # join by the role's own index when it has one
                _os = specs.get(f'q{q}_opt{_k}.png') or specs.get(f'q{q}_opt{_k}') or {}
                records.append({'q': f'Q{q}:{o.get("role")}', 'object_type': ot, 'semantic_kind': o.get('kind'),
                                'render_class': _os.get('class') if isinstance(_os, dict) else None})
        else:
            records.append({'q': f'Q{q}', 'object_type': ot, 'semantic_kind': objs[0].get('kind') if objs else None,
                            'render_class': cls})
            for _pi, _ps in enumerate(_panels[1:], 2):          # v2.34 G3: every panel
                records.append({'q': f'Q{q}:panel{_pi}', 'object_type': ot,
                                'semantic_kind': objs[0].get('kind') if objs else None,
                                'render_class': _ps.get('class')})
    if v4:
        _fail('A-FIGTYPE-KIND', 'degenerate semantic object(s) — a REACTION must carry reactant>>product '
                                'and a STRUCTURE must not (paper_pipeline V4; LAW F2.2): ' + _flist(v4))
        return
    try:                                                              # L3
        verdict, detail = _bc.check_figural_conformance(
            records, {'mode': 'unconstrained'},
            kind_check=_ft.kind_consistent, class_check=_ft.class_consistent)
    except Exception as _e:
        _warn('A-FIGTYPE-KIND', 'engine raised during TYPE↔KIND evaluation — NOT CHECKED '
                                f'({type(_e).__name__}: {_e}). Logged skip; audit continues (RA-9).')
        return
    if verdict == 'FAIL':
        _fail('A-FIGTYPE-KIND', 'figure record contradicts itself — a label that disagrees with '
                                'the object it describes is a FALSE RECORD and must not ship: '
                                + detail)
        return
    n_kind = sum(1 for r in records if r['semantic_kind'])
    _tail = (f'; {len(skipped)} legacy-annotated question(s) skipped: ' + _flist(skipped)) if skipped else ''
    if not records and skipped and not unlabelled:
        _warn('A-FIGTYPE-KIND', f'every figural question of this paper is legacy-annotated (pre-LAW F2 record, '
                                f'disclosed in §FOOTER-FT): ' + _flist(skipped))
        return
    if unlabelled:
        _warn('A-FIGTYPE-KIND',
              f'{len(unlabelled)} question(s) authored before v5.88 and resumed across the fix carry '
              f'no figure type (record_integrity=legacy_unlabelled) — disclosed in the footer, '
              f'NOT AUDITABLE: ' + _flist(unlabelled) + _tail)
        return
    if unreg:
        _warn('A-FIGTYPE-KIND',
              f'{len(unreg)} of {len(records)} figural question(s) carry an UNREGISTERED '
              f'figure type — kind consistency NOT VERIFIABLE; add the type to '
              f'figure_types.FIGURE_TYPES: ' + _flist(unreg) + _tail)
    elif n_kind == 0:
        _warn('A-FIGTYPE-KIND',
              f'{len(records)} figural question(s) carry object_types but NO semantic objects '
              f'(pre-v5.59 record) — TYPE↔KIND consistency NOT AUDITED' + _tail)
    else:
        _nq = len({str(r['q']).split(':')[0] for r in records})
        _ok('A-FIGTYPE-KIND',
            f'{_nq} figural question(s), {len(records)} figure object(s): object_type ↔ semantic kind ↔ '
            f'class agree ({n_kind} with a semantic object)' + _tail)


def gate_images(blocks, src, media_map):
    """A-MATHRASTER (Tier 1) + A-FIGCOMP (structural, v2.4 image_role-aware)
    + A-FIGTEXT-PROSE (v2.4 — visual prose detector)."""
    math_raster, warn_view, composite, multi_per_line = [], [], [], []
    figtext_prose = []   # v2.4: figure-reference text in zero-image blocks
    fig = src['figural_qs']
    oc = src['options_count']
    # v2.21.5 (ND10) — the registry's per-Q option count. A question the registry
    # marks 0-option is NUMERICAL (NAT): Create.md R-FIGURAL v4.7 FIGURAL-NAT
    # VARIANT (ND10) says such a question "has a PROBLEM image (or series images)
    # but ZERO option images — there are no options to decompose", and that
    # G-FIGURAL-COMPOSITE "must skip its per-option-image arm for a numerical
    # figural question". This is the SAME signal gate_options already reads
    # (obq[str(qnum)] == 0 → skip); gate_images had never read it.
    #
    # It must come from options_by_q, NOT from concept_map/nat_subtopic_ids: this
    # function's own fallback comment (load_sources, "otherwise empty dict →
    # gate_images falls back to default image_role='stem_and_options'") is exact —
    # concept_map is {} on any run without a dossier or --key, so the existing
    # _nat_ids mapping silently does not fire there and a figural-NAT lands in the
    # stem_and_options arm. options_by_q travels in the registry (ND6), which
    # Step 8 always receives.
    obq_img = src.get('options_by_q', {})
    # v2.4: read image_role per subtopic from section_rules
    sr_text = src.get('section_rules_text', '')
    concept_map = src.get('concept_map', {})
    # v2.21.8 (RA-9) — figure-reference prose pattern is EXAM-SUPPLIED, not
    # hardcoded. It was a fixed ENGLISH regex carrying reasoning-exam shape nouns
    # (triangles/squares/circles/angles). Consequences, both silent:
    #   • on a NON-ENGLISH paper it matched nothing, so A-FIGTEXT-PROSE printed a
    #     clean OK while detecting nothing — a false assurance, not a pass;
    #   • on a non-reasoning exam (biology, chemistry) the "how many <shape>" arm
    #     was dead weight.
    # RA-9: "Hardcode nothing. A missing value → SKIP the dependent check with a
    # logged reason, never a hardcoded substitute." The English set is now a
    # DEFAULT THAT APPLIES ONLY WHEN THE PAPER IS ENGLISH; any other language must
    # declare section_rules figure_reference_phrases or the gate reports DORMANT
    # with a named reason instead of OK.
    _fig_ref_phrases = src.get('figure_reference_phrases')
    _fig_lang = (src.get('language') or 'english').lower()
    if _fig_ref_phrases:
        _fig_ref_re = re.compile('(?i)(' + '|'.join(re.escape(t) for t in
                                                    _fig_ref_phrases) + ')')
        _fig_ref_why = None
    elif _fig_lang == 'english':
        _fig_ref_re = re.compile(
            r'(?i)\b(in the given figure|in the following figure|'
            r'from the (given|following) (figure|diagram)|'
            r'figure \(X\)|the figure (shows|below|above)|'
            r'how many .{0,30}(triangles|squares|circles|lines|shapes|'
            r'angles|sides|regions|parts)\s+(are|in|does|can))')
        _fig_ref_why = None
    else:
        _fig_ref_re = None
        _fig_ref_why = (f'language={_fig_lang}: no section_rules '
                        f'figure_reference_phrases declared, and the built-in '
                        f'phrase set is ENGLISH-ONLY. Detector NOT RUN — declare '
                        f'figure_reference_phrases to enable it (RA-9).')
    _img_blocks = 0
    for b in blocks:
        block_imgs = []
        for p in b.paras:
            pim = para_images(p)
            if len(pim) >= 2:
                multi_per_line.append(f'Q{b.qnum}')
            for nm, emb in pim:
                tgt = media_map.get(emb, '')
                block_imgs.append((nm or '', tgt))
        if block_imgs:
            _img_blocks += 1          # v2.32 — evidence that this paper HAS figures
        # v2.4: A-FIGTEXT-PROSE — zero-image blocks referencing figures
        if not block_imgs:
            stem = ' '.join(para_text(p) for p in b.paras)
            if _fig_ref_re is not None and _fig_ref_re.search(stem):
                figtext_prose.append(f'Q{b.qnum}')
            # v2.21.4 — A FIGURAL QUESTION THAT RENDERS ZERO IMAGES IS A FINDING.
            # This `continue` used to swallow the condition entirely: the
            # `stem_only:0img` arm below sits AFTER it, so `len(block_imgs) < 1`
            # could never be true and that branch was DEAD CODE. A figural
            # question whose figure was never drawn passed A-FIGCOMP clean unless
            # its stem happened to match the _fig_ref_re prose pattern — i.e.
            # detection depended on the wording of the stem rather than on the
            # absence of the figure. Step-7 G-FIGURAL-COMPOSITE requires >=1
            # problem image for stem_only, >=n for options_only and problem+per-
            # option for stem_and_options; ZERO images satisfies no variant.
            #
            # Membership is taken from the REGISTRY set `fig` ONLY, never from
            # figural_cue_keywords: the cue list contains ordinary MCQ phrases
            # ('which of the', 'series', 'complete the'), so applying it to
            # zero-image blocks would false-FAIL a large share of ordinary TEXT
            # questions across the estate.
            if b.qnum in fig:
                composite.append(f'Q{b.qnum}(figural:0img)')
            continue
        stem = ' '.join(para_text(p) for p in b.paras[:3])
        math_ctx = src['omml_required_present']  # coarse; refined in Part B
        for nm, tgt in block_imgs:
            hay = f'{nm} {tgt}'
            if MATH_TOKEN_NAME.search(hay):
                math_raster.append(f'Q{b.qnum}')
            elif not CANON_IMG_NAME.match(nm or ''):
                warn_view.append(f'Q{b.qnum}')
        # A-FIGCOMP (v2.4 — image_role-aware):
        # Determine image_role for this question
        figural_cues = src.get('figural_cue_keywords',
                              ['which of the', 'odd one', 'mirror', 'water image',
                               'embedded', 'complete the', 'series', 'fold'])
        is_figural = b.qnum in fig or any(k in stem.lower() for k in figural_cues)
        if is_figural:
            # v2.4: determine image_role from section_rules via concept_map
            _q_role = 'stem_and_options'   # default
            qnum_str = str(b.qnum)
            if qnum_str in concept_map and sr_text:
                _sid = concept_map[qnum_str].get('subtopic_id', '')
                if _sid:
                    _rm = re.search(
                        r'subtopic_id:\s*' + re.escape(_sid) +
                        r'((?:(?!subtopic_id:).)*?)image_role:\s*(\S+)',
                        sr_text, re.DOTALL)
                    if _rm:
                        _q_role = _rm.group(2)
            # Also check NAT: if this Q's subtopic is in nat_subtopic_ids → stem_only
            _nat_ids = src.get('nat_subtopic_ids', set())
            if _nat_ids and qnum_str in concept_map:
                _q_sid = concept_map[qnum_str].get('subtopic_id', '')
                if _q_sid in _nat_ids:
                    _q_role = 'stem_only'
            # v2.21.5 (ND10) — REGISTRY-DRIVEN NAT DETECTION, which works even when
            # concept_map is empty (no dossier / no --key). A 0-option question has
            # no options to decompose, so the per-option-image arm DOES NOT APPLY
            # in EITHER the stem_and_options or the options_only variant; ND10
            # still requires >=1 problem image, and the zero-image branch above
            # (which runs before this point) continues to enforce exactly that.
            if obq_img.get(qnum_str) == 0:
                _q_role = 'stem_only'
            # v2.22.0 (GAP-2026-08-03-FIGCOMP-ROLE) — THE PRODUCER'S OWN RECORD WINS.
            # Every branch above INFERS the role (section_rules by subtopic, NAT
            # subtopic set, 0-option registry). The registry figure_specs carry the
            # role figural_core actually DREW each PNG as — 'problem' vs 'opt<i>' —
            # which is not an inference at all. Measured on a real delivered paper
            # (IIT_JAM_BIOTECHNOLOGY M01): 27 of 33 figural questions are a single
            # role='problem' figure with FOUR TEXT OPTIONS — a diagram/gel/graph
            # with text answers, the commonest figural shape in the life sciences.
            # The default 'stem_and_options' demanded oc+1 images, found 1, and
            # emitted 17 findings on questions that were CORRECT. Those findings
            # then said "VIEW + fix in Part B", pushing 17 conformant questions
            # into a vision queue — the queue that stalled a real audit for a day.
            # FOURTH occurrence of one gate assuming one rendering shape (v2.21
            # A-DOSSIER, v2.21.3 A-OPTORDER, v2.21.9 A-QNFIRST, now this).
            # PRECEDENCE: specs are consulted LAST and override, because they are
            # the only non-inferred signal. Absent specs (pre-v5.34 registry, or a
            # question with no spec record) leave every earlier branch untouched,
            # so legacy behaviour is byte-identical.
            _q_specs = [s for s in (src.get('figure_specs') or {}).values()
                        if str(s.get('question')) == qnum_str]
            if _q_specs:
                _roles = {str(s.get('role') or '') for s in _q_specs}
                _opt_roles = {r for r in _roles if r.startswith('opt')}
                if not _opt_roles:
                    # The producer drew NO option figures for this question. There
                    # are no option images to bind 1:1, exactly as for a NAT item.
                    _q_role = 'stem_only'
                else:
                    # The producer DID draw option figures: require the full set,
                    # counted from the specs themselves rather than from the
                    # exam-wide OPTIONS_COUNT, so a question whose option set is
                    # legitimately shorter is judged against what it declares.
                    _q_role = 'stem_and_options'
                    _spec_expect = len(_opt_roles) + (1 if 'problem' in _roles else 0)
                    if len(block_imgs) < _spec_expect:
                        composite.append(
                            f'Q{b.qnum}({len(block_imgs)}<{_spec_expect})')
                    continue
            # Branch by image_role
            if _q_role == 'stem_only':
                # v2.21.4: the zero-image case is handled ABOVE (before the
                # `continue`); reaching here means >=1 image, which IS correct for
                # stem_only. Do NOT flag as composite.
                pass
            elif _q_role == 'options_only':
                n_opt = oc   # oc is int (exam-wide OPTIONS_COUNT from section_rules)
                if len(block_imgs) < n_opt:
                    composite.append(f'Q{b.qnum}(opts_only:{len(block_imgs)}<{n_opt})')
            else:   # stem_and_options (default)
                # v2.21.4 — REQUIRE THE FULL SET, not merely "more than one".
                # Step-7 G-FIGURAL-COMPOSITE: stem_and_options = "problem image +
                # one separate image per option", i.e. oc+1 images. The check was
                # `len(block_imgs) == 1`, so a block rendering 2, 3 or 4 images —
                # a problem figure with a PARTIAL option set, options silently
                # undrawn — passed A-FIGCOMP clean. Only the degenerate 1-image
                # case was caught. A candidate cannot answer a question whose
                # option figures were never rendered.
                if len(block_imgs) < oc + 1:
                    composite.append(f'Q{b.qnum}({len(block_imgs)}<{oc + 1})')
    (_ok if not math_raster else _fail)('A-MATHRASTER',
        'no math-token raster names.' if not math_raster else
        'image named like a math raster: ' + _flist(math_raster))
    if warn_view:
        _warn('A-MATHRASTER-VIEW',
              f'{len(set(warn_view))} block(s) have non-canonically-named images; '
              'the name contract (q<N>_problem/_opt<i>) cannot confirm figure-vs-math '
              'from the name alone. MECHANICAL REMEDY: re-run Step 7 S10-8 naming for '
              'these blocks, or supply the registry figure_specs (v5.34+) whose role '
              'field settles it without inspection: ' + _flist(warn_view))
    if multi_per_line:
        _fail('A-FIGCOMP-LINE', 'multiple images on one line (option-per-line broken): '
              + _flist(multi_per_line))
    else:
        _ok('A-FIGCOMP-LINE', 'at most one image per line.')
    if composite:
        _warn('A-FIGCOMP',
              'figural block renders FEWER images than its own registry '
              'figure_specs declare (v2.22.0: the expectation is the producer\'s '
              'OWN role record, never an inference). MECHANICAL REMEDY: re-render '
              'the missing option figure(s) for these questions via Step 7 S10-8; '
              'no inspection is required to decide this: ' + _flist(composite))
    else:
        _ok('A-FIGCOMP', 'figural blocks pass image_role-aware check (v2.4).')

    # ── A-FIGPROFILE (v2.10, GAP-2026-07-26-003 D2) ──────────────────────────
    # Did generation honour the figure profile Step 5 measured? The verdict is
    # DELEGATED to bc.check_figural_conformance(), the same function Step 7 v5.31
    # generates against, so the generator and its auditor cannot drift apart.
    #
    # AUDITS RECORDED INTENT, NOT PIXELS. Confirming a render truly depicts a
    # micrograph needs a view(), which is CLASS T and cannot run inside this python
    # (EXECUTION-BOUNDARY LAW). Intent is deterministic and catches the failure that
    # matters: Step 7 ignoring the profile.
    #
    # SOURCES, both of which Step 8 actually receives (S0-1):
    #   registry figural_manifests[mock].object_types  {qnum: type, ...}  (v5.31+)
    #   section_rules TEXT -> bc.parse_image_analysis_blocks()
    # Step 8 does NOT receive the answer_key sidecar, so no concept_map is used here;
    # subtopic_id travels with each figural_qs record instead.
    _fig_types = src.get('figural_object_types') or {}
    _fig_subs = src.get('figural_subtopics') or {}
    # ── v2.32 EVIDENCE OF FIGURES (LAW F3.3) — consulted before ANY figure gate
    # reports dormant. Three independent witnesses, any one suffices: the docx itself
    # (image-bearing question blocks), the registry's figural_qs for this paper, and
    # the Step-7 Axis-1 snapshot axis1_paper[pid].FIGURAL. "I drew 36 figures and
    # recorded nothing about them" is NOT the same state as "this paper has no
    # figures", and only the second deserves green.
    _fig_evidence = figure_evidence(src, _img_blocks)
    src['_figure_evidence'] = _fig_evidence
    if not _fig_types:
        if _fig_evidence['n'] > 0:
            _warn('A-FIGPROFILE',
                  f'paper has {_fig_evidence["n"]} figural question(s) '
                  f'({_fig_evidence["why"]}) but NO per-question object_types record — '
                  f'figure-profile conformance NOT AUDITED. The record is written by '
                  f'S13-4 (final_assembly v1.10 commits it whenever the fig_manifest is '
                  f'non-empty, regardless of figural_present); on a batch run pass '
                  f'--fig-manifest. A paper whose figures cannot be audited is AMBER, '
                  f'never green (v2.32, LAW F3.3).')
        else:
            # A paper with no figures, or a pre-v5.31 registry on a text paper. Dormant,
            # exactly like the concept_map-dependent gates above — never a FAIL for a
            # missing optional input (EC-V18).
            _ok('A-FIGPROFILE',
                'no figural questions and no per-question object_types — dormant. '
                'EXPECTED when every figural subtopic profile is unconstrained '
                '(Step 7 omits the entry deliberately, S13 object_types writer); '
                'also true of a genuinely pre-v5.31 registry. This message no longer '
                'asserts which (v2.21.7, SEC-3): the earlier wording said '
                '"pre-v5.31 mock", which MISATTRIBUTED modern v5.34+ output as legacy '
                'and sent operators looking for a producer fault that was not there.')
    else:
        # ── FIX GAP-2026-08-01-FIGPROFILE-ENGINE-BINDING (D1/D2) — v2.12 ──────
        # BIND THE ENGINE. Until v2.12 `bc` was READ at three sites and BOUND at
        # none: the v2.10 delegation was written into the comments and the call
        # sites, but the import was never added. Any registry carrying
        # object_types (Step 7 v5.31+) raised NameError out of gate_images() and
        # killed the whole run before a single gate line printed.
        #
        # THREE-LAYER GUARD (each layer closes a distinct crash path; an import
        # guard alone is NOT sufficient — measured, not assumed):
        #   L1 IMPORT     except Exception, NOT except ImportError. A truncated
        #                 engine (project-knowledge size caps — blueprint_core.py
        #                 is ~168 KB, exactly the range P0.5 exists for) raises
        #                 SyntaxError, which ImportError does not catch.
        #   L2 CAPABILITY hasattr() on all three delegated functions. A stale
        #                 engine imports cleanly and then raises AttributeError at
        #                 the call site — a crash the import guard never sees.
        #   L3 CALL SITE  the delegated calls run inside try/except Exception, so
        #                 a raise INSIDE the engine degrades to a reported skip
        #                 instead of aborting the audit.
        #
        # SEVERITY IS _warn, DELIBERATELY:
        #   not _ok   — the gate DID NOT RUN; reporting it green is the silent-pass
        #               failure the v1.8 DeliveryFooter quality gate exists to kill.
        #   not _fail — a missing/broken ENGINE is an environment condition, not a
        #               paper defect, and must never block delivery of a sound
        #               paper (EC-V18 tolerance; owner directive: no dependency
        #               condition may halt a run).
        _BC_FNS = ('parse_image_analysis_blocks',
                   'figural_generation_profile',
                   'check_figural_conformance')
        try:
            import blueprint_core as bc          # L1
        except Exception as _e:
            bc = None
            _bc_why = f'{type(_e).__name__}: {_e}'
        else:
            _bc_missing = [_f for _f in _BC_FNS if not hasattr(bc, _f)]   # L2
            if _bc_missing:
                _bc_why = ('stale engine — missing ' + ', '.join(_bc_missing))
                bc = None
            else:
                _bc_why = ''
        if bc is None:
            _warn('A-FIGPROFILE',
                  'blueprint_core engine unavailable — figure-profile conformance '
                  f'NOT CHECKED (dependency degraded: {_bc_why}). Logged skip; '
                  'audit continues (RA-9).')
        else:
            # v2.32 (LAW F1.2): the profile AND the recorded labels pass through the
            # figure-type registry's normaliser, exactly as Step 7 S7-NEW-B does, so a
            # legacy section_rules spelling ('molecular structures') and the canonical
            # label Step 7 recorded ('chemical_structure') compare as one name. Same
            # three-layer guard: an absent registry degrades to identity (v2.31
            # behaviour), never a crash.
            try:
                import figure_types as _ft_norm
                _norm_fn = _ft_norm.normalise if hasattr(_ft_norm, 'normalise') else None
            except Exception:
                _norm_fn = None
            try:                                                          # L3
                _sr_blocks = bc.parse_image_analysis_blocks(
                    src.get('section_rules_text', '') or '')
                _by_sub = {}
                _ri_q = src.get('figural_record_integrity') or {}
                _ri_skipped = []
                for _qn, _ty in _fig_types.items():
                    if str(_qn) in _ri_q:
                        # v2.33 — an annotated question (legacy_* / legacy_unlabelled) is a
                        # DISCLOSED record, not a generated type: never judged against the
                        # profile (it would read as a stray type and FAIL a resumed paper).
                        _ri_skipped.append(f'Q{_qn}({_ri_q[str(_qn)]})')
                        continue
                    _sid = _fig_subs.get(str(_qn))
                    if _sid:
                        _by_sub.setdefault(_sid, []).append(
                            (_norm_fn(_ty) or _ty) if _norm_fn else _ty)
                if _ri_skipped:
                    print('[A-FIGPROFILE] annotated question(s) excluded from the profile check '
                          '(disclosed in §FOOTER-FT): ' + _flist(_ri_skipped))
                _fig_bad, _fig_ok, _fig_skip, _fig_thin = [], 0, 0, []
                # v2.33 (E3) — a Step-6 text_disclosed fallback subtopic renders TEXT and
                # therefore has no figure record; say so, with the reason, so its absence
                # from _by_sub is a PRINTED skip and never a silent one.
                _fb = ((src.get('blueprint') or {}).get('figural_fallbacks') or {}) if isinstance(src.get('blueprint'), dict) else {}
                for _sid, _tys in sorted(_fb.items()):
                    print(f'[A-FIGPROFILE] {_sid}: skipped — allocated TEXT by Step 6 KIND-COVERAGE '
                          f'(dominant type(s) {_tys} unsupported; policy text_disclosed). Disclosed in §FOOTER-FT.')
                    if _sid in _by_sub:
                        _fig_bad.append(f'{_sid}: a text_disclosed fallback subtopic carries a figure record '
                                        f'({len(_by_sub[_sid])} figural question(s)) — it must render TEXT')
                for _sid, _gen_types in sorted(_by_sub.items()):
                    if _sid in _fb:
                        continue
                    try:
                        _prof = bc.figural_generation_profile(_sr_blocks.get(_sid), normalise=_norm_fn)
                    except TypeError:                       # pre-v1.28 engine: no normalise=
                        _prof = bc.figural_generation_profile(_sr_blocks.get(_sid))
                    _verdict, _detail = bc.check_figural_conformance(_gen_types, _prof)
                    if _verdict == 'FAIL':
                        _fig_bad.append(f'{_sid}: {_detail}')
                    elif _verdict == 'PASS':
                        _fig_ok += 1
                    else:
                        _fig_skip += 1
                        if str(_detail).startswith('thin profile'):
                            _fig_thin.append(f'{_sid}: {_detail}')       # R0.5a T4 — disclosed, not binding
            except Exception as _e:
                _warn('A-FIGPROFILE',
                      'blueprint_core raised during conformance evaluation — '
                      f'figure-profile conformance NOT CHECKED ({type(_e).__name__}: '
                      f'{_e}). Logged skip; audit continues (RA-9).')
            else:
                if _fig_bad:
                    _fail('A-FIGPROFILE',
                          'generated figure types do not match the measured PYQ profile — '
                          + _flist(_fig_bad, sep=' | '))
                elif not _by_sub and _ri_skipped:
                    _warn('A-FIGPROFILE',
                          f'every figural question of this paper is annotated ({len(_ri_skipped)}) — '
                          f'profile conformance NOT AUDITABLE; disclosed in §FOOTER-FT.')
                elif not _by_sub:
                    # 0/0 is NOT evidence of conformance (edge case 6). The registry
                    # carried object_types but no usable subtopic_ids, so nothing was
                    # actually judged. Reporting _ok here would claim coverage the
                    # gate never had.
                    _warn('A-FIGPROFILE',
                          'registry carries object_types but no usable subtopic_ids — '
                          '0 subtopic(s) evaluated; conformance NOT ESTABLISHED '
                          '(manifest incomplete).')
                else:
                    _ok('A-FIGPROFILE',
                        f'{_fig_ok} subtopic(s) conform to the measured figure profile; '
                        f'{_fig_skip} skipped (no usable profile — EC-V18).')
                if _fig_thin and not _fig_bad:
                    _warn('A-FIGPROFILE', 'thin figure profile(s) not binding (fewer past figures than a dominant '
                                          'type needs) — ' + _flist(_fig_thin, sep=' | '))
    # ── A-FIGTYPE-KIND (v2.32, GAP-2026-11-01 LAW F2.1) ──────────────────────
    # A figure record must agree with ITSELF: the object_type label, the problem
    # semantic object's kind and the FigureSpec class name one registry row. The
    # reference registry held 287 'reaction_scheme' labels over STRUCTURE objects and
    # 44 REACTION objects without '>>', and no gate read the contradiction because
    # each half was audited alone. Delegated to bc.check_figural_conformance(records)
    # with figure_types' checkers INJECTED (thin core never imports the registry).
    gate_figtype_kind(src, _fig_types, _fig_evidence)

    # v2.4: A-FIGTEXT-PROSE — figure-reference text in zero-image blocks
    if figtext_prose:
        _fail('A-FIGTEXT-PROSE',
              'Q-block references a figure but contains 0 images — '
              'render the figure or replace the subtopic (S7-NEW-B): '
              + _flist(figtext_prose))
    elif _fig_ref_why:
        # v2.21.8 (RA-9) — the detector could not run for this exam. Reporting OK
        # here would be a FALSE ASSURANCE: it would claim "no figure-reference
        # prose" on a paper the gate never examined. Say so, and name the fix.
        _warn('A-FIGTEXT-PROSE', _fig_ref_why)
    else:
        _ok('A-FIGTEXT-PROSE', 'no figure-reference prose in zero-image blocks.')

    # ── v2.11 FIGURE CONFORMANCE — 13 gates (GAP-2026-07-29-FIG-R2; +A-FIGACCENT v2.25, GAP-2026-08-07-FIGACCENT) ──
    # Every check below is DETERMINISTIC arithmetic over the saved PNG and its
    # FigureSpec sidecar, and is therefore legal inside this python block. This
    # is the correction to the reasoning that let the defect ship: A-FIGPROFILE
    # rightly declines pixels because "does this depict a micrograph" needs a
    # view() (CLASS T), and that one true fact was generalised to every figure
    # property. None of these twelve needs eyes.
    #
    # SEVERITY. No colour condition may EVER halt a run (owner directive; and
    # CLAUDE.md: "A CLASS T failure must be LOUD, and must NOT halt... Silence is
    # the defect; a halt is not the remedy"). fc.triage() sorts findings into
    # AMBER / VOID_ITEM / BLOCKING, applies EC-V18 legacy tolerance, and NEVER
    # raises. A grey figure is a DEGRADED paper, never a void one.
    # ── FIX GAP-2026-08-01-FIGPROFILE-ENGINE-BINDING (D3) — v2.12 ────────────
    # except Exception, not except ImportError: a TRUNCATED figural_core.py
    # raises SyntaxError and the old guard let it kill the run — the same crash
    # path D1 produced, one engine over.
    try:
        import figural_core as fc
    except Exception as _e:
        fc = None
        _fc_why = f'{type(_e).__name__}: {_e}'
    else:
        _fc_why = ''
    if fc is None:
        # LOUD DEGRADATION, ONE LINE PER GATE (D3). Until v2.12 a single
        # self-naming A-FIGSCALE WARN stood in for all twelve, so ELEVEN gates —
        # including A-FIGMONO (VOID_ITEM, an answer-cue leak) and A-FIGDEGEN
        # (BLOCKING) — vanished from STDOUT with no line at all. A reader could
        # not tell they had not been evaluated. That is precisely the silence
        # CLAUDE.md forbids: "Silence is the defect; a halt is not the remedy."
        # Emitting all twelve also makes the printed gate roster INVARIANT
        # regardless of environment, which restores §R15 reproducibility and
        # makes the gate count itself a usable integrity signal.
        for _g in ('A-FIGSCALE', 'A-FIGLABEL', 'A-FIGDPI', 'A-FIGDEGEN',
                   'A-FIGMONO', 'A-FIGOPTUNIF', 'A-FIGCOLOUR', 'A-FIGACCENT',
                   'A-FIGCVD',
                   'A-FIGSERIES', 'A-FIGGLYPH', 'A-FIGALT', 'A-FIGLABELPX',
                   # v2.34 GAP-2026-11-02
                   'A-FIGMARK', 'A-FIGOVERPRINT', 'A-FIGOVERPRINTLEGACY',
                   'A-FIGBONDORDER', 'A-FIGBONDORDERLEGACY', 'A-FIGLABELRASTER',
                   # v2.40 GAP-2026-11-10 (figural_core v5.97)
                   'A-ORGPROOF'):
            _warn(_g, 'figural_core engine unavailable — gate NOT RUN '
                      f'(dependency degraded: {_fc_why}).')
    else:
        _fig_specs = src.get('figure_specs') or {}
        _amber, _void, _block = [], [], []
        _seen, _legacy_n = 0, 0
        _declared, _unusable = 0, 0
        _opt_sets = {}          # v2.25: question -> [option FigureSpec, ...]
        # v2.34: the exam's FIGURE_STYLE_PROFILE extends the site-naming lexicon
        # G-FIGMARK reads (Step 5 measured it from the exam's own stems).
        try:
            _lex_extra = (fc.load_style_profile(src.get('rules_txt') or '')
                          .get('site_mark_lexicon_extra') or [])
        except Exception:
            _lex_extra = []
        for _blk in blocks:
            for _img in (getattr(_blk, 'images', None) or []):
                _declared += 1
                _png = _img.get('path')
                if not _png:
                    continue
                _spec = resolve_figure_spec(_img, _fig_specs)
                # ── v2.13: PER-FIGURE L3 GUARD (the three-layer pattern v2.12
                # established for blueprint_core, applied to figural_core's
                # PER-ITEM calls). The spec now arrives from the REGISTRY, i.e.
                # from outside this process, and a partially-recorded one raises:
                # render_figure() mutates font_pt_native/png_px/placement_scale
                # only after it reads the artefact back, so a render that died
                # mid-way leaves a spec whose shape the gates index into. Caught
                # empirically — one such figure raised TypeError out of
                # g_figlabel(), _safe_gate() converted it to A-GATEERROR, and the
                # WHOLE A-IMAGES gate died: TWELVE gate lines vanished and the
                # roster fell from 47 to 36, breaking the §R15 invariance v2.12
                # had just restored. One bad figure must never cost eleven other
                # gates their verdict. Skipped figures are counted and REPORTED,
                # never silently dropped.
                try:
                    # figural_core < v5.89 (stale engine) has no lexicon_extra — decided
                    # from the SIGNATURE, so a TypeError raised INSIDE a current engine is
                    # never mistaken for an old signature (it reaches the except below).
                    if 'lexicon_extra' in inspect.signature(fc.audit_figure).parameters:
                        _hard, _warns = fc.audit_figure(_spec, _png,
                                                        descr=_img.get('descr'),
                                                        lexicon_extra=_lex_extra)
                    else:
                        _hard, _warns = fc.audit_figure(_spec, _png,
                                                        descr=_img.get('descr'))
                    _t = fc.triage(_hard + _warns, _spec)
                    _leg = bool(fc.is_legacy(_spec))
                except Exception:
                    _unusable += 1
                    continue
                # v2.34: item findings for the S13-2F sweep (repairable per item)
                if not _leg:
                    _qq = (_spec or {}).get('question') if isinstance(_spec, dict) else None
                    if _qq is None:
                        _qq = getattr(_blk, 'qnum', None)
                    for _sev_k in ('VOID_ITEM', 'BLOCKING'):
                        for _f in _t[_sev_k]:
                            _item(fc.audit_gate_id(_f), _qq, _f, _sev_k)
                    for _f in _t['AMBER']:
                        _amber_item(fc.audit_gate_id(_f), _qq, _f)
                _seen += 1
                if _leg:
                    _legacy_n += 1
                if (isinstance(_spec, dict) and str(_spec.get('role', '')).startswith('option')
                        and _spec.get('question') is not None):
                    # a spec without a question number cannot be placed in a set
                    _opt_sets.setdefault(_spec.get('question'), []).append((_spec, _png))
                # v2.13: carry (finding, legacy?) so a gate can distinguish
                # "this v5.33+ render regressed" from "this pre-v5.33 render has
                # no sidecar to check against" — see _fig_verdict.
                _amber += [(_f, _leg) for _f in _t['AMBER']]
                _void += [(_f, _leg) for _f in _t['VOID_ITEM']]
                _block += [(_f, _leg) for _f in _t['BLOCKING']]

        # Emit one verdict per gate id, mapped engine G-*/W-* -> catalogue A-*.
        # ── v2.25 (GAP-2026-08-30-FITTER-ASPECT): SET-LEVEL gates. G-FIGOPTUNIF,
        # G-FIGOPTWINDOW and G-FIGOPTELEM take the whole option set of a
        # question; audit_figure() is per figure and never emits them, so on
        # v2.13-v2.24 their verdict lines were VACUOUS ("N conform" on a gate
        # that had run on nothing). They are evaluated here, per question, on
        # the same specs the per-figure pass read.
        for _q, _pairs in sorted(_opt_sets.items(), key=lambda kv: str(kv[0])):
            if len(_pairs) < 2:
                continue
            _sset = [p[0] for p in _pairs]
            _spng = [p[1] for p in _pairs]
            for _gname, _args in (('g_figoptunif', (_sset, _spng)),
                                  ('g_figoptwindow', (_sset,)),
                                  ('g_figoptelem', (_sset,))):
                _gfn = getattr(fc, _gname, None)
                if not callable(_gfn):
                    continue
                try:
                    _sf = list(_gfn(*_args) or [])
                    _st = fc.triage(_sf, _sset[0])
                    _sl = bool(fc.is_legacy(_sset[0]))
                except Exception as _se:
                    # A set gate that cannot run is REPORTED on its own line —
                    # never folded into the per-figure coverage counter.
                    _amber.append((f'G-{_gname[2:].upper()}: set for Q{_q} could not be '
                                   f'evaluated ({type(_se).__name__}: {_se})', False))
                    continue
                _amber += [(_f, _sl) for _f in _st['AMBER']]
                _void += [(_f, _sl) for _f in _st['VOID_ITEM']]
                _block += [(_f, _sl) for _f in _st['BLOCKING']]
                if not _sl:
                    for _sev_k in ('VOID_ITEM', 'BLOCKING'):
                        for _f in _st[_sev_k]:
                            _item(fc.audit_gate_id(_f), _q, _f, _sev_k)
                    for _f in _st['AMBER']:
                        _amber_item(fc.audit_gate_id(_f), _q, _f)

        _by_gate = {}
        for _sev, _findings in (('BLOCKING', _block), ('VOID_ITEM', _void),
                                ('AMBER', _amber)):
            for _f, _leg in _findings:
                _e = _by_gate.setdefault(fc.audit_gate_id(_f), (_sev, [], []))
                _e[1].append(_f)
                _e[2].append(_leg)

        # Each gate is emitted by an EXPLICIT call with a LITERAL id. Check
        # M-GATE discovers emitted gates statically, so a loop over a variable
        # gate id is invisible to it and the catalogue would read as unemitted.
        # v2.13: coverage suffix — an incomplete sweep is stated on EVERY gate's
        # own line, so no verdict can be read as fuller coverage than it had.
        _cov = (f' [coverage: {_seen}/{_declared} evaluated; {_unusable} skipped — '
                f'unusable FigureSpec]') if _unusable else ''

        def _fig_verdict(gid, bucket):
            if gid not in bucket:
                # ── v2.13 (D3): 0 EVALUATED IS NOT EVIDENCE OF CONFORMANCE ──
                # This gate family printed "0 figure(s) conform." on EVERY paper
                # in EVERY exam from v2.11 to v2.12.1, because Block.images was
                # never populated. Zero-of-zero is the same false-clean the v2.12
                # A-FIGPROFILE edge case 6 already rejects; the rule is applied
                # here too, and for the same reason.
                if not _declared:
                    _ok(gid, 'no inline drawings in the paper; dormant.')
                elif not _seen:
                    _warn(gid, f'{_declared} inline drawing(s) present but 0 could be '
                               f'evaluated — conformance NOT ESTABLISHED (coverage gap, '
                               f'not a pass). Check A-ZIP and the registry '
                               f'figure_specs, then re-run.')
                elif _unusable:
                    _warn(gid, f'{_seen} figure(s) conform, but coverage is INCOMPLETE'
                               + _cov + ' — not a full pass; re-render those figures '
                               f'(Step 7 v5.34+) for full coverage.')
                else:
                    _ok(gid, f'{_seen} figure(s) conform'
                             + (f' ({_legacy_n} legacy, EC-V18).' if _legacy_n else '.'))
                return
            _sev, _msgs, _legs = bucket[gid]
            _detail = _flist(_msgs, sep=' | ')
            # v2.13: a MIXED paper (some figures carry a sidecar, some do not)
            # must not report one number for two different populations — the
            # operator acts on this line, and "56 figure(s)" when one regressed
            # and 55 are merely old sends them to the wrong repair.
            _nl = sum(1 for _x in _legs if not _x)
            _lg = len(_legs) - _nl
            _mix = (f' (+{_lg} pre-v5.33 figure(s) reported under EC-V18, not '
                    f'blocking)') if _lg else ''
            # ── v2.13 (D3): EC-V18 IS A DELIVERY TOLERANCE, NOT ONLY A SEVERITY
            # RELABEL. The spec's EC-V18 clause is explicit and non-negotiable:
            # output with no FigureSpec sidecar predates Step 7 v5.33, so roughly
            # 200 existing exams "keep auditing AND DELIVERING untouched while the
            # defect is reported loudly on every one." A _fail() here exits
            # non-zero, and MANDATE D requires exit 0 to certify — so emitting
            # FAIL for a legacy-only finding would have converted this coverage
            # fix into an estate-wide delivery outage the moment the gates stopped
            # being vacuous. A legacy figure cannot be repaired at Step 8 (Step 8
            # cannot retro-fit a sidecar onto an already-rendered paper), which is
            # precisely the "genuinely-not-fixable diagnostic" S5-4 admits as an
            # ACCEPTED WARN. It stays LOUD, it forces the amber footer, it is
            # recorded as a §R13 limitation — it simply does not block a paper
            # whose only sin is being older than the contract.
            if all(_legs):
                _warn(gid, f'DEGRADED, NOT VOID — {len(_msgs)} pre-v5.33 figure(s) carry '
                           f'no FigureSpec sidecar (EC-V18 legacy): reported, amber '
                           f'footer applies, delivery NOT blocked; record as a §R13 '
                           f'limitation. Re-run Step 7 v5.34+ for full coverage.'
                           + _cov + f' {_detail}')
                return
            if _sev == 'BLOCKING':
                _fail(gid, f'RENDERER-CONTRACT REGRESSION on v5.33+ output — '
                           f'{_nl} figure(s) carrying a FigureSpec' + _mix
                           + ':' + _cov + f' {_detail}')
            elif _sev == 'VOID_ITEM':
                # v2.34 (GAP-2026-11-02 G5): never "drop" — the item is REPAIRED in
                # place through the ladder at S13-2F (MockTestCreate §Q8b-LADDER).
                _fail(gid, f'ITEM DEFECT — {len(_msgs)} item(s) must be REPAIRED through '
                           f'the ladder (S13-2F; entry rung bc.LADDER_ENTRY_RUNG), never '
                           f'dropped; the paper continues:'
                           + _cov + f' {_detail}')
            else:
                # AMBER. v2.34 (GAP-2026-11-02 G1): a WARN line, NOT a FAIL — a FAIL
                # made the auditor exit 1 and S13-4c stopped the run, contradicting
                # Q8b "ALWAYS complete". The amber delivery footer is driven by the
                # S13-2F certificate's amber_notes (Framework_DeliveryFooter §5).
                _warn(gid, f'AMBER — DEGRADED, NOT VOID — delivery continues under an '
                           f'amber footer; {_nl} figure(s) carrying a FigureSpec'
                           + _mix + ':' + _cov + f' {_detail}')

        _fig_verdict('A-FIGSCALE', _by_gate)
        _fig_verdict('A-FIGLABEL', _by_gate)
        _fig_verdict('A-FIGDPI', _by_gate)
        _fig_verdict('A-FIGDEGEN', _by_gate)
        _fig_verdict('A-FIGMONO', _by_gate)
        _fig_verdict('A-FIGOPTUNIF', _by_gate)
        _fig_verdict('A-FIGCOLOUR', _by_gate)
        _fig_verdict('A-FIGACCENT', _by_gate)
        _fig_verdict('A-FIGCVD', _by_gate)
        _fig_verdict('A-FIGSERIES', _by_gate)
        _fig_verdict('A-FIGGLYPH', _by_gate)
        # v2.25: the v5.55/v5.57 geometry gates and the v5.80 colour-role gates
        # were evaluated by audit_figure() and then DROPPED here (no verdict
        # line) from v5.55 (2026-08-19) to v2.24 — delivered papers carried
        # BLOCKING-class G-FIGFIT / G-FIGINK findings Step 8 never printed.
        _fig_verdict('A-FIGFIT', _by_gate)
        _fig_verdict('A-FIGCOLLIDE', _by_gate)
        _fig_verdict('A-FIGINK', _by_gate)
        _fig_verdict('A-FIGINKPX', _by_gate)
        _fig_verdict('A-FIGFITPX', _by_gate)
        _fig_verdict('A-FIGOPTWINDOW', _by_gate)
        _fig_verdict('A-FIGTEXTINK', _by_gate)
        _fig_verdict('A-FIGSERIESCAP', _by_gate)
        _fig_verdict('A-FIGFILLADJ', _by_gate)
        _fig_verdict('A-FIGCOLOURCONTENT', _by_gate)
        _fig_verdict('A-FIGOPTELEM', _by_gate)
        _fig_verdict('A-FIGALT', _by_gate)
        _fig_verdict('A-FIGLABELPX', _by_gate)
        # v2.34 GAP-2026-11-02 (figural_core v5.89)
        _fig_verdict('A-FIGMARK', _by_gate)
        _fig_verdict('A-FIGOVERPRINT', _by_gate)
        _fig_verdict('A-FIGOVERPRINTLEGACY', _by_gate)
        _fig_verdict('A-FIGBONDORDER', _by_gate)
        _fig_verdict('A-FIGBONDORDERLEGACY', _by_gate)
        _fig_verdict('A-FIGLABELRASTER', _by_gate)
        # v2.40 GAP-2026-11-10 (figural_core v5.97): organic figure identity / vision / gates proofs
        _fig_verdict('A-ORGPROOF', _by_gate)

        # v2.13: the EC-V18 legacy count was previously emitted as a SECOND
        # A-FIGDPI line, which breaks the v2.12 roster rule ("EVERY gate prints
        # EXACTLY ONE line on EVERY run") and would have made the gate count
        # stop being a usable integrity signal the moment _seen became non-zero.
        # It was unreachable while Block.images was empty; now that figures are
        # actually evaluated it is folded into each gate's own single verdict.


def gate_optref(blocks, src):
    """A-OPTREF (machine half): if a stem references a terminal/escape option,
    that option must be present in the option set."""
    rt = src['rules_txt']
    # Read escape tokens from section_rules (RA-9) as PRIMARY; English defaults as FALLBACK.
    extra = re.findall(r'(?:none_of_above_permitted|escape_option_tokens)\s*[:=]\s*(.+)', rt, re.I)
    if extra:
        # section_rules declared exam-specific escape tokens — merge with defaults.
        tokens = [t.strip() for e in extra for t in e.split(',')]  + list(ESCAPE_TOKENS_DEFAULT)
    else:
        tokens = list(ESCAPE_TOKENS_DEFAULT)
    # Escape-reference phrases: if the WHOLE phrase appears in the stem, the stem is
    # referencing the escape option that phrase implies. Read from section_rules (RA-9);
    # English defaults as fallback.
    ref_phrases = src.get('escape_reference_phrases',
                          [r'if there is no error'])
    miss = []
    for b in blocks:
        stem = block_stem_text(b)
        # v2.21.7 (SEC-2) — _label_paras, not option_paras. option_paras was built
        # on OPT_RE, so on a FIGURAL block it saw only the text-bearing options and
        # missed every bare-label image option (measured: 1 seen where 4 exist). A
        # figural stem carrying an escape token ("None of these") would then be
        # reported as referencing an ABSENT option and FAIL A-OPTREF on a correct
        # paper. o[2] is the text AFTER the label in both helpers, so the escape
        # token search is unchanged — and now cannot match the label itself.
        opts = [o[2].lower() for o in _option_rows_for(b, src)]   # v2.52 P-A5: escape options among the real options
        for tok in tokens:
            # MODE 1: a select/mark/choose verb near the escape token in the stem.
            triggered = bool(re.search(r'(select|mark|choose).{0,40}' + tok, stem, re.I))
            # MODE 2: a direct escape-reference phrase in the stem that implies this token.
            if not triggered:
                for phrase in ref_phrases:
                    if re.search(phrase, stem, re.I) and re.search(tok, phrase, re.I):
                        triggered = True
                        break
            if triggered:
                present = any(re.search(tok, o, re.I) for o in opts)
                if not present:
                    miss.append(f'Q{b.qnum}')
                break
    (_ok if not miss else _fail)('A-OPTREF',
        'escape-option references are satisfied.' if not miss else
        'stem references an absent escape/terminal option: ' + _flist(miss))


def gate_encoding_script(doc, src):
    full = '\n'.join(para_text(obj) for kind, obj in iter_block_items(doc) if kind == 'p')
    if '�' in full:
        _fail('A-ENCODING', 'U+FFFD replacement character present (encoding corruption).')
    else:
        _ok('A-ENCODING', 'no U+FFFD replacement characters.')
    if src['language'] == 'english':
        # Flag only RUNS (>=2) of foreign-SCRIPT letters (Devanagari, Cyrillic, CJK,
        # Arabic, ...). Accented Latin (café, résumé) and Greek math symbols
        # (alpha, beta, theta) are LEGITIMATE on an english exam and must not be
        # flagged. Isolated symbols never trip the gate; only a multi-letter
        # foreign-script word does (the copy-paste-corruption signature).
        def _foreign_letter(ch):
            if ord(ch) <= 0x7F or not ch.isalpha():
                return False
            try:
                nm = unicodedata.name(ch, '')
            except ValueError:
                nm = ''
            return not (nm.startswith('LATIN') or nm.startswith('GREEK'))
        run = 0; hits = []
        for ch in full:
            if _foreign_letter(ch):
                run += 1
                if run == 2:
                    hits.append(ch)
            else:
                run = 0
        if hits:
            _fail('A-SCRIPT', f'foreign-script word(s) on an english exam '
                              f'(copy-paste corruption?): {len(hits)} run(s).')
        else:
            _ok('A-SCRIPT', 'no foreign-script text (accented Latin / Greek symbols OK).')
    else:
        _ok('A-SCRIPT', f"language={src['language']}: non-Latin script permitted.")


def _own_stem_slice(reg, pid, n_stems):
    """v2.31 — (slices, exact) for paper `pid`'s committed stems inside
    registry.stem_texts: `slices` is a list of (start, end); None when they cannot be
    located. stem_texts is appended by every S13-4 commit in session_log order, so when
    the ledger is CONSISTENT (every session_log entry carries an int questions_added
    and they sum to len(stem_texts)) every slice is exact (`exact` True) — ALL of them:
    a pre-v5.54 registry can hold two session_log entries for one re-committed paper,
    and both builds are its own. Otherwise only the LAST commit is locatable — it is
    always the tail of stem_texts — and `exact` is False: other copies of this paper's
    stems may sit elsewhere in the ledger (an earlier commit of the same paper whose
    session_log entry was replaced by v5.54's dedupe)."""
    sl = [e for e in (reg.get('session_log') or []) if isinstance(e, dict)]
    qa = [e.get('questions_added') for e in sl]
    if sl and all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in qa) \
            and sum(qa) == n_stems:
        out, start = [], 0
        for e, k in zip(sl, qa):
            if _ac_entry_pid(e) == pid:
                out.append((start, start + k))
            start += k
        return (out, True) if out else None
    if sl and _ac_entry_pid(sl[-1]) == pid and isinstance(qa[-1], int) \
            and not isinstance(qa[-1], bool) and 0 <= qa[-1] <= n_stems:
        return ([(n_stems - qa[-1], n_stems)], False)
    return None


C_ADUP_FIRST_PAPER = True       # v2.53 T-9 (R1.3.3): A-DUP on a series' first paper is OK, not "stem_texts empty"


def gate_dup(blocks, src):
    """A-DUP — exact / near (Jaccard >= 0.75) duplication of this paper's stems against
    every OTHER paper's stems in registry.stem_texts.

    v2.31 (GAP-2026-10-09-PAPER-SIZE-SERIES-AGNOSTIC): WHICH stems are "this paper's".
    Pre-v2.31 the last `total_questions` stems were always dropped as "mock N". That
    holds only AFTER this paper is committed (S13-4c). On every per-batch run and at
    S13-2 the registry does not yet hold this paper, so the cut removed the PREVIOUS
    paper's last stems (a whole preceding mock at S13-2) from the comparison — a
    repeat of it surfaced only after S13-4, with the registry already written.
    Now: not yet committed → compare against ALL stems; committed → drop exactly its
    own slice(s) (_own_stem_slice). When the slice cannot be located exactly (an
    inconsistent ledger: a re-committed paper whose earlier stems are still in the
    append-only ledger but whose session_log entry was replaced), exact copies of its
    own stems are dropped too — that residue is this paper's, not a repeat. With an
    exact ledger nothing else is dropped: a copy of this paper's stem inside ANOTHER
    paper's slice is a genuine cross-paper repeat and FAILs. No paper number (--mockN
    absent) or a registry with no ledgers at all → the pre-v2.31 rule, unchanged."""
    reg = src['registry']; tq = src['total_questions']
    stems_all = reg.get('stem_texts', [])
    if not stems_all and _qq_bc().series_dedup_covers(reg):     # v2.52 C3 (R1.3.1)
        _ok('A-DUP', 'cross-paper dedup by the series registry (F-06/F-07) for '
                     f"{len(reg.get('papers_completed') or [])} earlier paper(s); the L1 stem ledger is not used by "
                     'Step 7.')
        return
    if not stems_all and C_ADUP_FIRST_PAPER:            # v2.53 T-9 (R1.3.3): nothing earlier to compare with
        _pid_d = _this_paper_id(src)
        _earlier = [p for p in (reg.get('papers_completed') or reg.get('mocks_completed') or []) if str(p) != str(_pid_d)]
        if not _earlier:
            _ok('A-DUP', 'no earlier paper in this series — nothing to deduplicate against.')
            return
    if not stems_all or tq is None:
        _warn('A-DUP', 'registry stem_texts empty or total_questions unknown; '
                       'cross-mock dedup skipped.')
        return
    norm = lambda s: re.sub(r'\s+', ' ', s).strip().lower()
    pid = _this_paper_id(src)
    committed = _paper_committed(reg, pid)
    if committed is None:
        prior = stems_all[:max(0, len(stems_all) - tq)]   # pre-v2.31 rule (no identity / ledger)
    else:
        if not committed:
            prior = list(stems_all)                       # this paper is not in the registry yet
        else:
            _loc = _own_stem_slice(reg, pid, len(stems_all))
            if _loc is None:                              # committed, slice not locatable:
                _bp_tq = (src.get('blueprint') or {}).get('total_questions') or tq
                _loc = ([(max(0, len(stems_all) - int(_bp_tq)), len(stems_all))], False)  # pre-v2.31 tail cut
            sls, _exact = _loc
            _mine = set(i for a, b in sls for i in range(a, b))
            own = set() if _exact else set(norm(stems_all[i]) for i in _mine)
            prior = [x for i, x in enumerate(stems_all) if i not in _mine and norm(x) not in own]
    if not prior:
        _ok('A-DUP', 'no prior-mock stems in registry (first mock or registry holds only mock N); cross-mock dedup vacuous.')
        return
    prior_norm = set(norm(s) for s in prior)
    prior_tokens = [set(norm(s).split()) for s in prior]
    exact, near = [], []
    for b in blocks:
        stem = norm(block_stem_text(b))
        if not stem:
            continue
        if stem in prior_norm:
            exact.append(f'Q{b.qnum}')
            continue
        toks = set(stem.split())
        if toks:
            for pt in prior_tokens:
                if pt:
                    j = len(toks & pt) / len(toks | pt)
                    if j >= 0.75:
                        near.append(f'Q{b.qnum}')
                        break
    (_ok if not exact and not near else _fail)('A-DUP',
        'no cross-mock stem duplication.' if not exact and not near else
        f'exact={_flist(exact)} near={_flist(near)} (vs prior mocks).')


def gate_specfaith(blocks, src):
    """A-FIGSPECLABEL (v2.24.0, RELEASE C) — DOES THE SPEC DESCRIBE THE FIGURE?

    FOUND ON REAL DELIVERED OUTPUT (IIT_JAM_BIOTECHNOLOGY M01): all 57 FigureSpec
    records carry series labels 'Series 1' / 'Series 2' — matplotlib's DEFAULTS —
    while the rendered PNGs carry the real names the stems depend on ('P', 'F',
    'S', 'No inhibitor'), confirmed by ink-width template matching against
    references rendered at the spec's own font_pt_native.

    WHY A PLACEHOLDER LABEL IS A DEFECT WHICHEVER WAY IT RESOLVES:
      (a) if the placeholder WAS rendered, the question is UNANSWERABLE — a stem
          naming curves 'P' and 'Q' against a legend reading 'Series 1'/'Series 2'
          gives the candidate no way to map either curve; or
      (b) if the placeholder was NOT rendered — the case measured here — the SPEC
          IS UNFAITHFUL TO THE RENDER, and A-FIGSERIES / A-FIGGLYPH audit against
          it. Those gates then validate fiction and report conformance they never
          established. Any downstream consumer trusting spec labels is wrong too.

    THE CHECK IS PURE DATA — no pixel analysis, so it cannot inherit the fragility
    of image measurement (a legend locator built for this defect gave inconsistent
    widths and was discarded). It asks only whether a label is a generator default.
    AMBER by construction (v2.22.0 rule: a NEW gate never enters at a severity that
    can halt a paper, because the deployed operator cannot adjudicate anything).
    Exam-agnostic: the patterns are GENERATOR defaults, not exam values, and
    section_rules may extend them via figure_label_placeholders.
    """
    specs = src.get('figure_specs') or {}
    if not specs:
        _ev = src.get('_figure_evidence') or figure_evidence(src, 0)
        if _ev.get('n', 0) > 0:
            _warn('A-FIGSPECLABEL',
                  f'paper has {_ev["n"]} figural question(s) ({_ev["why"]}) but the registry '
                  f'carries no figure_specs — label placeholders NOT AUDITED (v2.32, LAW F3.3).')
        else:
            _ok('A-FIGSPECLABEL', 'no figural questions and no figure_specs — dormant '
                                  '(pre-v5.34 registry or text paper; nothing to check).')
        return
    extra = tuple(src.get('figure_label_placeholders') or ())
    pats = [re.compile(_p, re.I) for _p in (
        r'^\s*series\s*[-_ ]?\d+\s*$',
        r'^\s*(data|line|curve|trace|set|group)\s*[-_ ]?\d+\s*$',
        r'^\s*s\d+\s*$',
        r'^\s*(label|untitled|unnamed|todo|tbd|xxx|placeholder)\s*[-_ ]?\d*\s*$',
        r'^\s*$',
    ) + extra]
    bad = []
    for name, sp in sorted(specs.items()):
        series = sp.get('series') or []
        if (sp.get('key_mode') or 'none') == 'none' and len(series) < 2:
            continue
        for ser in series:
            lab = str(ser.get('label') or '')
            if any(_p.match(lab) for _p in pats) or lab.strip() == str(ser.get('id') or ''):
                bad.append(f'Q{sp.get("question")}:{name}:{lab or "<empty>"}')
    if bad:
        _warn('A-FIGSPECLABEL',
              f'{len(bad)} FigureSpec series label(s) are GENERATOR DEFAULTS, not the '
              'names the stem refers to. Either the placeholder was rendered (the '
              'question is unanswerable) or the spec is unfaithful to the render (and '
              'A-FIGSERIES / A-FIGGLYPH are auditing fiction). MECHANICAL REMEDY: '
              're-emit these figures through Step 7 S10-8 with series labels bound to '
              "the stem's own names, so the spec records what was drawn: "
              + _flist(sorted(set(bad))))
    else:
        _ok('A-FIGSPECLABEL', f'{len(specs)} figure spec(s): every keyed series carries '
                              'a stem-meaningful label (no generator defaults).')


# MATHEMATICAL domains — these are properties of the QUANTITIES THEMSELVES, not of
# any exam, syllabus or board (RA-9 is about exam values; the range of a cosine is
# not one). Each entry: (stem trigger regex, (lo, hi), inclusive?, display name).
# section_rules may extend via option_domain_rules; it may not silently shrink them.
OPTION_DOMAINS = (
    (r'\beccentricit(y|ies)\b(?=.*\bellipse\b)', (0.0, 1.0), False, 'eccentricity of an ellipse'),
    (r'\bprobabilit(y|ies)\b',                     (0.0, 1.0), True,  'probability'),
    (r'\bmole\s+fraction\b',                      (0.0, 1.0), True,  'mole fraction'),
    (r'\b(correlation\s+coefficient|Pearson\'?s?\s+r)\b', (-1.0, 1.0), True, 'correlation coefficient'),
)


def gate_optdomain(blocks, src):
    """A-OPTDOMAIN (v2.24.0, RELEASE C) — DISTRACTORS OUTSIDE THE QUANTITY'S DOMAIN.

    FOUND ON REAL DELIVERED OUTPUT: a question asking for the ECCENTRICITY OF AN
    ELLIPSE offered four numeric options, TWO of them greater than 1. An ellipse
    has 0 < e < 1 by definition, so those two are impossible for ANY ellipse
    whatever the figure shows — a candidate who knows the definition discards half
    the option set without reading the figure, and a 4-way discrimination collapses
    to a coin flip. The key stayed uniquely correct, so this is a DISTRACTOR
    QUALITY defect (B-DISTRACT), not a wrong-answer defect.

    WHY IT GENERALISES, which is the reason it is worth a gate: the two impossible
    values were the RECIPROCALS of the two plausible ones (1/0.8 = 1.25, 1/0.6 =
    1.67). That is a distractor STRATEGY — invert the answer — and it is perfectly
    good for an UNBOUNDED quantity. Applied to a BOUNDED one it mechanically emits
    out-of-domain values. The same generator will therefore have produced the same
    defect wherever a bounded quantity met that strategy, across every exam.

    AMBER by construction. Fires only when the stem NAMES the quantity and EVERY
    option parses as a bare number, so a stem carrying units, ranges or symbolic
    options is never judged. Absent triggers ⇒ dormant.
    """
    rules = list(OPTION_DOMAINS)
    for r in (src.get('option_domain_rules') or ()):
        try:
            rules.append((r['pattern'], (float(r['lo']), float(r['hi'])),
                          bool(r.get('inclusive', True)), str(r.get('name', 'quantity'))))
        except Exception:
            continue
    _NUM = re.compile(r'^\s*[-+]?\d+(?:\.\d+)?\s*$')
    bad, checked = [], 0
    for b in blocks:
        stem = para_text(b.items[0][1]) if b.items else ''
        opts = [para_text(o) for k, o in b.items
                if k == 'p' and OPT_LABEL_RE.match(para_text(o))]
        if len(opts) < 2:
            continue
        vals = []
        for o in opts:
            body = OPT_LABEL_RE.sub('', o, count=1)
            if not _NUM.match(body):
                vals = None
                break
            vals.append(float(body.strip()))
        if not vals:
            continue
        for pat, (lo, hi), incl, nm in rules:
            if not re.search(pat, stem, re.I):
                continue
            checked += 1
            if incl:
                out = [v for v in vals if v < lo or v > hi]
            else:
                out = [v for v in vals if v <= lo or v >= hi]
            if out:
                bad.append(f'Q{b.qnum}({nm}: ' + ', '.join(f'{v:g}' for v in out) + ')')
            break
    if bad:
        _warn('A-OPTDOMAIN',
              f'{len(bad)} question(s) offer option value(s) OUTSIDE the mathematical '
              'domain of the quantity the stem names. Such options are eliminable by '
              'definition, so the effective option count is reduced and the item '
              'under-discriminates. MECHANICAL REMEDY: replace each out-of-domain '
              'value with an in-domain one derived from a plausible MISREADING (a '
              'reciprocal distractor is valid only for an UNBOUNDED quantity): '
              + _flist(bad))
    elif checked:
        _ok('A-OPTDOMAIN', f'{checked} numeric option set(s) with a named bounded '
                           'quantity: all values lie inside the domain.')
    else:
        _ok('A-OPTDOMAIN', 'no question names a bounded quantity with an all-numeric '
                           'option set — dormant.')


def gate_header(doc, blocks, src):
    # v2.7: A-HEADER INVERTED. The paper is questions-only (Step 7 R8b / G-PREQ1): NO
    # title/info/scoring/cover paragraph may sit before Q.1. Any non-blank paragraph before
    # Q.1 is a DEFECT → strip it in Phase 1 (CP-HEADER-STRIP). CATEGORY-C values
    # (marks/time/negative/options/total) are metadata, never printed — nothing to
    # figure-check. DORMANT only if section_rules EXAM_STRUCTURE declares paper_header_block.
    title_items, _ = parse_blocks(doc)
    title = ' '.join(para_text(obj) for kind, obj in title_items if kind == 'p').strip()
    if src.get('paper_header_block'):
        _ok('A-HEADER', 'pre-Q.1 header permitted (EXAM_STRUCTURE paper_header_block); dormant.')
    elif not title:
        _ok('A-HEADER', 'questions-only: no non-blank paragraph before Q.1.')
    else:
        _fail('A-HEADER', f'non-Q paragraph(s) before Q.1: "{title[:60]}". Strip the '
                          'pre-Q.1 title/info/scoring/cover block (CP-HEADER-STRIP) — the '
                          'paper is questions-only (R8b/G-PREQ1); marks/time/negative/'
                          'options/total are metadata, never printed.')


# ============================================================================
# TIER A — THE STEP-7 -> STEP-8 DOSSIER (v2.17)
#
# WHY THIS IS A REPAIR, NOT A FEATURE. Step 7 already records every fact below,
# and Framework_MockTestCreate.md says of concept_map: "The audit gates read it
# directly instead of re-deriving." audit_canonical.py has carried a --key
# consumer path since v2.4. But S0-1 never delivered the sidecar, so the producer
# wrote it, the consumer could read it, and the pipeline never connected them.
# Measured consequence on a real 60-Q paper: 0 of 60 concept_map entries reached
# Step 8; A-NAT-GRADE printed "dormant" on all ~200 exams; image_role defaulted
# for every question, false-flagging 27 of 33 figural blocks in A-FIGCOMP.
#
# THE LINE THAT KEEPS THIS HONEST:
#   HAND OVER FACTS STEP 7 RECORDED. NEVER HAND OVER JUDGMENTS STEP 7 REACHED.
# A fact is checkable against the artefact or the world (subtopic_id, qtype,
# image_role, the NAT grading transform). A judgment is the thing Step 8 exists to
# form (the answer, "this is unambiguous", "this figure is legible"). Tier A
# carries only facts; answers and answer_verified are REFUSED at load.
#
#   NO GATE MAY PASS ON DOSSIER EVIDENCE ALONE.
# The dossier can make a check cheaper or make a mismatch visible. It may never be
# the thing that certifies. Every consumer still grounds out in the paper — which
# is exactly why a dossier/paper disagreement is a FINDING, never a silent
# overwrite: it means Step 7's record disagrees with what Step 7 shipped.
# ============================================================================
DOSSIER_SCHEMA = 1
DOSSIER_FORBIDDEN = ('answers', 'answer_key', 'answer_verified', 'concept_text',
                     'derived_answer', 'correct_option')
DOSSIER_FACT_KEYS = ('subtopic_id', 'qtype', 'image_role', 'difficulty',
                     'stem_precision', 'nat_grading_type', 'nat_grading_value',
                     'ca_range', 'msq_instr_in_stem', 'nat_instr_in_stem')


class DossierError(Exception):
    """Refusal to accept a dossier. Names the reason; never fact content."""


def load_dossier(path, docx_path=None, exam=None, mockN=None):
    """Verify and load the Tier-A dossier. Returns (questions_dict, manifest).

    REFUSES — and the caller then runs exactly as it did before the dossier
    existed, which is the safe default — on: unknown schema, unparseable file,
    an identity mismatch (exam_code / mock / paper MD5), or ANY forbidden
    judgment key. The paper binding is the important one: a dossier from a
    different document would let Step 8 audit against facts describing another
    paper.
    """
    if not path or not os.path.exists(path):
        raise DossierError('not supplied')
    try:
        with open(path, encoding='utf-8') as fh:
            d = json.load(fh)
    except Exception as e:
        raise DossierError(f'unparseable ({type(e).__name__})')
    if d.get('schema') != DOSSIER_SCHEMA:
        raise DossierError(f'schema {d.get("schema")!r} != {DOSSIER_SCHEMA}')
    for k in DOSSIER_FORBIDDEN:
        if k in d:
            raise DossierError(
                f'carries a JUDGMENT key ({k!r}) — Tier A transports FACTS only. '
                f'Answers reach Step 8 through the sealed channel, never here.')
    if exam and d.get('exam_code') and d['exam_code'] != exam:
        raise DossierError(f'built for exam {d["exam_code"]!r}, not {exam!r}')
    if mockN is not None and d.get('mock') is not None and int(d['mock']) != int(mockN):
        raise DossierError(f'built for mock {d["mock"]}, not mock {mockN}')
    if not d.get('paper_md5'):
        raise DossierError('carries no paper_md5 binding — cannot be proven to '
                           'describe this paper')
    if docx_path and os.path.exists(docx_path) and _md5_file(docx_path) != d['paper_md5']:
        raise DossierError('paper MD5 mismatch — this dossier describes a DIFFERENT '
                           'document than the one being audited')
    qs = d.get('questions') or {}
    if not isinstance(qs, dict) or not qs:
        raise DossierError('no questions recorded')
    for q, e in qs.items():
        if not isinstance(e, dict):
            raise DossierError(f'Q{q}: entry is not an object')
        for k in DOSSIER_FORBIDDEN:
            if k in e:
                raise DossierError(f'Q{q}: carries a JUDGMENT key ({k!r})')
    return qs, d


def block_option_count(b, oc=0):
    """Options actually RENDERED in this block, counted EXACTLY as gate_options()
    counts them — SAME predicate, SAME trailing-set rule. Never re-implemented.

    v2.17: written because the first cut of gate_dossier read `b.opts`, which DOES
    NOT EXIST on Block — getattr() returned None, n_opt was 0 for every question,
    and the qtype cross-check reported 27 false failures. That is precisely the
    Block.images '# reserved' defect class, reintroduced by this release's own
    author and caught only by running the gate against a real paper. A field that
    is never populated is indistinguishable from a field that is empty; assume
    nothing, count from the document.

    v2.21 (GAP-2026-08-02-DOSSIER-OPTION-PREDICATE): the v2.17 fix counted from the
    document but with the WRONG PREDICATE, and its docstring asserted a parity that
    did not exist. OPT_RE requires a VISIBLE GLYPH after the label (`[.)]\\s+\\S`);
    an IMAGE option is a BARE label paragraph followed by a picture paragraph, so
    OPT_RE counted every image option as ZERO and A-DOSSIER reported
    `qtype-mcq-but-0!=N-options` on every figural question in the estate, blocking
    certification under MANDATE D with NOTHING ON THE PAPER TO REPAIR. It also had
    no trailing-set clamp, so an enumerated stem ("1. ... 2. ...") INFLATED the
    count on pure TEXT papers — the defect was never figural-only. And because the
    same zero vacuously satisfied the `nat` branch, a dossier mislabel on a figural
    question was accepted SILENTLY: one predicate produced both a false FAIL and a
    false PASS.

    THE RULE (spec S5-2 "ONE STRUCTURAL QUESTION, ONE ANSWER"): there is ONE
    rendered-option count in this file and every gate reads it. A second
    implementation is drift by construction — it is written against the author's
    BELIEF about the first rather than against the first, and the divergence stays
    invisible until a paper exercises the difference. Enforced by
    validate_framework_md.py CHECK AN.

    RETURN SEMANTICS (oc = the expected option count; 0 = unknown/no clamp):
      4 text options,          oc=4 -> 4   (unchanged)
      4 image options (bare),  oc=4 -> 4   (v2.21 fix; OPT_RE returned 0)
      0 options (NAT),         oc=4 -> 0   (unchanged)
      3 options,               oc=4 -> 3   (short set still FAILs — no false negative)
      2 stem points + 4 opts,  oc=4 -> 4   (v2.21 fix; trailing clamp, parity A-OPTN)
      any count,               oc=0 -> raw (defensive; no clamp target available)
    """
    return len(block_option_rows(b, oc))      # v2.52: the ONE trailing-set rule, shared with block_option_rows


# v2.52 — release 2026.12.16 R1.3.1 P-A5 (GAP-2026-12-07-R1.3.1-PLAN rev 2, D1). The option gates below judged a
# statement_combination item's 8 label paragraphs ('(A)'..'(D)' statements + options 1..4) as 8 options: A-DISTRACTOR
# demanded 7 mechanisms (R1.3 bench: 16 pre-review tries that could not succeed, Q8 / Q10 reopened and rebuilt).
# Every option gate now reads the option rows by the SAME trailing-set rule block_option_count counts with.
C_OPTION_ROWS_TRAILING = True


def block_option_rows(b, oc=0):
    """The option label paragraphs of block b — (token, full_text, text_after_label) — by the trailing-set rule of
    block_option_count: the last oc labels when the block has at least oc, otherwise every label (a short set still
    FAILs A-OPTN; oc 0 = no clamp, the defensive raw set)."""
    labs = _label_paras(b)                    # OPT_LABEL_RE — bare-label tolerant
    n = oc if (oc and len(labs) >= oc) else len(labs)
    return labs[-n:] if n else []


def _option_rows_for(b, src):
    """v2.52 — the option rows of question b for an option gate: [] for a question the registry contract marks 0-option
    (NAT); otherwise block_option_rows with the question's expected count (registry options_by_q, else the section
    rules' options_count). With C_OPTION_ROWS_TRAILING off: every label paragraph (2026.12.15)."""
    if not C_OPTION_ROWS_TRAILING:
        return _label_paras(b)
    obq = src.get('options_by_q') or {}
    q = str(b.qnum)
    if q in obq:
        try:
            oc = int(obq[q])
        except (TypeError, ValueError):
            oc = 0
        if oc == 0:
            return []
    else:
        try:
            oc = int(src.get('options_count') or 0)
        except (TypeError, ValueError):
            oc = 0
    return block_option_rows(b, oc)


def gate_dossier(blocks, src, dossier, why=None):
    """A-DOSSIER — cross-check every Tier-A fact against the SHIPPED PAPER.

    This gate never certifies anything on its own; it establishes whether the
    dossier may be TRUSTED as a shortcut. A disagreement means Step 7's record and
    Step 7's output disagree, which is a real defect in one of them and is reported
    as such rather than quietly resolved in either direction.
    """
    if not dossier:
        _warn('A-DOSSIER', f'no Tier-A dossier consumed ({why or "not supplied"}) — '
                           'subtopic/qtype/image_role are re-derived or defaulted, '
                           'A-NAT-GRADE is dormant, and A-FIGCOMP may over-report. '
                           'Legacy behaviour; not a paper defect.')
        return
    oc = src.get('options_count') or 0
    paper_qs = {str(b.qnum) for b in blocks}
    dos_qs = set(dossier)
    bad = []
    if paper_qs != dos_qs:
        for q in sorted(paper_qs - dos_qs, key=_qsort_key):
            bad.append(f'Q{q}:absent-from-dossier')
        for q in sorted(dos_qs - paper_qs, key=_qsort_key):
            bad.append(f'Q{q}:not-in-paper')
    figsub = src.get('figural_subtopics') or {}
    for b in blocks:
        e = dossier.get(str(b.qnum))
        if not e:
            continue
        n_opt = block_option_count(b, oc)
        qt = (e.get('qtype') or '').lower()
        # qtype is checkable against the rendered structure.
        #
        # v2.21.1 — THE NAT LEG FIRES ON ANY NON-ZERO COUNT, and this is
        # SPEC-GROUNDED, not a judgement call. Framework_MockTestCreate.md R13
        # (v4.7 NAT EXEMPTION) states that a NAT question has ZERO option
        # paragraphs — "only the bold Q.<N> stem (carrying the nat_instruction
        # per R14) and the blank separator". A NAT block therefore CANNOT
        # legitimately carry ANY option-label paragraph, not even an "enumerated
        # stem": R13 admits no third paragraph class.
        #
        # v2.21 briefly clamped this leg to n_opt >= oc on the ASSUMPTION that a
        # NAT stem could enumerate. R13 forbids it. The assumption was never
        # checked against the producer spec — the SAME error class this release
        # exists to remove (a belief about a sibling contract, unverified) — and
        # it opened a REAL false negative: with nat_present=False and the
        # registry marking the question 0-option, gate_options SKIPS the block
        # (obq==0), gate_nat is DORMANT (nat_present false), and a clamped
        # A-DOSSIER was silent too, so an R13 violation passed ALL THREE gates.
        # That configuration is precisely a Step-7 internal inconsistency, which
        # is the one thing this gate exists to catch. Never clamp this leg.
        if qt == 'nat' and n_opt:
            bad.append(f'Q{b.qnum}:qtype-nat-but-{n_opt}-options')
        elif qt in ('mcq', 'msq') and oc and n_opt != oc:
            bad.append(f'Q{b.qnum}:qtype-{qt}-but-{n_opt}!={oc}-options')
        # subtopic_id is checkable against the registry Step 8 already receives
        rs = figsub.get(str(b.qnum))
        if rs and e.get('subtopic_id') and e['subtopic_id'] != rs:
            bad.append(f'Q{b.qnum}:subtopic-disagrees-with-registry')
    if bad:
        _fail('A-DOSSIER', f'{_fcount(bad)} Tier-A fact(s) disagree with the shipped '
                           f'paper or the registry — Step 7 RECORDED something other '
                           f'than what it SHIPPED. Resolve before trusting the dossier: '
                           + _flist(bad))
    else:
        _ok('A-DOSSIER', f'Tier-A dossier consistent with the paper for '
                         f'{len(dos_qs)} question(s); facts adopted as a shortcut, '
                         f'never as certification (no gate passes on dossier alone).')


def gate_zip(docx_path):
    with zipfile.ZipFile(docx_path) as z:
        names = set(z.namelist())
        if 'word/document.xml' not in names:
            _fail('A-ZIP', 'word/document.xml missing.')
            return {}
        doc_xml = z.read('word/document.xml').decode('utf-8', 'replace')
        rels = (z.read('word/_rels/document.xml.rels').decode('utf-8')
                if 'word/_rels/document.xml.rels' in names else '')
        # parse each <Relationship .../> element, then pull Id + Target from
        # within it (attribute ORDER-INDEPENDENT — some generators emit Target
        # before Id, which an "Id...Target" regex would miss).
        rel_map = {}
        for tag in re.findall(r'<Relationship\b[^>]*/?>', rels):
            idm = re.search(r'\bId="([^"]+)"', tag)
            tgm = re.search(r'\bTarget="([^"]+)"', tag)
            if idm and tgm:
                rel_map[idm.group(1)] = tgm.group(1)
        ref_ids = set(re.findall(r'r:(?:embed|id|link)="([^"]+)"', doc_xml))
        bad = []
        media_map = {}
        for rid in ref_ids:
            tgt = rel_map.get(rid)
            if tgt is None:
                bad.append(rid); continue
            if tgt.startswith('http'):
                continue
            part = ('word/' + tgt).replace('word/../', '')
            if part not in names and ('word/' + tgt) not in names:
                bad.append(rid)
            media_map[rid] = tgt.split('/')[-1]
        (_ok if not bad else _fail)('A-ZIP',
            'all rIds resolve to parts.' if not bad else f'unresolved rIds: {_flist(bad)}')
        return media_map


# ============================================================================
# S5-1A — COMPLETION GATE (v2.6) — Phase-3 mechanical Part-B/§7 enforcement
# ============================================================================
def _resolve_evidence(evidence_dir, stored):
    """Resolve a ledger-stored evidence path to an existing absolute path. Accepts an
    absolute path, a path relative to evidence_dir, a bare basename under evidence_dir,
    or a path with a leading 'evidence/' segment. Returns the resolved path or None."""
    if not stored:
        return None
    cands = [stored]
    if not os.path.isabs(stored):
        cands.append(os.path.join(evidence_dir, stored))
        cands.append(os.path.join(evidence_dir, os.path.basename(stored)))
        parts = stored.replace('\\', '/').split('/')
        if parts and parts[0] == 'evidence':
            cands.append(os.path.join(evidence_dir, *parts[1:]))
    for c in cands:
        if c and os.path.exists(c):
            return c
    # v2.15 (C1) — last resort: the stored path may be an ABSOLUTE path from a
    # previous session's container (checkpoint restore rebases these, but a
    # hand-edited or partially-rebased state must still resolve rather than
    # silently fail C5/C6). Search the evidence tree by basename.
    base = os.path.basename(stored.replace('\\', '/'))
    if base and evidence_dir and os.path.isdir(evidence_dir):
        for root, _dirs, files in os.walk(evidence_dir):
            if base in files:
                return os.path.join(root, base)
    return None


def _file_ok(path, min_bytes):
    return bool(path) and os.path.exists(path) and os.path.getsize(path) >= min_bytes


# v2.14 (B3 — FACT CONTEXT DISCIPLINE). RA-11 has always required the saved fact
# to carry query + URL + retrieval-time + snippet. C5 only ever checked that the
# file EXISTED and was >= 1 byte, so a one-character stub certified. That gap did
# not matter while the full search result also sat in the reasoning stream — the
# evidence was duplicated. It matters now: B3 moves the raw result OUT of context
# and onto disk, which makes the saved file the ONLY copy. If the gate does not
# verify its shape, the discipline degrades from "save it" to "touch a file", and
# C5 would certify an audit whose evidence no longer exists in any form.
FACT_REQUIRED_FIELDS = ('query', 'url', 'retrieved_at', 'snippet')


def _fact_record_ok(path):
    """Validate one saved fact-evidence file. Accepts a single record object or a
    LIST of them (one file may hold the key fact plus its options, and one file may
    be SHARED by several questions that turn on the same concept — the B3 cache).
    Returns (ok, reason). The reason names FIELDS only, never fact content
    (MANDATE 0)."""
    if not path or not os.path.exists(path):
        return False, 'missing'
    try:
        with open(path, encoding='utf-8') as fh:
            obj = json.load(fh)
    except Exception as e:
        return False, f'unparseable ({type(e).__name__})'
    recs = obj if isinstance(obj, list) else [obj]
    if not recs:
        return False, 'no records'
    for r in recs:
        if not isinstance(r, dict):
            return False, 'record is not an object'
        miss = [k for k in FACT_REQUIRED_FIELDS if not str(r.get(k) or '').strip()]
        if miss:
            return False, 'missing/blank ' + ','.join(miss)
    return True, ''


def _block_has_omml(b):
    for p in b.paras:
        for _ in p._element.iter(M_('oMath')):
            return True
    return False


def _block_has_image(b):
    return any(para_images(p) for p in b.paras)


# ============================================================================
# D2 + D4 — VISION AS A DECLARED, PROBED, DEGRADABLE DEPENDENCY (v2.16)
#
# WHY. RA-4 refuses to let an item certify unless its figure was actually VIEWED.
# That is right, and it was doing TWO jobs with one rule: it blocked a lazy
# operator (correct) and it also blocked an ENVIRONMENT OUTAGE (wrong). When the
# view path failed mid-session on IIT_JAM_BIOTECHNOLOGY_Mock01, 43 images across
# 27 figural questions became un-stampable, C6/C7 could never pass, MANDATE D
# forbade delivery, and there was no defined state for "vision unavailable" — the
# audit was permanently STUCK, not degraded.
#
# That contradicts this framework's own doctrine, stated at §5 and in CLAUDE.md:
# "NO DEPENDENCY CONDITION MAY EVER HALT A RUN" and "Silence is the defect; a
# halt is not the remedy." Graceful degradation was granted to blueprint_core, to
# figural_core, to all seventeen figure gates (thirteen through v5.54; +G-FIGFIT,
# +G-FIGCOLLIDE, +G-FIGOPTWINDOW, +W-FIGFITPX at v5.55) and to every colour
# condition — and
# denied to the one dependency whose absence is fatal.
#
# THE DANGER, AND HOW IT IS CLOSED. A third stamp state is an obvious cheat
# surface: "I could not see it" is exactly what a lazy operator would claim. So
# 'view-unavailable' is NEVER assertable by choice. It is admissible ONLY when a
# machine probe FAILED for that batch. The probe renders three RANDOM glyphs and
# stores only their SHA-256 — reading the sidecar reveals nothing, so the only way
# to report the glyphs is to actually see the image. Vision therefore becomes a
# MEASURED fact, not an operator claim.
# ============================================================================
PROBE_GLYPH_ALPHABET = 'ACEFHJKLMNPRTUVWXY34679'
PROBE_GLYPH_COUNT = 3
VISION_STAMP_VIEWED = 'rendered-and-viewed'
VISION_STAMP_UNAVAILABLE = 'view-unavailable'
# v2.23.0 (RELEASE B) — CONFORMANCE ESTABLISHED WITHOUT VIEWING.
# The thirteen figure gates (A-FIGSCALE / A-FIGLABEL / A-FIGDPI / A-FIGDEGEN /
# A-FIGMONO / A-FIGOPTUNIF / A-FIGCOLOUR / A-FIGACCENT / A-FIGCVD / A-FIGSERIES /
# A-FIGGLYPH / A-FIGALT / A-FIGLABELPX) are ARITHMETIC over the saved PNG and its
# FigureSpec.
# They do not use vision and never did. Measured on a real delivered paper
# (IIT_JAM_BIOTECHNOLOGY M01): all twelve reported "57 figure(s) conform" with no
# view tool involved — and they catch what eyes do not (a 72-DPI render, a
# 1-pixel stroke, colours that collapse under greyscale).
# Vision establishes a DIFFERENT and NARROWER claim: does the drawing depict what
# the stem describes. Conflating the two is what made a vision outage fatal —
# C7 saw an unstamped artefact, failed, and MANDATE D refused delivery, so a
# paper whose figures were fully conformance-checked shipped as nothing at all.
VISION_STAMP_ARITHMETIC = 'conformance-arithmetic'


def _probe_paths(d):
    return os.path.join(d, '_probe.png'), os.path.join(d, '_probe.json')


def make_vision_probe(evidence_dir, batch=None, seed=None):
    """D4/P3.5 — render a probe image carrying PROBE_GLYPH_COUNT random glyphs.

    Returns (png_path, meta). The expected glyphs are stored ONLY as a salted
    sha256, so an operator who cats the sidecar learns nothing: reporting the
    glyphs requires seeing the PNG. That is what makes 'view-unavailable'
    unfakeable rather than merely discouraged.

    Never raises. If PIL is unavailable the probe reports P3.5-RENDER-FAIL, which
    is an ENVIRONMENT WARN and explicitly NOT a vision verdict (E4.5) — inferring
    "vision is broken" from "we could not draw the test card" would degrade a
    perfectly healthy run.
    """
    d = os.path.join(evidence_dir, 'montages')
    os.makedirs(d, exist_ok=True)
    png, meta_p = _probe_paths(d)
    rnd = random.Random(seed)
    glyphs = ''.join(rnd.choice(PROBE_GLYPH_ALPHABET) for _ in range(PROBE_GLYPH_COUNT))
    salt = hashlib.sha256(os.urandom(16)).hexdigest()[:16]
    meta = {'at': _now_utc(), 'batch': batch, 'salt': salt,
            'expected_sha256': hashlib.sha256((salt + glyphs).encode()).hexdigest(),
            'render': 'ok'}
    try:
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (200, 200), 'white')
        dr = ImageDraw.Draw(im)
        for i, g in enumerate(glyphs):
            dr.text((22 + i * 58, 78), g, fill='black')
            dr.rectangle([14 + i * 58, 66, 62 + i * 58, 128], outline='black', width=2)
        im.save(png)
    except Exception as e:
        meta['render'] = f'P3.5-RENDER-FAIL ({type(e).__name__})'
    with open(meta_p, 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, indent=1)
    return png, meta


def verify_vision_probe(evidence_dir, glyphs_read, attempts=1):
    """Compare what the operator reports SEEING against the planted glyphs.
    Returns a session_log.vision_probe record. Case-insensitive; whitespace-loose.
    A render failure is reported as its own status, never as FAILED vision."""
    d = os.path.join(evidence_dir, 'montages')
    _png, meta_p = _probe_paths(d)
    try:
        with open(meta_p, encoding='utf-8') as fh:
            meta = json.load(fh)
    except Exception:
        return {'status': 'FAILED', 'attempts': attempts, 'at': _now_utc(),
                'glyphs_read': '', 'reason': 'no probe was rendered'}
    if str(meta.get('render', 'ok')).startswith('P3.5-RENDER-FAIL'):
        return {'status': 'RENDER-FAIL', 'attempts': attempts, 'at': _now_utc(),
                'glyphs_read': '', 'reason': meta['render'], 'batch': meta.get('batch')}
    got = re.sub(r'[^A-Za-z0-9]', '', glyphs_read or '').upper()
    ok = (hashlib.sha256((meta.get('salt', '') + got).encode()).hexdigest()
          == meta.get('expected_sha256'))
    return {'status': 'OK' if ok else 'FAILED', 'attempts': attempts,
            'at': _now_utc(), 'glyphs_read': got, 'batch': meta.get('batch')}


def vision_state(state):
    """Reduce session_log.vision_probe (a record or a list of per-batch records) to
    ('OK'|'FAILED'|'RENDER-FAIL'|'ABSENT', failed_batches:set). Per-batch because a
    mid-run transition in EITHER direction is expected (E2.2/E2.3/E4.1/E4.2) — the
    incident that motivated this release had Batch 1 healthy and Batch 2 not."""
    vp = ((state.get('session_log') or {}).get('vision_probe'))
    if not vp:
        return 'ABSENT', set()
    recs = vp if isinstance(vp, list) else [vp]
    failed = {r.get('batch') for r in recs if r.get('status') == 'FAILED'}
    if any(r.get('status') == 'FAILED' for r in recs):
        latest = recs[-1].get('status')
        return ('FAILED' if latest == 'FAILED' else latest or 'FAILED'), failed
    return (recs[-1].get('status') or 'ABSENT'), failed


def completion_gate(audit_state_path, total_questions, blocks, doc):
    """S5-1A — validate the Phase-2 audit_state ledger (C1-C7) AND the on-disk evidence
    artefacts each stamp names. Appends C0..C7 results to RESULTS so the exit code
    reflects them, and prints the COMPLETION-GATE summary line. MANDATE-0 safe:
    Q-numbers + codes only, never content/URLs. Returns 0 (PASS) or 1 (FAIL)."""
    try:
        state = json.load(open(audit_state_path, encoding='utf-8'))
    except Exception as e:
        _fail('C0', f'audit_state unreadable/absent ({e}).')
        print('COMPLETION-GATE: FAIL (audit_state unreadable)')
        return 1
    ledger = (state.get('ledger') or {}).get('entries', {}) or {}
    entries = {int(k): v for k, v in ledger.items()}
    evidence_dir = state.get('evidence_dir', '') or ''
    K = state.get('K')
    if not K:
        plan = state.get('plan') or []
        K = len(plan) if plan else (max(state.get('batches_done', []) or [0]) or 0)
    batches_done = set(state.get('batches_done', []) or [])

    # C1 — every planned batch closed
    if K and set(range(1, K + 1)) <= batches_done:
        _ok('C1', f'all {K} batches closed.')
    else:
        _fail('C1', f'batches_done={sorted(batches_done)} does not cover 1..{K} '
                    f'(Phase 2 skipped/partial — MANDATE B).')
    # C2 — every question reviewed
    want = set(range(1, (total_questions or 0) + 1))
    got = set(entries.keys())
    if total_questions and got == want:
        _ok('C2', f'all {total_questions} questions have a ledger entry.')
    else:
        miss = sorted(want - got); extra = sorted(got - want)
        _fail('C2', f'ledger != 1..{total_questions}: missing={miss} extra={extra}.')
    # C3 — every entry closed
    bad3 = [q for q, e in entries.items() if e.get('status') not in ('verified', 'regenerated')]
    (_ok if not bad3 else _fail)('C3',
        'all entries verified/regenerated.' if not bad3 else
        f'entries not closed (pending/absent): {_flist(bad3)}')
    # C4 — uniqueness / set ran
    bad4 = []
    for q, e in entries.items():
        if e.get('answer_cardinality') == 'multi':
            if not e.get('answer_set_verified'):
                bad4.append(q)
        else:
            if not e.get('answer_unique'):
                bad4.append(q)
    (_ok if not bad4 else _fail)('C4',
        'B-UNIQUE/A-MSQ-KEY ran for every Q.' if not bad4 else
        f'uniqueness/set not verified: {_flist(bad4)}')
    # C5 — factual entries sourced AND the saved evidence file exists, parses, and
    # carries the RA-11 record fields (v2.14/B3: shape, not just existence).
    bad5 = []
    _fact_files, _fact_refs = set(), 0
    for q, e in entries.items():
        if e.get('is_factual'):
            fs = e.get('fact_sources') or []
            if not fs:
                bad5.append((q, 'no fact_sources')); continue
            for rec in fs:
                saved = rec.get('saved') if isinstance(rec, dict) else None
                _fact_refs += 1
                _p = _resolve_evidence(evidence_dir, saved)
                ok, why = _fact_record_ok(_p)
                if not ok:
                    bad5.append((q, why)); break
                _fact_files.add(os.path.realpath(_p))
    _dedup = (f' ({len(_fact_files)} distinct source file(s) for {_fact_refs} '
              f'reference(s) — B3 cache reuse)') if _fact_refs else ''
    (_ok if not bad5 else _fail)('C5',
        f'every factual entry has a saved, well-formed sourced fact.{_dedup}'
        if not bad5 else
        'factual entries unsourced / saved fact file missing or malformed: '
        + _flist([f'Q{q}:{why}' for q, why in set(bad5)], sep='; '))
    # C6 — artefact stamps present AND their evidence files exist/non-trivial.
    # v2.16 (D2): a 'view-unavailable' image stamp is admissible, but ONLY under the
    # conditions below. Everything else about C6 is unchanged.
    _vstatus, _vfailed_batches = vision_state(state)
    bad6, degraded6, forged6, stale6 = [], [], [], []
    arith6 = []
    for q, e in entries.items():
        st = e.get('artefact_stamps') or {}
        ok = True
        for img in (st.get('images') or []):
            _montage_ok = _file_ok(_resolve_evidence(evidence_dir, img.get('montage')),
                                   EVIDENCE_MIN_BYTES)
            if img.get('stamp') == VISION_STAMP_ARITHMETIC:
                # v2.23.0 — the thirteen figure gates ran over this PNG + its spec.
                # Unfakeability here is NOT the vision probe (arithmetic does not
                # depend on vision and is valid whether or not the view tool
                # works); it is RA-4's render-or-recompute rule — the saved
                # artefact must exist and be non-trivial, exactly as a table or
                # OMML recompute trace must.
                if not _montage_ok:
                    ok = False
                    continue
                arith6.append(q)
            elif img.get('stamp') == VISION_STAMP_UNAVAILABLE:
                # (a) the montage must STILL exist and be non-trivial. A vision outage
                #     does not excuse producing no artefact — that is E2.5/E2.6, an
                #     un-audited item, and it still blocks.
                if not _montage_ok:
                    ok = False
                    continue
                # (b) UNFAKEABLE: a FAILED probe must exist. Without this the stamp is
                #     a self-signed excuse and RA-4 collapses into "I didn't feel like
                #     looking" (E2.4).
                if _vstatus == 'ABSENT' or not _vfailed_batches:
                    forged6.append(q); ok = False
                    continue
                # (c) NOT STALE: if vision has since RECOVERED, the operator must
                #     re-attempt and upgrade the stamp before Phase 3 (E2.3/E4.2).
                #     Certifying old degraded stamps on a healthy session would silently
                #     under-audit a paper that could have been fully audited.
                elif _vstatus == 'OK':
                    stale6.append(q); ok = False
                    continue
                degraded6.append(q)
            elif not _montage_ok:
                ok = False
        for kind in ('tables', 'charts', 'omml'):
            for rec in (st.get(kind) or []):
                # E2.7: tables/OMML/charts are ARITHMETIC, not vision. They are
                # unaffected by a vision outage and remain fully authoritative.
                path = rec.get('trace') or rec.get('montage')
                if not _file_ok(_resolve_evidence(evidence_dir, path), 1):
                    ok = False
        if not ok:
            bad6.append(q)
    if forged6:
        _fail('C6', 'view-unavailable claimed with NO FAILED vision probe — the stamp '
                    'is not admissible (RA-4 v2.16 requires a MEASURED outage, never an '
                    f'operator claim): {_flist(forged6)}')
    elif stale6:
        _fail('C6', 'vision has RECOVERED but view-unavailable stamps were not upgraded — '
                    're-attempt the view for these and upgrade before Phase 3 (E2.3): '
                    f'{_flist(stale6)}')
    elif bad6:
        _fail('C6', f'artefact stamp evidence missing/trivial: {_flist(bad6)}')
    elif degraded6 or arith6:
        _parts = []
        if degraded6:
            _parts.append(f'{len(set(degraded6))} question(s) carry view-unavailable under a '
                          f'MEASURED vision outage (batches '
                          f'{sorted(b for b in _vfailed_batches if b is not None)})')
        if arith6:
            _parts.append(f'{len(set(arith6))} question(s) carry conformance-arithmetic '
                          '(the thirteen figure gates ran over the PNG + FigureSpec; '
                          'CONFORMANCE IS ESTABLISHED, the figure-vs-stem semantic '
                          'claim is not)')
        _warn('C6', '; '.join(_parts) + '. Evidence exists and is non-trivial. '
                    'Certifies DEGRADED, not clean — §R13 limitation required.')
    else:
        _ok('C6', 'every artefact stamp is backed by an existing evidence file.')
    # C7 — coverage: every artefact PRESENT IN THE PAPER is represented in the ledger
    bad7 = []
    for b in blocks:
        e = entries.get(b.qnum, {})
        st = e.get('artefact_stamps') or {}
        if _block_has_image(b) and not st.get('images'):
            bad7.append(f'Q{b.qnum}:img'); continue
        if b.tables and not (st.get('tables') or st.get('charts')):
            bad7.append(f'Q{b.qnum}:tbl'); continue
        if _block_has_omml(b) and not st.get('omml'):
            bad7.append(f'Q{b.qnum}:omml'); continue
    (_ok if not bad7 else _fail)('C7',
        'every paper artefact is covered by a ledger stamp.' if not bad7 else
        f'paper artefact not audited (no ledger stamp): {_flist(bad7)}. '
        'MECHANICAL REMEDY — an IMAGE artefact does NOT require the view tool. '
        'The thirteen figure gates are ARITHMETIC over the PNG + FigureSpec and '
        f'establish conformance without it: stamp {VISION_STAMP_ARITHMETIC!r} '
        'with the saved gate trace. If the view tool is genuinely down, run P3.5 '
        '(--vision-probe / --vision-probe-verify) ONCE to record the outage, then '
        f'stamp {VISION_STAMP_UNAVAILABLE!r}; the paper certifies DEGRADED and '
        'DELIVERS. AN UNVIEWABLE FIGURE IS NEVER A REASON TO SHIP NOTHING.')

    cfails = [c for lvl, c, _ in RESULTS if lvl == 'FAIL' and (c == 'C0' or c.startswith('C'))
              and c[1:].isdigit()]
    if not cfails:
        F = sum(1 for e in entries.values() if e.get('is_factual'))
        V = sum(len((e.get('artefact_stamps') or {}).get(k, []))
                for e in entries.values() for k in ('images', 'tables', 'charts', 'omml'))
        _tail = (f'Q reviewed={len(entries)}/{total_questions}, facts sourced={F}, '
                 f'artefacts stamped={V}, evidence files present={V + F}')
        if degraded6 or arith6:
            # v2.16 (D2): exit code stays 0 and the paper DELIVERS. A paper whose
            # figures were machine-checked but not eyeballed is in the same epistemic
            # class as the ~200 EC-V18 legacy papers the framework already ships — and
            # it is demonstrably better than the current outcome, which is no paper.
            # It is never SILENT: DEGRADED is printed, the footer goes AMBER, and §R13
            # records it.
            _I = sum(len((e.get('artefact_stamps') or {}).get('images', []))
                     for e in entries.values())
            _n_arith = sum(1 for e in entries.values()
                           for i in ((e.get('artefact_stamps') or {}).get('images') or [])
                           if i.get('stamp') == VISION_STAMP_ARITHMETIC)
            if _n_arith:
                print(f'COMPLETION-GATE: DEGRADED (vision) — figure CONFORMANCE '
                      f'ESTABLISHED ARITHMETICALLY for {_n_arith} image artefact(s) '
                      f'(thirteen figure gates over PNG + FigureSpec, no view tool); the '
                      f'figure-vs-stem SEMANTIC claim is NOT visually confirmed. '
                      f'§R13 limitation required; CERTIFIED-DEGRADED (VISION) ⇒ F1 '
                      f'AMBER footer. ({_tail})')
                return 0
            print(f'COMPLETION-GATE: DEGRADED (vision) — {len(set(degraded6))} question(s), '
                  f'{sum(1 for e in entries.values() for i in ((e.get("artefact_stamps") or {}).get("images") or []) if i.get("stamp") == VISION_STAMP_UNAVAILABLE)} '
                  f'of {_I} image artefact(s) unviewed; §R13 limitation required; '
                  f'CERTIFIED-DEGRADED (VISION) ⇒ F1 AMBER footer. ({_tail})')
        else:
            print(f'COMPLETION-GATE: PASS ({_tail})')
        return 0
    print(f'COMPLETION-GATE: FAIL ({len(cfails)} assertion(s): {sorted(set(cfails))})')
    return 1


# ============================================================================
# RUNNER
# ============================================================================
def _safe_gate(_name, _fn, *a, **kw):
    """v2.12 — GATE FAULT ISOLATION (GAP-2026-08-01-FIGPROFILE-ENGINE-BINDING, P6).

    THE STRUCTURAL LESSON OF THIS GAP. The `bc` NameError was one defect, but the
    reason it produced a PERMANENT HALT WITH ZERO OUTPUT is that run_audit called
    21 gates in bare sequence with no isolation, and print_results() runs only
    after the last one. A single raise anywhere therefore destroyed the entire
    report — including the 30+ gates that had already passed and the completion
    gate that certifies Phase 3.

    Binding `bc` fixes THIS defect. Isolation fixes the DEFECT CLASS: from v2.12
    no gate, present or future, can abort the run. An unexpected raise becomes a
    LOUD, NAMED, non-recoverable FAIL line and the remaining gates still execute.

    SEVERITY IS _fail, NOT _warn — deliberately, and this is the one place where
    the "never halt" directive must not be read as "never block". A gate that
    crashed DID NOT AUDIT THE PAPER. Reporting it as a warning would let an
    unaudited paper reach certification, which is the false-clean outcome the
    whole v2.6 hardening exists to prevent. FAIL yields exit 1, so the paper
    cannot be certified — while the run still COMPLETES and prints everything.
    That is exactly CLAUDE.md's rule: "A CLASS T failure must be LOUD, and must
    NOT halt... Silence is the defect; a halt is not the remedy."
    """
    try:
        return _fn(*a, **kw)
    except Exception as _e:
        import traceback as _tb
        _fail('A-GATEERROR',
              f'gate {_name} raised {type(_e).__name__}: {_e} — this gate DID NOT '
              f'RUN and the paper is NOT audited for it. Framework defect: capture '
              f'this line and file a gap report (§17). Remaining gates still ran.')
        # The traceback goes to STDERR (never STDOUT — the report must stay
        # machine-parseable) so a maintainer can diagnose the framework defect.
        # Suppressed under --self-test, where fixture 50 raises on purpose.
        if not any(a == '--self-test' for a in sys.argv):
            try:
                print(f'--- A-GATEERROR traceback ({_name}) ---', file=sys.stderr)
                _tb.print_exc()
            except Exception:
                pass
        return None


# ============================================================================
# C1 — CROSS-SESSION CHECKPOINT (v2.15)
#
# WHY THIS EXISTS. RA-18 called Step 8 "resume-safe" and stored every piece of
# cross-batch state — the ledger, the batch plan, the WIP docx and the ENTIRE
# evidence tree — under /home/claude. That directory does not survive a session
# boundary. So resume worked inside one session and not at all across one, and
# the failure was silent-then-fatal: a session that exhausted mid-Phase-2 lost
# the audit outright, because S5-1A C5/C6 assert that every stamped evidence file
# EXISTS. A perfectly remembered ledger cannot certify against montages and saved
# fact records that no longer exist. The retry then exhausted the same way. That
# loop — not any single gate — is what made this step keep failing.
#
# The checkpoint is a PORTABLE, HASH-MANIFESTED bundle the author downloads and
# re-uploads, so an audit may legitimately span sessions and still certify.
#
# BINDING IS THE WHOLE SAFETY ARGUMENT. A checkpoint restored onto the WRONG
# paper would certify an audit of a document nobody audited — strictly worse than
# losing the audit. Restore therefore refuses unless the bundle's recorded
# exam_code, mock number AND paper MD5 all match the paper in hand, and unless
# every member's sha256 matches the manifest. Prose describes; only code
# certifies (§21).
# ============================================================================
CHECKPOINT_SCHEMA = 1
CHECKPOINT_MANIFEST = 'checkpoint_manifest.json'


class CheckpointError(Exception):
    """Refusal to build or restore. Always names WHY, never fact/question content."""


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _md5_file(path):
    h = hashlib.md5()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _now_utc():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def make_checkpoint(state_path, out_zip, docx_path=None, exam=None, mockN=None):
    """Bundle audit_state.json + the evidence tree + the WIP docx into out_zip.

    The bundle is self-describing: checkpoint_manifest.json records the schema,
    the identity triple (exam_code, mock, paper_md5), progress counters, and a
    sha256 for EVERY member. Returns the manifest dict.
    """
    if not os.path.exists(state_path):
        raise CheckpointError(f'audit_state not found: {state_path}')
    try:
        with open(state_path, encoding='utf-8') as fh:
            st = json.load(fh)
    except Exception as e:
        raise CheckpointError(f'audit_state unparseable ({type(e).__name__})')

    # v2.15 — THE PAPER IS MANDATORY, NOT OPTIONAL. paper_md5 is the strongest of
    # the three identity bindings, and a bundle built without the docx would carry
    # paper_md5=None, which makes restore's MD5 check vacuous — a checkpoint that
    # could then be restored onto ANY document. Caught in end-to-end testing when a
    # shell quoting slip left the docx absent and the checkpoint was written anyway,
    # cheerfully, with no binding at all. Refuse instead: a checkpoint whose safety
    # argument is missing is worse than no checkpoint, because it looks like one.
    if not docx_path or not os.path.exists(docx_path):
        raise CheckpointError(
            'the paper (.docx) is REQUIRED to build a checkpoint — it supplies the '
            'paper_md5 binding that stops the bundle being restored onto a different '
            'document. Pass the Create.docx being audited.')
    members = [('audit_state.json', state_path),
               ('paper/' + os.path.basename(docx_path), docx_path)]
    evd = st.get('evidence_dir')
    if evd and os.path.isdir(evd):
        for root, _dirs, files in os.walk(evd):
            for f in sorted(files):
                ap = os.path.join(root, f)
                arc = 'evidence/' + os.path.relpath(ap, evd).replace(os.sep, '/')
                members.append((arc, ap))

    man = {
        'schema': CHECKPOINT_SCHEMA,
        'created_utc': _now_utc(),
        'exam_code': exam or st.get('exam_code'),
        'mock': st.get('mock', mockN),
        'paper_id': st.get('paper_id'),
        'paper_md5': _md5_file(docx_path),
        'paper_name': os.path.basename(docx_path),
        'K': st.get('K'),
        'batches_done': sorted(st.get('batches_done') or []),
        'ledger_entries': len(((st.get('ledger') or {}).get('entries')) or {}),
        'evidence_files': sum(1 for a, _ in members if a.startswith('evidence/')),
        'files': {arc: _sha256_file(ap) for arc, ap in members},
    }
    with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc, ap in members:
            z.write(ap, arc)
        z.writestr(CHECKPOINT_MANIFEST,
                   json.dumps(man, indent=1, ensure_ascii=False))
    return man


_EVIDENCE_PATH_KEYS = ('saved', 'montage', 'trace')


def _rebase_evidence_paths(obj, old_evd, new_evd):
    """Rewrite every recorded evidence path in a restored audit_state so it points
    into the NEW evidence directory. Returns how many were rewritten.

    The ledger stores absolute paths from the session that wrote them
    (evidence/facts/q1_x.json, evidence/montages/q7_montage.png, ...). After a
    session boundary those directories do not exist, and S5-1A C5/C6 assert that
    each named file EXISTS — so without this every restored audit would fail
    certification while the files sat right there, correctly restored. Rebasing is
    done EXPLICITLY here rather than left to the resolver's fallback so the state
    on disk is truthful and a human reading it sees real paths.
    """
    n = 0
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            if k in _EVIDENCE_PATH_KEYS and isinstance(v, str) and v.strip():
                rel = None
                norm = v.replace('\\', '/')
                if old_evd:
                    oe = old_evd.replace('\\', '/').rstrip('/')
                    if norm == oe or norm.startswith(oe + '/'):
                        rel = norm[len(oe):].lstrip('/')
                if rel is None:
                    parts = norm.split('/')
                    if 'evidence' in parts:
                        rel = '/'.join(parts[parts.index('evidence') + 1:])
                if rel:
                    obj[k] = os.path.join(new_evd, *rel.split('/'))
                    n += 1
            else:
                n += _rebase_evidence_paths(v, old_evd, new_evd)
    elif isinstance(obj, list):
        for v in obj:
            n += _rebase_evidence_paths(v, old_evd, new_evd)
    return n


def restore_checkpoint(zip_path, into_dir, docx_path=None, exam=None, mockN=None):
    """Verify and unpack a checkpoint. Returns (manifest, state_path, evidence_dir).

    HARD refusals — every one of these would otherwise let Step 8 certify an audit
    that was never performed on the paper in hand:
      * absent/unparseable manifest, or a schema this build does not know;
      * ANY member whose sha256 differs from the manifest (tamper/truncation);
      * exam_code, mock or paper MD5 disagreeing with the paper being audited.
    On success the restored audit_state.evidence_dir is REWRITTEN to the new
    location — the recorded path is from the previous session's container and no
    longer exists, and S5-1A resolves every stamp through it.
    """
    if not os.path.exists(zip_path):
        raise CheckpointError(f'checkpoint not found: {zip_path}')
    try:
        z = zipfile.ZipFile(zip_path)
    except Exception as e:
        raise CheckpointError(f'checkpoint is not a readable archive ({type(e).__name__})')
    with z:
        names = set(z.namelist())
        if CHECKPOINT_MANIFEST not in names:
            raise CheckpointError('checkpoint_manifest.json missing — not a Step-8 checkpoint.')
        try:
            man = json.loads(z.read(CHECKPOINT_MANIFEST).decode('utf-8'))
        except Exception as e:
            raise CheckpointError(f'checkpoint manifest unparseable ({type(e).__name__})')
        if man.get('schema') != CHECKPOINT_SCHEMA:
            raise CheckpointError(
                f'checkpoint schema {man.get("schema")!r} != {CHECKPOINT_SCHEMA} — '
                f'built by a different framework version; re-run the audit.')
        # identity binding, BEFORE anything is written to disk
        if exam and man.get('exam_code') and man['exam_code'] != exam:
            raise CheckpointError(
                f'checkpoint is for exam_code {man["exam_code"]!r}, not {exam!r}.')
        if mockN is not None and man.get('mock') is not None and int(man['mock']) != int(mockN):
            raise CheckpointError(
                f'checkpoint is for mock {man["mock"]}, not mock {mockN}.')
        if not man.get('paper_md5'):
            raise CheckpointError(
                'checkpoint carries no paper_md5 binding — it cannot be proven to '
                'belong to this paper. Re-run the audit rather than resuming from an '
                'unbindable bundle.')
        if docx_path:
            live = _md5_file(docx_path)
            if live != man['paper_md5']:
                raise CheckpointError(
                    'checkpoint paper MD5 does not match the docx being audited — the '
                    'paper changed, or this checkpoint belongs to another paper. '
                    'Re-run the audit from Phase 1 rather than resuming onto a '
                    'different document.')
        # integrity: every declared member present and hash-exact
        bad = []
        for arc, want in (man.get('files') or {}).items():
            if arc not in names:
                bad.append(f'{arc}:absent'); continue
            got = hashlib.sha256(z.read(arc)).hexdigest()
            if got != want:
                bad.append(f'{arc}:hash')
        if bad:
            raise CheckpointError('checkpoint integrity failure (' + str(len(bad))
                                  + ' member(s)): ' + _flist(bad, cap=8, sep=', '))
        os.makedirs(into_dir, exist_ok=True)
        for arc in (man.get('files') or {}):
            dst = os.path.join(into_dir, *arc.split('/'))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, 'wb') as fh:
                fh.write(z.read(arc))

    state_path = os.path.join(into_dir, 'audit_state.json')
    evidence_dir = os.path.join(into_dir, 'evidence')
    with open(state_path, encoding='utf-8') as fh:
        st = json.load(fh)
    _old_evd = st.get('evidence_dir')
    _rebased = _rebase_evidence_paths(st.get('ledger'), _old_evd, evidence_dir)
    st['evidence_dir'] = evidence_dir          # last session's path is gone
    st.setdefault('session_log', {})
    if isinstance(st['session_log'], dict):
        st['session_log'].setdefault('checkpoints_restored', []).append(
            {'from': os.path.basename(zip_path), 'at': _now_utc(),
             'batches_done': man.get('batches_done'),
             'evidence_paths_rebased': _rebased})
    with open(state_path, 'w', encoding='utf-8') as fh:
        json.dump(st, fh, indent=1, ensure_ascii=False)
    return man, state_path, evidence_dir


# ── v2.26 STYLE TWINS (GAP-2026-08-29-STYLE-FIDELITY §6.5) — advisory, dossier-fed

def gate_style(src):
    """A-STYLE — recompute the paper-level G-STYLE distance from the dossier's
    per-question style_obs against the style profile's paper cell, and compare
    with the registry's style_gate.paper record when present. DORMANT-but-
    reported without the profile or the dossier. NEVER a FAIL: verdicts are
    PASS / WARN / HIGH, all advisory (P-4)."""
    import blueprint_core as bc      # local: matches the file's
                                    # import-order discipline (v2.21.9)
    prof = src.get('style_profile')
    dossier = src.get('dossier')
    if not prof:
        _warn('A-STYLE', 'DORMANT — style profile not supplied (--style-profile).')
        return
    if not dossier:
        _warn('A-STYLE', 'DORMANT — dossier absent; per-question style_obs '
                         'cannot be recomputed (run with --dossier).')
        return
    # HOSTILE SHAPES: dossier and profile are FILES. A raise here becomes a FAIL
    # line via _safe_gate, and a FAIL from an ADVISORY twin can flip the audit
    # exit code and withhold a paper — precisely what P-4 forbids. Anything not
    # the expected shape is DORMANT-with-reason. (Read-the-diff, 2026-08-31.)
    if not isinstance(dossier, dict):
        _warn('A-STYLE', 'DORMANT — dossier is not an object; nothing to recompute.')
        return
    if not isinstance(prof, dict):
        _warn('A-STYLE', 'DORMANT — style profile is not an object.')
        return
    obs_q = [d.get('style_obs') for d in dossier.values()
             if isinstance(d, dict) and isinstance(d.get('style_obs'), dict)]
    if not obs_q:
        _warn('A-STYLE', 'DORMANT — dossier carries no style_obs '
                         '(pre-v5.82 paper or dormant authoring run).')
        return
    from collections import Counter as _C
    n = len(obs_q)
    observed = {
        'mechanic_mix': {k: v / n for k, v in
                         _C(o.get('mechanic') or 'unknown' for o in obs_q).items()},
        'form_mix': {k: v / n for k, v in
                     _C(o.get('form') or 'DIRECT' for o in obs_q).items()},
        'polarity_rate': sum(1 for o in obs_q if o.get('polarity')) / n,
        'lexicon_cov': (sum(float(o.get('lexicon_cov') or 0.0) for o in obs_q) / n),
        'stimulus_kind_mix': {k: v / n for k, v in
                              _C((o.get('stimulus') or {}).get('kind')
                                 for o in obs_q
                                 if o.get('stimulus')).items()},
        'stimulus_rate': sum(1 for o in obs_q if o.get('stimulus')) / n,
    }
    cell = prof.get('paper')
    cell = cell if isinstance(cell, dict) else {}
    thr = prof.get('thresholds')
    thr = thr if isinstance(thr, dict) else {}
    disp = bool(thr.get('computed_from_dispersion'))
    D, comps = bc.g_style_distance(observed, cell, dispersion_ok=disp, paper_n=n)
    warn = float(thr.get('style_distance_warn') or 0.25)
    fail = float(thr.get('style_distance_fail') or 0.40)
    verdict = bc.g_style_verdict(D, warn, fail)
    reg = src.get('registry') or {}
    rec = ((reg.get('style_gate') or {}).get('paper') or {}).get(
        src.get('_paper_id') or '', None)
    drift = ''
    if isinstance(rec, dict) and 'D' in rec and abs(float(rec['D']) - D) > 0.05:
        drift = (f" REGISTRY DRIFT: Step-7 recorded D={float(rec['D']):.3f}, "
                 f"recomputed {D:.3f}.")
    msg = (f'D={D:.3f} ({verdict}; warn {warn:.3f} / fail {fail:.3f}; '
           f"components {', '.join(f'{k}={comps[k]:.3f}' for k in comps['_active'])}"
           f'; n={n}).{drift}')
    (_ok if verdict == 'PASS' and not drift else _warn)('A-STYLE', msg)


def gate_pyqdist(src):
    """A-PYQDIST — recompute per-question textual distance from the PYQ index
    via the inverted shingle lookup and compare against the dossier's pyq_dist
    records. The byte-level proof of the R1 gate (§6.5.3). Advisory; DORMANT
    without index or dossier."""
    import blueprint_core as bc      # local: matches the file's
                                    # import-order discipline (v2.21.9)
    idx = src.get('pyq_index')
    dossier = src.get('dossier')
    if not isinstance(idx, dict) or not isinstance(idx.get('questions'), list) \
            or not idx['questions']:
        _warn('A-PYQDIST', 'DORMANT — PYQ index not supplied, malformed or empty '
                           '(--pyq-index).')
        return
    if not isinstance(dossier, dict) or not dossier:
        _warn('A-PYQDIST', 'DORMANT — dossier absent or malformed (run with --dossier).')
        return
    import hashlib as _h
    _recs = [r for r in idx['questions']
             if isinstance(r, dict) and r.get('pyq_id')]
    if not _recs:
        _warn('A-PYQDIST', 'DORMANT — index carries no well-formed question records.')
        return
    inv = {}
    for r in _recs:
        for sh in (r.get('stem_shingles_8') or ()):
            inv.setdefault(sh, []).append(r['pyq_id'])
    shingles_by_pyq = {r['pyq_id']: set(r.get('stem_shingles_8') or ())
                       for r in _recs}
    def _shingles(text, k=8):
        toks = re.findall(r'[a-z0-9]+', (text or '').lower())
        return {_h.md5(' '.join(toks[i:i + k]).encode()).hexdigest()[:12]
                for i in range(max(len(toks) - k + 1, 0))} or set()
    checked = mism = over = 0
    worst = 0.0
    for qn, d in sorted(dossier.items()):
        if not isinstance(d, dict):
            continue
        rec = d.get('pyq_dist')
        stem = d.get('stem_text') or d.get('stem') or ''
        if not isinstance(rec, dict) or 'max_textual' not in rec or not stem:
            continue
        sh = _shingles(stem)
        cand = _C = {}
        cand = {}
        for s in sh:
            for pid in inv.get(s, ()):
                cand[pid] = cand.get(pid, 0) + 1
        best = 0.0
        for pid, shared in cand.items():
            if shared < 2:
                continue
            ps = shingles_by_pyq[pid]
            j = len(sh & ps) / max(len(sh | ps), 1)
            best = max(best, j)
        checked += 1
        worst = max(worst, best)
        if abs(best - float(rec['max_textual'])) > 0.05:
            mism += 1
        if best >= bc.PYQ_TEXTUAL_REJECT:
            over += 1
    if not checked:
        _warn('A-PYQDIST', 'DORMANT — dossier carries no pyq_dist records '
                           '(pre-v5.82 paper).')
        return
    if mism == 0 and over == 0:
        _ok('A-PYQDIST', f'{checked} questions recomputed against '
                         f'{len(_recs)} PYQ; max textual {worst:.3f}; '
                         f'0 record mismatches, 0 over REJECT threshold.')
    else:
        _warn('A-PYQDIST', f'{checked} recomputed: {mism} record mismatch(es) '
                           f'(>0.05), {over} at/over the REJECT threshold '
                           f'{bc.PYQ_TEXTUAL_REJECT}; max textual {worst:.3f}. '
                           f'Advisory (P-4) — details belong in the dossier.')


def gate_item(blocks, src):
    """A-ITEM — recompute the mechanically checkable item rules from the
    DELIVERED blocks: I-2 homogeneity, I-3 single-key equivalence, I-4
    combination hygiene (I-6 authored-mechanism presence is dossier-fed; I-7 is
    the existing K-BAL gate; I-1/I-5/I-8 are Layer-1-only by design). Rules the
    exam's own PYQ violate at >=10% arrive SUSPENDED from the style profile and
    are recorded, not judged (ruling Q6). Advisory."""
    import blueprint_core as bc      # local: matches the file's
                                    # import-order discipline (v2.21.9)
    prof = src.get('style_profile') or {}
    ir = prof.get('item_rules') or {}
    shape_mix = ((prof.get('paper') or {}).get('option_shape_mix')) or {}
    sus = {k for k, v in ir.items() if isinstance(v, dict) and v.get('suspended')}
    counts = {'I-2': {'PASS': 0, 'WARN': 0, 'NA': 0},
              'I-3': {'PASS': 0, 'WARN': 0, 'NA': 0},
              'I-4': {'PASS': 0, 'WARN': 0, 'NA': 0},
              'I-6': {'PASS': 0, 'WARN': 0, 'NA': 0}}
    dossier = src.get('dossier') or {}
    for b in blocks:
        if not isinstance(b, dict):
            continue                      # a malformed block is not a finding
        opts = b.get('options')
        opts = opts if isinstance(opts, list) else []
        counts['I-2'][bc.item_I2_homogeneous(opts, b.get('option_shape') or '')] += 1
        counts['I-3'][bc.item_I3_single_key(opts, 0) if opts else 'NA'] += 1
        counts['I-4'][bc.item_I4_combination_hygiene(opts, shape_mix)] += 1
        d = dossier.get(str(b.get('qnum'))) or dossier.get(b.get('qnum')) or {}
        dm = d.get('distractor_mechanisms') if isinstance(d, dict) else None
        counts['I-6']['PASS' if dm else ('NA' if not dossier else 'WARN')] += 1
    parts, warns = [], 0
    for rule, c in counts.items():
        tag = ' SUSPENDED' if rule in sus else ''
        parts.append(f"{rule}{tag}: {c['PASS']}P/{c['WARN']}W/{c['NA']}NA")
        if rule not in sus:
            warns += c['WARN']
    msg = '; '.join(parts) + ' (I-7 = A-KBAL; I-1/I-5/I-8 Layer-1-only). Advisory.'
    (_ok if warns == 0 else _warn)('A-ITEM', msg)



# ═══════════════════════════════════════════════════════════════════════════════
# v2.35 — GAP-2026-11-03-QUESTION-AND-OPTION-QUALITY: the QUALITY gates.
#
# Owner decisions 2026-11-03 (binding): OD-1 nothing here stops a run — a missing
# input is a DORMANT line, printed; OD-9 a finding that survives ladder R5 leaves the
# item UNRESOLVED and the paper NOT CERTIFIED (certificate.uncertified_items; Deliver
# refuses without --accept-uncertified); OD-10 the new gates are HARD only on a paper
# whose question_index entry carries producer_release >= 2026.11.03 — an older paper
# audits AMBER (WARN) under EC-V18. Every [D] verdict below is RECOMPUTED from the
# delivered docx, the figure records (semantic_objects canonical written by the
# renderer) and section_rules — never from an author declaration (QQ-0).
# ═══════════════════════════════════════════════════════════════════════════════
QQ_GATE_IDS = ('A-OPTDISTINCT', 'A-MEDIAREUSE', 'A-ENTITYLEAK', 'A-STEMLEAK', 'A-STEMFORM',
               'A-DISTRACTOR', 'A-CONSIST', 'A-STEREODECL', 'A-ITEMRULE', 'A-REVIEW',
               'A-SHAPEMIX', 'A-TEMPLATE',
               # v2.41 (GAP-2026-11-11) Cluster NF gates
               'A-ALLOC', 'A-OPTPART', 'A-INTRADUP', 'A-KEYLEAK', 'A-CLASSMIX', 'A-SUBJBAND', 'A-STEMFIG')


def _qq_bc():
    import blueprint_core as bc      # local: the file's import-order discipline (v2.21.9)
    return bc


def _qq_entry(src):
    """THIS paper's question_index entry (registry preview at S13-2F, committed at
    S13-4c) or None."""
    reg = src.get('registry') or {}
    N = src.get('_mockN') or src.get('mock_n')
    pid = _this_paper_id(src)
    return _pick_paper_entry(reg.get('question_index', []), pid, N)


_QQ_V590_FIELDS = ('ask_format', 'difficulty_obs', 'option_identities', 'entities', 'shape', 'scheme_grammar', 'fingerprint', 'concept', 'pattern_key', 'distractor_mechanisms', 'distractor_pathways', 'mechanism_family', 'class_word', 'stated_formula', 'stated_dbe', 'stated_rings', 'stated_stereocentres', 'given_smiles', 'reagents', 'reagent_unit_formula', 'stem_agents', 'named_entities', 'scheme_annotations', 'condition_vocab', 'trailing_placeholders', 'asked_placeholders', 'multi_step_lettered_allowed', 'pyq_phrase_states_constitution', 'key_set_size', 'ladder', 'stem_leak', 'consist', 'stereo_decl', 'review', 'quality_status', 'judge_input_sha256',
                   'subtopic_id', 'difficulty', 'difficulty_check', 'ca_range', 'stimulus_group_id', 'correct_option', 'key', 'answer',
                   'deciding_rule', 'open_findings', 'rekey_refresh',   # v2.49 (release 2026.12.08): final_assembly v1.31.0
                   'figural_ask_type', 'slot_chain',     # v2.39: a DISCLOSED item's chain (final_assembly v1.15)
                   # v2.40 (GAP-2026-11-10): final_assembly v1.16 QINDEX_OP_FIELDS — the registry-only final audit reads them
                   'organic', 'organic_reason', 'chain', 'decisions_author', 'decisions_grader', 'grades', 'key_votes',
                   'clone_check', 'stereo_elements', 'stereo_gate', 'figures', 'last_resort',
                   'key_smiles', 'starting_smiles', 'reagents', 'answer_kind', 'task_template',
                   # v2.41 (GAP-2026-11-11): final_assembly v1.17 QINDEX_NF_FIELDS
                   'subject', 'part', 'mip', 'given_in_stem', 'measured_axis2', 'text_fingerprint', 'stem_text', 'option_texts', 'manifest_hash', 's13_2f_cap')


def _qq_cm(src):
    """The EFFECTIVE concept_map for the quality gates: the --key sidecar's concept_map
    (pre-commit) overlaid, field by field, with the V590 fields final_assembly committed
    into this paper's registry question_index entry (S13-4c runs with --dossier and
    --registry only, so the sidecar may be absent there). A field present in the
    sidecar wins; a question absent from the sidecar is built from the registry
    record."""
    cm = {str(q): (dict(e) if isinstance(e, dict) else {}) for q, e in (src.get('concept_map') or {}).items()}
    e = _qq_entry(src) or {}
    for rec in (e.get('questions') or []):
        if not isinstance(rec, dict) or rec.get('q') is None:
            continue
        q = str(rec.get('q'))
        tgt = cm.setdefault(q, {})
        for f in _QQ_V590_FIELDS:
            if f in rec and f not in tgt:
                tgt[f] = copy.deepcopy(rec[f])
    return cm


def _qq_unresolved(src):
    """Question numbers (str) whose quality_status is UNRESOLVED(...) (OD-9)."""
    return {q for q, e in _qq_cm(src).items()
            if isinstance(e, dict) and str(e.get('quality_status') or '').startswith('UNRESOLVED')}


def _qq_reconcile_unresolved(phase):
    """OD-9 (a), post-pass after every gate ran: a FAIL of a quality gate whose item
    findings sit ONLY on UNRESOLVED-stamped items is a recorded verdict, not a
    blocking defect — downgraded to WARN (the certificate / commit / Deliver read the
    stamps). Runs in both phases; at precommit it is what lets the NOT-CERTIFIED
    certificate be written on the sweep after the stamps (never a stop)."""
    unres = set(UNCERTIFIED_ITEMS)
    if not unres:
        return
    by_gate = {}
    for f in ITEM_FINDINGS:
        by_gate.setdefault(f.get('gate'), set()).add(str(f.get('q')))
    for i, (lvl, code, msg) in enumerate(list(RESULTS)):
        if lvl != 'FAIL' or code not in QQ_GATE_IDS:
            continue
        qs = by_gate.get(code) or set()
        if qs and qs <= unres:
            RESULTS[i] = ('WARN', code, 'UNRESOLVED (OD-9: items ' + _flist(sorted(qs, key=lambda x: int(x) if x.isdigit() else 0))
                          + ' stamped; paper NOT CERTIFIED) — ' + str(msg))


C_ESCALATION_WORDING = True     # v2.52 C2 (R1.3.1, D2): an escalation already seen in batch pre-review says so


def _prereview_seen_count(src, qs, code):
    """v2.52 C2 — how many batch pre-review tries named gate `code` for every question of qs (0 when any of them was
    never named there, or nothing is recorded): src['prereview_seen'] {q: {gate: tries}} from the sibling batch_state's
    bv.prereview_log and bv_history[*].prereview_log. Pure."""
    seen = src.get('prereview_seen') if isinstance(src.get('prereview_seen'), dict) else {}
    n = 0
    for q in qs or ():
        c = int(((seen.get(str(q)) or {}).get(str(code))) or 0)
        if c <= 0:
            return 0
        n += c
    return n


def prereview_seen_from_state(bs):
    """{q: {gate: tries}} from a batch_state's bv.prereview_log and bv_history[*].prereview_log (gap texts 'GATE: …').
    Never raises."""
    out = {}
    try:
        logs = [(bs.get('bv') or {}).get('prereview_log')] + [
            (h or {}).get('prereview_log') for h in (bs.get('bv_history') or {}).values() if isinstance(h, dict)]
        for lg in logs:
            for q, rungs in (lg or {}).items() if isinstance(lg, dict) else []:
                for tries in (rungs or {}).values() if isinstance(rungs, dict) else []:
                    for t in tries or []:
                        for g in {str(x).split(':', 1)[0].strip() for x in (t or {}).get('gaps') or []}:
                            if g:
                                out.setdefault(str(q), {})[g] = out.setdefault(str(q), {}).get(g, 0) + 1
    except Exception:                                   # noqa: BLE001
        return {}
    return out


def _lb_reconcile_disclosed(src):
    """v2.39 (OD-2026-11-09) — an item whose quality_status is 'DISCLOSED(<gates>)' AND whose recorded
    slot chain (concept_map[q].slot_chain) is EXHAUSTED (bc.slot_chain_exhausted — re-derived from the
    attempt history, never declared) is delivered with an AMBER disclosure: a FAIL whose item findings sit
    ONLY on such items becomes an 'AMBER — DISCLOSED' WARN and those items never block the certificate. A
    DISCLOSED stamp on a chain that is NOT exhausted changes nothing (the FAIL stands)."""
    try:
        cm = _qq_cm(src)
        bc = _qq_bc()
    except Exception:
        return
    if not isinstance(cm, dict):
        return
    disc = {str(q) for q, e in cm.items() if isinstance(e, dict)
            and str(e.get('quality_status') or '').startswith('DISCLOSED')
            and bc.slot_chain_exhausted(e.get('slot_chain'), (e.get('slot_chain') or {}).get('kind'))}
    # v2.42 (GAP-2026-11-14-BATCH-COMPLETE LAW-BC-8): on a BATCH-COMPLETE paper an item finding first seen at Final
    # Assembly is an engine defect — S13-2F stamps it 'ESCALATED(<gates>)' (with a P0 record) and it is delivered with
    # an AMBER line, never repaired there. Only on a paper whose key votes carry rule 'BC1'.
    esc = {str(q) for q, e in cm.items() if isinstance(e, dict)
           and str(e.get('quality_status') or '').startswith('ESCALATED')
           and ((e.get('key_votes') or {}).get('rule') == 'BC1' or isinstance(e.get('s13_2f_cap'), dict))}
    # v2.45 (GAP-2026-11-19-S13-2F-LOOP P3, LAW-FA-TERM-1): an item S13-2F stamped at its TOTAL SWEEP CAP (record
    # 's13_2f_cap' written by the engine with the stamp) is accepted on a legacy paper too
    disc |= {str(q) for q, e in cm.items() if isinstance(e, dict) and isinstance(e.get('s13_2f_cap'), dict)
             and str(e.get('quality_status') or '').startswith('DISCLOSED')}
    disc |= esc
    if not disc:
        return
    by_gate = {}
    for f in ITEM_FINDINGS:
        by_gate.setdefault(f.get('gate'), set()).add(str(f.get('q')))
    hit = set()
    for i, (lvl, code, msg) in enumerate(list(RESULTS)):
        if lvl != 'FAIL':
            continue
        qs = set()
        for g, gq in by_gate.items():
            if g == code or str(g).startswith(str(code) + '-'):
                qs |= gq
        if qs and qs <= disc:
            hit |= qs
            _seen = _prereview_seen_count(src, qs, code) if C_ESCALATION_WORDING else 0
            _why = (('AMBER — ESCALATED (LAW-BC-8: seen in batch pre-review %d time(s); not fixable by a rewrite — '
                     'engine defect, P0 recorded; delivered with this disclosure, never repaired there) items ' % _seen)
                    if _seen else
                    'AMBER — ESCALATED (LAW-BC-8: first seen at Final Assembly — an engine defect, P0 recorded; '
                    'delivered with this disclosure, never repaired there) items ') if qs <= esc else (
                    'AMBER — DISCLOSED (OD-2026-11-09: every replacement route exhausted; '
                    'delivered with this disclosure) items ')
            RESULTS[i] = ('WARN', code, _why + _flist(sorted(qs, key=lambda x: int(x) if x.isdigit() else 0))
                          + ' — ' + str(msg))
    # v2.45 (P3): an ACCEPTED item accepts every finding on it — also one whose gate raised no FAIL line (a WARN-level
    # gate, a gate below the QQ release): before this such a finding stayed 'open', blocked the certificate and sent
    # S13-2F round again on an item it had already settled
    hit |= {str(f.get('q')) for f in ITEM_FINDINGS if str(f.get('q')) in disc}
    DISCLOSED_ITEMS.update(hit)
    ESCALATED_ITEMS.update(hit & esc)      # v2.44: certificate disposition 'escalated' (DeliveryFooter names it)


def _nf_reconcile_items(src):
    """v2.45 (GAP-2026-11-19-S13-2F-LOOP, sibling of D2): a COMPOSITION gate (bc.NF_DISCLOSE_GATES) that S13-2F has
    disclosed in nf_disclosed reports AMBER — DISCLOSED, but its per-item findings (A-INTRADUP / A-KEYLEAK / A-OPTPART
    / A-ALLOC / A-SHAPEMIX) stayed OPEN, so the certificate could never be written and S13-2F routed the items again.
    An item ALL of whose findings sit on disclosed composition gates is accepted (disposition 'disclosed'); an item
    that also carries another finding stays open (S13-2F decides it). Never raises."""
    try:
        nfg = set(_qq_bc().NF_DISCLOSE_GATES)
        nfd = _nf_disclosed(src)
    except Exception:
        return
    dis = {g for g in nfd if g in nfg}
    if not dis:
        return
    by_q = {}
    for f in ITEM_FINDINGS:
        if f.get('q') is not None:
            by_q.setdefault(str(f.get('q')), set()).add(str(f.get('gate')))
    acc = {q for q, gs in by_q.items() if gs and gs <= dis}
    DISCLOSED_ITEMS.update(acc)


def _lb_escalate_paper(gates, sweep, early=False):
    """v2.39 (OD-2026-11-09) — S13-2F sweep cap: a PAPER-LEVEL FAIL (no item finding) of a gate named in
    --escalate-paper, on sweep >= bc.S13_2F_MAX_SWEEPS, is reported as an 'AMBER — ESCALATED' WARN: it
    survived every deterministic rebuild (reassemble / recapture) and is delivered disclosed, never a stop.
    INFRA gates (a broken tool) are never escalated."""
    try:
        bc = _qq_bc()
        cap, infra = bc.S13_2F_MAX_SWEEPS, set(bc.INFRA_GATES)
    except Exception:
        return
    gs = {g.strip() for g in str(gates or '').split(',') if g.strip()}
    try:
        sw = int(sweep)
    except (TypeError, ValueError):
        return
    # v2.45 (P3, G13): `early` — S13-2F (bc.s13_2f_plan) escalated these gates BEFORE the sweep cap because a
    # deterministic rebuild left the same FAIL message (a fixed point) or the total sweep cap was reached
    if not gs or (sw < cap and not early):
        return
    with_items = {f.get('gate') for f in ITEM_FINDINGS}
    for i, (lvl, code, msg) in enumerate(list(RESULTS)):
        if lvl == 'FAIL' and code in gs and code not in infra and code not in with_items:
            RESULTS[i] = ('WARN', code, f'AMBER — ESCALATED at S13-2F sweep {sw} (OD-2026-11-09: '
                                        + ('a deterministic rebuild left this finding unchanged' if sw < cap else
                                           'survived every rebuild') + f'; delivered with this disclosure) — {msg}')


def _block_struct_paras(b):
    """v2.47 (GAP-2026-11-21-A3-OMML-PARITY): the structure-preserving reading (bc.omml_struct_text) of every paragraph
    of ONE question block in document order, then every table-cell paragraph (a merged cell once). [] on any error."""
    try:
        import blueprint_core as _bca3
        out = [_bca3.omml_struct_text(p._element) for p in b.paras]
        for t in b.tables:
            seen = []
            for row in t.rows:
                for c in row.cells:
                    if any(c._tc is x for x in seen):
                        continue
                    seen.append(c._tc)
                    out += [_bca3.omml_struct_text(p._element) for p in c.paragraphs]
        return out
    except Exception:                                   # noqa: BLE001
        return []


_RPAR_W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def _rpar_has_pic(p):
    """True when one paragraph carries an inline picture (DrawingML or VML). Never raises."""
    try:
        el = p._element
        return bool(el.findall('.//' + _RPAR_W + 'drawing')) or bool(
            el.findall('.//{urn:schemas-microsoft-com:vml}imagedata'))
    except Exception:                                   # noqa: BLE001
        return False


def _block_struct_detail(b):
    """v2.48 (GAP-2026-11-26-RENDER-PARITY): {'body', 'rows', 'pictures'} of ONE block — the block's own paragraph
    readings (bc.omml_struct_text), every table row as [{'t', 'pic'}] (a merged cell once) and the number of inline
    pictures (table cells included). {} on any error: the parity check then reads 'paras' and is told nothing about
    pictures (P4 not judged). Never raises."""
    try:
        import blueprint_core as _bcr
        body = [_bcr.omml_struct_text(p._element) for p in b.paras]
        rows, pics = [], sum(1 for p in b.paras if _rpar_has_pic(p))
        for t in b.tables:
            for row in t.rows:
                seen, cells = [], []
                for c in row.cells:
                    if any(c._tc is x for x in seen):
                        continue
                    seen.append(c._tc)
                    cp = any(_rpar_has_pic(p) for p in c.paragraphs)
                    pics += sum(1 for p in c.paragraphs if _rpar_has_pic(p))
                    cells.append({'t': ' '.join(_bcr.omml_struct_text(p._element) for p in c.paragraphs).strip(),
                                  'pic': cp})
                rows.append(cells)
        return {'body': body, 'rows': rows, 'pictures': pics}
    except Exception:                                   # noqa: BLE001
        return {}


def _block_item_hash(b):
    """bc.item_hash over ONE parsed question block: paragraph and table text in document order plus the
    sha256 of every bound image (its extracted file, else its media part name)."""
    import hashlib as _hl
    texts = [para_text(p) for p in b.paras]
    for t in b.tables:
        try:
            texts += [c.text for row in t.rows for c in row.cells]
        except Exception:
            pass
    digs = []
    for im in b.images:
        pth = im.get('path') if isinstance(im, dict) else None
        if pth and os.path.exists(pth):
            with open(pth, 'rb') as fh:
                digs.append(_hl.sha256(fh.read()).hexdigest())
        else:
            digs.append(str((im or {}).get('part') or (im or {}).get('name') or ''))
    return _qq_bc().item_hash(texts, digs)


def _paper_is_qq(src):
    """OD-10 (a): the new gates are HARD on a paper produced under release >= 2026.11.03
    (qindex_cert.producer_release), or whose concept_map already carries quality
    verdicts (the pre-commit preview). Older papers: AMBER.
    GAP-2026-11-04 B6: ALSO a paper whose items carry the v5.90 S7-QUALITY `fingerprint`
    record — only a >= 2026.11.03 Create writes it — so a PER-BATCH audit (no registry
    entry, no stamps yet) reports the SAME level the pre-commit sweep will, and the author
    repairs during the batches instead of meeting a FAIL first at Final Assembly."""
    bc = _qq_bc()
    e = _qq_entry(src)
    if e and bc.producer_release_gate(((e.get('qindex_cert') or {}).get('producer_release'))):
        return True
    cm = _qq_cm(src)
    return any(isinstance(v, dict) and ('quality_status' in v or v.get('fingerprint')) for v in cm.values())


_CURRENT_ITEM_MARKERS = ('quality_status', 'fingerprint', 'text_fingerprint', 'bv', 'key_votes', 'clone_check')


def _paper_is_current(src):
    """v2.44 (GAP-2026-11-17-CERT-DISCLOSED-CONTRACT G4). True when THIS paper was produced by a Create of release
    >= bc.QQ_RELEASE (2026.11.03), even before it has a registry entry (a per-batch audit): the sidecar / batch_state
    producer_release (Create S3-14 / S3-16, v8.2), OR the paper's quality_readiness record (written only by a
    >= 2026.11.03 Create, S3-2e), OR any item carrying a field only such a Create writes. A superset of _paper_is_qq.
    Used for the TRUTH of a per-batch label only — verdict levels are decided by _paper_is_qq, unchanged."""
    if _paper_is_qq(src):
        return True
    try:
        bc = _qq_bc()
        if src.get('producer_release') and bc.producer_release_gate(src.get('producer_release')):
            return True
    except Exception:                                            # noqa: BLE001 — detection never raises
        pass
    if isinstance(src.get('quality_readiness'), dict):
        return True
    try:
        cm = _qq_cm(src)
    except Exception:                                            # noqa: BLE001
        return False
    return any(isinstance(v, dict) and any(v.get(k) for k in _CURRENT_ITEM_MARKERS) for v in (cm or {}).values())


_INBATCH_LABEL = ('AMBER (per-batch audit of a current paper — no registry entry yet; STEP A2 PRE-REVIEW sends this '
                  'back to the author; if still open at S13-2F the item is stamped ESCALATED and delivered with an '
                  'AMBER line, LAW-BC-8) — ')


def _qq_readiness(src):
    """GAP-2026-11-04 B5: this paper's S3-2e quality_readiness record — from its registry
    question_index entry (committed or the S13-2F preview), else the registry-level map,
    else the --key sidecar's top-level copy; None when no record exists (a per-batch run
    of a paper whose S3 predates 2026.11.03)."""
    e = _qq_entry(src) or {}
    rd = e.get('quality_readiness')
    if isinstance(rd, dict):
        return rd
    _reg_rd = (src.get('registry') or {}).get('quality_readiness')
    if isinstance(_reg_rd, dict):
        rd = _reg_rd.get(_this_paper_id(src) or '')
        if isinstance(rd, dict):
            return rd
    rd = src.get('quality_readiness')
    return rd if isinstance(rd, dict) else None


def _qq_fail_or_amber(code, msg, src, key=None, q=None):
    # (GAP-2026-11-04 B5: the readiness rule is applied INSIDE gate_template, to its
    # fingerprint caps only — bc.QQ_GATE_CONTROL; every other gate is unchanged.)
    # v2.37 (GAP-2026-11-05 G5): a FAIL resting on a QUALITY key that Step 5 stamped as NEW
    # in this release (`rule.<key>: q2`) is a WARN for this release cycle — on every series;
    # an unstamped (pre-existing) key is unchanged. Callers that pass no key are byte-
    # identical.
    if key is not None:
        try:
            qb = _qq_quality_for(src, q) if q is not None else None
            if qb is None:
                for _q in _qq_cm(src):
                    qb = _qq_quality_for(src, _q)
                    if qb:
                        break
            stamp = _qq_bc().quality_rule_of(qb or {}, key)
        except Exception:                                        # noqa: BLE001 — never a stop
            stamp = None
        if stamp:
            _warn(code, f'WARN (G5: measurement {key} is new in this release — stamped {stamp}; promoting it to FAIL is a later owner decision) — ' + msg)
            return
    if _paper_is_qq(src):
        _fail(code, msg)
    elif _paper_is_current(src):
        _warn(code, _INBATCH_LABEL + msg)                        # v2.44: same level, truthful label
    else:
        _warn(code, 'AMBER (pre-2026.11.03 paper, EC-V18) — ' + msg)


def _qq_options_by_q(src):
    """{q: [(label, kind, payload)]} of OPTION semantic objects from the figure records,
    label order; kind per figure_types.identity_kind."""
    import figure_types as _ft
    sem = src.get('figural_semantic_objects') or {}
    types = src.get('figural_object_types') or {}
    out = {}
    for q, objs in sem.items():
        rows = []
        for o in (objs or []):
            if not isinstance(o, dict):
                continue
            role = str(o.get('role') or '')
            if not role.startswith('option:'):
                continue
            kind = _ft.identity_kind(o.get('kind'), types.get(str(q)))
            rows.append((role.split(':', 1)[1], kind, o.get('canonical') if kind != 'DATA' else o.get('descriptor')))
        if rows:
            rows.sort(key=lambda r: (len(r[0]), r[0]))
            out[str(q)] = rows
    return out


def _qq_key_index(src, q, n_opts):
    """0-based key index from the dossier / key file; None when unknown."""
    cm = _qq_cm(src).get(str(q)) or {}
    ans = (src.get('answers') or {}).get(str(q))
    k = cm.get('correct_option') or cm.get('key') or cm.get('answer') or ans
    try:
        k = int(str(k).strip())
        return k - 1 if 1 <= k <= n_opts else None
    except (TypeError, ValueError):
        return None


def gate_optdistinct(blocks, src):
    """A-OPTDISTINCT [D] (G01 R1.3). Picture options: identity recomputed from the figure
    record's canonical (figure_types.identity_kind -> bc.option_distinct_check); text
    options: bc.text_identity over the DELIVERED option text. On a figural paper with
    NO figure record the gate FAILs (never dormant — LAW F3.3). dHash never decides."""
    bc = _qq_bc()
    fig_rows_by_q = _qq_options_by_q(src)              # v2.52: the FIGURE option records (not the registry counts)
    fig_qs = src.get('figural_qs') or set()
    bad, bad_warn, checked = [], [], 0
    sig = src.get('subtopic_sig_fig') or {}
    for b in blocks:
        q = str(b.qnum)
        cm = _qq_cm(src).get(q) or {}
        sigf = bool(sig.get(cm.get('subtopic_id'))) if isinstance(sig, dict) else False
        if q in fig_rows_by_q:
            rows = fig_rows_by_q[q]
            kinds = {k for _l, k, _p in rows}
            if len(kinds) == 1 and None not in kinds:
                r = bc.option_distinct_check([p for _l, _k, p in rows], rows[0][1], sig_fig_sensitive=sigf)
                checked += 1
                if r['state'] == 'FAIL':
                    bad.append(f"Q{q}: {r['reason']}")
                for w in r.get('warns') or []:
                    bad_warn.append(f"Q{q} options {w['pair'][0] + 1}/{w['pair'][1] + 1}: {w['reason']}")
                    _amber_item('A-OPTDISTINCT', q, f"options {w['pair'][0] + 1}/{w['pair'][1] + 1}: {w['reason']}")
            continue
        texts = [t for _tok, _full, t in _option_rows_for(b, src)]   # v2.52 P-A5
        if texts and all(texts):
            r = bc.option_distinct_check(texts, 'TEXT', sig_fig_sensitive=sigf)
            checked += 1
            if r['state'] == 'FAIL':
                bad.append(f"Q{q}: {r['reason']}")
        elif int(b.qnum) in fig_qs and src.get('figural_manifest_present'):
            bad.append(f'Q{q}: figural question with picture options but NO option figure record '
                        '(semantic_objects role option:<i>) — identity cannot be computed')
    for d in bad:
        _item('A-OPTDISTINCT', d.split(':')[0][1:], 'A-OPTDISTINCT: ' + d, 'VOID_ITEM')
    if bad:
        _qq_fail_or_amber('A-OPTDISTINCT', f'ITEM DEFECT — {len(bad)} question(s) with two options that are ONE '
                                           f'entity (or no computable identity): ' + _flist(bad)
                                           + ' — ladder R2o (regenerate the distractor, never the key).', src)
    elif bad_warn:
        _warn('A-OPTDISTINCT', f'{checked} option set(s) distinct; reviewer — ' + _flist(bad_warn))
    elif checked:
        _ok('A-OPTDISTINCT', f'{checked} option set(s): every option a distinct entity.')
    else:
        _ok('A-OPTDISTINCT', 'dormant — no option set to compare (NAT paper or no options).')


def gate_mediareuse(blocks, src):
    """A-MEDIAREUSE [D] (G03 R3.2 c; OD-13 i). Two questions share a media PART of the
    docx (the incident: Q12/Q36 and Q24/Q38 each embedded ONE part) -> FAIL, unless both
    belong to one linked set (passage / cloze / stimulus group)."""
    bc = _qq_bc()
    by_q = {}
    for b in blocks:
        parts = [im.get('part') or im.get('rid') for im in (b.images or []) if isinstance(im, dict)]
        if parts:
            by_q[str(b.qnum)] = [p for p in parts if p]
    linked = [[str(q) for q in src.get('passage_linked') or ()], [str(q) for q in src.get('cloze_linked') or ()]]
    groups = {}
    for q, e in _qq_cm(src).items():
        if isinstance(e, dict) and e.get('stimulus_group_id') not in (None, ''):
            groups.setdefault(str(e['stimulus_group_id']), []).append(str(q))
    linked += list(groups.values())
    if not by_q:
        _ok('A-MEDIAREUSE', 'dormant — no pictures in the paper.')
        return
    r = bc.media_reuse_check(by_q, linked_sets=[g for g in linked if g])
    if r['state'] == 'FAIL':
        for f in r['findings']:
            _item('A-MEDIAREUSE', f['q'], f"A-MEDIAREUSE: Q{f['q']} reuses Q{f['other_q']}'s picture ({f['md5']})", 'VOID_ITEM')
        _qq_fail_or_amber('A-MEDIAREUSE', f"ITEM DEFECT — the same picture is placed under two questions: "
                                          + _flist([f"Q{f['q']}=Q{f['other_q']}" for f in r['findings']])
                                          + ' — regenerate the later item (ladder R2).', src)
    else:
        _ok('A-MEDIAREUSE', f'{sum(len(v) for v in by_q.values())} picture placement(s), no media part shared across questions.')


def _qq_exam_quality_lines(src):
    """PYQ_COMMON_ENTITIES / PYQ_TEXT_LEAK_CALIBRATED lines of section_rules (Step 5)."""
    txt = src.get('section_rules_text') or src.get('rules_txt') or ''
    m = re.search(r'^PYQ_COMMON_ENTITIES:\s*(\[.*\])\s*$', txt, re.M)
    common = []
    if m:
        try:
            common = json.loads(m.group(1))
        except ValueError:
            common = []
    m2 = re.search(r'^PYQ_TEXT_LEAK_CALIBRATED:\s*(true|false)\s*$', txt, re.M | re.I)
    return common, bool(m2 and m2.group(1).lower() == 'true')


def _qq_gate_calibration(src):
    """GATE_CALIBRATION line of section_rules (Step 5 §4.6 false-FAIL guard): {gate: 'HARD'
    | 'WARN'} — a [D] gate that fails > PYQ_FALSE_FAIL_MAX of the exam's OWN PYQ items is
    wrong for that exam and degrades to WARN there. {} when the line is absent."""
    txt = src.get('section_rules_text') or src.get('rules_txt') or ''
    m = re.search(r'^GATE_CALIBRATION:\s*(\{.*\})\s*$', txt, re.M)
    if not m:
        return {}
    try:
        d = json.loads(m.group(1))
    except ValueError:
        return {}
    return {str(g): str((v or {}).get('mode') or 'HARD').upper() for g, v in d.items() if isinstance(v, dict)}


def _qq_pyq_mode(src):
    """PYQ_MODE line of section_rules ('sparse' | 'full'); None when absent."""
    txt = src.get('section_rules_text') or src.get('rules_txt') or ''
    m = re.search(r'^PYQ_MODE:\s*(sparse|full)\s*$', txt, re.M | re.I)
    return m.group(1).lower() if m else None


def gate_entityleak(blocks, src):
    """A-ENTITYLEAK [D] (G03 R3.2 a-d, R3.3). Ledger recomputed from the figure records:
    problem objects -> given (reaction reactants -> given, agents -> reagent, drawn
    products -> figure_label), option:<key> -> key, other options -> distractor; text
    entities from the dossier's declared entities[] ([J] part, recorded); pictures from
    the docx media parts. Text verdicts WARN when the exam's PYQs are calibrated (R3.8)."""
    bc = _qq_bc()
    sem = src.get('figural_semantic_objects') or {}
    common, calibrated = _qq_exam_quality_lines(src)
    led = bc.EntityLedger(common_entities=common, text_calibrated_warn=calibrated,
                          linked_sets=[[str(q) for q in src.get('passage_linked') or ()], [str(q) for q in src.get('cloze_linked') or ()]])
    cm = _qq_cm(src)
    n_reg = 0
    for b in blocks:
        q = int(b.qnum)
        objs = sem.get(str(q)) or []
        opts = [o for o in objs if isinstance(o, dict) and str(o.get('role') or '').startswith('option:')]
        kidx = _qq_key_index(src, q, len(opts)) if opts else None
        opts.sort(key=lambda o: (len(str(o['role'])), str(o['role'])))
        for i, o in enumerate(opts):
            if o.get('kind') in ('STRUCTURE', 'COORDINATION') and o.get('canonical'):
                led.register(q, 'key' if i == kidx else 'distractor', o['canonical'], 'STRUCTURE'); n_reg += 1
        for o in objs:
            if not isinstance(o, dict) or str(o.get('role') or '').startswith('option:'):
                continue
            c = o.get('canonical')
            if o.get('kind') in ('STRUCTURE', 'COORDINATION') and c:
                led.register(q, 'given', c, 'STRUCTURE'); n_reg += 1
            elif o.get('kind') == 'REACTION' and isinstance(c, str) and c.count('>') == 2:
                rs, ag, ps = c.split('>')
                for part in [p for p in rs.split('.') if p]:
                    led.register(q, 'given', part, 'STRUCTURE'); n_reg += 1
                for part in [p for p in ag.split('.') if p]:
                    led.register(q, 'reagent', part, 'STRUCTURE')
                for part in [p for p in ps.split('.') if p]:
                    led.register(q, 'figure_label', part, 'STRUCTURE'); n_reg += 1
        for ent in ((cm.get(str(q)) or {}).get('entities') or []):
            if isinstance(ent, dict) and ent.get('role') in bc.ENTITY_ROLES:
                led.register(q, ent['role'], ent.get('text'), ent.get('kind') or 'TEXT', concept=ent.get('concept')); n_reg += 1
        for im in (b.images or []):
            if isinstance(im, dict) and (im.get('part') or im.get('rid')):
                led.register_picture(q, im.get('part') or im.get('rid'))
    if n_reg == 0:
        _ok('A-ENTITYLEAK', 'dormant — no entity could be read from the figure records or the dossier.')
        return
    r = led.check()
    bad = [f for f in r['findings'] if f['severity'] == 'FAIL' and f['rule'] != 'c']   # (c) is A-MEDIAREUSE's
    bad_warn = [f for f in r['findings'] if f['severity'] == 'WARN']
    for f in bad:
        _item('A-ENTITYLEAK', f['q'], f"A-ENTITYLEAK ({f['rule']}): Q{f['q']} vs Q{f['other_q']} — {f['reason']}", 'VOID_ITEM')
    if bad:
        _qq_fail_or_amber('A-ENTITYLEAK', f'ITEM DEFECT — {len(bad)} entity leak(s) / reuse(s) across questions: '
                                          + _flist([f"Q{f['q']}<->Q{f['other_q']} ({f['rule']})" for f in bad])
                                          + ' — ladder R2 on the later item.', src)
    elif bad_warn:
        _warn('A-ENTITYLEAK', f'{n_reg} entities registered; reviewer — '
                              + _flist([f"Q{f['q']}<->Q{f['other_q']} ({f['rule']}): {f['reason']}" for f in bad_warn]))
    else:
        _ok('A-ENTITYLEAK', f'{n_reg} entities registered across {len(blocks)} questions; no leak, no shared given.')


def _qq_quality_for(src, q):
    """The subtopic QUALITY block for question q (via concept_map subtopic_id), or None."""
    bc = _qq_bc()
    cm = _qq_cm(src).get(str(q)) or {}
    sid = cm.get('subtopic_id')
    txt = src.get('section_rules_text') or src.get('rules_txt') or ''
    return bc.quality_block_for_subtopic(txt, sid) if sid else None


def gate_stemleak(blocks, src):
    """A-STEMLEAK [D] (G04 R4.3 a-d; OD-3 a). Lexicon, named_concept_rate and
    shown_entity_named_rate from the subtopic's QUALITY block (section_rules, Step 5);
    drawn identities from the figure records; named entities / annotations / trailing
    placeholders from the dossier record (resolved by OPSIN or the reviewer — recorded,
    never invented here). No QUALITY block -> DORMANT (printed; OD-1)."""
    bc = _qq_bc()
    sem = src.get('figural_semantic_objects') or {}
    cm = _qq_cm(src)
    bad, dormant, checked = [], 0, 0
    for b in blocks:
        q = str(b.qnum)
        qb = _qq_quality_for(src, q)
        if not qb:
            dormant += 1
            continue
        rec = cm.get(q) or {}
        drawn = []
        for o in (sem.get(q) or []):
            if isinstance(o, dict) and o.get('canonical') and o.get('kind') in ('STRUCTURE', 'COORDINATION'):
                drawn.append(bc.structure_identity(o['canonical'], reperceive=False))
        named = [(n, i) for n, i in (rec.get('named_entities') or []) if n]
        stem = block_stem_text(b)
        asked = re.findall(r'\b([A-Z])\b(?=\s*(?:is|are|,|\.|\?|$))', stem)
        r = bc.stem_leak_check(stem, qb.get('tested_concept_lexicon') or [],
                               named_concept_rate=qb.get('named_concept_rate') or 0.0,
                               drawn_identities=drawn, named_entities=named,
                               shown_entity_named_rate=(qb.get('shown_entity_named_rate') if isinstance(qb.get('shown_entity_named_rate'), (int, float)) else 0.0),
                               scheme_annotations=rec.get('scheme_annotations') or [],
                               condition_vocab=rec.get('condition_vocab') or [],
                               trailing_placeholders=rec.get('trailing_placeholders') or [],
                               asked_placeholders=list(set(asked) | set(rec.get('asked_placeholders') or [])),
                               multi_step_lettered_allowed=bool(rec.get('multi_step_lettered_allowed')))
        checked += 1
        if r['state'] == 'FAIL':
            bad.append(f"Q{q}: {r['reason']}")
            _item('A-STEMLEAK', q, 'A-STEMLEAK: ' + r['reason'], 'VOID_ITEM')
    if bad and _qq_gate_calibration(src).get('A-STEMLEAK') == 'WARN':
        # §4.6: Step 5 measured this gate failing > PYQ_FALSE_FAIL_MAX of the exam's OWN
        # PYQ stems — the rule is wrong for this exam; WARN (listed on the bench card)
        for f in list(ITEM_FINDINGS):
            if f.get('gate') == 'A-STEMLEAK':
                ITEM_FINDINGS.remove(f)
        _warn('A-STEMLEAK', f'CALIBRATED WARN (GATE_CALIBRATION: the exam\'s own PYQ fail this rule) — {len(bad)} stem(s): ' + _flist(bad))
    elif bad:
        _qq_fail_or_amber('A-STEMLEAK', f'ITEM DEFECT — {len(bad)} stem(s) give the answer away or carry a non-agent '
                                        f'annotation / unasked placeholder: ' + _flist(bad) + ' — ladder R2s (rewrite the stem only).', src)
    elif checked:
        _ok('A-STEMLEAK', f'{checked} stem(s) checked; {dormant} DORMANT (no QUALITY block).')
    else:
        _ok('A-STEMLEAK', f'DORMANT — no subtopic QUALITY block in section_rules (run Step 5 of release 2026.11.03); {dormant} question(s) unchecked — OD-1: recorded, never a stop.')


def gate_stemform(blocks, src):
    """A-STEMFORM [D] (G04 R4.4). pattern_key (dossier) must be one the subtopic's
    PYQs observe (section_rules PATTERN_KEYS of that entry, cascading to the whole
    file when the entry lists < 5); the question line's word count within
    [min, max(max, 1.2 x p90)]. No pattern anywhere -> N/A for that item."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    txt = src.get('section_rules_text') or src.get('rules_txt') or ''
    all_pk = set(re.findall(r'"pattern_key":\s*"([^"]+)"', txt))
    bad, checked = [], 0
    for b in blocks:
        q = str(b.qnum)
        rec = cm.get(q) or {}
        qb = _qq_quality_for(src, q)
        if not qb:
            continue
        sid = rec.get('subtopic_id')
        _m = re.search(r'^[ \t]*subtopic_id:[ \t]*' + re.escape(str(sid)) + r'[ \t\r]*$', txt, re.M) if sid else None
        i = _m.start() if _m else -1
        j = txt.find('\n--- Subtopic:', i) if i >= 0 else -1
        entry = txt[i:j if j > 0 else len(txt)] if i >= 0 else ''
        pks = set(re.findall(r'"pattern_key":\s*"([^"]+)"', entry))
        level = 'subtopic'
        if len(re.findall(r'"raw_count":\s*(\d+)', entry)) and sum(int(x) for x in re.findall(r'"raw_count":\s*(\d+)', entry)) < bc.STEM_PATTERN_MIN_POOL:
            pks, level = all_pk, 'section'
        m = re.search(r'stem_word_count: min=(\d+) max=(\d+)', entry)
        stats = {'min': int(m.group(1)) if m else 0, 'max': int(m.group(2)) if m else 0,
                 'p90': (qb.get('stem_word_count_pct') or {}).get('p90', int(m.group(2)) if m else 0)}
        wc = bc.stem_word_count(block_stem_text(b).split('\n')[0])
        r = bc.stem_form_check(rec.get('pattern_key'), pks, wc, bc.stem_length_bound(stats), level)
        if r['state'] == 'N/A':
            continue
        checked += 1
        if r['state'] == 'FAIL':
            bad.append(f"Q{q}: {r['reason']}")
            _item('A-STEMFORM', q, 'A-STEMFORM: ' + r['reason'], 'VOID_ITEM')
    if bad:
        _qq_fail_or_amber('A-STEMFORM', f'ITEM DEFECT — {len(bad)} stem(s) off the exam\'s observed pattern or length: '
                                        + _flist(bad) + ' — ladder R2s.', src)
    elif checked:
        _ok('A-STEMFORM', f'{checked} stem(s) match an observed pattern_key within the length bound.')
    else:
        _ok('A-STEMFORM', 'DORMANT — no QUALITY block / no observed pattern (OD-1: recorded).')


def gate_distractor(blocks, src):
    """A-DISTRACTOR [D] (G06 R6.1 / R6.3 a, b, c, c2, f). Options and key from the figure
    records; mechanisms, class word, stated formula, reagents from the dossier record.
    [J] parts (existence, text-option class) are the reviewer's (A-REVIEW)."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    fig_rows_by_q = _qq_options_by_q(src)               # v2.52: the FIGURE option records (not the registry counts)
    bad, checked, reviewer = [], 0, []
    rekeyed = []                                        # v2.49 (release 2026.12.08, K1)
    for b in blocks:
        q = str(b.qnum)
        rec = cm.get(q) or {}
        n_opts = len(fig_rows_by_q.get(q) or _option_rows_for(b, src))   # v2.52 P-A5: the real options
        if n_opts == 0:
            continue
        mech = rec.get('distractor_mechanisms')
        # v2.49 (K1): a re-keyed question's mechanism record describes the AUTHOR's key (no truthful remap exists) —
        # its key-relative checks (record count, c2, c) do not apply; (a), (b) and (f) still run on the delivered key
        _rk = isinstance(rec.get('rekey_refresh'), dict)
        if _rk:
            rekeyed.append(f'Q{q}')
        if (mech is not None or _paper_is_qq(src)) and not _rk:
            _ans = (src.get('answers') or {}).get(str(q))
            _kss = int(rec.get('key_set_size') or (len(_ans) if isinstance(_ans, (list, tuple)) else 1) or 1)
            rr = bc.distractor_record_check(mech or [], n_opts, _kss,
                                            rec.get('mechanism_family') or 'chemistry')
            if rr['state'] == 'FAIL':
                bad.append(f"Q{q} record: {rr['reason']}")
        rows = fig_rows_by_q.get(q)
        if rows and all(k == 'STRUCTURE' for _l, k, _p in rows):
            smiles = [p for _l, _k, p in rows]
            kidx = _qq_key_index(src, q, len(smiles))
            key = smiles[kidx] if kidx is not None else None
            checked += 1
            if rec.get('class_word'):
                r = bc.class_predicate_check(rec['class_word'], smiles)
                if r['state'] == 'FAIL':
                    bad.append(f"Q{q} (a): {r['reason']}")
            if rec.get('stated_formula') or rec.get('stated_dbe') is not None:
                r = bc.data_consistency_check(smiles, rec.get('stated_formula'), rec.get('stated_dbe'))
                if r['state'] == 'FAIL':
                    bad.append(f"Q{q} (b): {r['reason']}")
            if key is not None and mech:
                dmech = [m for i, m in enumerate(mech)] if len(mech) == len(smiles) - 1 else mech
                dist = [s for i, s in enumerate(smiles) if i != kidx]
                if not _rk:
                    r = bc.mechanism_formula_check(dist, key, dmech, rec.get('reagent_unit_formula'))
                    if r['state'] == 'FAIL':
                        bad.append(f"Q{q} (c2): {r['reason']}")
                    givens = rec.get('given_smiles') or []
                    r = bc.inventory_check(dist, givens, rec.get('reagents') or [], key_smiles=key, mechanisms=dmech,
                                           stated_formula=rec.get('stated_formula'))
                    if r['state'] == 'FAIL':
                        bad.append(f"Q{q} (c): {r['reason']}")
                    if r.get('reviewer'):
                        reviewer.append(f'Q{q}')
                qb = _qq_quality_for(src, q) or {}
                share = qb.get('near_isomer_share')
                r = bc.near_isomer_check(dist, key, share if isinstance(share, (int, float)) else 0.0,
                                         exempt=str((rec.get('ladder') or {}).get('rung', '')) in ('R4', "R4'"))
                if r['state'] == 'FAIL':
                    bad.append(f"Q{q} (f): {r['reason']}")
    for f in bad:
        _item('A-DISTRACTOR', f.split(' ')[0][1:], 'A-DISTRACTOR: ' + f, 'VOID_ITEM')
    if bad:
        _qq_fail_or_amber('A-DISTRACTOR', f'ITEM DEFECT — {len(bad)} implausible / eliminable / unrecorded distractor finding(s): '
                                          + _flist(bad) + ' — ladder R2o.', src)
    elif checked or reviewer:
        _ok('A-DISTRACTOR', f'{checked} structure option set(s) pass class / data / inventory / mechanism checks'
                            + (f'; reviewer: {_flist(reviewer)}' if reviewer else '')
                            + (f'; {_flist(rekeyed)} re-keyed: mechanism checks not applicable' if rekeyed else '') + '.')
    else:
        _ok('A-DISTRACTOR', 'dormant — no structure option set with a recorded key (text options -> A-REVIEW).')


def gate_consist(blocks, src):
    """A-CONSIST [D] (G09 R9.1 a, c): stem agents (dossier stem_agents) ⊆ figure agents
    (REACTION canonical middle part / descriptor agents); a stereoisomer_count item's
    counted object drawn without stereo marks."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    sem = src.get('figural_semantic_objects') or {}
    bad, checked = [], 0
    for b in blocks:
        q = str(b.qnum)
        rec = cm.get(q) or {}
        objs = [o for o in (sem.get(q) or []) if isinstance(o, dict)]
        fig_agents = []
        counted = None
        for o in objs:
            c = o.get('canonical')
            if o.get('kind') == 'REACTION' and isinstance(c, str) and c.count('>') == 2:
                fig_agents += [a for a in c.split('>')[1].split('.') if a]
            d = o.get('descriptor') if isinstance(o.get('descriptor'), dict) else {}
            fig_agents += [str(a) for a in (d.get('agents') or []) if a]
            if str(o.get('role') or '') == 'problem' and o.get('kind') in ('STRUCTURE', 'COORDINATION') and counted is None:
                counted = c
        stem_agents = rec.get('stem_agents') or []
        ask = str(rec.get('shape') or rec.get('figural_ask_type') or '').split('|')[0] or None
        if not stem_agents and ask != 'stereoisomer_count':
            continue
        r = bc.consist_check(stem_agents, fig_agents, ask_type=ask, counted_smiles=counted,
                             pyq_phrase_states_constitution=bool(rec.get('pyq_phrase_states_constitution')))
        if r['state'] == 'N/A':
            continue
        checked += 1
        if r['state'] == 'FAIL':
            bad.append(f"Q{q}: {r['reason']}")
            _item('A-CONSIST', q, 'A-CONSIST: ' + r['reason'], 'VOID_ITEM')
    if bad:
        _qq_fail_or_amber('A-CONSIST', f'ITEM DEFECT — {len(bad)} stem/figure inconsistenc(ies): ' + _flist(bad) + ' — ladder R2s.', src)
    elif checked:
        _ok('A-CONSIST', f'{checked} item(s): every stem agent is in its figure; counted objects drawn without stereo marks.')
    else:
        _ok('A-CONSIST', 'dormant — no stem agents / stereoisomer-count item recorded.')


def gate_stereodecl(src):
    """A-STEREODECL [D] (owner Q-A). Every figure object carrying stereo_declared is checked
    bc.stereo_declaration_check(canonical, declared); undeclared on a 2026.11.03 paper is
    a WARN (never a block)."""
    bc = _qq_bc()
    sem = src.get('figural_semantic_objects') or {}
    bad, undeclared, checked = [], 0, 0
    for q, objs in sem.items():
        for o in (objs or []):
            if not isinstance(o, dict) or o.get('kind') not in ('STRUCTURE', 'COORDINATION') or not o.get('canonical'):
                continue
            if 'stereo_declared' not in o:
                undeclared += 1
                continue
            r = bc.stereo_declaration_check(o['canonical'], o.get('stereo_declared'))
            if r['state'] == 'N/A':
                continue
            checked += 1
            if r['state'] == 'FAIL':
                bad.append(f"Q{q} {o.get('role')}: {r['reason']}")
            elif r['state'] == 'WARN':
                undeclared += 1
    for f in bad:
        _item('A-STEREODECL', f.split(' ')[0][1:], 'A-STEREODECL: ' + f, 'VOID_ITEM')
    if bad:
        _qq_fail_or_amber('A-STEREODECL', f'ITEM DEFECT — {len(bad)} structure(s) whose SMILES encodes a different '
                                          f'stereo-descriptor set than the author declared: ' + _flist(bad) + ' — ladder R2o.', src)
    elif undeclared and _paper_is_qq(src):
        _warn('A-STEREODECL', f'{checked} declaration(s) agree; {undeclared} structure(s) carry no stereo_declared line (R1.6: declare intent per structure).')
    elif checked:
        _ok('A-STEREODECL', f'{checked} stereo declaration(s) agree with their SMILES.')
    else:
        _ok('A-STEREODECL', 'dormant — no structure carries a stereo_declared line' + (
            ' (no structures declared on this paper).' if _paper_is_current(src) else ' (pre-2026.11.03 paper or no structures).'))


def gate_itemrule(blocks, src):
    """A-ITEMRULE [D] (G07 R7.2-R7.4; G11). ITEM_RULES.LONGEST_KEY and MIDDLE_VALUE_KEY
    recomputed on the DELIVERED option text with the registry / dossier key; suspended
    only by MEASURED PYQ rate (style_profile.item_rules) — never by absence."""
    bc = _qq_bc()
    ir = (src.get('style_profile') or {}).get('item_rules') or {}
    bad, checked, suspended = [], 0, []
    for rid in ('LONGEST_KEY', 'MIDDLE_VALUE_KEY'):
        if bc.item_rule_suspended(ir, rid):
            suspended.append(rid)
    for b in blocks:
        labs = _option_rows_for(b, src)                  # v2.52 P-A5: the real options, never statement lines
        texts = [t for _tok, _full, t in labs]
        if not texts or not all(texts):
            continue
        k = _qq_key_index(src, b.qnum, len(texts))
        if k is None:
            continue
        checked += 1
        for rid, fn in (('LONGEST_KEY', bc.item_longest_key), ('MIDDLE_VALUE_KEY', bc.item_middle_value_key)):
            if rid in suspended:
                continue
            if fn(texts, k) == 'FAIL':
                bad.append(f'Q{b.qnum}: {rid}')
                _item('A-ITEMRULE', b.qnum, f'A-ITEMRULE: {rid}', 'VOID_ITEM')
    if bad:
        _qq_fail_or_amber('A-ITEMRULE', f'ITEM DEFECT — {len(bad)} surface cue(s) to the key: ' + _flist(bad)
                                        + ' — ladder R2o (rebalance option wording; the key\'s meaning never changes).', src)
    elif checked:
        _ok('A-ITEMRULE', f'{checked} keyed text-option item(s): no longest-key / middle-value cue'
                          + (f' (suspended by PYQ measurement: {suspended})' if suspended else '') + '.')
    else:
        _ok('A-ITEMRULE', 'dormant — no keyed text-option item (picture options -> A-OPTDISTINCT / A-DISTRACTOR).')


def _doc_all_texts(doc):
    """Every paragraph text of the delivered docx, body tables included (in order). Never raises."""
    out = []
    try:
        out += [p.text for p in doc.paragraphs]
        for t in getattr(doc, 'tables', []) or []:
            for row in t.rows:
                for cell in row.cells:
                    out += [p.text for p in cell.paragraphs]
    except Exception:                                   # noqa: BLE001
        pass
    return out


def gate_paper_clean(doc, src):
    """A-PAPER-CLEAN (v2.49, release 2026.12.08, LAW-PRINT-2; WARN only — never FAIL, never an item finding, never
    routed). The question paper carries only the questions: a paragraph holding one of this paper's delivery-footer
    lines (registry chain_footer, amber or info, its 'Q<n>: ' prefix removed, >= 20 chars) or a framework-only marker
    (bc.R1B_PAPER_MARKERS) is an engine defect, reported in the auditor output only."""
    bc = _qq_bc()
    if not hasattr(bc, 'paper_clean_findings'):
        _ok('A-PAPER-CLEAN', 'dormant — engine without paper_clean_findings.')
        return
    ent = _qq_entry(src) or {}
    cf = ((ent.get('difficulty_state') or {}).get('chain_footer') or {}) if isinstance(ent.get('difficulty_state'), dict) else {}
    lines = [str(x) for k in ('amber', 'info') for x in (cf.get(k) or []) if isinstance(cf.get(k), list)]
    hits = bc.paper_clean_findings(_doc_all_texts(doc), lines)
    if hits:
        qs = sorted({h['q'] for h in hits if h.get('q') is not None})
        _warn('A-PAPER-CLEAN', 'framework text found in the paper ('
              + (', '.join(f'Q{q}' for q in qs) if qs else f'{len(hits)} paragraph(s)')
              + ') — engine defect: ' + '; '.join(h['what'] for h in hits[:5]))
    else:
        _ok('A-PAPER-CLEAN', 'the paper carries only the questions (no delivery line, no framework marker).')


def gate_review(src, args=None):
    """A-REVIEW (G12 R12.1; OD-5 a). FINAL phase on a 2026.11.03 paper: every item carries
    a review record (concept_map[q].review, written by the IN-SESSION independent review of
    Create S13-2G and bound by paper_md5); a key disagreement, low confidence or contested
    selectivity is an item defect (ladder R2). Pre-commit phase: dormant (the review runs
    after the sweep).
    GAP-2026-11-04 A9: a record {status: 'NOT_RUN', reason} (the review could not run in
    this runtime — S13-2G fallback) is a WARN that names the reason, never a FAIL. A MISSING
    record is an S13-2G defect [HS:INFRA], never a user task — the message names no user
    step (the review is never handed to the user, OD-5 restated 2026.11.04)."""
    phase = getattr(args, 'phase', 'final') if args is not None else src.get('_phase', 'final')
    cm = _qq_cm(src)
    if phase == 'precommit':
        _ok('A-REVIEW', 'dormant — pre-commit sweep; the in-session independent review (S13-2G) runs after it.')
        return
    if not _paper_is_qq(src):
        _ok('A-REVIEW', 'dormant — per-batch audit (no registry entry yet); armed at S13-4c.' if _paper_is_current(src)
            else 'dormant — pre-2026.11.03 paper (EC-V18).')
        return
    if _qq_entry(src) is None:
        # GAP-2026-11-04 (release review): a PER-BATCH audit has no registry preview /
        # committed entry yet and the review runs only after S13-2F — never a batch FAIL.
        _ok('A-REVIEW', 'dormant — per-batch audit (no registry entry yet); the in-session review runs after S13-2F.')
        return
    bad_missing = sorted((q for q, e in cm.items() if not isinstance(e, dict) or not isinstance(e.get('review'), dict)),
                     key=lambda x: int(x) if str(x).isdigit() else 0)
    bad_defect, not_run = [], {}
    bad_cov, by_majority = [], []
    disclosed_r = []
    bc = _qq_bc()
    # v2.40 (GAP-2026-11-10 LAW-ORG-7 UNANIMOUS-KEY): on a paper produced at or after 2026.11.10 a key is valid only
    # when the author and C_SOLVERS blind solvers agree (concept_map[q].key_votes.unanimous). Panel / majority / re-key
    # certifications and a NOT_RUN review are item defects there (the slot is REPLACED — never certified by vote).
    _rel_r = str(((_qq_entry(src) or {}).get('qindex_cert') or {}).get('framework_release') or '')
    _strict_r = bool(re.match(r'^\d{4}\.\d{2}\.\d{2}', _rel_r)) and _rel_r[:10] >= '2026.11.10'
    # v2.39 (REVIEW-COVERAGE-LAW): once ANY record carries item_hash (a 2026.11.09 producer), EVERY item's
    # latest record must be bound to the hash of the block actually delivered (--item-hashes, computed
    # here from the docx — never declared). A stale or missing binding is an item finding (ladder RV).
    _hashes = src.get('_item_hashes') if isinstance(src.get('_item_hashes'), dict) else {}
    _cov_on = bool(_hashes) and any(isinstance(e, dict) and isinstance(e.get('review'), dict)
                                    and e['review'].get('item_hash') for e in cm.values())
    for q, e in cm.items():
        rv = e.get('review') if isinstance(e, dict) else None
        if not isinstance(rv, dict):
            continue
        if _cov_on and str(q) in _hashes and rv.get('item_hash') != _hashes.get(str(q)):
            bad_cov.append(f'Q{q}')
            _item('A-REVIEW-COVERAGE', q, f'A-REVIEW-COVERAGE: Q{q} review bound to a different text than the '
                                           f'delivered block — a delta review is required', 'VOID_ITEM')
            continue
        if _strict_r:
            _kv = e.get('key_votes') if isinstance(e.get('key_votes'), dict) else {}
            _cbs = rv.get('certified_by')
            # v2.42 (GAP-2026-11-14-BATCH-COMPLETE, OD-2026-11-14 R1 / R5 / R9; LAW-ORG-7 amended): a key is valid when
            # the author and THREE fresh solvers agree ('unanimous'), or a fresh adjudicator decided it ('adjudicated',
            # 'rekey' — key_votes.adjudicated True and decided_key = the delivered key), or it was DISCLOSED under R5b /
            # the terminal (an AMBER line, never a FAIL). A two-solver 'unanimous' record is accepted only when written by
            # the migration (key_votes.rule 'BV1'). 'panel', 'majority' and NOT_RUN stay item defects.
            _dk = _kv.get('decided_key')
            _dl = (src.get('answers') or {}).get(str(q))
            if _dl is None:
                _dl = next((e.get(_f) for _f in ('answer', 'correct_option', 'key') if e.get(_f) is not None), None)
            # a registry-only audit (no --key sidecar) carries no delivered key: the decided key stands — S13-1.2
            # (fa.bc_check_bound) proved delivered == decided before the commit
            _same = (_dk is not None and (_dl is None or
                     (bc.bc_same_answer(_dk, _dl, str(e.get('qtype') or 'mcq'))
                      if hasattr(bc, 'bc_same_answer') else str(_dk).strip().upper() == str(_dl).strip().upper())))
            _three = all(_kv.get(f'solver_{_k}') is not None for _k in (1, 2, 3))
            if _cbs == 'disclosed' and _kv.get('certified_by') == 'disclosed' and _same:
                disclosed_r.append(f'Q{q}')
                continue
            _valid = (str(rv.get('status') or '').upper() != 'NOT_RUN' and _cbs not in ('panel', 'majority') and (
                (_cbs in (None, 'unanimous') and _kv.get('unanimous') is True and (_three or _kv.get('rule') == 'BV1'
                                                                                 or _kv.get('rule') is None))
                or (_cbs in ('adjudicated', 'rekey') and _kv.get('adjudicated') is True and _same)))
            if not _valid:
                bad_defect.append(f'Q{q}')
                _item('A-REVIEW', q, f'A-REVIEW: Q{q} key is neither unanimous (author + {getattr(bc, "C_SOLVERS", 3)} '
                                     f'fresh solvers) nor decided to the delivered key by the in-batch decider (LAW-ORG-7 / LAW-BC-4) — '
                                     f'an engine defect at this stage (LAW-BC-8)', 'VOID_ITEM')
                continue
        if str(rv.get('status') or '').upper() == 'NOT_RUN':
            not_run.setdefault(str(rv.get('reason') or 'no reason recorded'), []).append(str(q))
            continue
        _cb = rv.get('certified_by')
        if _cb == 'panel':
            # re-derived, never declared: a strict majority of the recorded panel agrees with the key
            # the sidecar's full history, else the panel records the review itself carries (a registry-only
            # final audit: review_history is not committed — the registry stays small)
            _src_h = e.get('review_history') or rv.get('panel') or []
            _hist = [r for r in _src_h if isinstance(r, dict)
                     and (not _hashes or r.get('item_hash') == _hashes.get(str(q), r.get('item_hash')))]
            if bc.review_panel_majority(_hist[-bc.REVIEW_PANEL_SIZE:])['certified']:
                continue
        elif _cb == 'majority' and bc.slot_chain_exhausted(rv.get('chain'), 'dispute'):
            by_majority.append(f'Q{q} ({rv.get("agree")}/{rv.get("n")})')
            continue
        if rv.get('key_agrees') is False or rv.get('confidence') == 'low' or _cb in ('panel', 'majority') \
                or str(rv.get('selectivity_basis') or '').lower().startswith('contested') or rv.get('verdict') == 'FAIL':
            bad_defect.append(f'Q{q}')
            _item('A-REVIEW', q, 'A-REVIEW: ' + str(rv.get('reason') or 'reviewer disagrees / low confidence'), 'VOID_ITEM')
    if bad_cov:
        _fail('A-REVIEW', f'{len(bad_cov)} item(s) were changed after their independent review (item_hash mismatch) — '
                          f'ladder RV, a delta review: ' + _flist(bad_cov))
    elif bad_missing:
        _fail('A-REVIEW', f'{len(bad_missing)} item(s) carry NO independent-review record — an S13-2G binding defect '
                          f'[HS:INFRA] (the in-session review stamps every item, a verdict or NOT_RUN): ' + _flist(bad_missing))
    elif bad_defect:
        _fail('A-REVIEW', f'ITEM DEFECT — reviewer disagrees with the key or rates confidence low on: ' + _flist(bad_defect) + ' — ladder R2.')
    elif not_run:
        _warn('A-REVIEW', 'independent review NOT RUN on ' + '; '.join(
            f"{_flist(sorted(qs, key=lambda x: int(x) if x.isdigit() else 0))} ({why})" for why, qs in sorted(not_run.items()))
            + ' — recorded and disclosed in the footer (GAP-2026-11-04 A5); never a stop.')
    elif by_majority:
        _warn('A-REVIEW', 'AMBER — certified by majority of independent reviews after the dispute chain was exhausted '
                          '(OD-2026-11-09): ' + ', '.join(by_majority))
    elif disclosed_r:
        _warn('A-REVIEW', 'AMBER — key disclosed under R5b / the terminal (OD-2026-11-14 R5 / R9; named in the footer): '
                          + ', '.join(disclosed_r))
    else:
        _ok('A-REVIEW', f'{len(cm)} item(s) independently reviewed; every key agreed or was decided in its batch (LAW-BC-4).')


def gate_qualitystatus(src, args=None):
    """A-QUALITYSTATUS (OD-9 a). On a 2026.11.03 paper every item carries quality_status;
    UNRESOLVED items are listed here (UNCERTIFIED_ITEMS -> the certificate's
    uncertified_items) and the paper is reported NOT CERTIFIED — a WARN, never a stop;
    Deliver refuses it without --accept-uncertified."""
    cm = _qq_cm(src)
    if not _paper_is_qq(src):
        _ok('A-QUALITYSTATUS', 'dormant — per-batch audit (no registry entry yet); S13-2F stamps every item.'
            if _paper_is_current(src) else 'dormant — pre-2026.11.03 paper.')
        return
    if _qq_entry(src) is None:
        # GAP-2026-11-04 (release review): the stamps are written by S13-2F — a PER-BATCH
        # audit (no registry preview / committed entry) can never carry them.
        _ok('A-QUALITYSTATUS', 'dormant — per-batch audit (no registry entry yet); S13-2F stamps every item.')
        return
    bc = _qq_bc()
    unres = bc.certificate_uncertified({q: (e.get('quality_status') if isinstance(e, dict) else None) for q, e in cm.items()})
    UNCERTIFIED_ITEMS.clear()
    UNCERTIFIED_ITEMS.update(unres)
    bad_missing = [q for q, e in cm.items() if not isinstance(e, dict) or 'quality_status' not in e]
    phase = getattr(args, 'phase', 'final') if args is not None else src.get('_phase', 'final')
    if bad_missing and phase == 'precommit':
        # The stamps are written by S13-2F WHEN the certificate is issued — on the sweep
        # itself they are legitimately absent (a stamp before the audit would be a lie).
        if unres:
            _warn('A-QUALITYSTATUS', f'NOT CERTIFIED — {len(unres)} item(s) stamped UNRESOLVED: '
                                     + _flist([f'Q{q}' for q in unres]) + f'; {len(bad_missing)} item(s) await their stamp (written with the certificate).')
        else:
            _ok('A-QUALITYSTATUS', f'pre-commit sweep — {len(bad_missing)} item(s) await their stamp (written with the certificate); none UNRESOLVED.')
    elif bad_missing:
        _fail('A-QUALITYSTATUS', f'{len(bad_missing)} item(s) carry no quality_status (S13-2F must stamp CERTIFIED / UNRESOLVED on every item): ' + _flist(sorted(bad_missing)))
    elif unres:
        _warn('A-QUALITYSTATUS', f'NOT CERTIFIED — {len(unres)} item(s) carry findings that survived ladder R5: '
                                 + _flist([f'Q{q}' for q in unres]) + ' (certificate.uncertified_items; TestDeliver refuses without --accept-uncertified).')
    else:
        _ok('A-QUALITYSTATUS', f'{len(cm)} item(s) CERTIFIED.')


def gate_readiness(src):
    """A-READINESS (G10, OD-1 — advisory by owner decision). Prints the paper's recorded
    quality-readiness (registry question_index entry quality_readiness, written at S3)
    so a DEGRADED paper is visible in the audit, never only in a footer line."""
    e = _qq_entry(src) or {}
    _reg_rd = (src.get('registry') or {}).get('quality_readiness')
    rd = e.get('quality_readiness') or ((_reg_rd or {}).get(_this_paper_id(src) or '') if isinstance(_reg_rd, dict) else None)
    if not isinstance(rd, dict):
        _ok('A-READINESS', 'dormant — per-batch audit (no registry entry yet); printed at S13-2F / S13-4c.'
            if _paper_is_current(src) else 'dormant — no quality_readiness record on this paper (pre-2026.11.03 run).')
        return
    deg = rd.get('degraded') or []
    # v2.37 (DL-46): a control reported N/A / DORMANT (e.g. G-DIFF-FLOOR without enough
    # content-full records) is not degraded but is NOT active either — it is named, never
    # folded into "every control ACTIVE"
    _nm = sorted(f"{c} ({(r or {}).get('status')})" for c, r in (rd.get('controls') or {}).items()
                 if isinstance(r, dict) and str(r.get('status')) not in ('PASS',) and c not in deg)
    if deg:
        _warn('A-READINESS', 'DEGRADED QUALITY — these controls were DORMANT when the paper was written (OD-1: run continued): ' + _flist(deg)
              + (f'; also not measuring: {", ".join(_nm)}' if _nm else ''))
    elif _nm:
        _ok('A-READINESS', 'every quality input was present when the paper was written; controls NOT measuring: ' + ', '.join(_nm) + '.')
    else:
        _ok('A-READINESS', 'every quality control was ACTIVE when the paper was written.')


def gate_shapemix(src):
    """A-SHAPEMIX [D] (G05 R5.7; OD-6 c floors AND caps). Counts of concept_map[q].shape
    against blueprint shape_target_per_paper[<mock>]; infeasible shapes recorded in the
    blueprint are never a defect."""
    bc = _qq_bc()
    bp = src.get('blueprint') or {}
    tg = (bp.get('shape_target_per_paper') or {})
    mk = str(src.get('_mockN') or src.get('mock_n') or '')
    per = tg.get(mk) if isinstance(tg, dict) else None
    cm = _qq_cm(src)
    if not isinstance(per, dict) or not per or not cm:
        _ok('A-SHAPEMIX', 'DORMANT — no shape_target_per_paper for this paper (run bp_refresh / ScopedBlueprint 1.13.0) or no concept_map (OD-1: recorded).')
        return
    if src.get('through_q'):
        _ok('A-SHAPEMIX', 'dormant — partial-paper mode; the shape mix is a whole-paper target.')
        return
    # shape recorded as 'ask_type' or 'ask_type|grammar' — the plan keys are bare ask types
    # v2.45 (GAP-2026-11-19-S13-2F-LOOP P7): one shape vocabulary (bc.canonical_shape — 'matching' is 'match')
    _canon = getattr(bc, 'canonical_shape', lambda x: str(x).split('|')[0].strip())
    counts, items_by_shape = {}, {}
    for q, e in cm.items():
        if isinstance(e, dict) and e.get('shape'):
            sh = _canon(e['shape'])
            counts[sh] = counts.get(sh, 0) + 1
            items_by_shape.setdefault(sh, []).append(str(q))
    # infeasibility is DERIVED from the artefacts (QQ-0): a planned shape no subtopic of
    # this paper's items uses in the exam's own PYQ (QUALITY block shape_shares) cannot
    # be met and is recorded, never a defect.
    txt = src.get('section_rules_text') or src.get('rules_txt') or ''
    usable = set()
    for q, e in cm.items():
        qb = _qq_quality_for(src, q) or {}
        for k in (qb.get('shape_shares') or {}):
            usable.add(_canon(k))
    # v2.45 (P4 / P7, LAW-PLAN-CHECK-1): the SAME effective targets the planner used (bc.shape_targets_effective —
    # aliases merged, s1 targets summing to the paper's slots, s2 / 'other' left to A-AXIS2)
    _eff = getattr(bc, 'shape_targets_effective', None)
    if _eff is not None:
        per = _eff(per, len([q for q in cm if isinstance(cm.get(q), dict)]))
        if not per:
            _ok('A-SHAPEMIX', 'DORMANT — every shape target of this paper is s2 / other (A-AXIS2 reads them).')
            return
    infeasible = [sh for sh in per if usable and sh not in usable]
    # the PLANNER's own record (S3-12d SHAPE_PLAN['_infeasible'], committed on the entry):
    # a floor it could not place with the slots it had is recorded, never a defect
    _ent = _qq_entry(src) or {}
    for sh in (_ent.get('shape_infeasible') or []):          # v2.45: includes the planner's plan relief (P4)
        sh = _canon(sh)
        if sh in per and sh not in infeasible:
            infeasible.append(sh)
    per = {k: v for k, v in per.items() if k != 'other'}      # 'other' is not a shape to plan or count
    # v2.37 (GAP-2026-11-05 G4): s2 shape targets (statement / match / sequence / assertion_
    # reason, stamped shape_rule 's2') are the WARN-only A-AXIS2's — this QQ gate reads the
    # s1 set only, so a new measurement can never open a path to NOT CERTIFIED.
    per = {k: v for k, v in per.items() if not (isinstance(v, dict) and str(v.get('shape_rule') or '').lower() == 's2')}
    if not per:
        _ok('A-SHAPEMIX', 'DORMANT — every shape target of this paper is s2 (A-AXIS2 reads them).')
        return
    r = bc.shape_mix_check(counts, per, infeasible=infeasible)
    if r['state'] == 'FAIL' and _nf_disclosed(src).get('A-SHAPEMIX'):
        # v2.45 (P6, OD-A): the shape mix is a COMPOSITION target — once S13-2F (or the last batch's STEP B,
        # fa.bc_last_batch_route) disclosed it, it is an AMBER line and names no item (nothing is re-authored)
        _nf_verdict('A-SHAPEMIX', 'shape mix off the exam\'s measured plan: ' + _flist(
            [f"{f['shape']} {f['count']} ({f['direction']})" for f in r['findings']]), src)
        return
    if r['state'] == 'FAIL':
        # ITEM findings so the ladder has a question to move: an over-cap / excess shape
        # names its surplus items; a below-floor / shortfall shape names items of the
        # shapes that are ABOVE their target (the ones a rebuild into the short shape
        # would come from). Every named item is a ladder R3 candidate, never a stop.
        over = {f['shape']: f for f in r['findings'] if f['direction'] in ('above cap', 'excess')}
        short = [f for f in r['findings'] if f['direction'] in ('below floor', 'shortfall')]
        named = set()
        for sh, f in over.items():
            lim = int(f.get('cap') if f['direction'] == 'above cap' else f.get('target') or 0)
            for q in items_by_shape.get(sh, [])[lim:]:
                named.add(q)
        if short:
            donors = [sh for sh in counts if counts[sh] > int((per.get(sh) or {}).get('target') or 0)]
            deficit = sum(int(f.get('floor') if f['direction'] == 'below floor' else f.get('target') or 0) - f['count'] for f in short)
            for sh in donors:
                surplus = counts[sh] - int((per.get(sh) or {}).get('target') or 0)
                for q in items_by_shape.get(sh, [])[-surplus:] if surplus > 0 else []:
                    if deficit <= 0:
                        break
                    named.add(q); deficit -= 1
        for q in sorted(named, key=lambda x: int(x) if x.isdigit() else 0):
            _item('A-SHAPEMIX', q, 'A-SHAPEMIX: shape mix off plan — rebuild into an under-target shape valid for the subtopic', 'VOID_ITEM')
        _msg_sm = ('shape mix off the exam\'s measured plan: ' + _flist([f"{f['shape']} {f['count']} ({f['direction']})" for f in r['findings']])
                   + (f'; infeasible (recorded): {infeasible}' if infeasible else ''))
        if named:
            _qq_fail_or_amber('A-SHAPEMIX', _msg_sm + f' — ladder R3 on {_flist(sorted("Q" + q for q in named))}', src)
        else:
            # no item can move (every shape at or under target, or the paper recorded no
            # shapes): a FAIL with no item would have no ladder rung and no UNRESOLVED
            # stamp to carry it — recorded as a WARN (OD-1 / OD-9), never a dead end.
            _warn('A-SHAPEMIX', _msg_sm + ' — no movable item; recorded (a paper whose items record no shape cannot be rebalanced).')
    else:
        _ok('A-SHAPEMIX', f'{sum(counts.values())} item(s) across {len(per)} planned shape(s): floors met, caps kept'
                          + (f'; infeasible for this paper\'s subtopics (recorded): {infeasible}' if infeasible else '') + '.')


# ── v2.37 — GAP-2026-11-05-DIFFICULTY-FIDELITY Part C: WARN-ONLY level gates (guard S3) ──
# None of these is in QQ_GATE_IDS; none has an ARMED tripwire; each is DORMANT without
# measured input and never produces an item finding or a FAIL.

def _l1_scope_model(src):
    """bc.level_model_for_scope rebuilt from the SAME inputs Create used (the profile, the
    blueprint's difficulty_source measured_pct / mix_rule / tier, section_rules text) — so
    this auditor can never WARN merely because its cuts differ from Create's (DL-21)."""
    bc = _qq_bc()
    prof = src.get('profile')
    if not isinstance(prof, dict):
        return None
    bp = src.get('bp') or src.get('blueprint') or {}
    bp = bp if isinstance(bp, dict) else {}
    ds = bp.get('difficulty_source') if isinstance(bp.get('difficulty_source'), dict) else {}
    # the blueprint's level_model_inputs (Blueprint v1.64.0 §7-9 (e) / ScopedBlueprint v1.14.0
    # S8-2e (e)) are the SAME record Create S3 built from; an older blueprint falls back to its
    # difficulty_source / subtopic_list, exactly as Create does.
    lmi = bp.get('level_model_inputs') if isinstance(bp.get('level_model_inputs'), dict) else {}
    # FIRST the inputs Create recorded on THIS paper (difficulty_state.level_model.inputs, S3 /
    # S13-4) — exactly what the generator built from, whatever blueprint version it read
    _ent = _qq_entry(src) or {}
    _rec_in = (((_ent.get('difficulty_state') or {}).get('level_model') or {}).get('inputs')
               if isinstance(_ent.get('difficulty_state'), dict) else None)
    if isinstance(_rec_in, dict) and _rec_in.get('subtopic_ids'):
        lmi = _rec_in
    labels = list(lmi.get('labels') or ds.get('labels') or bp.get('difficulty_labels') or ['Easy', 'Medium', 'Hard'])
    sids = [str(x) for x in (lmi.get('subtopic_ids') or [])]
    if not sids:
        sids = [str(e.get('subtopic_id')) for e in (bp.get('subtopic_list') or []) if isinstance(e, dict) and e.get('subtopic_id')]
    if not sids:
        sids = list(ds.get('subtopic_ids') or [])
    if not sids:
        cm = _qq_cm(src)
        sids = sorted({str(e.get('subtopic_id')) for e in cm.values() if isinstance(e, dict) and e.get('subtopic_id')})
    try:
        return bc.level_model_for_scope(prof, sorted(set(sids)), labels,
                                        mix_rule=bc.mix_rule_of(lmi.get('mix_rule') if lmi else ds.get('mix_rule')),
                                        tier=(lmi.get('tier') if lmi else (ds.get('params') or {}).get('tier')),
                                        gap_days=(lmi.get('gap_days') if lmi else (ds.get('params') or {}).get('gap_days')),
                                        measured_pct=(lmi.get('measured_pct') if lmi else ds.get('measured_pct')),
                                        extra_text=src.get('section_rules_text') or src.get('rules_txt') or '')
    except Exception as _e:                                       # noqa: BLE001 — advisory only
        return {'active': False, 'reason': f'{type(_e).__name__}: {_e}'}


def _l1_items(src):
    """[(q, entry, obs, level record, level vector)] for every item that carries one."""
    out = []
    for q, e in sorted(_qq_cm(src).items(), key=lambda kv: (0, int(kv[0])) if str(kv[0]).isdecimal() else (1, 0)):
        if not isinstance(e, dict):
            continue
        obs = e.get('difficulty_obs') if isinstance(e.get('difficulty_obs'), dict) else {}
        lv = obs.get('level') if isinstance(obs.get('level'), dict) else None
        vec = obs.get('level_vector') if isinstance(obs.get('level_vector'), dict) else e.get('level_vector')
        if lv or isinstance(vec, dict):
            out.append((str(q), e, obs, lv, vec if isinstance(vec, dict) else None))
    return out


def gate_level(src):
    """A-LEVEL (WARN only) — an INDEPENDENT RE-MEASURE: the Level Model is rebuilt from the
    profile and each level item's composite / band is recomputed from its STORED vector; a
    recorded level record that does not reproduce is a WARN (A-QINDEX check 8 only re-bands
    the recorded composite — this is the check that is not circular). 'small pool' suffix
    when the model is active below QF_CCP_MIN_POOL (owner D10 B)."""
    bc = _qq_bc()
    items = _l1_items(src)
    if not items:
        _ok('A-LEVEL', 'dormant — no item carries a level record or vector (text paper, or pre-2026.11.05 run).')
        return
    m = _l1_scope_model(src)
    if not m or not m.get('active'):
        _warn('A-LEVEL', f"{len(items)} level item(s) but the model cannot be rebuilt here "
                         f"({(m or {}).get('reason') or 'no --profile'}) — recorded bands not independently re-measured (recorded).")
        return
    labels = list(m.get('labels') or [])
    sfx = f" [small pool n={m.get('n')}]" if m.get('small_pool') else ''
    bad, checked = [], 0
    for q, e, obs, lv, vec in items:
        if vec is None or not lv:
            continue
        checked += 1
        rec = bc.level_record(m, vec, obs.get('qtype') or e.get('qtype') or 'mcq', labels)
        if rec is None:
            bad.append(f'Q{q}: vector unusable against the rebuilt model')
            continue
        c_rec = lv.get('composite')
        if not isinstance(c_rec, (int, float)) or abs(float(c_rec) - float(rec['composite'])) > 1e-6:
            bad.append(f"Q{q}: recorded composite {c_rec} != re-measured {rec['composite']:.4f}")
        elif rec['band'] != lv.get('band'):
            bad.append(f"Q{q}: recorded level band {lv.get('band')!r} != re-measured {rec['band']!r}")
        elif e.get('difficulty') not in (None, rec['band']):
            bad.append(f"Q{q}: label {e.get('difficulty')!r} != re-measured level band {rec['band']!r}")
    if bad:
        _warn('A-LEVEL', f'{len(bad)}/{checked} level item(s) do not reproduce against the rebuilt model{sfx}: ' + _flist(bad))
    else:
        _ok('A-LEVEL', f"{checked} level item(s) re-measured against the rebuilt model (level {m.get('level_used')}, "
                       f"n={m.get('n')}, cuts {[round(c, 2) for c in (m.get('cuts') or {}).get('cuts_list', [])]}){sfx}.")


def gate_figcomplex(src):
    """A-FIGCOMPLEX (WARN only) — per subtopic, the paper's level-vector MEDIAN against the
    PYQ p50 recorded in the subtopic's QUALITY figure_complexity_pct (DL-28). A field whose
    paper median sits below the PYQ p10 is reported. Dormant without vectors or targets."""
    items = [(q, e, vec) for q, e, _o, _lv, vec in _l1_items(src) if vec]
    if not items:
        _ok('A-FIGCOMPLEX', 'dormant — no item carries a level vector.')
        return
    by_sid = {}
    for q, e, vec in items:
        by_sid.setdefault(str(e.get('subtopic_id') or '?'), []).append((q, vec))
    warns, measured = [], 0
    for sid, rows in by_sid.items():
        qb = _qq_quality_for(src, rows[0][0]) or {}
        tgt = qb.get('figure_complexity_pct')
        if not isinstance(tgt, dict):
            continue
        measured += 1
        for f, pct in tgt.items():
            vals = sorted(v[f] for _q, v in rows if isinstance(v.get(f), (int, float)) and not isinstance(v.get(f), bool))
            if not vals or not isinstance(pct, dict):
                continue
            med = vals[len(vals) // 2]
            p10, p50 = pct.get('p10'), pct.get('p50')
            if isinstance(p10, (int, float)) and med < p10:
                warns.append(f'{sid} {f}: paper median {med} < PYQ p10 {p10} (p50 {p50})')
    if not measured:
        _ok('A-FIGCOMPLEX', 'dormant — no figure_complexity_pct target for these subtopics (run MockTestAnalyse 2.60.0).')
    elif warns:
        _warn('A-FIGCOMPLEX', f'{len(warns)} field(s) below the PYQ p10: ' + _flist(warns))
    else:
        _ok('A-FIGCOMPLEX', f'{measured} subtopic(s): paper figure complexity within the PYQ distribution.')


def gate_closeness(src):
    """A-CLOSENESS (WARN only) — the TOP band's mean option closeness on this paper against
    the PYQ top-band median closeness of the same scope: the LEVEL-band top items of the
    rebuilt level model (the A-LEVEL model) when it is active, else the stored-band top
    items of the paper's subtopics. An unmeasured PYQ closeness is DORMANT, never 0.0 (DL-44)."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    bp = src.get('bp') or src.get('blueprint') or {}
    labels = list(((bp.get('difficulty_source') or {}).get('labels') if isinstance(bp.get('difficulty_source'), dict) else None)
                  or bp.get('difficulty_labels') or ['Easy', 'Medium', 'Hard'])
    top = labels[-1]
    paper = []
    for q, e in cm.items():
        if not isinstance(e, dict) or e.get('difficulty') != top:
            continue
        obs = e.get('difficulty_obs') if isinstance(e.get('difficulty_obs'), dict) else {}
        cl = obs.get('closeness') if isinstance(obs.get('closeness'), dict) else e.get('closeness')
        mean = (cl or {}).get('mean') if isinstance(cl, dict) else None
        if isinstance(mean, (int, float)) and not isinstance(mean, bool):
            paper.append(float(mean))
    if not paper:
        _ok('A-CLOSENESS', 'dormant — no top-band item carries an option-closeness record.')
        return
    prof = src.get('profile')
    pyq = []
    # v2.37 (DL-21 / D1): the PYQ "top band" is the band Create authored against — the LEVEL
    # band of the SAME rebuilt model A-LEVEL uses (same scope / window / mix from the
    # blueprint's level_model_inputs), so the comparison can never use a different Hard set.
    # Without an active model the stored band of the paper's own subtopics is used (legacy).
    m = _l1_scope_model(src) if isinstance(prof, dict) else None
    if m and m.get('active'):
        papers = prof.get('papers') or {}
        for key, q in (m.get('pool_keys') or []):
            rec = ((papers.get(key) or {}).get('questions') or {}).get(str(q))
            if not isinstance(rec, dict):
                continue
            cmn = (rec.get('closeness') or {}).get('mean') if isinstance(rec.get('closeness'), dict) else None
            if not isinstance(cmn, (int, float)) or isinstance(cmn, bool):
                continue
            vec = bc.level_vector(rec.get('content_vector'), rec.get('closeness'), bc._rec_reasoning_score(rec),
                                  method_tier=bc.method_tier_of(bc._qf_lines(rec.get('reagents_seen')) + bc._qf_lines(rec.get('drawn_names')),
                                                                m.get('lexicon')))
            lr = bc.level_record(m, vec, rec.get('qtype') or 'mcq', list(m.get('labels') or labels))
            if lr and lr.get('band') == top:
                pyq.append(float(cmn))
    else:
        sids = {str(e.get('subtopic_id')) for e in cm.values() if isinstance(e, dict) and e.get('subtopic_id')}
        for _k, _q, rec in (bc._l1_window_records(prof) if isinstance(prof, dict) else []):
            if str(rec.get('subtopic_id') or '') not in sids and sids:
                continue
            if bc._qf_rec_band(rec, labels) != top or str(rec.get('content_confidence', 'full')).lower() != 'full':
                continue
            cmn = (rec.get('closeness') or {}).get('mean') if isinstance(rec.get('closeness'), dict) else None
            if isinstance(cmn, (int, float)) and not isinstance(cmn, bool):
                pyq.append(float(cmn))
    if not pyq:
        _ok('A-CLOSENESS', f'DORMANT — PYQ top-band closeness unmeasured for this scope ({len(paper)} paper item(s) carry one; never read as zero).')
        return
    pyq.sort()
    med = pyq[len(pyq) // 2]
    mean = sum(paper) / len(paper)
    if mean + 1e-9 < med:
        _warn('A-CLOSENESS', f'top-band option closeness {mean:.2f} (n={len(paper)}) below the PYQ top-band median {med:.2f} (n={len(pyq)}) — wrong options sit further from the key than the real paper\'s.')
    else:
        _ok('A-CLOSENESS', f'top-band option closeness {mean:.2f} (n={len(paper)}) >= PYQ median {med:.2f} (n={len(pyq)}).')


def gate_axis2(src):
    """A-AXIS2 (WARN only; guard G4) — per-paper ASK-FORMAT floors (blueprint
    axis2_format_floor_per_paper[<mock>] = {format: floor}, written from the measured
    per-paper mean of each format >= 1, limited to the pool caps and the axis-3 lock —
    DL-34) and the s2 SHAPE targets (shape_target_per_paper entries stamped shape_rule
    's2'), counted over concept_map[q].ask_format / shape. Never written into
    shape_target_per_paper's s1 set; never an item finding; dormant without targets."""
    bp = src.get('bp') or src.get('blueprint') or {}
    mk = str(src.get('_mockN') or src.get('mock_n') or '')
    cm = _qq_cm(src)
    floors = ((bp.get('axis2_format_floor_per_paper') or {}).get(mk) or {}) if isinstance(bp.get('axis2_format_floor_per_paper'), dict) else {}
    s2 = {}
    per = ((bp.get('shape_target_per_paper') or {}).get(mk) or {}) if isinstance(bp.get('shape_target_per_paper'), dict) else {}
    for sh, t in (per.items() if isinstance(per, dict) else []):
        if isinstance(t, dict) and str(t.get('shape_rule') or '').lower() == 's2':
            s2[sh] = t
    if (not floors and not s2) or not cm or src.get('through_q'):
        _ok('A-AXIS2', 'dormant — no ask-format floors / s2 shape targets for this paper, no concept_map, or partial-paper mode.')
        return
    fmt, shapes = {}, {}
    for q, e in cm.items():
        if not isinstance(e, dict):
            continue
        f = e.get('ask_format')
        if f:
            fmt[str(f)] = fmt.get(str(f), 0) + 1
        sh = str(e.get('shape') or '').split('|')[0].strip()
        if sh:
            shapes[sh] = shapes.get(sh, 0) + 1
    warns = []
    for f, fl in floors.items():
        try:
            fl = int(fl)
        except (TypeError, ValueError):
            continue
        if fl > 0 and fmt.get(str(f), 0) < fl:
            warns.append(f'format {f}: {fmt.get(str(f), 0)} < floor {fl}')
    for sh, t in s2.items():
        fl = int(t.get('floor') or 0) if str(t.get('floor', '')).lstrip('-').isdigit() else 0
        if fl > 0 and shapes.get(sh, 0) < fl:
            warns.append(f's2 shape {sh}: {shapes.get(sh, 0)} < floor {fl}')
    if warns:
        _warn('A-AXIS2', 'ask-format / s2 shape floors not met on this paper (WARN only; the S1 repair loop reads this): ' + _flist(warns))
    else:
        _ok('A-AXIS2', f'ask-format floors met ({len(floors)} format(s), {len(s2)} s2 shape(s)).')


# ════════════════════════════════════════════════════════════════════════════════════════
# v2.41 — GAP-2026-11-11-NONORGANIC-MOCK-FIDELITY (Cluster NF gates). Every gate is DORMANT when its
# blueprint target / manifest / concept_map input is absent for this exam (D-07). A shortfall is a FAIL
# that opens the item's repair route (bc.LADDER_ENTRY_RUNG); after the bounded ladder Create records the
# gate in the sidecar / registry 'nf_disclosed' {gate: reason} and the FAIL becomes an AMBER — DISCLOSED
# WARN (D-03: never a stop). Counts used for a verdict are MEASURED here, never read from the author's
# own record (D-06).
# ════════════════════════════════════════════════════════════════════════════════════════
NF_GATE_IDS = ('A-ALLOC', 'A-OPTPART', 'A-INTRADUP', 'A-KEYLEAK', 'A-CLASSMIX', 'A-SUBJBAND', 'A-STEMFIG')


def _nf_disclosed(src):
    d = dict(src.get('nf_disclosed') or {}) if isinstance(src.get('nf_disclosed'), dict) else {}
    e = _qq_entry(src) or {}
    if isinstance(e.get('nf_disclosed'), dict):
        d.update(e['nf_disclosed'])
    return d


def _nf_verdict(code, msg, src):
    why = _nf_disclosed(src).get(code)
    if why:
        _warn(code, f'AMBER — DISCLOSED after the bounded repair ({why}) — ' + msg)
    else:
        _fail(code, msg)


def _nf_mock_entry(src):
    bp = src.get('bp') or src.get('blueprint') or {}
    mk = src.get('_mockN') or src.get('mock_n')
    for m in (bp.get('mocks') or []):
        if isinstance(m, dict) and str(m.get('mock')) == str(mk):
            return m
    return None


def _nf_part_of(src):
    """{q(str): section_name} from this mock's blueprint q_range rows, else concept_map 'part' / 'section'."""
    out = {}
    me = _nf_mock_entry(src) or {}
    for sec in (me.get('sections') or []):
        qr = sec.get('q_range') or [0, 0]
        try:
            for q in range(int(qr[0]), int(qr[1]) + 1):
                out[str(q)] = sec.get('section_name')
        except (TypeError, ValueError, IndexError):
            continue
    for q, e in _qq_cm(src).items():
        if isinstance(e, dict) and str(q) not in out and (e.get('part') or e.get('section')):
            out[str(q)] = e.get('part') or e.get('section')
    return out


def _nf_texts(src, blocks):
    """{q: {'stem_text', 'option_texts'}} measured from the delivered docx blocks (fallback: concept_map)."""
    out = {}
    for b in (blocks or []):
        try:
            q = str(b.qnum)
        except AttributeError:
            continue
        opts = []
        for p in getattr(b, 'paras', []):
            t = para_text(p)
            if OPT_LABEL_RE.match(t):
                opts.append(OPT_LABEL_RE.sub('', t, count=1).strip())
        stem = re.split(r'\bCorrect\s+Answer\b|⬛|\bExplanation\s*:', block_stem_text(b) or '', maxsplit=1, flags=re.I)[0]
        out[q] = {'stem_text': stem.strip(), 'option_texts': opts}     # never the key / explanation text
    for q, e in _qq_cm(src).items():
        if isinstance(e, dict) and str(q) not in out and (e.get('stem_text') or e.get('stem')):
            out[str(q)] = {'stem_text': e.get('stem_text') or e.get('stem'), 'option_texts': list(e.get('option_texts') or [])}
    return out


def _nf_subject(src, sid):
    """The SAME subject key the Blueprint writes targets under (bc.nf_subject_key: manifest section, else the id's
    section prefix)."""
    bc = _qq_bc()
    return bc.nf_subject_key({'subtopic_id': sid}, src.get('manifest') or {})


def _nf_grader_meta(e):
    """{'class', 'computation_generic', 'concept'} measured by the two fresh blind graders — concept_map
    [q]['grader_meta'] = {'grader_1': {...}, 'grader_2': {...}} (MockTestCreate S0-NF-8). A value counts when
    both graders agree; with one grader present, that grader's value. {} when nothing was recorded."""
    gm = e.get('grader_meta') if isinstance(e, dict) else None
    if not isinstance(gm, dict):
        return {}
    g1 = gm.get('grader_1') if isinstance(gm.get('grader_1'), dict) else {}
    g2 = gm.get('grader_2') if isinstance(gm.get('grader_2'), dict) else {}
    out = {}
    for k in ('class', 'computation_generic', 'concept'):
        a, b = g1.get(k), g2.get(k)
        if a is not None and b is not None:
            if a == b:
                out[k] = a
        elif a is not None or b is not None:
            out[k] = a if a is not None else b
    return out


def _nf_key_text(src, q, opts):
    """The key option's delivered text (1-based sidecar key via _qq_key_index), else the key / NAT value itself."""
    if opts:
        k = _qq_key_index(src, q, len(opts))
        if k is not None:
            return opts[k]
    v = (src.get('answers') or {}).get(str(q))
    return None if isinstance(v, (list, dict)) or v is None or opts else str(v)


def gate_alloc(src):
    """A-ALLOC (F-01 / F-08) — delivered subtopic ids (concept_map, validated against the manifest) rolled up to
    subject and topic per Part vs this mock's blueprint allocation. A subtopic id outside the manifest is
    itself a finding (tags are ids)."""
    bc = _qq_bc()
    me = _nf_mock_entry(src)
    cm = _qq_cm(src)
    man = src.get('manifest') or {}
    if not me or not cm or not (man.get('subtopics') if isinstance(man, dict) else None) or src.get('through_q'):
        _ok('A-ALLOC', 'dormant — no blueprint allocation, concept_map or manifest (or partial-paper mode).')
        return
    part = _nf_part_of(src)
    bad_ids = [q for q, e in cm.items() if isinstance(e, dict) and e.get('subtopic_id')
               and e['subtopic_id'] not in man['subtopics']]
    for q in bad_ids:
        _item('A-ALLOC', q, f"A-ALLOC: subtopic {cm[q]['subtopic_id']!r} is not a manifest id (F-08 tags are ids) — re-tag through the crosswalk", 'VOID_ITEM')
    msgs = []
    for sec in (me.get('sections') or []):
        name = sec.get('section_name')
        alloc = {}
        for sa in (sec.get('subtopic_allocations') or []):
            if isinstance(sa, dict) and sa.get('subtopic_id'):
                alloc[sa['subtopic_id']] = alloc.get(sa['subtopic_id'], 0) + int(sa.get('q_count') or 0)
        dl = {q: e.get('subtopic_id') for q, e in cm.items()
              if isinstance(e, dict) and part.get(str(q)) == name and e.get('subtopic_id')}
        r = bc.alloc_conformance(dl, alloc, man)
        if r.get('status') != 'FAIL':
            continue
        msgs.append(f"{name}: subject " + ', '.join(f'{s} {d} vs {a}' for s, (d, a) in sorted(r['subject'].items()))
                    + ('; topic ' + ', '.join(f'{t} {d} vs {a}' for t, (d, a) in sorted(r['topic'].items())) if r['topic'] else ''))
        for q in r.get('off_qs') or []:
            _item('A-ALLOC', q, f'A-ALLOC: Q{q} sits on an over-filled subtopic; re-author it to the allocated subtopic of this Part', 'VOID_ITEM')
    if msgs or bad_ids:
        _nf_verdict('A-ALLOC', 'delivered vs allocated (delivered vs allocated): ' + _flist(msgs or ['non-manifest subtopic ids']), src)
    else:
        _ok('A-ALLOC', 'delivered subject / topic / subtopic counts equal the blueprint allocation in every Part.')


def gate_axis2_nf(src, blocks):
    """A-AXIS2 (F-03, v2.41) — per subject x Part: each delivered item's ask format RE-MEASURED with
    figure_types.normalise_ask_format (the measure PYQExplain wrote on every PYQ record; bc.nf_measure_axis2)
    vs blueprint format_target_per_mock[mock][part][subject]. Without the new field the legacy paper-wide WARN
    gate runs instead (one release of overlap)."""
    bc = _qq_bc()
    bp = src.get('bp') or src.get('blueprint') or {}
    mk = str(src.get('_mockN') or src.get('mock_n') or '')
    ft = ((bp.get('format_target_per_mock') or {}).get(mk) or (bp.get('format_target_per_mock') or {}).get(int(mk) if mk.isdigit() else mk)) \
        if isinstance(bp.get('format_target_per_mock'), dict) else None
    if not ft:
        return gate_axis2(src)
    cm = _qq_cm(src)
    if not cm or src.get('through_q'):
        _ok('A-AXIS2', 'dormant — no concept_map or partial-paper mode.')
        return
    try:
        import figure_types as _ft41                    # the SAME measure PYQExplain wrote on every PYQ (D-06)
        _cls41 = _ft41.normalise_ask_format
    except Exception:                                   # noqa: BLE001 — engine absent: the legacy WARN gate
        return gate_axis2(src)
    part, tx = _nf_part_of(src), _nf_texts(src, blocks)
    meas = {}
    for q, e in cm.items():
        if not isinstance(e, dict):
            continue
        f = bc.nf_measure_axis2(tx.get(str(q)) or e, _cls41)
        if f is None:
            continue
        s = _nf_subject(src, e.get('subtopic_id'))
        c = meas.setdefault(part.get(str(q)), {}).setdefault(s, {})
        c[f] = c.get(f, 0) + 1
    short = []
    for p, subs in ft.items():
        for s, tg in (subs or {}).items():
            # release 2026.11.29 (G4): one format vocabulary for every recognised non-chemistry subject
            # (chemistry and an unrecognised subject name keep today's comparison)
            # R1.2 OD-10 (owner opt-in): chemistry compares in the one vocabulary too, on the formats the text
            # measure can detect (bc.nf_axis2_measurable) — the rest is the shape plan's (A-SHAPEMIX)
            # (also a subject of any name whose targets name an ask format the text measure can never see — an organic
            # format such as forward_product: those targets could only ever read 'short'; a subject whose targets are
            # all measurable keeps today's comparison byte for byte)
            _unm41 = set(getattr(bc, 'ASK_FORMATS', ())) - set(bc.nf_axis2_measurable()) \
                if getattr(bc, 'C_CHEM_AXIS2_NORMALIZED', False) else set()
            _chem41 = getattr(bc, 'C_CHEM_AXIS2_NORMALIZED', False) and (
                bc.subject_family(s) == 'chemistry' or any(bc.normalize_ask_format(_k) in _unm41 for _k in (tg or {})))
            r = bc.nf_parity((meas.get(p) or {}).get(s) or {}, tg,
                             normalize=_chem41 or bc.subject_family(s) not in ('chemistry', 'general'),
                             only=bc.nf_axis2_measurable() if _chem41 else None)
            if r['status'] == 'FAIL':
                short.append(f"{p}/{s}: " + ', '.join(f'{k} short {n}' for k, n in sorted(r['short'].items())))
    if short:
        _nf_verdict('A-AXIS2', 'Format parity: short (measured, per subject x Part): ' + _flist(short), src)
    else:
        _ok('A-AXIS2', 'measured formats meet every subject x Part target.')


def _ft_af(stem, opts):
    try:
        import figure_types as _ft41
        return _ft41.normalise_ask_format(stem, opts)
    except Exception:                                   # noqa: BLE001
        return 'direct'


def gate_optpart(src, blocks):
    """A-OPTPART (F-05) — per subject x Part, the share of multi-part items whose MIP = 1 must not exceed the
    exam's PYQ share (blueprint mip1_share[part][subject]). MIP is recomputed here from the delivered stem,
    options and key (bc.nf_item_mip — multi-part items only); unparseable options are exempt and counted."""
    bc = _qq_bc()
    bp = src.get('bp') or src.get('blueprint') or {}
    shares = bp.get('mip1_share') if isinstance(bp.get('mip1_share'), dict) else None
    cm = _qq_cm(src)
    if not shares or not cm:
        _ok('A-OPTPART', 'dormant — no PYQ MIP share in the blueprint or no concept_map.')
        return
    part, tx = _nf_part_of(src), _nf_texts(src, blocks)
    cells = {}
    for q, e in cm.items():
        if not isinstance(e, dict) or str(e.get('qtype') or 'mcq').lower() != 'mcq':
            continue
        t = tx.get(str(q)) or {}
        stem, opts = str(t.get('stem_text') or ''), list(t.get('option_texts') or [])
        af = _ft_af(stem, opts)
        if 'respectively' not in stem.lower() and af not in ('statement', 'combination', 'match', 'sequence'):
            continue                                    # not a multi-part item (F-05)
        ki = _qq_key_index(src, q, len(opts)) if opts else None
        mip = bc.nf_item_mip(stem, opts, ki + 1, af) if ki is not None else None
        cells.setdefault((part.get(str(q)), _nf_subject(src, e.get('subtopic_id'))), []).append({'q': q, 'mip': mip})
    bad, exempt = [], 0
    for (p, s), its in sorted(cells.items(), key=lambda kv: str(kv[0])):
        r = bc.mip_share_check(its, ((shares.get(p) or {}).get(s)))
        exempt += r.get('exempt', 0)
        if r['status'] == 'FAIL':
            bad.append(f"{p}/{s}: MIP=1 {r['mip1']} of {r['n']} > allowed {r['allowed']}")
            for q in r['qs']:
                _item('A-OPTPART', q, f'A-OPTPART: one part of Q{q} identifies the key — regenerate distractors so the key needs more parts (band and stem kept)', 'VOID_ITEM')
    if bad:
        _nf_verdict('A-OPTPART', 'one-part-decidable items above the exam\'s PYQ share: ' + _flist(bad)
                    + (f' ({exempt} unparseable item(s) exempt)' if exempt else ''), src)
    else:
        _ok('A-OPTPART', f'MIP = 1 share within the PYQ share in every subject x Part ({exempt} unparseable exempt).')


def gate_intradup(src, blocks):
    """A-INTRADUP (F-07) — no two items of one paper share a text fingerprint (same template + asked quantity)
    or an organic key structure. The LATER item is re-authored (same subtopic, same band)."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    tx = _nf_texts(src, blocks)
    if not tx or not cm:
        _ok('A-INTRADUP', 'dormant — no item text or concept_map.')
        return
    items = []
    for q in sorted(tx, key=lambda x: int(x) if str(x).isdigit() else 0):
        e = cm.get(q) or {}
        items.append(dict(q=q, stem_text=tx[q].get('stem_text'), subtopic_id=e.get('subtopic_id'),
                          organic=e.get('organic'), key_smiles=e.get('key_smiles'),
                          concept=_nf_grader_meta(e).get('concept'), named_concepts=e.get('named_entities') or [],
                          stimulus_group_id=e.get('stimulus_group_id')))   # one linked set is never a repeat
    pairs = bc.intra_paper_duplicates(items)
    for a, b, why in pairs:
        _item('A-INTRADUP', b, f'A-INTRADUP: Q{b} repeats Q{a} ({why}) — re-author Q{b} in the same slot', 'VOID_ITEM')
    if pairs:
        _nf_verdict('A-INTRADUP', 'within-paper repeats: ' + _flist([f'Q{a}/Q{b}' for a, b, _w in pairs]), src)
    else:
        _ok('A-INTRADUP', 'no two items share a template or a key structure.')


def gate_keyleak(src, blocks):
    """A-KEYLEAK (F-07) — an item's key value printed as given data in another item's stem or options. The
    later item's dataset is changed. Trivial values and the exam's common PYQ constants are exempt."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    tx = _nf_texts(src, blocks)
    if not tx or not cm:
        _ok('A-KEYLEAK', 'dormant — no item text or concept_map.')
        return
    items = []
    for q, t in tx.items():
        opts = list(t.get('option_texts') or [])
        items.append(dict(q=q, stem_text=t.get('stem_text'), option_texts=opts, key_text=_nf_key_text(src, q, opts)))
    stems = [str(x) for x in (src.get('pyq_stems') or [])]
    if not stems:                                       # EC-27 — the exam's own PYQ stems (difficulty profile snippets)
        for _p in ((src.get('profile') or {}).get('papers') or {}).values():
            for _r in ((_p or {}).get('questions') or {}).values():
                if isinstance(_r, dict) and _r.get('stem_snippet'):
                    stems.append(str(_r['stem_snippet']))
    leaks = bc.key_leak_check(items, stems)
    for a, b, v in leaks:
        _item('A-KEYLEAK', b, f'A-KEYLEAK: Q{b} prints {v}, the key of Q{a} — change Q{b}\'s dataset', 'VOID_ITEM')
    if leaks:
        _nf_verdict('A-KEYLEAK', 'answer leaks across items: ' + _flist([f'Q{a} key in Q{b}' for a, b, _v in leaks]), src)
    else:
        _ok('A-KEYLEAK', 'no key value is printed in another item.')


def gate_classmix(src):
    """A-CLASSMIX (F-10) — per subject x Part, the class (C-FACTUAL / C-COMPUTATIONAL / ...) and the
    computation_generic flag measured by the two fresh blind graders (concept_map[q].grader_meta, agreement
    counted) vs blueprint class_target_per_mock. The author's own class is never counted."""
    bc = _qq_bc()
    bp = src.get('bp') or src.get('blueprint') or {}
    mk = str(src.get('_mockN') or src.get('mock_n') or '')
    ct = ((bp.get('class_target_per_mock') or {}).get(mk) or {}) if isinstance(bp.get('class_target_per_mock'), dict) else {}
    cm = _qq_cm(src)
    if not ct or not cm:
        _ok('A-CLASSMIX', 'dormant — no class targets in the blueprint (run the PYQ back-fill) or no concept_map.')
        return
    if src.get('through_q'):
        # v2.45 (GAP-2026-11-19-S13-2F-LOOP P8 / G14): the class mix is a WHOLE-PAPER target, exactly like the shape mix
        # — an intermediate batch can never meet it, so it FAILed on every batch and every batch was delivered against
        # Create S4-7 STEP E ('not delivered until the auditor is clean')
        _ok('A-CLASSMIX', 'dormant — partial-paper mode; the class mix is a whole-paper target.')
        return
    part = _nf_part_of(src)
    if not any(_nf_grader_meta(e) for e in cm.values() if isinstance(e, dict)):
        _ok('A-CLASSMIX', 'dormant — no blind-grader class record (grader_meta) on this paper.')
        return
    meas = {}
    for q, e in cm.items():
        if not isinstance(e, dict):
            continue
        g = _nf_grader_meta(e)
        c, cg = g.get('class'), g.get('computation_generic')
        cell = meas.setdefault(part.get(str(q)), {}).setdefault(_nf_subject(src, e.get('subtopic_id')), {})
        if c:
            cell[c] = cell.get(c, 0) + 1
        if cg is True:
            cell['computation_generic'] = cell.get('computation_generic', 0) + 1
    over = []
    for p, subs in ct.items():
        for s, tg in (subs or {}).items():
            m = (meas.get(p) or {}).get(s) or {}
            r = bc.nf_parity(m, {k: v for k, v in tg.items() if k != 'computation_generic'})
            gen_t = tg.get('computation_generic')
            if r['status'] == 'FAIL':
                over.append(f"{p}/{s}: short " + ', '.join(f'{k} {n}' for k, n in sorted(r['short'].items())))
            if isinstance(gen_t, int) and m.get('computation_generic', 0) > gen_t:
                over.append(f"{p}/{s}: generic computation {m['computation_generic']} > {gen_t}")
    if over:
        _nf_verdict('A-CLASSMIX', 'question-class mix off target (measured by the blind graders): ' + _flist(over), src)
    else:
        _ok('A-CLASSMIX', 'question-class mix meets every subject x Part target.')


def gate_subjband(src):
    """A-SUBJBAND (F-11, amendment A) — per subject x Part, the bands measured by the two fresh blind graders
    vs blueprint subject_band_target_per_mock (the Part's band counts split by each subject's PYQ mix)."""
    bc = _qq_bc()
    bp = src.get('bp') or src.get('blueprint') or {}
    mk = str(src.get('_mockN') or src.get('mock_n') or '')
    tg = ((bp.get('subject_band_target_per_mock') or {}).get(mk) or {}) if isinstance(bp.get('subject_band_target_per_mock'), dict) else {}
    cm = _qq_cm(src)
    if not tg or not cm:
        _ok('A-SUBJBAND', 'dormant — no per-subject band targets in the blueprint or no concept_map.')
        return
    part = _nf_part_of(src)
    if not any(isinstance(e, dict) and isinstance(e.get('grades'), dict) and e['grades'].get('grader_1')
               for e in cm.values()):
        _ok('A-SUBJBAND', 'dormant — no blind grades recorded on this paper.')
        return
    meas = {}
    for q, e in cm.items():
        if not isinstance(e, dict):
            continue
        g = e.get('grades') if isinstance(e.get('grades'), dict) else {}
        b1, b2 = g.get('grader_1'), g.get('grader_2')
        b1 = b1.get('band') if isinstance(b1, dict) else b1
        b2 = b2.get('band') if isinstance(b2, dict) else b2
        if not b1 or b1 != b2:
            continue
        cell = meas.setdefault(part.get(str(q)), {}).setdefault(_nf_subject(src, e.get('subtopic_id')), {})
        cell[b1] = cell.get(b1, 0) + 1
    diffs = []
    for p, subs in tg.items():
        r = bc.band_mix_check(meas.get(p) or {}, subs)
        if r['status'] == 'FAIL':
            diffs.append(f"{p}: " + '; '.join(f"{s} " + ', '.join(f'{b} {m}/{t}' for b, (m, t) in sorted(d.items()))
                                             for s, d in sorted(r['diff'].items())))
    if diffs:
        _nf_verdict('A-SUBJBAND', 'band mix per subject off target (measured/target): ' + _flist(diffs), src)
    else:
        _ok('A-SUBJBAND', 'every subject carries its own PYQ band mix in every Part.')


def gate_stemfig(src):
    """A-STEMFIG (F-09) — every structure figure: stem-figure claims (linear / bent, cis / trans, oxidation state)
    against the figure spec, and the drawing convention for metals / charged species (no metal formal charge,
    no ligand charges, dative arrows only when the exam's PYQ figures use them). concept_map[q].figures[i]
    must carry 'spec' (atoms with 2-D coordinates)."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    sp = ((src.get('style_profile') or {}).get('FIGURE_STYLE_PROFILE') or {}) if isinstance(src.get('style_profile'), dict) else {}
    n, bad = 0, []
    for q, e in cm.items():
        if not isinstance(e, dict):
            continue
        for f in (e.get('figures') or []):
            spec = f.get('spec') if isinstance(f, dict) else None
            if not isinstance(spec, dict):
                continue
            n += 1
            sc = bc.stem_figure_consistency(e.get('stem_text') or '', spec)
            conv = bc.metal_figure_convention(spec, sp)
            why = list(sc.get('contradictions') or []) + conv
            if why:
                bad.append(f'Q{q}')
                _item('A-STEMFIG', q, 'A-STEMFIG: ' + '; '.join(why) + ' — re-render, then replace', 'VOID_ITEM')
    if not n:
        _ok('A-STEMFIG', 'dormant — no figure spec recorded on this paper.')
    elif bad:
        _nf_verdict('A-STEMFIG', 'figure contradicts its stem or breaks the drawing convention: ' + _flist(bad), src)
    else:
        _ok('A-STEMFIG', f'{n} figure spec(s) agree with their stems and the drawing convention.')


def _qq_concept_caps(src, n_items):
    """{concept_id: cap} measured from the difficulty profile's per-item `concept` tags:
    per paper, count each concept; cap = bc.template_cap(max count, n_items, mean items
    per profile paper). {} when the profile carries no concept tags."""
    bc = _qq_bc()
    prof = src.get('profile') or {}
    papers = prof.get('papers') if isinstance(prof, dict) else None
    if not isinstance(papers, dict):
        return {}
    per_paper, sizes = {}, []
    for pk, paper in papers.items():
        qs = (paper or {}).get('questions') if isinstance(paper, dict) else None
        if not isinstance(qs, dict):
            continue
        sizes.append(len(qs))
        cnt = {}
        for rec in qs.values():
            c = rec.get('concept') if isinstance(rec, dict) else None
            if c:
                cnt[str(c)] = cnt.get(str(c), 0) + 1
        for c, k in cnt.items():
            per_paper[c] = max(per_paper.get(c, 0), k)
    if not per_paper:
        return {}
    mean_sz = (sum(sizes) / len(sizes)) if sizes else None
    return {c: bc.template_cap(k, int(n_items or 0), mean_sz, rounding='round') for c, k in per_paper.items()}


def gate_template(src):
    """A-TEMPLATE [D] (G08 R8.3; GAP-2026-11-04 B1-B8). Repeats of concept_map[q].fingerprint
    are counted PER (subtopic_id, fingerprint) — the unit Step 5 measures
    (analyse_engine.measure_quality_fields, one QUALITY block per subtopic) — and each
    count is compared with THAT subtopic's measured cap (fingerprint_max_per_paper scaled
    by bc.template_cap to this paper's item count for the subtopic). A fingerprint with no
    measured cap is NEVER checked (no default — B1); no measured cap anywhere -> DORMANT
    (OD-1: printed, never a finding, never a stop); a subtopic whose measured caps cannot
    hold its items is INFEASIBLE after the bc.template_feasible_caps guard -> reported OK,
    never FAIL (B4). Concept caps stay as before (measured from the difficulty profile or
    dormant). The result is independent of question order (U3)."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    N = int(src.get('total_questions') or len(cm) or 0)
    # B5: a readiness record showing G-TEMPLATE MISSING / STALE / N/A makes the FINGERPRINT
    # caps dormant; the concept caps (measured from the difficulty profile, not from
    # section_rules) still run (release review).
    _fp_why = bc.readiness_dormant(_qq_readiness(src), 'A-TEMPLATE')
    # per-subtopic units: {sid: {'items': [q], 'fp': {fp: [q]}}}
    units, nfp, ccounts, ibc = {}, 0, {}, {}
    for q in sorted(cm, key=lambda x: int(x) if str(x).isdigit() else 0):
        e = cm[q]
        if not isinstance(e, dict):
            continue
        fp = e.get('fingerprint')
        if fp:
            nfp += 1
            u = units.setdefault(str(e.get('subtopic_id') or ''), {'items': [], 'fp': {}})
            u['items'].append(str(q))
            u['fp'].setdefault(fp, []).append(str(q))
        if e.get('concept'):
            ccounts[e['concept']] = ccounts.get(e['concept'], 0) + 1
            ibc.setdefault(e['concept'], []).append(str(q))
    if not nfp and not ccounts:
        _ok('A-TEMPLATE', 'DORMANT — no fingerprint recorded on this paper\'s items (OD-1: recorded).')
        return
    # B8: an item is exempt only on an ENGINE-written terminal record (S13-2F stamps
    # ladder.terminal_sweep when it routes the item to its terminal rung) — never on a rung
    # the author recorded alone.
    exempt = {q for q, e in cm.items() if isinstance(e, dict) and isinstance(e.get('ladder'), dict)
              and str(e['ladder'].get('rung', '')) in ('R4', "R4'") and e['ladder'].get('terminal_sweep')}
    findings, checked, skipped, infeasible = [], 0, 0, []
    for sid in sorted(units):
        u = units[sid]
        if _fp_why:
            skipped += len(u['fp'])
            continue
        qb = (_qq_quality_for(src, u['items'][0]) or {}) if sid else {}
        fmax = qb.get('fingerprint_max_per_paper') or {}
        if not fmax:
            skipped += len(u['fp'])
            continue
        n_sub = len(u['items'])
        n_per = (float(qb.get('n') or 0) / float(qb.get('papers_measured'))) if qb.get('papers_measured') else None
        shares = qb.get('shape_shares') or {}
        caps = {}
        for fp in sorted(set(fmax) | set(u['fp'])):
            share = shares.get('|'.join(fp.split('|')[0:1] + fp.split('|')[2:3]))
            caps[fp] = bc.template_cap(fmax.get(fp), n_sub, n_per or None, share)
        # feasibility is judged on the items whose fingerprint HAS a measured cap — an item on
        # an unmeasured fingerprint is never capped, so it never needs room (release review)
        n_meas = sum(len(qs) for fp, qs in u['fp'].items() if caps.get(fp) is not None)
        caps, infeas = bc.template_feasible_caps(caps, n_meas, shares)
        if infeas:
            infeasible.append(f'{sid} ({n_meas} capped item(s))')
            continue
        counts = {fp: len(qs) for fp, qs in u['fp'].items()}
        skipped += sum(1 for fp in counts if caps.get(fp) is None)
        checked += sum(1 for fp in counts if caps.get(fp) is not None)
        r = bc.template_check(counts, caps, exempt_qs=exempt, items_by_fingerprint=u['fp'])
        for f in r.get('findings') or []:
            f['id'] = f"{f['id']} in {sid}"
            findings.append(f)
    concept_caps = _qq_concept_caps(src, N)
    rc = bc.template_check({}, {}, concept_counts=ccounts, concept_caps=concept_caps, exempt_qs=exempt,
                           items_by_concept=ibc)
    findings += list(rc.get('findings') or [])
    _why_txt = (f'readiness {_fp_why}' if _fp_why else
                'section_rules.md lacks fingerprint_max_per_paper for these subtopics')
    if not checked and not concept_caps and not findings and infeasible and not _fp_why:
        _ok('A-TEMPLATE', 'INFEASIBLE (reported, never a defect) — the measured caps cannot hold this paper\'s '
                          f'allocation in: {_flist(infeasible)}' + (f'; {skipped} unmeasured fingerprint(s) not checked' if skipped else '') + '.')
        return
    if not checked and not concept_caps and not findings:
        _ok('A-TEMPLATE', f'DORMANT — no measured template caps ({_why_txt}; re-run Step 5 under >= 2026.11.04 '
                          'to activate)'
                          + (f'; INFEASIBLE (reported, never a defect): {_flist(infeasible)}' if infeasible else '')
                          + ' — OD-1: recorded, never a stop.')
        return
    if findings:
        for f in findings:
            for q in f.get('items') or []:
                _item('A-TEMPLATE', q, f"A-TEMPLATE: {f['kind']} {f['id']} repeats beyond its measured cap {f['cap']} — rebuild on another template", 'VOID_ITEM')
        _qq_fail_or_amber('A-TEMPLATE', 'the same template repeats inside one subtopic beyond the exam\'s measured maximum: '
                                        + _flist([f"{f['kind']} {f['id']} x{f['count']} > cap {f['cap']}" for f in findings]) + ' — ladder R3.', src)
    elif not checked:
        _ok('A-TEMPLATE', f'DORMANT for template fingerprints — no measured template caps ({_why_txt}; '
                          'OD-1: recorded, never a stop)'
                          + (f'; {skipped} unmeasured fingerprint(s) not checked' if skipped else '')
                          + (f'; INFEASIBLE (reported, never a defect): {_flist(infeasible)}' if infeasible else '')
                          + (f'; {len(concept_caps)} measured concept cap(s), every count within its cap' if concept_caps else '') + '.')
    else:
        _ok('A-TEMPLATE', f'{checked} measured template fingerprint(s), every count within its per-subtopic cap'
                          + (f'; {skipped} unmeasured fingerprint(s) not checked' if skipped else '')
                          + (f'; INFEASIBLE (reported, never a defect): {_flist(infeasible)}' if infeasible else '') + '.')


def gate_pyqbench(src):
    """A-PYQBENCH (G12 R12.2) — INFO. One-page bench card comparing the paper with the
    scope's PYQs on the rows the other gates already computed; printed, never a verdict."""
    bc = _qq_bc()
    cm = _qq_cm(src)
    e = _qq_entry(src) or {}
    rows = []
    sched = {}
    for d in ((src.get('blueprint') or {}).get('difficulty_schedule') or []):
        if isinstance(d, dict) and str(d.get('mock')) == str(src.get('_mockN') or src.get('mock_n')):
            for lab in ('simple', 'medium', 'hard'):
                if lab in d:
                    sched[{'simple': 'Easy', 'medium': 'Medium', 'hard': 'Hard'}[lab]] = int(d[lab] or 0)
    final = {}
    for q in (e.get('questions') or []):
        b = ((q.get('difficulty_check') or {}).get('final_band')) or q.get('difficulty')
        if b:
            final[b] = final.get(b, 0) + 1
    for row in bc.diffdist_info(sched, final):
        rows.append({'row': f"difficulty {row['band']}", 'paper': row['final'], 'pyq': row['scheduled'],
                     'fail_constant': None, 'state': 'INFO' + ('' if row['within'] else ' (outside ±%d)' % row['tolerance'])})
    # v2.37 (GAP-2026-11-05 DL-51/52): the plan as the blueprint wrote it (before in-run R5
    # amendments) and the items whose judges disagreed — INFO rows, never a verdict
    _dst = e.get('difficulty_state') if isinstance(e.get('difficulty_state'), dict) else {}
    _so = _dst.get('schedule_original') if isinstance(_dst.get('schedule_original'), dict) else {}
    for _b, _n in _so.items():
        rows.append({'row': f'difficulty {_b} (original plan)', 'paper': final.get(_b, 0), 'pyq': _n,
                     'fail_constant': None, 'state': 'INFO' + ('' if final.get(_b, 0) == _n else ' (amended in run)')})
    _notes, _rev = {}, 0
    for q in (e.get('questions') or []):
        _dc = q.get('difficulty_check') if isinstance(q, dict) and isinstance(q.get('difficulty_check'), dict) else {}
        if _dc.get('level_note') and _dc.get('level_note') != 'advisory':
            _notes[str(_dc['level_note'])] = _notes.get(str(_dc['level_note']), 0) + 1
        if _dc.get('reviewer_band'):
            _rev += 1
    for _ln, _n in sorted(_notes.items()):
        rows.append({'row': f'difficulty note: {_ln}', 'paper': _n, 'pyq': '', 'fail_constant': None, 'state': 'INFO'})
    if _rev:
        rows.append({'row': 'reviewer placed below slot band', 'paper': _rev, 'pyq': '', 'fail_constant': None, 'state': 'INFO'})
    if _dst.get('hard_missed'):
        rows.append({'row': 'Hard target missed (R5)', 'paper': _dst.get('hard_missed'), 'pyq': 0, 'fail_constant': None, 'state': 'INFO'})
    shapes = {}
    for x in cm.values():
        if isinstance(x, dict) and x.get('shape'):
            shapes[x['shape']] = shapes.get(x['shape'], 0) + 1
    for sh, n in sorted(shapes.items()):
        rows.append({'row': f'shape {sh}', 'paper': n, 'pyq': '', 'fail_constant': 'A-SHAPEMIX', 'state': 'see A-SHAPEMIX'})
    deg = (e.get('quality_readiness') or {}).get('degraded') or []
    rows.append({'row': 'dormant controls', 'paper': len(deg), 'pyq': 0, 'fail_constant': None, 'state': 'INFO' if not deg else 'DEGRADED'})
    _cal = _qq_gate_calibration(src)
    if _cal or _qq_pyq_mode(src):
        rows.append({'row': 'PYQ mode / calibrated gates', 'paper': _qq_pyq_mode(src) or '?', 'pyq': ','.join(g for g, m in _cal.items() if m == 'WARN') or 'none',
                     'fail_constant': None, 'state': 'INFO'})
    if not rows:
        _ok('A-PYQBENCH', 'dormant — nothing to tabulate.')
        return
    _ok('A-PYQBENCH', 'INFO — bench card:\n' + bc.pyq_bench_card(rows))


def run_audit(args):
    _reset()
    src = load_sources(args)
    src['_mockN'] = args.mockN
    src['_difficulty_mode'] = getattr(args, 'difficulty_mode', None)   # v2.45 (P1)
    media_map = _safe_gate('gate_zip', gate_zip, args.docx) or {}
    # The docx itself is the audit SURFACE, not a gate: if it cannot be opened
    # there is genuinely nothing to audit. Still report it as a gate line and a
    # complete roster rather than a raw traceback (v2.12).
    try:
        doc = Document(args.docx)
        _title, blocks = parse_blocks(doc)
    except Exception as _e:
        _fail('A-DOCXOPEN',
              f'cannot open/parse the paper ({type(_e).__name__}: {_e}) — the audit '
              f'surface is unreadable. Re-upload an intact docx (P0.5).')
        _rc0 = print_results()
        write_item_outputs(args)        # v2.34: the S13-2F worklist exists on EVERY path
        return _rc0
    # v2.13 (D1) — bind every inline drawing to its extracted PNG BEFORE the
    # gates run. Guarded and non-fatal by construction: extract_media() never
    # raises, and a resolution shortfall becomes a coverage WARN inside
    # _fig_verdict rather than a missing gate line or a silent pass.
    _safe_gate('A-MEDIA', attach_block_images, blocks, media_map,
               extract_media(args.docx, media_map))
    # v2.39 (REVIEW-COVERAGE-LAW): the hash of every delivered block, for A-REVIEW and for the producer
    try:
        src['_item_hashes'] = {str(b.qnum): _block_item_hash(b) for b in blocks if b.qnum is not None}
    except Exception:
        src['_item_hashes'] = {}
    if getattr(args, 'item_hashes', None):
        with open(args.item_hashes, 'w', encoding='utf-8') as fh:
            json.dump(src['_item_hashes'], fh, indent=1, sort_keys=True)
    # v2.42 (GAP-2026-11-14-BATCH-COMPLETE STEP A3): the whitespace-normalised text of every block, so the binder can
    # prove the docx and the sidecar describe the same question (stem and options in order)
    if getattr(args, 'item_texts', None):
        try:
            _itx = {str(b.qnum): {'text': ' '.join(' '.join([para_text(p) for p in b.paras] + [c.text for t in b.tables
                                                            for row in t.rows for c in row.cells]).split()),
                                  'paras': _block_struct_paras(b), **_block_struct_detail(b)}
                    for b in blocks if b.qnum is not None}
        except Exception:                               # noqa: BLE001
            _itx = {}
        try:                                            # v2.48: the docx these readings came from (STEP A3's repair)
            _itx['__docx__'] = os.path.abspath(args.docx)
        except Exception:                               # noqa: BLE001
            pass
        with open(args.item_texts, 'w', encoding='utf-8') as fh:
            json.dump(_itx, fh, indent=1, sort_keys=True, ensure_ascii=False)
    _safe_gate('A-DOSSIER', gate_dossier, blocks, src, src.get('dossier'),
               src.get('dossier_why'))
    _safe_gate('A-STRUCTURE', gate_structure, blocks, src)
    _safe_gate('A-SECCOUNT', gate_seccount, blocks, src)
    _safe_gate('A-OPTIONS', gate_options, blocks, src)
    _safe_gate('A-QNFIRST', gate_qnfirst, blocks)
    _safe_gate('A-MSQ-INSTR', gate_msq_instr, blocks, src)   # v1.2 — MULTI only; dormant otherwise
    _safe_gate('A-NAT', gate_nat, blocks, src)               # v1.4 — NUMERICAL only; dormant otherwise
    _safe_gate('A-AXIS1', gate_axis1, blocks, src)           # v2.24 — stimulus budget; dormant pre-v1.23
    _safe_gate('A-AXIS3', gate_axis3, blocks, src)           # v2.24 — mechanism budget; dormant pre-v1.23
    _safe_gate('A-AXIS-UNGATED', gate_axis_ungated, blocks, src)  # v2.24 — meta: engine-free by design
    _safe_gate('A-AXIS1-OVERLAP', gate_axis1_overlap, blocks, src)  # v2.26 — partition integrity
    _safe_gate('A-BLANKSEP', gate_blanksep, doc, blocks)
    _safe_gate('A-FONT', gate_font, doc, src)
    _safe_gate('A-SECHDR', gate_sechdr, blocks, doc, src)
    _safe_gate('A-ANSKEY', gate_anskey, doc)
    _safe_gate('A-STIMORPHAN', gate_stimorphan, blocks, src)
    _safe_gate('A-MATCHTABLE', gate_match_table, blocks, src)  # v2.7.1 — MATCH must render a real table
    _safe_gate('A-UNDERLINE', gate_underline, blocks)
    _safe_gate('A-OMML', gate_omml, doc, src, args.final)
    _safe_gate('A-TYPESET', gate_typeset, blocks, src, args.final)   # v2.46 (GAP-2026-11-21) — WARN only
    _safe_gate('A-RENDER-PARITY', gate_render_parity, blocks, src, args.final)   # v2.48 (GAP-2026-11-26) — WARN only
    _safe_gate('A-FRACASCII', gate_frac_ascii, blocks, src)
    _safe_gate('A-IMAGES', gate_images, blocks, src, media_map)
    _safe_gate('A-OPTREF', gate_optref, blocks, src)
    _safe_gate('A-ENCODING', gate_encoding_script, doc, src)
    _safe_gate('A-DUP', gate_dup, blocks, src)
    _safe_gate('A-FIGSPECLABEL', gate_specfaith, blocks, src)
    _safe_gate('A-OPTDOMAIN', gate_optdomain, blocks, src)
    _safe_gate('A-HEADER', gate_header, doc, blocks, src)
    _safe_gate('A-QINDEX', gate_qindex, src)   # v2026.08.10 — engine FK gate; dormant unless --registry+--blueprint+--mockN
    _safe_gate('A-DGATE', gate_dgate, src)     # v2.19 — difficulty_gate record legality; dormant unless --registry
    _safe_gate('A-CLUSTER', gate_cluster, src, blocks)  # v2.23 — R19 adjacency; dormant without a q->subtopic source
    _safe_gate('A-BLOCK', gate_stimulus_blocks, src, blocks)  # v2.30 — question sets; dormant on a legacy paper
    _safe_gate('A-DPROFILE', gate_dprofile, src)  # v2.21 — difficulty profile + blueprint difficulty_source
    _safe_gate('A-STYLE', gate_style, src)        # v2.26 — G-STYLE twin; dormant without --style-profile/--dossier
    _safe_gate('A-PYQDIST', gate_pyqdist, src)    # v2.26 — G-PYQ-DIST twin; dormant without --pyq-index/--dossier
    _safe_gate('A-ITEM', gate_item, blocks, src)  # v2.26 — I-2/I-3/I-4/I-6 recompute; advisory
    # v2.34 — GAP-2026-11-02-QUESTION-AND-FIGURE-FIDELITY
    _safe_gate('A-OPTKEEP', gate_optkeep, blocks, src)       # item gate — label bound to picture
    _safe_gate('A-CONTENTLEVEL', gate_contentlevel, src)     # item gate — level decision resolved
    _safe_gate('A-FIGFORMAT', gate_figformat, src)           # advisory — ask-type mix
    _safe_gate('A-DIFFSRC', gate_diffsrc, src)               # advisory — schedule provenance
    _safe_gate('A-LEVEL', gate_level, src)                   # v2.37 WARN-only — independent level re-measure (S3)
    _safe_gate('A-FIGCOMPLEX', gate_figcomplex, src)         # v2.37 WARN-only — figure complexity vs PYQ p50
    _safe_gate('A-CLOSENESS', gate_closeness, src)           # v2.37 WARN-only — top-band option closeness
    _safe_gate('A-AXIS2', gate_axis2_nf, src, blocks)        # v2.41 per subject x Part, MEASURED (legacy WARN gate without targets)
    # ── v2.41 — GAP-2026-11-11-NONORGANIC-MOCK-FIDELITY (Cluster NF; repair -> AMBER, never a stop) ──
    _safe_gate('A-ALLOC', gate_alloc, src)                    # F-01 / F-08 delivered vs allocated
    _safe_gate('A-OPTPART', gate_optpart, src, blocks)        # F-05 MIP = 1 share
    _safe_gate('A-INTRADUP', gate_intradup, src, blocks)      # F-07 within-paper template repeats
    _safe_gate('A-KEYLEAK', gate_keyleak, src, blocks)        # F-07 cross-item answer leak
    _safe_gate('A-CLASSMIX', gate_classmix, src)              # F-10 question-class mix
    _safe_gate('A-SUBJBAND', gate_subjband, src)              # F-11 band mix per subject
    _safe_gate('A-STEMFIG', gate_stemfig, src)                # F-09 stem-figure + drawing convention
    _safe_gate('A-FIGRECORD', gate_figrecord, src)            # v2.41 BATCH-COMPLETE B-05 (G-FIGRECORD twin)
    _safe_gate('A-CERT', gate_cert, src, args)               # S13-4c — certified docx unchanged
    # ── v2.35 — GAP-2026-11-03-QUESTION-AND-OPTION-QUALITY (owner decisions OD-1..OD-14) ──
    _safe_gate('A-READINESS', gate_readiness, src)            # advisory (OD-1) — DEGRADED list
    _safe_gate('A-OPTDISTINCT', gate_optdistinct, blocks, src) # item gate — G01 identity
    _safe_gate('A-MEDIAREUSE', gate_mediareuse, blocks, src)   # item gate — G03 (c) / OD-13
    _safe_gate('A-ENTITYLEAK', gate_entityleak, blocks, src)   # item gate — G03 (a)(b)(d)
    _safe_gate('A-STEMLEAK', gate_stemleak, blocks, src)       # item gate — G04 (a)-(d)
    _safe_gate('A-STEMFORM', gate_stemform, blocks, src)       # item gate — G04 R4.4
    _safe_gate('A-DISTRACTOR', gate_distractor, blocks, src)   # item gate — G06
    _safe_gate('A-CONSIST', gate_consist, blocks, src)         # item gate — G09
    _safe_gate('A-STEREODECL', gate_stereodecl, src)           # item gate — owner Q-A
    _safe_gate('A-ITEMRULE', gate_itemrule, blocks, src)       # item gate — G07 hard rules
    _safe_gate('A-SHAPEMIX', gate_shapemix, src)               # paper gate — G05 (OD-6 c)
    _safe_gate('A-TEMPLATE', gate_template, src)               # paper gate — G08
    _safe_gate('A-REVIEW', gate_review, src, args)             # G12 — OD-5 (final phase)
    _safe_gate('A-QUALITYSTATUS', gate_qualitystatus, src, args)  # OD-9 — NOT CERTIFIED list
    _safe_gate('A-PYQBENCH', gate_pyqbench, src)               # INFO — bench card
    _safe_gate('A-DIFFGATE', gate_diffgate, src)               # v2.38 WARN-only — paper vs target plan
    _safe_gate('A-PAPER-CLEAN', gate_paper_clean, doc, src)    # v2.49 WARN-only — LAW-PRINT-2 (never an item finding)
    _qq_reconcile_unresolved(getattr(args, 'phase', 'final'))  # OD-9: UNRESOLVED-only FAILs -> WARN
    _lb_reconcile_disclosed(src)                               # v2.39: exhausted-chain items -> AMBER WARN
    _nf_reconcile_items(src)                                   # v2.45: disclosed composition gates' items accepted
    _lb_escalate_paper(getattr(args, 'escalate_paper', None), getattr(args, 'sweep', None),
                       early=bool(getattr(args, 'escalate_early', False)))
    _safe_gate('A-CERT', gate_cert_late, src, args)            # v2.44: determinism half, AFTER every item gate
    rc = print_results()
    if C_LAYER1_ENGINE and getattr(args, 'layer1_report', None):   # v2.53 T-6: the S4-11 checklist, from this run
        try:
            _bs_l1 = str(getattr(args, 'key', '') or '').replace('_answer_key.json', '_batch_state.json')
            if _bs_l1.endswith('_batch_state.json') and os.path.exists(_bs_l1):
                _bsd = json.load(open(_bs_l1, encoding='utf-8')) or {}
                src['_bs_difficulty_mode'] = _bsd.get('difficulty_mode')
                src['_bs_difficulty_labels'] = _bsd.get('difficulty_labels')
                src['_bs_plan_target'] = _bsd.get('difficulty_plan_target')
                _bpe = next((x for x in (_bsd.get('batch_plan') or []) if isinstance(x, dict)
                             and str(x.get('batch_id')) == str(getattr(args, 'batch', None))), None)
                if _bpe:
                    src['_bs_batch_range'] = (_bpe.get('q_start'), _bpe.get('q_end'))
        except Exception:                               # noqa: BLE001
            pass
        write_layer1_report(args.layer1_report, blocks, src, doc=doc,
                            title=(f"Batch {args.batch}" if getattr(args, 'batch', None) else '')
                            + (f" (Q1–Q{args.through_q})" if getattr(args, 'through_q', None) else ''))
    _okw = write_item_outputs(args)
    if getattr(args, 'write_certificate', None) and not _okw:
        rc = 1
    # v2.6 — S5-1A COMPLETION GATE: Phase-3 mechanical Part-B/§7 enforcement.
    if getattr(args, 'audit_state', None):
        cg = completion_gate(args.audit_state, src.get('total_questions'), blocks, doc)
        return 0 if (rc == 0 and cg == 0) else 1
    return rc


# ============================================================================
# v2.34 — GAP-2026-11-02-QUESTION-AND-FIGURE-FIDELITY: new gates
# ============================================================================
def _paper_is_v589(src):
    """A paper rendered under figural_core v5.89+ (its FigureSpecs carry
    render_mode). Older papers are audited leniently (EC-V18)."""
    return any(isinstance(v, dict) and 'render_mode' in v
               for v in (src.get('figure_specs') or {}).values())


_OPT_KEEP_LABEL_RE = re.compile(r'^\s*\(?\s*([0-9]+|[A-Za-z]|[ivxIVX]+)\s*\)?\s*[.):]?\s*$')


def gate_optkeep(blocks, src):
    """A-OPTKEEP (item gate). Every BARE option-label paragraph ('1.' alone) that is
    followed by a picture paragraph must carry w:keepNext, so a page break can never
    separate an option number from its picture (measured: 25 of 27 structure-option
    questions stranded). v5.89+ papers: a missing keepNext is an ITEM DEFECT (repair
    R1: re-place the question with S10-8). Older papers: one advisory WARN."""
    missing, checked = [], 0
    for b in blocks:
        ps = list(b.paras)
        for i, p in enumerate(ps[:-1]):
            t = para_text(p).strip()
            if QNUM_RE.match(t) or para_images(p):
                continue
            # a BARE label paragraph in ANY configured format: "1.", "(A)", "a)", "iv."
            # and a punctuation-less "A" / "3" (OPTION_LABEL_FMT '{alpha_upper} {text}')
            m = _OPT_KEEP_LABEL_RE.match(t)
            if not m:
                continue
            if not para_images(ps[i + 1]):
                continue
            checked += 1
            ppr = p._element.pPr
            _kn = ppr.find(qn('w:keepNext')) if ppr is not None else None
            # <w:keepNext w:val="0|false|off"/> switches it OFF (OOXML on/off type)
            if _kn is None or str(_kn.get(qn('w:val'), 'true')).lower() in ('0', 'false', 'off'):
                missing.append(f'Q{b.qnum}:{m.group(1)}')
    if not checked:
        _ok('A-OPTKEEP', 'no bare option label followed by a picture — dormant.')
        return
    if not missing:
        _ok('A-OPTKEEP', f'{checked} option label(s) bound to their pictures (w:keepNext).')
        return
    if _paper_is_v589(src):
        for _m in missing:
            _item('A-OPTKEEP', _m.split(':')[0][1:], f'A-OPTKEEP: {_m} label not kept with '
                                                    f'its picture', 'VOID_ITEM')
        _fail('A-OPTKEEP', f'ITEM DEFECT — {len(missing)} option label(s) can be stranded '
                           f'from their picture by a page break (no w:keepNext): '
                           + _flist(missing) + ' — re-place via S10-8 (ladder R1).')
    else:
        _warn('A-OPTKEEP', f'legacy layout (pre-v5.89): {len(missing)} option label(s) '
                           f'carry no w:keepNext and may be stranded at a page foot: '
                           + _flist(missing))


def gate_contentlevel(src):
    """A-CONTENTLEVEL (item gate). The difficulty decision S7 recorded per item
    (concept_map[q]['difficulty_check'] = {scheduled, rated, ccp_status, decision,
    final_band}) must be RESOLVED: decision 'agree' or 'accept_measured' (R5, with
    the in-run schedule amended), final_band equal to the item's difficulty label,
    and never ccp_status 'below' left unrepaired. Dormant on papers without the
    record (pre-v5.89).
    Question keys are compared as TEXT: a concept_map keyed by int (a JSON round trip
    through a dict built with int keys) must not skip the label check, and a key such
    as '²' (isdigit() True, int() raises) must not crash the sort."""
    cm = _qq_cm(src)
    if not isinstance(cm, dict):
        cm = {}
    # one row PER ENTRY, label read from that same entry (never cm.get(str(q)), which
    # missed every int key and silently skipped the label check)
    recs = [(str(q), e, e.get('difficulty_check')) for q, e in cm.items()
            if isinstance(e, dict) and isinstance(e.get('difficulty_check'), dict)]
    if not recs:
        _ok('A-CONTENTLEVEL', 'dormant — no difficulty_check record (pre-v5.89 paper or '
                              'no concept_map supplied).')
        return
    bad = []
    for q, e, r in sorted(recs, key=lambda t: (0, int(t[0]), t[0]) if t[0].isdecimal() else (1, 0, t[0])):
        lab = e.get('difficulty')
        dec = r.get('decision')
        why = None
        if dec not in ('agree', 'accept_measured', 'carried_below', 'dl_agree', 'dl_dr3', 'dl_swap', 'dl_forced', 'dl_held',
                       'dl_measured_exact', 'dl_last_resort', 'dl_measured_majority'):   # v2.40 / v2.41 BV1: the LB2 decisions
            why = f'decision {dec!r} unresolved'
        elif r.get('ccp_status') == 'below' and dec not in ('accept_measured', 'carried_below', 'dl_agree', 'dl_dr3',
                                                            'dl_swap', 'dl_forced', 'dl_held',
                                                            'dl_measured_exact', 'dl_last_resort', 'dl_measured_majority'):
            why = 'content measured below its band and not repaired'
        elif lab is not None and r.get('final_band') not in (None, lab):
            why = f"label {lab!r} != final band {r.get('final_band')!r}"
        if why:
            bad.append(f'Q{q}: {why}')
            _item('A-CONTENTLEVEL', q, f'A-CONTENTLEVEL: Q{q} {why}', 'VOID_ITEM')
    if bad:
        _fail('A-CONTENTLEVEL', f'ITEM DEFECT — {len(bad)} item(s) whose level is not '
                                f'resolved (ladder R2; a harder slot is HELD at R5 — owner 2026-11-10): ' + _flist(bad))
    else:
        _ok('A-CONTENTLEVEL', f'{len(recs)} item(s) carry a resolved, evidence-anchored '
                              f'difficulty decision.')


def gate_diffgate(src):
    """A-DIFFGATE (v2.38, WARN-only; GAP-2026-11-07, owner D1 (b)). Re-counts the delivered
    paper against the TARGET plan Create recorded (difficulty_state.paper_gate.target_plan,
    S13-2L): every committed item's label — lowered to its latest independent measurement
    (bc.dl_gate_items, the builder Create used) — against its slot's target band, DR3 items (the
    disclosed relabel, difficulty_check.dl_rung == 'DR3') excepted — bc.difficulty_paper_gate,
    the SAME function Create ran. WARN on: a slot below its target band without DR3; a recorded
    gate status that disagrees with the re-count; target-plan band counts that differ from
    schedule_original (only count-neutral swaps may change the target). Dormant (OK) when the
    paper carries no record (a pre-v5.94 paper or a dormant difficulty plan). Never FAIL."""
    bc = _qq_bc()
    e = _qq_entry(src) or {}
    ds = e.get('difficulty_state') if isinstance(e.get('difficulty_state'), dict) else {}
    pg = ds.get('paper_gate') if isinstance(ds.get('paper_gate'), dict) else {}
    tgt = pg.get('target_plan') if isinstance(pg.get('target_plan'), dict) else {}
    if not tgt:
        _ok('A-DIFFGATE', 'dormant — no paper difficulty gate record (pre-v5.94 paper or no difficulty plan).')
        return
    try:
        cm = _qq_cm(src)
    except (AttributeError, TypeError, ValueError):       # a malformed concept_map / entry -> labels unread
        cm = {}
    if not isinstance(cm, dict):
        cm = {}
    _bpl = (src.get('blueprint') or {}) if isinstance(src.get('blueprint'), dict) else {}
    labs = [str(x) for x in (pg.get('labels') if isinstance(pg.get('labels'), list) and pg.get('labels')
                             else _bpl.get('difficulty_labels') or ['Easy', 'Medium', 'Hard'])]
    # the SAME item builder Create S13-2L used: label lowered to the latest independent measurement
    g = bc.difficulty_paper_gate(bc.dl_gate_items(tgt, {str(k): v for k, v in cm.items()}, labs), labs)
    probs = []
    if g['rework_qs']:
        probs.append(f"{len(g['rework_qs'])} slot(s) below their target band without DR3: "
                     f"Q{', Q'.join(str(q) for q in g['rework_qs'][:12])}")
    if pg.get('status') and pg.get('status') != g['status']:
        probs.append(f"recorded gate {pg.get('status')!r} != re-count {g['status']!r}")
    so = ds.get('schedule_original') if isinstance(ds.get('schedule_original'), dict) else {}
    tc = bc.dl_band_counts(tgt, labs)
    if so and any(int(so.get(l) or 0) != tc.get(l, 0) for l in labs):
        probs.append(f'target plan counts {tc} != schedule_original {so}')
    line = (f"delivered {g['counts_final']} vs target {g['counts_original']}"
            + (f"; DR3 (disclosed) Q{', Q'.join(str(q) for q in g['accepted_dr3'][:12])}" if g['accepted_dr3'] else '')
            + (f"; unmeasured Q{', Q'.join(str(q) for q in g['unmeasured'][:12])}" if g['unmeasured'] else ''))
    if probs:
        _warn('A-DIFFGATE', 'ADVISORY — ' + '; '.join(probs) + ' — ' + line)
    else:
        _ok('A-DIFFGATE', f'paper difficulty gate PASS — {line}.')


def gate_figformat(src):
    """A-FIGFORMAT (advisory). Ask-type counts of this paper's figural items
    (concept_map[q]['figural_ask_type']) against the blueprint's
    fig_ask_target_per_mock[mock][section] (bc.fig_format_check: +/- max(1, 15%)).
    A deviation the ladder could not remove is a TARGET INFEASIBILITY, recorded,
    never a defect — so this gate WARNs and never FAILs: a malformed target or
    concept_map is WARN 'NOT CHECKED', never an exception (which _safe_gate would turn
    into a FAIL)."""
    bp = src.get('bp') or src.get('blueprint') or {}
    if not isinstance(bp, dict):
        bp = {}
    tgt = (bp.get('fig_ask_target_per_mock') or {})
    mk = str(src.get('_mockN') or '')
    cm = _qq_cm(src)
    if tgt and not isinstance(tgt, dict):
        _warn('A-FIGFORMAT', f'NOT CHECKED — fig_ask_target_per_mock is not a dict '
                             f'({type(tgt).__name__}).')
        return
    if cm and not isinstance(cm, dict):
        cm = {}
    if not tgt or not mk or not cm:
        _ok('A-FIGFORMAT', 'dormant — no fig_ask_target_per_mock / mock / concept_map.')
        return
    if src.get('through_q'):
        _ok('A-FIGFORMAT', 'dormant — partial-paper mode (--through-q): the ask-type mix is '
                           'a whole-paper target, checked at Final Assembly.')
        return
    try:
        import blueprint_core as _bcx
        _chk = getattr(_bcx, 'fig_format_check', None)
    except Exception:
        _chk = None
    if not callable(_chk):
        _warn('A-FIGFORMAT', 'blueprint_core.fig_format_check unavailable — NOT CHECKED.')
        return
    per_sec = tgt.get(mk) or tgt.get(int(mk)) if mk.isdecimal() else tgt.get(mk)
    if not isinstance(per_sec, dict):
        _ok('A-FIGFORMAT', f'dormant — no ask-type target for mock {mk}.')
        return
    counts = {}
    for e in cm.values():
        if isinstance(e, dict) and e.get('figural_ask_type'):
            _t = e['figural_ask_type']
            if not isinstance(_t, str):          # an unhashable / non-text tag is not an ask type
                _t = repr(_t)
            counts[_t] = counts.get(_t, 0) + 1
    target = {}
    try:
        for v in per_sec.values():
            if isinstance(v, dict):
                for k, n in v.items():
                    _n = int(n or 0)
                    target[k] = target.get(k, 0) + _n
    except (TypeError, ValueError, OverflowError) as _e:
        _warn('A-FIGFORMAT', f'NOT CHECKED — malformed ask-type target for mock {mk} '
                             f'({type(_e).__name__}: {_e}).')
        return
    try:
        f = list(_chk(counts, target) or [])
    except Exception as _e:
        _warn('A-FIGFORMAT', f'NOT CHECKED ({type(_e).__name__}: {_e}).')
        return
    if f:
        _warn('A-FIGFORMAT', 'ask-type mix outside +/-max(1,15%) — recorded as target '
                             'infeasibility where the ladder could not switch: ' + _flist(f))
    else:
        _ok('A-FIGFORMAT', f'ask-type mix within band ({sum(counts.values())} figural item(s)).')


def gate_diffsrc(src):
    """A-DIFFSRC (advisory). A blueprint whose difficulty_source names its builder
    (bc.scoped_difficulty_schedule) is RECOMPUTED from that provenance and the
    exam's difficulty profile. Create S3 amends the in-run blueprint on mismatch,
    so a mismatch here means the run used an un-recomputed schedule. Legacy
    blueprints (no provenance) -> WARN 'difficulty schedule unverified'."""
    bp = src.get('bp') or src.get('blueprint') or {}
    prof = src.get('profile') or None
    ds = bp.get('difficulty_source')
    if not bp.get('difficulty_schedule'):
        _ok('A-DIFFSRC', 'dormant — blueprint carries no difficulty_schedule.')
        return
    if not isinstance(ds, dict):
        _labs = bp.get('difficulty_labels')
        if (isinstance(_labs, list) and len(_labs) != 3) or not isinstance(prof, dict):
            # a blueprint built WITHOUT a profile (or for a 2-/4-band vocabulary) records no
            # provenance by design — regenerating would produce the same file
            _ok('A-DIFFSRC', 'dormant — no difficulty profile / non-3-band vocabulary: the '
                             'schedule carries no provenance by design.')
            return
        _warn('A-DIFFSRC', 'difficulty schedule unverified — the blueprint carries no '
                           'difficulty_source (built before it was recorded) although a '
                           'difficulty profile exists; regenerate the blueprint.')
        return
    if ds.get('builder') == 'Framework_Blueprint.S7-0' or (
            not ds.get('builder') and not ds.get('subtopic_ids')):
        # full-paper Blueprint S7-0 (v1.57-v1.61 wrote no builder; ScopedBlueprint wrote
        # no difficulty_source at all before v1.12.0)
        _ok('A-DIFFSRC', 'full-paper Blueprint S7-0 schedule — operator-chosen per section, '
                         'validated against the profile by A-DPROFILE (not recomputed).')
        return
    if not isinstance(prof, dict):
        _ok('A-DIFFSRC', 'dormant — no --profile supplied to recompute against.')
        return
    try:
        import blueprint_core as _bcx
        r = _bcx.recompute_difficulty_schedule(bp, prof)
    except Exception as _e:
        _warn('A-DIFFSRC', f'NOT CHECKED ({type(_e).__name__}: {_e}).')
        return
    if r.get('ok'):
        # v2.37 (DL-35): a replayed RATIO reproduces by construction; say so when it sits
        # outside the measured guardrail (advisory — the mode was an operator choice).
        _gr = ''
        try:
            _pr = (ds.get('params') or {}).get('ratio')
            _mp = ds.get('measured_pct')
            _labs = list(ds.get('labels') or [])
            if _pr and isinstance(_mp, dict) and len(_labs) == 3 and hasattr(_bcx, 'dp_guardrail_bounds'):
                _chosen = dict(zip(_labs, [int(x) for x in _pr]))
                _b = _bcx.dp_guardrail_bounds(_mp, _labs)
                _out = [l for l in _labs if isinstance(_b.get(l), (list, tuple))
                        and not (_b[l][0] <= _chosen[l] <= _b[l][1])]
                if _out:
                    _gr = f" ratio outside measured guardrail on {', '.join(_out)} (measured {_mp}, chosen {_chosen})"
        except Exception:                                       # noqa: BLE001 — advisory only
            _gr = ''
        if _gr:
            _warn('A-DIFFSRC', f"difficulty schedule reproduces from its provenance "
                               f"({ds.get('mode')}, {ds.get('level_used')});" + _gr)
        else:
            _ok('A-DIFFSRC', f"difficulty schedule reproduces from its provenance "
                             f"({ds.get('mode')}, {ds.get('level_used')}).")
    elif r.get('ok') is None:
        _warn('A-DIFFSRC', f"difficulty schedule unverified: {r.get('reason')}")
    else:
        _warn('A-DIFFSRC', f"difficulty schedule differs from its provenance on "
                           f"{len(r.get('mismatches') or [])} paper(s) — Create S3 must "
                           f"amend the in-run blueprint: {r.get('reason')}")


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def gate_cert(src, args):
    """A-CERT. S13-4c passes --certificate (written by the S13-2F sweep). The docx
    audited now must be byte-identical to the one certified; anything else means
    the paper changed after its item sweep — an INFRASTRUCTURE fault, never an item
    to repair at this point (the commit has happened)."""
    cp = getattr(args, 'certificate', None)
    if not cp:
        _ok('A-CERT', 'dormant — no --certificate (batch / pre-commit run).')
        return
    try:
        cert = json.load(open(cp, encoding='utf-8'))
    except Exception as _e:
        _fail('A-CERT', f'certificate unreadable ({type(_e).__name__}: {_e}) — INFRA.')
        return
    now = _sha256_file(args.docx)
    if cert.get('docx_sha256') != now:
        _fail('A-CERT', 'the paper changed after its S13-2F item-sweep certificate '
                        f"({str(cert.get('docx_sha256'))[:12]} != {now[:12]}) — INFRA: "
                        'never repair after commit; re-run from S13-2F.')
        return
    # v2.44 (GAP-2026-11-17-CERT-DISCLOSED-CONTRACT, LAW-CERT-1): the certificate is read ONLY through
    # cert_contract — the same function the writer validated it with. The determinism half (item findings on
    # items the certificate did not accept) runs in gate_cert_late, AFTER every item gate.
    v = cert_contract(cert)
    if v['state'] == 'INVALID':
        _fail('A-CERT', f"certificate contract violated — {v['why']} — CERT-CONTRACT (LAW-CERT-1): a writer/reader "
                        f"defect, never a question to repair; INFRA.")
        return
    src['_cert_accepted'] = set(v['accepted'])
    if v['state'] == 'NOT_CERTIFIED':
        _warn('A-CERT', f"paper is the one swept at S13-2F ({now[:12]}) but NOT CERTIFIED — "
                        f"uncertified_items {_cert_sorted(v['uncertified'])} (OD-9: Deliver refuses without --accept-uncertified).")
        return
    if v['state'] == 'CERTIFIED_WITH_DISCLOSURES':
        _esc = _cert_sorted(v['escalated'])
        _dis = _cert_sorted(v['disclosed'] - v['escalated'])
        _ok('A-CERT', f"paper is the one certified at S13-2F ({now[:12]}); certified WITH DISCLOSURES — "
                      + (f"ESCALATED items {_esc} (LAW-BC-8)" if _esc else '')
                      + ('; ' if _esc and _dis else '')
                      + (f"DISCLOSED items {_dis} (OD-2026-11-09)" if _dis else '')
                      + f" carried as AMBER; {len(cert.get('amber_notes') or [])} amber note(s) to the footer.")
        return
    _ok('A-CERT', f"paper is the one certified at S13-2F ({now[:12]}); "
                  f"{len(cert.get('amber_notes') or [])} amber note(s) carried to the footer.")


# ── v2.44 — GAP-2026-11-17-CERT-DISCLOSED-CONTRACT (LAW-CERT-1 ONE-CERTIFICATE-CONTRACT) ─────────────────────────
# The S13-2F certificate has ONE definition. Writer: write_item_outputs (validates its own certificate with
# cert_contract before writing). Readers: gate_cert / gate_cert_late (S13-4c). A new quality_status prefix MUST be
# added to QUALITY_STATUS_PREFIXES and CERT_OUTCOME in the same release, with a writer->reader round-trip self-test
# naming it (CI gate CERT-CONTRACT, mock_sync_audit MS-CERT).
AUDITOR_ID = 'audit_canonical v2.53'               # == the newest '# vX.YY' header line (self-test CERTGAP-25)
CERT_SCHEMAS = (2, 3)                              # 2: v2.35-v2.43 writers (still read); 3: v2.44+
QUALITY_STATUS_PREFIXES = ('CERTIFIED', 'UNRESOLVED', 'DISCLOSED', 'ESCALATED')
# The certificate outcome of each stamp prefix: 'none' (no accepted finding), 'uncertified' (uncertified_items ->
# NOT CERTIFIED), 'disclosed' (disclosed_items -> CERTIFIED WITH DISCLOSURES; ESCALATED is a disclosed sub-kind).
CERT_OUTCOME = {'CERTIFIED': 'none', 'UNRESOLVED': 'uncertified', 'DISCLOSED': 'disclosed', 'ESCALATED': 'disclosed'}
# Every key the writer puts in the certificate is either READ by cert_contract / gate_cert or listed here as
# information only (CI gate CERT-CONTRACT rule 3).
CERT_READ_FIELDS = ('schema', 'docx_sha256', 'findings', 'uncertified_items', 'disclosed_items', 'escalated_items',
                    'certified', 'accepted_findings', 'amber_notes')
CERT_INFO_ONLY = ('phase', 'gate_ids', 'auditor')
CERT_DISPOSITIONS = ('uncertified', 'disclosed', 'escalated')
# The writer->reader round-trip self-test that proves each prefix's outcome (CI gate CERT-CONTRACT rule 4).
CERT_ROUNDTRIP_TESTS = {'CERTIFIED': 'CERTGAP-7', 'UNRESOLVED': 'CERTGAP-14', 'DISCLOSED': 'CERTGAP-1',
                        'ESCALATED': 'CERTGAP-15'}


def _cert_sorted(qs):
    """Question ids in paper order; a non-numeric id ('12a') sorts after the numeric ones by text. Never raises."""
    return sorted((str(x) for x in (qs or [])), key=lambda x: (0, int(x), '') if x.isdigit() else (1, 0, x))


def _cert_ids(v):
    """A certificate id list -> set of str. A non-list (a string, a number, a dict) is not a list of ids: None."""
    if v is None:
        return set()
    if not isinstance(v, (list, tuple)):
        return None
    return {str(x) for x in v}


def cert_contract(cert):
    """LAW-CERT-1 — the ONE reading of the S13-2F certificate. Pure; never raises.
    Returns {'state', 'why', 'accepted', 'uncertified', 'disclosed', 'escalated'} with state
      CERTIFIED                   no accepted finding (findings 0, both lists empty);
      CERTIFIED_WITH_DISCLOSURES  accepted findings sit only on disclosed_items (DISCLOSED / ESCALATED stamps);
      NOT_CERTIFIED               uncertified_items is non-empty (UNRESOLVED stamps, OD-9) — Deliver refuses;
      INVALID                     the certificate contradicts itself (A-CERT FAIL, CERT-CONTRACT).
    Rules: schema in CERT_SCHEMAS; findings an int >= 0; U = uncertified_items, D = disclosed_items - U (an item on
    both lists is uncertified), A = U | D; findings > 0 needs A non-empty; every DISCLOSED item carries >= 1 accepted
    finding (findings >= |D|) — an UNCERTIFIED item may carry none this sweep (its UNRESOLVED stamp is the verdict);
    certified, when present, equals (U is empty); escalated_items, when present, is a subset of D; schema 3:
    accepted_findings is a list of len == findings, every row's q in A, its disposition in CERT_DISPOSITIONS and
    consistent with the lists, and every D item has a row."""
    def _bad(why, acc=frozenset()):
        return {'state': 'INVALID', 'why': why, 'accepted': set(acc), 'uncertified': set(), 'disclosed': set(),
                'escalated': set()}
    if not isinstance(cert, dict):
        return _bad('the certificate is not a JSON object')
    if cert.get('schema') not in CERT_SCHEMAS:
        return _bad(f"schema {cert.get('schema')!r} is not one of {CERT_SCHEMAS}")
    _n = cert.get('findings')
    if isinstance(_n, bool) or not isinstance(_n, int):
        return _bad(f'findings {_n!r} is not an integer')
    if _n < 0:
        return _bad(f'findings {_n} < 0')
    unc = _cert_ids(cert.get('uncertified_items'))
    dis0 = _cert_ids(cert.get('disclosed_items'))
    esc0 = _cert_ids(cert.get('escalated_items'))
    if unc is None or dis0 is None or esc0 is None:
        return _bad('uncertified_items / disclosed_items / escalated_items must be lists of question ids')
    if 'None' in unc or 'None' in dis0:
        return _bad('an item list names question None (a paper-level finding recorded as an item)')
    dis = dis0 - unc
    acc = unc | dis
    if _n > 0 and not acc:
        return _bad(f'{_n} accepted finding(s) but no item is listed in uncertified_items or disclosed_items', acc)
    if _n < len(dis):
        return _bad(f'{len(dis)} disclosed item(s) but only {_n} accepted finding(s) — every disclosed item carries '
                    f'at least one', acc)
    if 'certified' in cert and cert.get('certified') is not (not unc):
        return _bad(f"certified={cert.get('certified')!r} contradicts uncertified_items {_cert_sorted(unc)}", acc)
    esc = esc0 & dis
    if esc0 - dis0:
        return _bad(f'escalated_items {_cert_sorted(esc0 - dis0)} are not in disclosed_items', acc)
    rows = cert.get('accepted_findings')
    if rows is not None:
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            return _bad('accepted_findings is not a list of objects', acc)
        if len(rows) != _n:
            return _bad(f'accepted_findings has {len(rows)} row(s) but findings is {_n}', acc)
        for r in rows:
            q, d = str(r.get('q')), r.get('disposition')
            if q not in acc:
                return _bad(f'accepted_findings row Q{q} ({r.get("gate")}) is on an item no list accepts', acc)
            if d not in CERT_DISPOSITIONS:
                return _bad(f'accepted_findings row Q{q} has disposition {d!r} (not one of {CERT_DISPOSITIONS})', acc)
            if (d == 'uncertified') != (q in unc):
                return _bad(f'accepted_findings row Q{q} disposition {d!r} disagrees with uncertified_items', acc)
            if 'escalated_items' in cert and q in dis and (d == 'escalated') != (q in esc):
                return _bad(f'accepted_findings row Q{q} disposition {d!r} disagrees with escalated_items', acc)
        _rowq = {str(r.get('q')) for r in rows}
        if dis - _rowq:
            return _bad(f'disclosed item(s) {_cert_sorted(dis - _rowq)} have no accepted_findings row', acc)
        if 'escalated_items' not in cert:
            esc = {str(r.get('q')) for r in rows if r.get('disposition') == 'escalated'} & dis
    state = 'NOT_CERTIFIED' if unc else ('CERTIFIED_WITH_DISCLOSURES' if dis else 'CERTIFIED')
    return {'state': state, 'why': '', 'accepted': acc, 'uncertified': unc, 'disclosed': dis, 'escalated': esc}


def gate_cert_late(src, args):
    """A-CERT, determinism half (v2.44). Runs AFTER every item gate and both reconciles (main), only when gate_cert
    accepted the certificate. On the certified docx (sha equal — checked by gate_cert) every item finding of this
    run must sit on an item the certificate ACCEPTED (uncertified or disclosed); anything else means the item gates
    gave a different answer on identical inputs — INFRA. Item-level, not gate-level: a phase-dependent gate (A-REVIEW
    is final-phase only) may add a finding to an already-accepted item without that being non-determinism. The FAIL
    REPLACES gate_cert's A-CERT line, so the report keeps ONE A-CERT verdict."""
    if not getattr(args, 'certificate', None) or '_cert_accepted' not in src:
        return
    acc = src['_cert_accepted']
    late = [r for r in ITEM_FINDINGS if str(r.get('q')) not in acc]
    if not late:
        return
    msg = (f'{len(late)} item finding(s) now on items the S13-2F certificate did not accept — the item gates are '
           f'not deterministic on identical inputs (INFRA): '
           + _flist([f"Q{r.get('q')}:{r.get('gate')}" for r in late]))
    idx = [i for i, (l, c, m) in enumerate(RESULTS) if c == 'A-CERT']
    if idx:
        RESULTS[idx[-1]] = ('FAIL', 'A-CERT', msg)
    else:
        _fail('A-CERT', msg)


def write_item_outputs(args):
    """--item-findings PATH: the S13-2F ladder worklist. --write-certificate PATH:
    written ONLY when no item finding remains and no FAIL line exists."""
    # v2.45 (GAP-2026-11-19-S13-2F-LOOP P5): every item finding states its DISPOSITION ('escalated' / 'disclosed'
    # = accepted, never routed again; 'open'), and every FAIL line names its questions in a structured 'qs' list
    # (the gate's own item findings) — the consumer never parses free text for question numbers again
    _esc_d = {str(x) for x in ESCALATED_ITEMS}
    _dis_d = {str(x) for x in DISCLOSED_ITEMS}

    def _disp(f):
        q = str(f.get('q'))
        return 'escalated' if q in _esc_d else 'disclosed' if q in _dis_d else 'open'

    def _fl_qs(code):
        return sorted({str(f.get('q')) for f in ITEM_FINDINGS if f.get('q') is not None
                       and (f.get('gate') == code or str(f.get('gate')).startswith(str(code) + '-'))},
                      key=lambda x: int(x) if x.isdigit() else 0)
    out = {'phase': getattr(args, 'phase', 'final'), 'docx': args.docx,
           'worklist_schema': 2,
           'item_findings': [dict(f, disposition=_disp(f)) for f in ITEM_FINDINGS],
           'amber_findings': list(AMBER_ITEM_FINDINGS),       # v2.43 (D3): read by Create S4-7 STEP A2 (pre-review)
           # every FAIL line, so the S13-2F worklist also names non-item defects
           # (A-ANSKEY, A-SECHDR, A-QNFIRST, A-OPTREF, ...) for their ladder rule
           'fail_lines': [{'check': c, 'message': str(m), 'qs': _fl_qs(c)} for lvl, c, m in RESULTS
                          if lvl == 'FAIL']}
    ip = getattr(args, 'item_findings', None)
    if ip:
        with open(ip, 'w', encoding='utf-8') as fh:
            json.dump(out, fh, indent=1, sort_keys=True)
    wc = getattr(args, 'write_certificate', None)
    if wc:
        # The pre-commit certificate is written only by a CLEAN sweep: no item finding and
        # no FAIL line of ANY gate. S13-2F runs the auditor against the S13-4 PREVIEW
        # registry (--registry), so registry-reading gates (A-OPTN, A-QINDEX, ...) are
        # assessable before the commit and nothing is deferred past it (pass-1 review A1).
        # v2.35 (OD-9 a): a finding that survived ladder R5 sits on an item stamped
        # UNRESOLVED (A-QUALITYSTATUS -> UNCERTIFIED_ITEMS). Those findings do not block the
        # certificate; they are LISTED in it (uncertified_items) and the paper is NOT
        # CERTIFIED — Deliver refuses it without --accept-uncertified. Never a stop.
        _unres = set(UNCERTIFIED_ITEMS)
        _open_items = [f for f in ITEM_FINDINGS if str(f.get('q')) not in _unres
                       and str(f.get('q')) not in DISCLOSED_ITEMS]
        _unres_gates = {f['gate'] for f in ITEM_FINDINGS if str(f.get('q')) in _unres}
        blocking = [f'{c}: {m}' for lvl, c, m in RESULTS
                    if lvl == 'FAIL' and not (c in _unres_gates and _unres)]
        if _open_items or blocking:
            print(f'CERTIFICATE: NOT WRITTEN — {len(_open_items)} item finding(s), '
                  f'{len(blocking)} blocking FAIL line(s) remain.')
            return False
        amber = [f'{c}: {m}' for lvl, c, m in RESULTS
                 if lvl == 'WARN' and str(m).startswith('AMBER')]
        # v2.44 (LAW-CERT-1): schema 3 — every accepted finding is named with its disposition, so `findings` is
        # checkable; the certificate is validated with cert_contract (the reader's own function) BEFORE it is
        # written: a writer/reader disagreement surfaces here, at S13-2F, before the commit — never at S13-4c.
        _disc_only = {str(x) for x in DISCLOSED_ITEMS} - {str(x) for x in _unres}
        _esc_only = {str(x) for x in ESCALATED_ITEMS} & _disc_only
        _acc_rows = [{'q': str(f.get('q')), 'gate': f.get('gate'),
                      'disposition': ('uncertified' if str(f.get('q')) in _unres
                                      else 'escalated' if str(f.get('q')) in _esc_only else 'disclosed')}
                     for f in ITEM_FINDINGS if f not in _open_items]
        cert = {'schema': 3, 'docx_sha256': _sha256_file(args.docx),
                'phase': 'precommit', 'gate_ids': list(ITEM_GATE_IDS),
                'findings': len(_acc_rows), 'amber_notes': amber,
                'accepted_findings': _acc_rows,
                'uncertified_items': _cert_sorted(_unres),
                'disclosed_items': _cert_sorted(DISCLOSED_ITEMS),
                'escalated_items': _cert_sorted(_esc_only),
                'certified': not _unres,
                'auditor': AUDITOR_ID}
        _vw = cert_contract(cert)
        if _vw['state'] == 'INVALID':
            print(f"CERTIFICATE: NOT WRITTEN — WRITER CONTRACT VIOLATED (LAW-CERT-1): {_vw['why']} — an engine "
                  f"defect (CERT-CONTRACT), never a question to repair.")
            if ip:
                out['certificate_error'] = 'CERT-CONTRACT: ' + _vw['why']
                with open(ip, 'w', encoding='utf-8') as fh:
                    json.dump(out, fh, indent=1, sort_keys=True)
            return False
        with open(wc, 'w', encoding='utf-8') as fh:
            json.dump(cert, fh, indent=1, sort_keys=True)
        print(f'CERTIFICATE: WRITTEN {wc} ({len(amber)} amber note(s); state {_vw["state"]}).')
    return True


def gate_qindex(src):
    """A-QINDEX (v2026.08.10 — GAP-2026-08-10-QINDEX-FK-ENFORCEMENT; check 6 added
    v2026.08.12 — GAP-2026-08-12-QINDEX-QUOTA-ENFORCEMENT).
    ENGINE-ENFORCED foreign-key AND quota certification of registry.question_index
    for THIS paper against the blueprint: entry exists; count/coverage 1..total;
    every subtopic_id is byte-identical to a blueprint.subtopic_list id; every
    difficulty is in difficulty_labels; AND (check 6) the difficulty distribution
    equals difficulty_schedule[mock] EXACTLY, when the exam declares one. WHY AN
    ENGINE GATE: the spec-inline G-QINDEX (MockTestCreate S13-QINDEX) performs the
    same six checks, but inline spec code is session-executed and its execution is
    unverifiable — three reference sessions persisted invented subtopic_ids while
    logging clean audits, because this auditor (whose exit code IS durably logged
    and gates SHIP) never looked at question_index. Checks 1-5 closed that hole in
    2026.08.10; check 6 was left session-executed-only, so a session could still
    pass checks 1-5 with a genuinely non-compliant distribution (a null difficulty
    that happens to be a canonical label mismatch is caught by check 5, but a
    WRONG-QUOTA distribution using entirely canonical labels — e.g. an ungoverned
    free assessment — is not) and log a clean, exit-code-durable audit. This gate
    now closes that hole too: armed whenever --registry + --blueprint + --mockN
    are all supplied (the S13-4c re-sweep supplies them); dormant-but-reported
    otherwise. Check 6 is itself dormant (never invented) for an exam that does
    not declare difficulty_schedule at all. Self-contained on purpose — no
    paper_pipeline import, so the per-exam copy has zero new deps."""
    reg = src.get('registry') or {}
    bp  = src.get('blueprint') or {}
    N   = src.get('_mockN')
    if src.get('through_q'):
        _ok('A-QINDEX', 'dormant — partial-paper mode (--through-q): '
                        'question_index is written at S13-4, after the last '
                        'batch; armed at Final Assembly re-sweep S13-4c')
        return
    if not reg or not bp or N is None:
        _ok('A-QINDEX', 'dormant (needs --registry + --blueprint + --mockN; '
                        'armed at Final Assembly re-sweep S13-4c)')
        return
    _tp = next((mk for mk in bp.get('mocks', []) if mk.get('mock') == N), None)
    pid = (_tp or {}).get('paper_id', f"MOCK:M{int(N):02d}")
    entry = next((e for e in reg.get('question_index', [])
                  if e.get('paper_id', f"MOCK:M{e.get('mock', -1):02d}") == pid), None)
    if entry is None:
        # v2.31: the FINAL batch's STEP B audits the whole paper (no --through-q) BEFORE
        # S13-4 writes its index — the paper is not in the commit ledgers yet, so a missing
        # entry is the expected state, not lost data. That run FAILED this gate for every
        # paper of every exam. Dormant there; armed (and FAILing) once the paper is
        # committed — S13-4c, whose tripwire refuses a dormant A-QINDEX line.
        if _paper_committed(reg, pid) is False:
            _ok('A-QINDEX', f'dormant — {pid} is not committed yet (question_index is '
                            f'written at S13-4); armed at the S13-4c re-sweep')
            return
        _fail('A-QINDEX', f'no question_index entry for {pid} — registry data '
                          f'missing for a paper this session claims to have built. '
                          f'Rebuild the index (S13-4) before delivery.')
        return
    qs = entry.get('questions', [])
    tq = src.get('total_questions')
    fails = []
    if tq and len(qs) != tq:
        fails.append(f'{len(qs)} entries != total_questions {tq}')
    qn = [x.get('q') for x in qs]
    if tq and (qn != sorted(qn) or len(set(qn)) != len(qn)
               or set(qn) != set(range(1, tq + 1))):
        fails.append(f'q set != 1..{tq}')
    sub_ids = {s.get('subtopic_id') for s in bp.get('subtopic_list', [])}
    bad = {int(x.get('q', -1)): x.get('subtopic_id')
           for x in qs if x.get('subtopic_id') not in sub_ids}
    if bad:
        fails.append('subtopic_id(s) NOT IN blueprint.subtopic_list (a reconstructed/'
                     'invented id — the write must copy the blueprint string verbatim): '
                     + _flist([f"Q{q}={bad[q]!r}" for q in sorted(bad)]))
    canon = bp.get('difficulty_labels', ['Easy', 'Medium', 'Hard'])
    bad_d = sorted({x.get('difficulty') for x in qs if x.get('difficulty') not in canon})
    if bad_d:
        fails.append(f'difficulty value(s) not in {canon}: {bad_d}')
    # ── GAP-2026-08-12-QINDEX-QUOTA-ENFORCEMENT — check 6 ────────────────────
    sched_list = bp.get('difficulty_schedule')
    if sched_list:
        sched = next((d for d in sched_list if d.get('mock') == N), None)
        if sched is None:
            fails.append(f'exam declares difficulty_schedule but has no entry '
                         f'for mock {N}')
        else:
            alias3 = ({'simple': canon[0], 'medium': canon[1], 'hard': canon[2]}
                      if len(canon) == 3
                      else {'simple': 'Easy', 'medium': 'Medium', 'hard': 'Hard'})
            want = {}
            for k, v in sched.items():
                if k in ('mock', 'band') or not isinstance(v, int):
                    continue
                lab = alias3.get(k, k)
                want[lab] = want.get(lab, 0) + v
            # 2026.11.02 (handshake): a schedule whose bands do not NAME this exam's
            # vocabulary (simple/medium/hard counts on a 2- or 4-band exam — the
            # ScopedBlueprint ramp emits those) cannot be compared: check 6 is DORMANT
            # for it, exactly as Create's difficulty plan is, never an impossible quota.
            _comparable = len(canon) == 3 or (
                {k for k, v in sched.items()
                 if k not in ('mock', 'band') and isinstance(v, int)} <= set(canon))
            want = {lab: want.get(lab, 0) for lab in canon}
            got = {lab: 0 for lab in canon}
            try:                       # v2.39: count each row at its recorded basis (legacy DR3 at its slot)
                import blueprint_core as _bc6
                _cb6 = getattr(_bc6, 'qindex_count_band', None)
            except ImportError:
                _cb6 = None
            for x in qs:
                d = _cb6(x, canon) if _cb6 else x.get('difficulty')
                if d in got:
                    got[d] += 1
            if _comparable and got != want:
                fails.append(f'difficulty distribution {got} != schedule quota {want}')
    # ── GAP-2026-08-21-DIFFICULTY-STICKER-LABELS — checks 7 + 8 ─────────────
    # Check 7 — STRUCTURAL FLOOR (zero-judgment; runs on EVERY registry, old or
    # new). The rubric's qtype floors make the bottom band unreachable for an
    # MSQ/NAT position (floor class 3 + unavoidable steps term = score 4). A
    # bottom-band label on such a position is provably-wrong data regardless of
    # content, era, or exam — measured live on IIT_JAM_CHEMISTRY M01, where 4 of
    # 6 'Easy' labels sat on MSQ/NAT positions and every gate passed. qtype per
    # position comes from the blueprint's own marking_scheme; an exam without
    # position typing (single-type paper, or no marking_scheme) is uncapped for
    # MCQ and fully capped for a pure MSQ/NAT paper, exactly as authoring is.
    if len(canon) == 3:
        _ms = bp.get('marking_scheme') or []
        def _qt_at(qn):
            for _m in _ms:
                _r = _m.get('q_range') or []
                if len(_r) == 2 and min(_r) <= qn <= max(_r):
                    return str(_m.get('question_type') or '').strip().lower()
            return None
        _floor_bad = []
        _lb2r7 = lambda x: (isinstance(x.get('difficulty_check'), dict)
                            and ((x['difficulty_check'].get('label_basis') or {}).get('kind') in ('measured_exact', 'last_resort', 'measured_majority')
                                 or x['difficulty_check'].get('lb_rule') == 'LB2'
                                 or (x['difficulty_check'].get('label_basis') or {}).get('rule') == 'LB2'))
        for x in qs:
            # v2.40 (LAW-ORG-5 / F-08.2): an LB2 row's band was MEASURED by two fresh blind graders + the recipe and
            # the exam ruler's anchors decide whether that band exists for the qtype — the legacy rubric floor is
            # not a control of it
            if x.get('difficulty') == canon[0] and not _lb2r7(x):
                _t = _qt_at(int(x.get('q', -1)))
                if _t in ('msq', 'nat'):
                    _floor_bad.append(f"Q{x.get('q')}({_t.upper()})")
                    _item('A-QINDEX-FLOOR', x.get('q'), f"A-QINDEX-FLOOR: Q{x.get('q')} carries '{canon[0]}' "
                                                       f"on a {_t.upper()} position (structural floor)", 'VOID_ITEM')
        if _floor_bad:
            fails.append(
                f"check 7 (structural floor): '{canon[0]}' label on MSQ/NAT "
                f"position(s) {_flist(_floor_bad)} — the rubric floor makes "
                f"that band unreachable there — the label is provably wrong "
                f"whatever the question says. Fix the Step-7 band plan "
                f"(bc.assign_difficulty_bands honours the floors) and re-run.")
        # Check 8 — OBS CONSISTENCY (evidence-bearing registries only). A
        # v5.60+ Step 7 records the derivation observations behind each label;
        # the label must equal the rubric applied to its own evidence. Engine-
        # verified via bc.verify_difficulty_obs so this file and G-DIFF can
        # never drift apart. Legacy entries (obs absent) are SKIPPED — their
        # protection is check 7 — and a run without the engine on sys.path
        # degrades to a WARN, never a false FAIL.
        # v2.40 (GAP-2026-11-10 LAW-ORG-5): a paper produced at or after FRAMEWORK_RELEASE_STRICT (qindex_cert.
        # framework_release) — or any LB2 row — is judged STRICTLY: EVERY row, with or without obs, must carry a
        # measured_exact / last_resort basis; obs / l2 / none / dr3 / swap / forced / held are rejected.
        _rel8 = str(((entry or {}).get('qindex_cert') or {}).get('framework_release') or '')
        _strict8 = bool(re.match(r'^\d{4}\.\d{2}\.\d{2}', _rel8)) and _rel8[:10] >= '2026.11.10'
        # a paper WITHOUT a difficulty plan (no difficulty_schedule entry for this mock — Create's plan is dormant,
        # so no LB2 basis is ever written) is not judged strictly; its rows keep the evidence rule (v2.40 fix)
        _has_plan8 = bool(bp.get('difficulty_schedule')) and any(
            isinstance(d, dict) and d.get('mock') == N for d in (bp.get('difficulty_schedule') or []))
        _strict8 = _strict8 and _has_plan8
        _lb2row = lambda x: (isinstance(x.get('difficulty_check'), dict)
                             and (x['difficulty_check'].get('lb_rule') == 'LB2'
                                  or ((x['difficulty_check'].get('label_basis') or {}).get('rule') == 'LB2')))
        _obs_qs = [x for x in qs if (isinstance(x.get('difficulty_obs'), dict) and x.get('difficulty_obs'))
                   or _strict8 or _lb2row(x)]
        if _obs_qs:
            try:
                import blueprint_core as _bc
                _obs_bad = []
                _vl = getattr(_bc, 'verify_difficulty_label', None)
                _carried8 = []
                for x in _obs_qs:
                    # v2.40 (LAW-ORG-5): a slot CHECK 3c carried to Create S13-2L (decision 'carried' / 'carried_below')
                    # has no basis YET — S13-2L re-bases or replaces it and refuses to continue until every label
                    # verifies strictly, so it is S13-2L's work, not an item defect here (never an RL relabel)
                    if _strict8 and (x.get('difficulty_check') or {}).get('decision') in ('carried', 'carried_below') \
                            and not _lb2row(x):
                        _carried8.append(str(x.get('q')))
                        continue
                    # v2.39 (LABEL-BASIS-LAW): the label is verified against the basis that SET it
                    if _vl:
                        try:
                            _okc, _meas, _basis8 = _vl(x, canon, strict=(True if _strict8 else None))
                        except TypeError:                 # an engine older than v2.0 on the path
                            _okc, _meas, _basis8 = _vl(x, canon)
                    else:
                        (_okc, _meas), _basis8 = _bc.verify_difficulty_obs(
                            x.get('difficulty'), x.get('difficulty_obs'), canon), 'obs'
                    if not _okc:
                        _item('A-QINDEX-LABEL', x.get('q'),
                              f"A-QINDEX-LABEL: Q{x.get('q')} label {x.get('difficulty')!r} != expected "
                              f"{_meas!r} on basis {_basis8}", 'VOID_ITEM')
                        _o8 = x.get('difficulty_obs') or {}
                        _rule8 = ('L1' if isinstance(_o8.get('level'), dict)
                                  and str(_o8['level'].get('rule') or '').upper() == 'L1'
                                  else _bc.rubric_rule_of(_o8)) if hasattr(_bc, 'rubric_rule_of') else 'r1'
                        _obs_bad.append(f"Q{x.get('q')}(label={x.get('difficulty')}"
                                        f"!=measured={_meas})[rule {_rule8}, basis {_basis8}]")
                if _carried8:
                    _warn('A-QINDEX', f"check 8: Q{', Q'.join(_carried8[:12])} carried to S13-2L (no LB2 basis yet) — "
                                      f"S13-2L re-bases or replaces each before the paper continues")
                if _obs_bad:
                    fails.append(
                        f"check 8 (obs consistency): label contradicts its own "
                        f"recorded derivation evidence on {_flist(_obs_bad)} — "
                        f"assess_difficulty(difficulty_obs) disagrees. The label "
                        f"is a conclusion from evidence, not a slot name — fix "
                        f"the Step-7 capture or the question and regenerate.")
            except ImportError:
                _warn('A-QINDEX',
                      f'check 8 dormant — blueprint_core not importable in this '
                      f'run; {len(_obs_qs)} evidence-bearing entries not '
                      f're-verified (check 7 still enforced)')
        # ── GAP-2026-08-24-DIFFICULTY-GATE-BLOCKING — check 9 ───────────────
        # EVIDENCE-DIVERSITY FLOOR (anti profile-echo). Check 8 proves the
        # label matches its own recorded evidence; it cannot see evidence that
        # was COPIED from the authoring profile instead of counted — the v5.60
        # residue, measured live on IIT_JAM_CHEMISTRY M01 (31/36 'Hard' entries
        # carried the identical (6,3,False) tuple while check 8 passed 60/60).
        # bc.difficulty_obs_diversity is the ONE implementation (bottom band
        # and small bands exempt; legacy no-obs entries skipped), so this gate
        # and any producer-side use can never drift apart. Engine-unavailable
        # degrades to WARN, matching check 8.
        if _obs_qs:
            try:
                import blueprint_core as _bc9
                # v2.45 (GAP-2026-11-19-S13-2F-LOOP P1, LAW-RECORD-READER-1): MODE-AWARE. A row decided in a count-free
                # mode (its committed 'difficulty_mode', or its record's 'mode', or the paper's mode passed by S13-2F)
                # carries no author evidence — the band was measured by independent placement / reviewer counting.
                _pm9 = src.get('_difficulty_mode')
                _cf9 = getattr(_bc9, 'difficulty_mode_count_free', None)
                if _cf9 is not None:
                    _qs9 = [x for x in qs if not (_cf9(_pm9) or _cf9(x.get('difficulty_mode'))
                                                  or _cf9((x.get('difficulty_obs') or {}).get('mode')
                                                          if isinstance(x.get('difficulty_obs'), dict) else None))]
                else:
                    _qs9 = qs
                if not _qs9 and qs:
                    _ok('A-QINDEX', 'check 9 not applicable: labels measured by independent placement (mode ladder / '
                                    'counted); evidence diversity applies only to author-counted evidence')
                _div = _bc9.difficulty_obs_diversity(_qs9, canon) if _qs9 else []
                if _div:
                    fails.append('check 9 (evidence diversity): ' + ' | '.join(_div))
            except ImportError:
                _warn('A-QINDEX',
                      f'check 9 dormant — blueprint_core not importable in this '
                      f'run; evidence diversity not verified (checks 7 still '
                      f'enforced)')

    if fails:
        _fail('A-QINDEX', '; '.join(fails))
    else:
        _ok('A-QINDEX', f'question_index FK-certified for {pid} '
                        f'({len(qs)} questions, all ids in blueprint)')


# ── A-CLUSTER (v2.23 — GAP-2026-08-28-PLACEMENT-UNSPECIFIED) ────────────────
def _sg_block_signature(block):
    """Stimulus-bearing content of ONE question block: text paragraphs of at least 30
    words (bc.SG_MIN_STIM_WORDS; the Q.N prefix stripped), table text, and image
    content hashes. A set's stimulus is what ALL its members share (R-STIMGROUP 2c:
    a text stimulus is >= 30 words, else a table or a figure)."""
    import hashlib
    sig = set()
    for p in block.paras:
        tx = para_text(p)
        if OPT_LABEL_RE.match(tx):
            continue
        tx = QNUM_RE.sub('', tx, count=1).strip()
        if len(tx.split()) >= 30:
            sig.add('p:' + re.sub(r'\s+', ' ', tx.lower()).strip())
    for tb in block.tables:
        try:
            tx = ' '.join(c.text for r in tb.rows for c in r.cells)
        except Exception:
            tx = ''
        if tx.strip():
            sig.add('t:' + re.sub(r'\s+', ' ', tx.lower()).strip())
    for im in block.images:
        h = None
        if im.get('path'):
            try:
                h = hashlib.sha1(open(im['path'], 'rb').read()).hexdigest()
            except OSError:
                h = None
        sig.add('i:' + (h or im.get('part') or im.get('rid') or '?'))
    return sig


def gate_stimulus_blocks(src, blocks):
    """A-BLOCK / A-BLOCK-STIMULUS / A-BLOCK-ORDER (v2.30 — GAP-2026-09-21-LINKED-PLACEMENT).

    A question SET (RC passage, cloze paragraph, DI table...) must be ONE block of
    consecutive questions sharing ONE stimulus. Before v2.30 no gate checked this and
    every exam shipped sets scattered (SSC_CGL_TIER2 Mock 13: one passage printed at
    nine positions, cloze blanks asked 5,3,...,1).

      A-BLOCK           every set recorded on the paper (stimulus_group_id in the
                        concept_map / question_index) is consecutive; with
                        --stimulus-profile + --blueprint + --mockN the sets must also
                        equal what blueprint_core.sg_expected_groups recomputes for
                        this mock (type, size, members, order)
      A-BLOCK-STIMULUS  all members of a set share a stimulus that belongs to that
                        set alone (not to another set, not to a single question)
      A-BLOCK-ORDER     members that name a numbered blank/gap ask them in increasing
                        order of question number
    Dormant (OK) on a LEGACY paper — its records carry no stimulus_group_id because
    it was built before the profile existed. Without --stimulus-profile the
    plan comparison is reported dormant (structural checks still run); Step 7's
    S13-4c tripwire refuses any 'dormant' A-BLOCK line on a set-placed paper, so the
    full certification is mandatory where the paper is built."""
    names = ('A-BLOCK', 'A-BLOCK-STIMULUS', 'A-BLOCK-ORDER')
    _q2s, _prov, recs = _q2s_sources(src)
    gid = {q: r.get('stimulus_group_id') for q, r in recs.items()
           if 'stimulus_group_id' in (r or {})}
    if not recs:
        for n in names:
            _ok(n, 'dormant — no q->subtopic source (needs --key or --registry)')
        return
    if not gid:
        for n in names:
            _ok(n, 'dormant — legacy paper (built before the stimulus profile; its '
                   'records carry no stimulus_group_id)')
        return
    try:
        import blueprint_core as bc
        bc.sg_expected_groups
        bc.sg_blank_number
    except (ImportError, AttributeError):
        for n in names:
            _fail(n, 'blueprint_core with stimulus groups not importable — run from '
                     'the verified clone (cd /tmp/fw)')
        return
    thq = src.get('through_q')
    groups = {}
    for q in sorted(gid):
        if gid[q]:
            groups.setdefault(gid[q], []).append(q)

    # ── A-BLOCK ─────────────────────────────────────────────────────────────
    fails = []
    for g, qs in sorted(groups.items()):
        if qs != list(range(qs[0], qs[0] + len(qs))):
            fails.append('%s is not consecutive (Q.%s)' % (g, ','.join(map(str, qs))))
    prof = src.get('stimulus_profile')
    bp = src.get('blueprint') or {}
    N = src.get('_mockN')
    # The paper's own blueprint entry travels in its profile snapshot (MockTestCreate
    # v5.85 S3-12b) — right for scoped papers too, whose blueprint is not the file
    # passed as --blueprint. Else the --blueprint + --mockN lookup.
    mk = ((prof or {}).get('_paper') or {}).get('mock_entry') or (
        next((m for m in bp.get('mocks', []) if m.get('mock') == N), None)
        if N is not None else None)
    exp_note = ''
    if not prof:
        exp_note = ' (plan comparison dormant: needs --stimulus-profile)'
    elif bc.validate_stimulus_profile(prof):
        fails.append('stimulus profile invalid: '
                     + '; '.join(bc.validate_stimulus_profile(prof)[:3]))
    elif mk is None or not mk.get('sections'):
        exp_note = ' (plan comparison dormant: needs --blueprint + --mockN)'
    else:
        exp = {}
        for _sec, _gs in bc.sg_expected_groups(mk, prof).items():
            for _g in _gs:
                exp[_g['group_id']] = _g['members']
        for g, members in sorted(exp.items()):
            qs = groups.get(g)
            got = [_q2s.get(q) for q in (qs or [])]
            if not qs:
                if thq is None:
                    fails.append('%s (%d questions) planned by the profile is absent'
                                 % (g, len(members)))
                continue
            partial_ok = thq is not None and qs[-1] == thq and got == members[:len(got)]
            if got != members and not partial_ok:
                fails.append('%s members %s != profile plan %s' % (g, got, members))
        for g in sorted(set(groups) - set(exp)):
            fails.append("%s is not a set this mock's allocation produces" % g)
    if fails:
        _fail('A-BLOCK', ' | '.join(fails[:6]) + ' [source: %s]' % _prov)
    else:
        _ok('A-BLOCK', '%d set(s) consecutive and as planned%s [source: %s]'
            % (len(groups), exp_note, _prov))

    # ── A-BLOCK-STIMULUS ────────────────────────────────────────────────────
    by_q = {b.qnum: b for b in blocks}
    sig = {b.qnum: _sg_block_signature(b) for b in blocks}
    owner = {}                      # element -> set of owners (group id or 'q:<n>')
    for q, s in sig.items():
        who = gid.get(q) or 'q:%d' % q
        for el in s:
            owner.setdefault(el, set()).add(who)
    common, sfails, checked = {}, [], 0
    for g, qs in sorted(groups.items()):
        present = [q for q in qs if q in by_q]
        if len(present) < 2:
            continue
        checked += 1
        shared = set.intersection(*[sig[q] for q in present])
        own = {el for el in shared if owner.get(el) == {g}}
        common[g] = shared
        if not own:
            others = sorted({w for el in shared for w in owner.get(el, ()) if w != g})
            sfails.append('%s: members Q.%s share no stimulus of their own%s'
                          % (g, ','.join(map(str, present)),
                             (' — shared with %s' % ', '.join(others[:3])) if others else ''))
    if sfails:
        _fail('A-BLOCK-STIMULUS', ' | '.join(sfails[:6]))
    else:
        _ok('A-BLOCK-STIMULUS', '%d set(s) each carry one shared stimulus of their own'
            % checked)

    # ── A-BLOCK-ORDER ───────────────────────────────────────────────────────
    ofails, nclz = [], 0
    for g, qs in sorted(groups.items()):
        seen = []
        for q in qs:
            b = by_q.get(q)
            if b is None:
                continue
            ask = ' '.join(QNUM_RE.sub('', para_text(p), count=1) for p in b.paras
                           if not OPT_LABEL_RE.match(para_text(p))
                           and 'p:' + re.sub(r'\s+', ' ', QNUM_RE.sub(
                               '', para_text(p), count=1).strip().lower())
                           not in common.get(g, set()))
            n = bc.sg_blank_number(ask)
            if n is not None:
                seen.append(n)
        if len(seen) < 2:
            continue
        nclz += 1
        if any(b <= a for a, b in zip(seen, seen[1:])):
            ofails.append('%s: blanks asked in order %s — must increase with the '
                          'question number' % (g, seen))
    if ofails:
        _fail('A-BLOCK-ORDER', ' | '.join(ofails[:6]))
    else:
        _ok('A-BLOCK-ORDER', '%d blank-numbered set(s) asked in order' % nclz)


def _q2s_sources(src):
    """q -> subtopic_id for THIS paper, plus the per-question source records
    (concept_map entries or question_index questions) and a provenance label.
    Shared by A-CLUSTER and A-BLOCK so both read the SAME questions (v2.30,
    GAP-2026-09-21-LINKED-PLACEMENT; body moved verbatim from gate_cluster)."""
    # q -> subtopic_id. Source order: registry question_index first, --key
    # concept_map second — EXCEPT in partial-paper mode (--through-q), where
    # the concept_map wins when present: mid-flight the registry has no entry
    # for THIS paper yet, and when --mockN is also absent the single-entry
    # fallback below could pick a DIFFERENT completed paper's plan. The
    # concept_map travels with the batch and is always the live paper.
    q2s, recs = {}, {}
    provenance = None
    reg = src.get('registry') or {}
    N = src.get('_mockN')
    if src.get('through_q'):
        for qs, rec in (src.get('concept_map') or {}).items():
            sid = (rec or {}).get('subtopic_id')
            if sid:
                try:
                    q2s[int(qs)] = sid
                    recs[int(qs)] = rec or {}
                except (TypeError, ValueError):
                    continue
        if q2s:
            provenance = 'answer_key concept_map (--key; partial-paper mode)'
    qi = reg.get('question_index') or []
    entry = None
    if not q2s and isinstance(qi, list) and qi:
        if N is not None:
            _bp = src.get('blueprint') or {}
            _tp = next((mk for mk in _bp.get('mocks', [])
                        if mk.get('mock') == N), None)
            pid = (_tp or {}).get('paper_id', 'MOCK:M%02d' % int(N))
            entry = next((e for e in qi
                          if e.get('paper_id', 'MOCK:M%02d'
                                   % e.get('mock', -1)) == pid), None)
        elif len(qi) == 1:
            entry = qi[0]
    if entry:
        for qrec in entry.get('questions') or []:
            _sid = qrec.get('subtopic_id')
            if not _sid:
                continue          # a null sid must not pair with another null
            try:
                q2s[int(qrec.get('q'))] = _sid
                recs[int(qrec.get('q'))] = qrec
            except (TypeError, ValueError):
                continue
        provenance = 'registry question_index %s' % entry.get('paper_id', '?')
    if not q2s:
        for qs, rec in (src.get('concept_map') or {}).items():
            sid = (rec or {}).get('subtopic_id')
            if sid:
                try:
                    q2s[int(qs)] = sid
                    recs[int(qs)] = rec or {}
                except (TypeError, ValueError):
                    continue
        if q2s:
            provenance = 'answer_key concept_map (--key)'
    return q2s, provenance, recs


def gate_cluster(src, blocks):
    """A-CLUSTER — R19/G-CLUSTER promoted to the auditor, exactly as G-QINDEX
    was promoted to A-QINDEX and for the same reason: a spec-inline checklist
    item is session-executed and its execution is unverifiable. MOCK:M02
    shipped Q.1-Q.3 same-concept_group with a clean gate report because
    G-CLUSTER was one of five S4-11 items with no auditor equivalent, and the
    auditor-only branch of S4-7 STEP B was presented as interchangeable with
    the checklist.

    Sources (no paper_pipeline import — A-QINDEX's self-contained design):
      q -> subtopic_id          registry.question_index[paper].questions[]
                                (--registry [+--mockN]); else --key answer_key
                                concept_map[q].subtopic_id (per-batch source)
      subtopic_id -> concept_group / presentation_family / linked_group_size
                                --manifest subtopics[sid] fields; else --rules
                                per-subtopic 'field: value' lines
    Verdicts:
      FAIL   adjacent same-concept_group pairs exceed blueprint_core.
             min_possible_adjacent() over the section's cg-aggregated
             allocation (the S3-12b pre-flight quotes the SAME number)
      FAIL   presentation_family run > 3
      WARN   presentation_family run == 3 (R19(b) forced-composition escape)
      WARN   subject run > 3 (secondary objective — NOT an R19 rule; two
             sessions on one blueprint measured max runs of 1 and 4, so the
             spread is reported even though it does not gate)
      exempt adjacency strictly inside a linked-stimulus block (R-LINKED)
      dormant — reported, never invented — when no q->subtopic source or no
             section q_ranges are available, or blueprint_core is absent
             (per-exam copy outside the verified clone; v2.12.1 by design).
    Partial-paper mode: runs on the questions present — adjacency inside
    1..N is fully determined by 1..N, so no scoping beyond load_sources'."""
    secs = src.get('sections') or []
    if not secs:
        return _ok('A-CLUSTER', 'dormant — no blueprint sections '
                                '(needs --blueprint for q_ranges)')
    try:
        import blueprint_core as bc
    except ImportError:
        return _warn('A-CLUSTER',
                     'blueprint_core not importable beside this copy — floor '
                     'arithmetic unavailable; run from the verified clone '
                     '(cd /tmp/fw, or PYTHONPATH=/tmp/fw) for the full gate.')

    q2s, provenance, _recs = _q2s_sources(src)
    if not q2s:
        return _ok('A-CLUSTER', 'dormant — no q->subtopic source (needs '
                                '--registry question_index for this paper, '
                                'or --key answer_key with concept_map); '
                                'never invents a verdict')

    # subtopic metadata: --manifest first, --rules per-subtopic blocks second.
    # The rules-text parser returns STRINGS, and a block that spells an absent
    # field as 'null'/'none'/'~' must degrade to None (a truthy 'null' shared
    # by every subtopic reads as one presentation_family with a run the length
    # of the section — the exact false-FAIL the live M01 registry exposed).
    def _norm(v):
        if isinstance(v, str) and v.strip().lower() in ('', 'null', 'none', '~'):
            return None
        return v
    mf = ((src.get('manifest') or {}).get('subtopics')) or {}
    rt = src.get('section_rules_text', '') or ''
    cg_map = {sid: _norm((m or {}).get('concept_group')) for sid, m in mf.items()}
    pf_map = {sid: _norm((m or {}).get('presentation_family')) for sid, m in mf.items()}
    sub_map = {sid: _norm((m or {}).get('section')) for sid, m in mf.items()}
    lg_map = {sid: _norm((m or {}).get('linked_group_size')) for sid, m in mf.items()}
    # v2.30 (GAP-2026-09-21-LINKED-PLACEMENT, RC-3): linked_group_size is NO
    # LONGER filled from --rules. The Step-7 placer builds its meta from the
    # manifest ONLY (S3-12b), so a section_rules value made the checker measure a
    # different paper from the one the planner built — it could HIDE a real
    # adjacency behind a phantom block. Planner and checker now read one source.
    if rt:
        for field, tgt in (('concept_group', cg_map),
                           ('presentation_family', pf_map),
                           ('section', sub_map)):
            for sid, val in (bc.parse_section_rules_field(rt, field)
                             or {}).items():
                if tgt.get(sid) in (None, ''):
                    tgt[sid] = _norm(val)
    meta = {sid: {'concept_group': cg_map.get(sid),
                  'presentation_family': pf_map.get(sid),
                  'subject': sub_map.get(sid),
                  'linked_group_size': lg_map.get(sid)}
            for sid in set(q2s.values())}
    sections = [{'name': s.get('name') or s.get('section_name'),
                 'q_range': s['q_range']} for s in secs
                if isinstance(s.get('q_range'), (list, tuple))]
    # v2.30: a SET-PLACED paper (its records carry stimulus_group_id — MockTestCreate
    # v5.85) is measured by the SAME function the planner used: each set is one
    # unit, adjacency inside a set is exempt, the floor is the singles' floor.
    _gid = {q: r.get('stimulus_group_id') for q, r in _recs.items()
            if 'stimulus_group_id' in (r or {})}
    if _gid and hasattr(bc, 'sg_audit_placement'):
        for _m in meta.values():
            _m['linked_group_size'] = None
        reports = bc.sg_audit_placement(q2s, sections, meta,
                                        {q: g for q, g in _gid.items() if g})
        provenance = (provenance or '') + '; stimulus groups exempt inside'
    else:
        reports = bc.audit_placement(q2s, sections, meta)

    fails, warns, notes = [], [], []
    for sn, rep in reports.items():
        adj = rep['adjacent_same_concept_group']
        floor = rep['min_possible_adjacent_cg']
        if len(adj) > floor:
            offenders = []
            for q in adj:
                sid = q2s.get(q, '?')
                cg = (meta.get(sid) or {}).get('concept_group') or sid
                offenders.append('Q.%d/Q.%d repeat concept_group %r'
                                 % (q - 1, q, cg))
            fails.append('%s: %d adjacent same-concept_group pair(s) — %s; '
                         'minimum achievable for this allocation is %d'
                         % (sn, len(adj), '; '.join(offenders[:4]), floor))
        elif floor > 0 and adj:
            notes.append('%s: %d adjacent pair(s) at the proven floor %d '
                         '(mathematically unavoidable for this allocation)'
                         % (sn, len(adj), floor))
        pfr = rep['max_presentation_family_run']
        if pfr > 3:
            fails.append('%s: presentation_family run of %d exceeds 3 '
                         '(R19(b))' % (sn, pfr))
        elif pfr == 3:
            warns.append('%s: presentation_family run == 3 (R19(b) '
                         'forced-composition escape used)' % sn)
        sr = rep['max_subject_run']
        if sr and sr > 3:
            warns.append('%s: max same-subject run %d > 3 (secondary '
                         'objective, not an R19 rule)' % (sn, sr))
    if fails:
        _fail('A-CLUSTER', ' | '.join(fails)
              + (' [source: %s]' % provenance))
    elif warns:
        _warn('A-CLUSTER', ' | '.join(warns + notes)
              + (' [source: %s]' % provenance))
    else:
        _ok('A-CLUSTER', 'R19 adjacency clean over %d question(s)%s '
                         '[source: %s]'
            % (len(q2s), ('; ' + '; '.join(notes)) if notes else '',
               provenance))


# ── A-DGATE (v2.19 — GAP-2026-08-25-DIFFICULTY-GATE-ROUND-COUNTER; v2.22 — REPAIR-RETIRED) ──
# MIRROR of paper_pipeline Cluster DG's legal table. Self-contained on purpose (the
# per-exam copy runs with no engine beside it); the self-test asserts parity with
# pp.DG_LEGAL_STATES whenever paper_pipeline is importable, so the two cannot drift.
# v2.22 (REPAIR-RETIRED-2026-08-27): 'FAILED' is a RETIRED status — a record still
# carrying it fails this gate with the fleet-scan remedy; PASSED/1 and DISCLOSED/1 are
# legacy repaired papers (read-legal, never written again).
_DG_MAX_ROUNDS = 0
_DG_LEGAL = {('PENDING', 0), ('DORMANT', 0), ('PASSED', 0), ('DISCLOSED', 0),
             ('PASSED', 1), ('DISCLOSED', 1)}
_DG_DORMANT_REASONS = ('no_difficulty_labels', 'vocabulary_not_3_band',
                       'blueprint_core_unavailable', 'scoped_paper')


_DS_MODES = ('profile', 'profile_harder', 'profile_confirmed', 'operator_no_pyq', 'flag', 'progressive')


def gate_dprofile(src):
    """A-DPROFILE (v2.21 — GAP-2026-08-27-DIFFICULTY-PROFILE). Certifies (1) the exam's
    difficulty profile, when given (--profile): engine contract (dp_check_profile —
    schema, exam_code, labels, band edges), every stored score re-bands to its stored
    band under the CURRENT edges, every stored section is a current section name, no
    window paper's q_total (its POSITION count, v2.24) differs from total_questions,
    and (v2.24) q_scored / unscored are consistent with questions{}; and (2)
    blueprint.json's difficulty_source, when present: mode in the closed set, chosen
    mix per section sums to 100, no CONFIRM overrides under 'profile' or
    'profile_harder', difficulty_schedule[].by_section sums equal the paper-level counts.
    Dormant (OK) when neither input is present. FAIL names the paper/section/field."""
    import blueprint_core as _bc
    bp = src.get('blueprint') or {}
    prof = src.get('profile') or {}
    if not prof and 'difficulty_source' not in bp:
        _ok('A-DPROFILE', 'dormant (no --profile and no difficulty_source in blueprint)'
                          + (' — the --profile file is absent (optional: PYQExplain S7A-6 '
                             'writes it)' if src.get('profile_path_absent') else ''))
        return
    bad = []
    labels = bp.get('difficulty_labels') or ['Easy', 'Medium', 'Hard']
    exam_code = bp.get('exam_code') or (prof.get('_meta') or {}).get('exam_code')
    tq = bp.get('total_questions') or src.get('total_questions')
    sections = bp.get('sections') or src.get('sections') or None
    # v2.31 (GAP-2026-10-09-PAPER-SIZE-SERIES-AGNOSTIC): the profile is EXAM-LEVEL — its
    # papers are real full-length sittings in the exam's own sections. A SCOPED
    # blueprint (Subject / Topic / Subtopic test: its own size, one scope section) is
    # not their shape, so comparing them (q_total, section names / map, unscored range)
    # FAILED every scoped paper of every exam holding a profile, from batch 1. For a
    # scoped paper the profile is certified on its OWN terms: contract, re-banding,
    # q_scored / unscored consistency, unscored positions within the sitting's own
    # q_total. Mock papers: unchanged.
    _sc = bp.get('scope')
    _scoped = ((isinstance(_sc, dict) and (_sc.get('level') or 'mock') != 'mock')
               or _ac_prefix(_this_paper_id(src)) not in (None, 'MOCK'))
    if prof:
        try:
            _bc.dp_check_profile(prof, exam_code, labels)
            secs = [] if _scoped else (_bc.dp_validate_sections(sections, tq) if tq else [])
            names = set(_bc.dp_section_names(secs))
            for key, paper in (prof.get('papers') or {}).items():
                qs = paper.get('questions') or {}
                if tq and not _scoped and paper.get('q_total') != tq:
                    bad.append(f"profile paper {key}: q_total {paper.get('q_total')} != total_questions {tq} yet not excluded")
                if 'q_scored' in paper or 'unscored' in paper:          # v2.24 additive keys (absent on older profiles)
                    uns = paper.get('unscored')
                    if not isinstance(uns, dict):
                        bad.append(f"profile paper {key}: unscored is not a map")
                        uns = {}
                    if paper.get('q_scored') != len(qs):
                        bad.append(f"profile paper {key}: q_scored {paper.get('q_scored')} != {len(qs)} scored questions")
                    _dup = sorted(set(uns) & set(qs))
                    if _dup:
                        bad.append(f"profile paper {key}: Q{_dup[0]} is both scored and unscored")
                    _ub = paper.get('q_total') if _scoped else tq
                    if isinstance(_ub, int) and not isinstance(_ub, bool) and _ub > 0:
                        _out = [q for q in uns if not str(q).isdigit() or not 1 <= int(q) <= int(_ub)]
                        if _out:
                            bad.append(f"profile paper {key}: unscored position {_out[0]!r} is outside 1..{_ub}")
                    if len(qs) + len(uns) != paper.get('q_total'):
                        bad.append(f"profile paper {key}: scored {len(qs)} + unscored {len(uns)} != q_total {paper.get('q_total')}")
                for q, rec in qs.items():
                    if _bc.band_for_score(rec.get('score'), labels) != rec.get('band'):
                        bad.append(f"profile paper {key} Q{q}: score {rec.get('score')} re-bands to "
                                   f"{_bc.band_for_score(rec.get('score'), labels)!r}, stored {rec.get('band')!r}")
                    if secs and rec.get('section') not in names:
                        bad.append(f"profile paper {key} Q{q}: section {rec.get('section')!r} is not a current section")
                    if secs and _bc.dp_section_of(q, secs) != rec.get('section'):
                        bad.append(f"profile paper {key} Q{q}: stored section {rec.get('section')!r} != "
                                   f"current map {_bc.dp_section_of(q, secs)!r}")
            if prof.get('papers') and not _scoped:      # v2.31: exam-level recommendation — mock shape only
                _bc.dp_recommend(prof, {'exam_code': exam_code, 'total_questions': tq,
                                        'sections': sections, 'difficulty_labels': labels})
        except _bc.DPError as e:
            bad.append(f'profile: {e}')
    ds = bp.get('difficulty_source')
    if ds is not None:
        if not isinstance(ds, dict) or ds.get('mode') not in _DS_MODES:
            bad.append(f"difficulty_source.mode {getattr(ds, 'get', lambda k: None)('mode')!r} not in {_DS_MODES}")
        else:
            for sec, pct in (ds.get('chosen_by_section') or {}).items():
                if not isinstance(pct, dict) or sum(int(pct.get(l, 0)) for l in labels) != 100:
                    bad.append(f"difficulty_source.chosen_by_section[{sec!r}] does not sum to 100")
            for ov in ds.get('overrides_confirmed') or []:
                if not {'section', 'band', 'recommended', 'chosen'} <= set(ov):
                    bad.append(f'difficulty_source.overrides_confirmed entry malformed: {ov}')
            if ds.get('mode') in ('profile', 'profile_harder') and ds.get('overrides_confirmed'):
                bad.append(f"difficulty_source.mode {ds.get('mode')!r} but overrides_confirmed is non-empty (should be 'profile_confirmed')")
        for e in bp.get('difficulty_schedule') or []:
            bs = e.get('by_section')
            if bs:
                for i, key in enumerate(('simple', 'medium', 'hard')):
                    tot = sum(int(v.get(labels[i], v.get(key, 0))) for v in bs.values())
                    if tot != int(e.get(key, -1)):
                        bad.append(f"difficulty_schedule mock {e.get('mock')}: by_section {key} sum {tot} != {e.get(key)}")
    if bad:
        _fail('A-DPROFILE', '; '.join(bad[:8]) + (f' (+{len(bad) - 8} more)' if len(bad) > 8 else ''))
    else:
        _cov = ''
        if prof and hasattr(_bc, 'dp_profile_coverage'):
            try:
                _cov = '; ' + _bc.dp_profile_coverage(prof)['line']
            except Exception:                                   # noqa: BLE001 — advisory line only
                _cov = ''
        _ok('A-DPROFILE', 'difficulty profile / difficulty_source consistent'
                          + (' (scoped paper: exam-level profile certified on its own terms; '
                             'paper-shape checks apply to mock papers)' if _scoped and prof else '')
                          + _cov)


def gate_dgate(src):
    """A-DGATE — certify every registry.difficulty_gate record. See the v2.19 header
    entry for the six checks. FAIL names the paper_id and the exact field."""
    reg = src.get('registry') or {}
    if src.get('through_q'):
        _ok('A-DGATE', 'dormant — partial-paper mode (--through-q): difficulty_gate '
                       'records are a Step-9/Final-Assembly artefact; armed at S13-4c')
        return
    if not reg:
        _ok('A-DGATE', 'dormant (needs --registry; armed at Final Assembly re-sweep S13-4c)')
        return
    records = reg.get('difficulty_gate') or {}
    if not records:
        _ok('A-DGATE', 'no difficulty_gate records (legacy registry) — nothing to certify')
        return
    tq = (src.get('blueprint') or {}).get('total_questions') or src.get('total_questions')
    # v2.31 (GAP-2026-10-09-PAPER-SIZE-SERIES-AGNOSTIC): EACH RECORD AGAINST ITS OWN
    # PAPER'S SIZE. difficulty_gate holds a record for every paper of every series,
    # but the two size checks below compared all of them with THIS paper's
    # blueprint.total_questions — so the first scoped paper (40 Q) audited after a
    # mock had a DISCLOSED verdict (bands summing to 120) HARD STOPPED at S13-2/S13-4c
    # on another paper's legal record (measured: SUBJ:UNIT 1:01 vs MOCK:M13).
    _cur = _this_paper_id(src)
    _qi_size = {}
    for _e in (reg.get('question_index') or []):
        if isinstance(_e, dict) and isinstance(_e.get('questions'), (list, dict)):
            _qi_size[_ac_entry_pid(_e)] = len(_e['questions'])
    _sl_size = {}
    for _e in (reg.get('session_log') or []):
        _k = _e.get('questions_added') if isinstance(_e, dict) else None
        if isinstance(_k, int) and not isinstance(_k, bool) and _k > 0:
            _sl_size[_ac_entry_pid(_e)] = _k

    def _size_of(pid):
        """Size of paper `pid`: this paper → its blueprint total; another paper →
        its session_log questions_added (= its blueprint total when it committed),
        else its committed question_index length, else (same series as this paper →
        same blueprint) this blueprint's total; unknown → None (its size-coupled
        checks are skipped, never guessed). No paper identity (--mockN absent) →
        the pre-v2.31 rule (blueprint total)."""
        if _cur is None or pid == _cur:
            return tq
        if _sl_size.get(pid):
            return _sl_size[pid]
        if _qi_size.get(pid):
            return _qi_size[pid]
        _pfx = _ac_prefix(pid)
        if _pfx is None:                      # a key that is not a paper_id (legacy
            return tq                         # '1' / 'M01'): the v2.30 rule, unchanged
        if _pfx == _ac_prefix(_cur):
            return tq
        return None

    _unsized = []
    bad = []
    for pid, rec in records.items():
        st = rec.get('status')
        _ptq = _size_of(pid)
        if _ptq is None and st == 'DISCLOSED':
            _unsized.append(str(pid))
        try:
            n = int(rec.get('repair_rounds_used') or 0)
        except (TypeError, ValueError):
            n = -1
        if (st, n) not in _DG_LEGAL:
            if st == 'FAILED':
                bad.append(f"{pid}: status 'FAILED' is RETIRED (REPAIR-RETIRED-2026-08-27: the "
                           f"difficulty gate discloses, it never blocks) — heal to DISCLOSED/0 "
                           f"with `python3 final_assembly.py --dg-fleet-scan ROOT --apply`")
            else:
                bad.append(f"{pid}: ILLEGAL state status={st!r} repair_rounds_used={n} "
                           f"(legal: PENDING/0 DORMANT/0 PASSED/0 DISCLOSED/0 and the legacy "
                           f"repaired pairs PASSED/1 DISCLOSED/1; run "
                           f"`python3 final_assembly.py --dg-fleet-scan`)")
            continue
        if st == 'DORMANT' and rec.get('dormant_reason') not in _DG_DORMANT_REASONS:
            bad.append(f"{pid}: DORMANT without a recognised dormant_reason "
                         f"(got {rec.get('dormant_reason')!r})")
        if st == 'DISCLOSED':
            bands = rec.get('bands') or {}
            if not bands:
                bad.append(f"{pid}: status {st} but no bands recorded")
            elif _ptq and sum(int((b or {}).get('total') or 0) for b in bands.values()) != int(_ptq):
                bad.append(f"{pid}: band totals sum to "
                             f"{sum(int((b or {}).get('total') or 0) for b in bands.values())}, "
                             f"{'blueprint.total_questions' if (_cur is None or pid == _cur) else 'its paper size'} is {_ptq}")
        if st == 'DISCLOSED' and n == 0:
            # a fresh not-met gate names WHICH questions measured out of window (the
            # verdict box and the footer print them); an empty list is a contradiction
            rq = rec.get('rework_qs') or []
            if not rq:
                bad.append(f"{pid}: DISCLOSED/0 with an empty rework_qs — a gate that is "
                             f"not met names the out-of-window questions")
            elif _ptq and any(not (1 <= int(q) <= int(_ptq)) for q in rq):
                bad.append(f"{pid}: rework_qs {rq} outside 1..{_ptq}")
        # rework_stem_hashes / baseline_stem_hashes / superseded_snapshots are INERT
        # since v2.22 (written only by the retired repair steps; read by nothing) —
        # their presence is tolerated and their shape is not audited.
        if st == 'PENDING' and not str(pid).startswith('MOCK:'):
            bad.append(f"{pid}: a SCOPED paper is PENDING — it is born DORMANT/scoped_paper "
                         f"and can never be resolved by the MOCK-ONLY gate")
    # v2.37 (DL-53): a w2 record with fewer than 80 % of its gated items assessed is
    # reported — the verdict stands (a 'not assessed' DISCLOSED is never written).
    _low = []
    for pid, rec in records.items():
        if not isinstance(rec, dict) or rec.get('window_rule') != 'w2':
            continue
        af = rec.get('assessed_frac')
        if isinstance(af, (int, float)) and not isinstance(af, bool) and af < 0.80:
            _k, _n = rec.get('assessed_count'), rec.get('gated_count')
            _low.append(f"{pid}: Step 9: {_k if _k is not None else '?'}/{_n if _n is not None else '?'} assessed")
    if bad:
        _fail('A-DGATE', '; '.join(bad))
    elif _low:
        _warn('A-DGATE', f'{len(records)} difficulty_gate record(s) in a legal state; low Step-9 coverage on '
                         + '; '.join(_low))
    else:
        _ok('A-DGATE', f'{len(records)} difficulty_gate record(s) in a legal state'
                       + (f' (paper size unknown, size checks skipped: {", ".join(_unsized)})'
                          if _unsized else ''))


def print_results():
    n_fail = sum(1 for lvl, _, _ in RESULTS if lvl == 'FAIL')
    n_warn = sum(1 for lvl, _, _ in RESULTS if lvl == 'WARN')
    n_ok   = sum(1 for lvl, _, _ in RESULTS if lvl == 'OK')
    print('=' * 70)
    print(f'PART-A MACHINE AUDIT  |  OK={n_ok}  WARN={n_warn}  FAIL={n_fail}')
    print('=' * 70)
    for lvl, code, msg in RESULTS:
        mark = {'OK': '  ok ', 'WARN': ' WARN', 'FAIL': ' FAIL'}[lvl]
        print(f'[{mark}] {code:20s} {msg}')
    print('-' * 70)
    if n_fail == 0:
        print(f'RESULT: PASS (0 FAIL, {n_warn} WARN — each names its own mechanical '
              f'remedy or is dormant; no WARN requires human adjudication)')
    else:
        print(f'RESULT: FAIL ({n_fail} gate(s) failed)')
    return 0 if n_fail == 0 else 1


# ============================================================================
# v2.53 — release 2026.12.18 R1.3.3 T-6 (GAP-2026-12-08-R1.3.3-PLAN rev 2; owner OD-8): THE LAYER-1 CHECKLIST AS ENGINE
# CODE. Create S4-11 lists 65 items the worker used to check by hand every batch (S4-7 STEP B item 1). Measured on the
# R1.3.1 bench: the hand report printed "PASS — auditor line not present" for ten twin gates whose auditor lines WERE
# present (a name mismatch: absence read as a pass), and skipped --style-profile / --pyq-index. `--layer1-report PATH`
# now writes the checklist from THIS audit run: a TWIN item takes its auditor gate's verdict (the rule is the same rule —
# S4-11 names the twin), an OWN item is computed here from the docx and the sidecar, a SOFT item is owned by the STEP A2
# pre-review, a SESSION item is the worker's own STEP D batch-block line (K-BAL, K-PAT, MANDATE 0, G-MATH-RESIDUE —
# computed in the session, unchanged), a WORKER item is checked by the worker (two short lines kept in the read). A twin
# whose auditor line is absent prints NOT RUN — never a pass, never a stop. Layer-1 FAILs are fixed in the batch exactly
# as before; the auditor's exit code is unchanged (a report, no new stop). C_LAYER1_ENGINE False = no report (v2.52).
# ============================================================================
C_LAYER1_ENGINE = True

LAYER1_ITEMS = (
    ('G-COUNT', 'twin', ('A-COUNT', 'A-SEQ', 'A-STRUCTURE')),
    ('G-RANGE', 'twin', ('A-SECCOUNT',)),
    ('G-SECTIONHDR', 'twin', ('A-SECHDR',)),
    ('G-PREQ1', 'twin', ('A-HEADER',)),
    ('G-ANSWERKEY', 'twin', ('A-ANSKEY',)),
    ('G-FONTCHECK', 'twin', ('A-FONT',)),
    ('G-OPTLABEL', 'own', None),
    ('G-BLANK', 'own', None),
    ('G-BOLD', 'own', None),
    ('G-FRAC', 'twin', ('A-FRAC', 'A-FRAC-SLASH', 'A-FRACASCII')),
    ('G-MATH-RASTER', 'twin', ('A-MATHRASTER',)),
    ('G-MATH-RESIDUE', 'session', 'STEP D line "G-MATH-RESIDUE (no flat math)" — mock_math_residue_check(cumulative docx)'),
    ('G-MATH-TYPESET', 'soft', None),
    ('G-MATH-COMPILE', 'soft', None),
    ('G-FIG-NEED', 'soft', None),
    ('G-KBAL', 'session', 'STEP D line "K-BAL (option spread)"'),
    ('G-KPAT', 'session', 'STEP D line "K-PAT (max run=2)"'),
    ('G-CONT', 'session', 'STEP D line "MANDATE 0 (no chat content)"'),
    ('G-KEY', 'own', None),
    ('G-FIGRECORD', 'twin', ('A-FIGRECORD',)),
    ('G-SELFCOUNT', 'own', None),
    ('G-FIGSEM', 'own', None),
    ('G-FIGTYPE-KIND', 'twin', ('A-FIGTYPE-KIND',)),
    ('G-PROG', 'own', None),
    ('G-DEDUP', 'twin', ('A-DUP',)),
    ('G-CONCEPTDUP', 'own', None),
    ('G-ALLOC', 'own', None),
    ('G-GROUPMANDATE', 'own', None),
    ('G-MINCOUNT', 'own', None),
    ('G-STIMULUS-ORPHAN', 'twin', ('A-STIMORPHAN', 'A-STIMORPHAN-XREF')),
    ('G-QNUM-FIRST', 'twin', ('A-QNFIRST',)),
    ('G-FORMATDUP', 'own', None),
    ('G-BLOCK', 'twin', ('A-BLOCK', 'A-BLOCK-ORDER', 'A-BLOCK-STIMULUS')),
    ('G-CLUSTER', 'twin', ('A-CLUSTER',)),
    ('G-FIGURAL-COMPOSITE', 'twin', ('A-FIGCOMP', 'A-FIGCOMP-LINE')),
    ('G-UNDERLINE', 'twin', ('A-UNDERLINE', 'A-UNDERLINE-FAKE')),
    ('G-OPTREF', 'twin', ('A-OPTREF',)),
    ('G-UNIQUE', 'own', None),
    ('G-ALTGROUP', 'own', None),
    ('G-ALLOC-SUBTOPIC', 'own', None),
    ('G-COUNT-X-UNIQUE', 'own', None),
    ('G-FIGTEXT', 'twin', ('A-FIGTEXT-PROSE', 'A-FIGCOMP', 'A-IMAGES')),
    ('G-MSQ-SET', 'own', None),
    ('G-MSQ-CARD', 'own', None),
    ('G-MSQ-INSTR', 'twin', ('A-MSQ-INSTR',)),
    ('G-NAT-NOOPT', 'twin', ('A-NAT-NOOPT',)),
    ('G-NAT-ANSWER', 'own', None),
    ('G-NAT-GRADE', 'twin', ('A-NAT-GRADE', 'A-NAT')),
    ('G-NAT-INSTR', 'twin', ('A-NAT-INSTR',)),
    ('G-MATCH-TABLE', 'twin', ('A-MATCH-TABLE', 'A-MATCHTABLE')),
    ('G-STEM-SUBPART', 'worker', 'every multi-part stem: ONE bold sub-part per paragraph (add_stem_multipart); no sub-part line '
                                 'opens with a Q-number shape, a bare digit-dot / digit-paren label or this exam\'s option '
                                 'labels; MSQ / NAT instruction stays in the Q.N line; MATCH lists stay real tables (S10-2b)'),
    ('G-OPTDISTINCT', 'twin', ('A-OPTDISTINCT',)),
    ('G-MEDIAREUSE', 'twin', ('A-MEDIAREUSE',)),
    ('G-ENTITYLEAK', 'twin', ('A-ENTITYLEAK',)),
    ('G-STEMLEAK', 'twin', ('A-STEMLEAK',)),
    ('G-STEMFORM', 'twin', ('A-STEMFORM',)),
    ('G-DISTRACTOR', 'twin', ('A-DISTRACTOR',)),
    ('G-CONSIST', 'twin', ('A-CONSIST',)),
    ('G-STEREODECL', 'twin', ('A-STEREODECL',)),
    ('G-ITEMRULE', 'twin', ('A-ITEMRULE',)),
    ('G-SHAPEMIX', 'twin', ('A-SHAPEMIX',)),
    ('G-TEMPLATE', 'twin', ('A-TEMPLATE',)),
    ('G-STYLE', 'advisory', ('A-STYLE',)),
    ('G-PYQ-DIST', 'advisory', ('A-PYQDIST',)),
    ('G-ITEM', 'advisory', ('A-ITEM',)),
)

_L1_STATUS = ('PASS', 'FAIL', 'DORMANT', 'NOT RUN', 'SESSION', 'WORKER', 'SOFT', 'RECORD')


def _l1_short(m, n=110):
    m = ' '.join(str(m or '').split())
    return m if len(m) <= n else m[:n - 1] + '…'


_L1_DORMANT_RE = re.compile(r'^\s*dormant\b|\(dormant\)|\bdormant\s+—', re.I)   # a gate saying it did not apply


def _l1_twin(results, codes):
    """(status, note) of a twin item from the auditor RESULTS of `codes`: FAIL when any FAILs, DORMANT when every line
    says the gate did not apply, PASS otherwise (a WARN quoted — STEP D prints it as Layer 2); NOT RUN when none printed
    a line."""
    rows = [(lvl, c, m) for lvl, c, m in results if c in codes]
    if not rows:
        return 'NOT RUN', f"no {'/'.join(codes)} line in this audit run"
    bad = [r for r in rows if r[0] == 'FAIL']
    if bad:
        return 'FAIL', f'{bad[0][1]}: {_l1_short(bad[0][2])}'
    if all(_L1_DORMANT_RE.search(str(r[2])) for r in rows):
        return 'DORMANT', _l1_short(rows[0][2])
    w = [r for r in rows if r[0] == 'WARN']
    if w:            # the WARN itself is the Layer-2 line STEP D prints verbatim (S12-0 applies there) — quoted here
        return 'PASS', f'auditor WARN {w[0][1]}: {_l1_short(w[0][2])}'
    return 'PASS', _l1_short(rows[0][2])


def _l1_qs(blocks, src):
    """The question numbers of this run (the docx blocks, through --through-q)."""
    tq = src.get('through_q')
    return [b.qnum for b in blocks if tq is None or b.qnum <= int(tq)]


def _l1_bold(blocks, src):
    """G-BOLD (R13): the Q.N stem paragraph's text runs are bold; no option paragraph has a bold text run."""
    bad = []
    oc = src.get('options_count') or 0
    for b in blocks:
        if not b.paras:
            continue
        stem = b.paras[0]
        if any(r.text.strip() and r.bold is not True for r in stem.runs):
            bad.append(f'Q{b.qnum} stem not bold')
            continue
        opt_txt = {full for _t, full, _a in block_option_rows(b, oc)}
        for p in b.paras[1:]:
            if para_text(p) in opt_txt and any(r.text.strip() and r.bold is True for r in p.runs):
                bad.append(f'Q{b.qnum} option bold')
                break
    return ('FAIL', '; '.join(bad[:6])) if bad else ('PASS', f'{len(blocks)} block(s)')


_L1_QN_RE = re.compile(r'^\s*Q\.\s*(\d+)\b')


def _l1_blank(blocks, src, doc=None):
    """G-BLANK (S4-11, PER QUESTION — A-BLANKSEP counts only a paper-wide total): the body item right before every
    Q.N after the first, and the last body item of the paper, is an empty paragraph without an image."""
    if doc is None:
        return 'NOT RUN', 'no document'
    items = list(iter_block_items(doc))
    blank = lambda k, o: k == 'p' and not para_text(o).strip() and not para_images(o)      # noqa: E731
    tq = src.get('through_q')
    bad, nq = [], 0
    for i, (k, o) in enumerate(items):
        m = _L1_QN_RE.match(para_text(o)) if k == 'p' else None
        if not m:
            continue
        q = int(m.group(1))
        if tq is not None and q > int(tq):
            continue
        nq += 1
        if nq > 1 and not (i > 0 and blank(*items[i - 1])):
            bad.append(f'Q{q - 1}')
    if nq and not (items and blank(*items[-1])):
        bad.append('the last question')
    return ('FAIL', 'no blank separator after ' + ', '.join(bad[:8])) if bad else ('PASS', f'{nq} separator(s)')


def _l1_label_shape(full):
    """(open_paren, closer, gap) of one option row's label, read with OPT_LABEL_RE (the ONE label predicate):
    gap None for a bare label, else 1 (one space) or 2 (two or more)."""
    m = OPT_LABEL_RE.match(full or '')
    if not m:
        return None
    core = m.group(0).rstrip()
    rest = (full or '')[len(core):]
    gap = None if not rest.strip() else (2 if rest.startswith('  ') else 1 if rest.startswith(' ') else 0)
    return ('(' in core, core[-1], gap)


def _l1_optlabel(blocks, src, results=None):
    """G-OPTLABEL (S4-11 / S12-NEW-2): the auditor's A-OPTLABEL / A-OPTIONS verdict, AND every option label of the
    paper written ONE way — the same bracket use and closing character, and (text options) the same gap after it.
    Exam-agnostic: the paper's own form is the reference (every label is written by ONE renderer from ONE configured
    format, S10 _option_label; the configured format may come from exam_config, which this auditor does not read)."""
    st, note = _l1_twin(list(RESULTS if results is None else results), ('A-OPTLABEL', 'A-OPTIONS'))
    if st == 'FAIL':
        return st, note
    rows = []
    for b in blocks:
        for _t, full, _a in _option_rows_for(b, src):
            sh = _l1_label_shape(full)
            if sh:
                rows.append((b.qnum, sh))
    if not rows:
        return st, note
    from collections import Counter as _C
    mode_pc = _C((sh[0], sh[1]) for _q, sh in rows).most_common(1)[0][0]
    gaps = [sh[2] for _q, sh in rows if sh[2] is not None]
    mode_gap = _C(gaps).most_common(1)[0][0] if gaps else None
    bad = sorted({q for q, sh in rows if (sh[0], sh[1]) != mode_pc or (sh[2] is not None and sh[2] != mode_gap)},
                 key=int)
    if bad:
        return 'FAIL', f'option label written another way in Q{", Q".join(map(str, bad[:8]))} (paper form ' \
                       f'{"(x)" if mode_pc[0] else "x"}{mode_pc[1] if not mode_pc[0] else ""}' \
                       f'{" + " + str(mode_gap) + " space(s)" if mode_gap else ""})'
    return 'PASS', note if st == 'PASS' else f'{len(rows)} label(s) one form'


def _l1_key(blocks, src):
    """G-KEY: the sidecar answers hold an entry for every question of this run."""
    ans = src.get('answers') if isinstance(src.get('answers'), dict) else {}
    miss = [q for q in _l1_qs(blocks, src) if ans.get(str(q)) in (None, '', [])]
    return ('FAIL', f'no answer-key entry for Q{", Q".join(map(str, miss[:8]))}') if miss else \
        ('PASS', f'{len(_l1_qs(blocks, src))} entr(ies)')


def _l1_cm(blocks, src):
    cm = src.get('concept_map') if isinstance(src.get('concept_map'), dict) else {}
    return [(q, cm.get(str(q))) for q in _l1_qs(blocks, src) if isinstance(cm.get(str(q)), dict)]


def _l1_batch_qs(blocks, src):
    """The question numbers of THIS batch (batch_state batch_plan entry of --batch), else every question of the run."""
    rng = src.get('_bs_batch_range')
    qs = _l1_qs(blocks, src)
    if isinstance(rng, (list, tuple)) and len(rng) == 2:
        try:
            lo, hi = int(rng[0]), int(rng[1])
            return [q for q in qs if lo <= q <= hi]
        except (TypeError, ValueError):
            pass
    return qs


def _l1_selfcount(blocks, src):
    """G-SELFCOUNT (S4-11, v7.1): every question of THIS batch whose slot has a band records quality.author_counts with
    facets / moves / principles / speed_hack / negative. Dormant in ladder mode (S4-7 STEP A v8.0), when the labels are
    not three bands, and for a slot with no band."""
    mode = src.get('_difficulty_mode') or src.get('_bs_difficulty_mode')
    if str(mode or '') == 'ladder':
        return 'DORMANT', "difficulty_mode 'ladder' — no self-count (S4-7 STEP A v8.0)"
    labs = src.get('_bs_difficulty_labels')
    if not (isinstance(labs, list) and len(labs) == 3):
        return 'DORMANT', 'the difficulty labels are not three bands'
    tgt = src.get('_bs_plan_target') if isinstance(src.get('_bs_plan_target'), dict) else {}
    cm = src.get('concept_map') if isinstance(src.get('concept_map'), dict) else {}
    need = ('facets', 'moves', 'principles', 'speed_hack', 'negative')
    qs = [q for q in _l1_batch_qs(blocks, src) if tgt.get(str(q)) and isinstance(cm.get(str(q)), dict)]
    if not qs:
        return 'DORMANT', 'no question of this batch has a band'
    def _ok(e):
        ac = (e.get('quality') or {}).get('author_counts') if isinstance(e.get('quality'), dict) else None
        return isinstance(ac, dict) and all(k in ac for k in need)
    bad = [q for q in qs if not _ok(cm[str(q)])]
    return ('FAIL', f'no author_counts for Q{", Q".join(map(str, bad[:8]))} (a sidecar write, no text change)') if bad \
        else ('PASS', f'{len(qs)} question(s) with a band')


def _l1_figsem(blocks, src):
    """G-FIGSEM (S4-11 v5.59): every rendered figural question carries a VALIDATED semantic object per role —
    paper_pipeline.validate_semantic_object, the validator the renderer uses — a problem object for stem_and_options /
    stem_only, one option object per option for stem_and_options / options_only."""
    sem = src.get('figural_semantic_objects') if isinstance(src.get('figural_semantic_objects'), dict) else {}
    fm = src.get('fig_manifest_sidecar') if isinstance(src.get('fig_manifest_sidecar'), dict) else {}
    fq = fm.get('questions') if isinstance(fm.get('questions'), dict) else {}
    obq = src.get('options_by_q') if isinstance(src.get('options_by_q'), dict) else {}
    try:
        from paper_pipeline import validate_semantic_object as _vso
    except Exception:                                   # noqa: BLE001 — the minimal shape check below
        _vso = None
    rows = [(q, e) for q, e in _l1_cm(blocks, src) if e.get('figure_files')]
    if not rows:
        return 'DORMANT', 'no figure question in this run'
    bad = []
    for q, e in rows:
        objs = sem.get(str(q)) if isinstance(sem.get(str(q)), list) else ((fq.get(str(q)) or {}).get('semantic_objects'))
        if not isinstance(objs, list) or not objs:
            bad.append(f'Q{q} no semantic objects')
            continue
        bad_o = None
        for o in objs:
            try:
                if _vso is not None:
                    _vso(o, f'Q{q}')
                elif not (isinstance(o, dict) and o.get('kind') and o.get('role')
                          and (str(o.get('kind')) not in ('STRUCTURE', 'REACTION') or o.get('canonical'))):
                    raise ValueError('incomplete')
            except Exception as _e:                     # noqa: BLE001
                bad_o = _l1_short(_e, 60)
                break
        if bad_o is not None:
            bad.append(f'Q{q} semantic object incomplete ({bad_o})')
            continue
        roles = [str((o or {}).get('role') or '') for o in objs if isinstance(o, dict)]
        ir = str((fq.get(str(q)) or {}).get('image_role') or e.get('image_role') or '')
        try:
            oc = int(obq.get(str(q), src.get('options_count') or 4))
        except (TypeError, ValueError):
            oc = 4
        if ir in ('stem_and_options', 'stem_only') and not any(r.startswith('problem') for r in roles):
            bad.append(f'Q{q} no problem object')
        elif ir in ('stem_and_options', 'options_only') and sum(1 for r in roles if r.startswith('option:')) < oc:
            bad.append(f'Q{q} fewer option objects than options')
    return ('FAIL', '; '.join(bad[:6])) if bad else ('PASS', f'{len(rows)} figure question(s)')


def _l1_prog(blocks, src):
    """G-PROG: DORMANT with no passage question; with one it is the worker's (progress.json lives in the session)."""
    if not (src.get('passage_linked') or set()):
        return 'DORMANT', 'no PASSAGE questions'
    return 'WORKER', 'progress.json written for this batch\'s PASSAGE questions (S4-8)'


def _l1_scen(blocks, src):
    dup, seen = [], {}
    for q, e in _l1_cm(blocks, src):
        k = str(e.get('scenario_key') or '').strip().lower()
        if not k:
            continue
        if k in seen:
            dup.append(f'Q{seen[k]}/Q{q}')
        else:
            seen[k] = q
    return dup, len(seen)


def _l1_conceptdup(blocks, src):
    """G-CONCEPTDUP (DOUBT-3 RULE B): no scenario_key twice in this paper."""
    dup, n = _l1_scen(blocks, src)
    if not n and not dup:
        return 'DORMANT', 'no scenario_key recorded'
    return ('FAIL', f'scenario_key repeated: {", ".join(dup[:6])}') if dup else ('PASS', f'{n} distinct scenario_key(s)')


def _l1_planned_ids(blocks, src):
    """subtopic ids of the paper: the generated questions' ids, plus the plan's ids for questions not yet written."""
    ids = {}
    got = {str(q) for q, _e in _l1_cm(blocks, src)}
    for q, e in _l1_cm(blocks, src):
        sid = e.get('subtopic_id')
        if sid:
            ids[sid] = ids.get(sid, 0) + 1
    plan = src.get('subtopic_by_qnum') if isinstance(src.get('subtopic_by_qnum'), dict) else {}
    for q, sid in plan.items():
        if str(q) not in got and sid:
            ids[sid] = ids.get(sid, 0) + 1
    return ids


def _l1_manifest(src):
    m = src.get('manifest') if isinstance(src.get('manifest'), dict) else {}
    return m


def _l1_altgroup(blocks, src):
    """G-ALTGROUP (S3-17 CHECK 2): no alternation group has two members in this paper (written + planned)."""
    groups = _l1_manifest(src).get('alternation_groups') or {}
    if not isinstance(groups, dict) or not groups:
        return 'DORMANT', 'no alternation groups'
    ids = _l1_planned_ids(blocks, src)
    bad = [g for g, mem in groups.items() if sum(1 for m in (mem or []) if ids.get(m)) > 1]
    return ('FAIL', f'alternation group(s) with 2+ members: {", ".join(map(str, bad[:6]))}') if bad else \
        ('PASS', f'{len(groups)} group(s)')


def _l1_groupmandate(blocks, src):
    """G-GROUPMANDATE (S3-17 CHECK 3): every mandatory group has >= its min members (written + planned)."""
    groups = _l1_manifest(src).get('mandatory_groups') or {}
    if not isinstance(groups, dict) or not groups:
        return 'DORMANT', 'no mandatory_groups declared'
    ids = _l1_planned_ids(blocks, src)
    bad = []
    for g, spec in groups.items():
        spec = spec if isinstance(spec, dict) else {}
        have = sum(1 for m in (spec.get('members') or []) if ids.get(m))
        if have < int(spec.get('min', 1) or 1):
            bad.append(f"{g} {have}/{spec.get('min', 1)}")
    return ('FAIL', f'group(s) short: {", ".join(bad[:6])}') if bad else ('PASS', f'{len(groups)} group(s)')


def _l1_mincount(blocks, src):
    """G-MINCOUNT (S3-17 CHECK 4): every min_counts id has >= k questions (written + planned)."""
    mc = _l1_manifest(src).get('min_counts') or {}
    if not isinstance(mc, dict) or not mc:
        return 'DORMANT', 'no min_counts declared'
    ids = _l1_planned_ids(blocks, src)
    bad = [f'{m} {ids.get(m, 0)}/{k}' for m, k in mc.items() if ids.get(m, 0) < int(k or 0)]
    return ('FAIL', f'below min count: {", ".join(bad[:6])}') if bad else ('PASS', f'{len(mc)} id(s)')


def _l1_formatdup(blocks, src):
    """G-FORMATDUP (RULE C): no two CLASS-2/3 questions of one CONCEPT_GROUP (absent: the subtopic_id, S3-12b §7.3) share a
    presentation_key (stem_format_variant | distractor_strategy); a CONCEPT_GROUP with >= 3 such questions shows >= 2
    stem formats."""
    def _cls(e):
        return re.sub(r'[^A-Z0-9]', '', str(e.get('subtopic_class') or '').upper())
    rows = [(q, e) for q, e in _l1_cm(blocks, src) if _cls(e) in ('CLASS2', 'CLASS3')]
    if not rows:
        return 'DORMANT', 'no CLASS-2/3 questions'
    by = {}
    for q, e in rows:
        by.setdefault(str(e.get('concept_group') or e.get('subtopic_id') or ''), []).append((q, e))
    bad = []
    for cg, mem in by.items():
        keys = {}
        for q, e in mem:
            pk = e.get('presentation_key') or f"{e.get('stem_format_variant')}|{e.get('distractor_strategy')}"
            if pk in keys:
                bad.append(f'Q{keys[pk]}/Q{q} same presentation_key ({cg})')
            keys.setdefault(pk, q)
        if len(mem) >= 3 and len({str(e.get('stem_format_variant')) for _q, e in mem}) < 2:
            bad.append(f'{cg}: {len(mem)} questions, one stem format')
    return ('FAIL', '; '.join(bad[:6])) if bad else ('PASS', f'{len(rows)} CLASS-2/3 question(s)')


def _l1_unique(blocks, src):
    """G-UNIQUE (CHECK 3, recorded part): every question's sidecar entry records answer_verified True. Whether the
    answer is the one defensible answer is CHECK 3's own (S7), and the reviewers' — not re-judged here."""
    rows = _l1_cm(blocks, src)
    if not rows:
        return 'DORMANT', 'no sidecar entries'
    bad = [q for q, e in rows if e.get('answer_verified') is not True]
    return ('FAIL', f'answer_verified not true for Q{", Q".join(map(str, bad[:8]))}') if bad else \
        ('PASS', f'{len(rows)} question(s) verified')


def _l1_alloc(blocks, src, results=None, whole=False):
    """G-ALLOC / G-ALLOC-SUBTOPIC (DOUBT-3 RULE A) against the placement plan (batch_state subtopic_by_qnum — built from
    the blueprint allocation at S3-12b, updated by R5 / sibling reassignments): every subtopic has EXACTLY as many
    written questions as the plan gives it among the question numbers written so far — never short, never over
    (G-ALLOC, "so far"); whole=True, once the paper is written, also the whole plan (G-ALLOC-SUBTOPIC). Without a plan:
    the auditor's A-ALLOC verdict (dormant in partial mode)."""
    plan = src.get('subtopic_by_qnum') if isinstance(src.get('subtopic_by_qnum'), dict) else {}
    if not plan:
        return _l1_twin(list(RESULTS if results is None else results), ('A-ALLOC',))
    rows = _l1_cm(blocks, src)
    if not rows:
        return 'DORMANT', 'no sidecar entries'
    from collections import Counter as _C
    written = {str(q) for q in _l1_qs(blocks, src)}
    got = _C(str(e.get('subtopic_id')) for _q, e in rows)
    want = _C(str(v) for k, v in plan.items() if v and str(k) in written)
    if whole and len(rows) >= len([v for v in plan.values() if v]):
        want = _C(str(v) for v in plan.values() if v)
    if got != want:
        off = [f'{k} {got.get(k, 0)}/{want.get(k, 0)}' for k in sorted(set(got) | set(want)) if got.get(k, 0) != want.get(k, 0)]
        return 'FAIL', 'per-subtopic count differs from the placement plan (written/planned): ' + '; '.join(off[:6])
    return 'PASS', f'{len(rows)} question(s); every subtopic count equals the plan' + (
        ' (whole paper)' if whole and len(rows) >= len([v for v in plan.values() if v]) else ' so far')

def _l1_countxunique(blocks, src, results):
    """G-COUNT-X-UNIQUE (DOUBT-3): RULE A (G-ALLOC-SUBTOPIC) and RULE B (no repeated scenario_key) together."""
    st_a, note_a = _l1_alloc(blocks, src, results, whole=True)
    dup, _n = _l1_scen(blocks, src)
    if st_a == 'FAIL' or dup:
        return 'FAIL', '; '.join(x for x in ((note_a if st_a == 'FAIL' else ''),
                                            (f'scenario_key repeated: {", ".join(dup[:4])}' if dup else '')) if x)
    if st_a == 'NOT RUN':
        return 'NOT RUN', note_a
    return 'PASS', 'RULE A and RULE B hold'


def _l1_msq(blocks, src, card=False):
    """G-MSQ-SET / G-MSQ-CARD (§12 S12-NEW-18 / 19), for questions whose concept_map answer_cardinality is 'multi';
    dormant when multi_present is false. SET: S = answers[q] as a set; FAIL when empty, not within 1..n (n = the
    question's option count), |S| == n, or an "All of the above" option under multi without msq_allow_aota. CARD (only
    msq_k_mode 'fixed'): |S| == msq_k."""
    if not src.get('multi_present'):
        return 'DORMANT', 'no MSQ questions (multi_present false)'
    if card and str(src.get('msq_k_mode') or '') != 'fixed':
        return 'DORMANT', 'MSQ k not fixed'
    obq = src.get('options_by_q') if isinstance(src.get('options_by_q'), dict) else {}
    ans = src.get('answers') if isinstance(src.get('answers'), dict) else {}
    blk = {b.qnum: b for b in blocks}
    bad, n_q = [], 0
    for q, e in _l1_cm(blocks, src):
        if str(e.get('answer_cardinality', e.get('answer_mode')) or '') != 'multi':
            continue
        n_q += 1
        k = ans.get(str(q))
        raw = k if isinstance(k, (list, tuple, set)) else ([] if k in (None, '') else re.split(r'[\s,;]+', str(k)))
        try:
            s = {int(str(x).strip()) for x in raw if str(x).strip()}
        except (TypeError, ValueError):
            s = None
        try:
            n = int(obq.get(str(q), src.get('options_count') or 4))
        except (TypeError, ValueError):
            n = 4
        if card:
            if s is None or len(s) != int(src.get('msq_k') or 0):
                bad.append(f'Q{q} |S|={len(s) if s is not None else "?"}, expected msq_k={src.get("msq_k")}')
            continue
        if not s:
            bad.append(f'Q{q} key empty or unreadable ({k!r})')
        elif any(x < 1 or x > n for x in s):
            bad.append(f'Q{q} key {sorted(s)} outside 1..{n}')
        elif len(s) == n:
            bad.append(f'Q{q} every option correct')
        elif not src.get('msq_allow_aota') and q in blk and any(
                re.search(r'all\s+of\s+the\s+above', str(a), re.I) for _t, _f, a in _option_rows_for(blk[q], src)):
            bad.append(f'Q{q} "All of the above" under multi (R-MSQ-ESCAPE)')
    if not n_q:
        return 'DORMANT', 'no MSQ questions in this run'
    return ('FAIL', '; '.join(bad[:6])) if bad else ('PASS', f'{n_q} MSQ question(s)')


def _l1_natanswer(blocks, src):
    """G-NAT-ANSWER (§12 S12-NEW-22), for questions whose concept_map answer_type is 'numerical'; dormant when
    nat_present is false. FAIL when (a) no value is recorded, (b) it is non-numeric, (c) nat_answer_type is 'integer' and
    it is not integral, (d) a ca_range is present but not exactly (lo, hi) numbers with lo <= hi."""
    if not src.get('nat_present'):
        return 'DORMANT', 'no NAT questions (nat_present false)'
    ans = src.get('answers') if isinstance(src.get('answers'), dict) else {}
    integer = str(src.get('nat_answer_type') or 'real').lower() == 'integer'
    bad, n = [], 0
    for q, e in _l1_cm(blocks, src):
        if str(e.get('answer_type') or '') != 'numerical':
            continue
        n += 1
        v = ans.get(str(q))
        if v is None:
            bad.append(f'Q{q} no value recorded')
            continue
        try:
            fv = float(str(v).strip())
            if fv != fv or fv in (float('inf'), float('-inf')):
                raise ValueError
        except (TypeError, ValueError):
            bad.append(f'Q{q} value {v!r} non-numeric')
            continue
        if integer and fv != int(fv):
            bad.append(f'Q{q} value {v!r} not integral (nat_answer_type integer)')
        if 'ca_range' in e and e.get('ca_range') is not None:
            cr = e.get('ca_range')
            try:
                ok = (isinstance(cr, (list, tuple)) and len(cr) == 2 and float(cr[0]) <= float(cr[1]))
            except (TypeError, ValueError):
                ok = False
            if not ok:
                bad.append(f'Q{q} ca_range {cr!r}')
    if not n:
        return 'DORMANT', 'no NAT questions in this run'
    return ('FAIL', '; '.join(bad[:6])) if bad else ('PASS', f'{n} NAT question(s)')


def _l1_soft(gate, blocks, src):
    """The three SOFT items (v8.6 / v8.8): the STEP A2 pre-review sends them back and discloses; never a batch FAIL."""
    if gate == 'G-MATH-TYPESET':
        mt = src.get('math_typeset') if isinstance(src.get('math_typeset'), dict) else {}
        modes = [str((v or {}).get('mode')) for v in (mt.get('subjects') or {}).values() if isinstance(v, dict)]
        if not modes or all(m == 'off' for m in modes):
            return 'DORMANT', 'math_typeset off for every subject'
        return 'SOFT', 'STEP A2 pre-review (bc.qg_item_gates) — sent back, then disclosed AMBER'
    if gate == 'G-FIG-NEED':
        rows = [e for _q, e in _l1_cm(blocks, src) if e.get('figure_files')]
        if not rows or all(e.get('organic') is True or 'chem' in str(e.get('subject') or '').lower() for e in rows):
            return 'DORMANT', 'no non-chemistry problem figure'
        return 'SOFT', 'STEP A2 pre-review (bc.qg_item_gates) — sent back, then disclosed AMBER'
    return 'SOFT', 'STEP A2 pre-review (bc.qg_item_gates) — never blocking'


_L1_OWN = {
    'G-BOLD': _l1_bold, 'G-KEY': _l1_key, 'G-SELFCOUNT': _l1_selfcount, 'G-FIGSEM': _l1_figsem, 'G-PROG': _l1_prog,
    'G-CONCEPTDUP': _l1_conceptdup, 'G-GROUPMANDATE': _l1_groupmandate, 'G-MINCOUNT': _l1_mincount,
    'G-FORMATDUP': _l1_formatdup, 'G-UNIQUE': _l1_unique, 'G-ALTGROUP': _l1_altgroup,
    'G-MSQ-SET': lambda b, s: _l1_msq(b, s, False), 'G-MSQ-CARD': lambda b, s: _l1_msq(b, s, True),
    'G-NAT-ANSWER': _l1_natanswer,
}


def layer1_checklist(blocks, src, results=None, doc=None):
    """v2.53 T-6 — [(status, gate, note)] for every LAYER1_ITEMS entry, in S4-11 order. Never raises: an item whose
    own check raises reports NOT RUN with the error (never a pass, never a stop)."""
    res = list(RESULTS if results is None else results)
    out = []
    for gate, kind, arg in LAYER1_ITEMS:
        try:
            if kind == 'twin':
                st, note = _l1_twin(res, arg)
            elif kind == 'advisory':
                st, note = _l1_twin(res, arg)
                st = 'RECORD' if st == 'FAIL' else st
            elif kind == 'session':
                st, note = 'SESSION', arg
            elif kind == 'worker':
                st, note = 'WORKER', arg
            elif kind == 'soft':
                st, note = _l1_soft(gate, blocks, src)
            elif gate == 'G-COUNT-X-UNIQUE':
                st, note = _l1_countxunique(blocks, src, res)
            elif gate == 'G-BLANK':
                st, note = _l1_blank(blocks, src, doc)
            elif gate == 'G-OPTLABEL':
                st, note = _l1_optlabel(blocks, src, res)
            elif gate in ('G-ALLOC', 'G-ALLOC-SUBTOPIC'):
                st, note = _l1_alloc(blocks, src, res, whole=(gate == 'G-ALLOC-SUBTOPIC'))
            else:
                st, note = _L1_OWN[gate](blocks, src)
        except Exception as _e:                         # noqa: BLE001
            st, note = 'NOT RUN', f'check raised {type(_e).__name__}: {_l1_short(_e, 80)}'
        out.append((st, gate, note))
    return out


def layer1_report_text(rows, results=None, title=''):
    """The gate report file: the checklist lines, the count line, then the auditor's own lines (Layer 2)."""
    res = list(RESULTS if results is None else results)
    lines = [f'LAYER 1 GATE CHECKLIST{(" — " + title) if title else ""} (engine: audit_canonical v2.53, S4-11)']
    lines += [f'[{st:<7s}] {g:<20s} {n}' for st, g, n in rows]
    lines.append(f'{len(rows)} G-* items — FAIL {sum(1 for r in rows if r[0] == "FAIL")}, NOT RUN '
                 f'{sum(1 for r in rows if r[0] == "NOT RUN")}, worker lines {sum(1 for r in rows if r[0] == "WORKER")}')
    lines += ['', '=== LAYER 2 AUDIT STDOUT ===']
    n_fail = sum(1 for lvl, _, _ in res if lvl == 'FAIL')
    n_warn = sum(1 for lvl, _, _ in res if lvl == 'WARN')
    n_ok = sum(1 for lvl, _, _ in res if lvl == 'OK')
    lines += ['=' * 70, f'PART-A MACHINE AUDIT  |  OK={n_ok}  WARN={n_warn}  FAIL={n_fail}', '=' * 70]
    for lvl, code, msg in res:
        mark = {'OK': '  ok ', 'WARN': ' WARN', 'FAIL': ' FAIL'}.get(lvl, lvl)
        lines.append(f'[{mark}] {code:20s} {msg}')
    return '\n'.join(lines) + '\n'


def write_layer1_report(path, blocks, src, title='', doc=None):
    """--layer1-report PATH: write the gate report file and print the Layer-1 summary (the count and every line that is
    not PASS / DORMANT). Returns the rows. Never raises; never changes the audit's exit code."""
    try:
        rows = layer1_checklist(blocks, src, doc=doc)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(layer1_report_text(rows, title=title))
        print(f'LAYER 1: {len(rows)} gates checked — {sum(1 for r in rows if r[0] == "FAIL")} FAIL; full list: {path}; '
              f'append the two S4-11 worker lines')
        for st, g, n in rows:
            if st not in ('PASS', 'DORMANT'):
                print(f'  [{st}] {g} — {n}')
        return rows
    except Exception as _e:                             # noqa: BLE001
        print(f'LAYER 1: report not written ({type(_e).__name__}: {_e}) — Layer 1 engine failed; run the S4-11 checklist by hand '
              f'(python3 bootstrap.py --show-section S4-11). Never a stop.')
        return []


# ============================================================================
# SELF-TEST  (builds tiny docx fixtures; asserts each gate catches + passes)
# ============================================================================
def _mini_doc(tmp, build):
    from docx import Document as D
    d = D()
    build(d)
    p = os.path.join(tmp, 'x.docx')
    d.save(p)
    return p

def _src_stub(tq=2, oc=4, lang='english', sections=None, omml=False):
    return {'total_questions': tq, 'sections': sections or
            [{'name': 'S1', 'q_range': [1, tq], 'total_qs': tq}],
            'options_count': oc, 'opt_label_fmt': '1/2/3/4', 'font_family': 'Calibri',
            'language': lang, 'omml_required_present': omml, 'rules_txt': '',
            'registry': {}, 'manifest': {}, 'blueprint': {},
            'passage_linked': set(), 'cloze_linked': set(), 'figural_qs': set(),
            '_mockN': 1}

def _add_q(d, n, opts=('Alpha', 'Beta', 'Gamma', 'Delta'), qn_first=True, stem='Solve.'):
    if qn_first:
        d.add_paragraph(f'Q.{n}  {stem}')
    else:
        d.add_paragraph(stem)               # stimulus-first (defect)
        d.add_paragraph(f'Q.{n}  {stem}')
    for i, o in enumerate(opts, 1):
        d.add_paragraph(f'{i}.  {o}')
    d.add_paragraph('')

# ── v2.21.9 — HOISTED TO MODULE SCOPE. The CLEAN-SHAPE MATRIX (fixture 5g)
# runs BEFORE the figure fixtures that used to own this helper, and a second
# copy would be drift by construction (S5-2 "one structural question, one
# answer"). Behaviour is byte-identical; every existing caller resolves it
# globally.
def _png_bytes(w=8, h=8):
    """A minimal, valid RGB PNG. stdlib only — the self-test must never
    require matplotlib or PIL to prove that images are attached."""
    raw = b''.join(b'\x00' + b'\xff\x00\x00' * w for _ in range(h))
    def _ck(t, d):
        c = t + d
        return (struct.pack('>I', len(d)) + c
                + struct.pack('>I', zlib.crc32(c) & 0xffffffff))
    return (b'\x89PNG\r\n\x1a\n'
            + _ck(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + _ck(b'IDAT', zlib.compress(raw))
            + _ck(b'IEND', b''))


def self_test():
    # v2.18 (GAP-2026-08-25-BLUEPRINT-PHASE1 DEF-06 / C8) — NEVER SHED FIXTURES SILENTLY.
    # Checks 8 and 9 (A-QINDEX) delegate to blueprint_core and degrade to WARN when
    # it is not importable. That is correct for an AUDIT. For the SELF-TEST it is
    # not: the fixtures asserting those verdicts fail (253/255) and the run looks
    # like a genuine gate failure. It is environmental — a copy of this file in an
    # outputs directory has no engine beside it (v2.12.1, by design). Probe first
    # and refuse to run a degraded self-test at all.
    try:
        import blueprint_core as _probe_bc  # noqa: F401
    except ImportError:
        print('SELF-TEST: ABORT — blueprint_core not importable; self-test invalid in '
              'this context. Run it inside the verified clone: '
              'cd /tmp/fw && python3 audit_canonical.py --self-test '
              '(Framework_Blueprint §8-5 Step 8A). Nothing was tested.')
        return 2
    passed = 0; total = 0; fails = []
    tmp = tempfile.mkdtemp()
    def check(name, cond):
        nonlocal passed, total
        total += 1
        if cond: passed += 1
        else: fails.append(name)

    # 1. clean paper passes structure/options/qnfirst
    def b_clean(d):
        _add_q(d, 1); _add_q(d, 2)
    p = _mini_doc(tmp, b_clean)
    _reset(); doc = Document(p); _t, blocks = parse_blocks(doc)
    src = _src_stub()
    gate_structure(blocks, src); gate_options(blocks, src); gate_qnfirst(blocks)
    check('clean-no-fail', not any(l == 'FAIL' for l, _, _ in RESULTS))

    # 2. A-COUNT catches wrong count
    _reset(); gate_structure(blocks, _src_stub(tq=5))
    check('A-COUNT-catch', any(c == 'A-COUNT' and l == 'FAIL' for l, c, _ in RESULTS))

    # 3. A-OPTN catches 3 options
    def b_3opt(d): _add_q(d, 1, opts=('A', 'B', 'C'))
    p = _mini_doc(tmp, b_3opt); _reset()
    _t, bl = parse_blocks(Document(p)); gate_options(bl, _src_stub(tq=1))
    check('A-OPTN-catch', any(c == 'A-OPTN' and l == 'FAIL' for l, c, _ in RESULTS))

    # 3b. v2.14 F4 — A-OPTN without --registry on a NAT-shaped Q: still FAIL
    #     (ND6, never silent), but the verdict names the missing contract and the
    #     re-sweep invocation; WITH the contract the same Q passes; a genuinely
    #     short MCQ keeps the plain 'wrong count' wording.
    def b_nat_q(d): _add_q(d, 1, opts=())
    p = _mini_doc(tmp, b_nat_q); _reset()
    _t, bl = parse_blocks(Document(p)); gate_options(bl, _src_stub(tq=1))
    _r = [(l, m) for l, c, m in RESULTS if c == 'A-OPTN']
    check('A-OPTN-no-contract-still-fails', _r and _r[0][0] == 'FAIL')
    check('A-OPTN-no-contract-names-registry',
          _r and 'NOT ASSESSABLE' in _r[0][1] and '--registry' in _r[0][1]
          and 'NAT shape' in _r[0][1])
    _reset(); _sc = _src_stub(tq=1); _sc['options_by_q'] = {'1': 0}
    gate_options(bl, _sc)
    check('A-OPTN-with-contract-passes',
          any(c == 'A-OPTN' and l == 'OK' for l, c, _ in RESULTS))
    _reset(); _t, bl3 = parse_blocks(Document(_mini_doc(tmp, b_3opt)))
    gate_options(bl3, _src_stub(tq=1))
    check('A-OPTN-short-mcq-keeps-plain-wording',
          any(c == 'A-OPTN' and l == 'FAIL' and 'wrong count' in m
              and 'NOT ASSESSABLE' not in m for l, c, m in RESULTS))

    # 4. A-OPTUNIQUE catches duplicate options
    def b_dupopt(d): _add_q(d, 1, opts=('Same', 'Same', 'B', 'C'))
    p = _mini_doc(tmp, b_dupopt); _reset()
    _t, bl = parse_blocks(Document(p)); gate_options(bl, _src_stub(tq=1))
    check('A-OPTUNIQUE-catch', any(c == 'A-OPTUNIQUE' and l == 'FAIL' for l, c, _ in RESULTS))

    # 4a-4e. v2.21.3 — A-OPTLABEL / A-OPTORDER MUTATION CLOSURE.
    #     audit_mutation.py showed `bad_lab.append(...)` and `bad_ord.append(...)`
    #     could BOTH be deleted outright with all 115 fixtures still green: the two
    #     gates that police option labelling on EVERY question of EVERY paper in the
    #     estate had no fixture that could detect them going silent. Only A-OPTN and
    #     A-OPTUNIQUE were covered. Each fixture below KILLS its mutant.
    def _b_labels(labels, texts=None):
        """Block whose option labels are exactly `labels`."""
        def _f(d):
            d.add_paragraph('Q.1  Solve.')
            tx = texts or [f'Option {i}' for i in range(1, len(labels) + 1)]
            for lb, t in zip(labels, tx):
                d.add_paragraph(f'{lb}.  {t}')
        return _f
    def _opt_verdict(labels, fmt='1/2/3/4', oc=4):
        _p = _mini_doc(tmp, _b_labels(labels))
        _t, _bl = parse_blocks(Document(_p))
        _s = _src_stub(tq=1); _s['options_count'] = oc; _s['opt_label_fmt'] = fmt
        _reset(); gate_options(_bl, _s)
        _r = {c: l for l, c, m in RESULTS}
        return _r.get('A-OPTLABEL'), _r.get('A-OPTORDER')

    # 4a — MIXED LABEL FAMILY is an A-OPTLABEL finding (kills the bad_lab mutant).
    check('A-OPTLABEL-mixed-family-is-a-finding',
          _opt_verdict(['1', '2', 'C', '4'])[0] == 'FAIL')

    # 4b — WHOLE-SET FAMILY MISMATCH against the configured format is a finding.
    #      Exam declares numeric labels; the paper ships alpha.
    check('A-OPTLABEL-family-mismatch-vs-format-is-a-finding',
          _opt_verdict(['a', 'b', 'c', 'd'])[0] == 'FAIL')

    # 4c — OUT-OF-ORDER labels are an A-OPTORDER finding (kills the bad_ord mutant).
    check('A-OPTORDER-out-of-order-is-a-finding',
          _opt_verdict(['1', '2', '4', '3'])[1] == 'FAIL')

    # 4d — v2.21.3 ANCHOR LOCK. Labels 2,3,4,5 are CONSECUTIVE but do not start at 1.
    #      The pre-v2.21.3 check was `range(idxs[0], idxs[0]+oc)`, which accepted any
    #      consecutive run, so this paper certified CLEAN while contradicting this
    #      gate's own S5-2 row ("options appear in document order 1..OPTIONS_COUNT").
    #      It is not cosmetic: A-KINT derives the key as an int in 1..OPTIONS_COUNT,
    #      so on such a paper key "option 1" refers to an option that DOES NOT EXIST
    #      and every later key points one place off — every answer for that question
    #      is wrong on the delivered paper.
    check('A-OPTORDER-must-anchor-at-1-not-merely-consecutive',
          _opt_verdict(['2', '3', '4', '5'])[1] == 'FAIL')

    # 4e — GUARD (canonical sets must stay clean in ALL THREE families, so the
    #      anchor fix cannot be "achieved" by making the gate reject everything).
    check('A-OPTORDER-canonical-sets-clean-all-families',
          all(_opt_verdict(_lb, _fm) == ('OK', 'OK') for _lb, _fm in (
              (['1', '2', '3', '4'], '1/2/3/4'),
              (['a', 'b', 'c', 'd'], 'a/b/c/d'),
              (['i', 'ii', 'iii', 'iv'], 'i/ii/iii/iv'))))

    # 6a. v2.21.6 — A-SECCOUNT MUTATION CLOSURE. The gate that proves each section
    #     actually contains the number of questions its q_range declares had NO
    #     fixture: its finding could be deleted with every test still green. Both
    #     halves asserted (matching counts stay clean) so it cannot be "achieved"
    #     by making the gate fire always.
    def _b_three_q(d):
        for _n in (1, 2, 3):
            _add_q(d, _n)
    _p6a = _mini_doc(tmp, _b_three_q)
    _t, _bl6a = parse_blocks(Document(_p6a))
    _s6a = _src_stub(tq=3)
    _s6a['sections'] = [{'name': 'S1', 'q_range': (1, 3), 'total_qs': 3}]
    _reset(); gate_seccount(_bl6a, _s6a)
    _sc_clean = any(c == 'A-SECCOUNT' and l == 'OK' for l, c, m in RESULTS)
    _s6b = _src_stub(tq=3)
    _s6b['sections'] = [{'name': 'S1', 'q_range': (1, 3), 'total_qs': 5}]
    _reset(); gate_seccount(_bl6a, _s6b)
    _sc_catch = any(c == 'A-SECCOUNT' and l == 'FAIL' and 'S1:3/5' in m
                    for l, c, m in RESULTS)
    check('SECCOUNT-section-count-mismatch-is-a-finding', _sc_clean and _sc_catch)

    # 5a-5c. v2.21.7 — SEC-1 / SEC-2: THE LAST TWO OPT_RE CONSUMERS.
    #     GAP-2026-08-02 moved A-DOSSIER onto the option gates' predicate but left
    #     gate_qnfirst and gate_optref on OPT_RE, which cannot see a BARE-LABEL
    #     image option. Both are now on _label_paras()/OPT_LABEL_RE and OPT_RE
    #     itself is retired, so the divergence is structurally impossible.
    def _b_orphan(figural):
        def _f(d):
            d.add_paragraph('Q.1  Select the figure.' if figural else 'Q.1  Solve.')
            for _i in range(1, 5):
                d.add_paragraph(f'{_i}.' if figural else f'{_i}.  Opt {_i}')
            d.add_paragraph(' '.join(['word'] * 60))      # ORPHANED lead-in
            d.add_paragraph('Q.2  Solve.')
            for _i in range(1, 5):
                d.add_paragraph(f'{_i}.  Opt {_i}')
        return _f
    def _qn_fail(build):
        _p = _mini_doc(tmp, build)
        _t, _bl = parse_blocks(Document(_p))
        _reset(); gate_qnfirst(_bl)
        return any(c == 'A-QNFIRST' and l == 'FAIL' for l, c, m in RESULTS)

    # 5a — SEC-1 PARITY LOCK. The SAME orphaned lead-in must be caught after a
    #      FIGURAL block and after a TEXT block. Under OPT_RE the figural anchor
    #      never matched, last_opt stayed -1, and the `continue` skipped the whole
    #      check while the gate still printed ok — 25 of 60 blocks unchecked on a
    #      real paper. Both halves asserted so the fix cannot be "achieved" by
    #      making the gate fire always.
    check('QNFIRST-figural-and-text-blocks-at-parity',
          _qn_fail(_b_orphan(True)) and _qn_fail(_b_orphan(False)))

    # 5b — GUARD: a CLEAN figural block (blank separator, no orphan) stays OK.
    def _b_fig_clean(d):
        d.add_paragraph('Q.1  Select the figure.')
        for _i in range(1, 5):
            d.add_paragraph(f'{_i}.')
        d.add_paragraph('')
        d.add_paragraph('Q.2  Solve.')
        for _i in range(1, 5):
            d.add_paragraph(f'{_i}.  Opt {_i}')
    check('QNFIRST-clean-figural-block-stays-clean',
          not _qn_fail(_b_fig_clean))

    # 5d-5f. v2.21.9 — GAP-2026-08-02-QNFIRST-IMAGE-OPTION.
    #     FIXTURE 5b ABOVE MODELLED THE LABELS AND NOT THE PICTURES. Its "clean
    #     figural block" renders four BARE LABELS AND NO IMAGES — a shape v2.21.4
    #     declares a FINDING in its own right ("a REGISTRY-DECLARED figural Q
    #     rendering ZERO images is a finding"). So the guard that was supposed to
    #     prove a conformant figural block stays clean never once built the shape
    #     R-FIGURAL actually mandates, and v2.21.7's anchor move shipped a false
    #     POSITIVE on every stem_and_options figural paper in the estate while the
    #     self-test reported 142/142. EIGHTH hollow-branch occurrence.
    #     Measured on the real reproduction: A-QNFIRST FAIL "stimulus orphaned
    #     before Q.<n>" on a block A-FIGCOMP / A-OPTN / A-OPTUNIQUE / A-DOSSIER all
    #     pass. It is a FAIL, so exit is non-zero and MANDATE D refuses to certify
    #     — and A-QNFIRST is catalogued CP-fixable, so Phase 1 calls CP-QNFIRST on
    #     a block with nothing to re-emit: an unfixable false failure inside a
    #     repair loop.
    def _b_fig_real(trailer=None):
        """The MANDATED stem_and_options shape (R-FIGURAL / G-FIGURAL-COMPOSITE):
        problem image, then one BARE label + its OWN picture per option."""
        def _f(d):
            d.add_paragraph('Q.1  Select the figure.')
            _p = d.add_paragraph()
            _p.add_run().add_picture(io.BytesIO(_png_bytes()), width=Inches(2.0))
            for _i in range(1, 5):
                d.add_paragraph(f'{_i}.')
                _op = d.add_paragraph()
                _op.add_run().add_picture(io.BytesIO(_png_bytes()), width=Inches(1.0))
            if trailer:
                trailer(d)
            d.add_paragraph('')
            _add_q(d, 2)
        return _f
    def _tr_img(d):
        d.add_paragraph().add_run().add_picture(io.BytesIO(_png_bytes()), width=Inches(2.0))
    def _tr_tbl(d):
        d.add_table(rows=2, cols=2)
    def _tr_txt(d):
        d.add_paragraph(' '.join(['word'] * 60))

    # 5d — THE FIX. A conformant figural block MUST stay clean. The final option's
    #      OWN picture necessarily follows the last option LABEL; treating it as an
    #      orphaned stimulus fails the paper for obeying the producer contract.
    #      MUTATION-VERIFIED: measures False on the v2.21.8 build.
    check('QNFIRST-mandated-figural-option-images-are-not-orphans',
          not _qn_fail(_b_fig_real()))

    # 5e — THE FIX IS NOT "SKIP FIGURAL BLOCKS". A genuine orphan AFTER the last
    #      option's image must STILL fire, in all three of its forms. Without this,
    #      5d could be "achieved" by exempting image-bearing blocks outright, which
    #      would restore the very false NEGATIVE v2.21.7 existed to close.
    check('QNFIRST-genuine-orphan-after-figural-options-still-caught',
          _qn_fail(_b_fig_real(_tr_img))
          and _qn_fail(_b_fig_real(_tr_tbl))
          and _qn_fail(_b_fig_real(_tr_txt)))

    # 5f — RENDER PARITY. The SAME logical block, rendered with IMAGE options and
    #      with TEXT options, must reach the SAME verdict — clean when clean and
    #      flagged when orphaned. This is the assertion whose absence let a gate
    #      hold two contradictory opinions about one block for a whole release.
    def _b_txt_real(trailer=None):
        def _f(d):
            d.add_paragraph('Q.1  Solve.')
            for _i in range(1, 5):
                d.add_paragraph(f'{_i}.  Opt {_i}')
            if trailer:
                trailer(d)
            d.add_paragraph('')
            _add_q(d, 2)
        return _f
    check('QNFIRST-image-and-text-renderings-agree',
          (_qn_fail(_b_fig_real())     == _qn_fail(_b_txt_real()))
          and (_qn_fail(_b_fig_real(_tr_txt)) == _qn_fail(_b_txt_real(_tr_txt)))
          and (_qn_fail(_b_fig_real(_tr_tbl)) == _qn_fail(_b_txt_real(_tr_tbl))))

    # ══════════════════════════════════════════════════════════════════════════
    # 5g. THE CLEAN-SHAPE MATRIX (v2.21.9) — THE GENERALISED GUARD.
    # ══════════════════════════════════════════════════════════════════════════
    #     WHY THIS EXISTS, AND WHY IT IS NOT ANOTHER PER-GATE FIXTURE. This corpus
    #     has now recorded EIGHT hollow-branch defects, and the last four share ONE
    #     shape: a block-structural gate written and fixtured against the TEXT-option
    #     rendering, then meeting a DIFFERENT LEGITIMATE RENDERING in the wild.
    #       v2.21   A-DOSSIER  — could not see an IMAGE option; also inflated on an
    #                            ENUMERATED stem.
    #       v2.21.3 A-OPTORDER — accepted any consecutive run.
    #       v2.21.7 A-QNFIRST  — SKIPPED figural blocks entirely.
    #       v2.21.9 A-QNFIRST  — then FALSE-FAILED them (this release).
    #     Each was closed with a fixture for THAT gate. That is necessary and it is
    #     not sufficient: it depends on an author ANTICIPATING the shape, and four
    #     times running, nobody did. CHECK AN (shared-predicate parity) and CHECK AO
    #     (tautological fixture) do not catch it either — this gate used the shared
    #     predicate correctly and its fixture was not tautological. It simply never
    #     built the shape.
    #
    #     THE INVARIANT, AND IT NEEDS NO ANTICIPATION: **A CONFORMANT PAPER IS
    #     CONFORMANT IN EVERY RENDERING THE FRAMEWORK MANDATES.** So: build a CLEAN
    #     paper in each canonical shape, run EVERY gate over each, and assert ZERO
    #     FAILs. A gate that false-fails a legitimate rendering turns the self-test
    #     red — automatically, in all ~200 exam projects, for gates not yet written.
    #
    #     IT IS SELF-HOSTING. Gates are DISCOVERED by introspection (every module
    #     callable named gate_*) and their arguments supplied BY PARAMETER NAME, so
    #     a NEW gate is covered the moment it is added, with nobody remembering to
    #     opt it in. That is the difference between a fixture and a control.
    #     Measured: on the v2.21.8 build this fixture reports the A-QNFIRST FAIL on
    #     the clean image-option shape — it would have caught this release's defect
    #     with no one suspecting the gate was wrong.
    #     ONLY 'FAIL' IS ASSERTED. A WARN on a clean shape is legitimate (a dossier
    #     that is absent, an engine that is not installed); a FAIL is the gate
    #     saying a conformant paper is defective, which is never legitimate.
    def _shape_text(d, n):
        d.add_paragraph(f'Q.{n}  Solve.')
        for _i in range(1, 5):
            d.add_paragraph(f'{_i}.  Opt {_i}')
        d.add_paragraph('')

    def _shape_image(d, n):
        """R-FIGURAL stem_and_options: problem image + one bare label + picture
        per option. THE SHAPE NO FIXTURE HAD EVER BUILT."""
        d.add_paragraph(f'Q.{n}  Select the figure.')
        d.add_paragraph().add_run().add_picture(
            io.BytesIO(_png_bytes()), width=Inches(2.0))
        for _i in range(1, 5):
            _lp = d.add_paragraph(f'{_i}.')
            # v2.34 (GAP-2026-11-02 F5): a conformant label is BOUND to its picture
            # (MockTestCreate v5.89 S10-8 sets keep_with_next); A-OPTKEEP checks it.
            _lp.paragraph_format.keep_with_next = True
            d.add_paragraph().add_run().add_picture(
                io.BytesIO(_png_bytes()), width=Inches(1.0))
        d.add_paragraph('')

    def _shape_enum(d, n):
        """STATEMENT/SEQUENCE/MATCH/ASSERTION_REASON: an ENUMERATED stem whose
        numbered points must not be mistaken for options (the v2.21 defect)."""
        d.add_paragraph(f'Q.{n}  Consider the following statements:')
        d.add_paragraph('1.  First statement.')
        d.add_paragraph('2.  Second statement.')
        d.add_paragraph('Which of the above is/are correct?')
        for _i in range(1, 5):
            d.add_paragraph(f'{_i}.  Opt {_i}')
        d.add_paragraph('')

    def _shape_figural_problem_only(d, n):
        """v2.22.0 — THE SHAPE THAT PRODUCED GAP-2026-08-03-FIGCOMP-ROLE: ONE
        role='problem' figure with TEXT options (diagram/gel/graph + text answers,
        the commonest figural shape in the life sciences — 27 of 33 figural Qs on
        the real IIT_JAM_BIOTECHNOLOGY paper). No fixture had ever built it."""
        d.add_paragraph(f'Q.{n}  Study the figure and answer.')
        d.add_paragraph().add_run().add_picture(
            io.BytesIO(_png_bytes()), width=Inches(2.0))
        for _i in range(1, 5):
            d.add_paragraph(f'{_i}.  Opt {_i}')
        d.add_paragraph('')

    def _shape_nat_zero_option(d, n):
        """v2.22.0 — a NUMERICAL-ANSWER question: bold stem carrying the
        nat_instruction and ZERO option paragraphs (R13/R14 NAT exemption).
        20 of the 60 questions on the real paper are this shape."""
        p = d.add_paragraph()
        p.add_run(f'Q.{n}  The value is ______ .  Enter your answer as a '
                  'numerical value.').bold = True
        d.add_paragraph('')

    _SHAPES = (('text', _shape_text, {}),
               ('image', _shape_image, {'figural_qs': {1}}),
               ('enumerated-stem', _shape_enum, {}),
               ('figural-problem-only', _shape_figural_problem_only,
                {'figural_qs': {1},
                 'figure_specs': {'q1_problem.png': {'question': 1,
                                                     'role': 'problem'}}}),
               ('nat-zero-option', _shape_nat_zero_option,
                {'options_by_q': {'1': 0}, 'nat_present': True}))

    def _shape_fails(builder, extra, img_names=None):
        def _b(d):
            builder(d, 1)
            _shape_text(d, 2)
        _p = _mini_doc(tmp, _b)
        if img_names:
            _p = _stamp_canonical(_p, img_names)
        _doc = Document(_p)
        _t, _bl = parse_blocks(_doc)
        _s = _src_stub(tq=2); _s.update(extra)
        _pool = dict(doc=_doc, blocks=_bl, src=_s, docx_path=_p, media_map={},
                     dossier=None, final=True, why=None)
        _reset()
        for _gn in sorted(n for n in globals() if n.startswith('gate_')):
            _g = globals()[_gn]
            if not callable(_g):
                continue
            _sig = inspect.signature(_g)
            if not all(_pn in _pool for _pn in _sig.parameters):
                continue          # a gate needing state this matrix cannot stub
            try:
                _g(*[_pool[_pn] for _pn in _sig.parameters])
            except Exception:
                pass              # _safe_gate owns crash reporting; not this fixture
        # v2.22.0 — WARN-SEVERITY FINDINGS COUNT TOO. The original matrix asserted
        # only FAILs, and GAP-2026-08-03-FIGCOMP-ROLE was a WARN — so the matrix
        # would NOT have caught the very defect that motivated extending it. But a
        # blanket "no WARN" is wrong: dormancy warnings on a clean shape are
        # legitimate and expected (absent blueprint, uninstalled engine).
        # THE DISCRIMINATOR IS MECHANICAL: a DORMANCY warning describes the gate
        # ('skipped', 'dormant', 'absent'); a DEFECT finding NAMES QUESTIONS. On a
        # CONFORMANT paper no gate may name a question at any severity.
        _bad = [(c, m) for l, c, m in RESULTS if l == 'FAIL']
        _bad += [(c, m) for l, c, m in RESULTS
                 if l == 'WARN' and re.search(r'\bQ\d+\b', m or '')]
        return _bad

    def _stamp_canonical(path, names):
        """v2.22.0 — stamp docPr name/descr in document order, exactly as Step 7
        S10-8 _name_last_drawing does. WITHOUT THIS the matrix's synthetic images
        carry python-docx default part names, A-MATHRASTER-VIEW correctly reports
        a name-contract miss, and the matrix would flag its OWN fixture rather
        than a gate defect — a false positive in the very control built to stop
        false positives. A conformant paper always carries canonical names."""
        out = os.path.join(tempfile.mkdtemp(), 'stamped.docx')
        with zipfile.ZipFile(path) as zin:
            items = zin.infolist()
            xml = zin.read('word/document.xml').decode('utf-8')
            it = iter(names); _c = [0]
            def _sub(mo):
                nm = next(it, 'x.png'); _c[0] += 1
                close = '/>' if mo.group(0).rstrip().endswith('/>') else '>'
                return (f'<wp:docPr id="{_c[0]}" name="{nm}" '
                        f'descr="alt for {nm}"{close}')
            xml = re.sub(r'<wp:docPr\b[^>]*>', _sub, xml)
            with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
                for i in items:
                    zo.writestr(i, xml.encode('utf-8')
                                if i.filename == 'word/document.xml'
                                else zin.read(i.filename))
        return out

    _SHAPE_IMG_NAMES = {
        'image': ['q1_problem.png', 'q1_opt1.png', 'q1_opt2.png',
                  'q1_opt3.png', 'q1_opt4.png'],
        'figural-problem-only': ['q1_problem.png'],
    }
    _matrix = {nm: _shape_fails(b, x, _SHAPE_IMG_NAMES.get(nm))
               for nm, b, x in _SHAPES}
    check('SHAPE-MATRIX-no-gate-fails-a-conformant-rendering',
          all(not v for v in _matrix.values()))
    # Report WHICH shape and WHICH gate, so a future failure is diagnosable at a
    # glance instead of sending someone back through the whole roster.
    for _snm, _sfails in _matrix.items():
        check(f'SHAPE-MATRIX[{_snm}]-clean',  not _sfails)

    # ══════════════════════════════════════════════════════════════════════════
    # 5h. SELF-ADJUDICATION (v2.22.0) — NO GATE MAY DEFER TO A HUMAN.
    # ══════════════════════════════════════════════════════════════════════════
    #     THE DEPLOYED REALITY: the operator running these ~200 exam pipelines is
    #     not a reviewer and cannot adjudicate anything. A finding that says "VIEW
    #     + fix in Part B" or "for reviewer adjudication" therefore has NO RECEIVER
    #     — it is, in effect, a silent no-op, and at worst it parks conformant work
    #     in an inspection queue that never drains. That is exactly what happened:
    #     A-FIGCOMP's 17 false findings each carried "VIEW + fix in Part B" and the
    #     resulting queue stalled a real 60-question audit for a day.
    #
    #     THE RULE: every gate message must either (a) name a MECHANICAL remedy the
    #     pipeline can execute, or (b) declare the gate dormant. Never "look at this
    #     and decide". This fixture scans THIS FILE's emitted message literals for
    #     deferral phrasing, so the rule is enforced on gates not yet written.
    #     Comments are excluded — the prose above documents the defect and must be
    #     allowed to name it.
    # Built from fragments so this list does not match ITSELF — a scanner whose
    # own definition trips it would be permanently red and would then be deleted,
    # which is how controls die.
    _DEFERRAL = tuple(_a + _b for _a, _b in (
        ('view ', '+ fix'), ('view in ', 'part b'), ('reviewer ', 'adjudication'),
        ('adjud', 'icate'), ('manually ', 'inspect'), ('ask the ', 'reviewer'),
        ('someone ', 'should'), ('human ', 'review')))
    # v2.24.0 — SCAN THE EMITTED MESSAGES, NOT THE WHOLE FILE. The line-based
    # scanner also read DOCSTRINGS, so a docstring EXPLAINING this rule tripped it
    # (gate_specfaith's own does). A control that forces contorted documentation is
    # a control that eventually gets weakened, so it is now exact: parse the module
    # and inspect only the string literals actually passed to _warn/_fail/_ok/print
    # — which is precisely the set a human could ever read.
    _tree = ast.parse(open(__file__, encoding='utf-8').read())
    _emitted = []
    for _node in ast.walk(_tree):
        if not isinstance(_node, ast.Call):
            continue
        _fn = _node.func
        _nm = getattr(_fn, 'id', None) or getattr(_fn, 'attr', None)
        if _nm not in ('_warn', '_fail', '_ok', 'print'):
            continue
        for _arg in list(_node.args) + [kw.value for kw in _node.keywords]:
            for _sub in ast.walk(_arg):
                if isinstance(_sub, ast.Constant) and isinstance(_sub.value, str):
                    _emitted.append((_sub.lineno, _sub.value))
    _offenders = [f'L{_ln}:{_d}' for _ln, _txt in _emitted
                  for _d in _DEFERRAL if _d in _txt.lower()]
    check('SELF-ADJUDICATION-no-gate-defers-to-a-human',
          not _offenders)

    # 5k. v2.25.0 — CROSS-STEP LABEL PARITY (GAP-2026-08-03-LABELFMT).
    #     Step 7 RESOLVES a section_rules option_label_format into a render
    #     template; Step 8 CLASSIFIES the same string into a family. Two different
    #     computations that must agree, and before v5.37/v2.25.0 they did not:
    #     'i/ii/iii/iv' rendered (a)(b)(c)(d) and classified as 'roman', so
    #     A-OPTLABEL FAILED every question on a paper that obeyed Step 7 — exit 1,
    #     MANDATE D blocked delivery, no CP repair possible.
    #     paper_pipeline.resolve_option_label is now the single source, and this
    #     fixture asserts the pair from THIS side too: a change to either
    #     implementation turns BOTH self-tests red, not just one.
    #     The auditor must run STANDALONE (Context-2), so an absent paper_pipeline
    #     is a SKIP, never a failure.
    try:
        import paper_pipeline as _pp_parity
        _SUPPORTED = ('1/2/3/4', 'A/B/C/D', 'a/b/c/d', 'i/ii/iii/iv', 'I/II/III/IV',
                      '(1)/(2)/(3)/(4)', '(A)/(B)/(C)/(D)', '(i)/(ii)/(iii)/(iv)',
                      '1)/2)/3)/4)', '')
        # v2.26.0 — EVALUATED SAFELY. resolve_option_label RAISES by design on an
        # ambiguous notation, and check() takes an ALREADY-EVALUATED condition, so a
        # raise here would abort the whole suite and every later fixture would
        # silently never run (the paper_pipeline v5.38 defect, one file over).
        def _parity(fn):
            try:
                return bool(fn())
            except Exception:
                return False
        check('LABEL-PARITY-step7-resolution-matches-step8-family',
              _parity(lambda: all(_pp_parity.resolve_option_label(_x)[1]
                                  == option_label_family(_x) for _x in _SUPPORTED)))
        check('LABEL-PARITY-family-classifiers-agree',
              _parity(lambda: all(_pp_parity.option_label_family(_x)
                                  == option_label_family(_x) for _x in _SUPPORTED)))
    except ImportError:
        check('LABEL-PARITY-skipped-standalone', True)

    # ══════════════════════════════════════════════════════════════════════════
    # A-QINDEX (GAP-2026-08-10-QINDEX-FK-ENFORCEMENT)
    #   This gate's EXIT CODE is the enforcement — that is the whole argument for
    #   adding it, since the spec-inline G-QINDEX is session-executed and
    #   unverifiable. It shipped with no fixture: every pre-existing fixture
    #   reaches it through _src_stub, whose registry and blueprint are {}, so all
    #   229 of them exercised the DORMANT branch and none the armed one. A gate
    #   that blocks SHIP needs a test that fails when the gate is removed.
    _QBP = {'exam_code': 'E',   # v2.16: the P10 block filters on exam_code (Explain v1.41.0)
            'total_questions': 2, 'mocks': [{'mock': 1, 'paper_id': 'MOCK:M01'}],
            'subtopic_list': [{'subtopic_id': 'PHY.MECH.NEWTON'},
                              {'subtopic_id': 'PHY.MECH.WORK'}],
            'difficulty_labels': ['Easy', 'Medium', 'Hard']}
    _QCLEAN = [{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Easy'},
               {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Hard'}]

    def _q_run(registry):
        _reset()
        gate_qindex({'total_questions': 2, 'blueprint': _QBP,
                     'registry': registry, '_mockN': 1})
        return [(l, c, m) for l, c, m in RESULTS if c == 'A-QINDEX']

    def _q_reg(qs):
        return {'question_index': [{'paper_id': 'MOCK:M01', 'questions': qs}]}

    check('A-QINDEX-armed-clean-certifies',
          [l for l, _, _ in _q_run(_q_reg(_QCLEAN))] == ['OK'])
    # THE DEFECT, verbatim: an id that reads correctly to a human but was retyped
    # rather than copied from the blueprint. Three sessions persisted this and
    # logged clean audits; all three detonated four steps later at Step 11.
    _q_inv = _q_run(_q_reg([_QCLEAN[0], {'q': 2, 'subtopic_id': 'Physics.Mechanics.Work',
                                         'difficulty': 'Hard'}]))
    check('A-QINDEX-armed-invented-id-FAILS',
          [l for l, _, _ in _q_inv] == ['FAIL'])
    check('A-QINDEX-names-the-offending-question',
          bool(_q_inv) and 'Q2=' in _q_inv[0][2])
    # the 4th defective mock: a later registry write dropped the entry entirely
    check('A-QINDEX-armed-lost-entry-FAILS',
          [l for l, _, _ in _q_run({'question_index': []})] == ['FAIL'])
    # v2.31: before S13-4 (paper not in the ledgers) a missing entry is EXPECTED —
    # dormant, and says so; once committed, a missing entry is lost data — FAIL.
    _q_pre = _q_run({'question_index': [], 'papers_completed': [], 'mocks_completed': [],
                     'session_log': []})
    check('A-QINDEX-v231-precommit-missing-entry-dormant [v2.30-FAILS]',
          [l for l, _, _ in _q_pre] == ['OK'] and 'dormant' in _q_pre[0][2])
    check('A-QINDEX-v231-committed-lost-entry-FAILS',
          [l for l, _, _ in _q_run({'question_index': [], 'papers_completed': ['MOCK:M01']})] == ['FAIL']
          and [l for l, _, _ in _q_run({'question_index': [], 'mocks_completed': [1]})] == ['FAIL']
          and [l for l, _, _ in _q_run({'question_index': [], 'session_log': [{'mock': 1}]})] == ['FAIL'])
    check('v231-paper-committed-helper',
          _paper_committed({}, 'MOCK:M01') is None and _paper_committed({'session_log': []}, None) is None
          and _paper_committed({'papers_completed': ['SUBJ:U:01']}, 'SUBJ:U:01') is True
          and _paper_committed({'mocks_completed': [1]}, 'SUBJ:U:01') is False
          and _paper_committed({'mocks_completed': [1]}, 'MOCK:M01') is True
          and _paper_committed({'session_log': [{'mock': 2, 'paper_id': 'SUBJ:U:02'}]}, 'SUBJ:U:02') is True
          and _paper_committed('x', 'MOCK:M01') is None
          and _paper_committed({'mocks_completed': ['1', None, 'x']}, 'MOCK:M01') is True
          and _paper_committed({'mocks_completed': ['2']}, 'MOCK:M01') is False)
    check('A-QINDEX-armed-short-count-FAILS',
          [l for l, _, _ in _q_run(_q_reg(_QCLEAN[:1]))] == ['FAIL'])
    check('A-QINDEX-armed-duplicate-q-FAILS',
          [l for l, _, _ in _q_run(_q_reg(
              [_QCLEAN[0], {'q': 1, 'subtopic_id': 'PHY.MECH.WORK',
                            'difficulty': 'Hard'}]))] == ['FAIL'])
    check('A-QINDEX-armed-bad-difficulty-FAILS',
          [l for l, _, _ in _q_run(_q_reg(
              [_QCLEAN[0], {'q': 2, 'subtopic_id': 'PHY.MECH.WORK',
                            'difficulty': 'Tough'}]))] == ['FAIL'])

    # ── GAP-2026-08-12-QINDEX-QUOTA-ENFORCEMENT — check 6 ────────────────────
    # THE DEFECT: checks 1-5 above are the FK/coverage/label checks moved into
    # the engine at GAP-2026-08-10-QINDEX-FK-ENFORCEMENT. The exact-quota check
    # (schedule-first assignment) was left session-executed-only — a session
    # could pass checks 1-5 with a canonical-labelled but WRONG-QUOTA
    # distribution and still log a clean, exit-code-durable audit. Ships WITH a
    # fixture from day one.
    _QBP6 = dict(_QBP, difficulty_schedule=[{'mock': 1, 'simple': 1, 'hard': 1}])

    def _q_run6(registry):
        _reset()
        gate_qindex({'total_questions': 2, 'blueprint': _QBP6,
                     'registry': registry, '_mockN': 1})
        return [(l, c, m) for l, c, m in RESULTS if c == 'A-QINDEX']

    check('A-QINDEX-armed-quota-exact-match-certifies',
          [l for l, _, _ in _q_run6(_q_reg(_QCLEAN))] == ['OK'])
    check('A-QINDEX-armed-quota-mismatch-FAILS',
          [l for l, _, _ in _q_run6(_q_reg(
              [{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Medium'},
               {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Medium'}]))]
          == ['FAIL'])
    def _q_run2(sched):
        _reset()
        gate_qindex({'total_questions': 2,
                     'blueprint': dict(_QBP, difficulty_labels=['Standard', 'Advanced'],
                                       difficulty_schedule=[dict(sched, mock=1)]),
                     'registry': _q_reg([{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Standard'},
                                         {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Standard'}]),
                     '_mockN': 1})
        return [l for l, c, m in RESULTS if c == 'A-QINDEX']
    check('A-QINDEX-quota-dormant-for-2band-exam-with-smh-schedule',
          _q_run2({'simple': 0, 'medium': 1, 'hard': 1}) == ['OK'])
    _reset()
    gate_qindex({'total_questions': 2,
                 'blueprint': dict(_QBP, difficulty_labels=['Easy', 'Hard'],
                                   difficulty_schedule=[{'mock': 1, 'simple': 1, 'medium': 0, 'hard': 1}]),
                 'registry': _q_reg([{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Easy'},
                                     {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Easy'}]),
                 '_mockN': 1})
    check('A-QINDEX-quota-dormant-for-overlapping-2band-labels-with-smh-schedule',
          [l for l, c, m in RESULTS if c == 'A-QINDEX'] == ['OK'])
    check('A-QINDEX-quota-enforced-for-2band-schedule-in-own-labels',
          _q_run2({'Standard': 1, 'Advanced': 1}) == ['FAIL'])
    check('A-QINDEX-quota-dormant-when-exam-has-no-schedule',
          # _QBP (no difficulty_schedule key) must still certify a clean set —
          # check 6 must never be invented for an exam that never declared one.
          [l for l, _, _ in _q_run(_q_reg(_QCLEAN))] == ['OK'])
    def _q_run_no_entry_for_mock():
        _reset()
        gate_qindex({'total_questions': 2,
                    'blueprint': dict(_QBP, difficulty_schedule=[{'mock': 99, 'simple': 2}]),
                    'registry': _q_reg(_QCLEAN), '_mockN': 1})
        return [(l, c, m) for l, c, m in RESULTS if c == 'A-QINDEX']

    check('A-QINDEX-quota-fails-when-schedule-exists-but-not-for-this-mock',
          [l for l, _, _ in _q_run_no_entry_for_mock()] == ['FAIL'])

    # ── GAP-2026-08-21-DIFFICULTY-STICKER-LABELS — checks 7 + 8 ─────────────
    # THE DEFECT, measured: labels were slot names, not conclusions. 45 of 60
    # questions stamped 'Hard' on quota alone; 4 'Easy' stamps sat on MSQ/NAT
    # positions where the rubric floor makes that band unreachable. Every
    # count-based check above passed. Ships WITH fixtures from day one.
    _QBP7 = dict(_QBP, marking_scheme=[
        {'q_range': [1, 1], 'question_type': 'MCQ'},
        {'q_range': [2, 2], 'question_type': 'NAT'}])

    def _q_run7(qs):
        _reset()
        gate_qindex({'total_questions': 2, 'blueprint': _QBP7,
                     'registry': _q_reg(qs), '_mockN': 1})
        return [(l, c, m) for l, c, m in RESULTS if c == 'A-QINDEX']

    # Easy on the NAT position: FAIL, naming the question and its qtype.
    _q_fl = _q_run7([{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Hard'},
                     {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Easy'}])
    check('A-QINDEX-floor-easy-on-nat-FAILS',
          [l for l, _, _ in _q_fl] == ['FAIL'] and 'Q2(NAT)' in _q_fl[0][2]
          and 'check 7' in _q_fl[0][2])
    # Easy on the MCQ position with Hard on NAT: clean.
    check('A-QINDEX-floor-easy-on-mcq-certifies',
          [l for l, _, _ in _q_run7(
              [{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Easy'},
               {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Hard'}])]
          == ['OK'])
    # No marking_scheme (legacy blueprint): check 7 has no position typing to
    # consult and must stay dormant — the original _QBP clean run already covers
    # this, but assert it against an Easy label explicitly.
    check('A-QINDEX-floor-dormant-without-marking-scheme',
          [l for l, _, _ in _q_run(_q_reg(_QCLEAN))] == ['OK'])
    # Check 8: label contradicted / confirmed by its own recorded evidence.
    _obs_easy = {'question_class': 'C-FACTUAL', 'deduction_steps': 2,
                 'axiom_concepts': 1, 'speed_hack_exists': False,
                 'is_negative': False, 'qtype': 'mcq'}
    _q_o1 = _q_run7([{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Hard',
                      'difficulty_obs': _obs_easy},
                     {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Hard'}])
    check('A-QINDEX-obs-mismatch-FAILS',
          [l for l, _, _ in _q_o1] == ['FAIL'] and 'check 8' in _q_o1[0][2]
          and 'Q1(label=Hard!=measured=Easy)' in _q_o1[0][2])
    # GAP-2026-11-14-QINDEX-CHECK-SPLIT: Create S13-2F splits the A-QINDEX message on '; ' and drops the 'check 7' /
    # 'check 8' parts it carries to S13-2L — each check's whole text must therefore be ONE '; ' piece. A '; ' inside
    # the check text ('not a slot name; fix ...', '[rule r2; basis ...]', check 7's 'there; the label ...') left an
    # orphan piece that kept a carried label as a blocking FAIL (SSC_CHSL_TIER2 M7, release 2026.11.14)
    check('A-QINDEX-check8-splits-cleanly-on-semicolon',
          any(_p.startswith('check 8') and 'Q1(label=Hard!=measured=Easy)' in _p and 'basis ' in _p
              and _p.rstrip().endswith('regenerate.') for _p in str(_q_o1[0][2]).split('; ')))
    check('A-QINDEX-check7-splits-cleanly-on-semicolon',
          any(_p.startswith('check 7') and _p.rstrip().endswith('re-run.') for _p in str(_q_fl[0][2]).split('; ')))
    check('A-QINDEX-obs-match-certifies',
          [l for l, _, _ in _q_run7(
              [{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Easy',
                'difficulty_obs': _obs_easy},
               {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Hard',
                'difficulty_obs': {'question_class': None, 'deduction_steps': 3,
                                   'axiom_concepts': 2, 'speed_hack_exists': False,
                                   'is_negative': False, 'qtype': 'nat'}}])]
          == ['OK'])
    # Legacy entries (no obs) skip check 8 silently — check 7 is their guard.
    check('A-QINDEX-obs-legacy-entries-skip',
          [l for l, _, _ in _q_run7(
              [{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Hard'},
               {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Medium'}])]
          == ['OK'])

    # DORMANCY IS A CONTRACT, not an accident: ~200 exams hold a Step-6 copy of
    # this auditor and invoke it without the new flags. Dormant must stay OK, and
    # must SAY it is dormant rather than silently reporting a pass.
    _reset()
    gate_qindex({'total_questions': 2, 'blueprint': {}, 'registry': {}, '_mockN': None})
    _q_dorm = [(l, m) for l, c, m in RESULTS if c == 'A-QINDEX']
    check('A-QINDEX-unarmed-is-dormant-OK-and-says-so',
          len(_q_dorm) == 1 and _q_dorm[0][0] == 'OK' and 'dormant' in _q_dorm[0][1])

    # WIRING. Every fixture above calls gate_qindex DIRECTLY, so all of them stay
    # green if the gate is never added to run_audit's gate list — a gate that is
    # written, documented, tested and unreachable
    # (GAP-2026-08-01-FIGPROFILE-ENGINE-BINDING, where the delegation was recorded
    # at the call sites and the import was simply never added). Assert reachability
    # from the runner itself, not from the gate.
    import inspect as _insp
    _runner = _insp.getsource(run_audit)
    check('A-QINDEX-is-wired-into-run_audit',
          'gate_qindex' in _runner and "'A-QINDEX'" in _runner)
    check('A-QINDEX-runner-passes-_mockN-through',
          "src['_mockN'] = args.mockN" in _runner)

    # ══════════════════════════════════════════════════════════════════════════
    # A-DGATE (v2.19 — GAP-2026-08-25-DIFFICULTY-GATE-ROUND-COUNTER)
    #   One fixture per FAIL arm; the first is the incident verbatim.
    def _dg_run(records, tq=2):
        _reset()
        gate_dgate({'registry': {'difficulty_gate': records}, 'blueprint': {'total_questions': tq}})
        return [(l, c, m) for l, c, m in RESULTS if c == 'A-DGATE']
    _DGB = {'Easy': {'total': 1, 'agree': 0}, 'Hard': {'total': 1, 'agree': 1}}
    _DG_OK = {'MOCK:M01': {'status': 'DISCLOSED', 'repair_rounds_used': 0, 'bands': _DGB,
                           'rework_qs': [1]},
              'MOCK:M02': {'status': 'PASSED', 'repair_rounds_used': 1},
              'MOCK:M03': {'status': 'DISCLOSED', 'repair_rounds_used': 1, 'bands': _DGB,
                           'rework_qs': [], 'rework_stem_hashes': {'1': 'h', '2': 'h'}},
              'MOCK:M04': {'status': 'PASSED', 'repair_rounds_used': 0},
              'SUBJ:X:01': {'status': 'DORMANT', 'repair_rounds_used': 0,
                            'dormant_reason': 'scoped_paper'}}
    check('A-DGATE-legal-set-certifies', [l for l, _, _ in _dg_run(_DG_OK)] == ['OK'])
    # inert legacy-repair fields on a CURRENT record never fail the gate (v2.22)
    check('A-DGATE-inert-snapshot-tolerated',
          [l for l, _, _ in _dg_run({'M': dict(_DG_OK['MOCK:M01'], rework_stem_hashes={'2': 'h'},
                                                baseline_stem_hashes={'9': 'h'},
                                                superseded_snapshots=[{'rework_qs': ['3']}])})] == ['OK'])
    # RETIRED status: every FAILED record fails, in every round, with the fleet-scan remedy
    _dg_ret = _dg_run({'MOCK:M01': dict(_DG_OK['MOCK:M01'], status='FAILED')})
    check('A-DGATE-retired-FAILED-0-FAILS', [l for l, _, _ in _dg_ret] == ['FAIL']
          and 'RETIRED' in _dg_ret[0][2] and '--dg-fleet-scan' in _dg_ret[0][2])
    _dg_inc = _dg_run({'MOCK:M01': dict(_DG_OK['MOCK:M01'], status='FAILED', repair_rounds_used=1)})
    check('A-DGATE-incident-FAILED-1-FAILS', [l for l, _, _ in _dg_inc] == ['FAIL'] and 'RETIRED' in _dg_inc[0][2])
    _dg_ill = _dg_run({'MOCK:M01': dict(_DG_OK['MOCK:M01'], repair_rounds_used=2)})
    check('A-DGATE-DISCLOSED-2-ILLEGAL-FAILS', [l for l, _, _ in _dg_ill] == ['FAIL'] and 'ILLEGAL' in _dg_ill[0][2])
    check('A-DGATE-PENDING-1-ILLEGAL-FAILS',
          [l for l, _, _ in _dg_run({'MOCK:M01': {'status': 'PENDING', 'repair_rounds_used': 1}})] == ['FAIL'])
    check('A-DGATE-dormant-without-reason-FAILS',
          [l for l, _, _ in _dg_run({'M': {'status': 'DORMANT', 'repair_rounds_used': 0}})] == ['FAIL'])
    check('A-DGATE-disclosed-without-bands-FAILS',
          [l for l, _, _ in _dg_run({'M': {'status': 'DISCLOSED', 'repair_rounds_used': 0, 'rework_qs': [1]}})] == ['FAIL'])
    check('A-DGATE-band-total-mismatch-FAILS',
          [l for l, _, _ in _dg_run({'MOCK:M01': _DG_OK['MOCK:M01']}, tq=5)] == ['FAIL'])
    check('A-DGATE-disclosed-0-empty-rework-FAILS',
          [l for l, _, _ in _dg_run({'M': dict(_DG_OK['MOCK:M01'], rework_qs=[])})] == ['FAIL'])
    check('A-DGATE-disclosed-1-legacy-empty-rework-OK',
          [l for l, _, _ in _dg_run({'M': _DG_OK['MOCK:M03']})] == ['OK'])
    check('A-DGATE-rework-out-of-range-FAILS',
          [l for l, _, _ in _dg_run({'M': dict(_DG_OK['MOCK:M01'], rework_qs=[9])})] == ['FAIL'])
    check('A-DGATE-scoped-PENDING-FAILS',
          [l for l, _, _ in _dg_run({'SUBJ:X:01': {'status': 'PENDING', 'repair_rounds_used': 0}})] == ['FAIL'])
    check('A-DGATE-legacy-registry-OK', [l for l, _, _ in _dg_run({})] == ['OK'])
    _reset(); gate_dgate({'registry': {}})
    check('A-DGATE-unarmed-is-dormant-OK-and-says-so',
          [(l, 'dormant' in m) for l, c, m in RESULTS if c == 'A-DGATE'] == [('OK', True)])
    check('A-DGATE-is-wired-into-run_audit', 'gate_dgate' in _runner and "'A-DGATE'" in _runner)

    # ══════════════════════════════════════════════════════════════════════════
    # v2.26 STYLE TWINS — A-STYLE / A-PYQDIST / A-ITEM
    #   Every twin is ADVISORY by construction (P-4): it may emit OK or WARN and
    #   must never FAIL, because a style verdict can never withhold a paper. The
    #   fixtures below therefore assert the LABEL as well as the verdict text —
    #   a twin that starts failing is a defect in the twin, not a finding.
    # ══════════════════════════════════════════════════════════════════════════
    import hashlib as _sh_h

    def _sp(**kw):
        base = {'_meta': {'exam_code': 'X', 'corpus_hash': 'h', 'schema': 1},
                'activation': {}, 'sections': {}, 'subtopics': {},
                'item_rules': {}, 'paper': {'mechanic_mix': {'recall': 1.0},
                                            'form_mix': {'DIRECT': 1.0},
                                            'polarity_rate': 0.0,
                                            'stimulus_kind_mix': {},
                                            'stimulus_rate': 0.0,
                                            'option_shape_mix': {'word': 1.0}},
                'thresholds': {'style_distance_warn': 0.25,
                               'style_distance_fail': 0.40}}
        base.update(kw)
        return base

    def _dos(mechs, form='DIRECT', polarity=False, **extra):
        d = {}
        for i, m in enumerate(mechs, 1):
            d[str(i)] = {'style_obs': {'mechanic': m, 'form': form,
                                       'polarity': polarity, 'lexicon_cov': 1.0}}
            d[str(i)].update(extra)
        return d

    def _style_run(src_d):
        _reset(); gate_style(src_d)
        return [(l, m) for l, c, m in RESULTS if c == 'A-STYLE']

    # matching paper -> D = 0 -> PASS, emitted OK
    _r = _style_run({'style_profile': _sp(), 'dossier': _dos(['recall'] * 12)})
    check('A-STYLE-matching-paper-passes',
          len(_r) == 1 and _r[0][0] == 'OK' and 'D=0.000' in _r[0][1]
          and '(PASS' in _r[0][1])
    # ONE maxed component out of three is D=1/3 -> WARN, not HIGH: the mean is
    # the point of the metric, so a single divergent axis must not read as a
    # crisis (verified against g_style_distance, not assumed).
    _r = _style_run({'style_profile': _sp(), 'dossier': _dos(['match'] * 12)})
    check('A-STYLE-one-divergent-axis-is-WARN',
          len(_r) == 1 and _r[0][0] == 'WARN' and '(WARN' in _r[0][1]
          and 'D=0.333' in _r[0][1])
    # mechanic AND form divergent, polarity absent from the cell -> D > fail
    _r = _style_run({'style_profile': _sp(),
                     'dossier': _dos(['match'] * 12, form='MATCH',
                                     polarity=True)})
    check('A-STYLE-divergent-paper-is-HIGH-never-FAIL',
          len(_r) == 1 and _r[0][0] == 'WARN' and '(HIGH' in _r[0][1])
    # registry drift is reported even when the recomputed verdict is PASS
    _r = _style_run({'style_profile': _sp(), 'dossier': _dos(['recall'] * 12),
                     'registry': {'style_gate': {'paper': {'P1': {'D': 0.9}}}},
                     '_paper_id': 'P1'})
    check('A-STYLE-registry-drift-reported',
          len(_r) == 1 and _r[0][0] == 'WARN' and 'REGISTRY DRIFT' in _r[0][1])
    # dormancy: no profile / no dossier / no style_obs — three distinct reasons
    check('A-STYLE-dormant-without-profile',
          _style_run({'dossier': _dos(['recall'])})[0][0] == 'WARN'
          and 'style profile not supplied' in _style_run({'dossier': _dos(['recall'])})[0][1])
    check('A-STYLE-dormant-without-dossier',
          'dossier absent' in _style_run({'style_profile': _sp()})[0][1])
    check('A-STYLE-dormant-without-style_obs',
          'no style_obs' in _style_run({'style_profile': _sp(),
                                        'dossier': {'1': {'stem_text': 'x'}}})[0][1])

    # ── A-PYQDIST ────────────────────────────────────────────────────────────
    def _shg(text, k=8):
        toks = re.findall(r'[a-z0-9]+', text.lower())
        return [_sh_h.md5(' '.join(toks[i:i + k]).encode()).hexdigest()[:12]
                for i in range(max(len(toks) - k + 1, 0))]
    _pyq_stem = ('the rate constant doubles when the temperature rises from '
                 'two hundred and ninety eight kelvin to three hundred kelvin')
    _idx = {'_meta': {'exam_code': 'X', 'corpus_hash': 'h'},
            'questions': [{'pyq_id': 'p:1', 'stem_shingles_8': _shg(_pyq_stem)}]}

    def _pyq_run(src_d):
        _reset(); gate_pyqdist(src_d)
        return [(l, m) for l, c, m in RESULTS if c == 'A-PYQDIST']

    # a DISTINCT stem: recomputed distance ~0, record agrees -> OK
    _r = _pyq_run({'pyq_index': _idx,
                   'dossier': {'1': {'stem_text': 'what is the shape of the '
                                                  'molecule shown in the figure',
                                     'pyq_dist': {'max_textual': 0.0}}}})
    check('A-PYQDIST-distinct-stem-certifies',
          len(_r) == 1 and _r[0][0] == 'OK' and '0 record mismatches' in _r[0][1])
    # a COPIED stem whose record claims 0.0: mismatch AND over threshold
    _r = _pyq_run({'pyq_index': _idx,
                   'dossier': {'1': {'stem_text': _pyq_stem,
                                     'pyq_dist': {'max_textual': 0.0}}}})
    check('A-PYQDIST-copied-stem-with-false-record-warns',
          len(_r) == 1 and _r[0][0] == 'WARN'
          and '1 record mismatch' in _r[0][1] and '1 at/over' in _r[0][1])
    # the SAME copied stem with an honest record: recompute agrees, but the
    # question is still over the REJECT threshold and must be reported
    _r = _pyq_run({'pyq_index': _idx,
                   'dossier': {'1': {'stem_text': _pyq_stem,
                                     'pyq_dist': {'max_textual': 1.0}}}})
    check('A-PYQDIST-honest-record-still-reports-over-threshold',
          _r[0][0] == 'WARN' and '0 record mismatch' in _r[0][1]
          and '1 at/over' in _r[0][1])
    check('A-PYQDIST-dormant-without-index',
          'index not supplied' in _pyq_run({'dossier': {}})[0][1])
    check('A-PYQDIST-dormant-without-records',
          'no pyq_dist records' in _pyq_run(
              {'pyq_index': _idx, 'dossier': {'1': {'stem_text': 'x'}}})[0][1])

    # ── A-ITEM ───────────────────────────────────────────────────────────────
    def _item_run(blocks, src_d):
        _reset(); gate_item(blocks, src_d)
        return [(l, m) for l, c, m in RESULTS if c == 'A-ITEM']

    _clean_blocks = [{'qnum': 1, 'option_shape': 'word',
                      'options': ['alpha', 'beta', 'gamma', 'delta']}]
    _r = _item_run(_clean_blocks, {'style_profile': _sp(),
                                   'dossier': {'1': {'distractor_mechanisms':
                                                     {'B': {'type': 'near_miss'}}}}})
    check('A-ITEM-clean-paper-certifies',
          len(_r) == 1 and _r[0][0] == 'OK' and 'I-2: 1P/0W' in _r[0][1])
    # heterogeneous options (I-2) + duplicate options (I-3) + unpermitted
    # 'None of the above' (I-4) + missing authored mechanisms (I-6)
    _bad_blocks = [{'qnum': 1, 'option_shape': 'word',
                    'options': ['a b c d e f g h', 'x', 'x', 'None of the above']}]
    _r = _item_run(_bad_blocks, {'style_profile': _sp(),
                                 'dossier': {'1': {'stem_text': 'q'}}})
    check('A-ITEM-violations-warn-never-fail',
          len(_r) == 1 and _r[0][0] == 'WARN'
          and 'I-2: 0P/1W' in _r[0][1] and 'I-3: 0P/1W' in _r[0][1]
          and 'I-4: 0P/1W' in _r[0][1] and 'I-6: 0P/1W' in _r[0][1])
    # ruling Q6: a rule the exam's own PYQ violate is SUSPENDED — reported,
    # never counted against the paper
    _r = _item_run(_bad_blocks,
                   {'style_profile': _sp(item_rules={'I-2': {'suspended': True},
                                                     'I-3': {'suspended': True},
                                                     'I-4': {'suspended': True},
                                                     'I-6': {'suspended': True}}),
                    'dossier': {'1': {'stem_text': 'q'}}})
    check('A-ITEM-suspended-rules-are-reported-not-judged',
          _r[0][0] == 'OK' and 'I-2 SUSPENDED' in _r[0][1]
          and 'I-4 SUSPENDED' in _r[0][1])

    # HOSTILE SHAPES: every twin runs on FILES at Final Assembly. A raise becomes
    # a FAIL via _safe_gate, and a FAIL from an ADVISORY twin can flip the exit
    # code and withhold a paper — the exact P-4 violation. Every malformed shape
    # must resolve to a recorded WARN instead.
    _hostile_srcs = [
        {'style_profile': _sp(), 'dossier': [1, 2]},
        {'style_profile': _sp(), 'dossier': 'xx'},
        {'style_profile': [], 'dossier': {'1': {'style_obs': {}}}},
        {'style_profile': _sp(), 'dossier': {'1': {'style_obs': 'x'}}},
        {'style_profile': _sp(thresholds='nope'), 'dossier': _dos(['recall'] * 12)},
        {'style_profile': _sp(paper='nope'), 'dossier': _dos(['recall'] * 12)},
        {'pyq_index': {'_meta': {}, 'questions': 'x'}, 'dossier': {'1': {}}},
        {'pyq_index': {'_meta': {}, 'questions': [1, 2]}, 'dossier': {'1': {}}},
        {'pyq_index': _idx, 'dossier': {'1': {'stem_text': 'a', 'pyq_dist': 'x'}}},
        {'pyq_index': _idx, 'dossier': 'notadict'},
    ]
    _twin_faults = []
    for _hs in _hostile_srcs:
        for _fn, _code in ((gate_style, 'A-STYLE'), (gate_pyqdist, 'A-PYQDIST')):
            try:
                _reset(); _fn(_hs)
                if any(l == 'FAIL' for l, c, _ in RESULTS if c == _code):
                    _twin_faults.append((_code, 'FAIL', str(_hs)[:40]))
            except Exception as _e:
                _twin_faults.append((_code, type(_e).__name__, str(_hs)[:40]))
    for _hb in ([{'qnum': 1, 'options': 'notalist'}], [{'qnum': 1}], ['notadict'], []):
        try:
            _reset(); gate_item(_hb, {'style_profile': _sp(), 'dossier': {}})
            if any(l == 'FAIL' for l, c, _ in RESULTS if c == 'A-ITEM'):
                _twin_faults.append(('A-ITEM', 'FAIL', str(_hb)[:40]))
        except Exception as _e:
            _twin_faults.append(('A-ITEM', type(_e).__name__, str(_hb)[:40]))
    check('style-twin-hostile-corpus-non-empty', len(_hostile_srcs) >= 10)
    check('style-twins-never-raise-or-FAIL-on-hostile-input', not _twin_faults)

    # wiring tripwires — a twin that is never called is green by accident
    check('A-STYLE-is-wired-into-run_audit',
          'gate_style' in _runner and "'A-STYLE'" in _runner)
    check('A-PYQDIST-is-wired-into-run_audit',
          'gate_pyqdist' in _runner and "'A-PYQDIST'" in _runner)
    check('A-ITEM-is-wired-into-run_audit',
          'gate_item' in _runner and "'A-ITEM'" in _runner)
    # and the CLI must be able to supply their inputs
    _main_src = _insp.getsource(main)
    check('style-twin-CLI-args-exist',
          "'--style-profile'" in _main_src and "'--pyq-index'" in _main_src)
    # ── A-DPROFILE (v2.21) ──
    import blueprint_core as _bcp
    _DL = ['Easy', 'Medium', 'Hard']
    _DC = {'exam_code': 'EX', 'total_questions': 4, 'difficulty_labels': _DL,
           'sections': [{'name': 'A', 'q_range': [1, 2]}, {'name': 'B', 'q_range': [3, 4]}]}
    def _o(st, co): return {'question_class': 'C-COMPUTATIONAL', 'deduction_steps': st, 'axiom_concepts': co,
                            'speed_hack_exists': False, 'derivation_confidence': 'full', 'is_negative': False,
                            'qtype': 'mcq', 'subtopic_id': 'S'}
    _P, _, _ = _bcp.dp_add_paper(None, source_file='EX_01-Jan-2025.docx', exam_config=_DC,
                                 questions={1: _o(0, 1), 2: _o(3, 1), 3: _o(5, 3), 4: _o(5, 3)})
    def _dp_run(profile, bp):
        _reset(); gate_dprofile({'profile': profile, 'blueprint': bp}); return RESULTS[-1]
    _BP = {'exam_code': 'EX', 'total_questions': 4, 'difficulty_labels': _DL, 'sections': _DC['sections']}
    check('A-DPROFILE-dormant', _dp_run({}, {})[0] == 'OK' and 'dormant' in _dp_run({}, {})[2])
    check('A-DPROFILE-clean-profile', _dp_run(_P, _BP)[0] == 'OK')
    import copy as _cp
    _Pbad = _cp.deepcopy(_P); _Pbad['papers']['01-Jan-2025']['questions']['1']['band'] = 'Hard'
    check('A-DPROFILE-band-mismatch', _dp_run(_Pbad, _BP)[0] == 'FAIL' and 're-bands' in _dp_run(_Pbad, _BP)[2])
    _Pbad = _cp.deepcopy(_P); _Pbad['papers']['01-Jan-2025']['questions']['3']['section'] = 'A'
    check('A-DPROFILE-section-mismatch', _dp_run(_Pbad, _BP)[0] == 'FAIL' and 'current map' in _dp_run(_Pbad, _BP)[2])
    _Pbad = _cp.deepcopy(_P); _Pbad['papers']['01-Jan-2025']['questions']['3']['section'] = 'Zeta'
    check('A-DPROFILE-section-unknown', _dp_run(_Pbad, _BP)[0] == 'FAIL' and 'is not a current section' in _dp_run(_Pbad, _BP)[2])
    _Pbad = _cp.deepcopy(_P); _Pbad['_meta']['exam_code'] = 'OTHER'
    check('A-DPROFILE-foreign-profile', _dp_run(_Pbad, _BP)[0] == 'FAIL' and 'belongs to' in _dp_run(_Pbad, _BP)[2])
    _Pbad = _cp.deepcopy(_P); _Pbad['papers']['01-Jan-2025']['q_total'] = 5
    check('A-DPROFILE-qtotal-mismatch', _dp_run(_Pbad, _BP)[0] == 'FAIL')
    _DS = {'mode': 'profile', 'chosen_by_section': {'A': {'Easy': 50, 'Medium': 50, 'Hard': 0}, 'B': {'Easy': 0, 'Medium': 0, 'Hard': 100}},
           'overrides_confirmed': []}
    _SCH = [{'mock': 1, 'simple': 1, 'medium': 1, 'hard': 2, 'by_section': {'A': {'Easy': 1, 'Medium': 1, 'Hard': 0}, 'B': {'Easy': 0, 'Medium': 0, 'Hard': 2}}}]
    check('A-DPROFILE-source-clean', _dp_run({}, {**_BP, 'difficulty_source': _DS, 'difficulty_schedule': _SCH})[0] == 'OK')
    check('A-DPROFILE-source-bad-mode', _dp_run({}, {**_BP, 'difficulty_source': {**_DS, 'mode': 'guess'}})[0] == 'FAIL')
    check('A-DPROFILE-source-sum', _dp_run({}, {**_BP, 'difficulty_source': {**_DS, 'chosen_by_section': {'A': {'Easy': 60, 'Medium': 50, 'Hard': 0}}}})[0] == 'FAIL')
    check('A-DPROFILE-source-profile-with-overrides', _dp_run({}, {**_BP, 'difficulty_source': {**_DS, 'overrides_confirmed': [{'section': 'A', 'band': 'Hard', 'recommended': 0, 'chosen': 30}]}})[0] == 'FAIL')
    check('A-DPROFILE-schedule-by-section-sum', _dp_run({}, {**_BP, 'difficulty_source': _DS,
          'difficulty_schedule': [{**_SCH[0], 'hard': 1}]})[0] == 'FAIL')
    check('A-DPROFILE-default-labels-and-exact-override-shape',
          _dp_run(_P, {k: v for k, v in _BP.items() if k != 'difficulty_labels'})[0] == 'OK'          # labels default
          and _dp_run({}, {**_BP, 'difficulty_source': {**_DS, 'mode': 'profile_confirmed',
                             'overrides_confirmed': [{'section': 'A', 'band': 'Hard', 'recommended': 0, 'chosen': 30}]}})[0] == 'OK'
          and _dp_run({}, {**_BP, 'difficulty_source': {**_DS, 'mode': 'profile_confirmed',
                             'overrides_confirmed': [{'section': 'A', 'band': 'Hard', 'recommended': 0}]}})[0] == 'FAIL'
          and _dp_run({}, {**_BP, 'difficulty_source': {**_DS, 'mode': 'profile_confirmed', 'overrides_confirmed': None}})[0] == 'OK')
    # ── v2.24: profile_harder mode + unscored-question consistency ──
    check('A-DPROFILE-harder-mode-clean', _dp_run({}, {**_BP, 'difficulty_source': {**_DS, 'mode': 'profile_harder'}, 'difficulty_schedule': _SCH})[0] == 'OK')
    check('A-DPROFILE-harder-mode-rejects-overrides',
          _dp_run({}, {**_BP, 'difficulty_source': {**_DS, 'mode': 'profile_harder',
                       'overrides_confirmed': [{'section': 'A', 'band': 'Hard', 'recommended': 0, 'chosen': 30}]}})[0] == 'FAIL')
    _PU, _st, _ = _bcp.dp_add_paper(None, source_file='EX_01-Jan-2025.docx', exam_config=_DC,
                                    questions={1: _o(0, 1), 2: _o(3, 1), 3: _o(5, 3)}, paper_positions=[1, 2, 3, 4],
                                    unscored_reasons={4: 'void figure'})
    check('A-DPROFILE-unscored-paper-clean', _st == 'added' and _dp_run(_PU, _BP)[0] == 'OK')
    _Pbad = _cp.deepcopy(_PU); _Pbad['papers']['01-Jan-2025']['q_scored'] = 4
    check('A-DPROFILE-unscored-qscored-mismatch', _dp_run(_Pbad, _BP)[0] == 'FAIL' and 'q_scored' in _dp_run(_Pbad, _BP)[2])
    _Pbad = _cp.deepcopy(_PU); _Pbad['papers']['01-Jan-2025']['unscored'] = {'3': 'x'}
    _Pbad2 = _cp.deepcopy(_PU); _Pbad2['papers']['01-Jan-2025']['unscored'] = {'9': 'x'}
    _Pbad3 = _cp.deepcopy(_PU); _Pbad3['papers']['01-Jan-2025']['unscored'] = {}
    check('A-DPROFILE-unscored-overlap-range-and-sum',
          'both scored and unscored' in _dp_run(_Pbad, _BP)[2]
          and 'outside 1..4' in _dp_run(_Pbad2, _BP)[2]
          and '!= q_total' in _dp_run(_Pbad3, _BP)[2])
    _Pold = _cp.deepcopy(_PU); _Pold['papers']['01-Jan-2025'].pop('q_scored'); _Pold['papers']['01-Jan-2025'].pop('unscored')
    check('A-DPROFILE-pre-v2.24-paper-without-keys-passes', _dp_run(_Pold, _BP)[0] == 'OK')
    # isolating fixtures (mutation-killers): each finding below is the ONLY one its fixture can raise
    _Pold5 = _cp.deepcopy(_Pold); _Pold5['papers']['01-Jan-2025']['q_total'] = 5            # no v2.24 keys → only the q_total line
    check('A-DPROFILE-qtotal-mismatch-isolated', _dp_run(_Pold5, _BP) == ('FAIL', 'A-DPROFILE', 'profile paper 01-Jan-2025: q_total 5 != total_questions 4 yet not excluded'))
    _Pmap = _cp.deepcopy(_P); _Pmap['papers']['01-Jan-2025']['unscored'] = 'x'                # fully-scored paper → only the not-a-map line
    check('A-DPROFILE-unscored-not-a-map-isolated', _dp_run(_Pmap, _BP) == ('FAIL', 'A-DPROFILE', 'profile paper 01-Jan-2025: unscored is not a map'))
    # ══════════════════════════════════════════════════════════════════════════
    # v2.31 (GAP-2026-10-09-PAPER-SIZE-SERIES-AGNOSTIC) — the registry is shared by
    # every series and every paper size. Each fixture marked [v2.30-FAILS] reproduces
    # a measured defect and fails on the v2.30 code.
    # identity helpers (mirror paper_pipeline.paper_prefix / paper_number)
    check('v231-identity-helpers',
          _ac_prefix('MOCK:M07') == 'MOCK' and _ac_prefix('SUBJ:Physics:03') == 'SUBJ:Physics'
          and _ac_prefix('TOPIC:Physics::Mechanics:12') == 'TOPIC:Physics::Mechanics'
          and _ac_prefix(None) is None and _ac_prefix('garbage') is None
          and _ac_number('MOCK:M07') == 7 and _ac_number('SUBJ:U:11') == 11
          and _ac_number('MOCK:M01-OLD') is None and _ac_number(None) is None
          and _ac_entry_pid({'mock': 3}) == 'MOCK:M03'
          and _ac_entry_pid({'mock': 3, 'paper_id': 'SUBJ:X:03'}) == 'SUBJ:X:03'
          and _ac_entry_pid({'mock': 'x'}) is None and _ac_entry_pid('x') is None
          and _this_paper_id({'blueprint': {'mocks': [{'mock': 1, 'paper_id': 'SUBJ:U:11'}]},
                              '_mockN': 1}) == 'SUBJ:U:11'
          and _this_paper_id({'blueprint': {}, '_mockN': 4}) == 'MOCK:M04'
          and _this_paper_id({'blueprint': {}, 'mock_n': 2}) == 'MOCK:M02'
          and _this_paper_id({'blueprint': {}}) is None)
    # ── A-DGATE: each record against ITS OWN paper's size ──
    def _dg31(records, bp_tq, cur_pid, mockN=1, **reg_extra):
        _reset()
        gate_dgate({'registry': dict({'difficulty_gate': records}, **reg_extra),
                    'blueprint': {'total_questions': bp_tq,
                                  'mocks': [{'mock': mockN, 'paper_id': cur_pid}]},
                    '_mockN': mockN})
        return [(l, m) for l, c, m in RESULTS if c == 'A-DGATE']
    _B120 = {'Easy': {'total': 40, 'agree': 30}, 'Medium': {'total': 50, 'agree': 40},
             'Hard': {'total': 30, 'agree': 20}}
    _M13 = {'status': 'DISCLOSED', 'repair_rounds_used': 0, 'bands': _B120, 'rework_qs': [3, 118]}
    _SL120 = [{'mock': 13, 'paper_id': 'MOCK:M13', 'questions_added': 120}]
    check('A-DGATE-v231-scoped-paper-beside-mock-verdict-OK [v2.30-FAILS]',
          [l for l, _ in _dg31({'MOCK:M13': _M13}, 40, 'SUBJ:U:01', session_log=_SL120)] == ['OK'])
    check('A-DGATE-v231-own-size-band-sum-still-FAILS',
          _dg31({'MOCK:M13': dict(_M13, bands={'Easy': {'total': 40, 'agree': 1}})}, 40,
                'SUBJ:U:01', session_log=_SL120)
          == [('FAIL', 'MOCK:M13: band totals sum to 40, its paper size is 120')])
    check('A-DGATE-v231-own-size-rework-range-still-FAILS',
          _dg31({'MOCK:M13': dict(_M13, rework_qs=[121])}, 40, 'SUBJ:U:01', session_log=_SL120)
          == [('FAIL', 'MOCK:M13: rework_qs [121] outside 1..120')])
    check('A-DGATE-v231-size-from-question-index',
          [l for l, _ in _dg31({'MOCK:M13': _M13}, 40, 'SUBJ:U:01', question_index=[
              {'mock': 13, 'paper_id': 'MOCK:M13', 'questions': [{}] * 120}])] == ['OK']
          and [l for l, _ in _dg31({'MOCK:M13': _M13}, 40, 'SUBJ:U:01', question_index=[
              {'mock': 13, 'paper_id': 'MOCK:M13', 'questions': [{}] * 100}])] == ['FAIL'])
    check('A-DGATE-v231-same-series-unledgered-uses-blueprint-total',
          [l for l, _ in _dg31({'MOCK:M13': _M13}, 120, 'MOCK:M14', mockN=14)] == ['OK']
          and [l for l, _ in _dg31({'MOCK:M13': _M13}, 100, 'MOCK:M14', mockN=14)] == ['FAIL'])
    check('A-DGATE-v231-pattern-change-old-mock-own-size [v2.30-FAILS]',
          [l for l, _ in _dg31({'MOCK:M01': {'status': 'DISCLOSED', 'repair_rounds_used': 0,
                                             'bands': {'Easy': {'total': 100, 'agree': 90}},
                                             'rework_qs': [100]}}, 120, 'MOCK:M21', mockN=21,
                               session_log=[{'mock': 1, 'paper_id': 'MOCK:M01',
                                             'questions_added': 100}])] == ['OK'])
    _unk = _dg31({'MOCK:M13': _M13}, 40, 'SUBJ:U:01')
    check('A-DGATE-v231-unsized-other-series-skipped-and-named [v2.30-FAILS]',
          [l for l, _ in _unk] == ['OK'] and 'size unknown' in _unk[0][1] and 'MOCK:M13' in _unk[0][1])
    check('A-DGATE-v231-legacy-key-keeps-v230-rule',
          [l for l, _ in _dg31({'13': _M13}, 100, 'MOCK:M14', mockN=14)] == ['FAIL']
          and [l for l, _ in _dg31({'13': _M13}, 120, 'MOCK:M14', mockN=14)] == ['OK'])
    check('A-DGATE-v231-unsized-illegal-status-still-FAILS',
          [l for l, _ in _dg31({'MOCK:M13': dict(_M13, status='FAILED')}, 40, 'SUBJ:U:01')] == ['FAIL'])
    # ── A-DUP: this paper's own stems are excluded only once it is committed ──
    _S_DUP = 'the capital of france is which city among these'
    _S1 = 'unrelated prior stem about rivers and lakes here'
    _S2 = 'a third stem regarding mountains volcanoes and deserts'
    def _dup31(stems, cur_pid, mockN, stem_text=_S_DUP, bp_tq=1, **reg_extra):
        def _b(d):
            d.add_paragraph(f'Q.1  {stem_text}')
            for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
                d.add_paragraph(f'{i}.  {o}')
        _pth = _mini_doc(tmp, _b); _reset()
        _st = _src_stub(tq=1)
        _st['registry'] = dict({'stem_texts': list(stems)}, **reg_extra)
        _st['blueprint'] = {'total_questions': bp_tq, 'mocks': [{'mock': mockN, 'paper_id': cur_pid}]}
        _st['_mockN'] = mockN
        _t, _bl = parse_blocks(Document(_pth)); gate_dup(_bl, _st)
        return [l for l, c, _ in RESULTS if c == 'A-DUP']
    _L1 = {'session_log': [{'mock': 1, 'paper_id': 'MOCK:M01', 'questions_added': 2}],
           'papers_completed': ['MOCK:M01'], 'mocks_completed': [1]}
    check('A-DUP-v231-precommit-sees-previous-papers-last-stem [v2.30-FAILS]',
          _dup31([_S1, _S_DUP], 'MOCK:M02', 2, **_L1) == ['FAIL'])
    check('A-DUP-v231-scoped-precommit-sees-mock-stems [v2.30-FAILS]',
          _dup31([_S1, _S_DUP], 'SUBJ:U:01', 1, **_L1) == ['FAIL'])
    _L2 = {'session_log': [{'mock': 1, 'paper_id': 'MOCK:M01', 'questions_added': 2},
                           {'mock': 2, 'paper_id': 'MOCK:M02', 'questions_added': 1}],
           'papers_completed': ['MOCK:M01', 'MOCK:M02'], 'mocks_completed': [1, 2]}
    check('A-DUP-v231-postcommit-own-stems-not-self-flagged',
          _dup31([_S1, _S2, _S_DUP], 'MOCK:M02', 2, **_L2) == ['OK'])
    check('A-DUP-v231-postcommit-still-catches-earlier-near-repeat',
          _dup31([_S1, _S_DUP + ' options', _S_DUP], 'MOCK:M02', 2, **_L2) == ['FAIL'])
    check('A-DUP-v231-own-slice-located-mid-ledger (rebuild of an older paper)',
          _dup31([_S_DUP, _S1, _S2], 'MOCK:M01', 1, stem_text=_S_DUP, bp_tq=1,
                 session_log=[{'mock': 1, 'paper_id': 'MOCK:M01', 'questions_added': 1},
                              {'mock': 2, 'paper_id': 'MOCK:M02', 'questions_added': 2}],
                 papers_completed=['MOCK:M01', 'MOCK:M02']) == ['OK'])
    check('A-DUP-v231-recommit-residue-not-self-flagged',
          _dup31([_S1, _S2, _S_DUP, _S_DUP], 'MOCK:M02', 2, **_L2) == ['OK'])
    check('A-DUP-v231-legacy-mocks_completed-only-tail-cut',
          _dup31([_S1, _S_DUP], 'MOCK:M02', 2, mocks_completed=[1, 2]) == ['OK']
          and _dup31([_S_DUP, _S1], 'MOCK:M02', 2, stem_text=_S_DUP, mocks_completed=[1, 2]) == ['FAIL'])
    check('v231-own-stem-slice',
          _own_stem_slice(_L2, 'MOCK:M02', 3) == ([(2, 3)], True)
          and _own_stem_slice(_L2, 'MOCK:M01', 3) == ([(0, 2)], True)
          and _own_stem_slice(_L2, 'MOCK:M09', 3) is None
          and _own_stem_slice(_L2, 'MOCK:M02', 4) == ([(3, 4)], False)   # inconsistent ledger: tail only
          and _own_stem_slice(_L2, 'MOCK:M01', 4) is None
          and _own_stem_slice({}, 'MOCK:M01', 4) is None)
    # an EXACT ledger: a copy of this paper's stem inside ANOTHER paper's slice is a
    # genuine cross-paper repeat (second independent review) — v2.31 must FAIL it
    check('A-DUP-v231-exact-ledger-cross-paper-exact-copy-FAILS',
          _dup31([_S_DUP, _S1, _S_DUP], 'MOCK:M02', 2, stem_text=_S_DUP,
                 session_log=[{'mock': 1, 'paper_id': 'MOCK:M01', 'questions_added': 2},
                              {'mock': 2, 'paper_id': 'MOCK:M02', 'questions_added': 1}],
                 papers_completed=['MOCK:M01', 'MOCK:M02']) == ['FAIL'])
    # a pre-v5.54 registry: ONE paper re-committed under the old append-only session_log
    # holds two entries — both builds are its own (independent review finding)
    _L3 = {'session_log': [{'mock': 1, 'paper_id': 'MOCK:M01', 'questions_added': 1},
                           {'mock': 2, 'paper_id': 'MOCK:M02', 'questions_added': 1},
                           {'mock': 1, 'paper_id': 'MOCK:M01', 'questions_added': 1}],
           'papers_completed': ['MOCK:M01', 'MOCK:M02']}
    check('v231-own-stem-slice-every-build-of-a-recommitted-paper',
          _own_stem_slice(_L3, 'MOCK:M01', 3) == ([(0, 1), (2, 3)], True)
          and _dup31([_S1, _S2, _S_DUP], 'MOCK:M01', 1, **_L3) == ['OK']
          and _dup31([_S1, _S_DUP, _S2], 'MOCK:M01', 1, stem_text=_S_DUP, **_L3) == ['FAIL'])
    # ── rc/di/figural manifests: THIS paper's entry by paper_id ──
    _ME = [{'mock': 1, 'paper_id': 'SUBJ:X:01', 'figural_qs': []},
           {'mock': 1, 'paper_id': 'MOCK:M01', 'figural_qs': ['4']},
           {'mock': 2, 'figural_qs': ['7']}]
    check('v231-manifest-picked-by-paper-id [v2.30-FAILS]',
          _pick_paper_entry(_ME, 'MOCK:M01', 1)['figural_qs'] == ['4']
          and _pick_paper_entry(_ME, 'SUBJ:X:01', 1)['figural_qs'] == []
          and _pick_paper_entry(_ME, 'MOCK:M02', 2)['figural_qs'] == ['7']
          and _pick_paper_entry(_ME, 'SUBJ:X:02', 2) is None
          and _pick_paper_entry(_ME, None, 2)['figural_qs'] == ['7']
          and _pick_paper_entry(None, 'MOCK:M01', 1) is None
          and _pick_paper_entry(_ME, 'MOCK:M02-CORRECTED', 2)['figural_qs'] == ['7']
          and _pick_paper_entry(_ME, 'SUBJ:X:0A', 2) is None)
    class _NS31:
        def __getattr__(self, _k):
            return None
    _a31 = _NS31()
    _rp = os.path.join(tmp, 'reg31.json'); _bpp = os.path.join(tmp, 'bp31.json')
    json.dump({'figural_manifests': _ME, 'di_manifests': [{'mock': 1, 'paper_id': 'SUBJ:X:01', 'di_qs': [9]}],
               'rc_manifests': [{'mock': 1, 'paper_id': 'SUBJ:X:01', 'passage_linked': [5]}]},
              open(_rp, 'w'))
    json.dump({'total_questions': 4, 'mocks': [{'mock': 1, 'paper_id': 'MOCK:M01'}]}, open(_bpp, 'w'))
    _a31.registry = _rp; _a31.blueprint = _bpp; _a31.mockN = 1
    _a31.profile = os.path.join(tmp, 'no_such_difficulty_profile.json')
    try:
        _s31 = load_sources(_a31); _ls_err = None
    except Exception as _e31:
        _s31 = {}; _ls_err = _e31
    check('v231-load_sources-absent-profile-is-not-a-crash [v2.30-FAILS]',
          _ls_err is None and _s31.get('profile') == {} and _s31.get('profile_path_absent') is True)
    check('v231-load_sources-reads-THIS-papers-manifests [v2.30-FAILS]',
          _ls_err is None and _s31.get('figural_qs') == {4} and _s31.get('figural_manifest_present') is True
          and _s31.get('di_manifest_present') is False and _s31.get('passage_linked') == set())
    _reset(); gate_dprofile({'profile': {}, 'blueprint': {}, 'profile_path_absent': True})
    check('A-DPROFILE-v231-absent-profile-dormant-and-says-so',
          RESULTS[-1][0] == 'OK' and 'absent' in RESULTS[-1][2])
    # ── A-DPROFILE: an exam-level profile beside a SCOPED blueprint ──
    _SBP = {'exam_code': 'EX', 'total_questions': 2, 'difficulty_labels': _DL,
            'sections': [{'name': 'U', 'q_range': [1, 2]}],
            'scope': {'level': 'subject', 'subject': 'U'},
            'mocks': [{'mock': 1, 'paper_id': 'SUBJ:U:01'}]}
    check('A-DPROFILE-v231-scoped-blueprint-profile-OK [v2.30-FAILS]',
          _dp_run(_P, _SBP)[0] == 'OK' and 'scoped paper' in _dp_run(_P, _SBP)[2])
    _reset(); gate_dprofile({'profile': _P, '_mockN': 1,
                             'blueprint': {k: v for k, v in _SBP.items() if k != 'scope'}})
    check('A-DPROFILE-v231-scoped-by-paper-id-alone-OK [v2.30-FAILS]', RESULTS[-1][0] == 'OK')
    _Prb = _cp.deepcopy(_P); _Prb['papers']['01-Jan-2025']['questions']['1']['band'] = 'Hard'
    check('A-DPROFILE-v231-scoped-still-rebands',
          _dp_run(_Prb, _SBP)[0] == 'FAIL' and 're-bands' in _dp_run(_Prb, _SBP)[2])
    check('A-DPROFILE-v231-scoped-unscored-bound-is-the-sittings-own-q_total',
          'outside 1..4' in _dp_run(_Pbad2, _SBP)[2]
          and _dp_run(_PU, _SBP)[0] == 'OK')
    check('A-DPROFILE-v231-mock-blueprint-unchanged',
          _dp_run(_Pold5, _BP)[0] == 'FAIL' and _dp_run(_P, {**_BP, 'scope': {'level': 'mock'}})[0] == 'OK')
    check('A-DPROFILE-is-wired-into-run_audit', 'gate_dprofile' in _runner and "'A-DPROFILE'" in _runner)
    try:
        import paper_pipeline as _pp_dg
        check('A-DGATE-mirror-equals-pp.DG_LEGAL_STATES',
              set(_pp_dg.DG_LEGAL_STATES) == _DG_LEGAL
              and tuple(_pp_dg.DG_DORMANT_REASONS) == _DG_DORMANT_REASONS
              and _pp_dg.DG_MAX_REPAIR_ROUNDS == _DG_MAX_ROUNDS)
        import blueprint_core as _bc_dg
        check('A-DGATE-pp-constants-mirror-blueprint_core',
              _bc_dg.DIFFICULTY_GATE_MAX_REPAIR_ROUNDS == _pp_dg.DG_MAX_REPAIR_ROUNDS
              and abs(_bc_dg.DIFFICULTY_GATE_MAX_DISAGREE_FRAC - _pp_dg.DG_DEFAULT_THRESHOLD) < 1e-9)
    except ImportError:
        check('A-DGATE-mirror-equals-pp.DG_LEGAL_STATES [paper_pipeline absent: skipped]', True)

    # QINDEX PARITY — gate_qindex is a deliberate second implementation of
    # paper_pipeline.validate_question_index (its docstring pins the reason: the
    # per-exam copy must gain no new import). Deliberate duplication is only safe
    # while the pair is asserted equal, exactly as LABEL-PARITY above. Absent
    # paper_pipeline is a SKIP — the auditor must run standalone (Context-2).
    try:
        import paper_pipeline as _pp_q
        _QCASES = [
            _QCLEAN,
            [_QCLEAN[0], {'q': 2, 'subtopic_id': 'Physics.Mechanics.Work',
                          'difficulty': 'Hard'}],
            _QCLEAN[:1],
            [_QCLEAN[0], {'q': 1, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Hard'}],
            [_QCLEAN[0], {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Tough'}],
        ]

        def _q_parity():
            for _c in _QCASES:
                _mine = [l for l, _, _ in _q_run(_q_reg(_c))] == ['OK']
                _theirs = _pp_q.validate_question_index(_q_reg(_c), _QBP, mock_n=1)[0]
                if _mine != _theirs:
                    return False
            return True
        try:
            _qp = _q_parity()
        except Exception:
            _qp = False
        check('A-QINDEX-PARITY-auditor-gate-matches-pp-validate', _qp)

        # QUOTA PARITY (check 6, GAP-2026-08-12-QINDEX-QUOTA-ENFORCEMENT) — the
        # same agreement requirement, now against _QBP6 (a schedule present).
        _Q6CASES = [
            _QCLEAN,   # matches the schedule exactly -> both OK
            [{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Medium'},
             {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Medium'}],  # wrong quota
        ]

        def _q6_parity():
            for _c in _Q6CASES:
                _mine = [l for l, _, _ in _q_run6(_q_reg(_c))] == ['OK']
                _theirs = _pp_q.validate_question_index(_q_reg(_c), _QBP6, mock_n=1)[0]
                if _mine != _theirs:
                    return False
            return True
        try:
            _q6p = _q6_parity()
        except Exception:
            _q6p = False
        check('A-QINDEX-QUOTA-PARITY-auditor-gate-matches-pp-validate', _q6p)
        # v2.39 — the check-6 count rule is mirrored in the thin core (CHECK AB): assert the pair equal
        _cb_rows = [{'difficulty': 'Easy'}, {'difficulty': 'Medium', 'difficulty_check': {'dl_rung': 'DR3', 'scheduled': 'Hard'}},
                    {'difficulty': 'Medium', 'difficulty_check': {'dl_rung': 'DR3', 'dr3_basis': {'target': 'Hard'}, 'scheduled': 'Easy'}},
                    {'difficulty': 'Medium', 'difficulty_check': {'dl_rung': 'DR3'}}, {'difficulty': 'Hard', 'difficulty_check': {'dl_rung': 'FORCED'}},
                    {'difficulty': 'Medium', 'difficulty_check': {'dl_rung': 'DR3', 'scheduled': 'Nope'}}, None, 7, {'difficulty_check': 'x'},
                    {'difficulty': 'Medium', 'difficulty_check': {'label_basis': {'kind': 'measured_majority', 'target': 'Hard'}}},
                    {'difficulty': 'Easy', 'difficulty_check': {'label_basis': {'kind': 'last_resort', 'target': 'Medium'}}}]
        import blueprint_core as _bc_cb
        check('v239-QINDEX-COUNT-BAND-PARITY-bc-equals-pp',
              all(_bc_cb.qindex_count_band(r, ['Easy', 'Medium', 'Hard']) == _pp_q.qindex_count_band(r, ['Easy', 'Medium', 'Hard'])
                  for r in _cb_rows))
    except ImportError:
        check('A-QINDEX-PARITY-skipped-standalone', True)

    # THIRD LEG: the P10 spec-inline preflight (Framework_MockTestExplain).
    #   paper_pipeline's header describes ONE CONTRACT AT FOUR INDEPENDENT SITES
    #   and says the drift risk is "held down by the A-QINDEX self-test agreement
    #   matrix (pp vs engine vs P10 predicate)". The fixture above compares only
    #   pp vs engine, so that claim was true of two sites out of three — the same
    #   shape as the "ONE implementation, imported by" claim it replaced. This
    #   leg makes it true. It is not decorative: P10 shipped in 2026.08.10.4
    #   MISSING the q-set coverage check, so an index of q=[1,1] had the right
    #   LENGTH, passed P10, and was certified clean while BOTH engine copies
    #   failed it — found only by running the three against each other.
    #   The spec's block is EXECUTED, not pattern-matched: a coverage rule that
    #   is merely mentioned in prose is not a rule.
    #   Absent spec = SKIP, like LABEL-PARITY: a per-exam auditor copy runs
    #   standalone (Context-2) with no Framework_*.md beside it.
    try:
        import textwrap as _tw
        _p10_spec = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                      'Framework_MockTestExplain.md'),
                         encoding='utf-8').read()
        _p10_src = _tw.dedent(
            _p10_spec.split('## P10 — REGISTRY-FK TRIPWIRE', 1)[1]
                     .split('```python', 1)[1].split('```', 1)[0]
                     .split('# Ledger↔index agreement', 1)[0])
        _p10_dir = tempfile.mkdtemp()
        # The block reads the exam's two artefacts by absolute project path;
        # redirect them at a fixture dir. If the spec ever renames that path the
        # substitution is a no-op, which would silently neuter this fixture — so
        # assert it bit rather than trusting it.
        # (INPUT-SOURCE-LAW: the block reads input_tray's folder, /tmp/fw_inputs.)
        _p10_run = _p10_src.replace('/tmp/fw_inputs/{EXAM}', _p10_dir + '/{EXAM}')
        check('A-QINDEX-P10-fixture-is-wired-to-the-fixture-dir',
              _p10_run != _p10_src and '/tmp/fw_inputs/' not in _p10_run
              and '/mnt/project/' not in _p10_run)

        # v2026.09.14.2 (REGISTRY-SOURCE-LAW): P10 no longer opens the registry by
        # path — it calls pp.resolve_registry, which reads its two lane directories
        # from paper_pipeline.RS_UPLOADS_DIR / RS_PROJECT_DIR AT CALL TIME. Redirect
        # both at the fixture (an empty uploads lane, the project lane = _p10_dir)
        # so the block still reads the fixture registry — and assert the seam bit.
        import paper_pipeline as _p10_pp
        _p10_up = tempfile.mkdtemp()
        _p10_lanes_keep = (_p10_pp.RS_UPLOADS_DIR, _p10_pp.RS_PROJECT_DIR)
        _p10_pp.RS_UPLOADS_DIR, _p10_pp.RS_PROJECT_DIR = _p10_up, _p10_dir
        with open(os.path.join(_p10_dir, 'E_registry.json'), 'w') as _fh:
            json.dump({'exam_code': 'E', 'question_index': []}, _fh)
        _p10_probe = _p10_pp.resolve_registry(
            'E', exists=os.path.exists,
            loader=lambda _q: json.load(open(_q, encoding='utf-8')))
        check('A-QINDEX-P10-resolver-lanes-redirected',
              _p10_probe['path'] == os.path.join(_p10_dir, 'E_registry.json')
              and _p10_probe['source'] == 'project')

        def _p10_ok(qs):
            with open(os.path.join(_p10_dir, 'E_blueprint.json'), 'w') as _fh:
                json.dump(_QBP, _fh)
            with open(os.path.join(_p10_dir, 'E_registry.json'), 'w') as _fh:
                json.dump({'exam_code': 'E', **(_q_reg(qs) if qs is not None
                                                 else {'question_index': []})}, _fh)
            try:
                # v2.12→: P10/0 (MockTestExplain v1.24.0) asserts trigger-N's
                # paper_slug == the uploaded docx's slug (PAPER_SLUG, bound at
                # P1 in a real session). The fixture supplies the MATCHING slug
                # for _QBP's mock 1 ('MOCK:M01' -> 'Mock01') so the identity
                # gate passes and the qindex cases below stay the variable
                # under test — and P10/0 itself is now execution-covered too.
                exec(compile(_p10_run, 'P10', 'exec'),
                     {'EXAM': 'E', 'N': 1, 'PAPER_SLUG': 'Mock01'})
                return True
            except SystemExit:
                return False

        def _p10_matrix():
            for _c in _QCASES + [_QCLEAN[:1] + [{'q': 3, 'subtopic_id': 'PHY.MECH.WORK',
                                                 'difficulty': 'Hard'}], None]:
                _reg2 = _q_reg(_c) if _c is not None else {'question_index': []}
                _e = [l for l, _, _ in _q_run(_reg2)] == ['OK']
                if _p10_ok(_c) != _e:
                    return False
            return True
        try:
            _p10_agrees = _p10_matrix()
        except Exception:
            _p10_agrees = False
        finally:
            _p10_pp.RS_UPLOADS_DIR, _p10_pp.RS_PROJECT_DIR = _p10_lanes_keep
        check('A-QINDEX-PARITY-P10-spec-preflight-matches-the-engine-gate',
              _p10_agrees)
    except (ImportError, FileNotFoundError, IndexError):
        check('A-QINDEX-PARITY-P10-skipped-standalone', True)

    # FOURTH LEG: MockDeliver S1-3's remediation classifier — the last of the
    #   four sites, and the only one whose output is a HUMAN INSTRUCTION rather
    #   than a verdict. Its W1 line is described as "safe to apply mechanically
    #   to the registry", so a leaf-rule that drifts from classify_unresolved
    #   does not fail loudly: it prints a confident PATCH pointing at the wrong
    #   subtopic, and the operator applies it. A W1 that should have been D
    #   (leaf present on two subtopics) is exactly that silent mis-repair.
    try:
        import paper_pipeline as _pp_c
        _md = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                'Framework_MockDeliver.md'), encoding='utf-8').read()
        _c_src = _tw.dedent('    if _unresolved:' + _md.split(
            '    if _unresolved:', 1)[1].split('Root-cause fix:', 1)[0] + '")')
        _CBP2 = {'subtopic_list': [{'subtopic_id': 'PHY.MECH.WORK'},
                                   {'subtopic_id': 'CHEM.THERMO.WORK'},
                                   {'subtopic_id': 'PHY.MECH.NEWTON'}]}
        _stale = {1: 'Physics.Mechanics.NEWTON',   # unique leaf   -> W1
                  2: 'X.Y.WORK',                   # leaf on two   -> D
                  3: 'PHY.MECH.ENERGYY'}           # no leaf       -> W2

        def _spec_report():
            _ns = {'_unresolved': dict(_stale), 'blueprint': _CBP2}
            try:
                exec(compile(_c_src, 'S1-3', 'exec'), _ns)
                return None                      # must STOP; a silent pass is a defect
            except SystemExit as _e:
                return str(_e)
        try:
            _msg = _spec_report()
            _spec_cls = {int(_m.group(1)): _m.group(2)
                         for _m in re.finditer(r'Q(\d+) \[(W1|W2|D)', _msg or '')}
            _pp_full = _pp_c.classify_unresolved(dict(_stale), _CBP2)
            _pp_cls = {_q: _v['cls'] for _q, _v in _pp_full.items()}
            # CLASS AGREEMENT IS NOT ENOUGH. The header pins "same leaf rule, same
            # difflib cutoff=0.5" — and a cutoff drift moves the CANDIDATES while
            # leaving every class untouched, so a class-only comparison passes
            # through it (measured: 0.5 -> 0.9 was invisible until this half was
            # added). The W2 line is a human-confirm list; wrong candidates there
            # are wrong advice, which is the failure mode of this site.
            _tgt_ok = all(
                (repr(_v['targets'][0]) in _msg) if _v['cls'] == 'W1'
                else (repr(_v['targets']) in _msg)
                for _q, _v in _pp_full.items())
            _c_agrees = (_spec_cls == _pp_cls
                         and _pp_cls == {1: 'W1', 2: 'D', 3: 'W2'}
                         and _pp_full[3]['targets']        # the W2 list must be non-empty,
                         and _tgt_ok)                      # or 'agreement' is two blanks
        except Exception:
            _c_agrees = False
        check('A-QINDEX-PARITY-S1-3-classifier-matches-classify_unresolved',
              _c_agrees)
    except (ImportError, FileNotFoundError, IndexError, NameError):
        check('A-QINDEX-PARITY-S1-3-skipped-standalone', True)

    # ══════════════════════════════════════════════════════════════════════════
    # 5i / 5j.  RELEASE C (v2.24.0) — TWO NEW GATES, BOTH AMBER BY CONSTRUCTION.
    # ══════════════════════════════════════════════════════════════════════════
    def _spec_verdict(specs):
        _reset(); gate_specfaith([], {'figure_specs': specs})
        return {c: (l, m) for l, c, m in RESULTS}

    def _sp(label1, label2=None, key='legend', q=1):
        _ser = [{'id': 's1', 'label': label1}]
        if label2 is not None:
            _ser.append({'id': 's2', 'label': label2})
        return {f'q{q}_problem.png': {'question': q, 'key_mode': key, 'series': _ser}}

    # 5i-1 — THE DEFECT. matplotlib defaults recorded as series labels. Measured on
    #        real output: ALL 57 specs of IIT_JAM_BIOTECHNOLOGY M01 carry them.
    check('SPECLABEL-generator-default-is-a-finding',
          _spec_verdict(_sp('Series 1', 'Series 2')).get('A-FIGSPECLABEL', (None,))[0] == 'WARN')

    # 5i-2 — AMBER, NEVER BLOCKING. A NEW gate may not halt a paper (v2.22.0):
    #        the deployed operator cannot adjudicate, so a first false positive
    #        would strand papers with nobody to release them.
    check('SPECLABEL-is-amber-not-blocking',
          _spec_verdict(_sp('Series 1', 'Series 2')).get('A-FIGSPECLABEL', (None,))[0] != 'FAIL')

    # 5i-3 — REAL LABELS ARE CLEAN. Without this the gate could be "achieved" by
    #        flagging every figure, which is the A-FIGCOMP defect one gate over.
    check('SPECLABEL-stem-meaningful-labels-clean',
          _spec_verdict(_sp('P', 'Q')).get('A-FIGSPECLABEL', (None,))[0] == 'OK')

    # 5i-4 — id-as-label is a placeholder too ('s1' labelled 's1').
    check('SPECLABEL-id-as-label-is-a-finding',
          _spec_verdict(_sp('s1', 's2')).get('A-FIGSPECLABEL', (None,))[0] == 'WARN')

    # 5i-5 — LEGACY DORMANT. Pre-v5.34 registry has no figure_specs; ~200 exams.
    check('SPECLABEL-no-specs-dormant',
          _spec_verdict({}).get('A-FIGSPECLABEL', (None, ''))[0] == 'OK')

    # 5i-6 — A SINGLE UNKEYED SERIES CANNOT MISLEAD ANYONE: no legend is printed,
    #        so its label is never read. 51 of the real paper's 57 figures are this.
    check('SPECLABEL-unkeyed-single-series-not-flagged',
          _spec_verdict(_sp('Series 1', None, key='none'))
          .get('A-FIGSPECLABEL', (None,))[0] == 'OK')

    def _dom_verdict(stem, opts):
        def _b(d):
            d.add_paragraph(f'Q.1  {stem}')
            for _i, _o in enumerate(opts, 1):
                d.add_paragraph(f'{_i}.  {_o}')
            d.add_paragraph('')
            _add_q(d, 2)
        _doc = Document(_mini_doc(tmp, _b)); _t, _bl = parse_blocks(_doc)
        _reset(); gate_optdomain(_bl, _src_stub(tq=2))
        return {c: (l, m) for l, c, m in RESULTS}

    # 5j-1 — THE DEFECT, as delivered: eccentricity of an ellipse with two values
    #        greater than 1 — impossible for ANY ellipse, so half the option set is
    #        eliminable without reading the figure.
    check('OPTDOMAIN-out-of-domain-distractors-are-a-finding',
          _dom_verdict('The eccentricity of this ellipse is:',
                       ['0.60', '0.80', '1.25', '1.67'])
          .get('A-OPTDOMAIN', (None,))[0] == 'WARN')

    # 5j-2 — AMBER, NEVER BLOCKING.
    check('OPTDOMAIN-is-amber-not-blocking',
          _dom_verdict('The eccentricity of this ellipse is:',
                       ['0.60', '0.80', '1.25', '1.67'])
          .get('A-OPTDOMAIN', (None,))[0] != 'FAIL')

    # 5j-3 — IN-DOMAIN OPTIONS ARE CLEAN.
    check('OPTDOMAIN-in-domain-option-set-clean',
          _dom_verdict('The eccentricity of this ellipse is:',
                       ['0.20', '0.45', '0.60', '0.80'])
          .get('A-OPTDOMAIN', (None,))[0] == 'OK')

    # 5j-4 — BOUNDS ARE EXCLUSIVE FOR AN ELLIPSE (e=1 is a parabola, e=0 a circle),
    #        INCLUSIVE for a probability. Getting this backwards would either miss
    #        the defect or fire on a legitimate p=0/p=1 option.
    check('OPTDOMAIN-bound-inclusivity-is-per-quantity',
          _dom_verdict('The eccentricity of this ellipse is:',
                       ['0.5', '0.7', '0.9', '1.0']).get('A-OPTDOMAIN', (None,))[0] == 'WARN'
          and _dom_verdict('The probability of the event is:',
                           ['0', '0.25', '0.5', '1']).get('A-OPTDOMAIN', (None,))[0] == 'OK')

    # 5j-5 — NON-NUMERIC OPTIONS ARE NEVER JUDGED. A stem may name a bounded
    #        quantity while its options carry units, ranges or words; parsing those
    #        as bare numbers would invent findings.
    check('OPTDOMAIN-non-numeric-options-ignored',
          _dom_verdict('The probability of the event is:',
                       ['one half', '0.25', '0.5', '1'])
          .get('A-OPTDOMAIN', (None, ''))[0] == 'OK')

    # 5j-6 — NO NAMED QUANTITY ⇒ DORMANT. An unbounded numeric answer must never
    #        be judged against a domain it does not have.
    check('OPTDOMAIN-unnamed-quantity-dormant',
          _dom_verdict('The value of the current is:',
                       ['1.25', '1.67', '2.50', '9.90'])
          .get('A-OPTDOMAIN', (None, ''))[0] == 'OK')

    # 5c — SEC-2: A-OPTREF must SEE a figural block's full option set. option_paras
    #      (OPT_RE) reported ONE option on a block rendering four; _label_paras
    #      reports four. Asserted as a COUNT PARITY with the option gates rather
    #      than only as a verdict, because the wrong verdict it enables (a figural
    #      stem whose escape option is itself an image) is rare while the predicate
    #      inconsistency is always present.
    def _b_fig_escape(d):
        d.add_paragraph('Q.1  Which figure fits? Select None of these if inapplicable.')
        d.add_paragraph('Problem Figure')
        for _i in range(1, 4):
            d.add_paragraph(f'{_i}.')
        d.add_paragraph('4.  None of these')
    _p5c = _mini_doc(tmp, _b_fig_escape)
    _t, _bl5c = parse_blocks(Document(_p5c))
    _s5c = _src_stub(tq=1); _s5c['rules_txt'] = ''
    _reset(); gate_optref(_bl5c, _s5c)
    check('OPTREF-sees-full-figural-option-set',
          len(_label_paras(_bl5c[0])) == 4
          and not any(c == 'A-OPTREF' and l == 'FAIL' for l, c, m in RESULTS))

    # 5. A-QNFIRST catches stimulus orphaned before the next Q.N
    def b_notfirst(d):
        _add_q(d, 1)                                   # Q.1 + options + blank
        d.add_paragraph(' '.join(['word'] * 60))       # passage orphaned before Q.2
        _add_q(d, 2)
    p = _mini_doc(tmp, b_notfirst); _reset()
    _t, bl = parse_blocks(Document(p)); gate_qnfirst(bl)
    check('A-QNFIRST-catch', any(c == 'A-QNFIRST' and l == 'FAIL' for l, c, _ in RESULTS))

    # 5b. A-MATCH-TABLE catches a MATCH question rendered WITHOUT a real table (v2.7.1)
    _MPAIRS = ('(A)-(I), (B)-(III), (C)-(IV), (D)-(II)', '(A)-(II), (B)-(IV), (C)-(III), (D)-(I)',
               '(A)-(IV), (B)-(III), (C)-(II), (D)-(I)', '(A)-(III), (B)-(I), (C)-(IV), (D)-(II)')
    def b_match_notable(d):
        d.add_paragraph('Q.1  Match List-I with List-II.')
        for i, o in enumerate(_MPAIRS, 1):
            d.add_paragraph(f'{i}.  {o}')
        d.add_paragraph('')
    p = _mini_doc(tmp, b_match_notable); _reset()
    _t, bl = parse_blocks(Document(p)); gate_match_table(bl, _src_stub(tq=1))
    check('A-MATCH-TABLE-catch', any(c == 'A-MATCH-TABLE' and l == 'FAIL' for l, c, _ in RESULTS))

    # 5c. A-MATCH-TABLE passes (dormant) when the MATCH body IS a real table
    def b_match_table(d):
        d.add_paragraph('Q.1  Match List-I with List-II.')
        tb = d.add_table(rows=2, cols=2)
        tb.cell(0, 0).text = '(A) Collagen'; tb.cell(0, 1).text = '(I) triple helix'
        tb.cell(1, 0).text = '(B) Keratin';  tb.cell(1, 1).text = '(II) coiled coil'
        for i, o in enumerate(_MPAIRS, 1):
            d.add_paragraph(f'{i}.  {o}')
        d.add_paragraph('')
    p = _mini_doc(tmp, b_match_table); _reset()
    _t, bl = parse_blocks(Document(p)); gate_match_table(bl, _src_stub(tq=1))
    check('A-MATCH-TABLE-pass', not any(c == 'A-MATCH-TABLE' and l == 'FAIL' for l, c, _ in RESULTS))

    # 6. A-FONT catches Arial run
    def b_arial(d):
        para = d.add_paragraph()
        run = para.add_run('Q.1  Stem'); run.font.name = 'Arial'
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_arial); _reset()
    gate_font(Document(p), _src_stub(tq=1))
    check('A-FONT-catch', any(c == 'A-FONT' and l == 'FAIL' for l, c, _ in RESULTS))

    # 7. A-ANSKEY catches an answer-key line
    def b_key(d):
        _add_q(d, 1); d.add_paragraph('Answer Key: Q.1 -> 2')
    p = _mini_doc(tmp, b_key); _reset()
    gate_anskey(Document(p))
    check('A-ANSKEY-catch', any(c == 'A-ANSKEY' and l == 'FAIL' for l, c, _ in RESULTS))

    # 8. A-SECHDR catches a body section header INSIDE a question block (KEYWORD form)
    def b_hdr2(d):
        d.add_paragraph('Q.1  Stem'); d.add_paragraph('SECTION A: Reasoning')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p2 = _mini_doc(tmp, b_hdr2); _reset()
    _t, bl2 = parse_blocks(Document(p2))
    gate_sechdr(bl2, Document(p2), {'sections': [{'name': 'Reasoning'}]})
    check('A-SECHDR-catch', any(c == 'A-SECHDR' and l == 'FAIL' for l, c, _ in RESULTS))

    # 8b. A-HEADER (inverted, v2.7): a title/info block BEFORE Q.1 → A-HEADER FAIL (strip).
    def b_hdr_preq1(d):
        d.add_paragraph('SSC CGL Tier 1 — Mock Test 1')
        d.add_paragraph('Total Questions: 100    |    Maximum Marks: 200    |    Time: 60 Minutes')
        _add_q(d, 1)
    p = _mini_doc(tmp, b_hdr_preq1); _reset()
    dh = Document(p); _t, blh = parse_blocks(dh)
    gate_header(dh, blh, _src_stub(tq=1))
    check('A-HEADER-catch', any(c == 'A-HEADER' and l == 'FAIL' for l, c, _ in RESULTS))

    # 8c. A-HEADER dormant (v2.7): the SAME pre-Q.1 block, but section_rules EXAM_STRUCTURE
    #     declares paper_header_block → the opt-in permits it → NO A-HEADER failure.
    _reset()
    sd = _src_stub(tq=1); sd['paper_header_block'] = True
    gate_header(dh, blh, sd)
    check('A-HEADER-dormant', not any(c == 'A-HEADER' and l == 'FAIL' for l, c, _ in RESULTS))

    # 8b. v1.5 — A-SECHDR catches a stray heading that IS a declared SECTION NAME (the case
    #     the keyword pattern missed — found by the mutation harness). "Quantitative Aptitude"
    #     as a body paragraph, matched against src['sections'], must FAIL.
    def b_hdr3(d):
        d.add_paragraph('Quantitative Aptitude')          # section-name header, no keyword
        d.add_paragraph('Q.1  Stem')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p3 = _mini_doc(tmp, b_hdr3); _reset()
    _t, bl3 = parse_blocks(Document(p3))
    gate_sechdr(bl3, Document(p3), {'sections': [{'name': 'Quantitative Aptitude'}]})
    check('A-SECHDR-name-catch', any(c == 'A-SECHDR' and l == 'FAIL' for l, c, _ in RESULTS))

    # 9. A-UNDERLINE-FAKE catches "(underlined: X)"
    def b_fakeu(d):
        d.add_paragraph('Q.1  Find the synonym of the underlined word. (underlined: brisk)')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_fakeu); _reset()
    _t, bl = parse_blocks(Document(p)); gate_underline(bl)
    check('A-UNDERLINE-catch', any(c.startswith('A-UNDERLINE') and l == 'FAIL'
                                   for l, c, _ in RESULTS))

    # 10. A-FRAC catches ASCII caret exponent
    def b_caret(d):
        d.add_paragraph('Q.1  If x^2 + 1 = 5 then x?')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_caret); _reset()
    _t, bl = parse_blocks(Document(p)); gate_frac_ascii(bl, _src_stub(tq=1, omml=True))
    check('A-FRAC-catch', any(c == 'A-FRAC' and l == 'FAIL' for l, c, _ in RESULTS))

    # 10b. A-SUBFLAT catches flat AND half-Unicode subscript notation (v2.17)
    def b_subflat(d):
        d.add_paragraph('Q.1  The e_g set of a t\u2082g complex is which of the following?')
        for i, o in enumerate(('d_xy', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_subflat); _reset()
    _t, bl = parse_blocks(Document(p)); gate_frac_ascii(bl, _src_stub(tq=1, omml=True))
    check('A-SUBFLAT-catch', any(c == 'A-SUBFLAT' and l == 'FAIL' for l, c, _ in RESULTS))

    # 10c. A-SUBFLAT passes a clean block (H\u2082O single trailing subscript is legal)
    def b_subclean(d):
        d.add_paragraph('Q.1  How many moles of H\u2082O and CO\u2082 are formed in the reaction?')
        for i in range(1, 5):
            d.add_paragraph(f'{i}.  {i} mol')
    p = _mini_doc(tmp, b_subclean); _reset()
    _t, bl = parse_blocks(Document(p)); gate_frac_ascii(bl, _src_stub(tq=1, omml=True))
    check('A-SUBFLAT-clean', not any(c == 'A-SUBFLAT' and l == 'FAIL' for l, c, _ in RESULTS))

    # 10d. v2.46 A-TYPESET (GAP-2026-11-21): a strict subject delivered without typeset maths is DISCLOSED (WARN, never
    # FAIL); the same paper typeset like the exam is clean; no plan / not final -> dormant; a chemistry subject never
    try:
        import blueprint_core as _bct10
        _pl10 = _bct10.math_typeset_plan(
            'MATH_TYPESET_PROFILE: {"schema":1,"section":"Maths","n":300,"omml_q_share":0.8,"omml_per_q":2.0,'
            '"display_per_q":0.3,"arms":["A1"],"mode":"strict"}\n',
            {'subtopic_list': [{'subtopic_id': 'm.a', 'section': 'Maths'}, {'subtopic_id': 'c.a', 'section': 'Organic Chemistry'}]})
    except Exception:                                   # noqa: BLE001
        _pl10 = None
    _om10 = ('<m:oMathPara xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:oMath><m:r><m:t>x'
             '</m:t></m:r></m:oMath></m:oMathPara>')

    def b_ts(d, typeset):
        from docx.oxml import parse_xml as _px10
        for q in range(1, 6):
            p = d.add_paragraph(f'Q.{q}  Let x be real; then ')
            if typeset:
                p._p.append(_px10(_om10))
                p._p.append(_px10('<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">'
                                  '<m:r><m:t>y</m:t></m:r></m:oMath>'))
            for i in range(1, 5):
                d.add_paragraph(f'{i}.  {i}')

    def _ts_run(typeset, final=True, plan=_pl10, sid='m.a'):
        p = _mini_doc(tmp, lambda d: b_ts(d, typeset)); _reset()
        _t, bl = parse_blocks(Document(p))
        st = _src_stub(tq=5, omml=True)
        if plan is not None:
            st['math_typeset'] = plan
            st['subtopic_by_qnum'] = {str(q): sid for q in range(1, 6)}
        gate_typeset(bl, st, final)
        return [(l, c, m) for l, c, m in RESULTS if c == 'A-TYPESET']
    _r10a, _r10b = _ts_run(False), _ts_run(True)
    # 10e. v2.47 (GAP-2026-11-21-A3-OMML-PARITY): --item-texts 'paras' keep an equation's structure (1/2 is never '12')
    def b_a3(d):
        from docx.oxml import parse_xml as _pxa3
        d.add_paragraph('Q.1  Find p.')
        p = d.add_paragraph('1.  ')
        p._p.append(_pxa3('<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:f><m:num>'
                          '<m:r><m:t>1</m:t></m:r></m:num><m:den><m:r><m:t>2</m:t></m:r></m:den></m:f></m:oMath>'))
        for i in range(2, 5):
            d.add_paragraph(f'{i}.  {i}')
    _pa3 = _mini_doc(tmp, b_a3)
    _ta3, _bla3 = parse_blocks(Document(_pa3))
    _sa3 = _block_struct_paras(_bla3[0])
    check('A3-item-texts-structured', _sa3[:2] == ['q.1 find p.', '1. ⟨f ⟨ 1 ⟩/⟨ 2 ⟩'] and len(_sa3) == 5
          and ' '.join(para_text(x) for x in _bla3[0].paras).count('12') == 1 and _block_struct_paras(None) == [])
    check('A-TYPESET-shortfall-disclosed', _pl10 is not None and len(_r10a) == 1 and _r10a[0][0] == 'WARN'
          and _r10a[0][2].startswith('AMBER — A-TYPESET: Maths 0 of 5 questions carry typeset maths')
          and 'disclosed' in _r10a[0][2])
    check('A-TYPESET-clean-and-dormant', len(_r10b) == 1 and _r10b[0][0] == 'OK'
          and _ts_run(False, final=False) == [] and _ts_run(False, plan=None) == []
          and _ts_run(False, sid='c.a') == [] and 'A-TYPESET' not in getattr(_bct10, 'NF_DISCLOSE_GATES', ('A-TYPESET',)))
    # 10f. v2.48 (GAP-2026-11-26-RENDER-PARITY): the block detail ('body' / 'rows' / 'pictures') and A-RENDER-PARITY —
    # a reviewed statement missing from print is an AMBER WARN naming the question; a matching block is OK; dormant
    # without the sidecar (--key) or before the final phase; never a FAIL
    _rp_lead = 'The aldehyde is treated under the conditions (A)–(C) below. The reactions that take place are'
    _rp_c = ['(A) Cannizzaro reaction.', '(B) Aldol self-condensation.', '(C) Benzoin condensation.']
    _rp_o = ['A only', 'B and C only', 'A and C only', 'A and B only']

    def _rp_run(lines, key=True, final=True):
        def b_rp(d):
            d.add_paragraph('Q.1  ' + _rp_lead)
            for x in lines:
                d.add_paragraph(x)
            for i, o in enumerate(_rp_o, 1):
                d.add_paragraph(f'{i}.  {o}')
            t = d.add_table(rows=1, cols=2)
            t.rows[0].cells[0].text = 'I. limonene'
            t.rows[0].cells[1].text = 'P. farnesyl'
        p = _mini_doc(tmp, b_rp); _reset()
        _t, bl = parse_blocks(Document(p))
        st = _src_stub(tq=1)
        st['concept_map'] = {'1': {'stem_text': _rp_lead + '\n' + '\n'.join(_rp_c), 'option_texts': _rp_o,
                                   'list_columns': [['I. limonene'], ['P. farnesyl']]}}
        if key:
            st['rpar_from_key'] = True
        gate_render_parity(bl, st, final)
        return bl, [(l, c, m) for l, c, m in RESULTS if c == 'A-RENDER-PARITY']
    _rpb, _rpa = _rp_run(_rp_c[:1])
    _rpdet = _block_struct_detail(_rpb[0])
    check('A-RENDER-PARITY-missing-statement-warned', len(_rpa) == 1 and _rpa[0][0] == 'WARN'
          and _rpa[0][2].startswith('AMBER — ') and 'Q1:' in _rpa[0][2] and 'aldol' in _rpa[0][2])
    check('A-RENDER-PARITY-clean-and-dormant', _rp_run(_rp_c)[1] == [('OK', 'A-RENDER-PARITY',
                                                                    'every printed block shows its reviewed record')]
          and _rp_run(_rp_c[:1], key=False)[1] == [] and _rp_run(_rp_c[:1], final=False)[1] == [])
    check('A3-item-texts-detail', _rpdet.get('rows') == [[{'t': 'i. limonene', 'pic': False},
                                                         {'t': 'p. farnesyl', 'pic': False}]]
          and _rpdet.get('pictures') == 0 and _rpdet.get('body', [''])[0].startswith('q.1 the aldehyde')
          and _block_struct_detail(None) == {})

    # 11. A-STIMORPHAN catches a passage-reference with no embedded stimulus
    def b_orphan(d):
        d.add_paragraph('Q.1  According to the passage, what is the tone?')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_orphan); _reset()
    _t, bl = parse_blocks(Document(p)); gate_stimorphan(bl, _src_stub(tq=1))
    check('A-STIMORPHAN-catch', any(c == 'A-STIMORPHAN' and l == 'FAIL' for l, c, _ in RESULTS))

    # 12. A-STIMORPHAN passes when a long passage is embedded
    def b_embed(d):
        long = ' '.join(['word'] * 60)
        d.add_paragraph('Q.1  Read the following passage and answer the question. ' + long)
        d.add_paragraph('What is the tone?')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_embed); _reset()
    _t, bl = parse_blocks(Document(p)); gate_stimorphan(bl, _src_stub(tq=1))
    check('A-STIMORPHAN-pass', not any(c == 'A-STIMORPHAN' and l == 'FAIL'
                                       for l, c, _ in RESULTS))

    # 13. A-ENCODING catches U+FFFD
    def b_fffd(d):
        d.add_paragraph('Q.1  Bad char � here')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_fffd); _reset()
    gate_encoding_script(Document(p), _src_stub(tq=1))
    check('A-ENCODING-catch', any(c == 'A-ENCODING' and l == 'FAIL' for l, c, _ in RESULTS))

    # 14. A-SCRIPT passes Devanagari when language=hindi, fails when english
    def b_dev(d):
        d.add_paragraph('Q.1  प्रश्न यहाँ है')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_dev)
    _reset(); gate_encoding_script(Document(p), _src_stub(tq=1, lang='english'))
    eng_fail = any(c == 'A-SCRIPT' and l == 'FAIL' for l, c, _ in RESULTS)
    _reset(); gate_encoding_script(Document(p), _src_stub(tq=1, lang='hindi'))
    hin_ok = not any(c == 'A-SCRIPT' and l == 'FAIL' for l, c, _ in RESULTS)
    check('A-SCRIPT-lang-aware', eng_fail and hin_ok)

    # 15. A-DUP catches a stem repeated from a prior mock
    def b_dupstem(d):
        d.add_paragraph('Q.1  The capital of France is which city among these')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_dupstem); _reset()
    src = _src_stub(tq=1)
    src['registry'] = {'stem_texts': ['the capital of france is which city among these',
                                      'unrelated prior stem about rivers and lakes here']}
    # prior = all but trailing tq(=1) → first entry is prior
    _t, bl = parse_blocks(Document(p)); gate_dup(bl, src)
    check('A-DUP-catch', any(c == 'A-DUP' and l == 'FAIL' for l, c, _ in RESULTS))

    # 16. A-MATHRASTER name-contract: math-token names flagged, generic names not
    check('A-MATHRASTER-regex', bool(MATH_TOKEN_NAME.search('q55_e1.png'))
          and not MATH_TOKEN_NAME.search('Picture 3'))

    # 17. A-OPTREF catches missing escape option
    def b_optref(d):
        d.add_paragraph('Q.1  Identify the error; if there is no error select the last option.')
        for i, o in enumerate(('Part A', 'Part B', 'Part C', 'Part D'), 1):
            d.add_paragraph(f'{i}.  {o}')   # no "No error" option
    p = _mini_doc(tmp, b_optref); _reset()
    _t, bl = parse_blocks(Document(p)); gate_optref(bl, _src_stub(tq=1))
    check('A-OPTREF-catch', any(c == 'A-OPTREF' and l == 'FAIL' for l, c, _ in RESULTS))

    # 18. block parser merges OMML text (pure-math stem not seen empty)
    check('omml-merge-helper', callable(para_text))

    # 19. A-SCRIPT: accented Latin (cafe/resume) NOT flagged on an english exam
    def b_acc(d):
        d.add_paragraph('Q.1  The café served a résumé with naïve charm.')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_acc); _reset()
    gate_encoding_script(Document(p), _src_stub(tq=1, lang='english'))
    check('A-SCRIPT-accented-latin-ok', not any(c == 'A-SCRIPT' and l == 'FAIL'
                                                for l, c, _ in RESULTS))

    # 20. A-SCRIPT: Greek math symbols NOT flagged on an english exam
    def b_grk(d):
        d.add_paragraph('Q.1  If α + β = θ then θ = ?')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_grk); _reset()
    gate_encoding_script(Document(p), _src_stub(tq=1, lang='english'))
    check('A-SCRIPT-greek-ok', not any(c == 'A-SCRIPT' and l == 'FAIL'
                                       for l, c, _ in RESULTS))

    # 21. A-ZIP: rels parsing is attribute-ORDER-INDEPENDENT (Target before Id)
    rels_tf = '<Relationship Target="media/image1.png" Type="x" Id="rId9"/>'
    rel_map = {}
    for tag in re.findall(r'<Relationship\b[^>]*/?>', rels_tf):
        idm = re.search(r'\bId="([^"]+)"', tag); tgm = re.search(r'\bTarget="([^"]+)"', tag)
        if idm and tgm:
            rel_map[idm.group(1)] = tgm.group(1)
    check('A-ZIP-attr-order', rel_map.get('rId9') == 'media/image1.png')

    # 22. A-OPTN: an enumerated passage point before the options does NOT inflate
    #     the option count (trailing-oc extraction)
    def b_enum(d):
        d.add_paragraph('Q.1  Read the data.')
        d.add_paragraph('1.  earlier enumerated passage point that is not an option')
        d.add_paragraph('Which is correct?')
        for i, o in enumerate(('Opt1', 'Opt2', 'Opt3', 'Opt4'), 1):
            d.add_paragraph(f'{i}.  {o}')
    p = _mini_doc(tmp, b_enum); _reset()
    _t, bl = parse_blocks(Document(p)); gate_options(bl, _src_stub(tq=1))
    check('A-OPTN-enum-no-false', not any(c == 'A-OPTN' and l == 'FAIL'
                                          for l, c, _ in RESULTS))

    # 23. A-OPTN passes figural bare-label image options; roman + alpha label sets
    def b_fig(d):
        d.add_paragraph('Q.1  Select the figure.')
        for i in range(1, 5):
            d.add_paragraph(f'{i}.')          # bare label (image would follow)
    p = _mini_doc(tmp, b_fig); _reset()
    _t, bl = parse_blocks(Document(p)); gate_options(bl, _src_stub(tq=1))
    fig_ok = not any(c == 'A-OPTN' and l == 'FAIL' for l, c, _ in RESULTS)
    def b_rom(d):
        d.add_paragraph('Q.1  Pick.')
        for lab in ('i', 'ii', 'iii', 'iv'):
            d.add_paragraph(f'{lab}.  t{lab}')
    p = _mini_doc(tmp, b_rom); _reset()
    _t, bl = parse_blocks(Document(p))
    s2 = _src_stub(tq=1); s2['opt_label_fmt'] = 'i/ii/iii/iv'
    gate_options(bl, s2)
    rom_ok = not any(l == 'FAIL' for l, c, _ in RESULTS)
    check('A-OPTN-figural+roman', fig_ok and rom_ok)

    # 24. A-MSQ-INSTR (machine): a section expecting 1 multi Q but 0 instruction-carrying
    #     stems → FAIL (a multi Q is missing its select-instruction).
    def b_msq_missing(d):
        _add_q(d, 1, stem='Which of the following are prime?')   # multi expected, NO instruction
    p = _mini_doc(tmp, b_msq_missing); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1)
    s['expected_multi_by_section'] = {'S1': 1}
    s['msq_instruction_phrases'] = ['one or more', 'may be correct']
    s['sections'] = [{'name': 'S1', 'q_range': [1, 1], 'total_qs': 1}]
    gate_msq_instr(bl, s)
    check('A-MSQ-INSTR-catch', any(c == 'A-MSQ-INSTR' and l == 'FAIL' for l, c, _ in RESULTS))

    # 25. A-MSQ-INSTR passes when the multi Q carries its instruction in the Q.N line.
    def b_msq_ok(d):
        _add_q(d, 1, stem='Which of the following are prime? (One or more options may be correct)')
    p = _mini_doc(tmp, b_msq_ok); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1)
    s['expected_multi_by_section'] = {'S1': 1}
    s['msq_instruction_phrases'] = ['one or more', 'may be correct']
    s['sections'] = [{'name': 'S1', 'q_range': [1, 1], 'total_qs': 1}]
    gate_msq_instr(bl, s)
    check('A-MSQ-INSTR-pass', not any(c == 'A-MSQ-INSTR' and l == 'FAIL' for l, c, _ in RESULTS))

    # 26. A-MSQ-INSTR is DORMANT when the blueprint declares no multi subtopics.
    def b_single(d): _add_q(d, 1)
    p = _mini_doc(tmp, b_single); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1); s['expected_multi_by_section'] = {}
    gate_msq_instr(bl, s)
    check('A-MSQ-INSTR-dormant', not any(c == 'A-MSQ-INSTR' and l == 'FAIL' for l, c, _ in RESULTS))

    # 27. A-ANSKEY catches a SET-valued key leak ("Q.1 -> 1,2,4"), not just single-digit.
    def b_setkey(d):
        _add_q(d, 1); d.add_paragraph('Answer Key: Q.1 -> 1,2,4')
    p = _mini_doc(tmp, b_setkey); _reset()
    gate_anskey(Document(p))
    check('A-ANSKEY-setleak-catch', any(c == 'A-ANSKEY' and l == 'FAIL' for l, c, _ in RESULTS))

    # 28. empty document does not crash any gate
    def b_empty(d):
        pass  # CLASS: J — inert test fixture: builds an empty doc for the self-test.
              # No tool call and no model agency at all; tagged so C6 has a verdict.
    p = _mini_doc(tmp, b_empty); _reset()
    try:
        mm = gate_zip(p); doc = Document(p); _t, bl = parse_blocks(doc)
        st = _src_stub(tq=0)
        for fn in (lambda: gate_structure(bl, st), lambda: gate_options(bl, st),
                   lambda: gate_qnfirst(bl), lambda: gate_blanksep(doc, bl),
                   lambda: gate_font(doc, st), lambda: gate_sechdr(bl, doc, st),
                   lambda: gate_anskey(doc), lambda: gate_stimorphan(bl, st),
                   lambda: gate_underline(bl), lambda: gate_omml(doc, st, True),
                   lambda: gate_frac_ascii(bl, st), lambda: gate_images(bl, st, mm),
                   lambda: gate_optref(bl, st), lambda: gate_encoding_script(doc, st),
                   lambda: gate_dup(bl, st), lambda: gate_header(doc, bl, st),
                   lambda: gate_nat(bl, st)):
            fn()
        empty_ok = True
    except Exception:
        empty_ok = False
    check('empty-doc-no-crash', empty_ok)

    # 29. A-NAT-NOOPT (machine): a Q the registry marks NAT (options_by_q=0) that RENDERS
    #     options → FAIL (a numerical question must carry none).
    def b_nat_hasopts(d):
        _add_q(d, 1, stem='Find the value. Enter your answer as a numerical value.')
    p = _mini_doc(tmp, b_nat_hasopts); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1); s['nat_present'] = True; s['options_by_q'] = {'1': 0}
    gate_nat(bl, s)
    check('A-NAT-NOOPT-catch', any(c == 'A-NAT-NOOPT' and l == 'FAIL' for l, c, _ in RESULTS))

    # 29b. OBQ-PAPERID-KEY (v2.16, GAP-2026-08-24-OPTIONS-BY-Q-SERIES-COLLISION):
    # load_sources reads registry.options_by_q by paper_id FIRST (the final_assembly
    # v5.56 authority) and falls back to the legacy ordinal key only when absent.
    import types as _obq_types
    _obq_dir = tempfile.mkdtemp()
    _obq_bp = {'exam_code': 'E', 'total_questions': 2, 'sections': [], 'subtopic_list': [],
               'marking_scheme': [], 'mocks': [{'mock': 1, 'paper_id': 'MOCK:M01'}]}
    with open(os.path.join(_obq_dir, 'b.json'), 'w') as _fh: json.dump(_obq_bp, _fh)
    _obq_args = _obq_types.SimpleNamespace(blueprint=os.path.join(_obq_dir, 'b.json'),
                                           registry=os.path.join(_obq_dir, 'r.json'),
                                           manifest=None, rules=None, key=None, mockN=1)
    with open(_obq_args.registry, 'w') as _fh:
        json.dump({'options_by_q': {'MOCK:M01': {'1': 0, '2': 4}, '1': {'1': 4, '2': 4}}}, _fh)
    _obq_first = load_sources(_obq_args)['options_by_q']
    with open(_obq_args.registry, 'w') as _fh:
        json.dump({'options_by_q': {'1': {'1': 4, '2': 4}}}, _fh)
    _obq_legacy = load_sources(_obq_args)['options_by_q']
    check('OBQ-PAPERID-KEY-first-then-ordinal',
          _obq_first == {'1': 0, '2': 4} and _obq_legacy == {'1': 4, '2': 4})

    # 30. A-NAT-NOOPT passes when the NAT Q renders zero options.
    def b_nat_noopts(d):
        _add_q(d, 1, opts=(), stem='Find the value. Enter your answer as a numerical value.')
    p = _mini_doc(tmp, b_nat_noopts); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1); s['nat_present'] = True; s['options_by_q'] = {'1': 0}
    gate_nat(bl, s)
    check('A-NAT-NOOPT-pass', not any(c == 'A-NAT-NOOPT' and l == 'FAIL' for l, c, _ in RESULTS))

    # 31. A-NAT-NOOPT is DORMANT when the blueprint declares no numerical subtopics.
    def b_nat_dormant(d): _add_q(d, 1)
    p = _mini_doc(tmp, b_nat_dormant); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1)   # nat_present default false; options_by_q empty
    gate_nat(bl, s)
    check('A-NAT-NOOPT-dormant', not any(c == 'A-NAT-NOOPT' and l == 'FAIL' for l, c, _ in RESULTS))

    # 32. A-NAT-INSTR (machine): a section expecting 1 NAT Q but 0 instruction-carrying
    #     stems → FAIL (a numerical Q is missing its numerical-entry instruction).
    def b_nat_missing(d):
        _add_q(d, 1, opts=(), stem='Find the value of x.')
    p = _mini_doc(tmp, b_nat_missing); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1)
    s['expected_nat_by_section'] = {'S1': 1}
    s['nat_instruction_phrases'] = ['numerical value', 'enter your answer']
    s['sections'] = [{'name': 'S1', 'q_range': [1, 1], 'total_qs': 1}]
    gate_nat(bl, s)
    check('A-NAT-INSTR-catch', any(c == 'A-NAT-INSTR' and l == 'FAIL' for l, c, _ in RESULTS))

    # 33. A-NAT-INSTR passes when the NAT Q carries its instruction in the Q.N line.
    def b_nat_ok(d):
        _add_q(d, 1, opts=(), stem='Find the value of x. Enter your answer as a numerical value.')
    p = _mini_doc(tmp, b_nat_ok); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1)
    s['expected_nat_by_section'] = {'S1': 1}
    s['nat_instruction_phrases'] = ['numerical value', 'enter your answer']
    s['sections'] = [{'name': 'S1', 'q_range': [1, 1], 'total_qs': 1}]
    gate_nat(bl, s)
    check('A-NAT-INSTR-pass', not any(c == 'A-NAT-INSTR' and l == 'FAIL' for l, c, _ in RESULTS))

    # 34. A-NAT-INSTR is DORMANT when the blueprint declares no numerical subtopics.
    def b_nat_dormant2(d): _add_q(d, 1)
    p = _mini_doc(tmp, b_nat_dormant2); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1); s['expected_nat_by_section'] = {}
    gate_nat(bl, s)
    check('A-NAT-INSTR-dormant', not any(c == 'A-NAT-INSTR' and l == 'FAIL' for l, c, _ in RESULTS))

    # 35. A-NAT-GRADE (machine, v2.8): sidecar's own nat_grading_value does NOT match a
    #     fresh derive_nat_grading() re-run on the sidecar's own nat_value/ca_range/
    #     stem_precision -> FAIL (e.g. Step 7 stored '3e-9' instead of the correct '3').
    def b_grade_bad(d):
        _add_q(d, 1, opts=(), stem='Find the rate. Enter your answer as a numerical value.')
    p = _mini_doc(tmp, b_grade_bad); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1); s['nat_present'] = True
    s['concept_map'] = {'1': {'qtype': 'nat', 'ca_range': None,
                               'nat_grading_type': 'positive_integer',
                               'nat_grading_value': '3e-9', 'stem_precision': None}}
    s['answers'] = {'1': 3}
    gate_nat(bl, s)
    check('A-NAT-GRADE-catch', any(c == 'A-NAT-GRADE' and l == 'FAIL' for l, c, _ in RESULTS))

    # 36. A-NAT-GRADE passes when the sidecar's grading value matches a fresh re-run,
    #     including the stem_precision-driven decimal_fixed branch (round-half-up, padded).
    def b_grade_ok(d):
        _add_q(d, 1, opts=(), stem='Find the value. Round off to two decimal places.')
    p = _mini_doc(tmp, b_grade_ok); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1); s['nat_present'] = True
    s['concept_map'] = {'1': {'qtype': 'nat', 'ca_range': None,
                               'nat_grading_type': 'decimal_fixed',
                               'nat_grading_value': '3.00', 'stem_precision': 2}}
    s['answers'] = {'1': 3}
    gate_nat(bl, s)
    check('A-NAT-GRADE-pass', not any(c == 'A-NAT-GRADE' and l == 'FAIL' for l, c, _ in RESULTS))

    # 36a-36c. v2.21.6 — A-NAT-GRADE INCOMPLETENESS CLOSURE. Fixtures 35/36 cover
    #     only the MISMATCH and the happy path. Three further findings could each be
    #     deleted with every test still green: missing nat_value, missing
    #     nat_grading_value, and a re-derivation that RAISES. This gate guards the
    #     exact string the delivery portal ingests to auto-grade a numerical
    #     question, so a silent failure here is WRONG MARKS, not a wrong-looking
    #     paper — the same class as the A-OPTORDER anchor defect.
    def _b_nat_stem(d):
        _add_q(d, 1, opts=(), stem='Find the value. Enter your answer as a numerical value.')
    def _grade_verdict(entry, answers):
        _p = _mini_doc(tmp, _b_nat_stem)
        _t, _bl = parse_blocks(Document(_p))
        _s = _src_stub(tq=1); _s['nat_present'] = True
        _s['concept_map'] = {'1': dict(entry)}
        _s['answers'] = dict(answers)
        _reset(); gate_nat(_bl, _s)
        return next((m for l, c, m in RESULTS
                     if c == 'A-NAT-GRADE' and l == 'FAIL'), None)
    _GOOD = {'qtype': 'nat', 'ca_range': None, 'nat_grading_type': 'positive_integer',
             'nat_grading_value': '3', 'stem_precision': None}

    # 36a — the sidecar carries answers, but NONE for a question it calls NAT.
    #       (An entirely EMPTY answers map makes the whole gate dormant by design —
    #       Step 8 gets no key unless --key is supplied — so the reachable defect is
    #       a PARTIAL sidecar: answers present, this question's value missing.)
    #       Nothing can be re-derived, so the grading string is unverifiable and must
    #       be reported, never skipped silently.
    _m36a = _grade_verdict(_GOOD, {'2': 5})
    check('NAT-GRADE-missing-nat-value-is-a-finding',
          _m36a is not None and 'nat_value missing' in _m36a)

    # 36b — the sidecar carries a value but NO nat_grading_value. The portal would
    #       receive nothing to match against; every candidate scores zero on this Q.
    _e36b = dict(_GOOD); _e36b['nat_grading_value'] = None
    _m36b = _grade_verdict(_e36b, {'1': 3})
    check('NAT-GRADE-missing-grading-value-is-a-finding',
          _m36b is not None and 'nat_grading_value missing' in _m36b)

    # 36c — the re-derivation RAISES (an inverted ca_range, lo > hi, which
    #       derive_nat_grading rejects). The exception must become a NAMED FINDING,
    #       not propagate and not be swallowed: an un-derivable grading value is a
    #       real Step-7 defect and the run must say so.
    _e36c = dict(_GOOD); _e36c['ca_range'] = (9, 1)
    _e36c['nat_grading_type'] = 'range'; _e36c['nat_grading_value'] = '1-9'
    _m36c = _grade_verdict(_e36c, {'1': 3})
    check('NAT-GRADE-re-derivation-raise-is-a-finding',
          _m36c is not None and 're-derivation raised' in _m36c)

    # 37. A-NAT-GRADE is DORMANT when the blueprint declares no numerical subtopics.
    def b_grade_dormant(d): _add_q(d, 1)
    p = _mini_doc(tmp, b_grade_dormant); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1)   # nat_present default false
    gate_nat(bl, s)
    check('A-NAT-GRADE-dormant-nonat',
          not any(c == 'A-NAT-GRADE' and l == 'FAIL' for l, c, _ in RESULTS))

    # 38. A-NAT-GRADE is DORMANT when nat_present=True but no --key sidecar was supplied
    #     (Step 8 does not receive the answer_key sidecar by default, S0-1).
    def b_grade_dormant_nokey(d):
        _add_q(d, 1, opts=(), stem='Find the value. Enter your answer as a numerical value.')
    p = _mini_doc(tmp, b_grade_dormant_nokey); _reset()
    _t, bl = parse_blocks(Document(p))
    s = _src_stub(tq=1); s['nat_present'] = True   # concept_map left empty (no --key)
    gate_nat(bl, s)
    check('A-NAT-GRADE-dormant-nokey',
          not any(c == 'A-NAT-GRADE' and l == 'FAIL' for l, c, _ in RESULTS))

    # ── v2.6 COMPLETION-GATE fixtures (S5-1A C1–C7) ────────────────────────────
    # Shared: a clean 1-Q docx (no artefacts) and an evidence dir.
    def _cg_doc(build):
        pp = _mini_doc(tmp, build)
        dd = Document(pp); _tt, bb = parse_blocks(dd)
        return dd, bb
    def _write_state(name, state):
        sp = os.path.join(tmp, name)
        json.dump(state, open(sp, 'w', encoding='utf-8'))
        return sp
    _evd = os.path.join(tmp, 'evdir'); os.makedirs(_evd, exist_ok=True)

    # 35. COMPLETION-GATE PASS on a complete, evidence-clean single-Q ledger.
    dcg, bcg = _cg_doc(lambda d: _add_q(d, 1))
    _reset()
    st35 = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
            'ledger': {'entries': {'1': {'status': 'verified', 'answer_cardinality': 'single',
                        'answer_unique': True, 'is_factual': False,
                        'fact_sources': [], 'artefact_stamps': {}}}}}
    rc = completion_gate(_write_state('st35.json', st35), 1, bcg, dcg)
    check('CG-pass', rc == 0 and not any(l == 'FAIL' for l, c, _ in RESULTS))

    # 36. SKIPPED-PHASE-2: empty ledger + no batches → C1 + C2 FAIL.
    _reset()
    st36 = {'K': 1, 'batches_done': [], 'evidence_dir': _evd, 'ledger': {'entries': {}}}
    rc = completion_gate(_write_state('st36.json', st36), 1, bcg, dcg)
    check('CG-skipped-phase2', rc == 1
          and any(c == 'C1' and l == 'FAIL' for l, c, _ in RESULTS)
          and any(c == 'C2' and l == 'FAIL' for l, c, _ in RESULTS))

    # 37. PARTIAL-REVIEW: tq=2 but only Q1 in the ledger → C2 FAIL.
    _reset()
    st37 = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
            'ledger': {'entries': {'1': {'status': 'verified', 'answer_cardinality': 'single',
                        'answer_unique': True, 'is_factual': False, 'artefact_stamps': {}}}}}
    rc = completion_gate(_write_state('st37.json', st37), 2, bcg, dcg)
    check('CG-partial-review', rc == 1 and any(c == 'C2' and l == 'FAIL' for l, c, _ in RESULTS))

    # 38. UNSOURCED-FACT: a factual entry with no fact_sources → C5 FAIL.
    _reset()
    st38 = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
            'ledger': {'entries': {'1': {'status': 'verified', 'answer_cardinality': 'single',
                        'answer_unique': True, 'is_factual': True,
                        'fact_sources': [], 'artefact_stamps': {}}}}}
    rc = completion_gate(_write_state('st38.json', st38), 1, bcg, dcg)
    check('CG-unsourced-fact', rc == 1 and any(c == 'C5' and l == 'FAIL' for l, c, _ in RESULTS))

    # 39. UNVIEWED artefact (paper has a table, ledger has no stamp) → C7 FAIL.
    def b_tbl(d):
        d.add_paragraph('Q.1  Study the table.')
        for i, o in enumerate(('A', 'B', 'C', 'D'), 1):
            d.add_paragraph(f'{i}.  {o}')
        tt = d.add_table(rows=2, cols=2)
        tt.cell(0, 0).text = 'h1'; tt.cell(0, 1).text = 'h2'
        tt.cell(1, 0).text = '1'; tt.cell(1, 1).text = '2'
    dtbl, btbl = _cg_doc(b_tbl)
    _reset()
    st39 = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
            'ledger': {'entries': {'1': {'status': 'verified', 'answer_cardinality': 'single',
                        'answer_unique': True, 'is_factual': False, 'artefact_stamps': {}}}}}
    rc = completion_gate(_write_state('st39.json', st39), 1, btbl, dtbl)
    check('CG-unviewed-artefact', rc == 1 and any(c == 'C7' and l == 'FAIL' for l, c, _ in RESULTS))

    # 40. MISSING evidence FILE (stamp present, trace file absent) → C6 FAIL.
    _reset()
    st40 = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
            'ledger': {'entries': {'1': {'status': 'verified', 'answer_cardinality': 'single',
                        'answer_unique': True, 'is_factual': False,
                        'artefact_stamps': {'tables': [{'idx': 0, 'stamp': 'recomputed',
                                            'trace': os.path.join(_evd, 'does_not_exist.txt')}]}}}}}
    rc = completion_gate(_write_state('st40.json', st40), 1, btbl, dtbl)
    check('CG-missing-evidence-file', rc == 1 and any(c == 'C6' and l == 'FAIL' for l, c, _ in RESULTS))

    # 41. FACT saved-file MISSING (source named but file absent) → C5 FAIL.
    _reset()
    st41 = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
            'ledger': {'entries': {'1': {'status': 'verified', 'answer_cardinality': 'single',
                        'answer_unique': True, 'is_factual': True,
                        'fact_sources': [{'url': 'x', 'date': 'y',
                                          'saved': os.path.join(_evd, 'nf.json')}],
                        'artefact_stamps': {}}}}}
    rc = completion_gate(_write_state('st41.json', st41), 1, bcg, dcg)
    check('CG-factfile-missing', rc == 1 and any(c == 'C5' and l == 'FAIL' for l, c, _ in RESULTS))

    # 42. EVIDENCE-BACKED artefact stamp (trace file exists) → PASS.
    _trace = os.path.join(_evd, 'q1_table.txt')
    open(_trace, 'w', encoding='utf-8').write('grid a,b / 1,2 ; total row recomputed = 3 OK')
    _reset()
    st42 = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
            'ledger': {'entries': {'1': {'status': 'verified', 'answer_cardinality': 'single',
                        'answer_unique': True, 'is_factual': False,
                        'artefact_stamps': {'tables': [{'idx': 0, 'stamp': 'recomputed',
                                            'trace': _trace}]}}}}}
    rc = completion_gate(_write_state('st42.json', st42), 1, btbl, dtbl)
    check('CG-evidence-backed-pass', rc == 0 and not any(l == 'FAIL' for l, c, _ in RESULTS))

    # ════════════════════════════════════════════════════════════════════
    # v2.12 — GAP-2026-08-01-FIGPROFILE-ENGINE-BINDING regression lock (D4)
    # ════════════════════════════════════════════════════════════════════
    # WHY THESE EXIST. Until v2.12 this suite returned 51/51 PASS on a file that
    # could not survive a real run, because NO fixture ever built a registry
    # carrying figural_manifests[].object_types. Every fixture took A-FIGPROFILE's
    # DORMANT branch, so the unbound `bc` at the primary branch was never
    # executed. The v2.6 hardening caught hollow FILES; it did not catch a hollow
    # BRANCH. These fixtures execute the primary branch in every environment the
    # estate actually presents, which is the only thing that would have caught it.
    import importlib as _il

    def _figsrc(obj_types, sub_ids, rules=''):
        s = _src_stub(tq=2)
        s['figural_object_types'] = obj_types
        s['figural_subtopics'] = sub_ids
        s['section_rules_text'] = rules
        s['figural_qs'] = {1, 2}
        return s

    def _run_figprofile(src_d):
        """Run ONLY the A-FIGPROFILE path via gate_images on a 2-Q fixture."""
        p = _mini_doc(tmp, lambda d: (_add_q(d, 1), _add_q(d, 2)))
        _reset()
        doc = Document(p); _t, blks = parse_blocks(doc)
        _safe_gate('A-IMAGES', gate_images, blks, src_d, {})
        return [(l, c, m) for l, c, m in RESULTS if c in ('A-FIGPROFILE', 'A-GATEERROR')]

    class _StubBC:
        """A complete, conforming stand-in for blueprint_core."""
        @staticmethod
        def parse_image_analysis_blocks(t): return {'s.a': {'dominant_object_type': 'x'}}
        @staticmethod
        def figural_generation_profile(p): return {'dominant_object_type': 'x'}
        @staticmethod
        def check_figural_conformance(g, p): return ('PASS', '')

    _saved_bc = sys.modules.get('blueprint_core')

    def _with_bc(mod):
        if mod is None:
            sys.modules.pop('blueprint_core', None)
            sys.modules['blueprint_core'] = None   # forces ImportError on import
        else:
            sys.modules['blueprint_core'] = mod

    _OT = {'1': 'cycle_diagram', '2': 'cycle_diagram'}
    _SI = {'1': 's.a', '2': 's.a'}

    # 43. NON-DORMANT-BRANCH COVERAGE — the fixture that would have caught D1.
    #     object_types present + engine importable → the primary branch EXECUTES
    #     and must produce a real verdict, never a NameError.
    _with_bc(_StubBC)
    r = _run_figprofile(_figsrc(_OT, _SI))
    check('FIGPROFILE-primary-branch-runs',
          any(c == 'A-FIGPROFILE' and l == 'OK' for l, c, _ in r)
          and not any(c == 'A-GATEERROR' for _, c, _ in r))

    # 44. CATCH PATH — a non-conforming subtopic must FAIL, naming it.
    class _FailBC(_StubBC):
        @staticmethod
        def check_figural_conformance(g, p): return ('FAIL', 'type mismatch')
    _with_bc(_FailBC)
    r = _run_figprofile(_figsrc(_OT, _SI))
    check('FIGPROFILE-catches-nonconformance',
          any(c == 'A-FIGPROFILE' and l == 'FAIL' for l, c, _ in r))

    # 45. MISSING-ENGINE DEGRADATION — must WARN "NOT CHECKED", never raise.
    _with_bc(None)
    r = _run_figprofile(_figsrc(_OT, _SI))
    check('FIGPROFILE-missing-engine-warns',
          any(c == 'A-FIGPROFILE' and l == 'WARN' and 'NOT CHECKED' in m for l, c, m in r)
          and not any(c == 'A-GATEERROR' for _, c, _ in r))

    # 46. STALE-ENGINE — imports fine, lacks a delegated function. The capability
    #     check (L2) must catch it; an import guard alone would let the call site
    #     raise AttributeError and abort the run.
    class _StaleBC:
        @staticmethod
        def parse_image_analysis_blocks(t): return {}
        @staticmethod
        def figural_generation_profile(p): return None
    _with_bc(_StaleBC)
    r = _run_figprofile(_figsrc(_OT, _SI))
    check('FIGPROFILE-stale-engine-warns',
          any(c == 'A-FIGPROFILE' and l == 'WARN' and 'stale engine' in m for l, c, m in r)
          and not any(c == 'A-GATEERROR' for _, c, _ in r))

    # v2.50 (release 2026.12.09 R0.5a T4): a THIN observed profile is SKIPped by the engine — the gate names it in
    #     one WARN and never FAILs on it; a real FAIL elsewhere still FAILs (and the thin WARN is then not printed)
    class _ThinBC(_StubBC):
        @staticmethod
        def parse_image_analysis_blocks(t): return {'s.a': {'id': 'a'}, 's.b': {'id': 'b'}}
        @staticmethod
        def figural_generation_profile(p): return dict(p or {})
        @staticmethod
        def check_figural_conformance(g, p):
            return (('SKIP', 'thin profile: 1 image(s) analysed') if p.get('id') == 'a' else
                    ('FAIL', 'type mismatch') if p.get('id') == 'b' and g == ['bad'] else ('PASS', ''))
    _with_bc(_ThinBC)
    r = _run_figprofile(_figsrc(_OT, {'1': 's.a', '2': 's.b'}))
    check('FIGPROFILE-thin-profile-warns-never-fails',
          any(c == 'A-FIGPROFILE' and l == 'WARN' and 'thin figure profile' in m and 's.a' in m for l, c, m in r)
          and any(c == 'A-FIGPROFILE' and l == 'OK' for l, c, _ in r)
          and not any(c == 'A-FIGPROFILE' and l == 'FAIL' for l, c, _ in r))
    r = _run_figprofile(_figsrc({'1': 'cycle_diagram', '2': 'bad'}, {'1': 's.a', '2': 's.b'}))
    check('FIGPROFILE-thin-profile-real-fail-still-fails',
          any(c == 'A-FIGPROFILE' and l == 'FAIL' and 's.b' in m for l, c, m in r)
          and not any(c == 'A-FIGPROFILE' and 'thin figure profile' in m for l, c, m in r))

    # 47. ENGINE RAISES AT THE CALL SITE — L3 must convert it to a logged skip.
    class _BoomBC(_StubBC):
        @staticmethod
        def parse_image_analysis_blocks(t): raise RuntimeError('boom')
    _with_bc(_BoomBC)
    r = _run_figprofile(_figsrc(_OT, _SI))
    check('FIGPROFILE-engine-raise-warns',
          any(c == 'A-FIGPROFILE' and l == 'WARN' for l, c, _ in r)
          and not any(c == 'A-GATEERROR' for _, c, _ in r))

    # 48. 0/0 IS NOT EVIDENCE — object_types present but no usable subtopic_ids
    #     must WARN, not claim conformance it never tested (edge case 6).
    _with_bc(_StubBC)
    r = _run_figprofile(_figsrc(_OT, {}))
    check('FIGPROFILE-zero-of-zero-warns',
          any(c == 'A-FIGPROFILE' and l == 'WARN' and 'NOT ESTABLISHED' in m for l, c, m in r))

    # 49. LEGACY PATH — a paper with NO figures and no object_types → dormant _ok.
    #     ~200 exams on pre-v5.31 output keep delivering (EC-V18): a TEXT paper is
    #     green exactly as before. (v2.32: the fixture's source now declares no
    #     figural_qs, because a registry that DOES list figural questions and carries
    #     no record is fixture 49b — AMBER, never green.)
    _with_bc(None)
    _s49 = _figsrc({}, {}); _s49['figural_qs'] = set()
    r = _run_figprofile(_s49)
    check('FIGPROFILE-legacy-dormant-ok',
          any(c == 'A-FIGPROFILE' and l == 'OK' and 'dormant' in m for l, c, m in r))

    # 49b. [v2.31-FAILS] EVIDENCE-AWARE DORMANCY (GAP-2026-11-01 LAW F3.3) — the
    #      registry lists figural questions, the record is absent → WARN 'NOT AUDITED',
    #      never _ok. This is the delivered-paper shape: 36 figures, no record, SHIP.
    _with_bc(None)
    r = _run_figprofile(_figsrc({}, {}))            # figural_qs = {1, 2}, no object_types
    check('FIGPROFILE-absent-record-on-figural-paper-warns',
          any(c == 'A-FIGPROFILE' and l == 'WARN' and 'NOT AUDITED' in m for l, c, m in r)
          and not any(c == 'A-FIGPROFILE' and l == 'OK' for l, c, _ in r))
    # 49c. [v2.31-FAILS] the axis1_paper witness alone (registry figural_qs empty).
    _s49c = _figsrc({}, {}); _s49c['figural_qs'] = set(); _s49c['mock_n'] = 1
    _a1k = 'axis1_paper'      # a READ-side fixture: never spell the key as a dict literal
    _s49c['registry'] = {_a1k: {'MOCK:M01': {'S1': {'FIGURAL': 36, 'TEXT': 4}}}}   # (audit_seam)
    r = _run_figprofile(_s49c)
    check('FIGPROFILE-axis1-witness-warns',
          any(c == 'A-FIGPROFILE' and l == 'WARN' and 'axis1_paper FIGURAL=36' in m for l, c, m in r))
    # 49d. A-FIGTYPE-KIND mirrors the dormancy rule.
    check('FIGTYPEKIND-absent-record-on-figural-paper-warns',
          any(c == 'A-FIGTYPE-KIND' and l == 'WARN' and 'NOT AUDITED' in m for l, c, m in
              [(l, c, m) for l, c, m in RESULTS]))
    _reset()

    # restore the real module state
    if _saved_bc is not None:
        sys.modules['blueprint_core'] = _saved_bc
    else:
        sys.modules.pop('blueprint_core', None)

    # ════════════════════════════════════════════════════════════════════
    # v2.32 — A-FIGTYPE-KIND (GAP-2026-11-01 LAW F2.1) + --fig-manifest (E19)
    # ════════════════════════════════════════════════════════════════════
    # REAL engines (blueprint_core + figure_types from the clone). Each [v2.31-FAILS]:
    # the gate did not exist, so the false record passed.
    try:
        import figure_types as _ft_probe  # noqa: F401
        _ft_here = True
    except ImportError:
        _ft_here = False

    def _run_figtk(obj_types, sem, specs=None, integrity=None, fig_qs=(1, 2), schema=None):
        s = _figsrc(obj_types, {q: 's.a' for q in obj_types})
        s['figural_semantic_objects'] = sem
        s['figure_specs'] = specs or {}
        s['figural_record_integrity'] = integrity or {}
        s['figural_record_schema'] = schema
        s['figural_qs'] = set(fig_qs)
        p = _mini_doc(tmp, lambda d: (_add_q(d, 1), _add_q(d, 2)))
        _reset()
        doc = Document(p); _t, blks = parse_blocks(doc)
        _safe_gate('A-IMAGES', gate_images, blks, s, {})
        return [(l, c, m) for l, c, m in RESULTS if c in ('A-FIGTYPE-KIND', 'A-GATEERROR')]

    _SO = lambda kind, canon: [{'role': 'problem', 'kind': kind, 'name': 'x', 'canonical': canon, 'descriptor': {}}]
    if _ft_here:
        # 49e. [v2.31-FAILS] the reference defect: 'reaction_scheme' over a STRUCTURE object.
        r = _run_figtk({'1': 'reaction_scheme', '2': 'reaction_scheme'},
                       {'1': _SO('STRUCTURE', 'CCO'), '2': _SO('STRUCTURE', 'CCO')})
        check('FIGTYPEKIND-label-over-wrong-kind-FAILS',
              any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' and 'FALSE RECORD' in m and 'Q1' in m for l, c, m in r)
              and not any(c == 'A-GATEERROR' for _, c, _ in r))
        # 49f. consistent record passes, naming the count.
        r = _run_figtk({'1': 'chemical_structure', '2': 'reaction_scheme'},
                       {'1': _SO('STRUCTURE', 'CCO'), '2': _SO('REACTION', 'CCO>>CC=O')})
        check('FIGTYPEKIND-consistent-record-OK',
              any(c == 'A-FIGTYPE-KIND' and l == 'OK' and '2 figural question(s)' in m for l, c, m in r))
        # 49g. [v2.31-FAILS] FigureSpec class disagrees with the type's registry row.
        r = _run_figtk({'1': 'reaction_scheme'}, {'1': _SO('REACTION', 'CCO>>CC=O')},
                       specs={'q1_problem.png': {'class': 'data_series'}})
        check('FIGTYPEKIND-class-mismatch-FAILS',
              any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' and 'data_series' in m for l, c, m in r))
        r = _run_figtk({'1': 'reaction_scheme'}, {'1': _SO('REACTION', 'CCO>>CC=O')},
                       specs={'q1_problem.png': {'class': 'schematic'}})
        check('FIGTYPEKIND-class-match-OK', any(c == 'A-FIGTYPE-KIND' and l == 'OK' for l, c, _ in r))
        # 49s. [v2.32-FAILS] E3 — a text_disclosed fallback subtopic is a PRINTED skip; a
        #      figure record on it (it must render TEXT) FAILS.
        _sr49s = ('--- Subtopic: X\nsubtopic_id: s.a\nPYQ_IMAGE_ANALYSIS:\n  image_role: stem_only\n'
                  "  vision_status: observed\n  dominant: ['chemical_structure']\n  observed: ['chemical_structure']\n"
                  '  avoid: []\n')
        _s49s = _figsrc({'1': 'chemical_structure', '2': 'chemical_structure'}, {'1': 's.a', '2': 's.a'}, rules=_sr49s)
        _s49s['figural_semantic_objects'] = {'1': _SO('STRUCTURE', 'CCO'), '2': _SO('STRUCTURE', 'CCO')}
        _s49s['blueprint'] = {'figural_fallbacks': {'s.a': ['micrograph']}}
        p49s = _mini_doc(tmp, lambda d: (_add_q(d, 1), _add_q(d, 2)))
        _reset(); doc49s = Document(p49s); _t49s, blks49s = parse_blocks(doc49s)
        _safe_gate('A-IMAGES', gate_images, blks49s, _s49s, {})
        check('FIGPROFILE-fallback-subtopic-with-figures-FAILS',
              any(c == 'A-FIGPROFILE' and l == 'FAIL' and 'text_disclosed fallback' in m for l, c, m in RESULTS))
        _s49s['blueprint'] = {'figural_fallbacks': {'s.zzz': ['micrograph']}}
        _reset(); _safe_gate('A-IMAGES', gate_images, blks49s, _s49s, {})
        check('FIGPROFILE-fallback-elsewhere-does-not-affect-verdict',
              any(c == 'A-FIGPROFILE' and l == 'OK' for l, c, _ in RESULTS))
        # 49t. [v2.32-FAILS] E15 — an annotated (legacy_unlabelled) question never reaches the
        #      profile check as a stray type; its sibling is still judged.
        _s49t = _figsrc({'1': 'legacy_unlabelled', '2': 'chemical_structure'}, {'1': 's.a', '2': 's.a'}, rules=_sr49s)
        _s49t['figural_semantic_objects'] = {'1': [], '2': _SO('STRUCTURE', 'CCO')}
        _s49t['figural_record_integrity'] = {'1': 'legacy_unlabelled'}; _s49t['figural_record_schema'] = 'F2'
        p49t = _mini_doc(tmp, lambda d: (_add_q(d, 1), _add_q(d, 2)))
        _reset(); doc49t = Document(p49t); _t49t, blks49t = parse_blocks(doc49t)
        _safe_gate('A-IMAGES', gate_images, blks49t, _s49t, {})
        check('FIGPROFILE-annotated-question-not-judged-as-stray-type',
              any(c == 'A-FIGPROFILE' and l == 'OK' for l, c, _ in RESULTS)
              and not any(c == 'A-FIGPROFILE' and l == 'FAIL' for l, c, _ in RESULTS))
        # 49o. [v2.32-FAILS] options_only question: no problem object, option objects audited
        #      against the label (was: WARN 'NOT AUDITED' → S13-4c tripwire on a sound paper).
        _OPT = lambda kind, canon: [{'role': f'option:{i}', 'kind': kind, 'name': 'o', 'canonical': canon, 'descriptor': {}}
                                    for i in range(1, 5)]
        r = _run_figtk({'1': 'chemical_structure'}, {'1': _OPT('STRUCTURE', 'CCO')}, fig_qs=(1,))
        check('FIGTYPEKIND-options-only-audited-OK',
              any(c == 'A-FIGTYPE-KIND' and l == 'OK' and '4 with a semantic object' in m for l, c, m in r)
              and not any('NOT AUDITED' in m for _, _, m in r))
        r = _run_figtk({'1': 'reaction_scheme'}, {'1': _OPT('STRUCTURE', 'CCO')}, fig_qs=(1,))
        check('FIGTYPEKIND-options-only-label-mismatch-FAILS',
              any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' and 'option:1' in m for l, c, m in r))
        # 49p. [v2.32-FAILS] auditor twin of V4: a REACTION without '>>' / a STRUCTURE with one.
        r = _run_figtk({'1': 'reaction_scheme'}, {'1': _SO('REACTION', 'BrBr.CCC#CCC')}, fig_qs=(1,))
        check('FIGTYPEKIND-degenerate-reaction-FAILS',
              any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' and 'reactant>>product' in m for l, c, m in r))
        r = _run_figtk({'1': 'chemical_structure'}, {'1': _SO('STRUCTURE', 'CCO>>CC=O')}, fig_qs=(1,))
        check('FIGTYPEKIND-structure-with-arrow-FAILS',
              any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' and 'reaction arrow' in m for l, c, m in r))
        # 49q. [v2.32-FAILS] a STAMPED (current) record carrying a legacy annotation is a
        #      FAIL, never a skip — the S13-REGCHECK migration can no longer launder it.
        r = _run_figtk({'1': 'reaction_scheme'}, {'1': _SO('STRUCTURE', 'CCO')},
                       integrity={'1': 'legacy_label_mismatch'}, fig_qs=(1,), schema='F2')
        check('FIGTYPEKIND-stamped-record-annotation-FAILS',
              any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' and 'CURRENT' in m for l, c, m in r))
        r = _run_figtk({'1': 'reaction_scheme'}, {'1': _SO('STRUCTURE', 'CCO')},
                       integrity={'1': 'legacy_label_mismatch'}, fig_qs=(1,), schema=None)
        check('FIGTYPEKIND-unstamped-legacy-annotation-skipped',
              any(c == 'A-FIGTYPE-KIND' and l == 'WARN' and 'legacy-annotated' in m and 'NOT AUDITED' not in m for l, c, m in r)
              and not any(l == 'FAIL' for l, _, _ in r))
        # 49r. E15 — resumed pre-v5.88 question committed as legacy_unlabelled: WARN, disclosed,
        #      and NOT a tripwire string ('NOT AUDITABLE' ≠ 'NOT AUDITED'); a false sibling still FAILS.
        r = _run_figtk({'1': 'legacy_unlabelled', '2': 'chemical_structure'},
                       {'1': [], '2': _SO('STRUCTURE', 'CCO')}, integrity={'1': 'legacy_unlabelled'}, schema='F2')
        check('FIGTYPEKIND-legacy-unlabelled-resume-WARNs-not-tripwire',
              any(c == 'A-FIGTYPE-KIND' and l == 'WARN' and 'legacy_unlabelled' in m and 'NOT AUDITED' not in m
                  and 'dormant' not in m and 'NOT CHECKED' not in m for l, c, m in r))
        r = _run_figtk({'1': 'legacy_unlabelled', '2': 'reaction_scheme'},
                       {'1': [], '2': _SO('STRUCTURE', 'CCO')}, integrity={'1': 'legacy_unlabelled'}, schema='F2')
        check('FIGTYPEKIND-legacy-unlabelled-does-not-mask-sibling-FAIL',
              any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' for l, c, _ in r))
        # 49h. unregistered type → WARN naming it, never FAIL, never OK.
        r = _run_figtk({'1': 'zorblax_widget', '2': 'chemical_structure'},
                       {'1': _SO('GENERIC', None), '2': _SO('STRUCTURE', 'CCO')})
        check('FIGTYPEKIND-unregistered-WARNS-named',
              any(c == 'A-FIGTYPE-KIND' and l == 'WARN' and 'UNREGISTERED' in m and 'zorblax_widget' in m for l, c, m in r)
              and not any(c == 'A-FIGTYPE-KIND' and l in ('OK', 'FAIL') for l, c, _ in r))
        # 49i. record without semantic objects (pre-v5.59) → WARN not audited.
        r = _run_figtk({'1': 'chemical_structure'}, {})
        check('FIGTYPEKIND-no-semantic-objects-WARNS',
              any(c == 'A-FIGTYPE-KIND' and l == 'WARN' and 'NO semantic objects' in m for l, c, m in r))
        # 49j. legacy-annotated question (migration, final_assembly v1.9) is skipped with a reason.
        r = _run_figtk({'1': 'reaction_scheme', '2': 'chemical_structure'},
                       {'1': _SO('STRUCTURE', 'CCO'), '2': _SO('STRUCTURE', 'CCO')},
                       integrity={'1': 'legacy_label_mismatch'})
        check('FIGTYPEKIND-legacy-annotation-skipped',
              any(c == 'A-FIGTYPE-KIND' and l == 'OK' and 'legacy-annotated' in m and 'Q1(legacy_label_mismatch)' in m
                  for l, c, m in r))
        # 49k. the registry-level alias path: a spelled variant still binds.
        r = _run_figtk({'1': 'Reaction Scheme'}, {'1': _SO('STRUCTURE', 'CCO')})
        check('FIGTYPEKIND-alias-still-checked', any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' for l, c, _ in r))
        # 49l. [v2.31-FAILS] --fig-manifest (E19): an UNCOMMITTED paper's sidecar arms the
        #      gates. Driven through load_sources' own branch via a fake args object.
        import types as _types
        _fmp = os.path.join(tmp, 'EX_fig_manifest.json')
        json.dump({'questions': {'1': {'object_type': 'reaction_scheme', 'subtopic_id': 's.a',
                                       'semantic_objects': _SO('STRUCTURE', 'CCO')}}},
                  open(_fmp, 'w', encoding='utf-8'))
        json.dump({'question': 1, 'class': 'schematic', 'role': 'problem'},
                  open(os.path.join(tmp, 'q1_problem.figspec.json'), 'w', encoding='utf-8'))
        _s19 = _src_stub(tq=2)
        _s19['figural_qs'] = set(); _s19['figural_object_types'] = {}; _s19['figural_subtopics'] = {}
        # replay the loader's sidecar branch verbatim (fig is None on a batch run)
        _fm19 = json.load(open(_fmp, encoding='utf-8'))
        _s19['fig_manifest_sidecar'] = _fm19
        _qs19 = _fm19['questions']
        _s19['figural_object_types'] = {q: v['object_type'] for q, v in _qs19.items()}
        _s19['figural_subtopics'] = {q: v['subtopic_id'] for q, v in _qs19.items()}
        _s19['figural_semantic_objects'] = {q: v['semantic_objects'] for q, v in _qs19.items()}
        _s19['figural_qs'] = {1}
        _s19['figure_specs'] = {'q1_problem.png': json.load(open(os.path.join(tmp, 'q1_problem.figspec.json')))}
        p19 = _mini_doc(tmp, lambda d: (_add_q(d, 1), _add_q(d, 2)))
        _reset(); doc19 = Document(p19); _t19, blks19 = parse_blocks(doc19)
        _safe_gate('A-IMAGES', gate_images, blks19, _s19, {})
        check('FIGTYPEKIND-sidecar-armed-on-batch-run',
              any(c == 'A-FIGTYPE-KIND' and l == 'FAIL' for l, c, _ in RESULTS)
              and any(c == 'A-FIGPROFILE' and 'dormant' not in m and 'NOT AUDITED' not in m
                      for l, c, m in RESULTS))
        # 49m. --fig-manifest is a real CLI flag and the loader reads it: parse-level pin.
        _ap19 = argparse.ArgumentParser(); _ap19.add_argument('--fig-manifest', dest='fig_manifest')
        check('FIGTYPEKIND-fig-manifest-flag-exists',
              "'--fig-manifest'" in open(__file__, encoding='utf-8').read()
              and 'fig_manifest' in open(__file__, encoding='utf-8').read().split('def load_sources')[1][:20000])
        # 49n. [v2.31-FAILS] A-FIGPROFILE normalises BOTH sides: a section_rules written
        #      with 'molecular structures' and a Step-7 label 'chemical_structure' agree.
        _sr49 = ('--- Subtopic: X\nsubtopic_id: s.a\nPYQ_IMAGE_ANALYSIS:\n  image_role: stem_only\n'
                 "  vision_status: observed\n  dominant: ['molecular structures']\n  observed: ['molecular structures']\n"
                 '  avoid: []\n')
        _s49n = _figsrc({'1': 'chemical_structure', '2': 'Chemical Structure'}, {'1': 's.a', '2': 's.a'}, rules=_sr49)
        _s49n['figural_semantic_objects'] = {'1': _SO('STRUCTURE', 'CCO'), '2': _SO('STRUCTURE', 'CCO')}
        p49 = _mini_doc(tmp, lambda d: (_add_q(d, 1), _add_q(d, 2)))
        _reset(); doc49 = Document(p49); _t49, blks49 = parse_blocks(doc49)
        _safe_gate('A-IMAGES', gate_images, blks49, _s49n, {})
        check('FIGPROFILE-normalises-profile-and-labels',
              any(c == 'A-FIGPROFILE' and l == 'OK' and '1 subtopic(s) conform' in m for l, c, m in RESULTS)
              and not any(c == 'A-FIGPROFILE' and l == 'FAIL' for l, c, _ in RESULTS))
    else:
        check('FIGTYPEKIND[figure_types-absent-skipped]', True)
    _reset()

    # 50. GATE FAULT ISOLATION (P6) — an exploding gate must become a LOUD, NAMED
    #     FAIL while the run continues. This is the fixture that makes the entire
    #     "permanent halt" failure mode impossible for any future gate.
    _reset()
    def _boom(*a, **k): raise ValueError('synthetic')
    _safe_gate('A-SYNTHETIC', _boom)
    check('GATEERROR-isolates-and-names',
          any(c == 'A-GATEERROR' and l == 'FAIL' and 'A-SYNTHETIC' in m for l, c, m in RESULTS))

    # 51. FAULT ISOLATION DOES NOT MASK — a crashed gate is FAIL severity, so the
    #     run exits non-zero and the paper CANNOT be certified clean. Degradation
    #     must never be quietly survivable.
    check('GATEERROR-blocks-certification',
          any(l == 'FAIL' for l, _, _ in RESULTS))

    # 52. UNDEFINED-NAME SCAN (test 10) — self-hosted. Scans THIS file for any
    #     Load-context name never bound anywhere. This is the generalised guard:
    #     it catches the next `bc`-class defect automatically, in any gate.
    _und = {}
    try:
        import builtins as _bi          # v2.24.0 — 'ast' is a MODULE-level
        # import (line 35); a function-local one here would shadow it for the
        # WHOLE of self_test(), unbinding it for fixture 5h defined earlier.
        _tree = ast.parse(open(__file__, encoding='utf-8').read())
        _bnd = set(dir(_bi)) | {'__file__', '__name__', '__doc__', '__builtins__'}
        for _n in ast.walk(_tree):
            if isinstance(_n, ast.alias): _bnd.add(_n.asname or _n.name.split('.')[0])
            elif isinstance(_n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): _bnd.add(_n.name)
            elif isinstance(_n, ast.Name) and isinstance(_n.ctx, (ast.Store, ast.Del)): _bnd.add(_n.id)
            elif isinstance(_n, ast.arg): _bnd.add(_n.arg)
            elif isinstance(_n, ast.ExceptHandler) and _n.name: _bnd.add(_n.name)
            elif isinstance(_n, (ast.Global, ast.Nonlocal)): _bnd |= set(_n.names)
        for _n in ast.walk(_tree):
            if isinstance(_n, ast.Name) and isinstance(_n.ctx, ast.Load) and _n.id not in _bnd:
                _und.setdefault(_n.id, []).append(_n.lineno)
    except Exception:
        _und = {'<scan-failed>': []}
    check('NO-UNDEFINED-NAMES', not _und)

    # ════════════════════════════════════════════════════════════════════
    # v2.13 — GAP-2026-08-01-FIGSPEC-TRANSPORT regression lock (D4)
    # ════════════════════════════════════════════════════════════════════
    # WHY THESE EXIST. v2.12 closed the HALT and left the twelve gates it
    # rescued VACUOUS: Block.images was declared '# reserved' and appended to
    # nowhere, so every gate iterated an empty list and printed "0 figure(s)
    # conform." on every paper in every exam. 61/61 PASS again coexisted with
    # zero real coverage — the same hollow-branch class as the halt itself, one
    # gate-family over. NO fixture had ever put an image in a block. These do.
    #
    # figural_core is STUBBED (the pattern v2.12 used for blueprint_core) so the
    # severity-routing fixtures assert THIS file's logic and hold identically on
    # a machine with no matplotlib/PIL — the environment ~200 exams may present.

    def _img_doc(names, in_table=False):
        """A 1-question docx carrying len(names) inline drawings, each stamped
        with its canonical docPr name + its OWN alt text (S10-8 does exactly
        this via _name_last_drawing). in_table places them in a table cell."""
        from docx import Document as D
        # v2.21.9 — Inches is now a MODULE-level import (line 42). A function-local
        # import here would shadow it for the WHOLE of self_test(), unbinding it for
        # every fixture defined earlier in the same scope.
        d = D()
        d.add_paragraph('Q.1  Study the figure.')
        holder = d.add_table(rows=1, cols=1).rows[0].cells[0] if in_table else d
        for nm in names:
            p = holder.add_paragraph()
            p.add_run().add_picture(io.BytesIO(_png_bytes()), width=Inches(1.0))
        d.add_paragraph('')
        pth = os.path.join(tmp, 'img.docx')
        d.save(pth)
        # stamp canonical name + per-drawing descr, in document order
        import shutil as _sh
        tmpd = tempfile.mkdtemp(); out = os.path.join(tmpd, 'stamped.docx')
        with zipfile.ZipFile(pth) as zin:
            items = zin.infolist()
            xml = zin.read('word/document.xml').decode('utf-8')
            it = iter(names)
            _cnt = [0]
            def _sub(mo):
                nm = next(it, 'x.png'); _cnt[0] += 1
                close = '/>' if mo.group(0).rstrip().endswith('/>') else '>'
                return (f'<wp:docPr id="{_cnt[0]}" name="{nm}" '
                        f'descr="alt for {nm}"{close}')
            xml = re.sub(r'<wp:docPr\b[^>]*>', _sub, xml)
            with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
                for i in items:
                    zo.writestr(i, xml.encode('utf-8')
                                if i.filename == 'word/document.xml'
                                else zin.read(i.filename))
        return out

    def _attach(docx_path):
        _reset()
        mm = gate_zip(docx_path)
        doc = Document(docx_path); _t, blks = parse_blocks(doc)
        dec, res = attach_block_images(blks, mm, extract_media(docx_path, mm))
        return blks, dec, res

    class _StubFC:
        """figural_core stand-in. LEGACY / FINDINGS are set per fixture."""
        LEGACY = True
        FINDINGS = []
        @staticmethod
        def is_legacy(spec): return _StubFC.LEGACY
        SETFINDINGS = []
        SETRAISE = False
        @staticmethod
        def audit_figure(spec, png, descr=None): return (list(_StubFC.FINDINGS), [])
        @staticmethod
        def g_figoptunif(specs, png_paths=None):
            if _StubFC.SETRAISE:
                raise RuntimeError('boom')
            return list(_StubFC.SETFINDINGS)
        @staticmethod
        def g_figoptwindow(specs): return []
        @staticmethod
        def g_figoptelem(specs): return []
        @staticmethod
        def audit_gate_id(f):
            # v2.25: faithful to figural_core — an engine id G-X maps to catalogue A-X
            _g = f.split(':')[0].strip()
            return 'A-' + _g[2:] if _g.startswith('G-') or _g.startswith('W-') else _g
        @staticmethod
        def triage(findings, spec=None):
            sev = 'AMBER' if _StubFC.LEGACY else _StubFC.SEV
            return {'BLOCKING': findings if sev == 'BLOCKING' else [],
                    'VOID_ITEM': findings if sev == 'VOID_ITEM' else [],
                    'AMBER': findings if sev == 'AMBER' else []}
        SEV = 'BLOCKING'      # v2.34: per-fixture severity for non-legacy specs

    _saved_fc = sys.modules.get('figural_core')

    def _run_figgates(blks, specs=None, legacy=True, findings=(), setfindings=(), setraise=False,
                      sev='BLOCKING'):
        _StubFC.LEGACY = legacy; _StubFC.FINDINGS = list(findings); _StubFC.SEV = sev
        _StubFC.SETFINDINGS = list(setfindings); _StubFC.SETRAISE = bool(setraise)
        sys.modules['figural_core'] = _StubFC
        s = _src_stub(tq=1)
        s['figure_specs'] = specs or {}
        _reset()
        _safe_gate('A-IMAGES', gate_images, blks, s, {})
        return [(l, c, m) for l, c, m in RESULTS if c.startswith('A-FIG')
                or c == 'A-GATEERROR']

    _FIGGATES = ('A-FIGSCALE', 'A-FIGLABEL', 'A-FIGDPI', 'A-FIGDEGEN',
                 'A-FIGMONO', 'A-FIGOPTUNIF', 'A-FIGCOLOUR', 'A-FIGACCENT',
                 'A-FIGCVD',
                 'A-FIGSERIES', 'A-FIGGLYPH', 'A-FIGALT', 'A-FIGLABELPX',
                 # v2.25 — the eleven gates that were evaluated and dropped
                 'A-FIGFIT', 'A-FIGCOLLIDE', 'A-FIGINK', 'A-FIGINKPX',
                 'A-FIGFITPX', 'A-FIGOPTWINDOW', 'A-FIGTEXTINK',
                 'A-FIGSERIESCAP', 'A-FIGFILLADJ', 'A-FIGCOLOURCONTENT',
                 'A-FIGOPTELEM',
                 # v2.34 — GAP-2026-11-02
                 'A-FIGMARK', 'A-FIGOVERPRINT', 'A-FIGOVERPRINTLEGACY',
                 'A-FIGBONDORDER', 'A-FIGBONDORDERLEGACY', 'A-FIGLABELRASTER')

    # 53. BLOCK.IMAGES IS POPULATED — the fixture whose absence WAS the defect.
    #     Nothing in this suite had ever asserted that a block carries an image.
    # ══════════════════════════════════════════════════════════════════════
    # 53a-53g. v2.21.4 — gate_images MUTATION CLOSURE + TWO REAL DEFECTS.
    #     audit_mutation.py showed SEVEN findings in gate_images could be deleted
    #     outright with all 120 fixtures still green: multi_per_line,
    #     figtext_prose, math_raster, warn_view and all three composite arms. The
    #     gate owning A-FIGCOMP and A-MATHRASTER on every figural paper in the
    #     estate had no fixture that could detect it going silent. Probing that
    #     space surfaced two real defects, both fixed in this release and locked
    #     by 53f/53g.
    # ══════════════════════════════════════════════════════════════════════
    def _fig_src(role='stem_and_options', oc=4, figq=(1,), specs=None):
        _s = _src_stub(tq=1); _s['options_count'] = oc
        _s['figural_qs'] = set(figq); _s['omml_required_present'] = False
        _s['concept_map'] = {'1': {'subtopic_id': 's.a'}}
        _s['section_rules_text'] = f'subtopic_id: s.a\n  image_role: {role}\n'
        if specs is not None:
            _s['figure_specs'] = specs
        return _s
    def _img_verdict(names, role='stem_and_options', oc=4, figq=(1,), specs=None):
        _p = _img_doc(list(names))
        _mm = gate_zip(_p)
        _doc = Document(_p); _t, _bl = parse_blocks(_doc)
        _reset(); gate_images(_bl, _fig_src(role, oc, figq, specs), _mm)
        return {c: l for l, c, m in RESULTS}
    def _specs(*roles, q=1):
        """A registry figure_specs map as Step 7 v5.34 transports it."""
        return {f'q{q}_{r}.png': {'question': q, 'role': r} for r in roles}
    _CANON5 = ['q1_problem.png', 'q1_opt1.png', 'q1_opt2.png',
               'q1_opt3.png', 'q1_opt4.png']

    # 53a — GUARD: the CANONICAL stem_and_options set (problem + one image per
    #       option) must stay clean, so none of the fixes below can be "achieved"
    #       by making the gate reject everything.
    check('FIGCOMP-canonical-stem-and-options-clean',
          _img_verdict(_CANON5).get('A-FIGCOMP') == 'OK')

    # 53a-1..4  v2.22.0 — GAP-2026-08-03-FIGCOMP-ROLE.
    #   MEASURED ON REAL DELIVERED OUTPUT: 27 of 33 figural questions in
    #   IIT_JAM_BIOTECHNOLOGY M01 are ONE role='problem' figure with FOUR TEXT
    #   OPTIONS. The gate INFERRED 'stem_and_options', demanded oc+1 images, and
    #   emitted 17 findings against CORRECT questions — each telling an operator
    #   to "VIEW + fix in Part B", i.e. deferring to a human who, in the deployed
    #   configuration, does not exist. The registry figure_specs record the role
    #   figural_core actually DREW; that is not an inference and it now wins.

    # 53a-1 — THE FIX. Problem-only specs ⇒ no option figures exist to bind ⇒ the
    #         per-option arm is inapplicable. MUTATION-VERIFIED against v2.21.9.
    check('FIGCOMP-problem-only-specs-not-flagged',
          _img_verdict(['q1_problem.png'],
                       specs=_specs('problem')).get('A-FIGCOMP') == 'OK')

    # 53a-2 — THE FIX IS NOT A BLANKET EXEMPTION. When the producer DID draw
    #         option figures, a PARTIAL render must STILL be caught. Without this
    #         53a-1 could be "achieved" by exempting every figural block, which
    #         would restore the v2.21.4 defect (options silently undrawn, a
    #         question no candidate can answer).
    check('FIGCOMP-declared-option-figures-still-required',
          _img_verdict(['q1_problem.png', 'q1_opt1.png'],
                       specs=_specs('problem', 'opt1', 'opt2', 'opt3', 'opt4')
                       ).get('A-FIGCOMP') == 'WARN')

    # 53a-3 — COUNTED FROM THE SPECS, NOT FROM THE EXAM-WIDE OPTIONS_COUNT. A
    #         question declaring a SHORTER option-figure set is judged against
    #         what it declares; oc would over-demand and re-create the false
    #         positive one layer down.
    check('FIGCOMP-expectation-derives-from-specs-not-oc',
          _img_verdict(['q1_problem.png', 'q1_opt1.png', 'q1_opt2.png'],
                       oc=4,
                       specs=_specs('problem', 'opt1', 'opt2')).get('A-FIGCOMP') == 'OK')

    # 53a-4 — LEGACY UNCHANGED. No specs (pre-v5.34 registry) ⇒ every earlier
    #         inference branch stands exactly as before. ~200 exams depend on it.
    check('FIGCOMP-no-specs-legacy-path-unchanged',
          _img_verdict(['q1_problem.png'], specs={}).get('A-FIGCOMP') == 'WARN'
          and _img_verdict(_CANON5, specs={}).get('A-FIGCOMP') == 'OK')

    # ════════════════════════════════════════════════════════════════════════
    # 53a-5 — A-AXIS1 / A-AXIS3 BUDGET GATES  (v2.24, GAP-2026-08-06-AXIS1)
    # ════════════════════════════════════════════════════════════════════════
    # The defect these close shipped TWICE on a real exam and passed all 24 gates
    # then in the roster. Every assertion below is MUTATION-VERIFIED against the
    # pre-v2.24 build (where the gate did not exist and the verdict map is empty).
    # No exam, section or format name here is load-bearing.

    def _axis_verdict(n_fig, target, sec_qs=60, irreducible_subs=None, enforcement='hard',
                      di_qs=None, di_present=False, fig_short_qs=None, plan=None):
        # ENGINE-AVAILABILITY IS PART OF THE CONTRACT, NOT AN OBSTACLE TO IT.
        # audit_mutation.py copies THIS file into a temp dir and runs it from that
        # dir, so blueprint_core is genuinely absent there. The gate's answer in that
        # situation — WARN "NOT ESTABLISHED" — is CORRECT and load-bearing: an auditor
        # must never fabricate a verdict it cannot establish. So the fixture asserts
        # the real verdicts when the engine is present and the degraded verdict when it
        # is not, rather than forcing one environment or skipping the checks. Both
        # branches are real assertions; neither is vacuous. (Forcing the import by
        # mutating sys.path was the first attempt and it was wrong: it would have hidden
        # a genuinely broken delegation behind a fixture's convenience.)
        _s = _src_stub(tq=sec_qs, sections=[{'name': 'S1', 'q_range': [1, sec_qs],
                                             'total_qs': sec_qs}])
        _s['axis_schedule'] = {'S1': {'status': 'ok', 'axis1_target_per_mock': target,
                                      'axis1_enforcement': enforcement}}
        _s['figural_qs'] = set(range(1, n_fig + 1))
        _s['figural_subtopics'] = {str(q): f'ST{q}' for q in range(1, n_fig + 1)}
        _s['figural_reducible'] = {f'ST{q}': False for q in (irreducible_subs or [])}
        _s['figural_manifest_present'] = True     # v2.24.1 — a REAL record exists
        _s['rc_manifest_present'] = False
        _s['passage_linked'] = set()
        _s['di_qs'] = set(di_qs or ())            # v2.25
        _s['di_manifest_present'] = di_present
        if fig_short_qs:                          # v2.45 (FG-3): planned slots recorded as short
            _s['concept_map'] = {str(q): {'fig_short': {'reason': 'not_drawn'}} for q in fig_short_qs}
        if plan is not None:
            _s['figure_plan'] = plan
        _reset()
        _safe_gate('A-AXIS1', gate_axis1, [], _s)
        return {c: l for l, c, _m in RESULTS}

    try:
        import blueprint_core as _bc_probe            # noqa: F401
        _BC_OK = True
    except Exception:
        _BC_OK = False

    def _axv(expected):
        """The verdict to expect: the real one when the engine is reachable, WARN
        (NOT ESTABLISHED) when it is not. A-AXIS-UNGATED is pure blueprint arithmetic
        with no engine dependency, so it is asserted unconditionally."""
        return expected if _BC_OK else 'WARN'

    # (a) THE DEFECT ITSELF. 26 figures against a budget of 4 must FAIL. This is the
    #     exact delivered paper that motivated the release; pre-v2.24 it was OK.
    check('AXIS1-the-shipped-defect-now-fails',
          _axis_verdict(26, {'TEXT': 56, 'FIGURAL': 4}).get('A-AXIS1') == _axv('FAIL'))

    # (b) A CONFORMANT PAPER STAYS CLEAN — and the band is a band. Real papers vary
    #     (the reference exam ranged 2→8 across five years); a gate demanding an exact
    #     count gets switched off by hand, which is strictly worse than no gate.
    check('AXIS1-conformant-paper-passes',
          _axis_verdict(4, {'TEXT': 56, 'FIGURAL': 4}).get('A-AXIS1') == _axv('OK'))
    check('AXIS1-within-band-passes',
          _axis_verdict(5, {'TEXT': 56, 'FIGURAL': 4}).get('A-AXIS1') == _axv('OK'))

    # (c) SHORTFALL IS A FINDING TOO. Auditing only the upper bound would leave the
    #     gate half-blind: a 0-figure paper for a figural exam is as unfaithful as a
    #     26-figure one.
    check('AXIS1-shortfall-detected',
          _axis_verdict(0, {'TEXT': 52, 'FIGURAL': 8}).get('A-AXIS1') == _axv('FAIL'))

    # (d) IRREDUCIBLE OVERAGE IS SILENT (operator decision 2026-08-06). Questions whose
    #     OPTIONS are images have no text form; they are granted over budget and the
    #     EXPECTATION RISES with them, so there is no finding to read past.
    check('AXIS1-irreducible-overage-is-silent-pass',
          _axis_verdict(9, {'TEXT': 56, 'FIGURAL': 4},
                        irreducible_subs=range(1, 10)).get('A-AXIS1') == _axv('OK'))

    # (e) AND THE EXEMPTION IS NOT A HOLE. Excess NOT covered by irreducibles must
    #     still FAIL. Without this, (d) could be "achieved" by exempting every figural
    #     question — which restores the exact defect this gate exists to close.
    check('AXIS1-unexplained-excess-still-fails',
          _axis_verdict(26, {'TEXT': 56, 'FIGURAL': 4},
                        irreducible_subs=[1, 2, 3]).get('A-AXIS1') == _axv('FAIL'))

    # (e2) v2.45 (release 2026.11.24, FG-3): a planned figure slot that settled without its figure for a RECORDED
    #      reason (fig_short), or a capacity shortfall recorded by the figure plan, is counted at its planned format —
    #      a fully recorded paper PASSES; an unrecorded shortfall still FAILS (the 0-of-5 Physical paper of 2026-11-17)
    check('AXIS1-recorded-shortfall-counted-at-planned-format',
          _axis_verdict(2, {'TEXT': 52, 'FIGURAL': 8}, fig_short_qs=[50, 51, 52, 53, 54, 55]).get('A-AXIS1') == _axv('OK')
          and _axis_verdict(5, {'TEXT': 52, 'FIGURAL': 8},
                            plan={'S1': {'short': [{'q': None, 'reason': 'capacity', 'n': 3}]}}).get('A-AXIS1') == _axv('OK')
          and _axis_verdict(0, {'TEXT': 55, 'FIGURAL': 5}).get('A-AXIS1') == _axv('FAIL')
          and _axis_verdict(2, {'TEXT': 52, 'FIGURAL': 8},
                            plan={'S9': {'short': [{'q': None, 'reason': 'capacity', 'n': 6}]}}).get('A-AXIS1') == _axv('FAIL'))

    # (f) DORMANT ON A PRE-v1.23 BLUEPRINT. ~200 deployed exams carry no axis_schedule
    #     and must keep passing untouched until they are re-measured.
    _s_no = _src_stub(tq=60); _s_no['figural_qs'] = set(range(1, 27))
    _reset(); _safe_gate('A-AXIS1', gate_axis1, [], _s_no)
    check('AXIS1-dormant-without-axis-schedule',
          {c: l for l, c, _m in RESULTS}.get('A-AXIS1') == 'OK')

    # (h) OBSERVABILITY (v2.24.1). Every assertion below is MUTATION-VERIFIED against
    #     the v2.24.0 build, where the gate fabricated observed=0 for any class it held
    #     no evidence for. That produced a HARD FAIL reading "produced 0, budget 6" on
    #     every DI-targeting exam in the estate — a false alarm on ~200 exams, and a
    #     gate that cries wolf is one somebody switches off.
    def _cov(**kw):
        _r = _axis_verdict(**kw)
        return _r.get('A-AXIS1'), _r.get('A-AXIS1-COVERAGE')
    # SCOPE NOTE: the assertions from here to (n) exercise the DELEGATED verdict, so
    # they need blueprint_core reachable. Under audit_mutation.py — which runs this file
    # from a temp dir where the engine is absent — the honest answer to every one of
    # them is NOT ESTABLISHED, and asserting 'OK'/'WARN' there would be asserting the
    # harness's isolation rather than the gate. The engine-free half of the contract is
    # asserted unconditionally in (o) below, so nothing goes unchecked either way.
    _v, _c = _cov(n_fig=4, target={'TEXT': 50, 'FIGURAL': 4, 'DI': 6})
    check('AXIS1-unobservable-DI-does-not-fail-the-paper', _v == _axv('OK'))
    if _BC_OK:
        check('AXIS1-unobservable-DI-is-REPORTED-not-swallowed', _c == 'WARN')

    # (i) AND COVERAGE IS NOT AN AMNESTY. An observable breach must still FAIL in the
    #     same run, or (h) could be "achieved" by excusing every class.
    _v, _c = _cov(n_fig=26, target={'TEXT': 50, 'FIGURAL': 4, 'DI': 6})
    check('AXIS1-observable-breach-still-fails-beside-unobservable-class',
          _v == _axv('FAIL') and _c == 'WARN')

    # (j) A CLEAN, FULLY-OBSERVABLE PAPER MUST BE CLEAN ON BOTH LINES — no standing WARN
    #     that trains the reader to ignore the coverage line.
    _v, _c = _cov(n_fig=4, target={'TEXT': 56, 'FIGURAL': 4})
    if _BC_OK:
        check('AXIS1-fully-observable-conformant-paper-is-clean-on-both-lines',
              _v == 'OK' and _c == 'OK')

    # (k) NO q_range ⇒ every count would be a fabricated zero. Skip and SAY SO.
    _sq = _src_stub(tq=60, sections=[{'name': 'S1', 'total_qs': 60}])
    _sq['axis_schedule'] = {'S1': {'status': 'ok',
                                   'axis1_target_per_mock': {'TEXT': 56, 'FIGURAL': 4}}}
    _sq['figural_qs'] = set(); _sq['figural_manifest_present'] = True
    _sq['figural_subtopics'] = {}; _sq['figural_reducible'] = {}; _sq['passage_linked'] = set()
    _reset(); _safe_gate('A-AXIS1', gate_axis1, [], _sq)
    _rq = {c: l for l, c, _m in RESULTS}
    check('AXIS1-section-without-q_range-is-skipped-not-failed',
          _rq.get('A-AXIS1') == _axv('OK')
          and (_rq.get('A-AXIS1-COVERAGE') == 'WARN' if _BC_OK else True))

    # (l) A MISSING FIGURAL MANIFEST IS NOT A PAPER WITH NO FIGURES. Reading absence as
    #     zero turns "I have no record" into a shortfall FAIL — the same conflation
    #     gate_images separates as `declared` vs `resolved`.
    # PRESENT manifest reporting zero figures against a budget of 4 IS a real shortfall
    # and must FAIL. This is the exact contrast that gives the next assertion meaning:
    # same observed counts, opposite verdicts, decided solely by whether a record exists.
    _v, _c = _cov(n_fig=0, target={'TEXT': 56, 'FIGURAL': 4})
    check('AXIS1-present-manifest-with-zero-figures-is-a-real-shortfall',
          _v == _axv('FAIL'))
    _sm = _src_stub(tq=60, sections=[{'name': 'S1', 'q_range': [1, 60], 'total_qs': 60}])
    _sm['axis_schedule'] = {'S1': {'status': 'ok',
                                   'axis1_target_per_mock': {'TEXT': 56, 'FIGURAL': 4}}}
    _sm['figural_qs'] = set(); _sm['figural_manifest_present'] = False
    _sm['figural_subtopics'] = {}; _sm['figural_reducible'] = {}; _sm['passage_linked'] = set()
    _reset(); _safe_gate('A-AXIS1', gate_axis1, [], _sm)
    _rm = {c: l for l, c, _m in RESULTS}
    # Coverage must WARN here in BOTH environments, but for different reasons: with the
    # engine, because FIGURAL has no observation source; without it, because nothing was
    # established at all. Either way the paper must not be reported as short of figures.
    check('AXIS1-absent-manifest-is-unestablished-not-a-shortfall',
          _rm.get('A-AXIS1') == _axv('OK')
          and (_rm.get('A-AXIS1-COVERAGE') == 'WARN' if _BC_OK else True))

    # (m) FIGURAL Qs BELONGING TO NO SECTION must be surfaced. Silent loss would
    #     under-count the exact quantity this gate exists to police.
    _so = _src_stub(tq=60, sections=[{'name': 'S1', 'q_range': [1, 30], 'total_qs': 30}])
    _so['axis_schedule'] = {'S1': {'status': 'ok',
                                   'axis1_target_per_mock': {'TEXT': 28, 'FIGURAL': 2}}}
    _so['figural_qs'] = {97, 98}; _so['figural_manifest_present'] = True
    _so['figural_subtopics'] = {}; _so['figural_reducible'] = {}; _so['passage_linked'] = set()
    _reset(); _safe_gate('A-AXIS1', gate_axis1, [], _so)
    check('AXIS1-orphan-figural-questions-are-reported',
          {c: l for l, c, _m in RESULTS}.get('A-AXIS1-COVERAGE') == 'WARN')

    # (n) AXIS-3 SHARES THE DISCIPLINE. An empty options_by_q means NAT is genuinely
    #     unknowable; asserting a shortfall from that is a verdict built on nothing.
    _s3 = _src_stub(tq=30, sections=[{'name': 'S1', 'q_range': [1, 30], 'total_qs': 30}])
    _s3['axis_schedule'] = {'S1': {'status': 'ok',
                                   'axis3_target_per_mock': {'MCQ': 16, 'NAT': 10, 'MSQ': 4}}}
    _s3['options_by_q'] = {}; _s3['msq_instruction_phrases'] = []
    _reset(); _safe_gate('A-AXIS3', gate_axis3, [], _s3)
    _r3 = {c: l for l, c, _m in RESULTS}
    check('AXIS3-absent-evidence-does-not-fail-the-paper', _r3.get('A-AXIS3') == _axv('OK'))
    if _BC_OK:
        check('AXIS3-absent-evidence-is-REPORTED', _r3.get('A-AXIS3-COVERAGE') == 'WARN')

    # (o) ENGINE-FREE HALF OF THE CONTRACT, asserted in EVERY environment. When
    #     blueprint_core is unreachable the verdict must degrade to NOT ESTABLISHED
    #     (never to a silent OK, which would be a vacuous pass) AND the coverage line
    #     must still be emitted — it is the line that says what went unchecked, so
    #     losing it exactly when the engine is missing is the worst possible time.
    check('AXIS1-both-lines-always-emitted',
          set(_axis_verdict(n_fig=4, target={'TEXT': 56, 'FIGURAL': 4}))
          >= {'A-AXIS1', 'A-AXIS1-COVERAGE'})
    check('AXIS1-verdict-degrades-to-NOT-ESTABLISHED-never-to-silent-OK',
          _axis_verdict(n_fig=26, target={'TEXT': 56, 'FIGURAL': 4}).get('A-AXIS1')
          in (('FAIL',) if _BC_OK else ('WARN',)))

    # (q) DI OBSERVABILITY (v2.25, GAP-2026-08-06-DI). DI was the last budgeted
    #     stimulus class with no producer record, so A-AXIS1 could only ever report it
    #     unestablished. With a di_manifest it is counted like any other class.
    _v, _c = _cov(n_fig=4, target={'TEXT': 50, 'FIGURAL': 4, 'DI': 6},
                  di_qs=range(1, 7), di_present=True)
    check('DI-observable-when-the-producer-recorded-it',
          _v == _axv('OK') and (_c == 'OK' if _BC_OK else True))

    # (r) AND IT IS NOW JUDGED, NOT MERELY SEEN. An over-produced DI must FAIL — this
    #     is the false-PASS half of the old defect, where DI fell into the TEXT residual
    #     and vanished. Mutation-verified: measures False on the v2.24.1 build.
    # FIGURAL target is 0 here ON PURPOSE, so DI is the ONLY class that can produce a
    # finding. An earlier draft left FIGURAL at 4 with 0 produced, and the fixture then
    # went green off the FIGURAL shortfall — it survived a mutation that deleted DI
    # observability entirely. A test that passes for the wrong reason is worse than no
    # test, because it reports coverage it does not have.
    _v, _c = _cov(n_fig=0, target={'TEXT': 60, 'FIGURAL': 0, 'DI': 0},
                  di_qs=range(1, 21), di_present=True)
    check('DI-over-production-is-caught-not-absorbed-into-TEXT', _v == _axv('FAIL'))

    # (s) A DI SHORTFALL IS A FINDING TOO — the gate is not one-sided.
    _v, _c = _cov(n_fig=0, target={'TEXT': 48, 'FIGURAL': 0, 'DI': 12},
                  di_qs=(), di_present=True)
    check('DI-shortfall-detected', _v == _axv('FAIL'))

    # (t) NO RECORD ⇒ UNESTABLISHED, NEVER A SILENT ZERO. A pre-v5.42 Step 7 writes no
    #     di_manifest; reading that absence as "no DI questions" would turn an unknown
    #     into a hard shortfall on every legacy exam.
    _v, _c = _cov(n_fig=4, target={'TEXT': 50, 'FIGURAL': 4, 'DI': 6},
                  di_qs=(), di_present=False)
    check('DI-absent-manifest-is-unestablished-not-a-shortfall',
          _v == _axv('OK') and (_c == 'WARN' if _BC_OK else True))

    # (u) DI IS NEVER INFERRED FROM A TABLE. Recorded as an executable reminder of the
    #     measurement that settles it: on IIT_JAM_BIOTECHNOLOGY 15-Feb-2026 the paper
    #     carries THREE Word tables — 'Vitamins|Symptoms' and 'Nitrogen compound|
    #     Oxidation state' are MATCH, only 'Reactant|Product|Standard Enthalpy' is DI.
    #     A table-presence heuristic reports 3 where the truth is 1, i.e. it trades a
    #     silent miss for a confident wrong answer. The gate reads di_qs and nothing else.
    _v, _c = _cov(n_fig=0, target={'TEXT': 59, 'FIGURAL': 0, 'DI': 1},
                  di_qs=[3], di_present=True)
    check('DI-counted-from-the-producer-record-only', _v == _axv('OK'))

    # (x) THE AUDITOR'S USE OF THE v1.45 ENGINE WORK (v2.28).
    #     blueprint_core gained 19 fixtures for figural_band / figural_target_series /
    #     figural_quota / schedule_figural_slots. audit_canonical gained ZERO while
    #     changing 14 lines, so BOTH of its new lines survived mutation at 221/221:
    #     deleting the axis1_target_series indexing, and passing observed_spread=None,
    #     each silently reverted the gate to false-FAILing real-shaped papers — exactly
    #     what those two fixes exist to prevent — with nothing objecting.
    #     THE ENGINE BEING WELL-TESTED SAYS NOTHING ABOUT THE CONSUMER USING IT.
    #     Verified by mutation before writing these: both reverts left every fixture green.
    _OBSF = [8, 3, 2, 6, 3]          # the reference exam's real per-paper figure counts

    def _axv2(n_fig, target, series=None, spread=None, mock_n=1, sec_qs=60):
        _s = _src_stub(tq=sec_qs, sections=[{'name': 'S1', 'q_range': [1, sec_qs],
                                             'total_qs': sec_qs}])
        _sec = {'status': 'ok', 'axis1_target_per_mock': target}
        if series is not None:
            _sec['axis1_target_series'] = series
        if spread is not None:
            _sec['axis1_observed_figural'] = spread
        _s['axis_schedule'] = {'S1': _sec}
        _s['mock_n'] = mock_n
        _s['figural_qs'] = set(range(1, n_fig + 1))
        _s['figural_manifest_present'] = True
        _s['figural_subtopics'] = {}; _s['figural_reducible'] = {}
        _s['passage_linked'] = set(); _s['di_qs'] = set(); _s['di_manifest_present'] = False
        _reset(); _safe_gate('A-AXIS1', gate_axis1, [], _s)
        return {c: l for l, c, _m in RESULTS}.get('A-AXIS1')

    # SERIES INDEXING. Mock 5 of the rotating series targets 2 figures; a paper carrying
    # 8 must FAIL. Drop the indexing and the gate falls back to the flat target of 5,
    # whose band admits 8 — the paper passes and the series means nothing.
    check('AXIS1-uses-THIS-mock-target-from-the-series',
          _axv2(8, {'TEXT': 55, 'FIGURAL': 5}, series=[8, 6, 3, 3, 2],
                spread=_OBSF, mock_n=5) == _axv('FAIL'))
    # And the positive half: mock 1 targets 8, so 8 figures is exactly right.
    check('AXIS1-series-accepts-a-figure-heavy-mock-when-that-is-its-target',
          _axv2(8, {'TEXT': 55, 'FIGURAL': 5}, series=[8, 6, 3, 3, 2],
                spread=_OBSF, mock_n=1) == _axv('OK'))

    # OBSERVED SPREAD. With the exam's own volatility the band is ±4, so a real
    # 8-figure paper passes against a target of 5. Pass observed_spread=None and the
    # band narrows to ±2 — the gate resumes rejecting genuine papers, which is the
    # failure mode that made the v2.24 band unusable.
    check('AXIS1-band-widens-to-the-exam-own-observed-spread',
          _axv2(8, {'TEXT': 55, 'FIGURAL': 5}, spread=_OBSF) == _axv('OK'))
    # Not a blanket amnesty: the 26-figure paper is still far outside even the wide band.
    check('AXIS1-wide-band-still-catches-the-original-defect',
          _axv2(26, {'TEXT': 55, 'FIGURAL': 5}, spread=_OBSF) == _axv('FAIL'))

    # TEXT RESIDUAL, pinned directly. No verdict depends on it (the residual class is
    # skipped by check_axis_conformance), so reverting it to `sec_qs - figural` left all
    # 221 fixtures green. Unreachable-by-assertion code drifts; the residual is the one
    # place an over-produced DI could hide, so its arithmetic is asserted as a unit.
    check('AXIS1-TEXT-residual-subtracts-every-stimulus-class',
          _axis1_observed(60, [1, 2, 3], 4, {10, 11}, 1, 60)
          == {'FIGURAL': 3, 'PASSAGE': 4, 'DI': 2, 'TEXT': 51})
    check('AXIS1-TEXT-residual-never-goes-negative',
          _axis1_observed(2, [1, 2], 3, {1, 2}, 1, 60)['TEXT'] == 0)
    check('AXIS1-observed-counts-only-inside-the-section',
          _axis1_observed(30, [1], 0, {5, 99}, 1, 30)['DI'] == 1)
    check('AXIS1-observed-total-on-junk',
          _axis1_observed(None, None, None, 'x', 1, 30)['TEXT'] == 0
          and _axis1_count_in(None, 1, 5) == 0
          and _axis1_count_in(['a', 2], 1, 5) == 1)

    # (v) A-AXIS1-OVERLAP (v2.26). Axis-1 classes must PARTITION the paper — one
    #     stimulus per question, which is why the targets are declared to sum to
    #     sec_qs. Three producer records are written by three code paths and nothing
    #     cross-checked them. Every assertion here is MUTATION-VERIFIED against v2.25,
    #     where the gate did not exist and the verdict map is empty.
    def _ovl(fig=(), di=(), pas=(), sec_qs=60, fp=True, dp=True, rp=False):
        _s = _src_stub(tq=sec_qs, sections=[{'name': 'S1', 'q_range': [1, sec_qs],
                                             'total_qs': sec_qs}])
        _s['figural_qs'] = set(fig); _s['figural_manifest_present'] = fp
        _s['di_qs'] = set(di);       _s['di_manifest_present'] = dp
        _s['passage_linked'] = set(pas); _s['rc_manifest_present'] = rp
        _reset(); _safe_gate('A-AXIS1-OVERLAP', gate_axis1_overlap, [], _s)
        return {c: l for l, c, _m in RESULTS}.get('A-AXIS1-OVERLAP')

    # THE CASE THAT MOTIVATED THE GATE: 60 figures AND 60 DI in a 60-question section.
    # 120 stimuli in 60 slots. v2.25 returned OK on exactly this input.
    check('OVERLAP-impossible-double-record-is-caught',
          _ovl(fig=range(1, 61), di=range(1, 61)) == 'FAIL')

    # A single shared question is enough — the defect does not need to be extreme to
    # corrupt the count, it just needs to be silent.
    check('OVERLAP-single-shared-question-is-caught',
          _ovl(fig=[1, 2, 3], di=[3]) == 'FAIL')
    check('OVERLAP-detected-across-every-manifest-pair',
          _ovl(fig=[1], pas=[1], rp=True) == 'FAIL'
          and _ovl(di=[7], pas=[7], rp=True) == 'FAIL')

    # AND IT IS NOT A BLANKET ALARM. Disjoint records are the normal case and must stay
    # clean, or the gate becomes noise and gets switched off — the failure mode that
    # made the v2.24 DI false-FAIL so damaging.
    check('OVERLAP-disjoint-manifests-are-clean',
          _ovl(fig=[1, 2, 3, 4], di=[10, 11]) == 'OK')
    check('OVERLAP-empty-manifests-are-clean', _ovl(fig=[], di=[]) == 'OK')

    # A "more stimuli than slots" arm was written here and REMOVED as provably
    # unreachable: disjoint sets confined to one section cannot outnumber it, so it
    # could never fire without the overlap arm firing first (verified by exhaustive
    # search, 20,000 randomised disjoint configurations, zero hits). This assertion
    # locks in the proof — disjoint records that FILL a section exactly stay clean.
    check('OVERLAP-disjoint-records-filling-a-section-exactly-are-clean',
          _ovl(fig=range(1, 9), di=range(9, 11), sec_qs=10) == 'OK')

    # FEWER THAN TWO RECORDS ⇒ nothing CAN overlap. Reported as such rather than passed
    # silently, so "no conflict" is distinguishable from "nothing to compare".
    check('OVERLAP-dormant-with-a-single-manifest',
          _ovl(fig=[1, 2], dp=False) == 'OK' and _ovl(fp=False, dp=False) == 'OK')

    # ENGINE-FREE IN EVERY ENVIRONMENT. Asserted unwrapped (no _axv): an integrity check
    # that goes dormant whenever something ELSE is missing is worth very little. This is
    # the lesson A-AXIS-UNGATED taught when it had to be lifted out of gate_axis1.
    check('OVERLAP-verdict-is-engine-independent',
          _ovl(fig=range(1, 61), di=range(1, 61)) == 'FAIL')

    # (w) ORPHAN REPORTING NOW COVERS EVERY STIMULUS CLASS (v2.26). A DI or passage
    #     question in no section leaves the denominator exactly as silently as a
    #     figural one, and the budget then looks satisfied because part of the paper
    #     stopped existing. Only figures were checked before.
    def _orph(cls_qs):
        _s = _src_stub(tq=60, sections=[{'name': 'S1', 'q_range': [1, 30],
                                         'total_qs': 30}])
        _s['axis_schedule'] = {'S1': {'status': 'ok',
                                      'axis1_target_per_mock': {'TEXT': 28, 'FIGURAL': 2}}}
        _s['figural_qs'] = set(cls_qs.get('FIGURAL', ()))
        _s['figural_manifest_present'] = True
        _s['figural_subtopics'] = {}; _s['figural_reducible'] = {}
        _s['passage_linked'] = set(cls_qs.get('PASSAGE', ()))
        _s['rc_manifest_present'] = 'PASSAGE' in cls_qs
        _s['di_qs'] = set(cls_qs.get('DI', ()))
        _s['di_manifest_present'] = 'DI' in cls_qs
        _reset(); _safe_gate('A-AXIS1', gate_axis1, [], _s)
        return next((m for l, c, m in RESULTS if c == 'A-AXIS1-COVERAGE'), '')
    check('ORPHAN-figural-outside-every-section-is-named',
          'FIGURAL Q(s) fall outside' in _orph({'FIGURAL': [97]}))
    check('ORPHAN-DI-outside-every-section-is-named',
          'DI Q(s) fall outside' in _orph({'FIGURAL': [1], 'DI': [98]}))
    check('ORPHAN-PASSAGE-outside-every-section-is-named',
          'PASSAGE Q(s) fall outside' in _orph({'FIGURAL': [1], 'PASSAGE': [99]}))
    check('ORPHAN-in-range-questions-are-not-flagged',
          'fall outside' not in _orph({'FIGURAL': [1, 2], 'DI': [3], 'PASSAGE': [4]}))

    # (p) _axis_sections — EACH REJECTION BRANCH IS NAMED, NOT JUST SKIPPED.
    #     Tested directly rather than through a gate because the gate's coverage WARN
    #     can also be raised by an unobservable class, so a gate-level fixture cannot
    #     tell WHICH cause fired and would pass even if the malformed-section report
    #     were deleted (mutation-verified: these four appends survived every gate-level
    #     fixture). A section silently vanishing is the worst outcome here — its
    #     questions leave the denominator and the budget looks satisfied because part
    #     of the paper stopped existing.
    _gs, _bs = _axis_sections({'sections': [
        {'name': 'GOOD', 'q_range': [1, 30]},        # well-formed
        'not-a-dict',                                 # → '<malformed section>'
        {'name': 'NORANGE'},                          # q_range absent
        {'name': 'STRRANGE', 'q_range': 'bad'},       # q_range not a sequence
        {'name': 'SHORT', 'q_range': [1]},            # q_range too short
        {'name': 'NONNUM', 'q_range': ['a', 'b']},    # non-numeric bounds
        {'name': 'REVERSED', 'q_range': [30, 1]},     # hi < lo
    ]})
    check('AXIS-SECTIONS-keeps-only-the-well-formed-section',
          _gs == [('GOOD', 1, 30)])
    check('AXIS-SECTIONS-names-every-rejected-section',
          _bs == ['<malformed section>', 'NORANGE', 'STRRANGE', 'SHORT',
                  'NONNUM', 'REVERSED'])
    check('AXIS-SECTIONS-non-dict-section-is-named-not-dropped',
          '<malformed section>' in _axis_sections({'sections': [42]})[1])
    check('AXIS-SECTIONS-missing-range-is-named',
          _axis_sections({'sections': [{'name': 'X'}]})[1] == ['X'])
    check('AXIS-SECTIONS-non-numeric-bounds-are-named',
          _axis_sections({'sections': [{'name': 'X', 'q_range': ['a', 2]}]})[1] == ['X'])
    check('AXIS-SECTIONS-reversed-range-is-named',
          _axis_sections({'sections': [{'name': 'X', 'q_range': [9, 2]}]})[1] == ['X'])
    check('AXIS-SECTIONS-total-on-hostile-input',
          all(_axis_sections(_h) == ([], []) for _h in
              ({}, {'sections': None}, {'sections': 'x'}, {'sections': 42})))

    # (g) A-AXIS-UNGATED — the rule that stops this returning as Axis-4. An axis the
    #     blueprint marks enforcement:"hard" with no gate here is itself a finding.
    #     axis1/axis3 are gated, so a normal schedule is clean; a fabricated axis4 is not.
    def _ungated(sched):
        _s = _src_stub(tq=60); _s['axis_schedule'] = sched
        _reset(); _safe_gate('A-AXIS-UNGATED', gate_axis_ungated, [], _s)
        return {c: l for l, c, _m in RESULTS}.get('A-AXIS-UNGATED')
    # NOT wrapped in _axv: this gate is engine-free ON PURPOSE, so it must return a real
    # verdict even where blueprint_core is unreachable. Asserting the raw value here is
    # what proves that independence — the property is the whole point of the gate.
    check('AXIS-UNGATED-clean-when-every-hard-axis-is-gated',
          _ungated({'S1': {'status': 'ok', 'axis1_enforcement': 'hard',
                           'axis3_enforcement': 'hard'}}) == 'OK')
    check('AXIS-UNGATED-detects-an-enforced-axis-with-no-gate',
          _ungated({'S1': {'status': 'ok', 'axis4_enforcement': 'hard'}}) == 'FAIL')
    check('AXIS-UNGATED-dormant-without-axis-schedule', _ungated({}) == 'OK')

    # 53b — MATH-TOKEN raster name is an A-MATHRASTER finding (kills math_raster).
    check('MATHRASTER-math-token-name-is-a-finding',
          _img_verdict(['q1_problem.png', 'q1_eqn.png'])
          .get('A-MATHRASTER') == 'FAIL')

    # 53c — NON-CANONICAL image name routes to the Part-B view WARN (warn_view).
    check('MATHRASTER-VIEW-noncanonical-name-warns',
          _img_verdict(['q1_problem.png', 'Picture 2.png'])
          .get('A-MATHRASTER-VIEW') == 'WARN')

    # 53d — TWO IMAGES ON ONE LINE is an A-FIGCOMP-LINE finding (multi_per_line).
    def _b_twoline(d):
        # v2.21.9 — Inches is now a MODULE-level import (line 42). A function-local
        # import here would shadow it for the WHOLE of self_test(), unbinding it for
        # every fixture defined earlier in the same scope.
        d.add_paragraph('Q.1  Study the figure.')
        _pp = d.add_paragraph()
        for _ in range(2):
            _pp.add_run().add_picture(io.BytesIO(_png_bytes()), width=Inches(1.0))
    _p53d = _mini_doc(tmp, _b_twoline)
    _mm53d = gate_zip(_p53d)
    _t, _bl53d = parse_blocks(Document(_p53d))
    _reset(); gate_images(_bl53d, _fig_src(), _mm53d)
    check('FIGCOMP-LINE-two-images-one-line-is-a-finding',
          any(c == 'A-FIGCOMP-LINE' and l == 'FAIL' for l, c, m in RESULTS))

    # 53e — FIGURE-REFERENCE PROSE in a ZERO-IMAGE block is a finding
    #       (kills figtext_prose). A figural subtopic rendered as prose is a
    #       figure that was never drawn.
    def _b_prose(d):
        d.add_paragraph('Q.1  In the given figure, find the value of X.')
        for _i in range(1, 5):
            d.add_paragraph(f'{_i}.  Option {_i}')
    _p53e = _mini_doc(tmp, _b_prose)
    _mm53e = gate_zip(_p53e)
    _t, _bl53e = parse_blocks(Document(_p53e))
    _reset(); gate_images(_bl53e, _fig_src(), _mm53e)
    check('FIGTEXT-PROSE-zero-image-figure-reference-is-a-finding',
          any(c == 'A-FIGTEXT-PROSE' and l == 'FAIL' for l, c, m in RESULTS))

    # 53f — v2.21.4 DEAD-BRANCH LOCK. A REGISTRY-DECLARED FIGURAL question that
    #       renders ZERO images is a finding. The `if not block_imgs: continue`
    #       sat ABOVE the stem_only arm, so `len(block_imgs) < 1` could NEVER be
    #       true: that arm was DEAD CODE and a figure that was never drawn passed
    #       A-FIGCOMP clean unless its stem happened to match the prose pattern —
    #       detection depended on the WORDING of the stem, not on the absence of
    #       the figure. Membership comes from the REGISTRY set only, never from
    #       figural_cue_keywords (which contain ordinary MCQ phrases like
    #       'which of the'); 53f2 guards that a NON-figural text question with
    #       zero images stays clean.
    def _b_noimg(d):
        d.add_paragraph('Q.1  Which of the following is correct?')
        for _i in range(1, 5):
            d.add_paragraph(f'{_i}.  Option {_i}')
    _p53f = _mini_doc(tmp, _b_noimg)
    _mm53f = gate_zip(_p53f)
    _t, _bl53f = parse_blocks(Document(_p53f))
    _reset(); gate_images(_bl53f, _fig_src('stem_only', figq=(1,)), _mm53f)
    _f_declared = any(c == 'A-FIGCOMP' and l == 'WARN' and '0img' in m
                      for l, c, m in RESULTS)
    _reset(); gate_images(_bl53f, _fig_src('stem_only', figq=()), _mm53f)
    _f_plain = any(c == 'A-FIGCOMP' and l == 'OK' for l, c, m in RESULTS)
    check('FIGCOMP-declared-figural-with-zero-images-is-a-finding',
          _f_declared and _f_plain)

    # 53h — OPTIONS_ONLY SHORT SET is a finding. Step-7 G-FIGURAL-COMPOSITE:
    #       options_only requires ">=n option images, no problem image required",
    #       so 3 images where OPTIONS_COUNT is 4 means an option was never drawn.
    #       Guarded by the exact-count case staying clean.
    check('FIGCOMP-options-only-short-set-is-a-finding',
          _img_verdict(_CANON5[1:4], role='options_only').get('A-FIGCOMP') == 'WARN'
          and _img_verdict(_CANON5[1:], role='options_only').get('A-FIGCOMP') == 'OK')

    # 6b-6c. v2.21.6 — A-ZIP MUTATION CLOSURE. A-ZIP proves every rId referenced by
    #     document.xml resolves to a real part. BOTH failure modes were untested:
    #     an rId with NO relationship entry, and an rId whose relationship points at
    #     a part that is NOT IN THE ZIP. A docx failing either is structurally
    #     broken — images silently vanish in Word — so a silent A-ZIP is severe.
    def _zip_verdict(mutate):
        _src_docx = _img_doc(['q1_problem.png'])
        _out = os.path.join(tmp, f'zipmut_{abs(hash(mutate)) % 99999}.docx')
        with zipfile.ZipFile(_src_docx) as zin, \
             zipfile.ZipFile(_out, 'w', zipfile.ZIP_DEFLATED) as zout:
            for _i in zin.infolist():
                _nm, _data = _i.filename, zin.read(_i.filename)
                _keep, _data = mutate(_nm, _data)
                if _keep:
                    zout.writestr(_i, _data)
        _reset(); gate_zip(_out)
        return {c: l for l, c, m in RESULTS}.get('A-ZIP')

    # 6b — rId referenced but ABSENT from the .rels (no relationship at all).
    def _mut_drop_rel(nm, data):
        if nm == 'word/_rels/document.xml.rels':
            # the image relationship Type ends '/relationships/image' (lowercase)
            data = re.sub(rb'<Relationship\b[^>]*/image"[^>]*/?>', b'', data)
        return True, data
    # 6c — relationship present but the TARGET PART is missing from the archive.
    def _mut_drop_media(nm, data):
        return (not nm.startswith('word/media/')), data
    check('ZIP-unresolved-rId-is-a-finding',
          _zip_verdict(_mut_drop_rel) == 'FAIL'
          and _zip_verdict(_mut_drop_media) == 'FAIL'
          and _zip_verdict(lambda nm, d: (True, d)) == 'OK')

    # 53k-53m. v2.21.8 — RA-9 EXAM-INDEPENDENCE: A-FIGTEXT-PROSE MUST NOT ASSUME
    #     ENGLISH. The detector was a HARDCODED English regex carrying reasoning-exam
    #     shape nouns. On a non-English paper it matched nothing and the gate printed
    #     a clean OK — a FALSE ASSURANCE, claiming "no figure-reference prose" on a
    #     paper it never examined. RA-9: "Hardcode nothing. A missing value -> SKIP
    #     the dependent check with a logged reason, never a hardcoded substitute."
    def _prose_verdict(stem, lang, phrases=None):
        def _b(d):
            d.add_paragraph(f'Q.1  {stem}')
            for _i in range(1, 5):
                d.add_paragraph(f'{_i}.  Option {_i}')
        _p = _mini_doc(tmp, _b)
        _t, _bl = parse_blocks(Document(_p))
        _s = _fig_src(); _s['options_by_q'] = {}; _s['language'] = lang
        _s['section_rules_text'] = ''; _s['concept_map'] = {}
        if phrases:
            _s['figure_reference_phrases'] = phrases
        _reset(); gate_images(_bl, _s, {})
        return {c: l for l, c, m in RESULTS}.get('A-FIGTEXT-PROSE')

    # 53k — ENGLISH behaviour is unchanged (both directions).
    check('FIGTEXT-PROSE-english-default-unchanged',
          _prose_verdict('In the given figure, find X.', 'english') == 'FAIL'
          and _prose_verdict('Compute the value of X.', 'english') == 'OK')

    # 53l — NON-ENGLISH with NOTHING declared must report DORMANT (WARN with a named
    #       reason), NEVER a clean OK. Reporting OK here would certify a detector
    #       that did not run — the false-clean class this corpus keeps rediscovering.
    check('FIGTEXT-PROSE-non-english-undeclared-is-dormant-not-ok',
          _prose_verdict('\u0926\u0940 \u0917\u0908 \u0906\u0915\u0943\u0924\u093f \u092e\u0947\u0902 X', 'hindi') == 'WARN')

    # 53m — NON-ENGLISH WITH section_rules figure_reference_phrases DECLARED detects
    #       normally, in that exam's own language, and stays clean when the prose is
    #       absent. Both halves, so the fix cannot be "achieved" by always warning.
    _hi = ['\u0926\u0940 \u0917\u0908 \u0906\u0915\u0943\u0924\u093f \u092e\u0947\u0902']
    check('FIGTEXT-PROSE-non-english-declared-phrases-work',
          _prose_verdict('\u0926\u0940 \u0917\u0908 \u0906\u0915\u0943\u0924\u093f \u092e\u0947\u0902 X', 'hindi', _hi) == 'FAIL'
          and _prose_verdict('X \u0915\u093e \u092e\u093e\u0928', 'hindi', _hi) == 'OK')

    # 53i — v2.21.5 ND10 FIGURAL-NAT EXEMPTION, BOTH HALVES. Create.md R-FIGURAL
    #       v4.7 FIGURAL-NAT VARIANT: a figural question whose subtopic is
    #       answer_type=='numerical' has a PROBLEM image (or series images) but
    #       ZERO option images, and G-FIGURAL-COMPOSITE "must skip its
    #       per-option-image arm" for it. v2.21.4 tightened stem_and_options to
    #       oc+1 images WITHOUT reading that exemption, so a 3-image figural-NAT
    #       series false-WARNed and routed a human to "fix" a CORRECT paper.
    #       The registry's options_by_q is the signal (same one gate_options
    #       reads); concept_map/nat_subtopic_ids cannot be relied on because
    #       concept_map is {} on any run without a dossier or --key.
    #       BOTH HALVES are asserted so the fix cannot be "achieved" by disabling
    #       the arm: the SAME 3-image block is OK when the registry marks it NAT
    #       and a FINDING when it does not.
    def _img_verdict_obq(names, obq, role='stem_and_options', oc=4, figq=(1,)):
        _p = _img_doc(list(names))
        _mm = gate_zip(_p)
        _doc = Document(_p); _t, _bl = parse_blocks(_doc)
        _s = _fig_src(role, oc, figq); _s['options_by_q'] = obq
        _reset(); gate_images(_bl, _s, _mm)
        return {c: l for l, c, m in RESULTS}
    _nat3 = ['q1_problem.png', 'q1_problem_2.png', 'q1_problem_3.png']
    check('FIGCOMP-figural-NAT-exempt-from-per-option-arm-ND10',
          _img_verdict_obq(_nat3, {'1': 0}).get('A-FIGCOMP') == 'OK'
          and _img_verdict_obq(_nat3, {'1': 4}).get('A-FIGCOMP') == 'WARN')

    # 53j — ND10 GUARD: a figural-NAT with ZERO images is STILL a finding. ND10
    #       exempts the per-OPTION arm only; it still requires >=1 problem image.
    def _b_natnoimg(d):
        d.add_paragraph('Q.1  Compute the area. (Enter numerical value)')
    _p53j = _mini_doc(tmp, _b_natnoimg)
    _mm53j = gate_zip(_p53j)
    _t, _bl53j = parse_blocks(Document(_p53j))
    _s53j = _fig_src('stem_and_options'); _s53j['options_by_q'] = {'1': 0}
    _reset(); gate_images(_bl53j, _s53j, _mm53j)
    check('FIGCOMP-figural-NAT-with-zero-images-still-a-finding',
          any(c == 'A-FIGCOMP' and l == 'WARN' and '0img' in m
              for l, c, m in RESULTS))

    # 53g — v2.21.4 PARTIAL-OPTION-SET LOCK. stem_and_options requires the FULL
    #       set: Step-7 G-FIGURAL-COMPOSITE says "problem image + one separate
    #       image per option" (oc+1). The check was `len(block_imgs) == 1`, so a
    #       block rendering 2, 3 or 4 images — a problem figure with options
    #       SILENTLY UNDRAWN — passed clean. Only the degenerate 1-image case was
    #       caught. A candidate cannot answer a question whose option figures were
    #       never rendered.
    check('FIGCOMP-partial-option-image-set-is-a-finding',
          all(_img_verdict(_CANON5[:_k]).get('A-FIGCOMP') == 'WARN'
              for _k in (2, 3, 4)))

    _b53, _d53, _r53 = _attach(_img_doc(['q1_problem.png', 'q1_opt1.png']))
    check('IMAGES-attached-to-block',
          _d53 == 2 and _r53 == 2 and len(_b53[0].images) == 2
          and all(i.get('path') and os.path.exists(i['path']) for i in _b53[0].images))

    # 54. NAME + PER-DRAWING ALT TEXT — A-FIGALT reads @descr, so a drawing must
    #     carry ITS OWN, not the neighbouring drawing's (para_images_ext walks
    #     each <w:drawing> as a unit rather than zipping two flat lists).
    check('IMAGES-name-and-descr-per-drawing',
          [i['name'] for i in _b53[0].images] == ['q1_problem.png', 'q1_opt1.png']
          and _b53[0].images[0]['descr'] == 'alt for q1_problem.png'
          and _b53[0].images[1]['descr'] == 'alt for q1_opt1.png')

    # 55. TABLE-EMBEDDED DRAWINGS COUNTED — a DI chart or a figure/option fusion
    #     table puts images in cells; a block-level paras scan misses them all.
    _b55, _d55, _r55 = _attach(_img_doc(['q1_stim.png'], in_table=True))
    check('IMAGES-inside-tables-counted', _d55 == 1 and _r55 == 1)

    # 56. THE VACUOUS-PASS CATCH. With figures present the gates must report a
    #     NON-ZERO evaluated count. On v2.11-v2.12.1 every one of these printed
    #     "0 figure(s) conform." and this fixture fails on that build.
    r = _run_figgates(_b53)
    check('FIGGATES-not-vacuous',
          all(any(c == g and '0 figure(s)' not in m for l, c, m in r)
              for g in _FIGGATES))

    # 56b. v2.25 — A DROPPED GATE IS A DEFECT: a G-FIGFIT finding from
    #      audit_figure() must surface as an A-FIGFIT FAIL line. On v2.13-v2.24
    #      this fixture fails: the finding was collected and never printed.
    r = _run_figgates(_b53, legacy=False, findings=['A-FIGFIT: ink lies OUTSIDE the frame by 0.1 in'])
    check('FIGGATES-v555-geometry-finding-is-printed',
          any(c == 'A-FIGFIT' and l == 'FAIL' and 'OUTSIDE' in m for l, c, m in r))
    r = _run_figgates(_b53, legacy=False, findings=['A-FIGTEXTINK: text colour #D55E00 is 3.87:1'])
    check('FIGGATES-v580-colour-finding-is-printed',
          any(c == 'A-FIGTEXTINK' and l == 'FAIL' and '3.87' in m for l, c, m in r))
    # 56b-2 v2.34 (GAP-2026-11-02 G1): an AMBER finding is a WARN line, never a FAIL —
    #   a FAIL made the auditor exit 1 and S13-4c stop the run ("ALWAYS complete"
    #   contradicted). On v2.33 this fixture fails: the AMBER line was a FAIL.
    r = _run_figgates(_b53, legacy=False, sev='AMBER',
                      findings=['A-FIGCOLOUR: 0.000% coloured pixels'])
    check('FIGGATES-v234-amber-is-warn-not-fail',
          any(c == 'A-FIGCOLOUR' and l == 'WARN' and m.startswith('AMBER') for l, c, m in r)
          and not any(l == 'FAIL' for l, c, m in r))
    # 56b-3 v2.34 (G5): VOID_ITEM is REPAIRED via the ladder — never "drop" — and is
    #   recorded per question for the S13-2F worklist.
    r = _run_figgates(_b53, legacy=False, sev='VOID_ITEM',
                      findings=['G-FIGMARK: 1 mark(s) drawn but the stem names no site'])
    check('FIGGATES-v234-void-item-is-repair-not-drop',
          any(c == 'A-FIGMARK' and l == 'FAIL' and 'REPAIRED through' in m
              and 'drop or' not in m for l, c, m in r)
          and any(f['gate'] == 'A-FIGMARK' and f['q'] == '1' for f in ITEM_FINDINGS))
    # 56c. v2.25 — SET-LEVEL gates run on the option set, not per figure.
    _b56c = [Block(1)]
    _b56c[0].images = [{'name': f'q1_opt{i}.png', 'rid': f'rId{i}', 'part': f'image{i}.png',
                        'descr': 'x', 'path': _b53[0].images[0]['path']} for i in (1, 2)]
    _s56c = {f'q1_opt{i}.png': {'question': 1, 'role': 'option', 'placement_scale': 1.0}
             for i in (1, 2)}
    r = _run_figgates(_b56c, specs=_s56c, legacy=False,
                      setfindings=['A-FIGOPTUNIF: option 2 differs'])
    check('FIGGATES-set-level-gate-evaluated-on-option-set',
          any(c == 'A-FIGOPTUNIF' and l == 'FAIL' and 'differs' in m for l, c, m in r))
    # 56d. A set gate that RAISES is reported under ITS OWN gate id (G-FIGOPTUNIF ->
    #      A-FIGOPTUNIF), never under an unregistered id and never as coverage loss.
    r = _run_figgates(_b56c, specs=_s56c, legacy=False, setraise=True)
    check('FIGGATES-set-gate-exception-reported-on-own-line',
          any(c == 'A-FIGOPTUNIF' and 'could not be evaluated' in m for l, c, m in r)
          and not any('unusable' in m for l, c, m in r))
    # 56e. Option specs with NO question number are never pooled into one set.
    _s56e = {f'q1_opt{i}.png': {'role': 'option', 'placement_scale': 1.0} for i in (1, 2)}
    r = _run_figgates(_b56c, specs=_s56e, legacy=False,
                      setfindings=['A-FIGOPTUNIF: option 2 differs'])
    check('FIGGATES-unnumbered-options-not-pooled',
          not any(c == 'A-FIGOPTUNIF' and l == 'FAIL' for l, c, m in r))

    # 57. ROSTER INVARIANCE (§R15) — exactly ONE line per figure gate, with and
    #     without figures. Also locks out the duplicate second A-FIGDPI line the
    #     old EC-V18 note emitted, which would have broken the count signal.
    _b57, _, _ = _attach(_mini_doc(tmp, lambda d: _add_q(d, 1)))
    r0 = _run_figgates(_b57)
    check('FIGGATES-roster-invariant',
          all(sum(1 for _, c, _ in r if c == g) == 1 for g in _FIGGATES)
          and all(sum(1 for _, c, _ in r0 if c == g) == 1 for g in _FIGGATES))

    # 58. ZERO-IMAGE PAPER IS DORMANT, NOT "CONFORMANT" — a paper with no
    #     drawings must say so, never claim a conformance it never tested.
    check('FIGGATES-zero-image-dormant',
          all(any(c == g and l == 'OK' and 'dormant' in m for l, c, m in r0)
              for g in _FIGGATES))

    # 59. DECLARED-BUT-UNREADABLE ⇒ COVERAGE WARN (D3, edge case 6 applied here):
    #     drawings present but none openable is a coverage GAP, never a pass.
    _b59 = [Block(1)]
    _b59[0].images = [{'name': 'q1_problem.png', 'rid': 'rId9',
                       'part': 'image1.png', 'descr': '', 'path': None}]
    r = _run_figgates(_b59)
    check('FIGGATES-declared-unreadable-warns',
          all(any(c == g and l == 'WARN' and 'NOT ESTABLISHED' in m
                  for l, c, m in r) for g in _FIGGATES))

    # 60. SPEC TRANSPORT RESOLVES (D2) — registry-borne figure_specs keyed by the
    #     canonical docPr name, with extension-stripped and media-part fallbacks.
    _spec = {'class': 'data_series', 'placement_scale': 1.0}
    check('FIGSPEC-transport-resolves',
          resolve_figure_spec({'name': 'q1_problem.png', 'part': 'image1.png'},
                              {'q1_problem.png': _spec}) is _spec
          and resolve_figure_spec({'name': 'q1_problem.png', 'part': ''},
                                  {'q1_problem': _spec}) is _spec
          and resolve_figure_spec({'name': '', 'part': 'image1.png'},
                                  {'image1.png': _spec}) is _spec
          and resolve_figure_spec({'name': 'Picture 1', 'part': 'image9.png'},
                                  {'q1_problem.png': _spec}) == {})

    # 61. NON-LEGACY DEFECT BLOCKS CERTIFICATION — a v5.33+ render that carries a
    #     sidecar and still regresses is a real FAIL; exit is non-zero (MANDATE D).
    r = _run_figgates(_b53, specs={'q1_problem.png': _spec, 'q1_opt1.png': _spec},
                      legacy=False, findings=['A-FIGSCALE: scale 0.5 != 1.0'])
    check('FIGGATES-nonlegacy-defect-fails',
          any(c == 'A-FIGSCALE' and l == 'FAIL' and 'REGRESSION' in m for l, c, m in r))

    # 62. EC-V18 IS A DELIVERY TOLERANCE — the SAME finding on a pre-v5.33 figure
    #     with no sidecar must stay LOUD but must NOT block: the spec's EC-V18 is
    #     non-negotiable that ~200 existing exams "keep auditing AND DELIVERING
    #     untouched". A FAIL here exits non-zero and MANDATE D then refuses to
    #     certify — turning a coverage fix into an estate-wide outage.
    r = _run_figgates(_b53, legacy=True, findings=['A-FIGSCALE: scale 0.5 != 1.0'])
    check('FIGGATES-legacy-degrades-without-blocking',
          any(c == 'A-FIGSCALE' and l == 'WARN' and 'EC-V18' in m for l, c, m in r)
          and not any(c == 'A-FIGSCALE' and l == 'FAIL' for l, c, _ in r))

    # 63. END-TO-END WIRING THROUGH run_audit — THE M1 FIXTURE.
    #     Fixtures 53-62 call attach_block_images() directly, so every one of
    #     them still passes if the CALL inside run_audit is deleted. That is the
    #     precise shape of the v2.10 defect this whole gap family descends from:
    #     the delegation was written at the call sites and never bound, and no
    #     fixture exercised the real entry point. Mutation-verified: removing the
    #     run_audit call fails THIS check and only this check.
    _StubFC.LEGACY = True; _StubFC.FINDINGS = []
    sys.modules['figural_core'] = _StubFC
    _e2e = _img_doc(['q1_problem.png', 'q1_opt1.png'])
    _args63 = argparse.Namespace(docx=_e2e, blueprint=None, rules=None,
                                 manifest=None, registry=None, mockN=1,
                                 final=False, audit_state=None, key=None,
                                 self_test=True)
    _so = sys.stdout
    try:
        sys.stdout = io.StringIO()
        run_audit(_args63)
        _r63 = list(RESULTS)
    finally:
        sys.stdout = _so
    check('FIGGATES-wired-into-run-audit',
          all(any(c == g and '0 figure(s)' not in m and 'NOT ESTABLISHED' not in m
                  and 'dormant' not in m for l, c, m in _r63) for g in _FIGGATES))

    # 64. PER-FIGURE FAULT ISOLATION — ONE BAD SPEC MUST NOT COST ELEVEN GATES
    #     THEIR VERDICT. Found empirically while testing D2 against a real paper:
    #     a partially-recorded FigureSpec (render_figure() fills png_px /
    #     font_pt_native / placement_scale only AFTER it reads the artefact back,
    #     so a render that died mid-way leaves a shape the gates index into)
    #     raised TypeError out of g_figlabel(); _safe_gate turned it into
    #     A-GATEERROR and the WHOLE A-IMAGES gate died — twelve gate lines gone,
    #     roster 47 -> 36, the §R15 invariance v2.12 had just restored broken by
    #     one figure. The spec now arrives from the REGISTRY, i.e. from outside
    #     this process, so a per-item L3 guard is mandatory, exactly as v2.12
    #     required one for blueprint_core's call sites.
    class _RaisingFC(_StubFC):
        @staticmethod
        def audit_figure(spec, png, descr=None):
            raise TypeError('list indices must be integers or slices, not str')
    _StubFC.LEGACY = True; _StubFC.FINDINGS = []
    sys.modules['figural_core'] = _RaisingFC
    _s64 = _src_stub(tq=1); _s64['figure_specs'] = {}
    _reset()
    _safe_gate('A-IMAGES', gate_images, _b53, _s64, {})
    _r64 = [(l, c, m) for l, c, m in RESULTS if c.startswith('A-FIG') or c == 'A-GATEERROR']
    check('FIGGATES-per-figure-fault-isolation',
          not any(c == 'A-GATEERROR' for _, c, _ in _r64)
          and all(sum(1 for _, c, _ in _r64 if c == g) == 1 for g in _FIGGATES)
          and all(any(c == g and l == 'WARN' and 'NOT ESTABLISHED' in m
                      for l, c, m in _r64) for g in _FIGGATES))

    if _saved_fc is not None:
        sys.modules['figural_core'] = _saved_fc
    else:
        sys.modules.pop('figural_core', None)

    # ════════════════════════════════════════════════════════════════════
    # v2.14 — B3 FACT CONTEXT DISCIPLINE regression lock
    # ════════════════════════════════════════════════════════════════════
    # B3 moves the raw search result OUT of the reasoning stream and onto disk,
    # so the saved file becomes the ONLY copy of the evidence. C5 previously
    # accepted any file >= 1 byte, which was tolerable while the result was also
    # duplicated in context and is NOT tolerable now: without a shape check the
    # discipline silently degrades from "save the result" to "touch a file".
    def _fact_state(name, recs, q='1', extra=None):
        pth = os.path.join(_evd, name)
        with open(pth, 'w', encoding='utf-8') as fh:
            if isinstance(recs, str):
                fh.write(recs)
            else:
                json.dump(recs, fh)
        srcs = [{'url': 'u', 'date': 'd', 'saved': pth}]
        ent = {'status': 'verified', 'answer_cardinality': 'single',
               'answer_unique': True, 'is_factual': True,
               'fact_sources': srcs, 'artefact_stamps': {}}
        led = {q: ent}
        if extra:
            led.update(extra)
        return {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
                'ledger': {'entries': led}}, pth

    _GOODREC = {'query': 'q', 'url': 'https://example.org/a',
                'retrieved_at': '2026-08-01T00:00:00Z', 'snippet': 's'}

    # 65. WELL-FORMED RECORD → C5 PASS (the positive control).
    _reset()
    stA, _ = _fact_state('f_ok.json', _GOODREC)
    rc = completion_gate(_write_state('stA.json', stA), 1, bcg, dcg)
    check('CG-fact-record-wellformed-passes',
          not any(c == 'C5' and l == 'FAIL' for l, c, _ in RESULTS))

    # 66. ONE-BYTE STUB → C5 FAIL. This is the exact file that CERTIFIED before
    #     v2.14 and that B3 makes dangerous.
    _reset()
    stB, _ = _fact_state('f_stub.json', 'x')
    rc = completion_gate(_write_state('stB.json', stB), 1, bcg, dcg)
    check('CG-fact-stub-file-fails',
          rc == 1 and any(c == 'C5' and l == 'FAIL' for l, c, _ in RESULTS))

    # 67. MISSING A MANDATED FIELD → C5 FAIL, naming the FIELD (never the fact —
    #     MANDATE 0). RA-11 requires query + URL + retrieval-time + snippet.
    _reset()
    _partial = dict(_GOODREC); _partial.pop('retrieved_at')
    stC, _ = _fact_state('f_partial.json', _partial)
    rc = completion_gate(_write_state('stC.json', stC), 1, bcg, dcg)
    check('CG-fact-missing-field-fails',
          rc == 1 and any(c == 'C5' and l == 'FAIL' and 'retrieved_at' in m
                          for l, c, m in RESULTS))

    # 68. BLANK FIELD IS NOT A FIELD — an empty url must fail exactly like an
    #     absent one, or "save the record" becomes "save the keys".
    _reset()
    _blank = dict(_GOODREC); _blank['url'] = '   '
    stD, _ = _fact_state('f_blank.json', _blank)
    rc = completion_gate(_write_state('stD.json', stD), 1, bcg, dcg)
    check('CG-fact-blank-field-fails',
          rc == 1 and any(c == 'C5' and l == 'FAIL' and 'url' in m
                          for l, c, m in RESULTS))

    # 69. CACHE REUSE IS LEGITIMATE — B3 dedupes a concept shared by several
    #     questions to ONE search. A record LIST, and one file referenced by two
    #     questions, must both certify; the gate reports the reuse rather than
    #     treating it as a shortfall.
    _reset()
    dcg2, bcg2 = _cg_doc(lambda d: (_add_q(d, 1), _add_q(d, 2)))
    _shared = os.path.join(_evd, 'f_shared.json')
    with open(_shared, 'w', encoding='utf-8') as fh:
        json.dump([_GOODREC, dict(_GOODREC, query='q2')], fh)
    _ent = {'status': 'verified', 'answer_cardinality': 'single',
            'answer_unique': True, 'is_factual': True,
            'fact_sources': [{'url': 'u', 'date': 'd', 'saved': _shared}],
            'artefact_stamps': {}}
    stE = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
           'ledger': {'entries': {'1': dict(_ent), '2': dict(_ent)}}}
    rc = completion_gate(_write_state('stE.json', stE), 2, bcg2, dcg2)
    check('CG-fact-cache-reuse-passes',
          not any(c == 'C5' and l == 'FAIL' for l, c, _ in RESULTS)
          and any(c == 'C5' and 'cache reuse' in m for _, c, m in RESULTS))

    # ════════════════════════════════════════════════════════════════════
    # v2.15 — C1 CROSS-SESSION CHECKPOINT regression lock
    # ════════════════════════════════════════════════════════════════════
    # RA-18 claimed "resume-safe" while storing the ledger AND the evidence tree
    # under /home/claude, which does not survive a session boundary. Resume
    # therefore worked inside one session and not across one, and the failure was
    # fatal rather than degraded: C5/C6 assert that every stamped evidence file
    # EXISTS, so a perfectly remembered ledger could not certify once the files
    # were gone. Fixture 71 is the one that matters — it proves a checkpoint
    # taken in one container and restored into another still CERTIFIES.
    _ckdir = os.path.join(tmp, 'ck'); os.makedirs(_ckdir, exist_ok=True)
    _ck_evd = os.path.join(_ckdir, 'evidence'); os.makedirs(_ck_evd, exist_ok=True)
    os.makedirs(os.path.join(_ck_evd, 'facts'), exist_ok=True)
    _ck_fact = os.path.join(_ck_evd, 'facts', 'q1_abc.json')
    with open(_ck_fact, 'w', encoding='utf-8') as fh:
        json.dump(_GOODREC, fh)
    _ck_paper = _mini_doc(tmp, lambda d: _add_q(d, 1))
    _ck_state = os.path.join(_ckdir, 'audit_state.json')
    _ck_st = {'mock': 1, 'exam_code': 'EX', 'paper_id': 'MOCK:M01', 'K': 1,
              'batches_done': [1], 'evidence_dir': _ck_evd,
              'ledger': {'entries': {'1': {'status': 'verified',
                          'answer_cardinality': 'single', 'answer_unique': True,
                          'is_factual': True,
                          'fact_sources': [{'url': 'u', 'date': 'd', 'saved': _ck_fact}],
                          'artefact_stamps': {}}}}}
    with open(_ck_state, 'w', encoding='utf-8') as fh:
        json.dump(_ck_st, fh)
    _ck_zip = os.path.join(tmp, 'ck.zip')
    _man = make_checkpoint(_ck_state, _ck_zip, docx_path=_ck_paper,
                           exam='EX', mockN=1)

    # 70. BUNDLE IS COMPLETE AND SELF-DESCRIBING — state + evidence + paper, an
    #     identity triple, and a sha256 for every member.
    check('CK-bundle-complete',
          _man['schema'] == CHECKPOINT_SCHEMA and _man['exam_code'] == 'EX'
          and _man['mock'] == 1 and _man['ledger_entries'] == 1
          and _man['evidence_files'] == 1 and _man['paper_md5']
          and 'audit_state.json' in _man['files']
          and any(a.startswith('evidence/') for a in _man['files'])
          and any(a.startswith('paper/') for a in _man['files']))

    # 71. ROUND TRIP THEN CERTIFY — THE FIXTURE THIS RELEASE EXISTS FOR.
    #     Simulate the session boundary by DESTROYING the original directory, then
    #     restore into a fresh one and run the real completion gate. Before C1 this
    #     was impossible: the evidence was gone and C5 failed for ever.
    import shutil as _sh71
    _sh71.rmtree(_ckdir)
    _newdir = os.path.join(tmp, 'ck_restored')
    _man2, _stp2, _evd2 = restore_checkpoint(_ck_zip, _newdir,
                                             docx_path=_ck_paper, exam='EX', mockN=1)
    _reset()
    _dck = Document(_ck_paper); _t, _bck = parse_blocks(_dck)
    rc = completion_gate(_stp2, 1, _bck, _dck)
    check('CK-restore-then-certify',
          rc == 0 and not any(l == 'FAIL' for l, _, _ in RESULTS)
          and os.path.exists(os.path.join(_evd2, 'facts', 'q1_abc.json')))

    # 72. EVIDENCE_DIR IS REWRITTEN — the recorded path belongs to the previous
    #     session's container. If restore did not rewrite it, every C5/C6 stamp
    #     would resolve to a directory that no longer exists.
    with open(_stp2, encoding='utf-8') as fh:
        _rst = json.load(fh)
    check('CK-evidence-dir-rebased',
          _rst['evidence_dir'] == _evd2 and os.path.isdir(_rst['evidence_dir'])
          and _rst['session_log']['checkpoints_restored'][0]['batches_done'] == [1])

    # 72b. NESTED EVIDENCE PATHS REBASE — a montage in evidence/montages/ must
    #      resolve after restore, not merely a file sitting at the evidence root.
    #      Verified explicitly because the resolver's basename fallback would mask
    #      a broken rebase on a flat tree and hide it until a real paper.
    check('CK-nested-paths-rebased',
          _rst['ledger']['entries']['1']['fact_sources'][0]['saved']
              == os.path.join(_evd2, 'facts', 'q1_abc.json')
          and _rst['session_log']['checkpoints_restored'][0]['evidence_paths_rebased'] == 1)

    # 73. TAMPER / TRUNCATION IS REFUSED — a member whose bytes changed since the
    #     manifest was written must never be restored.
    _bad_zip = os.path.join(tmp, 'ck_tampered.zip')
    with zipfile.ZipFile(_ck_zip) as zin, \
         zipfile.ZipFile(_bad_zip, 'w', zipfile.ZIP_DEFLATED) as zout:
        for i in zin.infolist():
            data = zin.read(i.filename)
            if i.filename.startswith('evidence/'):
                data = data + b' '          # one byte; hash must catch it
            zout.writestr(i, data)
    try:
        restore_checkpoint(_bad_zip, os.path.join(tmp, 'ck_t'), docx_path=_ck_paper)
        _t73 = False
    except CheckpointError as e:
        _t73 = 'integrity' in str(e)
    check('CK-tamper-refused', _t73)

    # 73a. v2.21.6 — restore_checkpoint MEMBER-ABSENCE CLOSURE. CK-tamper-refused
    #     covers a member whose CONTENT changed (hash mismatch). The other half —
    #     a member listed in the manifest but MISSING FROM THE ARCHIVE ENTIRELY —
    #     had no fixture, so its finding could be deleted with every test green.
    #     A truncated bundle is the more likely real-world corruption (interrupted
    #     upload/copy) and it must be refused BEFORE anything is written to disk,
    #     not resumed onto a half-restored evidence set.
    _gone_zip = os.path.join(tmp, 'ck_truncated.zip')
    with zipfile.ZipFile(_ck_zip) as zin, \
         zipfile.ZipFile(_gone_zip, 'w', zipfile.ZIP_DEFLATED) as zout:
        for _i in zin.infolist():
            if _i.filename.startswith('evidence/'):
                continue                      # drop the member, keep the manifest
            zout.writestr(_i, zin.read(_i.filename))
    try:
        restore_checkpoint(_gone_zip, os.path.join(tmp, 'ck_g'), docx_path=_ck_paper)
        _t73a = False
    except CheckpointError as e:
        _t73a = 'absent' in str(e) or 'integrity' in str(e)
    check('CK-missing-member-refused', _t73a)


    # 74. WRONG PAPER IS REFUSED — restoring onto a different document would
    #     certify an audit nobody performed on it. Strictly worse than losing the
    #     audit, so this binding is HARD.
    _other = _mini_doc(tmp, lambda d: (_add_q(d, 1), _add_q(d, 2)))
    try:
        restore_checkpoint(_ck_zip, os.path.join(tmp, 'ck_w'), docx_path=_other)
        _t74 = False
    except CheckpointError as e:
        _t74 = 'MD5' in str(e)
    check('CK-wrong-paper-refused', _t74)

    # 75. WRONG MOCK / WRONG EXAM ARE REFUSED — the other two thirds of the
    #     identity triple, checked BEFORE anything is written to disk.
    _t75a = _t75b = False
    try:
        restore_checkpoint(_ck_zip, os.path.join(tmp, 'ck_m'), mockN=2)
    except CheckpointError as e:
        _t75a = 'mock' in str(e)
    try:
        restore_checkpoint(_ck_zip, os.path.join(tmp, 'ck_e'), exam='OTHER')
    except CheckpointError as e:
        _t75b = 'exam_code' in str(e)
    check('CK-wrong-identity-refused', _t75a and _t75b)

    # 76. A NON-CHECKPOINT ARCHIVE IS REFUSED, not half-unpacked.
    _plain = os.path.join(tmp, 'plain.zip')
    with zipfile.ZipFile(_plain, 'w') as z:
        z.writestr('hello.txt', 'hi')
    try:
        restore_checkpoint(_plain, os.path.join(tmp, 'ck_p'))
        _t76 = False
    except CheckpointError as e:
        _t76 = 'manifest' in str(e)
    check('CK-not-a-checkpoint-refused',
          _t76 and not os.path.exists(os.path.join(tmp, 'ck_p', 'audit_state.json')))

    # 75b. AN UNBINDABLE BUNDLE IS REFUSED AT BOTH ENDS — building without the
    #      paper is refused outright (paper_md5 is the strongest binding, and a
    #      None there makes restore's check vacuous), and a manifest that somehow
    #      lacks it is refused on restore. Found in end-to-end testing, not by
    #      inspection: a shell quoting slip left the docx absent and the checkpoint
    #      was written anyway, with no binding at all.
    try:
        make_checkpoint(_stp2, os.path.join(tmp, 'ck_nopaper.zip'), docx_path=None)
        _t75c = False
    except CheckpointError as e:
        _t75c = 'REQUIRED' in str(e)
    _nb = os.path.join(tmp, 'ck_nobind.zip')
    with zipfile.ZipFile(_ck_zip) as zin, \
         zipfile.ZipFile(_nb, 'w', zipfile.ZIP_DEFLATED) as zout:
        for i in zin.infolist():
            data = zin.read(i.filename)
            if i.filename == CHECKPOINT_MANIFEST:
                _m = json.loads(data.decode('utf-8')); _m['paper_md5'] = None
                data = json.dumps(_m).encode('utf-8')
            zout.writestr(i, data)
    try:
        restore_checkpoint(_nb, os.path.join(tmp, 'ck_nb'), docx_path=_ck_paper)
        _t75d = False
    except CheckpointError as e:
        _t75d = 'paper_md5' in str(e)
    check('CK-unbindable-refused',
          _t75c and _t75d
          and not os.path.exists(os.path.join(tmp, 'ck_nb', 'audit_state.json')))

    # 76b. UNKNOWN SCHEMA IS REFUSED — a checkpoint written by a different
    #      framework build may carry fields this one misreads. Refusing is the
    #      only safe answer: half-understanding a resume state is how an audit
    #      certifies work it never did. (Uncovered until mutation testing showed
    #      the schema guard could be deleted with every other fixture still green.)
    _fut = os.path.join(tmp, 'ck_future.zip')
    with zipfile.ZipFile(_ck_zip) as zin, \
         zipfile.ZipFile(_fut, 'w', zipfile.ZIP_DEFLATED) as zout:
        for i in zin.infolist():
            data = zin.read(i.filename)
            if i.filename == CHECKPOINT_MANIFEST:
                _m = json.loads(data.decode('utf-8'))
                _m['schema'] = CHECKPOINT_SCHEMA + 1
                data = json.dumps(_m).encode('utf-8')
            zout.writestr(i, data)
    try:
        restore_checkpoint(_fut, os.path.join(tmp, 'ck_f'), docx_path=_ck_paper)
        _t76b = False
    except CheckpointError as e:
        _t76b = 'schema' in str(e)
    check('CK-unknown-schema-refused',
          _t76b and not os.path.exists(os.path.join(tmp, 'ck_f', 'audit_state.json')))

    # 77. REFUSAL IS TOTAL — a rejected restore must leave NO partial state behind.
    #     A half-unpacked checkpoint is the worst outcome of all: it looks resumable.
    check('CK-refusal-leaves-nothing',
          not os.path.exists(os.path.join(tmp, 'ck_t', 'audit_state.json'))
          and not os.path.exists(os.path.join(tmp, 'ck_w', 'audit_state.json'))
          and not os.path.exists(os.path.join(tmp, 'ck_m', 'audit_state.json'))
          and not os.path.exists(os.path.join(tmp, 'ck_f', 'audit_state.json')))

    # ════════════════════════════════════════════════════════════════════
    # v2.16 — D2 + D4 VISION DEGRADATION regression lock
    # ════════════════════════════════════════════════════════════════════
    # NO FIXTURE HAD EVER SIMULATED A VISION OUTAGE. All 89 built ledgers
    # programmatically with healthy stamps, so the "stamp cannot honestly be
    # issued" branch had never executed — the fifth appearance of the hollow-branch
    # class (v2.10 bc binding, v2.12 A-FIGPROFILE, v2.13 Block.images, v2.15
    # unknown-schema). These fixtures execute it, in both directions.
    def _vis_state(stamp, probe, montage_bytes=EVIDENCE_MIN_BYTES + 50, q='1'):
        m = os.path.join(_evd, f'v_{q}_{stamp}_{montage_bytes}.png')
        with open(m, 'wb') as fh:
            fh.write(b'\x89PNG\r\n\x1a\n' + b'0' * max(0, montage_bytes - 8))
        st = {'K': 1, 'batches_done': [1], 'evidence_dir': _evd,
              'ledger': {'entries': {q: {
                  'status': 'verified', 'answer_cardinality': 'single',
                  'answer_unique': True, 'is_factual': False,
                  'artefact_stamps': {'images': [{'rid_or_name': f'q{q}',
                                                  'stamp': stamp, 'montage': m}]}}}}}
        if probe is not None:
            st['session_log'] = {'vision_probe': probe}
        return st

    _FAILED_PROBE = [{'status': 'FAILED', 'attempts': 2, 'at': 'x',
                      'glyphs_read': '', 'batch': 1}]
    _OK_PROBE = [{'status': 'OK', 'attempts': 1, 'at': 'x',
                  'glyphs_read': 'ABC', 'batch': 1}]
    def _add_q_img(d, n):
        """A question block carrying one inline drawing — C7 requires a paper
        artefact for every image stamp, so the fixture doc must actually have one."""
        _add_q(d, n)
        p = d.add_paragraph()
        p.add_run().add_picture(io.BytesIO(_png_bytes()), width=Inches(1.0))

    # v2.21.9 — Inches is now a MODULE-level import (line 42). A function-local
    # import here would shadow it for the WHOLE of self_test(), unbinding it for
    # every fixture defined earlier in the same scope.
    _dv, _bv = _cg_doc(lambda d: _add_q_img(d, 1))

    # 78a-78e  v2.23.0 (RELEASE B) — ARITHMETIC CONFORMANCE COVERAGE.
    #   THE FAILURE BEING CLOSED, measured on a real 60-question paper: vision died,
    #   the run retried a dozen times, never recorded P3.5, left figures unstamped,
    #   C7 failed, MANDATE D refused delivery — and a paper whose figures the twelve
    #   arithmetic gates would have passed shipped as NOTHING. Vision and conformance
    #   were conflated; they are different claims and only one needs eyes.

    # 78a — THE UNBLOCK. An arithmetic stamp IS C7 coverage: exit 0, paper delivers.
    #       MUTATION-VERIFIED against v2.22.0.
    _reset()
    rc = completion_gate(_write_state('vb1.json',
                         _vis_state(VISION_STAMP_ARITHMETIC, None)), 1, _bv, _dv)
    check('VIS-ARITH-conformance-stamp-is-C7-coverage',
          rc == 0 and not any(c == 'C7' and l == 'FAIL' for l, c, _ in RESULTS))

    # 78b — IT MUST NOT OVERCLAIM. Conformance established arithmetically is NOT the
    #       same as a figure that was looked at, so the paper certifies DEGRADED, never
    #       clean PASS. (Caught during development: the first implementation printed
    #       PASS — a STRONGER claim than the pre-release behaviour, which is precisely
    #       what a certification-semantics change must never do.)
    _reset()
    import io as _io, contextlib as _ctx
    _cap = _io.StringIO()
    with _ctx.redirect_stdout(_cap):
        completion_gate(_write_state('vb2.json',
                        _vis_state(VISION_STAMP_ARITHMETIC, None)), 1, _bv, _dv)
    _verdict = _cap.getvalue()
    check('VIS-ARITH-certifies-degraded-never-clean',
          'DEGRADED' in _verdict and 'COMPLETION-GATE: PASS' not in _verdict
          and any(c == 'C6' and l == 'WARN' and 'conformance-arithmetic' in m
                  for l, c, m in RESULTS))

    # 78c — STILL EVIDENCE-BOUND. RA-4 render-or-recompute applies unchanged: a
    #       trivial/absent trace is not conformance, it is an unaudited artefact.
    #       Without this the new stamp would be a self-signed excuse — the same
    #       cheat surface T2.3 closes for view-unavailable.
    _reset()
    rc = completion_gate(_write_state('vb3.json',
                         _vis_state(VISION_STAMP_ARITHMETIC, None,
                                    montage_bytes=8)), 1, _bv, _dv)
    check('VIS-ARITH-requires-real-evidence',
          rc == 1 and any(c == 'C6' and l == 'FAIL' for l, c, _ in RESULTS))

    # 78d — NO PROBE REQUIRED. Arithmetic does not depend on the view tool, so unlike
    #       view-unavailable it is admissible with NO vision_probe record at all. Tying
    #       it to a failed probe would re-couple the two claims this release separates.
    _reset()
    rc = completion_gate(_write_state('vb4.json',
                         _vis_state(VISION_STAMP_ARITHMETIC, _OK_PROBE)), 1, _bv, _dv)
    check('VIS-ARITH-admissible-whatever-the-vision-state',
          rc == 0 and not any(c == 'C6' and l == 'FAIL' for l, c, _ in RESULTS))

    # 78e — THE DIAGNOSTIC. An unstamped artefact must NAME the mechanical remedy.
    #       The stalled session saw only "paper artefact not audited" and concluded it
    #       was blocked; the escape hatch existed and the message never mentioned it.
    _reset()
    _st_none = _vis_state(VISION_STAMP_ARITHMETIC, None)
    _st_none['ledger']['entries']['1']['artefact_stamps'] = {}
    rc = completion_gate(_write_state('vb5.json', _st_none), 1, _bv, _dv)
    check('VIS-C7-failure-names-the-mechanical-remedy',
          rc == 1 and any(c == 'C7' and l == 'FAIL'
                          and 'MECHANICAL REMEDY' in m
                          and 'does NOT require the view tool' in m
                          and VISION_STAMP_ARITHMETIC in m and 'P3.5' in m
                          and 'NEVER a reason to ship nothing' in m.replace(
                              'NEVER A REASON TO SHIP NOTHING',
                              'NEVER a reason to ship nothing')
                          for l, c, m in RESULTS))

    # 78. T2.1 — MEASURED OUTAGE ⇒ CERTIFIES DEGRADED, EXIT 0, NOT A HALT.
    #     The whole point: a vision outage is an ENVIRONMENT condition, and §5 says
    #     no dependency condition may ever halt a run.
    _reset()
    rc = completion_gate(_write_state('v1.json',
                         _vis_state(VISION_STAMP_UNAVAILABLE, _FAILED_PROBE)), 1, _bv, _dv)
    check('VIS-measured-outage-certifies-degraded',
          rc == 0 and any(c == 'C6' and l == 'WARN' for l, c, m in RESULTS)
          and any(c == 'C6' and l == 'WARN' for l, c, m in RESULTS))

    # 79. T2.3 — UNFAKEABLE: the stamp WITHOUT a failed probe must FAIL. This is the
    #     cheat surface the whole design turns on — "I couldn't see it" is exactly
    #     what a lazy operator would claim, so it must be a MEASURED fact.
    _reset()
    rc = completion_gate(_write_state('v2.json',
                         _vis_state(VISION_STAMP_UNAVAILABLE, None)), 1, _bv, _dv)
    check('VIS-unproved-outage-rejected',
          rc == 1 and any(c == 'C6' and l == 'FAIL' and 'NO FAILED vision probe' in m
                          for l, c, m in RESULTS))

    # 80. T2.5 — RECOVERY MUST BE HONOURED: healthy probe + un-upgraded stamps FAILS.
    #     Otherwise a paper that COULD have been fully audited certifies degraded.
    _reset()
    # A TRUE recovery carries BOTH records: the outage that justified the stamp,
    # and the later healthy probe that obliges the operator to upgrade it. A history
    # with only an OK probe is the DIFFERENT failure of fixture 79 (unproved).
    _RECOVERED = [{'status': 'FAILED', 'attempts': 2, 'at': 'x', 'glyphs_read': '',
                   'batch': 1},
                  {'status': 'OK', 'attempts': 1, 'at': 'y', 'glyphs_read': 'ABC',
                   'batch': 2}]
    rc = completion_gate(_write_state('v3.json',
                         _vis_state(VISION_STAMP_UNAVAILABLE, _RECOVERED)), 1, _bv, _dv)
    check('VIS-recovered-but-not-upgraded-fails',
          rc == 1 and any(c == 'C6' and l == 'FAIL' and 'RECOVERED' in m
                          for l, c, m in RESULTS))

    # 81. T2.4 — A vision outage never excuses producing NO artefact (E2.5/E2.6).
    _reset()
    rc = completion_gate(_write_state('v4.json',
                         _vis_state(VISION_STAMP_UNAVAILABLE, _FAILED_PROBE,
                                    montage_bytes=8)), 1, _bv, _dv)
    check('VIS-trivial-montage-still-blocks',
          rc == 1 and any(c == 'C6' and l == 'FAIL' for l, c, _ in RESULTS))

    # 82. E2.2 — a MIXED ledger (some viewed, some not) must be LEGAL. This is the
    #     shape of the actual incident: Batch 1 healthy, Batch 2 not.
    _reset()
    _mx = _vis_state(VISION_STAMP_UNAVAILABLE, _FAILED_PROBE, q='1')
    _m2 = os.path.join(_evd, 'v_ok.png')
    with open(_m2, 'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n' + b'0' * EVIDENCE_MIN_BYTES)
    _mx['ledger']['entries']['2'] = {
        'status': 'verified', 'answer_cardinality': 'single', 'answer_unique': True,
        'is_factual': False,
        'artefact_stamps': {'images': [{'rid_or_name': 'q2',
                                        'stamp': VISION_STAMP_VIEWED, 'montage': _m2}]}}
    _dv2, _bv2 = _cg_doc(lambda d: (_add_q_img(d, 1), _add_q_img(d, 2)))
    rc = completion_gate(_write_state('v5.json', _mx), 2, _bv2, _dv2)
    check('VIS-mixed-ledger-legal', rc == 0)

    # 83. HEALTHY RUNS ARE UNTOUCHED — zero estate regression. Every one of the ~200
    #     exams with a working view tool behaves byte-identically to v2.15.
    _reset()
    rc = completion_gate(_write_state('v6.json',
                         _vis_state(VISION_STAMP_VIEWED, _OK_PROBE)), 1, _bv, _dv)
    check('VIS-healthy-run-unchanged',
          rc == 0 and any(c == 'C6' and l == 'OK' for l, c, _ in RESULTS))

    # 84. D4 — THE PROBE IS UNFAKEABLE AND ITS SIDECAR LEAKS NOTHING. If the glyphs
    #     were recoverable from disk, 'view-unavailable' would be self-signable again
    #     and the entire D2 safety argument would collapse.
    _pd = os.path.join(tmp, 'probe_evd')
    _png, _meta = make_vision_probe(_pd, batch=1)
    _raw = open(os.path.join(_pd, 'montages', '_probe.json'), encoding='utf-8').read()
    _wrong = verify_vision_probe(_pd, 'ZZZ')
    check('VIS-probe-sidecar-leaks-nothing',
          'expected_sha256' in _meta and 'glyphs' not in _raw
          and all(g not in _raw for g in PROBE_GLYPH_ALPHABET
                  if _raw.count(g) and False)          # no plaintext glyph field
          and _wrong['status'] in ('FAILED', 'RENDER-FAIL'))

    # 85. E4.5 — a probe RENDER failure is an ENVIRONMENT WARN, never a vision
    #     verdict. Inferring "vision is broken" from "we could not draw the card"
    #     would degrade a perfectly healthy run.
    _rf = os.path.join(tmp, 'probe_rf'); os.makedirs(os.path.join(_rf, 'montages'))
    with open(os.path.join(_rf, 'montages', '_probe.json'), 'w') as fh:
        json.dump({'render': 'P3.5-RENDER-FAIL (ImportError)', 'salt': 's',
                   'expected_sha256': 'x'}, fh)
    check('VIS-render-fail-is-not-a-vision-verdict',
          verify_vision_probe(_rf, 'ABC')['status'] == 'RENDER-FAIL')

    # ════════════════════════════════════════════════════════════════════
    # v2.17 — D7 (no silent truncation) + TIER A (dossier) regression lock
    # ════════════════════════════════════════════════════════════════════
    # 86. D7 — A LIST NEVER TRUNCATES SILENTLY, AND SORTS NUMERICALLY.
    #     A-FIGCOMP had 27 findings and printed 12 with no trace of the other 15,
    #     in lexicographic order (Q3 after Q28), which read as non-determinism and
    #     was filed as an unreproducible gate. It was under-reporting.
    _many = [f'Q{n}' for n in range(1, 28)]
    _r86 = _flist(_many)
    check('FLIST-states-suppression-and-total',
          '27 TOTAL' in _r86 and '+15 MORE NOT SHOWN' in _r86
          and _r86.startswith('Q1 Q2 Q3 ')
          and _flist(['Q10', 'Q3', 'Q28']) == 'Q3 Q10 Q28'
          and _flist(['Q1', 'Q2']) == 'Q1 Q2')          # short list: no noise

    # 87. TIER A — a consistent dossier is adopted; A-DOSSIER passes and says
    #     explicitly that adoption is NOT certification.
    _dpaper = _mini_doc(tmp, lambda d: (_add_q(d, 1), _add_q(d, 2)))

    def _dos(qs, **kw):
        d = {'schema': DOSSIER_SCHEMA, 'exam_code': 'EX', 'mock': 1,
             'paper_md5': _md5_file(_dpaper), 'questions': qs}
        d.update(kw)
        _dos.n = getattr(_dos, 'n', 0) + 1
        pth = os.path.join(tmp, f'dos_{_dos.n}.json')
        with open(pth, 'w') as fh:
            json.dump(d, fh)
        return pth
    _ddoc = Document(_dpaper); _t, _dblocks = parse_blocks(_ddoc)
    # _add_q renders four options, so the CONSISTENT dossier says mcq/4 and the
    # DISAGREEMENT case claims nat (which must be option-free).
    _dsrc = _src_stub(tq=2); _dsrc['options_count'] = 4
    _good_qs = {'1': {'subtopic_id': 's.a', 'qtype': 'mcq', 'image_role': 'none'},
                '2': {'subtopic_id': 's.b', 'qtype': 'mcq', 'image_role': 'none'}}
    _reset(); gate_dossier(_dblocks, _dsrc, _good_qs)
    check('DOSSIER-consistent-adopted',
          any(c == 'A-DOSSIER' and l == 'OK' and 'never as certification' in m
              for l, c, m in RESULTS))

    # 88. A DISAGREEMENT IS A FINDING, NEVER A SILENT OVERWRITE. If Step 7's record
    #     and Step 7's output disagree, one of them is wrong and Step 8 must say so
    #     rather than quietly preferring either.
    _reset()
    gate_dossier(_dblocks, _dsrc,
                 {'1': {'qtype': 'nat'}, '2': {'qtype': 'nat'}})
    check('DOSSIER-disagreement-is-a-finding',
          any(c == 'A-DOSSIER' and l == 'FAIL' and 'RECORDED something other' in m
              for l, c, m in RESULTS))

    # 89. JUDGMENTS ARE REFUSED AT THE DOOR. Tier A transports FACTS. If an answer
    #     could ride along, RA-1 independence would be lost silently on 200 exams.
    for _k in ('answers', 'answer_verified', 'derived_answer'):
        try:
            load_dossier(_dos(_good_qs, **{_k: {'1': 2}}), docx_path=_dpaper)
            _ok89 = False; break
        except DossierError as e:
            _ok89 = 'JUDGMENT key' in str(e)
    check('DOSSIER-judgment-keys-refused', _ok89)

    # 90. IDENTITY BINDING — a dossier describing a DIFFERENT paper must be refused,
    #     or Step 8 audits against facts about another document.
    # _mini_doc reuses ONE filename, so re-calling it would overwrite _dpaper and
    # the "different paper" would be byte-identical — the binding test would then
    # pass vacuously while proving nothing. Build a genuinely distinct file.
    # (load_dossier only MD5s this path; it does not parse it.)
    _other_paper = os.path.join(tmp, 'other_paper.docx')
    with open(_dpaper, 'rb') as _f, open(_other_paper, 'wb') as _g:
        _g.write(_f.read() + b'\x00')
    _t90 = _t90b = _t90c = False
    try:
        load_dossier(_dos(_good_qs), docx_path=_other_paper)
    except DossierError as e:
        _t90 = 'MD5' in str(e)
    try:
        load_dossier(_dos(_good_qs), docx_path=_dpaper, mockN=2)
    except DossierError as e:
        _t90b = 'mock' in str(e)
    # v2.20: the exam leg of the triple. It was DEAD in production until v2.20 —
    # the parameter existed, the call site never passed it, and a wrong-exam
    # dossier was accepted. Assert the leg itself AND that load_sources supplies
    # it, because a working check nobody calls is not a check.
    _t90d = False
    try:
        load_dossier(_dos(_good_qs), docx_path=_dpaper, exam='OTHER')
    except DossierError as e:
        _t90d = 'exam' in str(e)
    import inspect as _i90
    _t90e = 'exam=' in _i90.getsource(load_sources)
    try:
        load_dossier(_dos(_good_qs, schema=99), docx_path=_dpaper)
    except DossierError as e:
        _t90c = 'schema' in str(e)
    check('DOSSIER-identity-bound', _t90 and _t90b and _t90c and _t90d and _t90e)

    # 91. ABSENT-SAFE — no dossier means legacy behaviour and a NAMED reason, never
    #     a silent degradation. ~200 existing exams run exactly as before.
    _reset(); gate_dossier(_dblocks, _dsrc, None, 'not supplied')
    check('DOSSIER-absent-is-legacy-not-silent',
          any(c == 'A-DOSSIER' and l == 'WARN' and 'Legacy behaviour' in m
              for l, c, m in RESULTS))

    # ══════════════════════════════════════════════════════════════════════
    # 92. GAP-2026-08-02-DOSSIER-OPTION-PREDICATE — A-DOSSIER COUNTS OPTIONS THE
    #     WAY THE OPTION GATES DO.
    #
    #     RETIRED IN v2.21: the old fixture 92 asserted
    #         block_option_count(b) == sum(1 for p in b.paras
    #                                      if OPT_RE.match(para_text(p)))
    #     which is a TAUTOLOGY — the right-hand side is a verbatim re-implementation
    #     of the left-hand side's body, so the assertion CANNOT FAIL FOR ANY
    #     PREDICATE. It reported green for four consecutive releases on a build
    #     whose dossier gate could not see a single image option. A fixture that
    #     restates its subject is worse than no fixture, because it reports green.
    #     Enforced against recurrence by validate_framework_md.py CHECK AO.
    #
    #     Six fixtures replace it. 92a-92d are MUTATION-VERIFIED (each measured
    #     False on the v2.20 OPT_RE build and True on this one); 92e-92f are GUARDS
    #     (true on both) retained so the fix can never be "achieved" by making the
    #     gate permissive.
    # ══════════════════════════════════════════════════════════════════════
    def _b_fig_opts(d):
        """stem_and_options figural block: BARE labels; images would follow."""
        d.add_paragraph('Q.1  Select the figure.')
        d.add_paragraph('Problem Figure')
        for i in range(1, 5):
            d.add_paragraph(f'{i}.')
    def _b_enum_stem(d):
        """STATEMENT-format block: enumerated stem points THEN four text options."""
        d.add_paragraph('Q.1  Consider the following statements:')
        d.add_paragraph('1.  Statement one')
        d.add_paragraph('2.  Statement two')
        for i in range(1, 5):
            d.add_paragraph(f'{i}.  Option {i}')
    def _b_short(d):
        """Genuinely short option set — three labels where four are expected."""
        d.add_paragraph('Q.1  Solve.')
        for i in range(1, 4):
            d.add_paragraph(f'{i}.  Opt {i}')
    def _b_nat_enum(d):
        """R13-VIOLATING NAT block: carries stray option-label paragraphs."""
        d.add_paragraph('Q.1  Consider the following statements:')
        d.add_paragraph('1.  Statement one')
        d.add_paragraph('2.  Statement two')
        d.add_paragraph('How many are correct? (Enter numerical value)')
    def _dos_verdict(build, dossier_qtype):
        _p = _mini_doc(tmp, build)
        _t, _bl = parse_blocks(Document(_p))
        _s = _src_stub(tq=1); _s['options_count'] = 4
        _reset(); gate_dossier(_bl, _s, {'1': {'qtype': dossier_qtype}})
        return any(c == 'A-DOSSIER' and l == 'FAIL' for l, c, m in RESULTS)

    # 92a — THE HEADLINE CASE. An IMAGE-OPTION MCQ is not a dossier disagreement.
    #       OPT_RE counted these as 0 and blocked certification estate-wide.
    check('DOSSIER-image-options-not-a-finding',
          not _dos_verdict(_b_fig_opts, 'mcq'))

    # 92b — an ENUMERATED STEM does not inflate the count. Proves the defect was
    #       NOT figural-only: this block is a pure TEXT-option question, the
    #       standard STATEMENT/SEQUENCE/MATCH/ASSERTION_REASON construction.
    check('DOSSIER-enumerated-stem-does-not-inflate',
          not _dos_verdict(_b_enum_stem, 'mcq'))

    # 92c — FALSE-NEGATIVE LOCK (the integrity half). A dossier claiming 'nat' on a
    #       block that RENDERS four image options MUST be a finding. Under OPT_RE
    #       n_opt was 0, so `qt == 'nat' and n_opt` never fired and a real Step-7
    #       mislabel was ACCEPTED SILENTLY and would have reached students.
    check('DOSSIER-nat-with-image-options-is-a-finding',
          _dos_verdict(_b_fig_opts, 'nat'))

    # 92d — PREDICATE PARITY, THE STRUCTURAL GUARANTEE. A-DOSSIER and A-OPTN must
    #       agree about how many options a block renders on EVERY block shape. Any
    #       future divergence — a new regex, a new gate, a "small" optimisation —
    #       fails HERE rather than on a live paper.
    _parity = True
    for _bld in (_b_fig_opts, _b_enum_stem, _b_short):
        _pp = _mini_doc(tmp, _bld)
        _t, _pbl = parse_blocks(Document(_pp))
        _ps = _src_stub(tq=1); _ps['options_count'] = 4
        _reset(); gate_options(_pbl, _ps)
        _optn_clean = not any(c == 'A-OPTN' and l == 'FAIL' for l, c, m in RESULTS)
        _reset(); gate_dossier(_pbl, _ps, {'1': {'qtype': 'mcq'}})
        _dos_clean = not any(c == 'A-DOSSIER' and l == 'FAIL' for l, c, m in RESULTS)
        if _optn_clean != _dos_clean:
            _parity = False
    check('DOSSIER-OPTN-predicate-parity', _parity)

    # 92e — GUARD (true on both builds). A genuinely SHORT option set STILL fails,
    #       so the fix cannot be "achieved" by making the gate permissive.
    check('DOSSIER-short-option-set-still-fails',
          _dos_verdict(_b_short, 'mcq'))

    # 92g-92i — v2.21.2 HOLLOW-BRANCH CLOSURE (audit_mutation.py survivors).
    #     Automated mutation testing showed THREE A-DOSSIER findings could be
    #     DELETED OUTRIGHT with all 112 fixtures still green: the two set-mismatch
    #     legs and the subtopic leg. They had never been executed by ANY fixture —
    #     the same hollow-branch class as the retired tautology, found mechanically
    #     this time instead of by reading. Each fixture below KILLS its mutant.
    def _b_two_q(d):
        d.add_paragraph('Q.1  Solve.')
        for i in range(1, 5):
            d.add_paragraph(f'{i}.  Opt {i}')
        d.add_paragraph('')
        d.add_paragraph('Q.2  Solve.')
        for i in range(1, 5):
            d.add_paragraph(f'{i}.  Opt {i}')
        d.add_paragraph('')

    # 92g — a question ON THE PAPER but ABSENT FROM THE DOSSIER is a finding. The
    #       dossier must describe the paper that shipped, not a subset of it.
    _p92 = _mini_doc(tmp, _b_two_q)
    _t, _bl92 = parse_blocks(Document(_p92))
    _s92 = _src_stub(tq=2); _s92['options_count'] = 4
    _reset(); gate_dossier(_bl92, _s92, {'1': {'qtype': 'mcq'}})   # Q.2 missing
    check('DOSSIER-paper-Q-absent-from-dossier-is-a-finding',
          any(c == 'A-DOSSIER' and l == 'FAIL' and 'absent-from-dossier' in m
              for l, c, m in RESULTS))

    # 92h — a question IN THE DOSSIER but NOT ON THE PAPER is a finding. Step 7
    #       recorded a question it did not ship.
    _reset(); gate_dossier(_bl92, _s92, {'1': {'qtype': 'mcq'}, '2': {'qtype': 'mcq'},
                                         '3': {'qtype': 'mcq'}})
    check('DOSSIER-dossier-Q-not-in-paper-is-a-finding',
          any(c == 'A-DOSSIER' and l == 'FAIL' and 'not-in-paper' in m
              for l, c, m in RESULTS))

    # 92i — a dossier subtopic_id that DISAGREES with the registry is a finding.
    #       This is the second half of the Tier-A cross-check and had never run.
    _s92b = _src_stub(tq=2); _s92b['options_count'] = 4
    _s92b['figural_subtopics'] = {'1': 'sub.registry.value'}
    _reset(); gate_dossier(_bl92, _s92b,
                           {'1': {'qtype': 'mcq', 'subtopic_id': 'sub.dossier.other'},
                            '2': {'qtype': 'mcq'}})
    check('DOSSIER-subtopic-disagreement-is-a-finding',
          any(c == 'A-DOSSIER' and l == 'FAIL' and 'subtopic-disagrees-with-registry' in m
              for l, c, m in RESULTS))

    # 92f — v2.21.1 NAT-LEG FALSE-NEGATIVE LOCK, GROUNDED IN R13. A NAT block
    #       carrying ANY option-label paragraph is an R13 violation: the v4.7 NAT
    #       EXEMPTION allows a NAT question ONLY the bold Q.<N> stem and the blank
    #       separator — ZERO option paragraphs, with no "enumerated stem" class.
    #       v2.21 clamped this leg to n_opt >= oc on the unverified assumption
    #       that a NAT stem may enumerate; it may not. The clamp opened a hole:
    #       with nat_present=False and the registry marking the Q 0-option,
    #       gate_options SKIPS the block and gate_nat is DORMANT, so A-DOSSIER was
    #       the ONLY remaining gate — and it had been silenced. This fixture is
    #       the lock: a PARTIAL stray-label set on a claimed-NAT block IS a
    #       finding, exactly as a complete one is (92c).
    check('DOSSIER-nat-with-stray-labels-is-a-finding',
          _dos_verdict(_b_nat_enum, 'nat'))

    # 93. A FACTS-ONLY DOSSIER MUST NOT WAKE AN ANSWER-DEPENDENT GATE.
    #     A-NAT-GRADE re-runs derive_nat_grading() over the KEYED VALUE, so it needs
    #     ANSWERS. Its dormancy test read `not concept_map`, so the moment Tier A
    #     populated concept_map the gate woke with no answers and FAILED every NAT
    #     question on a real paper — a correct "dormant" turned into a false FAIL.
    #     Caught by running it, not by inspection. Mutation-verified.
    _nsrc = _src_stub(tq=2)
    _nsrc.update({'nat_present': True, 'options_count': 4,
                  'concept_map': {'1': {'subtopic_id': 's.a', 'qtype': 'nat'}},
                  'answers': {}})
    _reset(); _safe_gate('A-NAT-GRADE', gate_nat, _dblocks, _nsrc)
    check('NATGRADE-dormant-without-answers',
          any(c == 'A-NAT-GRADE' and l == 'OK' and 'answer values not available' in m
              for l, c, m in RESULTS)
          and not any(c == 'A-NAT-GRADE' and l == 'FAIL' for l, c, _ in RESULTS))

    # ════════════════════════════════════════════════════════════════════
    # v2.18 — D1 / D3 / D8 regression lock
    # ════════════════════════════════════════════════════════════════════
    # 94. D3 — APPENDIX B MUST MATCH THE LIVE ENGINES, ALWAYS. A hand-written API
    #     appendix drifts, and a drifted contract is worse than none: the gap report
    #     that prompted this claimed check_figural_conformance returns FAIL for an
    #     unconstrained profile. It returns SKIP. Documenting the claim would have
    #     enshrined a false precondition on 200 exams. This asserts the contract by
    #     INTROSPECTION so it cannot drift, and pins the SKIP behaviour explicitly.
    _apx_ok = True
    try:
        import inspect as _insp, blueprint_core as _bc
        _sigs = {
            # v2.32 — additive, injected collaborators (thin core): a session that
            # loads figure_types passes normalise= / kind_check= / class_check=.
            'figural_generation_profile': '(pyq_image_analysis, normalise=None)',
            'check_figural_conformance': '(generated_types, profile, floor=0.55, kind_check=None, class_check=None)',
            'derive_image_roles': '(imap)',
        }
        for _fn, _want in _sigs.items():
            if str(_insp.signature(getattr(_bc, _fn))) != _want:
                _apx_ok = False
        if _bc.IMAGE_ROLES != ('stem_and_options', 'stem_only', 'options_only', 'none'):
            _apx_ok = False
        _prof = _bc.figural_generation_profile({})
        if _prof.get('mode') != 'unconstrained':
            _apx_ok = False
        _v = _bc.check_figural_conformance(['x'], _prof)
        # 2-TUPLE, and SKIP (not FAIL) for unconstrained — both are load-bearing.
        if not (isinstance(_v, tuple) and len(_v) == 2 and _v[0] == 'SKIP'):
            _apx_ok = False
    except ImportError:
        # Engine absent is an ENVIRONMENT condition, not a contract failure — but it
        # must be REPORTED, not silently swallowed. The first cut returned None and
        # the check passed vacuously wherever blueprint_core was not on the path,
        # which meant a signature-drift mutation survived. Same hollow-branch class
        # this corpus keeps finding; here it was in the fixture itself.
        _apx_ok = None
    check('APPENDIXB-matches-live-engines' if _apx_ok is not None
          else 'APPENDIXB-matches-live-engines[engine-absent-skipped]',
          _apx_ok in (True, None))

    # 95. D1 — MANDATE 0 GETS ITS FIRST ACTUAL ENFORCEMENT. The mandate had NO
    #     machine check of any kind: S5-1A asserts ledger/evidence, S14-2 scans
    #     output FILENAMES. A content leak into authored prose was structurally
    #     invisible to every check in the framework, which is how one happened.
    #     mandate0_scan() flags the incidental-print pattern rule 2 forbids.
    _leaky = ["print(f'Q{n}: {p.text}')", 'print(para_text(p))',
              'print(b.stem)', "print('opt', opt_text)"]
    # COUNTING is correct and must never trip — `print(len(b.opts))` is the exact
    # boundary MANDATE 0 rule 2 draws ("printing len(block.opts) is correct").
    # The first cut omitted it, so the len() guard was never exercised and a
    # mutation deleting the guard survived: a clean list that avoids the boundary
    # tests nothing.
    _clean = ['print(len(b.images))', "print(f'Q{n}: {len(opts)} options')",
              'print(len(b.opts))', 'print(len(cell.text))',
              'print(para_text.__name__)', "print('Q.7 A-UNDERLINE: no w:u run')"]
    check('MANDATE0-leak-scan-flags-incidental-prints',
          all(mandate0_scan(x) for x in _leaky)
          and not any(mandate0_scan(x) for x in _clean))


    # ── v2.23 fixtures: A-CLUSTER + partial-paper mode + mockN guard ────────
    # (GAP-2026-08-28-PLACEMENT-UNSPECIFIED / -AUDIT-PARTIAL-PAPER / -AUDIT-
    # MOCKN-GUARD). Registry-shaped inline data; no docx surface needed for
    # A-CLUSTER — the gate reads sources, exactly like A-QINDEX/A-DGATE.
    def _cl_src(q2s, sections, meta=None, mockN=9, cmap=False):
        _qi = [{'mock': mockN, 'paper_id': 'MOCK:M%02d' % mockN,
                'questions': [{'q': q, 'subtopic_id': s}
                              for q, s in sorted(q2s.items())]}]
        _mf = {'subtopics': {sid: dict(m) for sid, m in (meta or {}).items()}}
        s = {'sections': sections,
             'registry': ({} if cmap else {'question_index': _qi}),
             'blueprint': {'mocks': [{'mock': mockN,
                                      'paper_id': 'MOCK:M%02d' % mockN}]},
             '_mockN': (None if cmap else mockN), 'manifest': _mf,
             'section_rules_text': '', 'concept_map':
                 ({str(q): {'subtopic_id': s_} for q, s_ in q2s.items()}
                  if cmap else {})}
        return s
    _secA = [{'name': 'A', 'q_range': [1, 6]}]
    # 1. clean spread paper -> OK
    _reset()
    gate_cluster(_cl_src({1: 'a', 2: 'b', 3: 'a', 4: 'c', 5: 'b', 6: 'c'},
                         _secA), [])
    check('A-CLUSTER-clean-pass',
          any(c == 'A-CLUSTER' and l == 'OK' for l, c, _ in RESULTS))
    # 2. the MOCK:M02 shape — blueprint-order 3-run — MUST FAIL naming Q.2/Q.3
    _reset()
    gate_cluster(_cl_src({1: 'a', 2: 'a', 3: 'a', 4: 'b', 5: 'c', 6: 'd'},
                         _secA), [])
    _r = [(l, m) for l, c, m in RESULTS if c == 'A-CLUSTER']
    check('A-CLUSTER-3run-fails-naming-qs',
          _r and _r[0][0] == 'FAIL' and 'Q.2' in _r[0][1] and 'Q.3' in _r[0][1]
          and 'minimum achievable' in _r[0][1])
    # 3. cross-subtopic concept_group collision (different subtopic_ids, one
    #    concept_group, adjacent) MUST FAIL
    _reset()
    gate_cluster(_cl_src({1: 'x', 2: 'y', 3: 'z', 4: 'w', 5: 'z', 6: 'w'},
                         _secA,
                         meta={'x': {'concept_group': 'G'},
                               'y': {'concept_group': 'G'},
                               'z': {'concept_group': 'H'},
                               'w': {'concept_group': 'I'}}), [])
    check('A-CLUSTER-cross-subtopic-cg-fails',
          any(c == 'A-CLUSTER' and l == 'FAIL' and "'G'" in m
              for l, c, m in RESULTS))
    # 4. linked-stimulus block: 4 consecutive same-subtopic Qs are EXEMPT
    _reset()
    gate_cluster(_cl_src({1: 'p', 2: 'p', 3: 'p', 4: 'p', 5: 'q', 6: 'r'},
                         _secA,
                         meta={'p': {'linked_group_size': 4}}), [])
    check('A-CLUSTER-linked-block-exempt',
          any(c == 'A-CLUSTER' and l == 'OK' for l, c, _ in RESULTS))
    # 5. dominant subtopic AT the proven floor must NOT fire (floor for
    #    {a:4, b:1} in 5 is 2*4-5-1 = 2); 6. ONE ABOVE the floor MUST fire
    _reset()
    gate_cluster(_cl_src({1: 'a', 2: 'a', 3: 'b', 4: 'a', 5: 'a'},
                         [{'name': 'A', 'q_range': [1, 5]}]), [])
    check('A-CLUSTER-dominant-at-floor-passes',
          any(c == 'A-CLUSTER' and l == 'OK' and 'unavoidable' in m
              for l, c, m in RESULTS))
    _reset()
    gate_cluster(_cl_src({1: 'a', 2: 'a', 3: 'a', 4: 'a', 5: 'b'},
                         [{'name': 'A', 'q_range': [1, 5]}]), [])
    check('A-CLUSTER-dominant-above-floor-fails',
          any(c == 'A-CLUSTER' and l == 'FAIL' for l, c, _ in RESULTS))
    # 6b. concept_map (--key) source path works when no registry is supplied
    _reset()
    gate_cluster(_cl_src({1: 'a', 2: 'a', 3: 'b'},
                         [{'name': 'A', 'q_range': [1, 3]}], cmap=True), [])
    check('A-CLUSTER-key-source-path',
          any(c == 'A-CLUSTER' and l == 'FAIL' and 'concept_map' in m
              for l, c, m in RESULTS))
    # 6c. PARTIAL-PAPER MODE SOURCE ORDER: with --through-q, the live paper's
    #     concept_map WINS over a registry whose only entry is a DIFFERENT
    #     completed paper (the misattribution --mockN-less mid-flight risk).
    _reset()
    _mx = _cl_src({1: 'a', 2: 'a', 3: 'b'},
                  [{'name': 'A', 'q_range': [1, 3]}], cmap=True)
    _mx['registry'] = {'question_index': [
        {'mock': 1, 'paper_id': 'MOCK:M01',
         'questions': [{'q': 1, 'subtopic_id': 'z1'},
                       {'q': 2, 'subtopic_id': 'z2'},
                       {'q': 3, 'subtopic_id': 'z3'}]}]}
    _mx['through_q'] = 3
    gate_cluster(_mx, [])
    check('A-CLUSTER-partial-prefers-live-concept-map',
          any(c == 'A-CLUSTER' and l == 'FAIL'
              and 'partial-paper mode' in m for l, c, m in RESULTS))
    # ── v2.30 (GAP-2026-09-21-LINKED-PLACEMENT) ─────────────────────────────
    # RC-3: a --rules linked_group_size must NOT hide a real adjacency the
    # placer (manifest-only meta) could not avoid. Pre-v2.30 this printed
    # 'clean' with floor 0; now the pair is reported at its proven floor 1.
    _rc3 = _cl_src({1: 'net', 2: 'x', 3: 'net', 4: 'x', 5: 'net', 6: 'net'}, _secA)
    _rc3['section_rules_text'] = 'subtopic_id: net\nlinked_group_size: 5\n'
    _reset()
    gate_cluster(_rc3, [])
    check('A-CLUSTER-rules-linked-size-does-not-hide-adjacency',
          any(c == 'A-CLUSTER' and 'proven floor 1' in m for _l, c, m in RESULTS))
    _PSG = ('The harbour library began on a verandah with forty donated books and grew '
            'over two decades into a reading room the whole district used, run by '
            'volunteers who had themselves learnt to read there as children.')
    _PSG2 = _PSG.replace('harbour', 'village')

    def _sg_doc(spec):
        def _b(d):
            for n, psg, ask in spec:
                if psg is None:
                    _add_q(d, n)
                    continue
                d.add_paragraph(f'Q.{n}  Read the passage and answer the question.')
                d.add_paragraph(psg)
                d.add_paragraph(ask)
                for i, o in enumerate(('Alpha', 'Beta', 'Gamma', 'Delta'), 1):
                    d.add_paragraph(f'{i}.  {o}')
                d.add_paragraph('')
        _t2, _bl = parse_blocks(Document(_mini_doc(tmp, _b)))
        return _bl
    _sg_prof = {'schema': 1, 'exam_code': 'E', 'types': {'e.rc': {
        'exam_section': 'A', 'size_min': 3, 'size_max': 3, 'size_typical': 3,
        'member_mix': {'e.rc.fact': 1.0}, 'member_order': {'e.rc.fact': 0.5},
        'anchor': None}}}

    def _sg_src(gids, prof=_sg_prof, subs=None):
        subs = subs or {1: 'e.x.a', 2: 'e.x.b', 3: 'e.rc.fact', 4: 'e.rc.fact',
                        5: 'e.rc.fact', 6: 'e.x.c'}
        cm = {str(q): dict({'subtopic_id': s}, **({'stimulus_group_id': gids.get(q)}
                                                   if gids is not None else {}))
              for q, s in subs.items()}
        return {'sections': _secA, 'registry': {}, '_mockN': 9,
                'blueprint': {'mocks': [{'mock': 9, 'paper_id': 'MOCK:M09', 'sections': [
                    {'section_name': 'A', 'subtopic_allocations': [
                        {'subtopic_id': 'e.rc.fact', 'q_count': 3},
                        {'subtopic_id': 'e.x.a', 'q_count': 1},
                        {'subtopic_id': 'e.x.b', 'q_count': 1},
                        {'subtopic_id': 'e.x.c', 'q_count': 1}]}]}]},
                'manifest': {'subtopics': {}}, 'section_rules_text': '',
                'concept_map': cm, 'stimulus_profile': prof}

    def _sg_run(src, bl):
        _reset()
        gate_stimulus_blocks(src, bl)
        return {c: (l, m) for l, c, m in RESULTS}
    _bl_ok = _sg_doc([(1, None, ''), (2, None, ''),
                      (3, _PSG, 'What is the tone?'), (4, _PSG, 'Which title fits?'),
                      (5, _PSG, 'Who ran it?'), (6, None, '')])
    _g3 = {3: 'e.rc#1', 4: 'e.rc#1', 5: 'e.rc#1'}
    _r = _sg_run(_sg_src(None), _bl_ok)
    check('A-BLOCK-legacy-paper-dormant',
          _r['A-BLOCK'][0] == 'OK' and 'legacy' in _r['A-BLOCK'][1])
    _r = _sg_run(_sg_src(_g3, prof=None), _bl_ok)
    check('A-BLOCK-set-paper-without-profile-structural-only',
          _r['A-BLOCK'][0] == 'OK' and 'plan comparison dormant' in _r['A-BLOCK'][1]
          and _r['A-BLOCK-STIMULUS'][0] == 'OK')
    _r = _sg_run(_sg_src(_g3), _bl_ok)
    check('A-BLOCK-correct-set-passes',
          all(_r[n][0] == 'OK' for n in ('A-BLOCK', 'A-BLOCK-STIMULUS', 'A-BLOCK-ORDER')))
    _r = _sg_run(_sg_src({3: 'e.rc#1', 4: 'e.rc#1', 6: 'e.rc#1'},
                         subs={1: 'e.x.a', 2: 'e.x.b', 3: 'e.rc.fact', 4: 'e.rc.fact',
                               5: 'e.x.c', 6: 'e.rc.fact'}), _bl_ok)
    check('A-BLOCK-scattered-set-fails',
          _r['A-BLOCK'][0] == 'FAIL' and 'not consecutive' in _r['A-BLOCK'][1])
    _r = _sg_run(_sg_src({3: 'e.rc#1', 4: 'e.rc#1', 5: None}), _bl_ok)
    check('A-BLOCK-set-differs-from-profile-plan-fails', _r['A-BLOCK'][0] == 'FAIL')
    _bl_mix = _sg_doc([(1, None, ''), (2, None, ''), (3, _PSG, 'Tone?'),
                       (4, _PSG2, 'Title?'), (5, _PSG, 'Who?'), (6, None, '')])
    _r = _sg_run(_sg_src(_g3), _bl_mix)
    check('A-BLOCK-STIMULUS-different-passages-in-one-set-fails',
          _r['A-BLOCK-STIMULUS'][0] == 'FAIL')
    _bl_two = _sg_doc([(1, _PSG, 'a?'), (2, _PSG, 'b?'), (3, _PSG, 'c?'),
                       (4, _PSG, 'd?'), (5, None, ''), (6, None, '')])
    _src2 = _sg_src({1: 'x#1', 2: 'x#1', 3: 'x#2', 4: 'x#2'})
    _src2['blueprint'] = {}
    _r = _sg_run(_src2, _bl_two)
    check('A-BLOCK-STIMULUS-two-sets-one-passage-fails',
          _r['A-BLOCK-STIMULUS'][0] == 'FAIL' and 'shared with' in _r['A-BLOCK-STIMULUS'][1])
    # a long instruction line shared by two sets (passages distinct) must NOT fail
    _INS = ('Read the passage given below carefully and answer the questions that follow '
            'it by choosing the most appropriate option from the four options given below '
            'each of the questions.')
    def _sg_doc2():
        def _b(d):
            for n, psg in ((1, _PSG), (2, _PSG), (3, _PSG2), (4, _PSG2)):
                d.add_paragraph(f'Q.{n}  Answer.')
                d.add_paragraph(_INS)
                d.add_paragraph(psg)
                d.add_paragraph('Which is true?')
                for i, o in enumerate(('Alpha', 'Beta', 'Gamma', 'Delta'), 1):
                    d.add_paragraph(f'{i}.  {o}')
                d.add_paragraph('')
            _add_q(d, 5); _add_q(d, 6)
        return parse_blocks(Document(_mini_doc(tmp, _b)))[1]
    _src3 = _sg_src({1: 'x#1', 2: 'x#1', 3: 'x#2', 4: 'x#2'})
    _src3['blueprint'] = {}
    _r = _sg_run(_src3, _sg_doc2())
    check('A-BLOCK-STIMULUS-common-instruction-not-a-false-fail',
          _r['A-BLOCK-STIMULUS'][0] == 'OK')
    # an RC set whose last members ask numbered blanks (real SSC 18-Jan-2025 Q42-45)
    _bl_mixed = _sg_doc([(1, None, ''), (2, None, ''), (3, _PSG, 'What is the tone?'),
                         (4, _PSG, 'Select the option for blank no. 1.'),
                         (5, _PSG, 'Select the option for blank no. 2.'), (6, None, '')])
    _r = _sg_run(_sg_src(_g3), _bl_mixed)
    _src4 = _sg_src({3: 'e.rc#1', 4: 'e.rc#1', 5: None})
    _src4['blueprint'] = {}
    _src4['stimulus_profile'] = dict(_sg_prof, _paper={'mock_entry': _sg_src({})['blueprint']['mocks'][0]})
    _r = _sg_run(_src4, _bl_ok)
    check('A-BLOCK-plan-from-snapshot-mock-entry', _r['A-BLOCK'][0] == 'FAIL'
          and 'profile plan' in _r['A-BLOCK'][1])
    check('A-BLOCK-ORDER-mixed-set-only-blank-members-checked',
          _r['A-BLOCK-ORDER'][0] == 'OK')
    _bl_clz = _sg_doc([(1, None, ''), (2, None, ''),
                       (3, _PSG, 'Select the option for blank number 1.'),
                       (4, _PSG, 'Select the option for blank number 3.'),
                       (5, _PSG, 'Select the option for blank number 2.'), (6, None, '')])
    _r = _sg_run(_sg_src(_g3), _bl_clz)
    check('A-BLOCK-ORDER-blanks-out-of-order-fails', _r['A-BLOCK-ORDER'][0] == 'FAIL')
    _bl_clz2 = _sg_doc([(1, None, ''), (2, None, ''),
                        (3, _PSG, 'Select the option for blank number 1.'),
                        (4, _PSG, 'Select the option for blank number 2.'),
                        (5, _PSG, 'Select the option for blank number 3.'), (6, None, '')])
    _r = _sg_run(_sg_src(_g3), _bl_clz2)
    check('A-BLOCK-ORDER-blanks-in-order-passes',
          _r['A-BLOCK-ORDER'][0] == 'OK' and '1 blank-numbered' in _r['A-BLOCK-ORDER'][1])
    # 7. PARTIAL-PAPER MODE: a healthy 2-of-5 batch measured through Q.2 must
    #    print structural PASS lines, not five FAILs
    def _b_partial(d):
        _add_q(d, 1); _add_q(d, 2)
    _pp = _mini_doc(tmp, _b_partial)
    _reset(); _t, _pbl = parse_blocks(Document(_pp))
    _psrc = _src_stub(tq=2)
    _psrc['through_q'] = 2
    _psrc['sections'] = [{'name': 'A', 'q_range': [1, 2], 'total_qs': 2,
                          '_partial': True, '_full_total_qs': 5}]
    _psrc['through_q_dropped'] = ['B']
    gate_structure(_pbl, _psrc); gate_seccount(_pbl, _psrc)
    check('partial-mode-healthy-batch-passes',
          not any(l == 'FAIL' for l, _, _ in RESULTS)
          and any(c == 'A-SECCOUNT' and '(partial)' in m and 'B' in m
                  for _, c, m in RESULTS))
    # 8. PARTIAL-PAPER MODE with a real content defect (a missing Q) must FAIL
    _reset()
    gate_structure(_pbl, dict(_psrc, total_questions=3, through_q=3))
    check('partial-mode-real-defect-fails',
          any(c == 'A-COUNT' and l == 'FAIL' for l, c, _ in RESULTS))
    # 9. mockN guard: the options_by_q legacy-key path with --mockN omitted
    #    must not raise (was: TypeError int(None) at load_sources)
    try:
        _pid = None
        _obq_all = {'MOCK:M07': {'1': 2}}
        _N = None
        _me = {}
        _pid = (_me or {}).get('paper_id') or \
               ('MOCK:M%02d' % int(_N) if _N is not None else None)
        _sel = _obq_all.get(_pid) if _pid else None
        if _sel is None and _N is not None:
            _sel = _obq_all.get(str(_N), {})
        check('mockN-guard-no-typeerror', _sel is None)
    except TypeError:
        check('mockN-guard-no-typeerror', False)

    # ══════════════════════════════════════════════════════════════════════
    # v2.34 — GAP-2026-11-02-QUESTION-AND-FIGURE-FIDELITY fixtures
    # ══════════════════════════════════════════════════════════════════════
    def _optkeep_doc(keep, lab=lambda i: f'{i}.'):
        def _b(d):
            d.add_paragraph('Q.1  Identify the major product, P.')
            for _i in range(1, 5):
                _lp = d.add_paragraph(lab(_i))
                if keep:
                    _lp.paragraph_format.keep_with_next = True
                d.add_paragraph().add_run().add_picture(
                    io.BytesIO(_png_bytes()), width=Inches(1.0))
        _p = _mini_doc(tempfile.mkdtemp(), _b)
        _t, _bl = parse_blocks(Document(_p))
        return _bl
    _v589 = {'q1_opt1.png': {'question': 1, 'render_mode': 'native_raster'}}
    _reset(); gate_optkeep(_optkeep_doc(False), {'figure_specs': _v589})
    check('A-OPTKEEP-v589-stranding-label-is-item-defect',
          any(c == 'A-OPTKEEP' and l == 'FAIL' for l, c, m in RESULTS)
          and sum(1 for f in ITEM_FINDINGS if f['gate'] == 'A-OPTKEEP') == 4)
    _reset(); gate_optkeep(_optkeep_doc(True), {'figure_specs': _v589})
    check('A-OPTKEEP-bound-labels-pass',
          [l for l, c, m in RESULTS if c == 'A-OPTKEEP'] == ['OK'] and not ITEM_FINDINGS)
    _offdoc = _optkeep_doc(True)
    for _b0 in _offdoc:
        for _p0 in _b0.paras:
            _k0 = _p0._element.pPr.find(qn('w:keepNext')) if _p0._element.pPr is not None else None
            if _k0 is not None:
                _k0.set(qn('w:val'), '0')
    _reset(); gate_optkeep(_offdoc, {'figure_specs': _v589})
    check('A-OPTKEEP-keepNext-val-0-is-off',
          sum(1 for f in ITEM_FINDINGS if f['gate'] == 'A-OPTKEEP') == 4)
    _fmts_ok = True
    for _lab in (lambda i: f'({chr(64 + i)})', lambda i: chr(64 + i), lambda i: f'{chr(96 + i)})',
                 lambda i: ('i.', 'ii.', 'iii.', 'iv.')[i - 1]):
        _reset(); gate_optkeep(_optkeep_doc(False, _lab), {'figure_specs': _v589})
        _fmts_ok = _fmts_ok and sum(1 for f in ITEM_FINDINGS if f['gate'] == 'A-OPTKEEP') == 4
    check('A-OPTKEEP-armed-for-every-label-format', _fmts_ok)
    _reset(); gate_optkeep(_optkeep_doc(False, lambda i: f'{i}. Benzene derivative'), {'figure_specs': _v589})
    check('A-OPTKEEP-label-with-text-is-not-a-bare-label',
          not ITEM_FINDINGS and [l for l, c, m in RESULTS if c == 'A-OPTKEEP'] == ['OK'])
    _reset(); gate_optkeep(_optkeep_doc(False), {'figure_specs': {}})
    check('A-OPTKEEP-legacy-paper-warns-never-fails',
          [l for l, c, m in RESULTS if c == 'A-OPTKEEP'] == ['WARN'] and not ITEM_FINDINGS)
    _cm_bad = {'1': {'difficulty': 'Hard', 'difficulty_check': {
        'scheduled': 'Hard', 'rated': 'Medium', 'ccp_status': 'below',
        'decision': 'ladder', 'final_band': None}}}
    _cm_ok = {'1': {'difficulty': 'Medium', 'difficulty_check': {
        'scheduled': 'Hard', 'rated': 'Medium', 'ccp_status': 'ok',
        'decision': 'accept_measured', 'final_band': 'Medium'}}}
    _reset(); gate_contentlevel({'concept_map': _cm_bad})
    check('A-CONTENTLEVEL-unresolved-hard-label-is-item-defect',
          any(c == 'A-CONTENTLEVEL' and l == 'FAIL' for l, c, m in RESULTS)
          and any(f['gate'] == 'A-CONTENTLEVEL' and f['q'] == '1' for f in ITEM_FINDINGS))
    _reset(); gate_contentlevel({'concept_map': _cm_ok})
    check('A-CONTENTLEVEL-accepted-at-measured-band-passes',
          [l for l, c, m in RESULTS if c == 'A-CONTENTLEVEL'] == ['OK'])
    _cm_mis = {'1': {'difficulty': 'Hard', 'difficulty_check': {
        'decision': 'agree', 'final_band': 'Medium'}}}
    _reset(); gate_contentlevel({'concept_map': _cm_mis})
    check('A-CONTENTLEVEL-label-contradicting-decision-is-caught',
          any(c == 'A-CONTENTLEVEL' and l == 'FAIL' for l, c, m in RESULTS))
    _reset(); gate_contentlevel({'concept_map': {'1': {'subtopic_id': 'x'}}})
    check('A-CONTENTLEVEL-dormant-on-legacy', [l for l, c, m in RESULTS] == ['OK'])
    # A-CERT: certificate written only when clean; S13-4c detects a changed docx.
    _ct = tempfile.mkdtemp()
    _cd = _mini_doc(_ct, lambda d: d.add_paragraph('Q.1  x'))
    _cp = os.path.join(_ct, 'cert.json')
    _ca = argparse.Namespace(docx=_cd, phase='precommit', item_findings=os.path.join(_ct, 'i.json'),
                             write_certificate=_cp, certificate=None)
    _reset(); _item('A-FIGMARK', '1', 'G-FIGMARK: x'); _amber_item('A-FIGLABELPX', 3, 'label 6 px')
    check('A-CERT-not-written-while-item-findings-remain',
          write_item_outputs(_ca) is False and not os.path.exists(_cp)
          and json.load(open(_ca.item_findings))['item_findings'][0]['q'] == '1'
          and [(r['gate'], r['q']) for r in json.load(open(_ca.item_findings)).get('amber_findings')]
          == [('A-FIGLABELPX', '3')])
    _reset()
    check('A-amber-findings-cleared-by-reset', AMBER_ITEM_FINDINGS == [])
    _reset(); RESULTS.append(('WARN', 'A-FIGCVD', 'AMBER — DEGRADED, NOT VOID — x'))
    check('A-CERT-written-when-clean-with-amber-notes',
          write_item_outputs(_ca) is True
          and json.load(open(_cp))['amber_notes'] == ['A-FIGCVD: AMBER — DEGRADED, NOT VOID — x'])
    if os.path.exists(_cp):
        os.remove(_cp)
    _reset(); RESULTS.append(('FAIL', 'A-ANSKEY', 'answer key line before Q.1'))
    check('A-CERT-any-fail-blocks-and-is-listed-for-repair',
          write_item_outputs(_ca) is False and not os.path.exists(_cp)
          and json.load(open(_ca.item_findings))['fail_lines']
          == [{'check': 'A-ANSKEY', 'message': 'answer key line before Q.1', 'qs': []}])   # v2.45 P5: structured qs
    # v2.45 (GAP-2026-11-19-S13-2F-LOOP P5 / P3) — T-U7: dispositions + structured qs; a settled (BC1-ESCALATED)
    # item accepts EVERY finding on it; a disclosed composition gate accepts items that carry only its findings;
    # --escalate-early demotes a paper gate before the sweep cap
    _cm245 = {'7': {'quality_status': 'ESCALATED(A-REVIEW)', 'key_votes': {'rule': 'BC1'}}, '8': {}, '9': {}}
    _reset(); _item('A-REVIEW', '7', 'x'); _item('A-STEMLEAK', '7', 'warn-level gate, no FAIL line')
    _item('A-REVIEW', '8', 'y'); RESULTS.append(('FAIL', 'A-REVIEW', 'Q7 Q8 disputed'))
    _lb_reconcile_disclosed({'concept_map': _cm245}); write_item_outputs(_ca)
    _w245 = json.load(open(_ca.item_findings))
    check('v245-TU7-dispositions-and-structured-qs [v2.44-FAILS]',
          sorted((f['q'], f['gate'], f['disposition']) for f in _w245['item_findings'])
          == [('7', 'A-REVIEW', 'escalated'), ('7', 'A-STEMLEAK', 'escalated'), ('8', 'A-REVIEW', 'open')]
          and _w245['fail_lines'] == [{'check': 'A-REVIEW', 'message': 'Q7 Q8 disputed', 'qs': ['7', '8']}]
          and _w245.get('worklist_schema') == 2)
    _reset(); _item('A-STEMLEAK', '7', 'warn-level gate, no FAIL line')
    _lb_reconcile_disclosed({'concept_map': _cm245})
    check('v245-settled-item-accepts-a-finding-with-no-fail-line [v2.44-FAILS]',
          write_item_outputs(_ca) is True and os.path.exists(_cp))
    if os.path.exists(_cp):
        os.remove(_cp)
    # S13-4c reads the REGISTRY only (no sidecar): a legacy item stamped at the S13-2F total cap is still accepted there
    _reset(); _item('A-REVIEW', '5', 'x'); RESULTS.append(('FAIL', 'A-REVIEW', 'Q5'))
    _lb_reconcile_disclosed({'concept_map': {}, '_mockN': 1, 'paper_id': 'MOCK:M01', 'registry': {'question_index': [
        {'paper_id': 'MOCK:M01', 'mock': 1, 'questions': [{'q': 5, 'quality_status': 'DISCLOSED(A-REVIEW)',
                                                           's13_2f_cap': {'sweep': 12, 'gates': ['A-REVIEW']}}]}]}})
    check('v245-cap-stamp-honoured-from-registry-at-S13-4c', '5' in DISCLOSED_ITEMS
          and [l for l, c, m in RESULTS if c == 'A-REVIEW'] == ['WARN'])
    _reset(); _item('A-INTRADUP', '9', 'repeat'); RESULTS.append(('WARN', 'A-INTRADUP', 'AMBER — DISCLOSED x'))
    _nf_reconcile_items({'nf_disclosed': {'A-INTRADUP': 'Q9'}, 'concept_map': _cm245})
    check('v245-disclosed-composition-items-accepted [v2.44-FAILS]', write_item_outputs(_ca) is True)
    if os.path.exists(_cp):
        os.remove(_cp)
    _reset(); _item('A-INTRADUP', '9', 'repeat'); _item('A-REVIEW', '9', 'disputed')
    RESULTS.append(('FAIL', 'A-REVIEW', 'Q9'))
    _nf_reconcile_items({'nf_disclosed': {'A-INTRADUP': 'Q9'}, 'concept_map': _cm245})
    check('v245-mixed-item-stays-open', write_item_outputs(_ca) is False)
    _reset(); RESULTS.append(('FAIL', 'A-CLUSTER', 'cluster split'))
    _lb_escalate_paper('A-CLUSTER', 2)
    _no_early = [l for l, c, m in RESULTS if c == 'A-CLUSTER']
    _lb_escalate_paper('A-CLUSTER', 2, early=True)
    check('v245-escalate-early-demotes-before-cap', _no_early == ['FAIL']
          and [l for l, c, m in RESULTS if c == 'A-CLUSTER'] == ['WARN']
          and 'left this finding unchanged' in [m for l, c, m in RESULTS if c == 'A-CLUSTER'][0])
    _reset(); gate_classmix({'blueprint': {'class_target_per_mock': {'1': {'P': {'S': {'C-FACTUAL': 5}}}}}, '_mockN': 1,
                             'through_q': 10, 'concept_map': {'1': {'grader_meta': {'class': 'C-FACTUAL'}}}})
    check('v245-TU9-A-CLASSMIX-dormant-in-partial-mode [v2.44-FAILS]', [l for l, c, m in RESULTS if c == 'A-CLASSMIX'] == ['OK']
          and 'partial-paper' in [m for l, c, m in RESULTS if c == 'A-CLASSMIX'][0])
    # v2.45 (GAP-2026-11-19-FIGURE-LOSS F7): a section below its figure floor is an AMBER disclosure, never a FAIL
    _reset()
    try:
        gate_axis1([], {'figure_plan': {'S': {'target': 8, 'granted': [str(i) for i in range(1, 9)]}},
                        'concept_map': {'1': {'figure_files': ['q1.png']}}})
    except Exception:                                   # noqa: BLE001 — the core may need blocks; the floor still runs
        pass
    check('v245-F7-figure-floor-amber-never-fail',
          any(c == 'A-AXIS1' and l == 'WARN' and 'AMBER — DISCLOSED FIGURES (AMBER)' in m for l, c, m in RESULTS)
          and not any(c == 'A-AXIS1' and l == 'FAIL' and 'floor' in m for l, c, m in RESULTS))
    _reset(); RESULTS.append(('FAIL', 'A-GATEERROR', 'crash')); _lb_escalate_paper('A-GATEERROR', 12, early=True)
    check('v245-infra-never-escalated', [l for l, c, m in RESULTS if c == 'A-GATEERROR'] == ['FAIL'])
    _reset(); RESULTS.append(('FAIL', 'A-FIGMARK', 'x'))
    check('A-CERT-item-gate-fail-blocks', write_item_outputs(_ca) is False)
    _reset(); RESULTS.append(('FAIL', 'A-DOCXOPEN', 'unreadable'))
    check('A-CERT-unreadable-docx-blocks', write_item_outputs(_ca) is False)
    # An unreadable docx (early-return path) still writes the S13-2F worklist and never
    # a certificate.
    _bad = os.path.join(_ct, 'bad.docx')
    with open(_bad, 'wb') as _fh:
        _fh.write(b'not a docx')
    _bi, _bc = os.path.join(_ct, 'bi.json'), os.path.join(_ct, 'bc.json')
    import subprocess
    subprocess.run([sys.executable, os.path.abspath(__file__), _bad, '--phase', 'precommit',
                    '--item-findings', _bi, '--write-certificate', _bc],
                   capture_output=True, text=True, timeout=120)
    check('A-CERT-unreadable-docx-still-writes-worklist-not-certificate',
          os.path.exists(_bi) and not os.path.exists(_bc))
    _reset(); RESULTS.append(('WARN', 'A-FIGCVD', 'AMBER — DEGRADED, NOT VOID — x'))
    write_item_outputs(_ca)
    _reset(); gate_cert({}, argparse.Namespace(docx=_cd, certificate=_cp))
    check('A-CERT-same-docx-confirms', [l for l, c, m in RESULTS] == ['OK'])
    with open(_cd, 'ab') as _fh:
        _fh.write(b'\\0')
    _reset(); gate_cert({}, argparse.Namespace(docx=_cd, certificate=_cp))
    check('A-CERT-changed-docx-after-certification-is-infra-fail',
          [l for l, c, m in RESULTS] == ['FAIL'] and 'INFRA' in RESULTS[0][2])
    _reset(); gate_diffsrc({'blueprint': {'difficulty_schedule': [{'mock': 1}]}, 'profile': {'_meta': {}}})
    check('A-DIFFSRC-legacy-blueprint-warns-unverified',
          [l for l, c, m in RESULTS] == ['WARN'] and 'unverified' in RESULTS[0][2])
    _reset(); gate_diffsrc({'blueprint': {'difficulty_schedule': [{'mock': 1}],
                                          'difficulty_labels': ['Standard', 'Advanced']},
                            'profile': {'_meta': {}}})
    _ds_d1 = [l for l, c, m in RESULTS]
    _reset(); gate_diffsrc({'blueprint': {'difficulty_schedule': [{'mock': 1}]}})
    check('A-DIFFSRC-no-profile-or-non-3band-is-dormant-not-regenerate',
          _ds_d1 == ['OK'] and [l for l, c, m in RESULTS] == ['OK'])
    _reset(); gate_diffsrc({'blueprint': {'difficulty_schedule': [{'mock': 1}],
                                          'difficulty_source': {'mode': 'flag'}}})
    check('A-DIFFSRC-pre-v1.62-full-paper-blueprint-is-not-unverified',
          [l for l, c, m in RESULTS] == ['OK'])
    _reset(); gate_diffsrc({'blueprint': {'difficulty_schedule': [{'mock': 1}],
                                          'difficulty_source': {'mode': 'profile_harder',
                                                                'builder': 'Framework_Blueprint.S7-0'}}})
    check('A-DIFFSRC-full-paper-blueprint-is-not-unverified',
          [l for l, c, m in RESULTS] == ['OK'] and 'A-DPROFILE' in RESULTS[0][2])
    # every item gate has an explicit ladder entry rung (never the R2 default)
    try:
        import blueprint_core as _bc_lr
        _missing_rung = [g for g in ITEM_GATE_IDS if g not in _bc_lr.LADDER_ENTRY_RUNG]
    except Exception as _e_lr:                       # noqa: BLE001
        _missing_rung = [f'blueprint_core not importable: {_e_lr}']
    check('every-item-gate-has-an-explicit-ladder-entry-rung', _missing_rung == [])
    # active path: within tolerance -> OK; outside -> WARN naming the type (never FAIL)
    _ff_bp = {'fig_ask_target_per_mock': {'1': {'S': {'product_prediction': 4, 'nomenclature': 1}}}}
    _ff_ok = {str(i): {'figural_ask_type': 'product_prediction'} for i in range(1, 5)}
    _ff_ok['5'] = {'figural_ask_type': 'nomenclature'}
    _reset(); gate_figformat({'blueprint': _ff_bp, '_mockN': 1, 'concept_map': _ff_ok})
    check('A-FIGFORMAT-active-mix-within-tolerance-ok',
          [l for l, c, m in RESULTS if c == 'A-FIGFORMAT'] == ['OK'])
    _ff_bad = {str(i): {'figural_ask_type': 'nomenclature'} for i in range(1, 6)}
    _reset(); gate_figformat({'blueprint': _ff_bp, '_mockN': 1, 'concept_map': _ff_bad})
    check('A-FIGFORMAT-active-mix-outside-tolerance-warns-never-fails',
          [l for l, c, m in RESULTS if c == 'A-FIGFORMAT'] == ['WARN']
          and 'product_prediction' in RESULTS[0][2])
    # A-DIFFSRC recompute path: a scoped schedule reproduces from its provenance; a
    # tampered one is reported (WARN, never FAIL)
    try:
        import blueprint_core as _bc_ds
        _L = ['Easy', 'Medium', 'Hard']
        def _pp(d, c):
            q, n = {}, 1
            for b, k in zip(_L, c):
                for _i in range(k):
                    q[str(n)] = {'section': 'C', 'subtopic_id': 'z.1.1', 'band': b, 'confidence': 'full'}
                    n += 1
            return {'date': d, 'questions': q}
        _prof_ds = {'_meta': {'difficulty_labels': _L}, 'papers': {
            'a': _pp('2026-07-01', (2, 10, 8)), 'b': _pp('2025-07-01', (2, 12, 6)),
            'c': _pp('2024-07-01', (3, 11, 6))}}
        _sd_ds = _bc_ds.scoped_difficulty_schedule(_prof_ds, ['z.1.1'], _L, 2, 20, mode='harder')
        _bp_ds = {'difficulty_labels': _L, 'total_questions': 20,
                  'difficulty_schedule': _sd_ds['schedule'],
                  'difficulty_source': _sd_ds['difficulty_source']}
        _reset(); gate_diffsrc({'blueprint': _bp_ds, 'profile': _prof_ds})
        _ds_ok = [l for l, c, m in RESULTS if c == 'A-DIFFSRC'] == ['OK']
        _bp_t = dict(_bp_ds, difficulty_schedule=[dict(e) for e in _sd_ds['schedule']])
        _bp_t['difficulty_schedule'][0].update(simple=0, medium=0, hard=20)
        _reset(); gate_diffsrc({'blueprint': _bp_t, 'profile': _prof_ds})
        _ds_warn = ([l for l, c, m in RESULTS if c == 'A-DIFFSRC'] == ['WARN']
                    and 'differs' in RESULTS[0][2])
    except Exception:                                        # noqa: BLE001
        _ds_ok = _ds_warn = False
    check('A-DIFFSRC-recompute-path-reproduces', _ds_ok)
    check('A-DIFFSRC-recompute-path-reports-tampered-schedule', _ds_warn)
    _reset(); gate_figformat({'blueprint': {'fig_ask_target_per_mock': {'1': {'S': {'x': 3}}}},
                              '_mockN': 1, 'concept_map': {'1': {'figural_ask_type': 'y'}},
                              'through_q': 10})
    check('A-FIGFORMAT-dormant-on-intermediate-batch',
          [l for l, c, m in RESULTS] == ['OK'] and 'through-q' in RESULTS[0][2])
    _runner = inspect.getsource(run_audit)
    check('v234-new-gates-wired-into-run_audit',
          all(g in _runner for g in ('gate_optkeep', 'gate_contentlevel', 'gate_figformat',
                                     'gate_diffsrc', 'gate_cert', 'write_item_outputs')))
    _reset()
    # property-fuzz hardening (2026.11.02 pass-3); each FAILS on the pre-fix gate.
    # D9: an INT-keyed concept_map skipped the label check (cm.get('1') missed key 1);
    # a '²' key (isdigit() True, int() raises) crashed the sort.
    _reset()
    _safe_gate('A-CONTENTLEVEL', gate_contentlevel, {'concept_map': {
        1: {'difficulty': 'Hard', 'difficulty_check': {'decision': 'agree', 'final_band': 'Easy'}},
        '²': {'difficulty': 'Easy', 'difficulty_check': {'decision': 'agree', 'final_band': 'Easy'}}}})
    check('A-CONTENTLEVEL-int-keyed-concept-map-label-checked-and-odd-key-sorts',
          [l for l, c, m in RESULTS if c == 'A-CONTENTLEVEL'] == ['FAIL']
          and [f['q'] for f in ITEM_FINDINGS if f['gate'] == 'A-CONTENTLEVEL'] == ['1']
          and not any(c == 'A-GATEERROR' for l, c, m in RESULTS))
    # D10: a malformed target (inf / text / list) or mock key is WARN 'NOT CHECKED' —
    # never an exception that _safe_gate turns into a FAIL of an advisory gate
    _ff10 = []
    for _t10, _mk10 in (({'1': {'S': {'x': float('inf')}}}, 1), ({'1': {'S': {'x': 'many'}}}, 1),
                        ({'1': {'S': {'x': [2]}}}, 1), ({'1': {'S': {'x': 1}}}, '²'), ([1], 1)):
        _reset()
        _safe_gate('A-FIGFORMAT', gate_figformat, {'blueprint': {'fig_ask_target_per_mock': _t10},
                                                   '_mockN': _mk10,
                                                   'concept_map': {'1': {'figural_ask_type': ['x']}}})
        _ff10.append(bool(RESULTS) and not any(l == 'FAIL' for l, c, m in RESULTS))
    _reset()
    try:
        gate_figformat({'blueprint': {'fig_ask_target_per_mock': {'1': {'S': {'x': float('inf')}}}},
                        '_mockN': 1, 'concept_map': {'1': {'figural_ask_type': 'x'}}})
    except Exception:                                        # noqa: BLE001
        _ff10.append(False)
    check('A-FIGFORMAT-malformed-target-warns-not-checked-never-fails',
          all(_ff10) and len(_ff10) == 5
          and [l for l, c, m in RESULTS] == ['WARN'] and 'NOT CHECKED' in RESULTS[0][2])
    _reset()


    # ════════════════════════════════════════════════════════════════════════
    # v2.35 — GAP-2026-11-03-QUESTION-AND-OPTION-QUALITY. Every fixture is a FACT of
    # the incident paper (CSIR-NET Organic Test 01) or of the GAP's Appendix C, and
    # every finding emission of the new gates is KILLED by one of them.
    # ════════════════════════════════════════════════════════════════════════
    def _lv(code):
        return [l for l, c, m in RESULTS if c == code]
    def _msg(code):
        return next((m for l, c, m in RESULTS if c == code), '')
    def _items(code):
        return [f['q'] for f in ITEM_FINDINGS if f['gate'] == code]
    _rdk35 = True
    try:
        import importlib as _il35
        _il35.import_module('rdkit.Chem')
    except Exception:                                        # noqa: BLE001
        _rdk35 = False
    _QQ_ENTRY = {'mock': 1, 'paper_id': 'MOCK:M01', 'qindex_cert': {'producer_release': '2026.11.03'},
                 'questions': [{'q': 1, 'difficulty': 'Hard', 'difficulty_check': {'final_band': 'Easy'}},
                               {'q': 2, 'difficulty': 'Hard'}],
                 'quality_readiness': {'degraded': ['G-STYLE', 'G-PYQ-DIST']}}
    def _src35(**kw):
        s = _src_stub(tq=2)
        s['registry'] = {'question_index': [_QQ_ENTRY]}
        s['_mockN'] = 1
        s['figural_manifest_present'] = True
        s.update(kw)
        return s
    def _opt_objs(smiles_list, problem=None, kind='STRUCTURE', extra=None):
        objs = []
        if problem:
            objs.append(dict({'role': 'problem', 'kind': 'REACTION' if '>' in problem else 'STRUCTURE',
                              'name': 'p', 'canonical': problem, 'descriptor': {}}, **(extra or {})))
        for i, smi in enumerate(smiles_list, 1):
            objs.append({'role': f'option:{i}', 'kind': kind, 'name': f'o{i}', 'canonical': smi, 'descriptor': {}})
        return objs
    # paper: Q1 = Q32 of the incident (picture options), Q2 = text options (Q33 lengths)
    def _b35(d):
        _add_q(d, 1, opts=('', '', '', ''), stem='Irradiation of (2E,4Z)-hexa-2,4-diene brings about a four-electron ring closure to a cyclobutene. On heating, this cyclobutene ring-opens to give Q. Q is')
        _add_q(d, 2, opts=('diisobutylaluminium hydride in toluene at -78 C, then aqueous acid work-up',
                           'lithium aluminium hydride in ether, then water',
                           'hydrogen over palladium on carbon', 'sodium borohydride in methanol'),
               stem='The reagent system X that converts the nitrile shown into the corresponding aldehyde without over-reduction is')
    _p35 = _mini_doc(tmp, _b35)
    _t35, _bl35 = parse_blocks(Document(_p35))
    # ---- OD-10 predicate ------------------------------------------------------------
    check('qq-paper-is-qq-by-producer-release-or-verdicts',
          _paper_is_qq(_src35()) is True
          and _paper_is_qq(_src35(registry={'question_index': [dict(_QQ_ENTRY, qindex_cert={'producer_release': '2026.11.02'})]})) is False
          and _paper_is_qq(_src35(registry={}, concept_map={'1': {'quality_status': 'CERTIFIED'}})) is True)
    _reset(); _qq_fail_or_amber('A-X', 'm', _src35(registry={}, concept_map={}))
    check('qq-legacy-paper-is-amber-not-fail', _lv('A-X') == ['WARN'] and _msg('A-X').startswith('AMBER'))
    # ---- A-OPTDISTINCT ------------------------------------------------------------
    if _rdk35:
        _reset(); gate_optdistinct(_bl35, _src35(figural_semantic_objects={'1': _opt_objs(['C/C=C/C=C/C', 'C/C=C/C=C\\C', 'C\\C=C/C=C/C', 'C=CCCC=C'])},
                                             figural_object_types={'1': 'chemical_structure'}))
        check('A-OPTDISTINCT-q32-two-options-one-molecule', _lv('A-OPTDISTINCT') == ['FAIL'] and _items('A-OPTDISTINCT') == ['1']
              and 'options 2 and 3' in _msg('A-OPTDISTINCT').replace('(1, 2)', 'options 2 and 3'))
        _reset(); gate_optdistinct(_bl35, _src35(figural_semantic_objects={'1': _opt_objs(['O=c1cccc[nH]1', 'Oc1ccccn1', 'CCO', 'CCC'])},
                                             figural_object_types={'1': 'chemical_structure'}))
        check('A-OPTDISTINCT-tautomer-pair-is-reviewer-warn', _lv('A-OPTDISTINCT') == ['WARN'] and 'tautomer' in _msg('A-OPTDISTINCT'))
        _reset(); gate_optdistinct(_bl35, _src35(figural_semantic_objects={'1': _opt_objs(['C[C@H](O)CC', 'C[C@@H](O)CC', 'C/C=C/C', 'C/C=C\\C'])},
                                             figural_object_types={'1': 'chemical_structure'}))
        check('A-OPTDISTINCT-enantiomers-EZ-pass', _lv('A-OPTDISTINCT') == ['OK'])
    # text options duplicate (0.50 vs 0.5) and no-record figural
    def _b35t(d):
        _add_q(d, 1, opts=('0.50', '0.5', '1', '2'), stem='Value?')
        _add_q(d, 2, opts=('', '', '', ''), stem='Picture options with no record')
    _bl35t = parse_blocks(Document(_mini_doc(tmp, _b35t)))[1]
    _reset(); gate_optdistinct(_bl35t, _src35(figural_qs={2}, figural_semantic_objects={}))
    check('A-OPTDISTINCT-text-dup-and-missing-record-fail',
          _lv('A-OPTDISTINCT') == ['FAIL'] and sorted(_items('A-OPTDISTINCT')) == ['1', '2']
          and 'NO option figure record' in _msg('A-OPTDISTINCT'))
    _reset(); gate_optdistinct(_bl35t, _src35(figural_qs=set(), figural_semantic_objects={}, subtopic_sig_fig={'x': True},
                                           concept_map={'1': {'subtopic_id': 'x'}}))
    check('A-OPTDISTINCT-sig-fig-subtopic-keeps-0.50-vs-0.5', _lv('A-OPTDISTINCT') == ['OK'])
    # ---- A-MEDIAREUSE -------------------------------------------------------------
    class _BI:                                               # a block with media parts
        def __init__(self, q, parts):
            self.qnum, self.images, self.paras = q, [{'part': p, 'rid': 'r' + p} for p in parts], []
    _reset(); gate_mediareuse([_BI(12, ['image47.png']), _BI(36, ['image47.png']), _BI(24, ['image82.png']), _BI(38, ['image82.png']), _BI(1, ['image1.png'])], _src35())
    check('A-MEDIAREUSE-incident-q12-q36-q24-q38', _lv('A-MEDIAREUSE') == ['FAIL'] and sorted(_items('A-MEDIAREUSE')) == ['36', '38']
          and 'Q36=Q12' in _msg('A-MEDIAREUSE'))
    _reset(); gate_mediareuse([_BI(12, ['a']), _BI(36, ['a'])], _src35(concept_map={'12': {'stimulus_group_id': 'S'}, '36': {'stimulus_group_id': 'S'}}))
    check('A-MEDIAREUSE-linked-set-exempt', _lv('A-MEDIAREUSE') == ['OK'])
    _reset(); gate_mediareuse([_BI(1, [])], _src35())
    check('A-MEDIAREUSE-dormant-no-pictures', _lv('A-MEDIAREUSE') == ['OK'] and 'dormant' in _msg('A-MEDIAREUSE'))
    # ---- A-ENTITYLEAK -------------------------------------------------------------
    if _rdk35:
        _sem_leak = {'5': _opt_objs(['COc1ccc(C(C)=O)cc1', 'COc1ccc(C(=O)O)cc1', 'CC(=O)c1ccccc1', 'COc1ccccc1'], problem='COc1ccccc1>CC(=O)Cl.AlCl3>'),
                     '12': _opt_objs(['COc1ccc(C(=O)O)cc1', 'CCO', 'CCC', 'CCCC'], problem='COc1ccc(C(C)=O)cc1')}
        _cm_leak = {'5': {'correct_option': 1}, '12': {'correct_option': 1}}
        _reset(); gate_entityleak([_BI(5, ['a']), _BI(12, ['b'])], _src35(figural_semantic_objects=_sem_leak, concept_map=_cm_leak))
        check('A-ENTITYLEAK-q5-key-is-q12-given', _lv('A-ENTITYLEAK') == ['FAIL'] and set(_items('A-ENTITYLEAK')) == {'12'} and '(a)' in _msg('A-ENTITYLEAK'))
        _cm_leak2 = {'5': {'correct_option': 1, 'entities': [{'role': 'key', 'text': 'India', 'kind': 'TEXT'}]},
                     '12': {'correct_option': 2, 'entities': [{'role': 'given', 'text': 'india', 'kind': 'TEXT'}]}}
        _sem_ok = {'5': _opt_objs(['CCCCCCO', 'CCCCCCCO', 'CCCCCCCCO', 'CCCCCCCCCO']), '12': _opt_objs(['c1ccccc1C', 'c1ccccc1CC', 'c1ccccc1CCC', 'c1ccccc1CCCC'])}
        _reset(); gate_entityleak([_BI(5, ['a']), _BI(12, ['b'])], _src35(figural_semantic_objects=_sem_ok, concept_map=_cm_leak2,
                                                                     section_rules_text='PYQ_TEXT_LEAK_CALIBRATED: true\n'))
        check('A-ENTITYLEAK-text-leak-calibrated-is-warn', _lv('A-ENTITYLEAK') == ['WARN'] and 'reviewer' in _msg('A-ENTITYLEAK'))
        _reset(); gate_entityleak([_BI(5, ['a']), _BI(12, ['b'])], _src35(figural_semantic_objects=_sem_ok, concept_map={'5': {'correct_option': 1}, '12': {'correct_option': 2}}))
        check('A-ENTITYLEAK-clean', _lv('A-ENTITYLEAK') == ['OK'] and 'no leak' in _msg('A-ENTITYLEAK'))
    _reset(); gate_entityleak([_BI(1, [])], _src35(figural_semantic_objects={}, concept_map={}))
    check('A-ENTITYLEAK-dormant', _lv('A-ENTITYLEAK') == ['OK'] and 'dormant' in _msg('A-ENTITYLEAK'))
    # ---- A-STEMLEAK / A-STEMFORM --------------------------------------------------
    _SR35 = ('--- Subtopic: X ---\nsubtopic_id: oc.x\nstem_word_count: min=6 max=20 typical=10\n'
             '  {"pattern_key": "product_prediction|DIRECT|positive|mcq|figure", "raw_count": 9}\n'
             'QUALITY (v2.59):\n  named_concept_rate: 0.0\n  shown_entity_named_rate: 0.0\n'
             '  stem_word_count_pct: {"p10": 8, "p50": 10, "p90": 15}\n'
             '  tested_concept_lexicon: ["four-electron ring closure", "electrocyclic", "over-reduction"]\n'
             '  shape_shares: {"product_prediction|none": 1.0}\n  fingerprint_max_per_paper: {"product_prediction|mcq|none|none": 2}\n'
             '  near_isomer_share: 0.6\n  data_block_layout: inline\n  papers_measured: 3\n\n--- Subtopic: Y ---\nsubtopic_id: oc.y\n')
    _cm35 = {'1': {'subtopic_id': 'oc.x', 'pattern_key': 'product_prediction|DIRECT|positive|mcq|figure'},
             '2': {'subtopic_id': 'oc.x', 'pattern_key': 'reagent_identification|DIRECT|positive|mcq|text',
                   'scheme_annotations': ['partial hydrolysis'], 'trailing_placeholders': ['P']}}
    _reset(); gate_stemleak(_bl35, _src35(section_rules_text=_SR35, concept_map=_cm35))
    check('A-STEMLEAK-incident-stems-fail', _lv('A-STEMLEAK') == ['FAIL'] and sorted(_items('A-STEMLEAK')) == ['1', '2']
          and '(a)' in _msg('A-STEMLEAK') and '(c)' in _msg('A-STEMLEAK') and '(d)' in _msg('A-STEMLEAK'))
    # §4.6 GATE_CALIBRATION (Step 5): the exam's own PYQ fail this rule -> WARN, no item findings
    _SR35c = _SR35 + '\n=== EXAM_QUALITY ===\nPYQ_MODE: full\nGATE_CALIBRATION: {"A-STEMLEAK": {"fails": 4, "n": 30, "mode": "WARN"}}\n'
    _reset(); gate_stemleak(_bl35, _src35(section_rules_text=_SR35c, concept_map=_cm35))
    check('A-STEMLEAK-calibrated-warn', _lv('A-STEMLEAK') == ['WARN'] and 'CALIBRATED' in _msg('A-STEMLEAK') and _items('A-STEMLEAK') == []
          and _qq_gate_calibration({'rules_txt': _SR35c}) == {'A-STEMLEAK': 'WARN'} and _qq_gate_calibration({'rules_txt': 'GATE_CALIBRATION: {bad\n'}) == {}
          and _qq_pyq_mode({'rules_txt': _SR35c}) == 'full' and _qq_pyq_mode({'rules_txt': ''}) is None)
    _reset(); gate_stemleak(_bl35, _src35(section_rules_text=_SR35.replace('named_concept_rate: 0.0', 'named_concept_rate: 0.2'),
                                         concept_map={'1': {'subtopic_id': 'oc.x'}, '2': {'subtopic_id': 'oc.x'}}))
    check('A-STEMLEAK-measured-allowance-passes', _lv('A-STEMLEAK') == ['OK'] and '2 stem(s) checked' in _msg('A-STEMLEAK'))
    _reset(); gate_stemleak(_bl35, _src35(section_rules_text='', concept_map=_cm35))
    check('A-STEMLEAK-dormant-without-quality-block', _lv('A-STEMLEAK') == ['OK'] and 'DORMANT' in _msg('A-STEMLEAK'))
    _reset(); gate_stemform(_bl35, _src35(section_rules_text=_SR35, concept_map=_cm35))
    check('A-STEMFORM-unobserved-pattern-and-length-fail', _lv('A-STEMFORM') == ['FAIL'] and sorted(_items('A-STEMFORM')) == ['1', '2'])
    _cm35ok = {'1': {'subtopic_id': 'oc.x', 'pattern_key': 'product_prediction|DIRECT|positive|mcq|figure'}}
    def _b35s(d):
        _add_q(d, 1, opts=('a', 'b', 'c', 'd'), stem='The major product P formed in the following reaction is')
    _bl35s = parse_blocks(Document(_mini_doc(tmp, _b35s)))[1]
    _reset(); gate_stemform(_bl35s, _src35(section_rules_text=_SR35, concept_map=_cm35ok))
    check('A-STEMFORM-observed-pattern-in-bound-passes', _lv('A-STEMFORM') == ['OK'] and '1 stem(s)' in _msg('A-STEMFORM'))
    _reset(); gate_stemform(_bl35s, _src35(section_rules_text='', concept_map=_cm35ok))
    check('A-STEMFORM-dormant', _lv('A-STEMFORM') == ['OK'] and 'DORMANT' in _msg('A-STEMFORM'))
    # ---- A-DISTRACTOR -------------------------------------------------------------
    if _rdk35:
        # Q3 of the incident: ask "alkene", options 3-4 an ether and an alcohol; Q6 formula
        _sem_d = {'1': _opt_objs(['CC(C)=C(C)C', 'C=C(C)C(C)C', 'CC(C)(OC(C)(C)C)C(C)C', 'CC(C)(O)C(C)C'], problem='CC(C)C(C)(C)Br')}
        _cm_d = {'1': {'correct_option': 1, 'class_word': 'alkene', 'distractor_mechanisms': ['regioisomer', 'regioisomer', 'regioisomer'],
                       'given_smiles': ['CC(C)C(C)(C)Br'], 'reagents': ['t-BuOK'], 'subtopic_id': 'oc.x'}}
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_d, concept_map=_cm_d, section_rules_text=_SR35))
        check('A-DISTRACTOR-q3-wrong-class-and-formula-fail', _lv('A-DISTRACTOR') == ['FAIL'] and _items('A-DISTRACTOR')
              and '(a)' in _msg('A-DISTRACTOR') and '(c2)' in _msg('A-DISTRACTOR'))
        _cm_d2 = {'1': {'correct_option': 1, 'stated_formula': 'C9H10O3', 'distractor_mechanisms': ['regioisomer'] * 3}}
        _sem_d2 = {'1': _opt_objs(['COC(=O)c1ccc(OC)cc1', 'COc1ccc(C(=O)O)cc1', 'COC(=O)c1cccc(OC)c1', 'CC(=O)Oc1ccc(OC)cc1'])}
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_d2, concept_map=_cm_d2))
        check('A-DISTRACTOR-q6-violates-stated-formula', _lv('A-DISTRACTOR') == ['FAIL'] and '(b)' in _msg('A-DISTRACTOR'))
        _cm_d3 = {'1': {'correct_option': 1, 'distractor_mechanisms': ['regioisomer'], 'mechanism_family': 'chemistry'}}
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_d2, concept_map=_cm_d3))
        check('A-DISTRACTOR-record-short', _lv('A-DISTRACTOR') == ['FAIL'] and 'record:' in _msg('A-DISTRACTOR'))
        # M2 (handshake review): an MSQ item (key set of 2 among 4 options) needs 2 mechanisms —
        # key_set_size derived from the sidecar answers list when the record lacks it
        _cm_d3m = {'1': {'distractor_mechanisms': ['regioisomer', 'over_reaction'], 'mechanism_family': 'chemistry'}}
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_d2, concept_map=_cm_d3m, answers={'1': [1, 3]}))
        check('A-DISTRACTOR-msq-key-set-from-answers', 'Q1 record:' not in _msg('A-DISTRACTOR'))
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_d2, concept_map=dict(_cm_d3m, **{'1': dict(_cm_d3m['1'], key_set_size=2)})))
        check('A-DISTRACTOR-msq-key-set-size-recorded', 'Q1 record:' not in _msg('A-DISTRACTOR'))
        _cm_d4 = {'1': {'correct_option': 1, 'distractor_mechanisms': ['alternative_pathway'] * 3, 'given_smiles': ['CCO'], 'reagents': ['NaOH']}}
        _sem_d4 = {'1': _opt_objs(['CCO', 'CCBr', 'CCCl', 'CCI'])}
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_d4, concept_map=_cm_d4))
        check('A-DISTRACTOR-inventory-elements-not-in-givens', _lv('A-DISTRACTOR') == ['FAIL'] and '(c)' in _msg('A-DISTRACTOR'))
        _cm_d5 = {'1': {'correct_option': 1, 'distractor_mechanisms': ['regioisomer'] * 3, 'given_smiles': ['CCCCO'], 'reagents': ['PCC'], 'subtopic_id': 'oc.x'}}
        _sem_d5 = {'1': _opt_objs(['CCCC=O', 'CCCCCCCCCCCCCCCC=O', 'c1ccccc1', 'C1CC1'])}
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_d5, concept_map=_cm_d5, section_rules_text=_SR35))
        check('A-DISTRACTOR-near-isomer-floor', _lv('A-DISTRACTOR') == ['FAIL'] and '(f)' in _msg('A-DISTRACTOR'))
        _cm_d6 = {'1': {'correct_option': 1, 'distractor_mechanisms': ['regioisomer', 'stereoisomer_EZ', 'regioisomer'], 'given_smiles': ['CC(C)C(C)(C)Br'],
                        'reagents': ['t-BuOK'], 'class_word': 'alkene', 'subtopic_id': 'oc.x'},
                  '2': {'correct_option': 1, 'distractor_mechanisms': ['sign_error', 'unit_error', 'rounding_error'], 'mechanism_family': 'quantitative'}}
        _sem_d6 = {'1': _opt_objs(['CC(C)=C(C)C', 'C=C(C)C(C)C', 'CCC=C(C)C', 'CCC=CCC'])}
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_d6, concept_map=_cm_d6, section_rules_text=_SR35))
        check('A-DISTRACTOR-near-isomer-set-passes', _lv('A-DISTRACTOR') == ['OK'] and '1 structure option set' in _msg('A-DISTRACTOR'))
    _reset(); gate_distractor([_BI(1, [])], _src35(figural_semantic_objects={}, concept_map={}))
    check('A-DISTRACTOR-dormant', _lv('A-DISTRACTOR') == ['OK'] and 'dormant' in _msg('A-DISTRACTOR'))
    # ---- v2.49 (release 2026.12.08, K1): a re-keyed question's author mechanism record is not checked against the
    # delivered key; the same fixture WITHOUT rekey_refresh fails (c2) exactly as on 27e3eae (regression proof)
    if _rdk35:
        _sem_rk = {'1': _opt_objs(['CC(O)CCC', 'CCC(O)CC', 'CC(=O)CCC', 'CC(O)CC'])}
        _cm_rk = {'1': {'correct_option': 3, 'distractor_mechanisms': ['regioisomer', 'over_reaction', 'under_reaction'],
                        'class_word': 'alkene', 'subtopic_id': 'oc.x'},
                  '2': {'correct_option': 1, 'distractor_mechanisms': ['sign_error', 'unit_error', 'rounding_error'],
                        'mechanism_family': 'quantitative'}}
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_rk, concept_map=_cm_rk))
        _rk_old = (_lv('A-DISTRACTOR'), _msg('A-DISTRACTOR'))
        check('rk_a_distractor_unrekeyed_fails_c2', _rk_old[0] == ['FAIL'] and '(c2)' in _rk_old[1])
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_rk, concept_map=dict(_cm_rk, **{'1': dict(
            _cm_rk['1'], rekey_refresh={'from': 1, 'to': 3, 'fields': ['correct_option']})})))
        _rk_new = _msg('A-DISTRACTOR')
        check('rk_a_distractor_clean', '(c2)' not in _rk_new and '(c)' not in _rk_new and 'record:' not in _rk_new
              and '(a)' in _rk_new)                       # (a) class check still runs (no option is an 'alkene')
        _reset(); gate_distractor(_bl35, _src35(figural_semantic_objects=_sem_rk, concept_map=dict(_cm_rk, **{'1': dict(
            _cm_rk['1'], class_word=None, rekey_refresh={'from': 1, 'to': 3, 'fields': []})})))
        check('rk_a_distractor_ok_names_rekeyed', _lv('A-DISTRACTOR') == ['OK']
              and 'Q1 re-keyed: mechanism checks not applicable' in _msg('A-DISTRACTOR'))
    # ---- v2.49 (K5): A-PAPER-CLEAN is WARN only and never an item finding ----
    class _DocPC:
        def __init__(self, texts):
            self.paragraphs = [type('P', (), {'text': t})() for t in texts]
            self.tables = []
    _src_pc = _src35(registry={'question_index': [{'mock': 1, 'paper_id': 'MOCK:M01', 'difficulty_state': {
        'chain_footer': {'amber': ['Q2: reviewer finding still open after rung 2 — question kept'], 'info': []}}}]})
    _src_pc['_mockN'] = 1
    _reset(); gate_paper_clean(_DocPC(['Q.1 Which product forms?', '1. alpha']), _src_pc)
    check('pc_clean_paper_ok', _lv('A-PAPER-CLEAN') == ['OK'])
    _reset(); gate_paper_clean(_DocPC(['Q.2 reviewer finding still open after rung 2 — question kept', '\u26a0\ufe0f note']), _src_pc)
    check('pc_footer_text_hit', _lv('A-PAPER-CLEAN') == ['WARN'] and 'Q2' in _msg('A-PAPER-CLEAN')
          and not _items('A-PAPER-CLEAN') and 'A-PAPER-CLEAN' not in ITEM_GATE_IDS
          and not _msg('A-PAPER-CLEAN').startswith('AMBER'))
    # ---- A-CONSIST -----------------------------------------------------------------
    if _rdk35:
        _sem_c = {'1': [{'role': 'problem', 'kind': 'REACTION', 'name': 'r', 'canonical': 'c1ccccc1C1SCCCS1>CCCC[Li].CI.Cl[Hg]Cl.O>',
                         'descriptor': {'agents': ['n-BuLi', 'MeI', 'HgCl2', 'H2O']}}],
                  '2': [{'role': 'problem', 'kind': 'STRUCTURE', 'name': 's', 'canonical': 'C/C=C/C(O)/C=C/C', 'descriptor': {}}]}
        _cm_c = {'1': {'stem_agents': ['n-BuLi', 'MeI', 'HgCl2', 'aqueous acetonitrile']},
                 '2': {'figural_ask_type': 'stereoisomer_count'}}
        _reset(); gate_consist(_bl35, _src35(figural_semantic_objects=_sem_c, concept_map=_cm_c))
        check('A-CONSIST-q39-and-q17-fail', _lv('A-CONSIST') == ['FAIL'] and sorted(_items('A-CONSIST')) == ['1', '2'])
        _cm_c2 = {'1': {'stem_agents': ['HgCl2']}, '2': {'figural_ask_type': 'stereoisomer_count', 'pyq_phrase_states_constitution': True}}
        _reset(); gate_consist(_bl35, _src35(figural_semantic_objects=_sem_c, concept_map=_cm_c2))
        check('A-CONSIST-agent-in-figure-and-phrase-exemption-pass', _lv('A-CONSIST') == ['OK'] and 'every stem agent' in _msg('A-CONSIST'))
    _reset(); gate_consist(_bl35, _src35(figural_semantic_objects={}, concept_map={}))
    check('A-CONSIST-dormant', _lv('A-CONSIST') == ['OK'] and 'dormant' in _msg('A-CONSIST'))
    # ---- A-STEREODECL --------------------------------------------------------------
    if _rdk35:
        _sem_s = {'1': [{'role': 'option:2', 'kind': 'STRUCTURE', 'name': 'x', 'canonical': 'C\\C=C/C=C/C', 'descriptor': {}, 'stereo_declared': '2Z,4Z'},
                        {'role': 'option:1', 'kind': 'STRUCTURE', 'name': 'y', 'canonical': 'C/C=C/C=C/C', 'descriptor': {}, 'stereo_declared': '2E,4E'}]}
        _reset(); gate_stereodecl(_src35(figural_semantic_objects=_sem_s))
        check('A-STEREODECL-q32-intent-mismatch', _lv('A-STEREODECL') == ['FAIL'] and _items('A-STEREODECL') == ['1'] and 'declared' in _msg('A-STEREODECL'))
        _sem_s2 = {'1': [{'role': 'option:1', 'kind': 'STRUCTURE', 'name': 'y', 'canonical': 'C/C=C/C=C/C', 'descriptor': {}, 'stereo_declared': '2E,4E'},
                         {'role': 'option:2', 'kind': 'STRUCTURE', 'name': 'z', 'canonical': 'CCO', 'descriptor': {}}]}
        _reset(); gate_stereodecl(_src35(figural_semantic_objects=_sem_s2))
        check('A-STEREODECL-undeclared-is-warn-on-new-paper', _lv('A-STEREODECL') == ['WARN'] and 'no stereo_declared' in _msg('A-STEREODECL'))
        _sem_s3 = {'1': [{'role': 'option:1', 'kind': 'STRUCTURE', 'name': 'y', 'canonical': 'C/C=C/C=C/C', 'descriptor': {}, 'stereo_declared': '2E,4E'}]}
        _reset(); gate_stereodecl(_src35(figural_semantic_objects=_sem_s3))
        check('A-STEREODECL-agree', _lv('A-STEREODECL') == ['OK'] and 'agree' in _msg('A-STEREODECL'))
    _reset(); gate_stereodecl(_src35(figural_semantic_objects={}))
    check('A-STEREODECL-dormant', _lv('A-STEREODECL') == ['OK'] and 'dormant' in _msg('A-STEREODECL'))
    # ---- v2.52 P-A5 (R1.3.1): statement lines are never options -------------------
    global C_OPTION_ROWS_TRAILING
    def _bst(d):
        # Q1: the R1.3 bench Q8 shape — statements (A)-(D), options 1-4; Q2: options a-d with statements 1-4 as the
        # stem points; Q3: a NAT item with statements; Q4: an ordinary text item (no extra labels)
        d.add_paragraph('Q.1  Consider the statements about the product Y.')
        for t in ('(A) Y is aromatic.', '(B) Y has a carbonyl group.', '(C) Treatment of Y with acid gives 1-naphthol.',
                  '(D) Y is chiral.'):
            d.add_paragraph(t)
        for i, t in enumerate(('A and B only', 'B and C only', 'A and C only', 'B and D only'), 1):
            d.add_paragraph(f'{i}.  {t}')
        d.add_paragraph('')
        d.add_paragraph('Q.2  Which of the following select the escape option? Choose none of these if no statement holds.')
        for t in ('1. first point long text here', '2. second point', '3. third point', '4. none of these points'):
            d.add_paragraph(t)
        for l, t in zip('abcd', ('alpha', 'beta', 'gamma', 'delta')):
            d.add_paragraph(f'({l})  {t}')
        d.add_paragraph('')
        d.add_paragraph('Q.3  Compute the value for the statements below.')
        for t in ('(A) x = 1', '(B) y = 2'):
            d.add_paragraph(t)
        d.add_paragraph('')
        _add_q(d, 4, opts=('the much much longer correct key option text', 'b', 'c', 'd'), stem='Pick one.')
    _blst = parse_blocks(Document(_mini_doc(tmp, _bst)))[1]
    _mech3 = ['alternative_pathway', 'stereoisomer_diastereomer', 'alternative_pathway']
    _cmst = {'1': {'distractor_mechanisms': _mech3, 'mechanism_family': 'chemistry', 'correct_option': 3},
             '4': {'correct_option': 1}}
    def _sst(**kw):
        return _src35(concept_map=_cmst, **kw)
    check('P-A5-option-rows-trailing', [t for t, _f, _x in block_option_rows(_blst[0], 4)] == ['1', '2', '3', '4']
          and len(_label_paras(_blst[0])) == 8 and block_option_count(_blst[0], 4) == 4
          and block_option_rows(_blst[3], 4) == _label_paras(_blst[3]) and block_option_rows(_blst[0], 0) == _label_paras(_blst[0]))
    _reset(); gate_distractor(_blst[:1], _sst())
    _pa5_on = [f for f in ITEM_FINDINGS if f['gate'] == 'A-DISTRACTOR']
    _cm2 = dict(_cmst, **{'1': dict(_cmst['1'], distractor_mechanisms=_mech3[:2])})
    _reset(); gate_distractor(_blst[:1], _src35(concept_map=_cm2))
    _pa5_two = _msg('A-DISTRACTOR')
    C_OPTION_ROWS_TRAILING = False
    try:
        _reset(); gate_distractor(_blst[:1], _sst())
        _pa5_off = _msg('A-DISTRACTOR')
    finally:
        C_OPTION_ROWS_TRAILING = True
    check('P-A5-distractor-statement-item', not _pa5_on and '2 mechanisms recorded, 3 required' in _pa5_two
          and '3 mechanisms recorded, 7 required' in _pa5_off)
    # A-ITEMRULE reads the real options: Q4 (ordinary) unchanged, Q1's key index points into the options
    _reset(); gate_itemrule(_blst[3:], _src35(concept_map=_cmst))
    _ir4 = _lv('A-ITEMRULE')
    _cm_lk = {'1': {'correct_option': 2}}
    def _blk(d):
        d.add_paragraph('Q.1  Consider the statements.')
        for t in ('(A) a much longer statement text than any other line here', '(B) b', '(C) c', '(D) d'):
            d.add_paragraph(t)
        for i, t in enumerate(('A only', 'A, B and C together with D', 'C only', 'D only'), 1):
            d.add_paragraph(f'{i}.  {t}')
    _bllk = parse_blocks(Document(_mini_doc(tmp, _blk)))[1]
    _reset(); gate_itemrule(_bllk, _src35(concept_map=_cm_lk))
    _ir_on = _lv('A-ITEMRULE')
    C_OPTION_ROWS_TRAILING = False
    try:
        _reset(); gate_itemrule(_bllk, _src35(concept_map=_cm_lk))
        _ir_off = _lv('A-ITEMRULE')
    finally:
        C_OPTION_ROWS_TRAILING = True
    check('P-A5-itemrule-real-options', _ir4 == ['FAIL'] and _ir_on == ['FAIL'] and _ir_off == ['OK'])
    # A-OPTREF: an escape token only in a stem point (Q2) is not an escape OPTION -> FAIL (OD-4); today it passes
    _s_ref = _src35(rules_txt='')
    _reset(); gate_optref(_blst[1:2], _s_ref)
    _ref_on = _lv('A-OPTREF')
    C_OPTION_ROWS_TRAILING = False
    try:
        _reset(); gate_optref(_blst[1:2], _s_ref)
        _ref_off = _lv('A-OPTREF')
    finally:
        C_OPTION_ROWS_TRAILING = True
    check('P-A5-optref-real-options', _ref_on == ['FAIL'] and _ref_off == ['OK'])
    # A-NAT-NOOPT: '(A)' statements under numeric options are not options; a same-family label still counts
    _s_nat = _src35(nat_present=True, options_by_q={'3': 0})
    _reset(); gate_nat(_blst[2:3], _s_nat)
    _nat_on = _lv('A-NAT-NOOPT')
    _reset(); gate_nat(_blst[2:3], dict(_s_nat, opt_label_fmt='A/B/C/D'))
    _nat_same = _lv('A-NAT-NOOPT')
    C_OPTION_ROWS_TRAILING = False
    try:
        _reset(); gate_nat(_blst[2:3], _s_nat)
        _nat_off = _lv('A-NAT-NOOPT')
    finally:
        C_OPTION_ROWS_TRAILING = True
    check('P-A5-nat-noopt-family', _nat_on == ['OK'] and _nat_same == ['FAIL'] and _nat_off == ['FAIL'])
    # A-OPTDISTINCT text path: a statement equal to an option text no longer reads as a duplicate option
    def _bdup(d):
        d.add_paragraph('Q.1  Which is true?')
        for t in ('(A) alpha', '(B) beta'):
            d.add_paragraph(t)
        for i, t in enumerate(('alpha', 'gamma', 'delta', 'epsilon'), 1):
            d.add_paragraph(f'{i}.  {t}')
    _bldup = parse_blocks(Document(_mini_doc(tmp, _bdup)))[1]
    _reset(); gate_optdistinct(_bldup, _src35(figural_semantic_objects={}))
    _od_on = _lv('A-OPTDISTINCT')
    C_OPTION_ROWS_TRAILING = False
    try:
        _reset(); gate_optdistinct(_bldup, _src35(figural_semantic_objects={}))
        _od_off = _lv('A-OPTDISTINCT')
    finally:
        C_OPTION_ROWS_TRAILING = True
    check('P-A5-optdistinct-text-real-options', _od_on == ['OK'] and _od_off == ['FAIL'])
    # ---- v2.52 C2 / C3 (R1.3.1) ---------------------------------------------------
    global C_ESCALATION_WORDING
    _cm_c2 = {'1': {'quality_status': 'ESCALATED(A-DISTRACTOR)', 'key_votes': {'rule': 'BC1'}}}
    _bs_c2 = {'bv': {'prereview_log': {'1': {'3': [{'try': 1, 'gaps': ['A-DISTRACTOR: Q1 record: 3 recorded, 7 required']},
                                                 {'try': 2, 'gaps': ['A-DISTRACTOR: x']}]}}},
              'bv_history': {'1': {'prereview_log': {'1': {'0': [{'try': 1, 'gaps': ['A-DISTRACTOR: y', 'G-OTHER: z']}]}}}}}
    _seen_c2 = prereview_seen_from_state(_bs_c2)
    def _c2(seen):
        _reset()
        _item('A-DISTRACTOR', '1', 'A-DISTRACTOR: Q1 record', 'VOID_ITEM')
        _fail('A-DISTRACTOR', 'ITEM DEFECT on Q1')
        _lb_reconcile_disclosed(dict({'concept_map': _cm_c2, 'registry': {}}, **({'prereview_seen': seen} if seen else {})))
        return _msg('A-DISTRACTOR')
    _m_seen, _m_none = _c2(_seen_c2), _c2(None)
    C_ESCALATION_WORDING = False
    try:
        _m_off = _c2(_seen_c2)
    finally:
        C_ESCALATION_WORDING = True
    check('C2-escalation-seen-in-prereview', _seen_c2 == {'1': {'A-DISTRACTOR': 3, 'G-OTHER': 1}}
          and 'seen in batch pre-review 3 time(s)' in _m_seen and 'ESCALATED' in _m_seen
          and 'first seen at Final Assembly' in _m_none and 'first seen at Final Assembly' in _m_off)
    _reg_c3 = {'stem_texts': [], 'papers_completed': ['SUBJ:X:01'], 'series_registry': {'papers': ['SUBJ:X:01']}}
    _reset(); gate_dup(_blst, dict(_src35(), registry=_reg_c3, total_questions=4))
    _c3_on = (_lv('A-DUP'), _msg('A-DUP'))
    _reset(); gate_dup(_blst, dict(_src35(), registry=dict(_reg_c3, series_registry={'papers': []}), total_questions=4))
    _c3_gap = _lv('A-DUP')
    check('C3-dedup-by-series-registry', _c3_on[0] == ['OK'] and 'series registry' in _c3_on[1] and _c3_gap == ['WARN'])
    # ---- v2.53 T-9 (R1.3.3): the first paper of a series --------------------------
    global C_ADUP_FIRST_PAPER
    _reset(); gate_dup(_blst, dict(_src35(), registry={'stem_texts': [], 'papers_completed': []}, total_questions=4))
    _t9_first = (_lv('A-DUP'), _msg('A-DUP'))
    _reset(); gate_dup(_blst, dict(_src35(), registry={'stem_texts': [], 'papers_completed': ['MOCK:M9']},
                                   total_questions=4))
    _t9_other = _lv('A-DUP')
    C_ADUP_FIRST_PAPER = False
    try:
        _reset(); gate_dup(_blst, dict(_src35(), registry={'stem_texts': [], 'papers_completed': []}, total_questions=4))
        _t9_off = _lv('A-DUP')
    finally:
        C_ADUP_FIRST_PAPER = True
    check('T9-adup-first-paper-ok', _t9_first[0] == ['OK'] and 'no earlier paper' in _t9_first[1]
          and _t9_other == ['WARN'] and _t9_off == ['WARN'])
    # ---- v2.53 T-6 (R1.3.3): the Layer-1 checklist as engine code -------------------------------------------------
    def _bdoc(d):
        for n, stem_bold, opt_bold in ((1, True, False), (2, False, False), (3, True, True)):
            p = d.add_paragraph(); r = p.add_run(f'Q.{n}  Pick the right one.'); r.bold = stem_bold
            for i, o in enumerate(('Alpha', 'Beta', 'Gamma', 'Delta'), 1):
                q = d.add_paragraph(); rr = q.add_run(f'{i}.  {o}'); rr.bold = (opt_bold and i == 2) or None
            d.add_paragraph('')
    _blb = parse_blocks(Document(_mini_doc(tmp, _bdoc)))[1]
    _sb = _src_stub(tq=3)
    _bold = _l1_bold(_blb, _sb)
    check('T6-bold-catches-stem-and-option', _bold[0] == 'FAIL' and 'Q2 stem not bold' in _bold[1]
          and 'Q3 option bold' in _bold[1] and 'Q1' not in _bold[1])
    check('T6-bold-pass', _l1_bold(_blb[:1], _sb)[0] == 'PASS')
    _res = [('OK', 'A-COUNT', '3 blocks'), ('WARN', 'A-SEQ', 'odd'), ('FAIL', 'A-SECHDR', 'missing header'),
            ('OK', 'A-MSQ-INSTR', 'no multi-mode subtopics in this mock (dormant).'),
            ('OK', 'A-DUP', 'no earlier paper in this series — nothing to deduplicate against.')]
    check('T6-twin-fail-warn-pass-notrun-dormant',
          _l1_twin(_res, ('A-SECHDR',))[0] == 'FAIL' and _l1_twin(_res, ('A-COUNT', 'A-SEQ'))[0] == 'PASS'
          and _l1_twin(_res, ('A-COUNT', 'A-SEQ'))[1].startswith('auditor WARN A-SEQ')
          and _l1_twin([('WARN', 'A-STYLE', 'DORMANT — style profile not supplied')], ('A-STYLE',))[0] == 'DORMANT'
          and _l1_twin(_res, ('A-NOPE',))[0] == 'NOT RUN'
          and _l1_twin(_res, ('A-MSQ-INSTR',))[0] == 'DORMANT' and _l1_twin(_res, ('A-DUP',))[0] == 'PASS')
    _cm6 = {'1': {'subtopic_id': 's1', 'scenario_key': 'k1', 'answer_verified': True,
                  'quality': {'author_counts': {'facets': 1, 'moves': 1, 'principles': 1, 'speed_hack': 0, 'negative': 0}}},
            '2': {'subtopic_id': 's2', 'scenario_key': 'k2', 'answer_verified': True,
                  'quality': {'author_counts': {'facets': 1, 'moves': 1, 'principles': 1, 'speed_hack': 0, 'negative': 0}}}}
    def _s6(**kw):
        _d6 = dict(_src_stub(tq=2), concept_map=json.loads(json.dumps(_cm6)), answers={'1': 1, '2': 3})
        _d6.update(kw)
        return _d6
    _b6 = _bl35
    check('T6-key-fail-and-pass', _l1_key(_b6, _s6())[0] == 'PASS'
          and _l1_key(_b6, dict(_s6(), answers={'1': 1}))[0] == 'FAIL')
    _sd = _s6(); _sd['concept_map']['2']['scenario_key'] = 'K1 '
    check('T6-conceptdup-fail-pass-dormant', _l1_conceptdup(_b6, _sd)[0] == 'FAIL' and _l1_conceptdup(_b6, _s6())[0] == 'PASS'
          and _l1_conceptdup(_b6, dict(_s6(), concept_map={'1': {}, '2': {}}))[0] == 'DORMANT')
    _su = _s6(); _su['concept_map']['1']['answer_verified'] = False
    check('T6-unique-fail-pass', _l1_unique(_b6, _su)[0] == 'FAIL' and _l1_unique(_b6, _s6())[0] == 'PASS')
    _sc = _s6(); del _sc['concept_map']['2']['quality']
    _bnd = dict(_bs_difficulty_labels=['Easy', 'Medium', 'Hard'], _bs_plan_target={'1': 'Hard', '2': 'Medium'})
    check('T6-selfcount-fail-pass-dormant', _l1_selfcount(_b6, dict(_sc, **_bnd))[0] == 'FAIL'
          and _l1_selfcount(_b6, _s6(**_bnd))[0] == 'PASS'
          and _l1_selfcount(_b6, dict(_sc, _bs_difficulty_mode='ladder', **_bnd))[0] == 'DORMANT'
          and _l1_selfcount(_b6, dict(_sc, _bs_difficulty_labels=['A', 'B'], _bs_plan_target={'1': 'A'}))[0] == 'DORMANT'
          and _l1_selfcount(_b6, dict(_sc, _bs_difficulty_labels=['E', 'M', 'H'], _bs_plan_target={'1': 'H'}))[0] == 'PASS'
          and _l1_selfcount(_b6, dict(_sc, _bs_batch_range=(1, 1), **_bnd))[0] == 'PASS')
    _plan = {'1': 's1', '2': 's2'}
    check('T6-alloc-off-plan-fail', _l1_alloc(_b6, _s6(subtopic_by_qnum={'1': 's1', '2': 's9'}))[0] == 'FAIL'
          and _l1_alloc(_b6, _s6(subtopic_by_qnum=_plan), whole=True)[0] == 'PASS'
          and _l1_alloc(_b6, _s6(), results=[('OK', 'A-ALLOC', 'dormant — partial')])[0] == 'DORMANT')
    _sx = _s6(subtopic_by_qnum=_plan); _sx['concept_map']['2']['scenario_key'] = 'k1'
    check('T6-countxunique-rule-b-fail', _l1_countxunique(_b6, _sx, [])[0] == 'FAIL'
          and _l1_countxunique(_b6, _s6(subtopic_by_qnum=_plan), [])[0] == 'PASS')
    _man = lambda **m: _s6(subtopic_by_qnum=_plan, manifest=m)
    check('T6-altgroup', _l1_altgroup(_b6, _man(alternation_groups={'g': ['s1', 's2']}))[0] == 'FAIL'
          and _l1_altgroup(_b6, _man(alternation_groups={'g': ['s1', 's7']}))[0] == 'PASS'
          and _l1_altgroup(_b6, _man())[0] == 'DORMANT')
    check('T6-groupmandate', _l1_groupmandate(_b6, _man(mandatory_groups={'g': {'members': ['s7', 's8'], 'min': 1}}))[0] == 'FAIL'
          and _l1_groupmandate(_b6, _man(mandatory_groups={'g': {'members': ['s1'], 'min': 1}}))[0] == 'PASS'
          and _l1_groupmandate(_b6, _man())[0] == 'DORMANT')
    check('T6-mincount', _l1_mincount(_b6, _man(min_counts={'s1': 2}))[0] == 'FAIL'
          and _l1_mincount(_b6, _man(min_counts={'s1': 1}))[0] == 'PASS' and _l1_mincount(_b6, _man())[0] == 'DORMANT')
    _sf = _s6()
    for q in ('1', '2'):
        _sf['concept_map'][q].update(subtopic_class='CLASS-2', concept_group='cg', stem_format_variant='v1',
                                     distractor_strategy='d1')
    _sf2 = json.loads(json.dumps(_sf, default=list)); _sf2['concept_map']['2']['stem_format_variant'] = 'v2'
    check('T6-formatdup', _l1_formatdup(_b6, _sf)[0] == 'FAIL' and _l1_formatdup(_b6, _sf2)[0] == 'PASS'
          and _l1_formatdup(_b6, _s6())[0] == 'DORMANT')
    _sg = _s6(); _sg['concept_map']['1'].update(figure_files=['a.png'], image_role='stem_only')
    _ok_obj = [{'role': 'problem', 'kind': 'STRUCTURE', 'name': 'ethanol', 'canonical': 'CCO', 'descriptor': {}}]
    check('T6-figsem', _l1_figsem(_b6, _sg)[0] == 'FAIL'
          and _l1_figsem(_b6, dict(_sg, figural_semantic_objects={'1': _ok_obj}))[0] == 'PASS'
          and _l1_figsem(_b6, dict(_sg, figural_semantic_objects={'1': [{'role': 'problem', 'kind': 'STRUCTURE'}]}))[0] == 'FAIL'
          and _l1_figsem(_b6, _s6())[0] == 'DORMANT')
    _sm = _s6(multi_present=True, answers={'1': [1, 2], '2': [1, 2, 3, 4]})
    _sm['concept_map']['1']['answer_cardinality'] = 'multi'; _sm['concept_map']['2']['answer_cardinality'] = 'multi'
    check('T6-msq-set', _l1_msq(_b6, _sm)[0] == 'FAIL' and _l1_msq(_b6, dict(_sm, answers={'1': [1], '2': [2, 4]}))[0] == 'PASS'
          and _l1_msq(_b6, _s6())[0] == 'DORMANT')
    _sn = _s6(nat_present=True, answers={'1': '2.5', '2': 'x'})
    _sn['concept_map']['1']['answer_type'] = 'numerical'; _sn['concept_map']['2']['answer_type'] = 'numerical'
    check('T6-nat-answer', _l1_natanswer(_b6, _sn)[0] == 'FAIL'
          and _l1_natanswer(_b6, dict(_sn, answers={'1': '2.5', '2': '3'}))[0] == 'PASS' and _l1_natanswer(_b6, _s6())[0] == 'DORMANT')
    _rows6 = layer1_checklist(_b6, _s6(subtopic_by_qnum=_plan), results=_res)
    check('T6-checklist-65-in-order-never-raises', len(_rows6) == 65 and [r[1] for r in _rows6] == [g for g, _k, _a in LAYER1_ITEMS]
          and all(r[0] in _L1_STATUS for r in _rows6)
          and dict((g, s) for s, g, _n in _rows6)['G-SECTIONHDR'] == 'FAIL'
          and dict((g, s) for s, g, _n in _rows6)['G-KBAL'] == 'SESSION')
    _bad_rows = layer1_checklist(_b6, dict(_s6(), concept_map='not-a-dict', manifest=7), results=_res)
    check('T6-bad-input-not-run-never-pass', len(_bad_rows) == 65 and all(r[0] in _L1_STATUS for r in _bad_rows))
    def _sepdoc(d, gap_q=None, lab=None):
        for n in (1, 2, 3):
            d.add_paragraph(f'Q.{n}  Pick one.')
            for i, o in enumerate(('Alpha', 'Beta', 'Gamma', 'Delta'), 1):
                d.add_paragraph((lab if (lab and n == 2 and i == 3) else f'{i}.  ') + o)
            if n != gap_q:
                d.add_paragraph('')
    _dg = Document(_mini_doc(tmp, _sepdoc)); _bg = parse_blocks(_dg)[1]
    _dx = Document(_mini_doc(tmp, lambda d: _sepdoc(d, gap_q=2))); _bx = parse_blocks(_dx)[1]
    _dl = Document(_mini_doc(tmp, lambda d: _sepdoc(d, gap_q=3))); _bl = parse_blocks(_dl)[1]
    _s3 = _src_stub(tq=3)
    check('T6-blank-per-question', _l1_blank(_bg, _s3, _dg)[0] == 'PASS' and _l1_blank(_bx, _s3, _dx) == ('FAIL', 'no blank separator after Q2')
          and _l1_blank(_bl, _s3, _dl)[1].endswith('the last question') and _l1_blank(_bg, _s3, None)[0] == 'NOT RUN')
    _ok3 = [('OK', 'A-OPTLABEL', 'labels match format.')]
    _dp = Document(_mini_doc(tmp, lambda d: _sepdoc(d, lab='(3)  '))); _bp = parse_blocks(_dp)[1]
    _d1 = Document(_mini_doc(tmp, lambda d: _sepdoc(d, lab='3. '))); _b1 = parse_blocks(_d1)[1]
    _dc = Document(_mini_doc(tmp, lambda d: _sepdoc(d, lab='3)  '))); _bc6 = parse_blocks(_dc)[1]
    check('T6-optlabel-one-form', _l1_optlabel(_bg, _s3, _ok3)[0] == 'PASS'
          and _l1_optlabel(_bp, _s3, _ok3)[0] == 'FAIL' and 'Q2' in _l1_optlabel(_bp, _s3, _ok3)[1]
          and _l1_optlabel(_b1, _s3, _ok3)[0] == 'FAIL' and _l1_optlabel(_bc6, _s3, _ok3)[0] == 'FAIL'
          and _l1_optlabel(_bg, dict(_s3, opt_label_fmt='(a)/(b)/(c)/(d)'), _ok3)[0] == 'PASS'
          and _l1_optlabel(_bg, _s3, [('FAIL', 'A-OPTLABEL', 'bad label family: Q1')])[0] == 'FAIL')
    # mutation-gate fixtures (audit_mutation): every FAIL branch of the T-6 own checks fires on its own
    _sf3 = dict(_src_stub(tq=2), concept_map={'1': {'figure_files': ['a.png'], 'image_role': 'stem_only'},
                                              '2': {'figure_files': ['b.png'], 'image_role': 'stem_and_options'}},
                figural_semantic_objects={'1': [{'role': 'option:1', 'kind': 'STRUCTURE', 'name': 'm', 'canonical': 'C'}],
                                          '2': [{'role': 'problem', 'kind': 'STRUCTURE', 'name': 'm', 'canonical': 'C'},
                                                {'role': 'option:1', 'kind': 'STRUCTURE', 'name': 'e', 'canonical': 'CC'}]})
    _fs3 = _l1_figsem(_bl35, _sf3)
    check('T6-figsem-roles', _fs3[0] == 'FAIL' and 'Q1 no problem object' in _fs3[1]
          and 'Q2 fewer option objects than options' in _fs3[1])
    _cm3 = {str(q): {'subtopic_class': 'CLASS-2', 'concept_group': 'cg', 'stem_format_variant': 'v1',
                     'distractor_strategy': f'd{q}'} for q in (1, 2, 3)}
    _fd3 = _l1_formatdup(_bg, dict(_s3, concept_map=_cm3))
    check('T6-formatdup-three-one-format', _fd3[0] == 'FAIL' and 'one stem format' in _fd3[1] and 'presentation_key' not in _fd3[1])
    _cmm = {'1': {'answer_cardinality': 'multi'}, '2': {'answer_cardinality': 'multi'}}
    _sm3 = dict(_src_stub(tq=2), concept_map=_cmm, multi_present=True, msq_k_mode='fixed', msq_k=2)
    check('T6-msq-card', _l1_msq(_bl35, dict(_sm3, answers={'1': [1], '2': [1, 2]}), True)[0] == 'FAIL'
          and _l1_msq(_bl35, dict(_sm3, answers={'1': [1, 3], '2': [2, 4]}), True)[0] == 'PASS'
          and _l1_msq(_bl35, dict(_sm3, msq_k_mode='range'), True)[0] == 'DORMANT')
    _cmn = {'1': {'answer_type': 'numerical', 'ca_range': [5, 1]}, '2': {'answer_type': 'numerical', 'ca_range': ['x', 'y']}}
    _cmi = {'1': {'answer_type': 'numerical'}, '2': {'answer_type': 'numerical', 'ca_range': [1, 2, 3]}}
    _ni = _l1_natanswer(_bl35, dict(_src_stub(tq=2), concept_map=_cmi, nat_present=True, nat_answer_type='integer',
                                     answers={'1': '2.5', '2': 3}))
    _nn = _l1_natanswer(_bl35, dict(_src_stub(tq=2), concept_map=_cmi, nat_present=True, answers={'2': 'nan'}))
    check('T6-nat-integer-arity-none', _ni[0] == 'FAIL' and 'not integral' in _ni[1] and 'Q2 ca_range [1, 2, 3]' in _ni[1]
          and 'Q1 no value recorded' in _nn[1] and 'non-numeric' in _nn[1])
    _sm4 = dict(_src_stub(tq=2), multi_present=True, concept_map=_cmm, answers={'1': '1,3', '2': [0, 2]})
    _ms4 = _l1_msq(_bl35, _sm4)
    _da = Document(_mini_doc(tmp, lambda d: (_add_q(d, 1, opts=('Alpha', 'Beta', 'Gamma', 'All of the above')),
                                              _add_q(d, 2))))
    _ba = parse_blocks(_da)[1]
    _sma = dict(_src_stub(tq=2), multi_present=True, concept_map=_cmm, answers={'1': [1, 2], '2': []})
    _ma = _l1_msq(_ba, _sma)
    _mb = _l1_msq(_ba, dict(_sma, msq_allow_aota=True, answers={'1': [1, 2], '2': [1, 2, 3, 4]}))
    check('T6-msq-aota-empty-all', 'Q1 "All of the above"' in _ma[1] and 'Q2 key empty' in _ma[1]
          and 'Q1' not in _mb[1] and 'Q2 every option correct' in _mb[1])
    _nmix = _l1_natanswer(_bl35, dict(_src_stub(tq=2), nat_present=True, answers={'1': '4', '2': 'B'},
                                      concept_map={'1': {'answer_type': 'numerical'}, '2': {'answer_type': 'option'}}))
    _fcg = _l1_formatdup(_bl35, dict(_src_stub(tq=2), concept_map={
        '1': {'subtopic_class': 'CLASS 2', 'subtopic_id': 'a.x', 'stem_format_variant': 'v', 'distractor_strategy': 'd'},
        '2': {'subtopic_class': 'class_2', 'subtopic_id': 'b.y', 'stem_format_variant': 'v', 'distractor_strategy': 'd'}}))
    check('T6-nat-skips-option-qs-and-formatdup-cg-fallback', _nmix == ('PASS', '1 NAT question(s)')
          and _fcg[0] == 'PASS')
    check('T6-msq-string-key-and-range', 'Q1' not in _ms4[1] and 'Q2 key [0, 2] outside 1..4' in _ms4[1])
    _na3 = _l1_natanswer(_bl35, dict(_src_stub(tq=2), concept_map=_cmn, nat_present=True, answers={'1': '2', '2': '3'}))
    check('T6-nat-ca-range', _na3[0] == 'FAIL' and 'Q1 ca_range [5, 1]' in _na3[1] and "Q2 ca_range ['x', 'y']" in _na3[1])
    _rp = os.path.join(tmp, 'l1.txt')
    import io as _io6, contextlib as _cl6
    with _cl6.redirect_stdout(_io6.StringIO()):
        write_layer1_report(_rp, _b6, _s6(subtopic_by_qnum=_plan))
        _none = write_layer1_report(os.path.join(tmp, 'no_such_dir', 'x.txt'), _b6, _s6())
    _txt6 = open(_rp, encoding='utf-8').read()
    check('T6-report-file-and-unwritable-path', _txt6.startswith('LAYER 1 GATE CHECKLIST') and '=== LAYER 2 AUDIT STDOUT ===' in _txt6
          and _txt6.count('] G-') == 65 and _none == [])
    # ---- A-ITEMRULE (G07) ---------------------------------------------------------
    _reset(); gate_itemrule(_bl35, _src35(concept_map={'2': {'correct_option': 1}}))
    check('A-ITEMRULE-q33-longest-key-fail', _lv('A-ITEMRULE') == ['FAIL'] and _items('A-ITEMRULE') == ['2'] and 'LONGEST_KEY' in _msg('A-ITEMRULE'))
    _reset(); gate_itemrule(_bl35, _src35(concept_map={'2': {'correct_option': 1}},
                                          style_profile={'item_rules': {'LONGEST_KEY': {'violation_rate': 0.15, 'measured': True}}}))
    check('A-ITEMRULE-suspended-by-measurement', _lv('A-ITEMRULE') == ['OK'] and 'suspended' in _msg('A-ITEMRULE'))
    _reset(); gate_itemrule(_bl35, _src35(concept_map={'2': {'correct_option': 1}},
                                          style_profile={'item_rules': {'LONGEST_KEY': {'violation_rate': None, 'measured': False}}}))
    check('A-ITEMRULE-never-suspended-by-absence', _lv('A-ITEMRULE') == ['FAIL'])
    _reset(); gate_itemrule(_bl35, _src35(concept_map={'2': {'correct_option': 3}}))
    check('A-ITEMRULE-pass', _lv('A-ITEMRULE') == ['OK'] and 'no longest-key' in _msg('A-ITEMRULE'))
    _reset(); gate_itemrule(_bl35, _src35(concept_map={}))
    check('A-ITEMRULE-dormant-no-key', _lv('A-ITEMRULE') == ['OK'] and 'dormant' in _msg('A-ITEMRULE'))
    # ---- A-SHAPEMIX / A-TEMPLATE ------------------------------------------------------
    _bp35 = {'shape_target_per_paper': {'1': {'product': {'target': 1, 'floor': 1, 'cap': 3}, 'statement': {'target': 1, 'floor': 1, 'cap': 3}}}}
    _reset(); gate_shapemix(_src35(blueprint=_bp35, concept_map={'1': {'shape': 'product'}, '2': {'shape': 'product'}}))
    check('A-SHAPEMIX-statement-below-floor', _lv('A-SHAPEMIX') == ['FAIL'] and 'below floor' in _msg('A-SHAPEMIX'))
    check('A-SHAPEMIX-below-floor-names-donor-item', _items('A-SHAPEMIX') == ['2'])
    _reset(); gate_shapemix(_src35(blueprint=_bp35, concept_map={'1': {'shape': 'product'}, '2': {'shape': 'statement'}}))
    check('A-SHAPEMIX-floors-met', _lv('A-SHAPEMIX') == ['OK'] and 'floors met' in _msg('A-SHAPEMIX'))
    # release review: item findings (a donor item of the over-target shape), '|grammar'
    # suffix normalised, infeasibility DERIVED from the subtopic QUALITY blocks
    # v2.45 (P7): targets sum to the paper's 2 questions (a 1-of-2 vector is now rescaled to 2 — no longer a defect)
    _bp35c = {'shape_target_per_paper': {'1': {'product': {'target': 1, 'floor': 0, 'cap': 1},
                                               'statement': {'target': 1, 'floor': 0, 'cap': 1}}}}
    _reset(); gate_shapemix(_src35(blueprint=_bp35c, concept_map={'1': {'shape': 'product|none'}, '2': {'shape': 'product|arrow'}}))
    check('A-SHAPEMIX-above-cap-names-surplus-item', _lv('A-SHAPEMIX') == ['FAIL'] and 'above cap' in _msg('A-SHAPEMIX') and _items('A-SHAPEMIX') == ['2'])
    # v2.45 (P6 / P7 / P4, T-U8): disclosed -> AMBER with no item; alias spellings count as one shape; a 32-of-40 target
    # vector is judged on the effective (rescaled) targets; the planner's relief (committed shape_infeasible) honoured
    _reset(); gate_shapemix(_src35(blueprint=_bp35c, nf_disclosed={'A-SHAPEMIX': 'x'},
                                   concept_map={'1': {'shape': 'product|none'}, '2': {'shape': 'product|arrow'}}))
    check('v245-A-SHAPEMIX-disclosed-is-amber-with-no-item [v2.44-FAILS]',
          _lv('A-SHAPEMIX') == ['WARN'] and 'AMBER — DISCLOSED' in _msg('A-SHAPEMIX') and _items('A-SHAPEMIX') == [])
    _bp245 = {'shape_target_per_paper': {'1': {'match': {'target': 1, 'floor': 1, 'cap': 2},
                                               'matching': {'target': 1, 'floor': 1, 'cap': 2},
                                               'direct': {'target': 2, 'floor': 1, 'cap': 3}}}}
    _reset(); gate_shapemix(_src35(blueprint=_bp245, concept_map={'1': {'shape': 'match'}, '2': {'shape': 'matching'},
                                                                   '3': {'shape': 'direct'}, '4': {'shape': 'direct'}}))
    check('v245-A-SHAPEMIX-alias-spellings-are-one-shape [v2.44-FAILS]', _lv('A-SHAPEMIX') == ['OK'])
    _bp245b = {'shape_target_per_paper': {'1': {'direct': {'target': 2, 'floor': 1, 'cap': 2},
                                                'two_part': {'target': 1, 'floor': 1, 'cap': 1}}}}
    _cm245b = {str(i): {'shape': 'direct' if i <= 4 else 'two_part'} for i in range(1, 7)}
    _reset(); gate_shapemix(_src35(blueprint=_bp245b, concept_map=_cm245b))
    check('v245-A-SHAPEMIX-targets-rescaled-to-N [v2.44-FAILS]', _lv('A-SHAPEMIX') == ['OK'])
    _rules35 = ('--- Subtopic: X ---\nsubtopic_id: oc.x\nQUALITY (v2.59):\n  n: 30\n  shape_shares: {"product|none": 1.0}\n  papers_measured: 3\n')
    _reset(); gate_shapemix(_src35(blueprint=_bp35, rules_txt=_rules35,
                                   concept_map={'1': {'shape': 'product', 'subtopic_id': 'oc.x'}, '2': {'shape': 'product', 'subtopic_id': 'oc.x'}}))
    check('A-SHAPEMIX-infeasible-shape-derived-not-defect', _lv('A-SHAPEMIX') == ['OK'] and 'infeasible' in _msg('A-SHAPEMIX') and 'statement' in _msg('A-SHAPEMIX'))
    # M5/M9 (handshake review): 'other' is never a planned shape; the planner's own
    # infeasible record on the registry entry is honoured
    _bp35o = {'shape_target_per_paper': {'1': {'product': {'target': 1, 'floor': 1, 'cap': 3}, 'other': {'target': 1, 'floor': 1, 'cap': 3}}}}
    _reset(); gate_shapemix(_src35(blueprint=_bp35o, concept_map={'1': {'shape': 'product'}, '2': {'shape': 'statement'}}))
    check('A-SHAPEMIX-other-ignored', _lv('A-SHAPEMIX') == ['OK'])
    _src_inf = _src35(blueprint=_bp35, concept_map={'1': {'shape': 'product'}, '2': {'shape': 'product'}})
    _src_inf['registry'] = {'question_index': [dict(_QQ_ENTRY, shape_infeasible=['statement'])]}
    _reset(); gate_shapemix(_src_inf)
    check('A-SHAPEMIX-planner-infeasible-record-honoured', _lv('A-SHAPEMIX') == ['OK'] and 'infeasible' in _msg('A-SHAPEMIX'))
    _reset(); gate_shapemix(_src35(blueprint=_bp35, concept_map={'1': {'subtopic_id': 'oc.x'}, '2': {'subtopic_id': 'oc.x'}}))
    check('A-SHAPEMIX-no-movable-item-is-warn', _lv('A-SHAPEMIX') == ['WARN'] and 'no movable item' in _msg('A-SHAPEMIX') and _items('A-SHAPEMIX') == [])
    _reset(); gate_shapemix(_src35(blueprint={}, concept_map={'1': {'shape': 'product'}}))
    check('A-SHAPEMIX-dormant-no-target', _lv('A-SHAPEMIX') == ['OK'] and 'DORMANT' in _msg('A-SHAPEMIX'))
    _fp35 = 'product_prediction|mcq|none|none'
    _cmt = {str(i): {'subtopic_id': 'oc.x', 'fingerprint': _fp35} for i in range(1, 6)}
    # 2026.11.04: the subtopic's measured caps must be FEASIBLE for the fixture to be a real
    # over-cap (a second measured fingerprint gives the unit room for its 5 items)
    _reset(); gate_template(_src35(section_rules_text=_SR35.replace('"product_prediction|none": 1.0', '"product_prediction|none": 0.1')
                                   .replace('{"product_prediction|mcq|none|none": 2}', '{"other|mcq|none|none": 4, "product_prediction|mcq|none|none": 2}'),
                                   concept_map=_cmt, total_questions=5))
    check('A-TEMPLATE-over-cap', _lv('A-TEMPLATE') == ['FAIL'] and 'x5' in _msg('A-TEMPLATE'))
    check('A-TEMPLATE-over-cap-names-surplus-items', len(_items('A-TEMPLATE')) >= 1 and '5' in _items('A-TEMPLATE'))
    _prof_c = {'papers': {'p1': {'questions': {'1': {'concept': 'eas'}, '2': {'concept': 'x'}, '3': {'concept': 'y'}}}}}
    _reset(); gate_template(_src35(section_rules_text=_SR35, total_questions=3, profile=_prof_c,
                                   concept_map={str(i): {'subtopic_id': 'oc.x', 'fingerprint': f'fp{i}', 'concept': 'eas'} for i in range(1, 4)}))
    check('A-TEMPLATE-concept-over-measured-cap-names-items', _lv('A-TEMPLATE') == ['FAIL'] and 'concept eas x3' in _msg('A-TEMPLATE') and _items('A-TEMPLATE') == ['2', '3'])
    _reset(); gate_template(_src35(section_rules_text=_SR35, total_questions=3,
                                   concept_map={str(i): {'subtopic_id': 'oc.x', 'fingerprint': f'fp{i}', 'concept': 'eas'} for i in range(1, 4)}))
    check('A-TEMPLATE-concept-cap-dormant-without-profile', _lv('A-TEMPLATE') == ['OK'])
    _prof_30 = {'papers': {'p1': {'questions': dict({'1': {'concept': 'eas'}}, **{str(i): {} for i in range(2, 31)})}}}
    check('QQ-concept-caps-keep-2026.11.03-rounding', _qq_concept_caps({'profile': _prof_30}, 40) == {'eas': 1})
    check('QQ-concept-caps-measured', _qq_concept_caps({'profile': _prof_c}, 3) == {'eas': 1, 'x': 1, 'y': 1} and _qq_concept_caps({'profile': {}}, 3) == {}
          and _qq_concept_caps({'profile': {'papers': {'p': 'junk'}}}, 3) == {})
    _reset(); gate_template(_src35(section_rules_text=_SR35, concept_map={'1': {'subtopic_id': 'oc.x', 'fingerprint': _fp35}}, total_questions=1))
    check('A-TEMPLATE-within-cap', _lv('A-TEMPLATE') == ['OK'])
    _reset(); gate_template(_src35(concept_map={'1': {}}))
    check('A-TEMPLATE-dormant', _lv('A-TEMPLATE') == ['OK'] and 'DORMANT' in _msg('A-TEMPLATE'))
    # ---- GAP-2026-11-04 (U1-U4, U6, B5, B8): the incident of 2026-11-04 — SSC GD Tier 1,
    # TestCreate P2, 50 reasoning MCQs, section_rules WITHOUT QUALITY blocks: the default cap
    # of 2 stamped 35 items UNRESOLVED. Every fixture below FAILS on release 2026.11.03.
    _gd_mix = [('other', 24), ('next_in_series', 12), ('analogy', 4), ('odd_one_out', 3), ('count', 2),
               ('embedded_figure', 2), ('paper_folding', 2), ('mirror_water_image', 1)]
    _cm_gd, _qn = {}, 0
    for _ask, _k in _gd_mix:
        for _ in range(_k):
            _qn += 1
            _cm_gd[str(_qn)] = {'subtopic_id': 'gir.' + _ask, 'fingerprint': f'{_ask}|mcq|none|none'}
    _SR_LEGACY = '--- Subtopic: A ---\nsubtopic_id: gir.other\nstem_word_count: min=6 max=20 typical=10\n'
    _reset(); gate_template(_src35(section_rules_text=_SR_LEGACY, concept_map=_cm_gd, total_questions=50))
    check('A-TEMPLATE-dormant-without-quality-block-ssc-gd-incident', _lv('A-TEMPLATE') == ['OK'] and 'DORMANT' in _msg('A-TEMPLATE')
          and _items('A-TEMPLATE') == [])
    _e_st = dict(_QQ_ENTRY, quality_readiness={'controls': {'G-TEMPLATE': {'status': 'STALE', 'reason': 'section_rules.md lacks fingerprint_max_per_paper'}},
                                              'degraded': ['G-TEMPLATE']})
    _src_st = _src35(section_rules_text=_SR35.replace('{"product_prediction|mcq|none|none": 2}', '{"other|mcq|none|none": 4, "product_prediction|mcq|none|none": 2}'),
                     concept_map=_cmt, total_questions=5)
    _src_st['registry'] = {'question_index': [_e_st]}
    _reset(); gate_template(_src_st)
    check('A-TEMPLATE-dormant-by-readiness-stale', _lv('A-TEMPLATE') == ['OK'] and 'DORMANT' in _msg('A-TEMPLATE')
          and 'G-TEMPLATE STALE' in _msg('A-TEMPLATE') and _items('A-TEMPLATE') == [])
    _SR_U2 = _SR35.replace('{"product_prediction|mcq|none|none": 2}', '{"product_prediction|mcq|none|none": 1, "other|mcq|none|none": 6}')
    _cm_u2 = {str(i): {'subtopic_id': 'oc.x', 'fingerprint': 'never_seen|mcq|none|none'} for i in range(1, 6)}
    _cm_u2['6'] = {'subtopic_id': 'oc.x', 'fingerprint': _fp35}
    _reset(); gate_template(_src35(section_rules_text=_SR_U2, concept_map=_cm_u2, total_questions=6))
    check('A-TEMPLATE-unseen-fingerprint-not-capped', _lv('A-TEMPLATE') == ['OK'] and 'unmeasured' in _msg('A-TEMPLATE') and _items('A-TEMPLATE') == [])
    _SR_U3 = ('--- Subtopic: S1 ---\nsubtopic_id: r.num\nQUALITY (v2.59):\n  n: 6\n  shape_shares: {"next_in_series|none": 0.2}\n'
                            '  fingerprint_max_per_paper: {"next_in_series|mcq|none|none": 1, "other|mcq|none|none": 2}\n  papers_measured: 3\n\n'
              '--- Subtopic: S2 ---\nsubtopic_id: r.let\nQUALITY (v2.59):\n  n: 6\n  shape_shares: {"next_in_series|none": 0.2}\n'
              '  fingerprint_max_per_paper: {"next_in_series|mcq|none|none": 1, "other|mcq|none|none": 2}\n  papers_measured: 3\n')
    _fpn = 'next_in_series|mcq|none|none'
    _fpo = 'other|mcq|none|none'
    # each subtopic within its own cap (1 series item of 2) — paper-wide the series
    # fingerprint appears twice, which the 2026.11.03 paper-wide count failed
    _cm_a = {'1': {'subtopic_id': 'r.num', 'fingerprint': _fpn}, '2': {'subtopic_id': 'r.num', 'fingerprint': _fpo},
             '3': {'subtopic_id': 'r.let', 'fingerprint': _fpn}, '4': {'subtopic_id': 'r.let', 'fingerprint': _fpo}}
    _reset(); gate_template(_src35(section_rules_text=_SR_U3, concept_map=_cm_a, total_questions=4))
    check('A-TEMPLATE-counted-per-subtopic', _lv('A-TEMPLATE') == ['OK'] and _items('A-TEMPLATE') == [])
    # r.num: 3 series items of 4 (cap 1 x 4/2 = 2) -> over; r.let: 1 series item -> within
    _cm_b = {'1': {'subtopic_id': 'r.num', 'fingerprint': _fpn}, '2': {'subtopic_id': 'r.num', 'fingerprint': _fpn},
             '3': {'subtopic_id': 'r.num', 'fingerprint': _fpn}, '4': {'subtopic_id': 'r.num', 'fingerprint': _fpo},
             '5': {'subtopic_id': 'r.let', 'fingerprint': _fpn}}
    _cm_b2 = {'5': _cm_b['1'], '4': _cm_b['2'], '3': _cm_b['3'], '2': _cm_b['4'], '1': _cm_b['5']}
    _reset(); gate_template(_src35(section_rules_text=_SR_U3, concept_map=_cm_b, total_questions=5)); _r1 = (_lv('A-TEMPLATE'), _msg('A-TEMPLATE'))
    _reset(); gate_template(_src35(section_rules_text=_SR_U3, concept_map=_cm_b2, total_questions=5)); _r2 = (_lv('A-TEMPLATE'), _msg('A-TEMPLATE'))
    check('A-TEMPLATE-per-subtopic-order-independent', _r1 == _r2 and _r1[0] == ['FAIL'] and 'in r.num' in _r1[1])
    _SR_U4 = ('--- Subtopic: S1 ---\nsubtopic_id: r.num\nQUALITY (v2.59):\n  shape_shares: {}\n'
              '  fingerprint_max_per_paper: {"next_in_series|mcq|none|none": 1}\n  papers_measured: 3\n')
    _reset(); gate_template(_src35(section_rules_text=_SR_U4, total_questions=5,
                                   concept_map={str(i): {'subtopic_id': 'r.num', 'fingerprint': _fpn} for i in range(1, 6)}))
    check('A-TEMPLATE-infeasible-never-fail', _lv('A-TEMPLATE') == ['OK'] and 'INFEASIBLE' in _msg('A-TEMPLATE') and _items('A-TEMPLATE') == []
          and 'lacks fingerprint_max_per_paper' not in _msg('A-TEMPLATE'))
    # release review: an item on an UNMEASURED fingerprint never makes a measured over-cap
    # "infeasible" (caps a:1, b:1 per 2 items; 4 x a + 1 unmeasured -> a over its cap)
    _SR_F = ('--- Subtopic: S1 ---\nsubtopic_id: r.num\nQUALITY (v2.59):\n  n: 6\n  shape_shares: {}\n'
             '  fingerprint_max_per_paper: {"a|mcq|none|none": 1, "b|mcq|none|none": 1}\n  papers_measured: 3\n')
    _cm_f = {str(i): {'subtopic_id': 'r.num', 'fingerprint': 'a|mcq|none|none'} for i in range(1, 5)}
    _cm_f['5'] = {'subtopic_id': 'r.num', 'fingerprint': 'zz|mcq|none|none'}
    _reset(); gate_template(_src35(section_rules_text=_SR_F, concept_map=_cm_f, total_questions=5))
    check('A-TEMPLATE-unmeasured-item-never-hides-measured-overcap', _lv('A-TEMPLATE') == ['FAIL'] and 'a|mcq|none|none in r.num x4' in _msg('A-TEMPLATE'))
    # B8 — an author-recorded R4 rung alone never exempts an item; the S13-2F terminal stamp does
    _cm_b8 = {k: dict(v) for k, v in _cm_b.items()}
    _cm_b8['3']['ladder'] = {'rung': 'R4'}
    _reset(); gate_template(_src35(section_rules_text=_SR_U3, concept_map=_cm_b8, total_questions=5))
    check('A-TEMPLATE-author-rung-not-exempt', _lv('A-TEMPLATE') == ['FAIL'])
    _cm_b8['3']['ladder'] = {'rung': 'R4', 'terminal_sweep': 3}
    _reset(); gate_template(_src35(section_rules_text=_SR_U3, concept_map=_cm_b8, total_questions=5))
    check('A-TEMPLATE-engine-terminal-stamp-exempt', _lv('A-TEMPLATE') == ['OK'])
    # U6 — a v5.90 paper (items carry fingerprints) audited PER BATCH (no registry entry yet)
    # reports FAIL, the same level the pre-commit sweep will — never AMBER-then-FAIL
    _src_u6 = _src35(section_rules_text=_SR_U3, concept_map=_cm_b, total_questions=5)
    _src_u6['registry'] = {'question_index': []}
    _reset(); gate_template(_src_u6)
    check('QQ-level-stable-batch-vs-precommit', _lv('A-TEMPLATE') == ['FAIL'] and 'AMBER' not in _msg('A-TEMPLATE'))
    _src_u6b = dict(_src_u6, concept_map={k: {kk: vv for kk, vv in v.items() if kk != 'fingerprint'} for k, v in _cm_b.items()})
    check('QQ-pre-2026.11.03-paper-still-amber', _paper_is_qq(_src_u6b) is False and _paper_is_qq(_src_u6) is True)
    # B5 — the readiness rule is A-TEMPLATE-only: a STALE input never silences another gate
    _e_sl = dict(_QQ_ENTRY, quality_readiness={'controls': {'G-STEMLEAK': {'status': 'STALE', 'reason': 'x'}}, 'degraded': ['G-STEMLEAK']})
    _src_sl = _src35(section_rules_text=_SR35, concept_map=_cm35); _src_sl['registry'] = {'question_index': [_e_sl]}
    _reset(); gate_stemleak(_bl35, _src_sl)
    check('QQ-readiness-never-silences-a-working-gate', _lv('A-STEMLEAK') == ['FAIL'] and sorted(_items('A-STEMLEAK')) == ['1', '2'])
    # release review 2026-11-04: (1) a PER-BATCH audit (no registry entry) never FAILs A-REVIEW /
    # A-QUALITYSTATUS on a v5.90 paper; (2) G-TEMPLATE STALE leaves the measured CONCEPT caps
    # running; (3) A-ITEMRULE is never readiness-dormant (OD-7: suspended only by a measured rate)
    _src_pb = _src35(concept_map={'1': {'fingerprint': 'a|mcq|none|none'}, '2': {'fingerprint': 'b|mcq|none|none'}})
    _src_pb['registry'] = {'question_index': []}
    class _A35f:
        phase = 'final'
    _reset(); gate_review(_src_pb, _A35f()); gate_qualitystatus(_src_pb, _A35f())
    check('QQ-per-batch-review-and-status-dormant', _lv('A-REVIEW') == ['OK'] and _lv('A-QUALITYSTATUS') == ['OK']
          and 'per-batch' in _msg('A-REVIEW') and 'per-batch' in _msg('A-QUALITYSTATUS'))
    _src_cc = _src35(section_rules_text=_SR35, total_questions=3, profile=_prof_c,
                     concept_map={str(i): {'subtopic_id': 'oc.x', 'fingerprint': f'fp{i}', 'concept': 'eas'} for i in range(1, 4)})
    _src_cc['registry'] = {'question_index': [_e_st]}
    _reset(); gate_template(_src_cc)
    check('A-TEMPLATE-stale-readiness-keeps-concept-caps', _lv('A-TEMPLATE') == ['FAIL'] and 'concept eas x3' in _msg('A-TEMPLATE'))
    _e_it = dict(_QQ_ENTRY, quality_readiness={'controls': {'G-ITEM': {'status': 'MISSING', 'reason': 'x'}}, 'degraded': ['G-ITEM']})
    _src_it = _src35(concept_map={'2': {'correct_option': 1}}); _src_it['registry'] = {'question_index': [_e_it]}
    _reset(); gate_itemrule(_bl35, _src_it)
    check('A-ITEMRULE-never-readiness-dormant', _lv('A-ITEMRULE') == ['FAIL'])
    check('QQ-readiness-reader-lanes', _qq_readiness({'quality_readiness': {'controls': {}}}) == {'controls': {}}
          and _qq_readiness({'registry': {'question_index': []}}) is None)
    # ---- A-REVIEW / A-QUALITYSTATUS / A-READINESS / A-PYQBENCH -------------------------
    class _A35:
        phase = 'final'
    _reset(); gate_review(_src35(concept_map={'1': {'review': {'key_agrees': True}}, '2': {}}), _A35())
    check('A-REVIEW-missing-record-fail', _lv('A-REVIEW') == ['FAIL'] and 'NO independent-review' in _msg('A-REVIEW'))
    check('A-REVIEW-message-has-no-user-step', 'fresh chat' not in _msg('A-REVIEW') and 'MockReview' not in _msg('A-REVIEW')
          and '--resume' not in _msg('A-REVIEW') and 'HS:INFRA' in _msg('A-REVIEW'))
    _reset(); gate_review(_src35(concept_map={'1': {'review': {'status': 'NOT_RUN', 'reason': 'sub-agent timed out twice'}},
                                              '2': {'review': {'key_agrees': True}}}), _A35())
    check('A-REVIEW-not-run-is-warn', _lv('A-REVIEW') == ['WARN'] and 'timed out' in _msg('A-REVIEW') and _items('A-REVIEW') == [])
    _reset(); gate_review(_src35(concept_map={'1': {'review': {'key_agrees': False, 'reason': 'key is 3'}}, '2': {'review': {'key_agrees': True}}}), _A35())
    check('A-REVIEW-disagreement-is-item-defect', _lv('A-REVIEW') == ['FAIL'] and _items('A-REVIEW') == ['1'])
    _reset(); gate_review(_src35(concept_map={'1': {'review': {'key_agrees': True}}, '2': {'review': {'key_agrees': True}}}), _A35())
    check('A-REVIEW-all-agreed', _lv('A-REVIEW') == ['OK'])
    # release review: the effective map overlays the REGISTRY record (S13-4c runs with
    # --dossier/--registry only) — review / quality_status committed by final_assembly
    # are read even when the sidecar is absent; a sidecar field wins over the registry
    _QQ_ENTRY_V = dict(_QQ_ENTRY, questions=[{'q': 1, 'review': {'key_agrees': True}, 'quality_status': 'CERTIFIED'},
                                             {'q': 2, 'review': {'key_agrees': True}, 'quality_status': 'CERTIFIED'}])
    _src_ov = _src35(concept_map={}); _src_ov['registry'] = {'question_index': [_QQ_ENTRY_V]}
    _reset(); gate_review(_src_ov, _A35()); gate_qualitystatus(_src_ov, _A35())
    check('QQ-overlay-registry-fields-read-without-sidecar', _lv('A-REVIEW') == ['OK'] and _lv('A-QUALITYSTATUS') == ['OK'])
    _src_ov2 = _src35(concept_map={'1': {'review': {'key_agrees': False, 'reason': 'x'}}}); _src_ov2['registry'] = {'question_index': [_QQ_ENTRY_V]}
    check('QQ-overlay-sidecar-wins', _qq_cm(_src_ov2)['1']['review']['key_agrees'] is False and _qq_cm(_src_ov2)['2']['review']['key_agrees'] is True)
    _reset(); gate_review(_src35(concept_map={'1': {'review': {'key_agrees': True, 'selectivity_basis': 'contested: trivia'}}, '2': {'review': {'key_agrees': True}}}), _A35())
    check('A-REVIEW-contested-prefix-is-defect', _items('A-REVIEW') == ['1'])
    class _A35p:
        phase = 'precommit'
    _reset(); gate_review(_src35(concept_map={'1': {}}), _A35p())
    check('A-REVIEW-dormant-precommit', _lv('A-REVIEW') == ['OK'] and 'pre-commit' in _msg('A-REVIEW'))
    _reset(); gate_qualitystatus(_src35(concept_map={'1': {'quality_status': 'CERTIFIED'}, '2': {'quality_status': 'UNRESOLVED(A-OPTDISTINCT)'}}), _A35())
    check('A-QUALITYSTATUS-not-certified-lists-items', _lv('A-QUALITYSTATUS') == ['WARN'] and 'NOT CERTIFIED' in _msg('A-QUALITYSTATUS')
          and UNCERTIFIED_ITEMS == {'2'})
    _reset(); gate_qualitystatus(_src35(concept_map={'1': {'quality_status': 'CERTIFIED'}, '2': {}}), _A35())
    check('A-QUALITYSTATUS-missing-stamp-fail', _lv('A-QUALITYSTATUS') == ['FAIL'])
    _reset(); gate_qualitystatus(_src35(concept_map={'1': {'quality_status': 'CERTIFIED'}, '2': {'quality_status': 'CERTIFIED'}}), _A35())
    check('A-QUALITYSTATUS-all-certified', _lv('A-QUALITYSTATUS') == ['OK'] and UNCERTIFIED_ITEMS == set())
    # release review: on the PRE-COMMIT sweep the stamps are legitimately absent (written
    # with the certificate) — never a FAIL there; UNRESOLVED stamps are still listed
    _reset(); gate_qualitystatus(_src35(concept_map={'1': {}, '2': {}}), _A35p())
    check('A-QUALITYSTATUS-precommit-unstamped-ok', _lv('A-QUALITYSTATUS') == ['OK'] and 'await their stamp' in _msg('A-QUALITYSTATUS'))
    _reset(); gate_qualitystatus(_src35(concept_map={'1': {}, '2': {'quality_status': 'UNRESOLVED(A-STEMLEAK)'}}), _A35p())
    check('A-QUALITYSTATUS-precommit-unresolved-listed', _lv('A-QUALITYSTATUS') == ['WARN'] and UNCERTIFIED_ITEMS == {'2'})
    # release review: a FAIL whose item findings sit only on UNRESOLVED items is a recorded
    # verdict (OD-9) — reconciled to WARN; a FAIL with an open item stays a FAIL
    _reset(); UNCERTIFIED_ITEMS.clear(); UNCERTIFIED_ITEMS.add('2')
    _fail('A-STEMLEAK', 'x'); _item('A-STEMLEAK', 2, 'A-STEMLEAK: y', 'VOID_ITEM')
    _fail('A-CONSIST', 'z'); _item('A-CONSIST', 1, 'A-CONSIST: w', 'VOID_ITEM'); _item('A-CONSIST', 2, 'A-CONSIST: w', 'VOID_ITEM')
    _fail('A-OPTN', 'not a quality gate')
    _qq_reconcile_unresolved('final')
    check('QQ-reconcile-unresolved-only-fail-to-warn', _lv('A-STEMLEAK') == ['WARN'] and 'UNRESOLVED (OD-9' in _msg('A-STEMLEAK')
          and _lv('A-CONSIST') == ['FAIL'] and _lv('A-OPTN') == ['FAIL'])
    UNCERTIFIED_ITEMS.clear()
    _reset(); gate_readiness(_src35())
    check('A-READINESS-degraded-list-printed', _lv('A-READINESS') == ['WARN'] and 'G-STYLE' in _msg('A-READINESS'))
    _reset(); gate_readiness(_src35(registry={'question_index': [dict(_QQ_ENTRY, quality_readiness={'degraded': []})]}))
    check('A-READINESS-all-active', _lv('A-READINESS') == ['OK'] and 'ACTIVE' in _msg('A-READINESS'))
    _reset(); gate_pyqbench(_src35(blueprint={'difficulty_schedule': [{'mock': 1, 'simple': 0, 'medium': 0, 'hard': 2}]},
                                   concept_map={'1': {'shape': 'product'}}))
    check('A-PYQBENCH-info-card', _lv('A-PYQBENCH') == ['OK'] and 'PYQ BENCH CARD' in _msg('A-PYQBENCH') and 'difficulty Hard' in _msg('A-PYQBENCH'))
    # ---- certificate with uncertified items (OD-9) --------------------------------------
    _reset()
    UNCERTIFIED_ITEMS.update({'2'})
    _item('A-OPTDISTINCT', '2', 'x', 'VOID_ITEM')
    _fail('A-OPTDISTINCT', 'ITEM DEFECT on Q2')
    class _A35c:
        docx = _p35
        item_findings = None
        write_certificate = os.path.join(tmp, 'cert35.json')
        phase = 'precommit'
    _wrote = write_item_outputs(_A35c())
    _cert35 = json.load(open(_A35c.write_certificate, encoding='utf-8'))
    check('certificate-written-NOT-CERTIFIED-with-uncertified-items',
          _wrote is True and _cert35['uncertified_items'] == ['2'] and _cert35['certified'] is False
          and _cert35['schema'] == 3 and _cert35['findings'] == 1
          and _cert35['accepted_findings'] == [{'q': '2', 'gate': 'A-OPTDISTINCT', 'disposition': 'uncertified'}]
          and _cert35['auditor'] == AUDITOR_ID and _cert35['escalated_items'] == [])
    _reset()
    _item('A-OPTDISTINCT', '1', 'x', 'VOID_ITEM')
    check('certificate-not-written-with-open-item-finding', write_item_outputs(_A35c()) is False)
    _reset()
    class _A35g:
        docx = _p35
        certificate = _A35c.write_certificate
    gate_cert({}, _A35g())
    check('A-CERT-accepts-NOT-CERTIFIED-paper-as-warn', _lv('A-CERT') == ['WARN'] and 'NOT CERTIFIED' in _msg('A-CERT'))
    _reset()

    # ════════════════════════════════════════════════════════════════════════
    # v2.44 — GAP-2026-11-17-CERT-DISCLOSED-CONTRACT (LAW-CERT-1). The reader accepts EVERY certificate the writer
    # can produce, and rejects every self-contradicting one. CERTGAP-16 is a writer->reader property test.
    # ════════════════════════════════════════════════════════════════════════
    _cdx = _p35; _sha44 = _sha256_file(_cdx); _cpx = os.path.join(tmp, 'cert_gap44.json')
    def _cg(cert, late=None):
        _reset(); json.dump(cert, open(_cpx, 'w')); _s44 = {}
        _ns44 = argparse.Namespace(docx=_cdx, certificate=_cpx)
        gate_cert(_s44, _ns44)
        for _q44, _g44 in (late or []):
            _item(_g44, _q44, 'x', 'VOID_ITEM')
        gate_cert_late(_s44, _ns44)
        return [l for l, c, m in RESULTS if c == 'A-CERT'], ' '.join(m for l, c, m in RESULTS if c == 'A-CERT')
    _b44 = {'schema': 2, 'docx_sha256': _sha44, 'amber_notes': []}
    _inc44 = dict(_b44, findings=6, uncertified_items=[], disclosed_items=['3', '10', '21', '23', '27', '33'],
                  certified=True, auditor='audit_canonical v2.36', phase='precommit', gate_ids=list(ITEM_GATE_IDS))
    _r44 = _cg(_inc44)
    check('CERTGAP-1 the incident certificate (schema 2, 6 findings on 6 disclosed items) -> OK, certified with disclosures',
          _r44[0] == ['OK'] and 'WITH DISCLOSURES' in _r44[1] and 'unresolved' not in _r44[1])
    check('CERTGAP-2 disclosed-only + the same findings again at S13-4c -> OK',
          _cg(dict(_b44, findings=1, uncertified_items=[], disclosed_items=['3'], certified=True), late=[('3', 'A-DISTRACTOR')])[0] == ['OK'])
    check('CERTGAP-3 disclosed + a finding on an item NOT accepted -> FAIL (determinism), ONE A-CERT line',
          _cg(dict(_b44, findings=1, uncertified_items=[], disclosed_items=['3'], certified=True), late=[('4', 'A-CONSIST')])[0] == ['FAIL'])
    check('CERTGAP-4 uncertified + disclosed -> WARN NOT CERTIFIED',
          _cg(dict(_b44, findings=2, uncertified_items=['2'], disclosed_items=['3'], certified=False))[0] == ['WARN'])
    check('CERTGAP-5 findings > 0 and no item listed -> FAIL contract',
          'contract violated' in _cg(dict(_b44, findings=2, uncertified_items=[], disclosed_items=[], certified=True))[1])
    check('CERTGAP-6 certified flag contradicts uncertified_items (the hand workaround) -> FAIL contract',
          _cg(dict(_b44, findings=6, uncertified_items=['3', '10'], disclosed_items=[], certified=True))[0] == ['FAIL'])
    check('CERTGAP-7 legacy schema 2 without disclosed_items, clean -> OK',
          _cg(dict(_b44, findings=0, uncertified_items=[], certified=True))[0] == ['OK'])
    check('CERTGAP-8 findings missing / non-integer / negative / bool / numeric string -> FAIL contract',
          all(_cg(dict(_b44, uncertified_items=[], **_k))[0] == ['FAIL'] for _k in
              ({}, {'findings': 'x'}, {'findings': -1}, {'findings': True}, {'findings': '6'}, {'findings': 1.5})))
    check('CERTGAP-9 an item on both lists counts as UNCERTIFIED -> WARN',
          _cg(dict(_b44, findings=1, uncertified_items=['2'], disclosed_items=['2'], certified=False))[0] == ['WARN'])
    check('CERTGAP-10 fewer findings than disclosed items -> FAIL contract',
          _cg(dict(_b44, findings=1, uncertified_items=[], disclosed_items=['3', '4'], certified=True))[0] == ['FAIL'])
    check('CERTGAP-11 unknown schema (1, 4, missing) -> FAIL contract',
          all(_cg(dict(_b44, findings=0, **_k))[0] == ['FAIL'] for _k in ({'schema': 1}, {'schema': 4}, {'schema': None})))
    _row3 = [{'q': '3', 'gate': 'A-DISTRACTOR', 'disposition': 'escalated'}]
    check('CERTGAP-12 schema 3 accepted_findings consistent -> OK; row count off -> FAIL',
          _cg(dict(_b44, schema=3, findings=1, uncertified_items=[], disclosed_items=['3'], escalated_items=['3'],
                   certified=True, accepted_findings=_row3))[0] == ['OK']
          and _cg(dict(_b44, schema=3, findings=2, uncertified_items=[], disclosed_items=['3'], escalated_items=['3'],
                       certified=True, accepted_findings=_row3))[0] == ['FAIL'])
    _r13 = _cg(dict(_inc44, docx_sha256='0' * 64))
    check('CERTGAP-13 changed docx FAILs first, with the changed-paper message (no contract text)',
          _r13[0] == ['FAIL'] and 'changed after' in _r13[1] and 'contract' not in _r13[1])
    # R1 — the regression the 2026-11-17 hand-over patch would have introduced: an UNRESOLVED item whose finding no
    # longer fires this sweep. The writer lists it (A-QUALITYSTATUS reads the stamp) with findings 0.
    check('CERTGAP-14 uncertified item with no finding this sweep (findings 0) -> WARN NOT CERTIFIED, never INVALID',
          _cg(dict(_b44, findings=0, uncertified_items=['2'], disclosed_items=[], certified=False))[0] == ['WARN']
          and cert_contract(dict(_b44, schema=3, findings=0, uncertified_items=['2'], disclosed_items=[],
                                 certified=False, accepted_findings=[]))['state'] == 'NOT_CERTIFIED')
    # the writer side of the incident: six findings on six ESCALATED (BC1) items -> schema 3, read OK
    _reset()
    for _q44, _g44 in (('3', 'A-DISTRACTOR'), ('10', 'A-CONSIST'), ('21', 'A-DISTRACTOR'), ('23', 'A-DISTRACTOR'),
                       ('27', 'A-DISTRACTOR'), ('33', 'A-DISTRACTOR')):
        _item(_g44, _q44, 'x', 'VOID_ITEM')
    DISCLOSED_ITEMS.update({'3', '10', '21', '23', '27', '33'}); ESCALATED_ITEMS.update({'3', '10', '21', '23', '27', '33'})
    _wc44 = os.path.join(tmp, 'cert_w44.json')
    class _W44:
        docx = _cdx
        item_findings = None
        write_certificate = _wc44
        phase = 'precommit'
    _ok44 = write_item_outputs(_W44())
    _c44 = json.load(open(_wc44, encoding='utf-8')) if os.path.exists(_wc44) else {}
    _rr44 = _cg(_c44, late=[('3', 'A-DISTRACTOR'), ('10', 'A-CONSIST'), ('21', 'A-DISTRACTOR'), ('23', 'A-DISTRACTOR'),
                            ('27', 'A-DISTRACTOR'), ('33', 'A-DISTRACTOR')])
    check('CERTGAP-15 writer -> reader round trip of the incident: schema 3, 6 escalated rows, S13-4c re-sweep OK',
          _ok44 is True and _c44.get('schema') == 3 and _c44.get('findings') == 6 and _c44.get('certified') is True
          and _c44.get('escalated_items') == ['3', '10', '21', '23', '27', '33']
          and all(r['disposition'] == 'escalated' for r in _c44.get('accepted_findings') or [{}])
          and _rr44[0] == ['OK'] and 'ESCALATED items' in _rr44[1])
    # PROPERTY: every certificate the writer writes is read without INVALID, in the state its inputs imply, and the
    # S13-4c re-sweep on identical inputs never FAILs A-CERT. 600 seeded random papers.
    import random as _rnd44
    _gen = _rnd44.Random(20261117)
    _pbad = []
    _gates44 = ('A-DISTRACTOR', 'A-CONSIST', 'A-STEMLEAK', 'A-OPTDISTINCT', 'A-TEMPLATE')
    for _t44 in range(600):
        _reset()
        _qs44 = [str(x) for x in range(1, 13)] + ['12a']
        _fq = _gen.sample(_qs44, _gen.randint(0, 6))
        _rows44 = [(q, _gen.choice(_gates44)) for q in _fq for _k in range(_gen.randint(1, 2))]
        for q, g in _rows44:
            _item(g, q, 'x', 'VOID_ITEM')
        UNCERTIFIED_ITEMS.update(_gen.sample(_qs44, _gen.randint(0, 3)))
        _hit = set(_gen.sample(_fq, _gen.randint(0, len(_fq)))) if _fq else set()
        DISCLOSED_ITEMS.update(_hit); ESCALATED_ITEMS.update(set(_gen.sample(sorted(_hit), _gen.randint(0, len(_hit)))))
        if os.path.exists(_wc44):
            os.remove(_wc44)
        _open = [q for q, g in _rows44 if q not in UNCERTIFIED_ITEMS and q not in DISCLOSED_ITEMS]
        import contextlib as _ctx44, io as _io44
        with _ctx44.redirect_stdout(_io44.StringIO()):
            _w = write_item_outputs(_W44())
        if _open:
            if _w is not False or os.path.exists(_wc44):
                _pbad.append((_t44, 'wrote with open items'))
            continue
        if _w is not True or not os.path.exists(_wc44):
            _pbad.append((_t44, 'refused a writable certificate'))
            continue
        _cw = json.load(open(_wc44, encoding='utf-8'))
        _v44 = cert_contract(_cw)
        _exp = ('NOT_CERTIFIED' if UNCERTIFIED_ITEMS else
                'CERTIFIED_WITH_DISCLOSURES' if (DISCLOSED_ITEMS - UNCERTIFIED_ITEMS) else 'CERTIFIED')
        if _v44['state'] != _exp:
            _pbad.append((_t44, _v44['state'], _exp, _v44['why']))
            continue
        _lvl44 = _cg(_cw, late=_rows44)[0]
        if _lvl44 != (['WARN'] if _exp == 'NOT_CERTIFIED' else ['OK']):
            _pbad.append((_t44, 'reader', _lvl44))
    check('CERTGAP-16 PROPERTY (600 seeded papers): every written certificate is read in its expected state; the '
          'S13-4c re-sweep on identical inputs never FAILs A-CERT; open items are never certified', not _pbad)
    if _pbad:
        print('   CERTGAP-16 counter-examples:', _pbad[:5])
    _reset()
    check('CERTGAP-17 an item list naming question None (a paper-level finding) -> FAIL contract',
          _cg(dict(_b44, findings=1, uncertified_items=[], disclosed_items=[None], certified=True))[0] == ['FAIL'])
    _reset(); _item('A-DISTRACTOR', None, 'x', 'VOID_ITEM')
    check('CERTGAP-18 a finding with q None is never accepted: the writer writes no certificate',
          write_item_outputs(_W44()) is False)
    _r19 = _cg(dict(_b44, findings=2, uncertified_items=[], disclosed_items=['12a', '3'], certified=True),
               late=[('12a', 'A-CONSIST')])
    check('CERTGAP-19 non-numeric question ids are compared as text and sorted without raising',
          _r19[0] == ['OK'] and _cert_sorted(['12a', '3', '10']) == ['3', '10', '12a'])
    check('CERTGAP-20 gate_cert failed early (docx changed): the late half adds nothing — exactly ONE A-CERT line',
          _cg(dict(_inc44, docx_sha256='f' * 64), late=[('5', 'A-DISTRACTOR')])[0] == ['FAIL'])
    check('CERTGAP-21 a list that is not a list (a string / number) -> FAIL contract',
          _cg(dict(_b44, findings=1, uncertified_items=[], disclosed_items='3', certified=True))[0] == ['FAIL']
          and _cg(dict(_b44, findings=0, uncertified_items=7, certified=True))[0] == ['FAIL'])
    check('CERTGAP-22 escalated_items outside disclosed_items, or a disposition that disagrees -> FAIL contract',
          _cg(dict(_b44, schema=3, findings=1, uncertified_items=[], disclosed_items=['3'], escalated_items=['4'],
                   certified=True, accepted_findings=_row3))[0] == ['FAIL']
          and _cg(dict(_b44, schema=3, findings=1, uncertified_items=[], disclosed_items=['3'], escalated_items=[],
                       certified=True, accepted_findings=_row3))[0] == ['FAIL']
          and _cg(dict(_b44, schema=3, findings=1, uncertified_items=[], disclosed_items=['3'], certified=True,
                       accepted_findings=[{'q': '3', 'gate': 'A-X', 'disposition': 'uncertified'}]))[0] == ['FAIL']
          and _cg(dict(_b44, schema=3, findings=1, uncertified_items=[], disclosed_items=['3'], certified=True,
                       accepted_findings=[{'q': '3', 'gate': 'A-X', 'disposition': 'bogus'}]))[0] == ['FAIL'])
    check('CERTGAP-23 schema 3: a disclosed item with no accepted_findings row -> FAIL contract',
          _cg(dict(_b44, schema=3, findings=1, uncertified_items=['2'], disclosed_items=['3'], certified=False,
                   accepted_findings=[{'q': '2', 'gate': 'A-X', 'disposition': 'uncertified'}]))[0] == ['FAIL'])
    # the writer validates its own certificate with the reader's function: a contradiction never reaches S13-4c
    _reset(); _item('A-DISTRACTOR', '3', 'x', 'VOID_ITEM'); DISCLOSED_ITEMS.update({'3', '9'})   # Q9: no finding
    _ifp44 = os.path.join(tmp, 'if44.json')
    class _W44b(_W44):
        item_findings = _ifp44
    if os.path.exists(_wc44):
        os.remove(_wc44)
    _wb44 = write_item_outputs(_W44b())
    _wl44 = json.load(open(_ifp44, encoding='utf-8')) if os.path.exists(_ifp44) else {}
    check('CERTGAP-24 writer self-check: a certificate its own reader would reject is NOT written; the worklist names '
          'certificate_error CERT-CONTRACT', _wb44 is False and not os.path.exists(_wc44)
          and str(_wl44.get('certificate_error', '')).startswith('CERT-CONTRACT'))
    _reset()
    _hdr44 = re.search(r'^# (v\d+\.\d+) — ', open(os.path.abspath(__file__), encoding='utf-8').read(), re.M)
    check('CERTGAP-25 AUDITOR_ID equals the newest header version of this file',
          bool(_hdr44) and AUDITOR_ID == 'audit_canonical ' + _hdr44.group(1))
    _wkeys44 = {'schema', 'docx_sha256', 'phase', 'gate_ids', 'findings', 'amber_notes', 'accepted_findings',
                'uncertified_items', 'disclosed_items', 'escalated_items', 'certified', 'auditor'}
    check('CERTGAP-26 closure: CERT_OUTCOME covers exactly QUALITY_STATUS_PREFIXES; every written key is read or info-only',
          set(CERT_OUTCOME) == set(QUALITY_STATUS_PREFIXES) and set(CERT_OUTCOME.values()) <= {'none', 'uncertified', 'disclosed'}
          and set(_c44) == _wkeys44 and _wkeys44 == set(CERT_READ_FIELDS) | set(CERT_INFO_ONLY)
          and not (set(CERT_READ_FIELDS) & set(CERT_INFO_ONLY)))
    # C4 (owner decision 2026-11-17, SAFE): a CURRENT paper's per-batch audit never says 'pre-2026.11.03'; levels unchanged
    _pb44 = {'concept_map': {'1': {'subtopic_id': 'oc.x', 'text_fingerprint': 'abc'}}}
    _lg44 = {'concept_map': {'1': {'subtopic_id': 'oc.x'}}}
    check('CERTGAP-27 producer detection: producer_release / quality_readiness / a v7+ item field -> current; bare legacy -> not',
          _paper_is_current(dict(_lg44, producer_release='2026.11.23')) and _paper_is_current(dict(_lg44, quality_readiness={'controls': {}}))
          and _paper_is_current(_pb44) and _paper_is_current({'concept_map': {'1': {'key_votes': {'rule': 'BC1'}}}})
          and not _paper_is_current(_lg44) and not _paper_is_current(dict(_lg44, producer_release='2026.10.01'))
          and not _paper_is_qq(_pb44))
    _reset(); _qq_fail_or_amber('A-DISTRACTOR', 'ITEM DEFECT — x', _pb44)
    _cur44 = (_lv('A-DISTRACTOR'), _msg('A-DISTRACTOR'))
    _reset(); _qq_fail_or_amber('A-DISTRACTOR', 'ITEM DEFECT — x', _lg44)
    _leg44 = (_lv('A-DISTRACTOR'), _msg('A-DISTRACTOR'))
    check('CERTGAP-28 per-batch label: current paper -> WARN with the in-batch label (no pre-2026.11.03); legacy -> unchanged',
          _cur44[0] == ['WARN'] and 'pre-2026.11.03' not in _cur44[1] and 'PRE-REVIEW' in _cur44[1]
          and _leg44[0] == ['WARN'] and 'pre-2026.11.03 paper, EC-V18' in _leg44[1])
    _reset(); gate_qualitystatus(_pb44, None); gate_review(_pb44, argparse.Namespace(phase='batch'))
    check('CERTGAP-29 dormant A-QUALITYSTATUS / A-REVIEW lines on a current per-batch paper say per-batch, not pre-2026.11.03',
          _lv('A-QUALITYSTATUS') == ['OK'] and _lv('A-REVIEW') == ['OK']
          and 'pre-2026.11.03' not in _msg('A-QUALITYSTATUS') + _msg('A-REVIEW'))
    import inspect as _ins44
    _ra44 = _ins44.getsource(run_audit)
    check('CERTGAP-30 run order: gate_cert_late runs after both reconciles and before print_results / the writer',
          _ra44.index('_lb_reconcile_disclosed(src)') < _ra44.index('gate_cert_late') < _ra44.index('rc = print_results()')
          < _ra44.index('_okw = write_item_outputs(args)'))
    _reset()

    # ══════════════════════════════════════════════════════════════════════════
    # v2.37 — GAP-2026-11-05-DIFFICULTY-FIDELITY, Stage 1 (every exam)
    import blueprint_core as _bc37
    # S2: no QQ gate added or tightened — the set and its control map are pinned.
    # reviewer #8: A-READINESS names a DORMANT / N/A control — never "every control ACTIVE"
    _rdD = {'controls': {'G-DIFF-FLOOR': {'status': 'DORMANT'}, 'G-STYLE': {'status': 'PASS'}}, 'degraded': []}
    _reset(); gate_readiness({'registry': {'question_index': [{'paper_id': 'MOCK:M01', 'mock_id': 1, 'quality_readiness': _rdD}]}, '_mockN': 1, 'paper_id': 'MOCK:M01'})
    check('v237-A-READINESS-names-not-measuring-controls',
          'G-DIFF-FLOOR (DORMANT)' in _msg('A-READINESS') and 'every quality control was ACTIVE' not in _msg('A-READINESS'))
    _rdP = {'controls': {'G-DIFF-FLOOR': {'status': 'PASS'}}, 'degraded': []}
    _reset(); gate_readiness({'registry': {'question_index': [{'paper_id': 'MOCK:M01', 'mock_id': 1, 'quality_readiness': _rdP}]}, '_mockN': 1, 'paper_id': 'MOCK:M01'})
    check('v237-A-READINESS-all-pass-still-says-active', 'every quality control was ACTIVE' in _msg('A-READINESS'))
    _rdO = {'controls': {'G-STYLE': {'status': 'N/A'}, 'G-DIFF-FLOOR': {'status': 'DORMANT'}}, 'degraded': []}
    _reset(); gate_readiness({'registry': {'question_index': [{'paper_id': 'MOCK:M01', 'mock_id': 1, 'quality_readiness': _rdO}]}, '_mockN': 1, 'paper_id': 'MOCK:M01'})
    _rmo = _msg('A-READINESS')
    check('v237-A-READINESS-not-measuring-in-fixed-order',
          'G-DIFF-FLOOR (DORMANT)' in _rmo and 'G-STYLE (N/A)' in _rmo and _rmo.index('G-DIFF-FLOOR') < _rmo.index('G-STYLE'))
    check('v237-qq-gate-set-unchanged',
          QQ_GATE_IDS == ('A-OPTDISTINCT', 'A-MEDIAREUSE', 'A-ENTITYLEAK', 'A-STEMLEAK', 'A-STEMFORM',
                          'A-DISTRACTOR', 'A-CONSIST', 'A-STEREODECL', 'A-ITEMRULE', 'A-REVIEW',
                          'A-SHAPEMIX', 'A-TEMPLATE',
                          'A-ALLOC', 'A-OPTPART', 'A-INTRADUP', 'A-KEYLEAK', 'A-CLASSMIX', 'A-SUBJBAND', 'A-STEMFIG')
          and _bc37.QQ_GATE_CONTROL == {'A-TEMPLATE': 'G-TEMPLATE'})
    # A-DGATE: a w2 record with low coverage WARNS (verdict unchanged); a w1 record is silent
    _reset(); gate_dgate({'registry': {'difficulty_gate': {
        'MOCK:M01': {'status': 'PASSED', 'repair_rounds_used': 0, 'window_rule': 'w2',
                     'assessed_frac': 0.3, 'assessed_count': 3, 'gated_count': 10}}},
                          'blueprint': {'total_questions': 10}})
    check('v237-A-DGATE-low-coverage-warns-not-fails',
          [l for l, c, m in RESULTS if c == 'A-DGATE'] == ['WARN'] and 'Step 9: 3/10 assessed' in _msg('A-DGATE'))
    _reset(); gate_dgate({'registry': {'difficulty_gate': {
        'MOCK:M01': {'status': 'PASSED', 'repair_rounds_used': 0, 'assessed_frac': 0.3}}},
                          'blueprint': {'total_questions': 10}})
    check('v237-A-DGATE-w1-record-unchanged', [l for l, c, m in RESULTS if c == 'A-DGATE'] == ['OK'])
    # A-DIFFSRC: a replayed ratio outside the guardrail WARNS; inside it stays OK
    _QL37 = ['Easy', 'Medium', 'Hard']
    _P37 = None
    for _d37 in ('01-Jan-2025', '01-Feb-2025', '01-Mar-2025'):
        _P37, _, _ = _bc37.dp_add_paper(_P37, source_file=f'X_{_d37}.docx',
                                        exam_config={'exam_code': 'X', 'total_questions': 10, 'difficulty_labels': _QL37,
                                                     'sections': [{'name': 'S', 'q_range': [1, 10]}]},
                                        questions={q: {'question_class': 'C-COMPUTATIONAL', 'deduction_steps': 3 if q <= 6 else 5,
                                                       'axiom_concepts': 1 if q <= 6 else 3, 'qtype': 'mcq', 'subtopic_id': 'S.a'}
                                                   for q in range(1, 11)})
    _sdr = _bc37.scoped_difficulty_schedule(_P37, ['S.a'], _QL37, 1, 10, mode='ratio', ratio=[90, 5, 5])
    _bpr = {'difficulty_schedule': _sdr['schedule'], 'difficulty_source': _sdr['difficulty_source'], 'total_questions': 10}
    _reset(); gate_diffsrc({'blueprint': _bpr, 'profile': _P37})
    check('v237-A-DIFFSRC-ratio-outside-guardrail-warns',
          [l for l, c, m in RESULTS if c == 'A-DIFFSRC'] == ['WARN'] and 'ratio outside measured guardrail' in _msg('A-DIFFSRC'))
    _sdm = _bc37.scoped_difficulty_schedule(_P37, ['S.a'], _QL37, 1, 10, mode='exam')
    _bpm = {'difficulty_schedule': _sdm['schedule'], 'difficulty_source': _sdm['difficulty_source'], 'total_questions': 10}
    _reset(); gate_diffsrc({'blueprint': _bpm, 'profile': _P37})
    check('v237-A-DIFFSRC-measured-mode-stays-ok', [l for l, c, m in RESULTS if c == 'A-DIFFSRC'] == ['OK'])
    # A-DPROFILE: v2 records accepted, coverage line printed
    _reset(); gate_dprofile({'profile': _P37, 'blueprint': {}, '_mockN': None})
    check('v237-A-DPROFILE-v2-records-and-coverage-line',
          [l for l, c, m in RESULTS if c == 'A-DPROFILE'] == ['OK'] and 'profile coverage: 30/30 records v2' in _msg('A-DPROFILE'))
    # check 8 message names the rule; an r2 obs is judged under r2 (G1)
    _o8r2 = {'question_class': 'C-STRUCTURAL', 'deduction_steps': 2, 'axiom_concepts': 1, 'qtype': 'mcq', 'rubric_rule': 'r2'}
    _o8r1 = {'question_class': 'C-STRUCTURAL', 'deduction_steps': 2, 'axiom_concepts': 1, 'qtype': 'mcq'}
    # ── v2.37 Stage 2 — the four WARN-only level gates, s1-only A-SHAPEMIX, G5 ──────────
    _QL37 = ['Easy', 'Medium', 'Hard']
    _CFGC = {'exam_code': 'CH', 'total_questions': 30, 'difficulty_labels': _QL37,
             'sections': [{'name': 'Part B', 'q_range': [1, 15]}, {'name': 'Part C', 'q_range': [16, 30]}]}
    def _cq37(i, sid='oc.a.1'):
        return {'question_class': 'C-FIGURAL', 'deduction_steps': 2 + i % 4, 'axiom_concepts': 1 + i % 3, 'qtype': 'mcq',
                'subtopic_id': sid, 'rubric_rule': 'r2', 'inferential_steps': i % 5,
                'content_objects': [{'kind': 'REACTION', 'canonical': 'CCC(=O)C>[Na+].[BH4-]>C[C@H](O)CC', 'reagent_text': ['NaBH4, MeOH']}],
                'answer_smiles': 'C[C@H](O)CC', 'option_smiles': {'1': 'C[C@H](O)CC', '2': 'C[C@@H](O)CC', '3': 'CCCCO', '4': 'CCO'}}
    _PC = None
    for _d in ('01-Jan-2026', '01-Jul-2026'):
        _PC, _, _ = _bc37.dp_add_paper(_PC, source_file=f'CH_{_d}.docx', exam_config=_CFGC,
                                       questions={q: _cq37(q) for q in range(1, 31)})
    _rdk37 = _bc37._qf_rdkit()
    if _rdk37 is not None:
        _LM = _bc37.level_model_for_scope(_PC, ['oc.a.1'], _QL37)
        _vec = _PC['papers']['01-Jul-2026']['questions']['5']['level_vector']
        _vec = dict(_vec, method_tier=_bc37.method_tier_of(['NaBH4, MeOH'], _LM['lexicon']))
        _lrec = _bc37.level_record(_LM, _vec, 'mcq', _QL37)
        _cm37 = {'1': {'subtopic_id': 'oc.a.1', 'difficulty': _lrec['band'], 'qtype': 'mcq', 'shape': 'product_prediction',
                       'ask_format': 'direct',
                       'difficulty_obs': {'qtype': 'mcq', 'rubric_rule': 'r2', 'level': _lrec, 'level_vector': _vec,
                                          'closeness': {'mean': 0.3, 'n': 3}},
                       'difficulty_check': {'decision': 'agree', 'final_band': _lrec['band'], 'level_note': 'advisory'}}}
        _bp37 = {'difficulty_source': {'labels': _QL37, 'measured_pct': _LM['shares'], 'mix_rule': 'm1', 'subtopic_ids': ['oc.a.1']},
                 'difficulty_labels': _QL37}
        _src37 = {'concept_map': _cm37, 'profile': _PC, 'blueprint': _bp37, '_mockN': 1}
        _reset(); gate_level(_src37)
        check('v237-A-LEVEL-reproduces-ok', [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['OK'])
        _bad37 = {'concept_map': {'1': dict(_cm37['1'], difficulty_obs=dict(_cm37['1']['difficulty_obs'], level=dict(_lrec, composite=_lrec['composite'] + 7.0)))},
                  'profile': _PC, 'blueprint': _bp37, '_mockN': 1}
        _reset(); gate_level(_bad37)
        check('v237-A-LEVEL-mismatch-is-WARN-never-FAIL-no-item',
              [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['WARN'] and 'do not reproduce' in _msg('A-LEVEL'))
        _reset(); gate_level({'concept_map': _cm37, 'blueprint': _bp37, '_mockN': 1})
        check('v237-A-LEVEL-no-profile-WARN-recorded', [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['WARN'])
        # reviewer #5: the inputs Create RECORDED on the paper (difficulty_state.level_model.inputs)
        # win over a blueprint that would give a different window / scope
        _inp37 = {'subtopic_ids': ['oc.a.1'], 'mix_rule': 'm1', 'tier': None, 'gap_days': None,
                  'measured_pct': _LM['shares'], 'labels': _QL37}
        _reg37i = {'question_index': [{'paper_id': 'MOCK:M01', 'mock_id': 1,
                                       'difficulty_state': {'level_model': {'active': True, 'inputs': _inp37}}, 'questions': []}]}
        _bp37k = dict(_bp37, level_model_inputs={'subtopic_ids': ['zz.none'], 'gap_days': None, 'mix_rule': 'm1', 'tier': 'Part Q',
                                                 'measured_pct': None, 'labels': _QL37})
        _reset(); gate_level({'concept_map': _cm37, 'profile': _PC, 'blueprint': _bp37k, 'registry': _reg37i, '_mockN': 1, 'paper_id': 'MOCK:M01'})
        check('v237-A-LEVEL-recorded-inputs-win-over-blueprint', [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['OK'])
        # reviewer #9: a REGISTRY-ONLY audit (no sidecar) still sees the level records
        _reg37r = {'question_index': [{'paper_id': 'MOCK:M01', 'mock_id': 1,
                                       'questions': [dict(_cm37['1'], q=1)]}]}
        _reset(); gate_level({'concept_map': {}, 'profile': _PC, 'blueprint': _bp37, 'registry': _reg37r, '_mockN': 1, 'paper_id': 'MOCK:M01'})
        check('v237-A-LEVEL-registry-only-audit-not-dormant', [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['OK'] and 'dormant' not in _msg('A-LEVEL'))
        # A-PYQBENCH reads difficulty_state.schedule_original / level notes / reviewer bands / hard_missed (INFO only)
        _reg37b = {'question_index': [{'paper_id': 'MOCK:M01', 'mock_id': 1,
                    'difficulty_state': {'schedule_original': {'Easy': 1, 'Medium': 1, 'Hard': 2}, 'hard_missed': 1},
                    'questions': [{'q': 1, 'difficulty': 'Hard', 'difficulty_check': {'final_band': 'Hard'}},
                                  {'q': 2, 'difficulty': 'Medium', 'difficulty_check': {'final_band': 'Medium', 'level_note': 'judge below level'}},
                                  {'q': 3, 'difficulty': 'Medium', 'difficulty_check': {'final_band': 'Medium', 'reviewer_band': 'Easy'}},
                                  {'q': 4, 'difficulty': 'Easy', 'difficulty_check': {'final_band': 'Easy', 'level_note': 'advisory'}}]}]}
        _reset(); gate_pyqbench({'registry': _reg37b, 'concept_map': {}, '_mockN': 1, 'paper_id': 'MOCK:M01', 'blueprint': {}})
        _pb = _msg('A-PYQBENCH')
        check('v237-A-PYQBENCH-original-plan-notes-reviewer-rows',
              [l for l, c, m in RESULTS if c == 'A-PYQBENCH'] == ['OK'] and 'Hard (original plan)' in _pb and 'amended in run' in _pb
              and 'judge below level' in _pb and 'advisory' not in _pb and 'reviewer placed below slot band' in _pb
              and 'Hard target missed (R5)' in _pb)
        # the note rows are printed in a FIXED (sorted) order, whatever order the items came in
        _reg37o = {'question_index': [{'paper_id': 'MOCK:M01', 'mock_id': 1, 'difficulty_state': {},
                    'questions': [{'q': 1, 'difficulty': 'Medium', 'difficulty_check': {'final_band': 'Medium', 'level_note': 'zz later note'}},
                                  {'q': 2, 'difficulty': 'Medium', 'difficulty_check': {'final_band': 'Medium', 'level_note': 'aa earlier note'}}]}]}
        _reset(); gate_pyqbench({'registry': _reg37o, 'concept_map': {}, '_mockN': 1, 'paper_id': 'MOCK:M01', 'blueprint': {}})
        _pbo = _msg('A-PYQBENCH')
        check('v237-A-PYQBENCH-note-rows-in-fixed-order',
              'aa earlier note' in _pbo and 'zz later note' in _pbo and _pbo.index('aa earlier note') < _pbo.index('zz later note'))
        _reset(); gate_pyqbench({'registry': _reg37o, '_mockN': 1, 'paper_id': 'MOCK:M01', 'blueprint': {},
                                 'concept_map': {'1': {'shape': 'zz_shape'}, '2': {'shape': 'aa_shape'}}})
        _pbs = _msg('A-PYQBENCH')
        check('v237-A-PYQBENCH-shape-rows-in-fixed-order',
              'shape aa_shape' in _pbs and 'shape zz_shape' in _pbs and _pbs.index('shape aa_shape') < _pbs.index('shape zz_shape'))
        # the blueprint's level_model_inputs (DL-21) are honoured over everything else: a
        # record built with the SAME inputs reproduces; inputs naming a scope with no records
        # cannot rebuild the model (WARN 'cannot be rebuilt'), never a silent fallback
        _bp37i = dict(_bp37, level_model_inputs={'subtopic_ids': ['oc.a.1'], 'gap_days': None, 'mix_rule': 'm1', 'tier': None,
                                                 'measured_pct': _LM['shares'], 'labels': _QL37})
        _reset(); gate_level({'concept_map': _cm37, 'profile': _PC, 'blueprint': _bp37i, '_mockN': 1})
        check('v237-A-LEVEL-level-model-inputs-honoured-ok', [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['OK'])
        _bp37j = dict(_bp37, level_model_inputs={'subtopic_ids': ['zz.none'], 'gap_days': None, 'mix_rule': 'm1', 'tier': 'Part Q',
                                                 'measured_pct': None, 'labels': _QL37})
        _reset(); gate_level({'concept_map': _cm37, 'profile': _PC, 'blueprint': _bp37j, '_mockN': 1})
        check('v237-A-LEVEL-level-model-inputs-win-over-concept-map',
              [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['WARN'] and 'cannot be rebuilt' in _msg('A-LEVEL'))
        # each of the three per-item findings is reached by its own fixture (mutation audit, budget 0)
        _other_band = next(b for b in _QL37 if b != _lrec['band'])
        _bad37b = {'concept_map': {'1': dict(_cm37['1'], difficulty=_lrec['band'],
                                             difficulty_obs=dict(_cm37['1']['difficulty_obs'], level=dict(_lrec, band=_other_band)))},
                   'profile': _PC, 'blueprint': _bp37, '_mockN': 1}
        _reset(); gate_level(_bad37b)
        check('v237-A-LEVEL-recorded-band-drift-named',
              [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['WARN'] and 'recorded level band' in _msg('A-LEVEL'))
        _bad37c = {'concept_map': {'1': dict(_cm37['1'], difficulty=_other_band)},
                   'profile': _PC, 'blueprint': _bp37, '_mockN': 1}
        _reset(); gate_level(_bad37c)
        check('v237-A-LEVEL-label-vs-level-band-named',
              [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['WARN'] and 'label' in _msg('A-LEVEL') and 're-measured level band' in _msg('A-LEVEL'))
        _bad37d = {'concept_map': {'1': dict(_cm37['1'], difficulty_obs=dict(_cm37['1']['difficulty_obs'], level_vector={'no_such_field': 1}))},
                   'profile': _PC, 'blueprint': _bp37, '_mockN': 1}
        _reset(); gate_level(_bad37d)
        check('v237-A-LEVEL-unusable-vector-named',
              [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['WARN'] and 'vector unusable' in _msg('A-LEVEL'))
        _reset(); gate_level({'concept_map': {'1': {'difficulty': 'Hard'}}, 'profile': _PC})
        check('v237-A-LEVEL-dormant-without-level-items', [l for l, c, m in RESULTS if c == 'A-LEVEL'] == ['OK'] and 'dormant' in _msg('A-LEVEL'))
        # A-CONTENTLEVEL tolerates level_note; its decision set is unchanged
        _reset(); gate_contentlevel({'concept_map': _cm37})
        check('v237-A-CONTENTLEVEL-level-note-ignored', [l for l, c, m in RESULTS if c == 'A-CONTENTLEVEL'] == ['OK'])
        # A-CLOSENESS: PYQ measured -> WARN when the paper sits below; unmeasured -> DORMANT not 0.0
        _srcC = dict(_src37, concept_map={'1': {'subtopic_id': 'oc.a.1', 'difficulty': 'Hard', 'qtype': 'mcq',
                                                 'difficulty_obs': {'qtype': 'mcq', 'closeness': {'mean': 0.3, 'n': 3}}}})
        _reset(); gate_closeness(_srcC)
        check('v237-A-CLOSENESS-warns-below-pyq-median',
              [l for l, c, m in RESULTS if c == 'A-CLOSENESS'] == ['WARN'] and 'below the PYQ' in _msg('A-CLOSENESS'))
        # the PYQ top band is the LEVEL band of the A-LEVEL model, not the stored rubric band:
        # with every stored band rewritten to Easy the gate still measures (and the legacy
        # stored-band path, reached without a model, finds nothing)
        _PCe = {'_meta': _PC['_meta'], 'papers': {k: {**v, 'questions': {q: dict(r, band='Easy') for q, r in v['questions'].items()}} for k, v in _PC['papers'].items()}, 'excluded_papers': {}}
        _reset(); gate_closeness(dict(_srcC, profile=_PCe))
        _cl_lv = [l for l, c, m in RESULTS if c == 'A-CLOSENESS']; _cl_lv_m = _msg('A-CLOSENESS')
        _reset(); gate_closeness(dict(_srcC, profile=_PCe, blueprint={'difficulty_labels': _QL37}))
        check('v237-A-CLOSENESS-top-band-is-the-level-band',
              _cl_lv == ['WARN'] and 'below the PYQ' in _cl_lv_m and 'DORMANT' in _msg('A-CLOSENESS'))
        _PC0 = {'_meta': _PC['_meta'], 'papers': {k: {**v, 'questions': {q: {kk: vv for kk, vv in r.items() if kk != 'closeness'} for q, r in v['questions'].items()}} for k, v in _PC['papers'].items()}, 'excluded_papers': {}}
        _reset(); gate_closeness(dict(_srcC, profile=_PC0))
        check('v237-A-CLOSENESS-unmeasured-is-DORMANT-not-zero',
              [l for l, c, m in RESULTS if c == 'A-CLOSENESS'] == ['OK'] and 'DORMANT' in _msg('A-CLOSENESS') and '0.0' not in _msg('A-CLOSENESS'))
    # A-FIGCOMPLEX: WARN below p10, OK within, dormant without targets
    _sr37 = ('--- Subtopic: X\nsubtopic_id: oc.a.1\nQUALITY (v2.59):\n  n: 2\n  figure_complexity_pct: {"heavy_atoms": {"p10": 9, "p50": 14, "p90": 20}}\n  closeness_pct: unmeasured\n')
    _cmF = {'1': {'subtopic_id': 'oc.a.1', 'difficulty_obs': {'level_vector': {'heavy_atoms': 4}}},
            '2': {'subtopic_id': 'oc.a.1', 'difficulty_obs': {'level_vector': {'heavy_atoms': 5}}}}
    _reset(); gate_figcomplex({'concept_map': _cmF, 'section_rules_text': _sr37})
    check('v237-A-FIGCOMPLEX-warns-below-p10', [l for l, c, m in RESULTS if c == 'A-FIGCOMPLEX'] == ['WARN'] and '< PYQ p10' in _msg('A-FIGCOMPLEX'))
    _reset(); gate_figcomplex({'concept_map': {'1': {'subtopic_id': 'oc.a.1', 'difficulty_obs': {'level_vector': {'heavy_atoms': 15}}}}, 'section_rules_text': _sr37})
    check('v237-A-FIGCOMPLEX-ok-within', [l for l, c, m in RESULTS if c == 'A-FIGCOMPLEX'] == ['OK'])
    _reset(); gate_figcomplex({'concept_map': _cmF, 'section_rules_text': ''})
    check('v237-A-FIGCOMPLEX-dormant-without-targets', [l for l, c, m in RESULTS if c == 'A-FIGCOMPLEX'] == ['OK'] and 'dormant' in _msg('A-FIGCOMPLEX'))
    # A-AXIS2: WARN only; s2 shape targets are its, never A-SHAPEMIX's
    _bpA = {'axis2_format_floor_per_paper': {'1': {'match': 1, 'direct': 1}},
            'shape_target_per_paper': {'1': {'product_prediction': {'floor': 1, 'cap': 5, 'target': 2},
                                             'statement': {'floor': 1, 'cap': 3, 'target': 1, 'shape_rule': 's2'}}}}
    _cmA = {'1': {'shape': 'product_prediction', 'ask_format': 'direct'}, '2': {'shape': 'product_prediction', 'ask_format': 'direct'}}
    _reset(); gate_axis2({'blueprint': _bpA, 'concept_map': _cmA, '_mockN': 1})
    check('v237-A-AXIS2-warn-only-on-missing-floors',
          [l for l, c, m in RESULTS if c == 'A-AXIS2'] == ['WARN'] and 'format match' in _msg('A-AXIS2') and 's2 shape statement' in _msg('A-AXIS2'))
    _reset(); gate_axis2({'blueprint': {}, 'concept_map': _cmA, '_mockN': 1})
    check('v237-A-AXIS2-dormant-without-targets', [l for l, c, m in RESULTS if c == 'A-AXIS2'] == ['OK'])
    # ── v2.41 — GAP-2026-11-11-NONORGANIC-MOCK-FIDELITY: Cluster NF gates (T-05, T-09, T-12, T-15, T-17, T-19, F-11) ──
    _manN = {'subtopics': {'ic.m.a': {'display_name': 'MG', 'section': 'Inorganic', 'topic': 'Main'},
                           'pc.q.b': {'display_name': 'QM', 'section': 'Physical', 'topic': 'Quantum'}}}
    _bpN = {'mocks': [{'mock': 2, 'sections': [{'section_name': 'Part B', 'q_range': [21, 24],
             'subtopic_allocations': [{'subtopic_id': 'ic.m.a', 'q_count': 2}, {'subtopic_id': 'pc.q.b', 'q_count': 2}]}]}]}
    _cmN = {'21': {'subtopic_id': 'ic.m.a'}, '22': {'subtopic_id': 'pc.q.b'}, '23': {'subtopic_id': 'pc.q.b'}, '24': {'subtopic_id': 'pc.q.b'}}
    _reset(); gate_alloc({'blueprint': _bpN, 'concept_map': _cmN, '_mockN': 2, 'manifest': _manN})
    check('v241-A-ALLOC-T05-fails-naming-subject', [l for l, c, m in RESULTS if c == 'A-ALLOC'] == ['FAIL']
          and 'Inorganic 1 vs 2' in _msg('A-ALLOC') and any(f['gate'] == 'A-ALLOC' and f['q'] == '24' for f in ITEM_FINDINGS))
    _reset(); gate_alloc({'blueprint': _bpN, 'concept_map': _cmN, '_mockN': 2, 'manifest': _manN, 'nf_disclosed': {'A-ALLOC': 'subtopic supply exhausted'}})
    check('v241-A-ALLOC-disclosed-is-AMBER-not-stop', [l for l, c, m in RESULTS if c == 'A-ALLOC'] == ['WARN'] and 'AMBER' in _msg('A-ALLOC'))
    _reset(); gate_alloc({'blueprint': {}, 'concept_map': _cmN, '_mockN': 2, 'manifest': _manN})
    check('v241-A-ALLOC-dormant-D07', [l for l, c, m in RESULTS if c == 'A-ALLOC'] == ['OK'] and 'dormant' in _msg('A-ALLOC'))
    _cmF = {'21': {'subtopic_id': 'ic.m.a', 'ask_format': 'match', 'stem_text': 'What is the oxidation state of Fe in the complex?',
                   'option_texts': ['+1', '+2', '+3', '+4']}}
    _bpF = dict(_bpN, format_target_per_mock={'2': {'Part B': {'Inorganic': {'match': 1, 'direct': 0}}}})
    _reset(); gate_axis2_nf({'blueprint': _bpF, 'concept_map': _cmF, '_mockN': 2, 'manifest': _manN}, [])
    check('v241-A-AXIS2-T09-measured-not-author-tag', [l for l, c, m in RESULTS if c == 'A-AXIS2'] == ['FAIL'] and 'match short 1' in _msg('A-AXIS2'))
    _cmF2 = {'21': {'subtopic_id': 'ic.m.a', 'stem_text': 'Match List-I with List-II. List-I: A. [Fe(CN)6]4- B. [CoF6]3- List-II: (i) low spin (ii) high spin',
                    'option_texts': ['A-(i), B-(ii)', 'A-(ii), B-(i)', 'A-(i), B-(i)', 'A-(ii), B-(ii)']}}
    _reset(); gate_axis2_nf({'blueprint': _bpF, 'concept_map': _cmF2, '_mockN': 2, 'manifest': _manN}, [])
    check('v241-A-AXIS2-conformant-passes', [l for l, c, m in RESULTS if c == 'A-AXIS2'] == ['OK'])
    # R1.2 OD-10: an organic target the text measure cannot see (forward_product) never reads 'short'; a measurable
    # one (statement_combination) still does; the subject's NAME does not matter ('OC' is no recognised family)
    _manC = {'subtopics': {'oc.r.a': {'display_name': 'Rxn', 'section': 'OC', 'topic': 'Reactions'}}}
    _cmC = {str(q): {'subtopic_id': 'oc.r.a', 'stem_text': f'Identify the major product P of reaction {q}.',
                     'option_texts': ['A', 'B', 'C', 'D']} for q in (21, 22, 23)}
    _bpC = dict(_bpN, format_target_per_mock={'2': {'Part B': {'OC': {'forward_product': 3}}}})
    _reset(); gate_axis2_nf({'blueprint': _bpC, 'concept_map': _cmC, '_mockN': 2, 'manifest': _manC}, [])
    check('r12-OD10-A-AXIS2-unmeasurable-organic-target-not-short',
          [l for l, c, m in RESULTS if c == 'A-AXIS2'] == ['OK'])
    _bpC2 = dict(_bpN, format_target_per_mock={'2': {'Part B': {'OC': {'forward_product': 2, 'statement_combination': 1}}}})
    _reset(); gate_axis2_nf({'blueprint': _bpC2, 'concept_map': _cmC, '_mockN': 2, 'manifest': _manC}, [])
    check('r12-OD10-A-AXIS2-measurable-shortfall-still-found', [l for l, c, m in RESULTS if c == 'A-AXIS2'] == ['FAIL']
          and 'statement_combination short 1' in _msg('A-AXIS2') and 'forward_product' not in _msg('A-AXIS2'))
    _cmO = {'61': {'subtopic_id': 'ic.m.a', 'stem_text': 'The shapes of ClF3, IF7 and SF4 are, respectively',
                   'option_texts': ['T-shaped, pentagonal bipyramidal, see-saw', 'T-shaped, square pyramidal, see-saw',
                                    'trigonal planar, capped octahedral, tetrahedral', 'trigonal planar, square pyramidal, see-saw']},
            '62': {'subtopic_id': 'ic.m.a', 'stem_text': 'The numbers of bridging CO in A, B and C are, respectively',
                   'option_texts': ['0, 0, 0', '3, 0, 0', '3, 3, 0', '3, 3, 3']}}
    _bpO = dict(_bpN, mip1_share={'Part C': {'Inorganic': 0.0}}, mocks=[{'mock': 2, 'sections': [{'section_name': 'Part C', 'q_range': [61, 62]}]}])
    _reset(); gate_optpart({'blueprint': _bpO, 'concept_map': _cmO, 'answers': {'61': 1, '62': 3}, '_mockN': 2, 'manifest': _manN}, [])
    check('v241-A-OPTPART-T12-1based-sidecar-key', [l for l, c, m in RESULTS if c == 'A-OPTPART'] == ['FAIL']
          and [f['q'] for f in ITEM_FINDINGS if f['gate'] == 'A-OPTPART'] == ['61'])
    _reset(); gate_optpart({'blueprint': dict(_bpO, mip1_share={'Part C': {'Inorganic': 0.5}}), 'concept_map': _cmO,
                            'answers': {'61': 1, '62': 3}, '_mockN': 2, 'manifest': _manN}, [])
    check('v241-A-OPTPART-within-share-passes', [l for l, c, m in RESULTS if c == 'A-OPTPART'] == ['OK'])
    _cmD = {'49': {'subtopic_id': 'pc.q.b', 'stem_text': 'For x = 1, 2, 3, 4, 5 and y = 2.1, 3.9, 6.2, 8.1, 9.8 calculate the slope of the least squares line.'},
            '88': {'subtopic_id': 'pc.q.b', 'stem_text': 'For x = 1, 2, 3, 4, 5 and y = 1.1, 2.0, 2.8, 4.2, 5.1 calculate the slope of the least squares line.'},
            '41': {'subtopic_id': 'pc.q.b', 'stem_text': 'Find the limiting molar conductivity (in S cm2 mol-1) of acetic acid.',
                   'option_texts': ['349.8', '390.7', '426.2', '91.0']},
            '96': {'subtopic_id': 'pc.q.b', 'stem_text': 'The limiting molar conductivity of acetic acid is 390.7 S cm2 mol-1. Find the degree of dissociation.',
                   'option_texts': ['0.012', '0.021', '0.12', '0.21']},
            '53': {'subtopic_id': 'pc.q.b', 'stem_text': 'Orbital angular momentum magnitude of a 3d electron is',
                   'grader_meta': {'grader_1': {'concept': 'am_magnitude'}, 'grader_2': {'concept': 'am_magnitude'}}},
            '112': {'subtopic_id': 'pc.q.b', 'stem_text': 'Spin angular momentum magnitude of a triplet molecule is',
                    'grader_meta': {'grader_1': {'concept': 'am_magnitude'}, 'grader_2': {'concept': 'am_magnitude'}}}}
    _reset(); gate_intradup({'concept_map': _cmD}, [])
    check('v241-A-INTRADUP-T15-template-and-grader-concept', [l for l, c, m in RESULTS if c == 'A-INTRADUP'] == ['FAIL']
          and sorted(f['q'] for f in ITEM_FINDINGS if f['gate'] == 'A-INTRADUP') == ['112', '88'])
    # GAP-2026-11-14-INTRADUP-LINKED-SET: the gate must hand stimulus_group_id to the engine — members of one cloze
    # set share their stem by design and are never a repeat (fails when the gate drops the field: Q16/Q17 flagged)
    _czA = 'In the following passage some words have been deleted. Select the most appropriate option to fill in blank'
    _cmL = {str(q): {'subtopic_id': 'e.cz', 'stimulus_group_id': 'e.cloze#1', 'stem_text': _czA + f' number {i}.'}
            for i, q in enumerate((15, 16, 17), 1)}
    _reset(); gate_intradup({'concept_map': _cmL}, [])
    check('gap-2026-11-14-A-INTRADUP-linked-set-exempt', [l for l, c, m in RESULTS if c == 'A-INTRADUP'] == ['OK']
          and not [f for f in ITEM_FINDINGS if f['gate'] == 'A-INTRADUP'])
    _reset(); gate_keyleak({'concept_map': _cmD, 'answers': {'41': 2, '96': 1}}, [])
    check('v241-A-KEYLEAK-T15-1based-sidecar-key', [l for l, c, m in RESULTS if c == 'A-KEYLEAK'] == ['FAIL']
          and [f['q'] for f in ITEM_FINDINGS if f['gate'] == 'A-KEYLEAK'] == ['96'])
    _reset(); gate_keyleak({'concept_map': _cmD, 'answers': {'41': 1, '96': 1}}, [])
    check('v241-A-KEYLEAK-other-key-clean', [l for l, c, m in RESULTS if c == 'A-KEYLEAK'] == ['OK'])
    _cmC = {str(60 + i): {'subtopic_id': 'ic.m.a', 'grades': {'grader_1': 'Easy', 'grader_2': 'Easy', 'recipe': True},
                          'grader_meta': {'grader_1': {'class': 'C-COMPUTATIONAL', 'computation_generic': True},
                                          'grader_2': {'class': 'C-COMPUTATIONAL', 'computation_generic': True}}}
            for i in range(1, 13)}
    _bpC = {'class_target_per_mock': {'2': {'Part C': {'Inorganic': {'C-COMPUTATIONAL': 12, 'computation_generic': 1}}}},
            'subject_band_target_per_mock': {'2': {'Part C': {'Inorganic': {'Easy': 2, 'Medium': 7, 'Hard': 3}}}},
            'mocks': [{'mock': 2, 'sections': [{'section_name': 'Part C', 'q_range': [61, 72]}]}]}
    _reset(); gate_classmix({'blueprint': _bpC, 'concept_map': _cmC, '_mockN': 2, 'manifest': _manN})
    check('v241-A-CLASSMIX-T19-real-grader-record', [l for l, c, m in RESULTS if c == 'A-CLASSMIX'] == ['FAIL']
          and 'generic computation 12 > 1' in _msg('A-CLASSMIX'))
    _reset(); gate_classmix({'blueprint': _bpC, 'concept_map': {k: {kk: vv for kk, vv in v.items() if kk != 'grader_meta'}
                                                                 for k, v in _cmC.items()}, '_mockN': 2, 'manifest': _manN})
    check('v241-A-CLASSMIX-dormant-without-grader-meta', [l for l, c, m in RESULTS if c == 'A-CLASSMIX'] == ['OK']
          and 'dormant' in _msg('A-CLASSMIX'))
    _reset(); gate_subjband({'blueprint': _bpC, 'concept_map': _cmC, '_mockN': 2, 'manifest': _manN})
    check('v241-A-SUBJBAND-F11-string-grades', [l for l, c, m in RESULTS if c == 'A-SUBJBAND'] == ['FAIL'] and 'Easy 12/2' in _msg('A-SUBJBAND'))
    _cmC2 = {str(60 + i): {'subtopic_id': 'ic.m.a', 'grades': {'grader_1': b, 'grader_2': b}}
             for i, b in enumerate(['Easy'] * 2 + ['Medium'] * 7 + ['Hard'] * 3, start=1)}
    _reset(); gate_subjband({'blueprint': _bpC, 'concept_map': _cmC2, '_mockN': 2, 'manifest': _manN})
    check('v241-A-SUBJBAND-conformant-passes', [l for l, c, m in RESULTS if c == 'A-SUBJBAND'] == ['OK'])
    _specS = {'atoms': [{'id': 'fe', 'el': 'Fe', 'x': 0, 'y': 0, 'label': 'Fe2-'}, {'id': 'n', 'el': 'N', 'x': 1, 'y': 0},
                        {'id': 'o', 'el': 'O', 'x': 1.6, 'y': 0.8}], 'bonds': [['fe', 'n'], ['n', 'o']], 'angle_triples': [['fe', 'n', 'o']]}
    _reset(); gate_stemfig({'concept_map': {'30': {'stem_text': 'The Fe–N–O unit is linear (176 °); Fe(+2).', 'figures': [{'spec': _specS}]}}})
    check('v241-A-STEMFIG-T17', [l for l, c, m in RESULTS if c == 'A-STEMFIG'] == ['FAIL']
          and any('linear' in f['finding'] and 'metal' in f['finding'] for f in ITEM_FINDINGS if f['gate'] == 'A-STEMFIG'))
    _reset(); gate_shapemix({'blueprint': _bpA, 'concept_map': _cmA, '_mockN': 1, 'registry': {}})
    check('v237-A-SHAPEMIX-ignores-s2',
          [l for l, c, m in RESULTS if c == 'A-SHAPEMIX'] == ['OK'] and 'statement' not in _msg('A-SHAPEMIX'))
    _reset(); gate_shapemix({'blueprint': {'shape_target_per_paper': {'1': {'statement': {'floor': 1, 'cap': 3, 'target': 1, 'shape_rule': 's2'}}}}, 'concept_map': _cmA, '_mockN': 1})
    check('v237-A-SHAPEMIX-all-s2-is-DORMANT', [l for l, c, m in RESULTS if c == 'A-SHAPEMIX'] == ['OK'] and 'DORMANT' in _msg('A-SHAPEMIX'))
    # G5: a FAIL on a q2-stamped key emits WARN; an unstamped key is unchanged
    _srG = '--- Subtopic: X\nsubtopic_id: oc.a.1\nQUALITY (v2.59):\n  n: 2\n  shape_shares: {"product_prediction|none": 1.0}\n  rule.closeness_pct: q2\n'
    _srcG = {'concept_map': {'1': {'subtopic_id': 'oc.a.1'}}, 'section_rules_text': _srG, 'registry': {'question_index': []},
             'certificate': {'producer_release': '2026.11.03'}}
    _reset(); _qq_fail_or_amber('A-TEST', 'msg', _srcG, key='closeness_pct', q='1')
    _g5a = [l for l, c, m in RESULTS if c == 'A-TEST']
    _reset(); _qq_fail_or_amber('A-TEST', 'msg', _srcG, key='shape_shares', q='1')
    _g5b = [l for l, c, m in RESULTS if c == 'A-TEST']
    _reset(); _qq_fail_or_amber('A-TEST', 'msg', _srcG)
    _g5c = [l for l, c, m in RESULTS if c == 'A-TEST']
    check('v237-G5-stamped-key-warns-unstamped-unchanged', _g5a == ['WARN'] and _g5b == _g5c)
    check('v237-check8-mixed-rules',
          _bc37.verify_difficulty_obs('Medium', _o8r2, _QL37)[0] and _bc37.verify_difficulty_obs('Easy', _o8r1, _QL37)[0]
          and not _bc37.verify_difficulty_obs('Easy', _o8r2, _QL37)[0])
    # ---- v2.38 (GAP-2026-11-07): A-CONTENTLEVEL v5.94 decisions + A-DIFFGATE ----
    _cm38 = {'1': {'difficulty': 'Hard', 'difficulty_check': {'decision': 'carried_below', 'final_band': 'Hard'}},
             '2': {'difficulty': 'Medium', 'difficulty_check': {'decision': 'dl_dr3', 'final_band': 'Medium', 'dl_rung': 'DR3'}},
             '3': {'difficulty': 'Hard', 'difficulty_check': {'decision': 'dl_agree', 'final_band': 'Hard'}}}
    _reset(); gate_contentlevel({'concept_map': _cm38})
    check('v238-A-CONTENTLEVEL-accepts-dl-decisions', [l for l, c, m in RESULTS if c == 'A-CONTENTLEVEL'] == ['OK'])
    _reset(); gate_contentlevel({'concept_map': {'1': {'difficulty': 'Hard', 'difficulty_check': {'decision': 'dl_dr3', 'final_band': 'Medium'}}}})
    check('v238-A-CONTENTLEVEL-dr3-label-must-follow', [l for l, c, m in RESULTS if c == 'A-CONTENTLEVEL'] == ['FAIL'])
    _qs38 = [dict(_cm38[k], q=int(k)) for k in _cm38]
    _pg38 = {'status': 'PASS', 'target_plan': {'1': 'Hard', '2': 'Hard', '3': 'Hard'}, 'labels': ['Easy', 'Medium', 'Hard']}
    _reg38 = {'question_index': [{'paper_id': 'MOCK:M01', 'mock': 1, 'questions': _qs38,
                                  'difficulty_state': {'paper_gate': _pg38, 'schedule_original': {'Easy': 0, 'Medium': 0, 'Hard': 3}}}]}
    _reset(); gate_diffgate({'registry': _reg38, 'concept_map': {}, '_mockN': 1, 'paper_id': 'MOCK:M01'})
    check('v238-A-DIFFGATE-pass-with-dr3', [l for l, c, m in RESULTS if c == 'A-DIFFGATE'] == ['OK']
          and 'DR3' in _msg('A-DIFFGATE') and 'Q2' in _msg('A-DIFFGATE'))
    _qs38b = [dict(q) for q in _qs38]
    _qs38b[1] = {'q': 2, 'difficulty': 'Medium', 'difficulty_check': {'decision': 'agree', 'final_band': 'Medium'}}
    _reg38b = {'question_index': [dict(_reg38['question_index'][0], questions=_qs38b)]}
    _reset(); gate_diffgate({'registry': _reg38b, 'concept_map': {}, '_mockN': 1, 'paper_id': 'MOCK:M01'})
    check('v238-A-DIFFGATE-warns-below-without-dr3', [l for l, c, m in RESULTS if c == 'A-DIFFGATE'] == ['WARN']
          and 'Q2' in _msg('A-DIFFGATE') and 'recorded gate' in _msg('A-DIFFGATE'))
    _reg38c = {'question_index': [dict(_reg38['question_index'][0],
                                       difficulty_state={'paper_gate': _pg38, 'schedule_original': {'Easy': 1, 'Medium': 0, 'Hard': 2}})]}
    _reset(); gate_diffgate({'registry': _reg38c, 'concept_map': {}, '_mockN': 1, 'paper_id': 'MOCK:M01'})
    check('v238-A-DIFFGATE-warns-target-counts-moved', [l for l, c, m in RESULTS if c == 'A-DIFFGATE'] == ['WARN']
          and 'schedule_original' in _msg('A-DIFFGATE'))
    _reset(); gate_diffgate({'registry': {'question_index': [{'paper_id': 'MOCK:M01', 'mock': 1, 'questions': []}]},
                             'concept_map': {}, '_mockN': 1, 'paper_id': 'MOCK:M01'})
    check('v238-A-DIFFGATE-dormant-without-record', [l for l, c, m in RESULTS if c == 'A-DIFFGATE'] == ['OK']
          and 'dormant' in _msg('A-DIFFGATE'))
    _reset(); gate_diffgate({'registry': {'question_index': [{'paper_id': 'MOCK:M01', 'mock': 1, 'questions': 'x',
                                                              'difficulty_state': {'paper_gate': {'target_plan': {'1': 7}}}}]},
                             'concept_map': 5, '_mockN': 1, 'paper_id': 'MOCK:M01'})
    check('v238-A-DIFFGATE-hostile-input-never-raises', [l for l, c, m in RESULTS if c == 'A-DIFFGATE'] in (['OK'], ['WARN']))
    _reset()

    # ---- v2.39 (GAP-2026-11-08-DR3-QINDEX-CONFLICT, OD-2026-11-09) — every fixture names its defect ----
    import blueprint_core as _bc39
    _L39 = ['Easy', 'Medium', 'Hard']
    _o39 = {'qtype': 'mcq', 'question_class': 'C-COMPUTATIONAL', 'facets': ['C-COMPUTATIONAL'],
            'deduction_steps': 6, 'axiom_concepts': 3, 'speed_hack_exists': False, 'is_negative': False}
    _BP39 = dict(_QBP, difficulty_schedule=[{'mock': 1, 'simple': 0, 'medium': 0, 'hard': 2}])
    def _q39(qs, bp=_BP39):
        _reset()
        gate_qindex({'total_questions': 2, 'blueprint': bp, 'registry': _q_reg(qs), '_mockN': 1})
        return [(l, m) for l, c, m in RESULTS if c == 'A-QINDEX']
    # T13 — THE INCIDENT: a legacy DR3 row (label Medium, obs measuring Hard) passes checks 6 and 8
    _dr3row = {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Medium', 'difficulty_obs': dict(_o39),
               'difficulty_check': {'dl_rung': 'DR3', 'scheduled': 'Hard', 'review_controls': {'reviewer': 'Medium'}}}
    _hard1 = {'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Hard', 'difficulty_obs': dict(_o39)}
    _r13 = _q39([_hard1, _dr3row])
    check('v239-T13-legacy-dr3-with-obs-passes-checks-6-and-8 [v2.38-FAILS]', [l for l, _ in _r13] == ['OK'])
    # T14 — a DR3 label forged one band below its controls: FAIL + item finding naming the question
    _r14 = _q39([_hard1, dict(_dr3row, difficulty='Easy')])
    check('v239-T14-forged-dr3-fails-with-item', [l for l, _ in _r14] == ['FAIL'] and 'basis dr3' in _r14[0][1]
          and [f['q'] for f in ITEM_FINDINGS if f['gate'] == 'A-QINDEX-LABEL'] == ['2'])
    # v2.40 (GAP-2026-11-10 LAW-ORG-5): a 2026.11.10 paper is LB2-strict — an obs-only / forced row FAILS check 8,
    # a measured_exact row (two fresh blind grades + the recipe) passes
    def _q40(qs, bp=_BP39):
        _reset()
        gate_qindex({'total_questions': 2, 'blueprint': bp, '_mockN': 1, 'registry': {'question_index': [
            {'paper_id': 'MOCK:M01', 'qindex_cert': {'framework_release': '2026.11.10'}, 'questions': qs}]}})
        return [(l, m) for l, c, m in RESULTS if c == 'A-QINDEX']
    _pk40 = {'grader_1': {'context': 'fresh', 'sha256': 'a' * 64}, 'grader_2': {'context': 'fresh', 'sha256': 'b' * 64}}
    _ex40 = [_bc39.dl_set_label_basis_strict(dict(r, difficulty_check={}), 'measured_exact', _L39, 'Hard',
                                             {'grader_1': 'Hard', 'grader_2': 'Hard', 'recipe': True}, _pk40)[0]
             for r in (_hard1, dict(_hard1, q=2, subtopic_id='PHY.MECH.WORK'))]
    check('v240-strict-measured-exact-rows-pass', [l for l, _ in _q40(_ex40)] == ['OK'])
    _r40 = _q40([_ex40[0], dict(_hard1, q=2, subtopic_id='PHY.MECH.WORK')])
    check('v240-strict-obs-only-row-fails', [l for l, _ in _r40] == ['FAIL'] and 'strict_reject' in _r40[0][1]
          and [f['q'] for f in ITEM_FINDINGS if f['gate'] == 'A-QINDEX-LABEL'] == ['2'])
    check('v240-legacy-paper-unchanged', [l for l, _ in _q39([_hard1, dict(_hard1, q=2, subtopic_id='PHY.MECH.WORK')])] == ['OK'])
    # v2.45 (GAP-2026-11-19-S13-2F-LOOP P1, T-U3): check 9 is NOT APPLICABLE to count-free rows (modes ladder /
    # counted) — the incident's deterministic FAIL; a genuinely echoed author-counted paper still FAILs (control)
    def _q245(qs, mode=None):
        _reset()
        gate_qindex({'total_questions': len(qs), 'blueprint': {k: v for k, v in _QBP.items() if k != 'difficulty_schedule'},
                     '_mockN': 1, '_difficulty_mode': mode, 'registry': {'question_index': [
                         {'paper_id': 'MOCK:M01', 'qindex_cert': {'framework_release': '2026.11.10'}, 'questions': qs}]}})
        return [(l, m) for l, c, m in RESULTS if c == 'A-QINDEX']
    _lad245 = [_bc39.dl_set_label_basis_strict(
        {'q': i, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Hard', 'qtype': 'mcq', 'difficulty_mode': 'ladder',
         'difficulty_obs': {'qtype': 'mcq', 'mode': 'ladder'}, 'difficulty_check': {}},
        'measured_exact', _L39, 'Hard', {'grader_1': 'Hard', 'grader_2': 'Hard', 'recipe': True}, _pk40)[0]
        for i in range(1, 11)]
    _r245 = _q245(_lad245)
    check('v245-TU3-check9-not-applicable-on-ladder-rows [v2.44-FAILS]',
          'FAIL' not in [l for l, _ in _r245] and any('check 9 not applicable' in m for _, m in _r245))
    _lad245b = [dict(r, difficulty_mode=None) for r in _lad245]          # mode only on the record (older registry row)
    check('v245-TU3-check9-reads-record-mode', 'FAIL' not in [l for l, _ in _q245(_lad245b)])
    _echo245 = [dict(r, difficulty_mode=None, difficulty_obs=dict(_o39)) for r in _lad245]
    _re245 = _q245(_echo245)
    check('v245-TU3-check9-echo-control-still-fails', [l for l, _ in _re245] == ['FAIL']
          and 'check 9 (evidence diversity)' in _re245[0][1])
    check('v245-TU3-check9-paper-mode-flag', 'FAIL' not in [l for l, _ in _q245(_echo245, mode='ladder')])
    # HELD (owner 2026-11-10): a slot measured HARDER keeps its scheduled label — checks 6 AND 8 pass; the same row
    # without the recorded basis (a label below its own evidence) still FAILs check 8
    _BP39h = dict(_QBP, difficulty_schedule=[{'mock': 1, 'simple': 0, 'medium': 1, 'hard': 1}])
    _heldrow = _bc39.dl_set_label_basis({'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Medium', 'qtype': 'mcq',
                                         'difficulty_obs': dict(_o39)}, 'held', _L39, 'Medium', controls={'measured': 'Hard'})[0]
    check('v239-held-row-passes-checks-6-and-8', [l for l, _ in _q39([_hard1, _heldrow], bp=_BP39h)] == ['OK'])
    check('v239-unheld-lower-label-still-fails-check-8',
          [l for l, _ in _q39([_hard1, {k: v for k, v in _heldrow.items() if k != 'difficulty_check'}], bp=_BP39h)] == ['FAIL'])
    # T15 — an organic item under a BINDING L2 ruler whose L1 band differs: the L2 band decides (G5)
    _lv39 = {'rule': 'L1', 'composite': 5.0, 'cuts_list': [10.0, 60.0]}
    _l2row = {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Hard',
              'difficulty_obs': {'qtype': 'mcq', 'level': _lv39, 'l2': {'band': 'Hard', 'binding': True}}}
    check('v239-T15-l2-binding-row-passes [v2.38-FAILS]', [l for l, _ in _q39([_hard1, _l2row])] == ['OK'])
    check('v239-T15b-l2-advisory-row-still-fails', [l for l, _ in _q39([_hard1, dict(_l2row, difficulty_obs=dict(
        _l2row['difficulty_obs'], l2={'band': 'Hard', 'binding': False}))])] == ['FAIL'])
    # check 6 — a FORCED / SWAP row counts at its label; a wrong quota still FAILs
    _chx = _bc39.slot_chain_new(2, 'difficulty', 'Hard', rule='SC1')      # v2.40: a LEGACY (SC1) record
    for _i39 in range(40):
        _nx = _bc39.slot_chain_next(_chx)
        _chx = _nx['chain']
        if _nx['action'] in ('forced', 'done'):
            break
        _chx = _bc39.slot_chain_record(_chx, _nx['stage'], 'fail', sibling=_nx['sibling'])
    _frow, _fok, _ = _bc39.dl_set_label_basis(dict(_dr3row, difficulty='Medium', difficulty_check={}), 'forced', _L39, 'Hard',
                                              controls={'reviewer': 'Medium'}, chain=_chx)
    check('v239-forced-row-passes', _fok and [l for l, _ in _q39([_hard1, dict(_frow, q=2)])] == ['OK'])
    _r6 = _q39([_hard1, {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Medium'}])
    check('v239-check6-wrong-quota-still-fails', [l for l, _ in _r6] == ['FAIL'] and 'schedule quota' in _r6[0][1])
    # T16 — check 7 emits an item finding A-QINDEX-FLOOR (ladder RL)
    _BP7 = dict(_QBP, marking_scheme=[{'q_range': [1, 2], 'question_type': 'MSQ'}])
    _r7 = _q39([{'q': 1, 'subtopic_id': 'PHY.MECH.NEWTON', 'difficulty': 'Easy'},
                {'q': 2, 'subtopic_id': 'PHY.MECH.WORK', 'difficulty': 'Hard'}], bp=_BP7)
    check('v239-T16-check7-item-finding', [l for l, _ in _r7] == ['FAIL']
          and [f['q'] for f in ITEM_FINDINGS if f['gate'] == 'A-QINDEX-FLOOR'] == ['1']
          and _bc39.ladder_entry('A-QINDEX-FLOOR') == 'RL')
    # A-CONTENTLEVEL accepts the v5.96 decisions; an unknown decision still FAILs
    _reset(); gate_contentlevel({'concept_map': {'1': {'difficulty': 'Medium', 'difficulty_check': {'decision': 'dl_swap', 'final_band': 'Medium'}},
                                                 '2': {'difficulty': 'Hard', 'difficulty_check': {'decision': 'dl_forced', 'final_band': 'Hard'}}}})
    check('v239-A-CONTENTLEVEL-accepts-swap-forced', [l for l, c, m in RESULTS if c == 'A-CONTENTLEVEL'] == ['OK'])
    _reset(); gate_contentlevel({'concept_map': {'1': {'difficulty': 'Hard', 'difficulty_check': {'decision': 'dl_relabel', 'final_band': 'Hard'}}}})
    check('v239-A-CONTENTLEVEL-unknown-decision-fails', [l for l, c, m in RESULTS if c == 'A-CONTENTLEVEL'] == ['FAIL'])
    # T17 — REVIEW-COVERAGE-LAW: a record bound to a stale item_hash is an item finding (ladder RV)
    _h1, _h2 = 'a' * 64, 'b' * 64
    _rvA = {'key_agrees': True, 'confidence': 'high', 'reviewer': 'sub-agent', 'item_hash': _h1}
    _s17 = _src35(concept_map={'1': {'review': _rvA}, '2': {'review': dict(_rvA, item_hash='stale')}})
    _s17['_item_hashes'] = {'1': _h1, '2': _h2}
    _reset(); gate_review(_s17, _A35())
    check('v239-T17-stale-hash-coverage-item', _lv('A-REVIEW') == ['FAIL'] and _items('A-REVIEW-COVERAGE') == ['2']
          and 'delta review' in _msg('A-REVIEW') and _bc39.ladder_entry('A-REVIEW-COVERAGE') == 'RV')
    _s17ok = _src35(concept_map={'1': {'review': _rvA}, '2': {'review': dict(_rvA, item_hash=_h2)}})
    _s17ok['_item_hashes'] = {'1': _h1, '2': _h2}
    _reset(); gate_review(_s17ok, _A35())
    check('v239-T17-bound-hashes-ok', _lv('A-REVIEW') == ['OK'])
    # v2.40 (GAP-2026-11-10 LAW-ORG-7): on a 2026.11.10 paper a key needs key_votes.unanimous; majority / NOT_RUN = item defect
    _QQ_E40 = dict(_QQ_ENTRY, qindex_cert=dict(_QQ_ENTRY['qindex_cert'], framework_release='2026.11.10'))
    _s40 = _src35(concept_map={'1': {'review': dict(_rvA, item_hash=None), 'key_votes': {'unanimous': True}},
                               '2': {'review': dict(_rvA, item_hash=None, certified_by='majority'),
                                     'key_votes': {'unanimous': False}}})
    _s40['registry'] = {'question_index': [_QQ_E40]}
    _reset(); gate_review(_s40, _A35())
    check('v240-strict-review-majority-is-item-defect', _lv('A-REVIEW') == ['FAIL'] and _items('A-REVIEW') == ['2'])
    _s40ok = _src35(concept_map={'1': {'review': dict(_rvA, item_hash=None), 'key_votes': {'unanimous': True}},
                                 '2': {'review': dict(_rvA, item_hash=None), 'key_votes': {'unanimous': True}}})
    _s40ok['registry'] = {'question_index': [_QQ_E40]}
    _reset(); gate_review(_s40ok, _A35())
    check('v240-strict-review-unanimous-ok', _lv('A-REVIEW') == ['OK'])
    _s40nr = _src35(concept_map={'1': {'review': {'status': 'NOT_RUN', 'reason': 'x'}, 'key_votes': {'unanimous': True}},
                                 '2': {'review': dict(_rvA, item_hash=None), 'key_votes': {'unanimous': True}}})
    _s40nr['registry'] = {'question_index': [_QQ_E40]}
    _reset(); gate_review(_s40nr, _A35())
    check('v240-strict-review-not-run-is-item-defect', _lv('A-REVIEW') == ['FAIL'] and _items('A-REVIEW') == ['1'])
    # v2.42 (GAP-2026-11-14-BATCH-COMPLETE; OD-2026-11-14 R1 / R5 / R9): three-solver unanimous, adjudicated and re-keyed
    # keys pass when decided_key = the delivered key; a disclosed key is AMBER; a re-key to another key than the one
    # delivered, panel and majority stay item defects; a 2-solver unanimous record of 2026.11.10-15 (no rule) still passes
    _QQ_E41 = dict(_QQ_ENTRY, qindex_cert=dict(_QQ_ENTRY['qindex_cert'], framework_release='2026.11.16'))
    _kv3 = {'unanimous': True, 'solver_1': 2, 'solver_2': 2, 'solver_3': 2, 'rule': 'BC1', 'decided_key': 2}
    _rvB = dict(_rvA, item_hash=None, reviewer='batch', rule='BC1')
    _s41 = _src35(concept_map={'1': {'review': dict(_rvB, certified_by='unanimous'), 'key_votes': _kv3},
                               '2': {'review': dict(_rvB, certified_by='rekey'),
                                     'key_votes': {'unanimous': False, 'adjudicated': True, 'decided_key': 3,
                                                   'certified_by': 'rekey', 'rule': 'BC1'}}},
                  answers={'1': 2, '2': 3})
    _s41['registry'] = {'question_index': [_QQ_E41]}
    _reset(); gate_review(_s41, _A35())
    check('v242-bc-unanimous-and-rekey-pass', _lv('A-REVIEW') == ['OK'])
    _s41b = _src35(concept_map={'1': {'review': dict(_rvB, certified_by='adjudicated'),
                                      'key_votes': {'adjudicated': True, 'decided_key': 2, 'rule': 'BC1'}},
                                '2': {'review': dict(_rvB, certified_by='rekey'),
                                      'key_votes': {'adjudicated': True, 'decided_key': 3, 'rule': 'BC1'}}},
                   answers={'1': 2, '2': 4})
    _s41b['registry'] = {'question_index': [_QQ_E41]}
    _reset(); gate_review(_s41b, _A35())
    check('v242-bc-rekey-must-equal-delivered-key', _lv('A-REVIEW') == ['FAIL'] and _items('A-REVIEW') == ['2'])
    _s41r = _src35(concept_map={'1': {'review': dict(_rvB, certified_by='rekey'),
                                      'key_votes': {'adjudicated': True, 'decided_key': 3, 'rule': 'BC1'}},
                                '2': {'review': dict(_rvB, certified_by='adjudicated'),
                                      'key_votes': {'adjudicated': True, 'decided_key': None, 'rule': 'BC1'}}})
    _s41r['registry'] = {'question_index': [_QQ_E41]}
    _reset(); gate_review(_s41r, _A35())
    check('v242-bc-registry-only-trusts-the-decided-key', _lv('A-REVIEW') == ['FAIL'] and _items('A-REVIEW') == ['2'])
    _s41c = _src35(concept_map={'1': {'review': dict(_rvB, certified_by='unanimous'), 'key_votes': _kv3},
                                '2': {'review': dict(_rvB, certified_by='disclosed', confidence='low'),
                                      'key_votes': {'adjudicated': True, 'decided_key': 3, 'certified_by': 'disclosed',
                                                    'rule': 'BC1'}}},
                   answers={'1': 2, '2': 3})
    _s41c['registry'] = {'question_index': [_QQ_E41]}
    _reset(); gate_review(_s41c, _A35())
    check('v242-bc-disclosed-is-amber', _lv('A-REVIEW') == ['WARN'] and 'Q2' in str(RESULTS))
    _s41d = _src35(concept_map={'1': {'review': dict(_rvB, certified_by='unanimous'),
                                      'key_votes': dict(_kv3, solver_3=None)},
                                '2': {'review': dict(_rvB, certified_by='panel'), 'key_votes': {'unanimous': True}}},
                   answers={'1': 2, '2': 3})
    _s41d['registry'] = {'question_index': [_QQ_E41]}
    _reset(); gate_review(_s41d, _A35())
    check('v242-bc-two-solver-bc1-and-panel-are-defects', _lv('A-REVIEW') == ['FAIL'] and _items('A-REVIEW') == ['1', '2'])
    # A-FIGRECORD: dormant on an older paper; on a BC1 paper an organic structure picture needs figure_dicts
    _reset(); gate_figrecord(_src35(concept_map={'1': {'organic': True, 'figure_files': ['a.png']}}))
    check('v242-figrecord-dormant-pre-bc', _lv('A-FIGRECORD') == ['OK'])
    _sfr = _src35(concept_map={'1': {'organic': True, 'figure_files': ['a.png'], 'key_votes': {'rule': 'BC1'}},
                               '2': {'organic': True, 'figure_files': ['b.png'],
                                     'figure_dicts': [{'file': 'b.png', 'smiles': 'CCO'}]},
                               '3': {'organic': True, 'figure_files': ['c.png'], 'object_type': 'ir_spectrum'}})
    _reset(); gate_figrecord(_sfr)
    check('v242-figrecord-fails-missing-record', _lv('A-FIGRECORD') == ['FAIL'] and _items('A-FIGRECORD') == ['1'])
    _s17leg = _src35(concept_map={'1': {'review': {'key_agrees': True}}, '2': {'review': {'key_agrees': True}}})
    _s17leg['_item_hashes'] = {'1': _h1, '2': _h2}
    _reset(); gate_review(_s17leg, _A35())
    check('v239-T17-legacy-records-coverage-dormant', _lv('A-REVIEW') == ['OK'])
    # certified_by 'panel' is re-derived from the recorded panel; 'majority' needs an exhausted dispute chain
    _pan = [dict(_rvA), dict(_rvA), dict(_rvA, key_agrees=False)]
    _s_pan = _src35(concept_map={'1': {'review': dict(_rvA, key_agrees=None, certified_by='panel'), 'review_history': _pan},
                                 '2': {'review': dict(_rvA)}})
    _reset(); gate_review(_s_pan, _A35())
    check('v239-panel-majority-certifies', _lv('A-REVIEW') == ['OK'])
    _s_pan_bad = _src35(concept_map={'1': {'review': dict(_rvA, key_agrees=None, certified_by='panel'),
                                           'review_history': [dict(_rvA, key_agrees=False)] * 2 + [dict(_rvA)]},
                                     '2': {'review': dict(_rvA)}})
    _reset(); gate_review(_s_pan_bad, _A35())
    check('v239-panel-declared-without-majority-fails', _lv('A-REVIEW') == ['FAIL'] and _items('A-REVIEW') == ['1'])
    _chd = _bc39.slot_chain_new(1, 'dispute')
    for _i39 in range(40):
        _nx = _bc39.slot_chain_next(_chd)
        _chd = _nx['chain']
        if _nx['action'] in ('majority', 'done'):
            break
        _chd = _bc39.slot_chain_record(_chd, _nx['stage'], 'fail', sibling=_nx['sibling'])
    _s_maj = _src35(concept_map={'1': {'review': dict(_rvA, key_agrees=None, certified_by='majority', chain=_chd, agree=2, n=5)},
                                 '2': {'review': dict(_rvA)}})
    _reset(); gate_review(_s_maj, _A35())
    check('v239-majority-after-exhausted-chain-is-amber', _lv('A-REVIEW') == ['WARN'] and 'AMBER' in _msg('A-REVIEW') and '2/5' in _msg('A-REVIEW'))
    _s_maj_bad = _src35(concept_map={'1': {'review': dict(_rvA, key_agrees=None, certified_by='majority',
                                                          chain=_bc39.slot_chain_new(1, 'dispute'))}, '2': {'review': dict(_rvA)}})
    _reset(); gate_review(_s_maj_bad, _A35())
    check('v239-majority-without-exhaustion-fails', _lv('A-REVIEW') == ['FAIL'])
    # DISCLOSED — an exhausted quality chain turns that item's FAIL into AMBER; an unexhausted one does not
    _chq = _bc39.slot_chain_new(1, 'quality')
    for _i39 in range(40):
        _nx = _bc39.slot_chain_next(_chq)
        _chq = _nx['chain']
        if _nx['action'] in ('amber', 'done'):
            break
        _chq = _bc39.slot_chain_record(_chq, _nx['stage'], 'fail', sibling=_nx['sibling'])
    _chq = _bc39.slot_chain_finish(_chq, 'amber', gates=['A-OPTDISTINCT'])
    def _disc_run(chain):
        _reset()
        _item('A-OPTDISTINCT', '1', 'x')
        _fail('A-OPTDISTINCT', 'ITEM DEFECT Q1')
        _lb_reconcile_disclosed({'concept_map': {'1': {'quality_status': 'DISCLOSED(A-OPTDISTINCT)', 'slot_chain': chain}}})
        return [l for l, c, m in RESULTS if c == 'A-OPTDISTINCT'], set(DISCLOSED_ITEMS), _msg('A-OPTDISTINCT')
    _dok, _dset, _dmsg = _disc_run(_chq)
    _dno, _dset2, _ = _disc_run(_bc39.slot_chain_new(1, 'quality'))
    check('v239-disclosed-exhausted-is-amber', _dok == ['WARN'] and _dset == {'1'} and 'AMBER — DISCLOSED' in _dmsg)
    check('v239-disclosed-unexhausted-still-fails', _dno == ['FAIL'] and _dset2 == set())
    # REGISTRY-ONLY final audit (no sidecar): the committed slot_chain (final_assembly v1.15) and the panel records
    # carried in the review re-derive the disclosure / the panel certification — never a FAIL for want of the sidecar
    _reg_only = {'registry': {'question_index': [dict(_QQ_ENTRY, questions=[
        {'q': 1, 'difficulty': 'Hard', 'quality_status': 'DISCLOSED(A-OPTDISTINCT)', 'slot_chain': _chq}])]}, '_mockN': 1}
    _reset(); _item('A-OPTDISTINCT', '1', 'x'); _fail('A-OPTDISTINCT', 'ITEM DEFECT Q1')
    _lb_reconcile_disclosed(_reg_only)
    check('v239-disclosed-from-registry-only', [l for l, c, m in RESULTS if c == 'A-OPTDISTINCT'] == ['WARN']
          and DISCLOSED_ITEMS == {'1'} and 'slot_chain' in _QQ_V590_FIELDS)
    _s_pan_reg = _src35(concept_map={'1': {'review': dict(_rvA, key_agrees=None, certified_by='panel', panel=_pan)},
                                     '2': {'review': dict(_rvA)}})
    _reset(); gate_review(_s_pan_reg, _A35())
    check('v239-panel-from-review-records-certifies', _lv('A-REVIEW') == ['OK'])
    _s_pan_reg_bad = _src35(concept_map={'1': {'review': dict(_rvA, key_agrees=None, certified_by='panel',
                                                              panel=[dict(_rvA, key_agrees=False)] * 2 + [dict(_rvA)])},
                                         '2': {'review': dict(_rvA)}})
    _reset(); gate_review(_s_pan_reg_bad, _A35())
    check('v239-panel-from-review-records-without-majority-fails', _lv('A-REVIEW') == ['FAIL'])
    # ESCALATE — only at the sweep cap, only non-INFRA, only paper-level
    def _esc_run(gates, sweep, code='A-SEQ', with_item=False):
        _reset()
        if with_item:
            _item(code, '3', 'x')
        _fail(code, 'missing=[3]')
        _lb_escalate_paper(gates, sweep)
        return [l for l, c, m in RESULTS if c == code]
    check('v239-escalate-at-cap', _esc_run('A-SEQ', _bc39.S13_2F_MAX_SWEEPS) == ['WARN']
          and 'AMBER — ESCALATED' in RESULTS[-1][2])
    check('v239-escalate-not-before-cap', _esc_run('A-SEQ', _bc39.S13_2F_MAX_SWEEPS - 1) == ['FAIL']
          and _esc_run('A-SEQ', None) == ['FAIL'] and _esc_run('', 9) == ['FAIL'])
    check('v239-escalate-never-infra-or-item', _esc_run('A-GATEERROR', 9, code='A-GATEERROR') == ['FAIL']
          and _esc_run('A-SEQ', 9, with_item=True) == ['FAIL'])
    # block hash — text and image both bind it
    class _B39:
        def __init__(self, t, img):
            self.qnum, self.paras, self.tables, self.images = 1, [], [], [{'part': img}]
            self._t = t
    _pt0 = para_text
    try:
        globals()['para_text'] = lambda p: p
        _b1 = _B39('x', 'image1.png'); _b1.paras = ['Q.1 stem']
        _b2 = _B39('x', 'image1.png'); _b2.paras = ['Q.1 stem changed']
        _b3 = _B39('x', 'image2.png'); _b3.paras = ['Q.1 stem']
        check('v239-block-hash-binds-text-and-image', _block_item_hash(_b1) != _block_item_hash(_b2)
              and _block_item_hash(_b1) != _block_item_hash(_b3) and len(_block_item_hash(_b1)) == 64)
    finally:
        globals()['para_text'] = _pt0
    _reset()

    print(f'SELF-TEST: {passed}/{total} PASS' if passed == total
          else f'SELF-TEST: {passed}/{total} PASS  (FAILURES: {fails})')
    return 0 if passed == total else 1


def main():
    ap = argparse.ArgumentParser(description='Universal exam-agnostic Part-A mock auditor')
    ap.add_argument('docx', nargs='?', help='the Mock[N]_Create.docx to audit')
    ap.add_argument('--blueprint'); ap.add_argument('--rules')
    ap.add_argument('--manifest');  ap.add_argument('--registry')
    ap.add_argument('--profile', help='[ExamCode]_difficulty_profile.json (A-DPROFILE; v2.21)')
    ap.add_argument('--style-profile', dest='style_profile',
                    help='[ExamCode]_style_profile.json (A-STYLE twin; v2.26 GAP-2026-08-29)')
    ap.add_argument('--pyq-index', dest='pyq_index',
                    help='[ExamCode]_pyq_index.json (A-PYQDIST twin; v2.26)')
    ap.add_argument('--stimulus-profile', dest='stimulus_profile',
                    help='[ExamCode]_stimulus_profile.json (A-BLOCK; v2.30)')
    ap.add_argument('--fig-manifest', dest='fig_manifest',
                    help='[ExamCode]_fig_manifest.json (v2.32, E19): the Step-7 sidecar for a '
                         'paper not yet committed; arms A-FIGPROFILE / A-FIGTYPE-KIND per batch.')
    ap.add_argument('--mockN', type=int)
    ap.add_argument('--item-hashes', dest='item_hashes',
                    help='v2.39: write {q: bc.item_hash} of every delivered question block (REVIEW-COVERAGE-LAW).')
    ap.add_argument('--item-texts', dest='item_texts',
                    help='v2.42: write {q: block text} (whitespace-normalised) — Create S4-7 STEP A3 (bc_bind_batch).')
    ap.add_argument('--escalate-paper', dest='escalate_paper',
                    help='v2.39: comma list of paper-level gates S13-2F escalates to AMBER at its sweep cap.')
    ap.add_argument('--sweep', dest='sweep', type=int, help='v2.39: the S13-2F sweep number (with --escalate-paper).')
    ap.add_argument('--escalate-early', dest='escalate_early', action='store_true',
                    help='v2.45 (P3): honour --escalate-paper before the sweep cap (the engine found a fixed point or '
                         'reached S13_2F_TOTAL_CAP).')
    ap.add_argument('--difficulty-mode', dest='difficulty_mode',
                    help='v2.45 (GAP-2026-11-19-S13-2F-LOOP P1): the paper\'s frozen difficulty mode (batch_state); '
                         'A-QINDEX check 9 is not applicable in a count-free mode (ladder / counted).')
    # v2.34 GAP-2026-11-02 — S13-2F pre-commit item sweep + certificate
    ap.add_argument('--phase', choices=('precommit', 'final'), default='final',
                    help='precommit = S13-2F item sweep (before S13-4 commit); final = S13-4c')
    ap.add_argument('--item-findings', dest='item_findings',
                    help='write the per-question item findings (ladder worklist) as JSON')
    ap.add_argument('--write-certificate', dest='write_certificate',
                    help='S13-2F: write the item-sweep certificate when no item finding remains')
    ap.add_argument('--certificate', dest='certificate',
                    help='S13-4c: the S13-2F certificate; A-CERT verifies the docx is unchanged')
    ap.add_argument('--through-q', dest='through_q', type=int,
                    help='PARTIAL-PAPER MODE (v2.23): audit an intermediate batch '
                         'as complete through Q.N — structural gates measure '
                         'against 1..N, unreached sections are skipped-and-named, '
                         'Final-Assembly gates (A-QINDEX, A-DGATE) report dormant. '
                         'S4-7 STEP B passes the last Q of the cumulative docx.')
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--audit-state', dest='audit_state',
                    help='Phase-3 COMPLETION GATE (S5-1A): validate the audit_state ledger '
                         '+ evidence artefacts (C1-C7). Use with --final.')
    ap.add_argument('--key', dest='key',
                    help='optional answer_key.json (concept_map) — normally NOT delivered (S0-1).')
    ap.add_argument('--self-test', action='store_true', dest='self_test')
    ap.add_argument('--layer1-report', dest='layer1_report', metavar='PATH',
                    help='v2.53 (R1.3.3 T-6): write the Create S4-11 Layer-1 checklist + this audit to PATH (the STEP D gate '
                         'report file) and print its summary. Never changes the exit code.')
    # C1 (v2.15) — cross-session checkpoint. /home/claude does not survive a
    # session boundary, so an audit that spans sessions must carry its ledger AND
    # its evidence with it or S5-1A C5/C6 can never certify.
    ap.add_argument('--make-checkpoint', dest='make_checkpoint',
                    help='write a portable checkpoint zip (needs --audit-state; '
                         'pass the docx to bind the bundle to this paper).')
    ap.add_argument('--restore-checkpoint', dest='restore_checkpoint',
                    help='verify + unpack a checkpoint zip (needs --into).')
    ap.add_argument('--into', dest='into',
                    help='destination directory for --restore-checkpoint.')
    # D4 (v2.16) — P3.5 vision probe. Vision is a DECLARED dependency: RA-4 makes it
    # load-bearing for C6/C7 and therefore for delivery, yet nothing checked it. An
    # outage was discovered after hours of work; this makes it a one-minute fact.
    ap.add_argument('--vision-probe', dest='vision_probe', metavar='EVIDENCE_DIR',
                    help='P3.5: render the probe card into EVIDENCE_DIR/montages.')
    ap.add_argument('--vision-probe-verify', dest='vision_verify', metavar='EVIDENCE_DIR',
                    help='P3.5: verify reported glyphs; needs --glyphs (and --audit-state '
                         'to record the per-batch result).')
    ap.add_argument('--dossier', dest='dossier',
                    help='Tier-A Step-7 fact dossier ([ExamCode]_M[N]_audit_dossier.json). '
                         'Facts only; refused if it carries answers or any judgment key.')
    ap.add_argument('--glyphs', dest='glyphs', help='the glyphs actually SEEN in the probe.')
    ap.add_argument('--batch', dest='batch', type=int, help='batch number for the probe record.')
    args = ap.parse_args()
    if args.self_test:
        sys.exit(self_test())
    if args.make_checkpoint:
        if not args.audit_state:
            ap.error('--make-checkpoint requires --audit-state')
        try:
            man = make_checkpoint(args.audit_state, args.make_checkpoint,
                                  docx_path=args.docx, mockN=args.mockN)
        except CheckpointError as e:
            print(f'CHECKPOINT: REFUSED — {e}'); sys.exit(1)
        print(f"CHECKPOINT: WRITTEN {os.path.basename(args.make_checkpoint)} "
              f"(mock {man.get('mock')}, batches {man.get('batches_done')}/"
              f"{man.get('K')}, {man.get('ledger_entries')} ledger entr(ies), "
              f"{man.get('evidence_files')} evidence file(s))")
        sys.exit(0)
    if args.vision_probe:
        png, meta = make_vision_probe(args.vision_probe, batch=args.batch)
        if str(meta.get('render')).startswith('P3.5-RENDER-FAIL'):
            print(f'VISION-PROBE: {meta["render"]} — ENVIRONMENT WARN, not a vision '
                  f'verdict (E4.5). Do NOT infer an outage from this.')
            sys.exit(0)
        print(f'VISION-PROBE: WRITTEN {png} — view it and re-run with '
              f'--vision-probe-verify <evidence_dir> --glyphs <what you saw>. '
              f'The expected glyphs are stored ONLY as a salted hash, so reporting '
              f'them requires actually seeing the card.')
        sys.exit(0)
    if args.vision_verify:
        if args.glyphs is None:
            ap.error('--vision-probe-verify requires --glyphs')
        rec = verify_vision_probe(args.vision_verify, args.glyphs)
        if args.batch is not None:
            rec['batch'] = args.batch
        if args.audit_state and os.path.exists(args.audit_state):
            with open(args.audit_state, encoding='utf-8') as fh:
                _st = json.load(fh)
            _sl = _st.setdefault('session_log', {})
            _vp = _sl.setdefault('vision_probe', [])
            if isinstance(_vp, dict):
                _vp = [_vp]
            _vp.append(rec); _sl['vision_probe'] = _vp
            with open(args.audit_state, 'w', encoding='utf-8') as fh:
                json.dump(_st, fh, indent=1, ensure_ascii=False)
        if rec['status'] == 'OK':
            print(f'VISION-PROBE: OK (batch {rec.get("batch")}) — §7 Layer-B viewing '
                  f'is healthy; normal operation.')
        elif rec['status'] == 'RENDER-FAIL':
            print(f'VISION-PROBE: {rec["reason"]} — ENVIRONMENT WARN, not a vision verdict.')
        else:
            print('P3.5 VISION PROBE FAILED — §7 Layer-B viewing is unavailable. The audit '
                  'WILL run and WILL deliver, but every figural item audited under this '
                  'outage carries view-unavailable (RA-4 v2.16) and the paper certifies as '
                  'CERTIFIED-DEGRADED (VISION) with an F1 AMBER footer and a §R13 '
                  'limitation. NOT a hard stop. Re-run on a session with a working view '
                  'tool for full coverage.')
        sys.exit(0)
    if args.restore_checkpoint:
        if not args.into:
            ap.error('--restore-checkpoint requires --into')
        try:
            man, stp, evd = restore_checkpoint(args.restore_checkpoint, args.into,
                                               docx_path=args.docx, mockN=args.mockN)
        except CheckpointError as e:
            print(f'CHECKPOINT: REFUSED — {e}'); sys.exit(1)
        print(f"CHECKPOINT: RESTORED (mock {man.get('mock')}, batches "
              f"{man.get('batches_done')}/{man.get('K')}, "
              f"{man.get('ledger_entries')} ledger entr(ies), "
              f"{man.get('evidence_files')} evidence file(s)) -> {stp}")
        sys.exit(0)
    if not args.docx:
        ap.error('docx path required (or use --self-test)')
    sys.exit(run_audit(args))


if __name__ == '__main__':
    main()
