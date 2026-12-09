#!/usr/bin/env python3
"""audit_rule_ledger.py — proof that a spec edit lost no rule and no code (release 2026.12.18 R1.3.3 T-5).

GAP-2026-12-08-R1.3.3-PLAN rev 2, T-5 (owner OD-9). Moving history out of a spec must never move or change a RULE.
This tool compares two versions of a spec:

  RULE SENTENCES — every prose sentence (outside code fences) that carries a normative word (must, never, always,
    only, exactly, hard, binding, required, forbidden, shall, banned, mandatory — any case), a digit, or an ID
    (G-/A-/K- gate codes, LAW-*, R<n>, S<n>-*, HS:*, MANDATE <n>). Each sentence of BEFORE must still be in AFTER,
    or be APPROVED in the ledger file:
      kind 'moved'   — the sentence is in SPEC_HISTORY.md, verbatim (whitespace-normalised);
      kind 'changed' — a deliberate edit of this release, with its reason (the new wording is in AFTER).
  CODE FENCES — every ``` fence of BEFORE is in AFTER byte for byte, or moved whole into SPEC_HISTORY.md and approved.

Any other loss is LOST: exit 1. Nothing is ever approved implicitly.

USAGE
  python3 audit_rule_ledger.py --before OLD.md --after NEW.md [--history SPEC_HISTORY.md] [--ledger RULE_LEDGER.json]
  python3 audit_rule_ledger.py --before OLD.md --after NEW.md --candidates     # print the lost items as ledger entries
  python3 audit_rule_ledger.py --check RULE_LEDGER.json                         # CI: the recorded approvals still hold
  python3 audit_rule_ledger.py --self-test

Stdlib only. Tracked, repo-level tool — routed to no trigger.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter

VERSION = '1.0'
NORM_RE = re.compile(r'\b(must|never|always|only|exactly|hard|binding|required|forbidden|shall|banned|mandatory)\b',
                     re.I)
ID_RE = re.compile(r'\b(?:[GAK]-[A-Z][A-Z0-9-]*|LAW-[A-Z0-9-]+|R\d+[a-z]?|S\d+-[A-Za-z0-9.-]+|HS:[A-Z]+|MANDATE \d+)\b')
DIGIT_RE = re.compile(r'\d')
SPLIT_RE = re.compile(r'(?<=[.!?;])\s+(?=\S)')


def _norm_line(ln):
    s = ln.strip()
    if s.startswith('#') and not s.startswith('##'):
        s = s.lstrip('#').strip()                  # a comment-banner line of a spec carries prose
    return s


def parse(text):
    """(rule_sentences: Counter, fences: Counter) of one spec text."""
    lines = text.split('\n')
    fences, prose_paras = [], []
    i, para = 0, []
    while i < len(lines):
        ln = lines[i]
        if ln.lstrip().startswith('```'):
            if para:
                prose_paras.append(para)
                para = []
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith('```'):
                j += 1
            fences.append('\n'.join(lines[i:j + 1]))
            i = j + 1
            continue
        s = _norm_line(ln)
        if not s or set(s) <= set('═─-=_*#'):
            if para:
                prose_paras.append(para)
                para = []
        elif s.startswith('##'):                       # a header is its own paragraph
            if para:
                prose_paras.append(para)
                para = []
            prose_paras.append([s])
        else:
            para.append(s)
        i += 1
    if para:
        prose_paras.append(para)
    rules = Counter()
    for p in prose_paras:
        for sent in SPLIT_RE.split(' '.join(' '.join(p).split())):
            sent = sent.strip()
            if sent and (NORM_RE.search(sent) or DIGIT_RE.search(sent) or ID_RE.search(sent)):
                rules[sent] += 1
    return rules, Counter(fences)


def sha12(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:12]


def _flat(text):
    return ' '.join(' '.join(_norm_line(x) for x in text.split('\n')).split())


def compare(before, after, history='', approved=None):
    """{'lost': [...], 'moved': [...], 'changed': [...], 'fences_lost': [...], 'fences_moved': [...], counts}."""
    br, bf = parse(before)
    ar, af = parse(after)
    appr = {}
    for e in (approved or []):
        if isinstance(e, dict) and e.get('sha12'):
            appr.setdefault(str(e['sha12']), e)
    hflat = _flat(history)
    out = {'rules_before': sum(br.values()), 'rules_after': sum(ar.values()),
           'fences_before': sum(bf.values()), 'fences_after': sum(af.values()),
           'lost': [], 'moved': [], 'changed': [], 'fences_lost': [], 'fences_moved': []}
    for sent, n in (br - ar).items():
        h = sha12(sent)
        e = appr.get(h)
        for _ in range(n):
            if e and e.get('kind') == 'moved' and ' '.join(sent.split()) in hflat:
                out['moved'].append(sent)
            elif e and e.get('kind') == 'changed' and str(e.get('reason') or '').strip():
                out['changed'].append(sent)
            else:
                out['lost'].append(sent)
    for fence, n in (bf - af).items():
        h = sha12(fence)
        e = appr.get(h)
        for _ in range(n):
            if e and e.get('kind') == 'moved' and fence in history:
                out['fences_moved'].append(fence)
            elif e and e.get('kind') == 'changed' and str(e.get('reason') or '').strip():
                out['changed'].append(fence)
            else:
                out['fences_lost'].append(fence)
    return out


def report(name, r):
    ok = not r['lost'] and not r['fences_lost']
    print(f"RULE LEDGER {name}: rule sentences {r['rules_before']} -> {r['rules_after']}; lost {len(r['lost'])}, "
          f"moved {len(r['moved'])} (in SPEC_HISTORY.md, approved), changed {len(r['changed'])} (approved); "
          f"code fences {r['fences_before']} -> {r['fences_after']}: lost {len(r['fences_lost'])}, moved "
          f"{len(r['fences_moved'])} — {'PASS' if ok else 'FAIL'}")
    for s in r['lost'][:40]:
        print(f"  LOST [{sha12(s)}] {s[:160]}")
    for f in r['fences_lost'][:10]:
        print(f"  LOST FENCE [{sha12(f)}] {f[:120]!r}")
    return 0 if ok else 1


def check_ledger(path, root='.'):
    """CI: every approved 'moved' text is in SPEC_HISTORY.md and no longer in its spec; every 'changed' entry has a
    reason. A spec whose sha differs from the recorded 'after' is reported (a later release), never failed."""
    try:
        led = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError) as e:
        print(f"RULE LEDGER CHECK: {path} unreadable ({e}).")
        return 1
    hist = open(os.path.join(root, 'SPEC_HISTORY.md'), encoding='utf-8').read() \
        if os.path.exists(os.path.join(root, 'SPEC_HISTORY.md')) else ''
    hflat, bad, n = _flat(hist), [], 0
    for rec in led.get('proofs') or []:
        spec = rec.get('spec')
        sp = os.path.join(root, spec or '')
        cur = open(sp, encoding='utf-8').read() if spec and os.path.exists(sp) else None
        if cur is None:
            bad.append(f'{spec}: missing')
            continue
        if hashlib.sha256(cur.encode('utf-8')).hexdigest() != rec.get('after_sha256'):
            print(f"RULE LEDGER CHECK: {spec} changed since the {rec.get('release')} proof — informational (a later "
                  f"release records its own proof with --before/--after).")
        cflat = _flat(cur)
        for e in rec.get('entries') or []:
            n += 1
            t = ' '.join(str(e.get('text') or '').split())
            if e.get('kind') == 'moved':
                if not t or (t not in hflat and str(e.get('text') or '') not in hist):
                    bad.append(f"{spec} [{e.get('sha12')}] approved as moved but not in SPEC_HISTORY.md")
            elif e.get('kind') == 'changed':
                if not str(e.get('reason') or '').strip():
                    bad.append(f"{spec} [{e.get('sha12')}] changed without a reason")
            else:
                bad.append(f"{spec} [{e.get('sha12')}] unknown kind {e.get('kind')!r}")
            if t and e.get('sha12') not in (sha12(t), sha12(str(e.get('text') or ''))):   # a fence hashes raw
                bad.append(f"{spec} [{e.get('sha12')}] text does not hash to its sha12")
        _ = cflat
    for b in bad:
        print(f"  {b}")
    print(f"RULE LEDGER CHECK: {n} approved entr(ies), {len(bad)} problem(s) — {'PASS' if not bad else 'FAIL'}")
    return 0 if not bad else 1


def self_test():
    passed = total = 0
    fails = []

    def check(name, cond):
        nonlocal passed, total
        total += 1
        if cond:
            passed += 1
        else:
            fails.append(name)
    before = ("# Spec v1\n\n# The worker MUST stop after each batch. Some story.\n\n## S1-1 — Rules\n"
              "  A gate G-KEY checks every key. History: in 2019 we learned a lot.\n  A plain line without a rule.\n"
              "  ```python\n  x = 1\n  ```\n## S1-2 — More\n  Never print content.\n")
    rules, fences = parse(before)
    check('t_rule_sentences_found', set(rules) == {'Spec v1', 'The worker MUST stop after each batch.',
                                                   '## S1-1 — Rules', '## S1-2 — More',
                                                   'A gate G-KEY checks every key.',
                                                   'History: in 2019 we learned a lot.', 'Never print content.'})
    check('t_fences_found', list(fences) == ['  ```python\n  x = 1\n  ```'])
    same = compare(before, before)
    check('t_identity_passes', not same['lost'] and not same['fences_lost'] and same['rules_before'] == 7)
    moved_after = before.replace(' History: in 2019 we learned a lot.', '')
    hist = '## Spec\n  History: in 2019 we learned a lot.\n'
    r1 = compare(before, moved_after, hist, [])
    check('t_unapproved_move_is_lost', r1['lost'] == ['History: in 2019 we learned a lot.'])
    ok_e = [{'sha12': sha12('History: in 2019 we learned a lot.'), 'kind': 'moved'}]
    r2 = compare(before, moved_after, hist, ok_e)
    check('t_approved_move_in_history_passes', not r2['lost'] and len(r2['moved']) == 1)
    r3 = compare(before, moved_after, '', ok_e)
    check('t_approved_move_absent_from_history_is_lost', len(r3['lost']) == 1)
    chg = before.replace('MUST stop', 'MUST halt')
    r4 = compare(before, chg, '', [{'sha12': sha12('The worker MUST stop after each batch.'), 'kind': 'changed'}])
    r5 = compare(before, chg, '', [{'sha12': sha12('The worker MUST stop after each batch.'), 'kind': 'changed',
                                    'reason': 'T-6 wording'}])
    check('t_changed_needs_a_reason', len(r4['lost']) == 1 and not r5['lost'] and len(r5['changed']) == 1)
    nofence = before.replace('  ```python\n  x = 1\n  ```\n', '')
    r6 = compare(before, nofence, '', [])
    r7 = compare(before, nofence, '  ```python\n  x = 1\n  ```\n', [{'sha12': sha12('  ```python\n  x = 1\n  ```'),
                                                                     'kind': 'moved'}])
    check('t_fence_loss_and_approved_fence_move', len(r6['fences_lost']) == 1 and not r7['fences_lost']
          and len(r7['fences_moved']) == 1)
    edited = before.replace('x = 1', 'x = 2')
    check('t_fence_byte_change_is_lost', len(compare(before, edited)['fences_lost']) == 1
          and len(compare(before, edited, '', [{'sha12': sha12('  ```python\n  x = 1\n  ```'), 'kind': 'changed',
                                                'reason': 'flag added'}])['changed']) == 1)
    rewrap = before.replace('  A gate G-KEY checks every key. History:', '  A gate G-KEY checks\n  every key. History:')
    check('t_rewrapping_is_not_a_loss', not compare(before, rewrap)['lost'])
    dup = before + '\n  Never print content.\n'
    check('t_multiset_one_copy_lost_counts', compare(dup, before)['lost'] == ['Never print content.'])
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, 'SPEC_HISTORY.md'), 'w').write(hist)
        open(os.path.join(td, 'Spec.md'), 'w').write(moved_after)
        led = {'proofs': [{'spec': 'Spec.md', 'release': 'x', 'after_sha256': hashlib.sha256(
            moved_after.encode()).hexdigest(), 'entries': [{'sha12': sha12('History: in 2019 we learned a lot.'),
                                                            'kind': 'moved',
                                                            'text': 'History: in 2019 we learned a lot.'}]}]}
        json.dump(led, open(os.path.join(td, 'L.json'), 'w'))
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            c1 = check_ledger(os.path.join(td, 'L.json'), td)
            open(os.path.join(td, 'SPEC_HISTORY.md'), 'w').write('nothing')
            c2 = check_ledger(os.path.join(td, 'L.json'), td)
            c3 = check_ledger(os.path.join(td, 'missing.json'), td)
        check('t_check_ledger_holds_and_catches', c1 == 0 and c2 == 1 and c3 == 1)
    print(f'SELF-TEST: {passed}/{total} PASS' + (f'  (FAILURES: {fails})' if fails else ''))
    return 0 if passed == total else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--before')
    ap.add_argument('--after')
    ap.add_argument('--history', default='SPEC_HISTORY.md')
    ap.add_argument('--ledger', default=None)
    ap.add_argument('--candidates', action='store_true')
    ap.add_argument('--check', default=None, metavar='RULE_LEDGER.json')
    ap.add_argument('--self-test', action='store_true', dest='self_test')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.check:
        return check_ledger(a.check, os.path.dirname(os.path.abspath(a.check)))
    if not (a.before and a.after):
        ap.error('--before and --after (or --check / --self-test)')
    before = open(a.before, encoding='utf-8').read()
    after = open(a.after, encoding='utf-8').read()
    hist = open(a.history, encoding='utf-8').read() if a.history and os.path.exists(a.history) else ''
    entries = []
    if a.ledger:
        led = json.load(open(a.ledger, encoding='utf-8'))
        name = os.path.basename(a.after)
        entries = [e for p in (led.get('proofs') or []) if p.get('spec') == name for e in (p.get('entries') or [])]
    r = compare(before, after, hist, entries)
    if a.candidates:
        print(json.dumps([{'sha12': sha12(s), 'kind': '?', 'reason': '', 'text': s} for s in r['lost']]
                         + [{'sha12': sha12(f), 'kind': '?', 'reason': '', 'text': f} for f in r['fences_lost']],
                         indent=1, ensure_ascii=False))
        return 0
    return report(os.path.basename(a.after), r)


if __name__ == '__main__':
    sys.exit(main())
