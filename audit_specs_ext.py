#!/usr/bin/env python3
"""
audit_specs_ext.py — SUPPLEMENTARY deep auditor for the framework spec corpus.

This does NOT replace validate_framework_md.py (Checks A-U). It adds five check
families targeting bug classes that A-U cannot structurally reach — each one
derived from a real defect that reached a delivered spec:

  V-SYNC     Cross-file sync-rule parity. When a spec declares a CROSS-FILE SYNC
             RULE binding an artifact (function / regex) to a copy in another
             file, verify the copies are byte-identical NOW. A sync rule that is
             only prose is a promise; this makes it enforceable.
             EXEMPTION (2026-07-29): a DELEGATION ADAPTER — a copy whose whole
             body calls or aliases the canonical copy — is skipped: its parity
             holds by construction, and byte-comparing it false-fires.
             (Motivating risk: E-9/E-10 in MockTestAnalyse vs blueprint_core
             Cluster E; DATE_TAG_RE in PYQFormat §4 vs PYQDeliver §4A.)

  W-DECISION Decision-ID (D1..Dn) integrity: defined exactly once, every
             reference resolves, superseding is declared on both ends, and no
             live section cites a SUPERSEDED decision as authoritative.
             (Motivating defect class: D4 hardcode superseded by D11.)

  X-NUMBER   Numbered-list contiguity inside a section (edge cases, tiers,
             inputs): 1..N with no gaps, no duplicates, no restarts.
             (Motivating defect class: appended edge cases silently colliding.)

  Y-CONFIG   Config-field declaration contract: any exam_config field READ in a
             spec must be DECLARED in that spec's input contract.
             (Motivating defect: PYQDeliver v1.2 read exam_config.marks_default
             but declared it nowhere — found only by manual line audit.)

  Z-VERSION  Full 3-part semantic version comparison. validate_framework_md.py
             captures v(\\d+\\.\\d+) only, so a patch component is TRUNCATED:
             a header/changelog disagreement in the third component (v2.24.9 vs
             v2.24.10) is invisible to Check C. This closes that blind spot.

  SPEC-BUDGET   A route above SPEC_BUDGET_BYTES must declare a read set.

  SPEC-CAPACITY Per route and session class, the estimated read (bytes/2.3, measured
             2026-11-06) must fit SESSION_BUDGET.json read_cap_tokens — the context a
             session holds before it silently compacts away the spec it read.
             (Motivating defect: GAP-2026-11-06-STEP7-SPEC-READ-CAPACITY.)

Exit code 0 iff zero issues. Pure stdlib.
"""

import math
import re
import sys
import json
import os
from collections import Counter, defaultdict

ISSUES = []



def _fenced_python(text):
    """Every ```python fence, line-scanned.

    GAP-2026-08-20. The non-greedy regex this replaces ended its capture at the FIRST
    ``` in the body, so a fence containing a triple backtick inside a docstring was cut
    mid-string and the remainder was discarded by the caller's parse guard. It hid
    Framework_MockTestAnalyse.md's entire S8-1 Drive transport contract from every
    check in this file. Same fix as audit_deep.py and audit_sync.py, same release.
    """
    out, cur = [], None
    for line in text.split('\n'):
        stripped = line.strip()
        if cur is None:
            if stripped == '```python':
                cur = []
            continue
        if stripped == '```':
            out.append('\n'.join(cur))
            cur = None
        else:
            cur.append(line)
    return out

def add(check, path, msg):
    ISSUES.append((check, os.path.basename(path), msg))


# ─────────────────────────────────────────────────────────────────────────────
# V-SYNC — cross-file sync-rule parity
# ─────────────────────────────────────────────────────────────────────────────
def _extract_named_defs(text):
    """{func_name: body} for every top-level `def` in any python fence or raw .py."""
    out = {}
    # raw python file OR fenced blocks — normalise to a list of code strings
    blocks = _fenced_python(text)
    if not blocks:
        blocks = [text]
    for b in blocks:
        for m in re.finditer(r'^(def (\w+)\(.*?)(?=^\S|\Z)', b, re.S | re.M):
            out.setdefault(m.group(2), m.group(1).rstrip())
    return out


def _extract_named_assigns(text):
    """{CONST_NAME: rhs} for module-level `NAME = re.compile(...)`-style assigns."""
    out = {}
    blocks = _fenced_python(text) or [text]
    for b in blocks:
        for m in re.finditer(r'^([A-Z][A-Z0-9_]+)\s*=\s*(re\.compile\(.*?\)|.+?)$',
                             b, re.S | re.M):
            name = m.group(1)
            if name in out:
                continue
            # for re.compile, capture through the balanced closing paren
            if m.group(2).startswith('re.compile('):
                seg = b[m.start(2):]
                depth, end = 0, None
                for i, ch in enumerate(seg):
                    if ch == '(':
                        depth += 1
                    elif ch == ')':
                        depth -= 1
                        if depth == 0:
                            end = i + 1
                            break
                if end:
                    out[name] = seg[:end]
            else:
                out[name] = m.group(2).strip()
    return out


def _is_delegation_adapter(body, art):
    """True when this copy's entire job is to CALL the canonical copy.

    2026-07-29 (follow-up recorded 2026.07.26.2): after GAP-2026-07-25-002 and
    GAP-2026-07-26-002 the spec-side copies of shared functions became thin
    adapters — `return bc.score_difficulty(...)`, `is_option = corpus_io.is_option`.
    Their bodies legitimately DIFFER from the engine's canonical body: parity is
    satisfied BY CONSTRUCTION (there is only one implementation to diverge from),
    not by byte identity. Comparing bytes here false-fired on every adapter
    (measured: determine_strip_mode + score_difficulty in MockTestAnalyse).
    An adapter is recognised and skipped, never byte-compared.
    """
    if not body:
        return False
    pat_call = r'\breturn\s+[A-Za-z_][\w.]*\.' + re.escape(art) + r'\s*\('
    pat_alias = r'^\s*' + re.escape(art) + r'\s*=\s*[A-Za-z_][\w.]*\.' + re.escape(art) + r'\s*$'
    return bool(re.search(pat_call, body) or re.search(pat_alias, body, re.M))


# Policy threshold (owner decision D1). Set where the corpus actually splits: every
# PYQ-phase trigger is far below it; the batched multi-session steps sit above it
# (measured 2026-11-06: MockCreate/TestCreate 973,535 B, MockBlueprint 550,478 B,
# PYQExtract 425,167 B). It decides only WHETHER a route must declare a read set; how
# much a session can actually hold is SPEC-CAPACITY's question (SESSION_BUDGET.json).
SPEC_BUDGET_BYTES = 250_000

# SPEC-CAPACITY (GAP-2026-11-06-STEP7-SPEC-READ-CAPACITY). The measured numbers live in
# SESSION_BUDGET.json beside routes.json. rotate_tokens must keep a margin below the
# measured silent-compaction point: opus-5-5 compacted at ~790,000 tok with no notice,
# so a worker rotated at 85% of the floor never reaches it.
SESSION_BUDGET_FILE = 'SESSION_BUDGET.json'
ROTATE_MARGIN = 0.85
# The independent reviewer (Framework_MockTestCreate.md S13-2G REVIEWER BRIEF) reads this spec
# "IN FULL (sed -n in bash)" — one tool result. Above one read chunk that result is diverted
# to a file the reviewer cannot read back whole (measured 2026-11-06), and the review would
# run without its specification. So it must stay within ONE read chunk.
SINGLE_READ_SPECS = ('Framework_MockReview.md',)

# RATCHET BASELINE — the same idiom as spec_name_audit_baseline.json. These routes are
# already over the threshold at 2026.08.15.9 and are KNOWN, SCOPED and DEFERRED: the
# read-set work for them is the next wave, and failing the build for them today would
# block a release that fixes the step actually on fire. What the ratchet guarantees is
# that NO NEW route may cross the threshold unnoticed, and that a route which has a
# read set can never lose it — both of those still fail the build.
#
# THE ONLY LEGITIMATE EDIT TO THIS LIST IS A DELETION. Adding a name to silence a new
# finding is the move this baseline exists to make visible, not to enable.
#   MockCreate / TestCreate  — Framework_MockTestCreate.md, 8,089 lines / 510,969 B,
#                              batched and multi-session: G-1 and G-4 apply unchanged.
#   MockBlueprint            — Framework_Blueprint.md, 6,901 lines / 367,480 B.
#   PYQPrepare/PYQScan/PYQCount — step file + Framework_PYQCore.md (now 1,993 lines
#                              after EC-P40..EC-P43) + Framework_DeliveryFooter.md.
#                              Single-session steps, so the cost is paid once per run
#                              rather than once per paper; lower priority, still real.
# SPEC_BUDGET_BASELINE — RETIRED at 2026.08.22.7 (STEP6-READ-SET). The ratchet
# went {MockBlueprint, MockCreate, TestCreate} -> {MockBlueprint} (2026.08.22.5)
# -> EMPTY, and an empty exemption set is not kept as code: a suppression
# container with no members is the most attractive thing in the repo to quietly
# refill. The SPEC-BUDGET gate below is now UNCONDITIONAL — every route above
# SPEC_BUDGET_BYTES must carry a generated read set (has_read_set in
# SPEC_SECTIONS.json). A future over-threshold route has exactly two lawful
# exits, both named in the finding text: declare a read set, or move fences into
# a routed engine. There is no third door.
# RATCHETED DOWN at 2026.08.15.14 — the first deletions since the baseline was
# created. PYQCount (253,145 -> 237,140 B), PYQPrepare (258,251 -> 242,871) and
# PYQScan (260,072 -> 246,819) fell below SPEC_BUDGET_BYTES when the superseded
# changelog entries moved to SPEC_HISTORY.md, so they no longer need an exemption
# and now fail the build if they ever cross back. This is the mechanism working as
# designed: a debt paid down, not an allowance widened.


def check_v_sync(texts):
    """texts: {path: content}. Find sync-rule declarations and verify parity."""
    # A sync rule names peer files. Collect (declaring_file, peer_basename, artifacts)
    for path, text in texts.items():
        # BIDIRECTIONAL window. A sync rule's peer filename is frequently named in
        # the sentence BEFORE the marker ("This section MIRRORS Framework_X.md §4.
        # CROSS-FILE SYNC RULE: any change to DATE_TAG_RE..."). A forward-only
        # window silently found no peer and compared nothing — the check passed
        # while covering nothing. Verified by targeted mutation: a DATE_TAG_RE
        # drift went UNDETECTED before this fix.
        for m in re.finditer(r'CROSS-FILE SYNC RULE', text):
            span = text[max(0, m.start() - 500): m.end() + 600]
            peers = set(re.findall(r'\b([A-Za-z_]+\w*\.(?:md|py))\b', span))
            arts = set(re.findall(r'`(\w+)`', span)) | set(re.findall(r'\b([A-Z][A-Z0-9_]{3,})\b', span))
            arts = {a for a in arts if a not in {'RULE', 'MUST', 'SAME', 'STEP', 'NOT'}}
            for peer in peers:
                ppath = next((p for p in texts if os.path.basename(p) == peer), None)
                if ppath is None:
                    continue  # peer not in this batch — reported by V-SCOPE below
                mine_d, mine_a = _extract_named_defs(text), _extract_named_assigns(text)
                pd, pa = _extract_named_defs(texts[ppath]), _extract_named_assigns(texts[ppath])
                for art in sorted(arts):
                    a_here = mine_d.get(art, mine_a.get(art))
                    a_peer = pd.get(art, pa.get(art))
                    if a_here is None or a_peer is None:
                        continue  # artifact not present in both — not a parity claim
                    if _is_delegation_adapter(a_here, art) or _is_delegation_adapter(a_peer, art):
                        continue  # delegation adapter — parity by construction, not by bytes
                    if a_here.strip() != a_peer.strip():
                        add('V-SYNC', path,
                            f'{art} DIVERGED from copy in {peer} '
                            f'(sync rule declared but bodies differ)')


def check_v_scope(texts, all_known):
    """Sync rule naming a peer that was not supplied to this run → coverage warning."""
    for path, text in texts.items():
        for m in re.finditer(r'CROSS-FILE SYNC RULE(.{0,600})', text, re.S):
            for peer in set(re.findall(r'\b([A-Za-z_]+\w*\.(?:md|py))\b', m.group(1))):
                if peer not in all_known:
                    add('V-SCOPE', path,
                        f'sync rule references {peer} which was not audited in this run '
                        f'(parity UNVERIFIED — pass it too)')


# ─────────────────────────────────────────────────────────────────────────────
# W-DECISION — decision-ID integrity
# ─────────────────────────────────────────────────────────────────────────────
def check_w_decision(path, text):
    defs = re.findall(r'^#\s+(D\d+)\.\s', text, re.M)
    dupes = [d for d, c in Counter(defs).items() if c > 1]
    for d in sorted(dupes):
        add('W-DECISION', path, f'{d} defined {Counter(defs)[d]} times')
    defined = set(defs)
    if not defined:
        return
    refs = set(re.findall(r'\((D\d+)[\),]', text)) | set(re.findall(r'\bper (D\d+)\b', text))
    refs |= set(re.findall(r'\b(D\d+)/D\d+\b', text)) | set(re.findall(r'\bD\d+/(D\d+)\b', text))
    for r in sorted(refs - defined):
        add('W-DECISION', path, f'reference to {r} but no {r} definition')
    # superseding must be declared on BOTH ends
    for m in re.finditer(r'^#\s+(D\d+)\.\s*\[SUPERSEDED BY (D\d+)', text, re.M):
        old, new = m.group(1), m.group(2)
        if new not in defined:
            add('W-DECISION', path, f'{old} says superseded by {new}, but {new} is not defined')
        else:
            blk = re.search(rf'^#\s+{new}\..*?(?=^#\s+D\d+\.|\Z)', text, re.M | re.S)
            if blk and 'supersede' not in blk.group(0).lower():
                add('W-DECISION', path,
                    f'{old} declares supersession by {new}, but {new} does not '
                    f'declare it supersedes {old} (one-sided)')


# ─────────────────────────────────────────────────────────────────────────────
# X-NUMBER — numbered-list contiguity within a section
# ─────────────────────────────────────────────────────────────────────────────
def check_x_number(path, text):
    # Split on top-level section headers, then check bolded numbered lists.
    parts = re.split(r'^# (§[\w-]+.*)$', text, flags=re.M)
    for i in range(1, len(parts), 2):
        header, body = parts[i].strip(), parts[i + 1]
        nums = [int(n) for n in re.findall(r'^(\d+)\.\s+\*\*', body, re.M)]
        if len(nums) < 3:
            continue
        exp = list(range(1, len(nums) + 1))
        if nums != exp:
            dup = [n for n, c in Counter(nums).items() if c > 1]
            gaps = sorted(set(exp) - set(nums))
            detail = []
            if dup:
                detail.append(f'duplicates {dup}')
            if gaps:
                detail.append(f'missing {gaps}')
            if not detail:
                detail.append(f'out of order: {nums}')
            add('X-NUMBER', path, f'{header[:40]}: numbered list not 1..{len(nums)} — ' +
                '; '.join(detail))


# ─────────────────────────────────────────────────────────────────────────────
# Y-CONFIG — config field read but not declared in the input contract
# ─────────────────────────────────────────────────────────────────────────────
CONFIG_NOISE = {'json', 'get', 'items', 'keys', 'values'}


def check_y_config(path, text):
    # Only real attribute reads. `exam_config.json <word>` is PROSE (a filename
    # followed by a sentence), never a field read — excluded via negative
    # lookahead, otherwise "exam_config.json missing" yields a phantom field.
    reads = set(re.findall(r'exam_config\.(?!json\b)(\w+)', text))
    reads |= set(re.findall(r"exam_config\.get\(['\"](\w+)['\"]", text))
    reads -= CONFIG_NOISE
    if not reads:
        return
    # APPLICABILITY GATE. This check is only meaningful for specs that use the
    # "§0 input contract" convention. Corpus-verified: Blueprint, ScopedBlueprint,
    # PYQSort, PYQPrepare, PYQAnalyse and MockTestAnalyse declare their inputs
    # under other headings (S1-3 "Load inputs", S2-1 "Reading exam structure",
    # header comment blocks). Running the check on those produced 31 false
    # positives and ZERO true findings. Skip rather than cry wolf — a checker
    # that reports noise trains its operator to ignore it.
    if not re.search(r'^# §0\b', text, re.M):
        return
    # A `.get('field', default)` inside a python fence is self-declaring: the
    # default IS the contract. Only prose/pseudo-code reads need a §0 entry.
    for blk in _fenced_python(text):
        for f in re.findall(r"exam_config\.get\(['\"](\w+)['\"]\s*,", blk):
            reads.discard(f)
    # Declaration zone = the input contract (§0) plus explicit declaration lines
    # ONLY. Deliberately EXCLUDES generic words like "declared", which match
    # changelog prose ("...was read but declared nowhere") and would mask the
    # very defect this check exists to find (verified: that false-negative was
    # real before this narrowing).
    zone = ''
    m = re.search(r'^# §0.*?(?=^# §1\b)', text, re.M | re.S)
    if m:
        zone = m.group(0)
    zone += '\n'.join(l for l in text.splitlines()
                      if re.search(r'Provides|OPTIONAL field', l))
    for f in sorted(reads):
        if not re.search(rf'`?{re.escape(f)}`?', zone):
            add('Y-CONFIG', path,
                f'exam_config.{f} is READ but never declared in the input contract (§0)')


# ─────────────────────────────────────────────────────────────────────────────
# Z-VERSION — full 3-part version comparison (Check C truncates to 2)
# ─────────────────────────────────────────────────────────────────────────────
def _vt(v):
    return tuple(int(x) for x in v.split('.'))


def check_z_version(path, text):
    lines = text.splitlines()
    if not lines:
        return
    m = re.match(r'^#?\s*\S+\s+v(\d+(?:\.\d+)+)', lines[0])
    if not m:
        return
    header = m.group(1)
    entries = []
    for l in lines:
        mm = re.match(r'^[#*\s]*v(\d+(?:\.\d+)+)\s*(?:[—–-]\s*\d{4}|changes:)', l.strip())
        if mm:
            entries.append(mm.group(1))
    if entries:
        top = max(entries, key=_vt)
        if _vt(top) != _vt(header):
            add('Z-VERSION', path,
                f'header v{header} != highest changelog entry v{top} '
                f'(FULL 3-part compare — Check C truncates and misses this)')
        if len(set(entries)) != len(entries):
            dup = [v for v, c in Counter(entries).items() if c > 1]
            add('Z-VERSION', path, f'duplicate changelog entries for {dup}')
    for m2 in re.finditer(r'\*\*End of \S+ \(v(\d+(?:\.\d+)+)\)\*\*', text):
        if _vt(m2.group(1)) != _vt(header):
            add('Z-VERSION', path,
                f'end sentinel v{m2.group(1)} != header v{header}')


# ─────────────────────────────────────────────────────────────────────────────
_H_SELFSTOP_PATTERNS = [
    # Retired self-stop phrasings (GATE-AT-SOURCE LAW rule 2, GAP-2026-08-30-
    # TYPE1-HALT-ELIMINATION). Each was a dead stop on Claude's OWN output;
    # each now has a self-correcting replacement. Their reappearance in live
    # spec text is the drift this check polices. SPEC_HISTORY.md keeps the
    # superseded texts verbatim and is not audited (not a Framework_*.md).
    (re.compile(r'Re-derive taxonomy with fewer splits'),
     'retired ratio dead-stop (v1.7 self-corrects: merge Q3-failing splits)'),
    (re.compile(r'HARD STOP:?\s*f?"?Name-shape violation'),
     'retired name-shape dead-stop (v1.7 self-corrects: re-extract the label)'),
    (re.compile(r'If ANY match\s*(?:→|->)\s*HARD STOP'),
     'retired catch-all dead-stop (v1.7 self-corrects: derive named Topics)'),
    (re.compile(r'≤ 4 Topics|<= 4 Topics'),
     'the stranded pre-v1.1 absolute over-aggregation rule (v1.7 cites '
     'reconcile_taxonomy.check_topic_density; constants live in the engine)'),
]


def check_h_selfstop(path, text):
    """H-SELFSTOP (GAP-2026-08-30-TYPE1-HALT-ELIMINATION; LAW_REGISTRY
    GATE-AT-SOURCE-LAW verifier). Live Framework_*.md text must be free of the
    retired self-stop phrasings — a reappearance means a spec re-grew a dead
    stop on Claude's own output, or restated a check the engine owns."""
    if not os.path.basename(path).startswith('Framework_'):
        return
    for pat, why in _H_SELFSTOP_PATTERNS:
        for m in pat.finditer(text):
            line = text.count('\n', 0, m.start()) + 1
            add('H-SELFSTOP', path,
                f"line {line}: retired self-stop phrasing {m.group(0)!r} — {why}. "
                f"GATE-AT-SOURCE LAW rule 2: self-correct, never dead-stop on own "
                f"output; rule 3: cite the engine, never restate the check.")


def check_spec_budget(paths):
    """SPEC-BUDGET — GAP-2026-08-16-STEP5-SESSION-EXHAUSTION / G-1, EC-P42.

    For every trigger in routes.json, report the summed byte cost of the .md files a
    session must read before it may do anything, and FAIL when a route exceeds the
    threshold with no read-set declared in SPEC_SECTIONS.json.

    This is the check that did not exist. bootstrap.py printed filenames; MANIFEST.json
    carried the line count for INTEGRITY and never surfaced it as a COST; no EC, no DoD
    item and no gate mentioned read cost at all. Measured on PYQExtract: 556,834 B,
    >=36 view calls, MANDATORY, every session, on the one step that is inherently
    multi-session — 40 of 50 tool calls in the reference incident. (That incident
    priced it at ~139,208 tok on a 4 B/tok guess; the 2026-11-06 measurement is
    2.3 B/tok, ~242,000 tok.)

    The threshold is a POLICY number, not a law of nature. It is set where the corpus
    actually splits: every PYQ-phase trigger sits far below it; PYQExtract, MockCreate
    and MockBlueprint sit above it and are all batched, multi-session steps. Raising it
    to silence a finding is the wrong move and is why the reason is recorded here.
    """
    root = os.path.dirname(os.path.abspath(paths[0])) if paths else '.'
    rp = os.path.join(root, 'routes.json')
    sp = os.path.join(root, 'SPEC_SECTIONS.json')
    if not os.path.exists(rp):
        return
    routes = {k: v for k, v in json.load(open(rp, encoding='utf-8')).items()
              if not k.startswith('_')}
    sections = (json.load(open(sp, encoding='utf-8')).get('files', {})
                if os.path.exists(sp) else {})
    for trig, entry in sorted(routes.items()):
        mds = [f for f in entry if f.endswith('.md')]
        total = 0
        for f in mds:
            fp = os.path.join(root, f)
            if os.path.exists(fp):
                total += os.path.getsize(fp)
        if total <= SPEC_BUDGET_BYTES:
            continue
        covered = any(sections.get(f, {}).get('has_read_set') for f in mds)
        if not covered:
            add('SPEC-BUDGET', f'routes.json[{trig}]',
                f'pre-work read is {total:,} B (~{math.ceil(total / 2.3):,} tok) across {len(mds)} '
                f'spec(s), above the {SPEC_BUDGET_BYTES:,} B threshold, and NO read set '
                f'is declared in SPEC_SECTIONS.json. A session must pay this before it '
                f'may do any work (EC-P42). Declare a FINAL/NON-FINAL read set for the '
                f'largest spec on this route, or move its executable fences into a '
                f'routed engine.')


def check_spec_capacity(paths):
    """SPEC-CAPACITY — GAP-2026-11-06-STEP7-SPEC-READ-CAPACITY.

    SPEC-BUDGET proves a large route DECLARES a read set; nothing proved the read fits
    the session that must hold it. Measured 2026-11-06: Framework_MockTestCreate.md is
    869,426 B ~ 366,000 tok (2.41 B/tok on a 215,068 B slice, not the 4 B/tok every
    estimate used); an opus-5-5 sub-agent compacted SILENTLY at ~790,000 tok and a
    sonnet-5-5 one at ~390,000, losing the spec mid-batch with no notice. For every
    trigger and BOTH session classes the estimated read must fit read_cap_tokens. The
    cap is derived (rotate - baseline - work unit) and recomputed here, so it cannot be
    raised without changing what it is derived from — which _change_rule ties to a
    re-measurement.
    """
    root = os.path.dirname(os.path.abspath(paths[0])) if paths else '.'
    rp = os.path.join(root, 'routes.json')
    if not os.path.exists(rp):
        return
    try:
        budget = json.load(open(os.path.join(root, SESSION_BUDGET_FILE), encoding='utf-8'))
        bpt = float(budget['bytes_per_token'])
        cap = int(budget['read_cap_tokens'])
        rotate = int(budget['rotate_tokens'])
        base = int(budget['context_baseline_tokens'])
        unit = int(budget['work_unit_tokens'])
        floor = int(budget['compaction_floor_tokens'])
        if bpt <= 0:
            raise ValueError('bytes_per_token must be above 0')
    except (OSError, ValueError, KeyError, TypeError) as e:
        add('SPEC-CAPACITY', SESSION_BUDGET_FILE,
            f'missing or unparseable ({type(e).__name__}: {e}). Every route\'s read is '
            f'gated against it; restore it from the release that measured it.')
        return
    if cap != rotate - base - unit:
        add('SPEC-CAPACITY', SESSION_BUDGET_FILE,
            f'read_cap_tokens {cap:,} != rotate_tokens {rotate:,} - '
            f'context_baseline_tokens {base:,} - work_unit_tokens {unit:,} '
            f'(= {rotate - base - unit:,}). The cap is derived, never set by hand.')
    if rotate > floor * ROTATE_MARGIN:
        add('SPEC-CAPACITY', SESSION_BUDGET_FILE,
            f'rotate_tokens {rotate:,} > {ROTATE_MARGIN} x compaction_floor_tokens '
            f'{floor:,} (= {int(floor * ROTATE_MARGIN):,}): a worker would run into the '
            f'measured silent-compaction point before it is rotated.')
    max_lines = int(budget.get('read_chunk_max_lines', 300))
    max_bytes = int(budget.get('read_chunk_max_bytes', 28000))
    for f in SINGLE_READ_SPECS:
        fp = os.path.join(root, f)
        if not os.path.exists(fp):
            continue
        data = open(fp, 'rb').read()
        n_lines = data.count(b'\n') + (0 if data.endswith(b'\n') or not data else 1)
        if n_lines > max_lines or len(data) > max_bytes:
            add('SPEC-CAPACITY', f,
                f'{n_lines:,} lines / {len(data):,} B is more than ONE read chunk '
                f'({max_lines} lines / {max_bytes:,} B). The Step 7 reviewer reads this spec '
                f'in a single call; a larger result is diverted and the review would run '
                f'without it. Shorten the spec (move history to SPEC_HISTORY.md).')
    routes = {k: v for k, v in json.load(open(rp, encoding='utf-8')).items()
              if not k.startswith('_')}
    # PROJECT INPUTS. On a surface with no /mnt/project the chat stages, for a trigger listed
    # in project_inputs, only the project documents matching its patterns. A routed spec that
    # names a /mnt/project file no pattern matches would run without that input, silently.
    # INPUT-SOURCE-LAW (2026-11-27): a read of input_tray's folder (/tmp/fw_inputs) is a read of
    # a project document too — the folder is built FROM the staged project dir — so it counts.
    import fnmatch
    for trig, pats in sorted((budget.get('project_inputs') or {}).items()):
        for f in routes.get(trig) or []:
            fp = os.path.join(root, f)
            if not f.endswith('.md') or not os.path.exists(fp):
                continue
            text = open(fp, encoding='utf-8').read()
            for raw in sorted(set(re.findall(
                    r'/(?:mnt/project|tmp/fw_inputs)/((?:\[ExamCode\])?[A-Za-z0-9_.*{}-]*)', text))):
                raw = re.sub(r'\*\*+$', '', raw).rstrip('.')     # markdown bold, sentence end
                name = raw.replace('{EXAM}', 'EX').replace('[ExamCode]', 'EX')
                if not name or '{' in name or '[' in name or '/' in name:
                    continue        # a computed name; nothing to compare
                if not any(fnmatch.fnmatchcase(name.replace('*', 'x'), p) for p in pats):
                    add('SPEC-CAPACITY', f'{SESSION_BUDGET_FILE}[project_inputs.{trig}]',
                        f'{f} reads /mnt/project/{raw}, which no pattern matches. On a '
                        f'surface without /mnt/project that file would not be staged. Add '
                        f'a pattern for it.')
    sp = os.path.join(root, 'SPEC_SECTIONS.json')
    sections = (json.load(open(sp, encoding='utf-8')).get('files', {})
                if os.path.exists(sp) else {})
    for trig, entry in sorted(routes.items()):
        mds = [f for f in entry if f.endswith('.md') and os.path.exists(os.path.join(root, f))]
        for klass in ('FINAL', 'NON-FINAL'):
            tok = 0
            for f in mds:
                info = sections.get(f, {})
                used = info.get('final_read_bytes', info.get('bytes', os.path.getsize(os.path.join(root, f))))
                if klass == 'NON-FINAL' and info.get('has_read_set'):
                    used = info['reduced_bytes']
                tok += math.ceil(used / bpt)
            if tok > cap:
                add('SPEC-CAPACITY', f'routes.json[{trig}]',
                    f'{klass} read is ~{tok:,} tok across {len(mds)} spec(s) '
                    f'(bytes/{bpt}), above read_cap_tokens {cap:,} by {tok - cap:,} tok. '
                    f'A session this size compacts the spec away mid-run with no notice. '
                    f'Lawful exits: move superseded changelog entries to SPEC_HISTORY.md; '
                    f'move executable fences into a routed engine; declare or extend a '
                    f'read set (NON-FINAL). The cap is measured, not negotiable.')


def check_read_growth(paths):
    """SPEC-READ-GROWTH — 2026.12.02 (GAP-2026-11-23-TOKEN-TELEMETRY, Phase 1B — G7).

    Measured 2026-11-23: the served Framework_MockTestCreate.md read grew 603,507 -> 652,920 B (+8.2%, ~21,500 tokens on
    EVERY Step 7 worker read) across releases 2026.11.15 .. 2026.11.29, and nothing pushed back: SPEC-CAPACITY only
    fails a route over the whole read cap. For every routed trigger the FINAL read SPEC_SECTIONS.json records (each
    routed .md's final_read_bytes) must stay within SESSION_BUDGET.json read_growth_baseline_bytes[trigger] +
    read_growth_tolerance_bytes. A release that must grow a read raises that trigger's baseline in the same commit — a
    visible SESSION_BUDGET.json change that _change_rule ties to a CHANGELOG entry (owner decision); a release that cuts
    a read lowers it, so the saving cannot be spent silently later.
    """
    root = os.path.dirname(os.path.abspath(paths[0])) if paths else '.'
    rp = os.path.join(root, 'routes.json')
    bp = os.path.join(root, SESSION_BUDGET_FILE)
    if not os.path.exists(rp) or not os.path.exists(bp):
        return
    try:
        budget = json.load(open(bp, encoding='utf-8'))
        routes = {k: v for k, v in json.load(open(rp, encoding='utf-8')).items() if not k.startswith('_')}
    except (OSError, ValueError):
        return                                  # SPEC-CAPACITY reports an unreadable budget
    base = budget.get('read_growth_baseline_bytes')
    if base is None:
        if 'MockCreate' in routes:              # the production corpus carries the baseline; a fixture need not
            add('SPEC-READ-GROWTH', SESSION_BUDGET_FILE,
                'read_growth_baseline_bytes is missing: every routed read is held to a baseline (Phase 1B — G7).')
        return
    try:
        tol = int(budget.get('read_growth_tolerance_bytes', 0))
        base = {str(k): int(v) for k, v in base.items() if not str(k).startswith('_')}
    except (TypeError, ValueError, AttributeError) as e:
        add('SPEC-READ-GROWTH', SESSION_BUDGET_FILE, f'read_growth_baseline_bytes unparseable ({e}).')
        return
    sp = os.path.join(root, 'SPEC_SECTIONS.json')
    sections = (json.load(open(sp, encoding='utf-8')).get('files', {}) if os.path.exists(sp) else {})
    bpt = float(budget.get('bytes_per_token') or 2.3)
    for trig, entry in sorted(routes.items()):
        mds = [f for f in entry if f.endswith('.md') and os.path.exists(os.path.join(root, f))]
        if not mds:
            continue
        cur = 0
        for f in mds:
            info = sections.get(f, {})
            cur += int(info.get('final_read_bytes', info.get('bytes', os.path.getsize(os.path.join(root, f)))))
            if trig in (info.get('ondemand_triggers') or []):   # R1.3.3 T-4 / T-6: text this trigger's read never serves
                cur -= int(info.get('ondemand_bytes') or 0)
        if trig not in base:
            add('SPEC-READ-GROWTH', f'routes.json[{trig}]',
                f'no read_growth_baseline_bytes entry (FINAL read today {cur:,} B). Add it to {SESSION_BUDGET_FILE}.')
        elif cur > base[trig] + tol:
            add('SPEC-READ-GROWTH', f'routes.json[{trig}]',
                f'FINAL read {cur:,} B is {cur - base[trig]:,} B (~{math.ceil((cur - base[trig]) / bpt):,} tok) above '
                f'its baseline {base[trig]:,} B (tolerance {tol:,} B). Every worker of this step pays it on every read. '
                f'Cut the same amount elsewhere (move superseded history to SPEC_HISTORY.md, a read set, a role cut), or '
                f'raise read_growth_baseline_bytes[{trig}] in the same commit with the owner decision in CHANGELOG.md.')
    for trig in sorted(set(base) - set(routes)):
        add('SPEC-READ-GROWTH', SESSION_BUDGET_FILE,
            f'read_growth_baseline_bytes names {trig}, which routes.json does not route — remove it.')


def main(paths):
    texts = {}
    for p in paths:
        try:
            texts[p] = open(p, encoding='utf-8').read()
        except Exception as e:
            add('READ', p, f'cannot read: {e}')
    known = {os.path.basename(p) for p in texts}

    for p, t in texts.items():
        check_w_decision(p, t)
        check_x_number(p, t)
        check_y_config(p, t)
        check_z_version(p, t)
        check_h_selfstop(p, t)
    check_v_sync(texts)
    check_v_scope(texts, known)
    check_spec_budget(paths)
    check_spec_capacity(paths)
    check_read_growth(paths)

    if not ISSUES:
        print(f"✅ audit_specs_ext: 0 issues across {len(texts)} file(s) "
              f"[V-SYNC W-DECISION X-NUMBER Y-CONFIG Z-VERSION SPEC-BUDGET SPEC-CAPACITY "
              f"SPEC-READ-GROWTH H-SELFSTOP]")
        return 0
    by_file = defaultdict(list)
    for chk, f, msg in ISSUES:
        by_file[f].append((chk, msg))
    for f in sorted(by_file):
        print(f"\n{f}")
        for chk, msg in sorted(by_file[f]):
            print(f"  [{chk}] {msg}")
    print(f"\n❌ audit_specs_ext: {len(ISSUES)} issue(s) across {len(by_file)} file(s)")
    return 1


def self_test():
    """GAP-2026-08-14-AUDITOR-SELFTESTS. Synthetic single-file fixtures, one per
    check family, run through a SUBPROCESS (ISSUES is module state; a fresh
    interpreter per fixture keeps every verdict independent)."""
    import subprocess, tempfile
    passed, fails = 0, []
    here = os.path.abspath(__file__)

    def check(name, cond):
        nonlocal passed
        if cond:
            passed += 1
        else:
            fails.append(name)

    def probe(fname, content):
        d = tempfile.mkdtemp()
        p = os.path.join(d, fname)
        open(p, 'w', encoding='utf-8').write(content)
        r = subprocess.run([sys.executable, here, p],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    rc, out = probe("Framework_C.md",
        "# Framework_C v1.0.0 — t\n# v1.0.0 — 2026-01-01 — x\n"
        "# §1 — WORK\nplain body\n# END OF Framework_C v1.0.0\n")
    check("clean fixture passes", rc == 0 and '0 issues' in out)

    rc, out = probe("Framework_Z.md",
        "# Framework_Z v1.0.0 — t\n# v1.0.1 — 2026-08-14 — newer entry\nbody\n")
    check("Z-VERSION fires on a 3-part header/changelog disagreement",
          rc == 1 and 'Z-VERSION' in out)

    rc, out = probe("Framework_W.md",
        "# Framework_W v1.0.0 — t\n# v1.0.0 — 2026-01-01 — x\n"
        "# D1. First decision.\nUse the cap (D9) here.\n")
    check("W-DECISION fires on a citation of an undefined decision",
          rc == 1 and 'W-DECISION' in out and 'D9' in out)

    rc, out = probe("Framework_X.md",
        "# Framework_X v1.0.0 — t\n# v1.0.0 — 2026-01-01 — x\n"
        "# §1 EDGE CASES\n1. **a** one\n2. **b** two\n4. **d** four\n")
    check("X-NUMBER fires on a gapped numbered list",
          rc == 1 and 'X-NUMBER' in out)

    rc, out = probe("Framework_Y.md",
        "# Framework_Y v1.0.0 — t\n# v1.0.0 — 2026-01-01 — x\n"
        "# §0 — INPUTS\nnothing declared\n# §1 — WORK\n"
        "Read exam_config.marks_default and apply it.\n")
    check("Y-CONFIG fires on a config read the input contract omits",
          rc == 1 and 'Y-CONFIG' in out and 'marks_default' in out)

    # ── SPEC-BUDGET — GAP-2026-08-16-STEP5-SESSION-EXHAUSTION ────────────────
    # Shipped in 2026.08.15.9 without a fixture. Gut check_spec_budget to `return []`
    # and the must-flag check below must FAIL. The gate needs routes.json in the same
    # directory as the spec, so the fixture builds a miniature repo.
    def probe_budget(spec_bytes, trigger='FixtureStep', sections=None,
                     baseline_hack=None):
        d = tempfile.mkdtemp()
        name = "Framework_Big.md"
        body = ("# Framework_Big v1.0.0 — t\n# v1.0.0 — 2026-01-01 — x\n"
                "# §1 — WORK\n" + ("x" * spec_bytes) + "\n"
                "# END OF Framework_Big v1.0.0\n")
        open(os.path.join(d, name), 'w', encoding='utf-8').write(body)
        json.dump({trigger: [name]},
                  open(os.path.join(d, 'routes.json'), 'w', encoding='utf-8'))
        if sections is not None:
            json.dump({'files': {name: {'has_read_set': sections}}},
                      open(os.path.join(d, 'SPEC_SECTIONS.json'), 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, here, os.path.join(d, name)],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    rc, out = probe_budget(SPEC_BUDGET_BYTES + 5000)
    check("SPEC-BUDGET fires on an over-threshold route with no read set",
          rc == 1 and '[SPEC-BUDGET]' in out)

    rc, out = probe_budget(SPEC_BUDGET_BYTES + 5000, sections=True)
    check("SPEC-BUDGET silent once the route declares a read set",
          '[SPEC-BUDGET]' not in out)

    rc, out = probe_budget(1000)
    check("SPEC-BUDGET silent on a small route",
          '[SPEC-BUDGET]' not in out)

    # The ratchet must only ever be a DELETION list. A baselined trigger is exempt;
    # a NEW trigger crossing the threshold is not, which is the whole guarantee.
    # (2026.08.22.7: the baseline-exemption fixture is RETIRED with the baseline
    # itself — the exemption path no longer exists, so there is nothing to prove
    # exempt. This fixture is the unconditional-gate proof: ANY over-threshold
    # trigger without a read set fires, with no name-based escape.)
    rc, out = probe_budget(SPEC_BUDGET_BYTES + 5000, trigger='BrandNewStep')
    check("SPEC-BUDGET fires for any uncovered over-threshold trigger (no exemption path exists)",
          rc == 1 and '[SPEC-BUDGET]' in out)

    # ── SPEC-CAPACITY — GAP-2026-11-06-STEP7-SPEC-READ-CAPACITY ──────────────
    # A miniature repo with its own SESSION_BUDGET.json, keyed to SHAPE: small numbers
    # (cap 800 tok) so a 2,000 B spec is over and a 1,000 B one is under at 2.3 B/tok.
    def probe_capacity(spec_bytes, budget='default', reduced=None, review=None, inputs=None):
        d = tempfile.mkdtemp()
        name = "Framework_Cap.md"
        if inputs is not None:
            budget = {'bytes_per_token': 2.3, 'rotate_tokens': 1000,
                      'context_baseline_tokens': 100, 'work_unit_tokens': 100,
                      'read_cap_tokens': 800, 'compaction_floor_tokens': 2000,
                      'project_inputs': {'CapStep': inputs}}
        if review is not None:
            open(os.path.join(d, 'Framework_MockReview.md'), 'w', encoding='utf-8').write(review)
        open(os.path.join(d, name), 'w', encoding='utf-8').write(
            ("open(f'/mnt/project/{EXAM}_rules.md'); glob('/mnt/project/{EXAM}_LEARN_v*.md'); "
             "f'/mnt/project/{f}'\n" if inputs is not None else '') + 'x' * spec_bytes)
        json.dump({'CapStep': [name]},
                  open(os.path.join(d, 'routes.json'), 'w', encoding='utf-8'))
        if budget == 'default':
            budget = {'bytes_per_token': 2.3, 'rotate_tokens': 1000,
                      'context_baseline_tokens': 100, 'work_unit_tokens': 100,
                      'read_cap_tokens': 800, 'compaction_floor_tokens': 2000}
        if budget is not None:
            json.dump(budget, open(os.path.join(d, 'SESSION_BUDGET.json'), 'w',
                                   encoding='utf-8'))
        if reduced is not None:
            json.dump({'files': {name: {'bytes': spec_bytes, 'has_read_set': True,
                                        'reduced_bytes': reduced}}},
                      open(os.path.join(d, 'SPEC_SECTIONS.json'), 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, here, os.path.join(d, name)],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    rc, out = probe_capacity(1000)
    check("SPEC-CAPACITY silent on a route under the cap (clean fixture)",
          rc == 0 and '[SPEC-CAPACITY]' not in out)
    rc, out = probe_capacity(2000)
    check("SPEC-CAPACITY fires on a route over the cap, naming route, class and overshoot",
          rc == 1 and '[SPEC-CAPACITY] FINAL read is ~870 tok' in out
          and 'routes.json[CapStep]' in out and 'by 70 tok' in out
          and 'SPEC_HISTORY.md' in out and 'NON-FINAL read is' in out)
    rc, out = probe_capacity(2000, reduced=1000)
    check("SPEC-CAPACITY judges each class: a read set clears NON-FINAL only",
          rc == 1 and 'FINAL read is ~870 tok' in out and 'NON-FINAL read is' not in out)
    rc, out = probe_capacity(1000, budget=None)
    check("SPEC-CAPACITY fires when SESSION_BUDGET.json is missing",
          rc == 1 and '[SPEC-CAPACITY] missing or unparseable' in out)
    rc, out = probe_capacity(1000, budget={'bytes_per_token': 2.3, 'rotate_tokens': 1000,
                                           'context_baseline_tokens': 100,
                                           'work_unit_tokens': 100,
                                           'read_cap_tokens': 900,
                                           'compaction_floor_tokens': 2000})
    check("SPEC-CAPACITY fires when read_cap_tokens is not rotate - baseline - unit",
          rc == 1 and 'read_cap_tokens 900 != rotate_tokens' in out)
    rc, out = probe_capacity(1000, budget={'bytes_per_token': 2.3, 'rotate_tokens': 1800,
                                           'context_baseline_tokens': 100,
                                           'work_unit_tokens': 100,
                                           'read_cap_tokens': 1600,
                                           'compaction_floor_tokens': 2000})
    check("SPEC-CAPACITY fires when rotate_tokens exceeds 0.85 x the compaction floor",
          rc == 1 and 'rotate_tokens 1,800 > 0.85' in out)
    # ── SPEC-READ-GROWTH — 2026.12.02 (Phase 1B — G7) ─────────────────────────
    _gb = {'bytes_per_token': 2.3, 'rotate_tokens': 1000, 'context_baseline_tokens': 100, 'work_unit_tokens': 100,
           'read_cap_tokens': 800, 'compaction_floor_tokens': 2000, 'read_growth_tolerance_bytes': 50}
    rc, out = probe_capacity(1000, budget=dict(_gb, read_growth_baseline_bytes={'CapStep': 1000}))
    check("SPEC-READ-GROWTH silent at the baseline", rc == 0 and '[SPEC-READ-GROWTH]' not in out)
    rc, out = probe_capacity(1040, budget=dict(_gb, read_growth_baseline_bytes={'CapStep': 1000}))
    check("SPEC-READ-GROWTH silent within the tolerance", rc == 0 and '[SPEC-READ-GROWTH]' not in out)
    rc, out = probe_capacity(1100, budget=dict(_gb, read_growth_baseline_bytes={'CapStep': 1000}))
    check("SPEC-READ-GROWTH fires above baseline + tolerance, naming the route and the growth",
          rc == 1 and '[SPEC-READ-GROWTH] FINAL read 1,100 B is 100 B' in out and 'routes.json[CapStep]' in out)
    rc, out = probe_capacity(1000, budget=dict(_gb, read_growth_baseline_bytes={'Other': 5}))
    check("SPEC-READ-GROWTH fires for an unbaselined route and a stale baseline entry",
          rc == 1 and 'no read_growth_baseline_bytes entry' in out and 'names Other, which routes.json' in out)

    rc, out = probe_capacity(1000, review='rule\n' * 300)
    rc2, out2 = probe_capacity(1000, review='rule\n' * 301)
    rc3, out3 = probe_capacity(1000, review='y' * 28001)
    check("SPEC-CAPACITY holds the reviewer spec to one read chunk (lines and bytes)",
          rc == 0 and rc2 == 1 and '301 lines' in out2 and 'more than ONE read chunk' in out2
          and rc3 == 1 and '28,001 B' in out3)

    rc, out = probe_capacity(500, inputs=['*_rules.md', '*LEARN*.md'])
    rc2, out2 = probe_capacity(500, inputs=['*LEARN*.md'])
    check("SPEC-CAPACITY fires when a routed spec reads a project file no staging pattern matches",
          rc == 0 and rc2 == 1 and 'project_inputs.CapStep' in out2
          and '/mnt/project/{EXAM}_rules.md, which no pattern matches' in out2
          and 'LEARN_v' not in out2)

    # H-SELFSTOP (GAP-2026-08-30-TYPE1-HALT-ELIMINATION): fires on each retired
    # phrasing, silent on clean text and on non-Framework files.
    rc, out = probe("Framework_H.md",
        "# Framework_H v1.0.0 — t\n# v1.0.0 — 2026-01-01 — x\n"
        "body\nRe-derive taxonomy with fewer splits.\n"
        "# END OF Framework_H v1.0.0\n")
    check("H-SELFSTOP fires on retired ratio dead-stop",
          rc == 1 and 'H-SELFSTOP' in out)
    rc, out = probe("Framework_H2.md",
        "# Framework_H2 v1.0.0 — t\n# v1.0.0 — 2026-01-01 — x\n"
        "If a section has ≤ 4 Topics but the syllabus listed 10+ items\n"
        "# END OF Framework_H2 v1.0.0\n")
    check("H-SELFSTOP fires on the stranded absolute rule",
          rc == 1 and 'H-SELFSTOP' in out)
    rc, out = probe("Framework_H3.md",
        "# Framework_H3 v1.0.0 — t\n# v1.0.0 — 2026-01-01 — x\n"
        "Density is checked by reconcile_taxonomy.check_topic_density.\n"
        "# END OF Framework_H3 v1.0.0\n")
    check("H-SELFSTOP silent on the citing form", rc == 0)
    rc, out = probe("SPEC_HISTORY_fixture.md",
        "Re-derive taxonomy with fewer splits.\n")
    check("H-SELFSTOP silent on non-Framework files",
          rc == 0 and '0 issues' in out)


    # The live corpus itself must pass with the standard invocation
    # (specs + engines together, per the V-SCOPE contract).
    root = os.path.dirname(here) or '.'
    corpus = sorted(
        os.path.join(root, f) for f in os.listdir(root)
        if (f.startswith('Framework_') and f.endswith('.md')) or f.endswith('.py'))
    r = subprocess.run([sys.executable, here] + corpus,
                       capture_output=True, text=True)
    check("live corpus passes the standard md+py invocation",
          r.returncode == 0 and '0 issues' in r.stdout)

    # ── The fence SHAPE the old regex could not read (2026-08-20) ────────────
    # Written at 2026.08.20.2 against corpus CONTENT, naming three functions in
    # Framework_MockTestAnalyse.md's S8-1 fence. Batch 9 extracted that fence one
    # release later and the fixture went RED for a reason unrelated to the scanner.
    # Keyed to the SHAPE instead: an INLINE nested marker inside a docstring, which is
    # what the corpus contained and what the non-greedy regex ended its capture on.
    _tricky = ('```python\n'
               'def outer(a):\n'
               '    """This contract lives in a ```python fence ON PURPOSE."""\n'
               '    return a + 1\n'
               '\n'
               'def after_the_marker(b):\n'
               '    return b * 2\n'
               '```\n')
    _got = _fenced_python(_tricky)
    check("line scanner does not truncate a fence at an inline nested marker",
          len(_got) == 1 and 'after_the_marker' in _got[0])
    # NO "the old regex truncates" COUNTERPART HERE, and the reason is a correction.
    # MEASURED 2026-08-20 against the pre-extraction spec: this file's pattern was
    # r'```python\n(.*?)\n```' — it required a NEWLINE before the closing marker, so the
    # inline ``` inside a docstring never matched it and 42 of 42 fences parsed. THIS
    # FILE WAS NEVER BLIND. The three that were are audit_deep.py, audit_sync.py and
    # validate_framework_md.py, whose pattern ended at a bare ```.
    # Release 2026.08.20.2 said "four auditors". That was wrong, and it is corrected in
    # the 2026.08.20.3 changelog rather than quietly left standing. Switching this file
    # to the shared scanner is still right — one extractor, one behaviour — but it
    # fixed nothing here, and a fixture asserting otherwise would be a fixture asserting
    # a property this file never lacked.

    print(f"audit_specs_ext self-test: {passed} passed, {len(fails)} failed"
          + (" — " + "; ".join(fails) if fails else ""))
    return not fails


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        sys.exit(0 if self_test() else 1)
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if not args:
        # GAP-2026-08-23-GATE-INVOCATION. A bare `python3 audit_specs_ext.py` used to
        # print the docstring and exit 2 — an invocation that AUDITS NOTHING. A
        # release verification ran exactly that, its pipeline masked the rc, and the
        # one red check in the bundle (SPEC-BUDGET on PYQScan) reached the deploy
        # gate unseen. Same vacuous-pass family as the analyse_engine 0/0 mutation
        # score this repo already refuses (validate.yml B9 note). A no-argument run
        # now audits the standard corpus — the CI invocation — so the LAZIEST
        # possible invocation and the strictest one are the same check.
        import glob as _glob
        here = os.path.dirname(os.path.abspath(__file__))
        args = (sorted(_glob.glob(os.path.join(here, 'Framework_*.md')))
                + sorted(_glob.glob(os.path.join(here, '*.py'))))
        print(f'audit_specs_ext: no paths given — defaulting to the standard corpus '
              f'({len(args)} file(s), the validate.yml invocation).')
    sys.exit(main(args))
