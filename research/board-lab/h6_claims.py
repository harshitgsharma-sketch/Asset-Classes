"""H6 - Claims atlas and source scorecard: parse every idea in knowledge/board-backlog.md into a structured
claim (number, idea, decision, outcome class, where, why, source note) and score each source.

Outcome classes (from the backlog's own decision words):
  held       - checked against our data and it held, or built / adopted
  failed     - checked against data and not adopted, or the data contradicted it
  covered    - the board already measured it (credit to the source, no new information)
  candidate  - plausible, blocked on data or a test
  knowledge  - not testable for the board (story, framework, stock idea)
Score per source: tested = held + failed; hit rate shrunk towards the overall rate with a Beta prior
(2 pseudo-claims), so one lucky claim does not top the table.
"""
import os, re, json
import lab

BACKLOG = os.path.join(lab.ROOT, 'knowledge', 'board-backlog.md')
INDEX = os.path.join(lab.ROOT, 'knowledge', 'index.json')


# Judged verdicts on the claim itself (was the creator right on our data?), kept in knowledge/claim-verdicts.json:
# 1 = held, 0.5 = held in part, 0 = failed. Separate from whether the idea was useful to the board.
VERDICT = {k: (x['verdict'], x['note']) for k, x in json.load(open(os.path.join(lab.ROOT, 'knowledge', 'claim-verdicts.json')))['verdicts'].items()}


def classify(dec, why):
    d = dec.lower(); w = why.lower()
    if 'not adopted' in d or 'failed' in d or 'rejected' in d:
        return 'failed'
    if d.startswith('**built') or 'built' in d[:12]:
        return 'held'
    if 'checked against data' in d:
        if 'already covered' in d or 'model unchanged' in d:
            return 'covered_checked'
        if 'candidate' in d or 'held' in w or 'holds' in w:
            return 'held'
        return 'covered_checked'
    if 'adds evidence' in d:
        return 'held'
    if 'already covered' in d:
        return 'covered'
    if 'candidate' in d:
        return 'candidate'
    return 'knowledge'


def parse():
    txt = open(BACKLOG).read()
    notes = {n['slug']: n for n in json.load(open(INDEX))['notes']} if os.path.exists(INDEX) else {}
    claims, section, slug = [], None, None
    for line in txt.splitlines():
        m = re.match(r'^## (.+)$', line)
        if m:
            section = m.group(1)
            sm = re.search(r'\]\(([\w\-]+)\.md\)', section)
            slug = sm.group(1) if sm else None
            continue
        m = re.match(r'^\|\s*(\d+b?)\s*\|(.+)$', line)
        if m and section and section != 'Built':
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) < 5:
                continue
            num, idea, dec, where, why = cells[0], cells[1], cells[2], cells[3], ' | '.join(cells[4:])
            who = re.search(r'\(([A-Z][^)]{2,40})\)', idea)
            v = VERDICT.get(num)
            claims.append(dict(verdict=v[0] if v else None, verdict_note=v[1] if v else None, id=num, idea=re.sub(r'\*\*', '', idea), decision=re.sub(r'\*\*', '', dec), outcome=classify(dec, why),
                               where=where, why=why, week=section, note=slug,
                               source=re.sub(r'\s*\((YouTube|YouTube channel|YouTube channels)\)', '', (notes.get(slug, {}).get('source') if slug else None) or ('Desk research' if 'research' in (section or '').lower() else 'Three sector-rotation videos (WeekendInvesting, ET Money, Schwab)')),
                               person=who.group(1) if who and not re.match(r'^(Osc|S\d|C\d|#)', who.group(1)) else None))
    return claims


def score(claims):
    tested = [c for c in claims if c['outcome'] in ('held', 'failed')]
    base = sum(c['outcome'] == 'held' for c in tested) / max(1, len(tested))
    by = {}
    for c in claims:
        s = by.setdefault(c['source'], dict(source=c['source'], note=c['note'], claims=0, held=0, failed=0, covered=0, covered_checked=0, candidate=0, knowledge=0))
        s['claims'] += 1; s[c['outcome']] += 1
    vs = [c['verdict'] for c in claims if c['verdict'] is not None]
    vbase = sum(vs) / len(vs)
    for c in claims:
        s = by[c['source']]
        if c['verdict'] is not None:
            s['judged'] = s.get('judged', 0) + 1; s['judged_sum'] = s.get('judged_sum', 0) + c['verdict']
    for s in by.values():
        s['judged'] = s.get('judged', 0)
        s['truth_rate_shrunk'] = lab.r((s.get('judged_sum', 0) + 2 * vbase) / (s['judged'] + 2), 2)
        n = s['held'] + s['failed']
        s['tested'] = n
        s['hit_rate_shrunk'] = lab.r((s['held'] + 2 * base) / (n + 2), 2)
        s['new_info_share'] = lab.r((s['held'] + s['failed'] + s['candidate']) / s['claims'], 2)   # share not already on the board
        s['testable_share'] = lab.r(1 - s['knowledge'] / s['claims'], 2)
    return vbase, sorted(by.values(), key=lambda s: (-s['judged'], -s['claims']))


if __name__ == '__main__':
    C = parse()
    base, S = score(C)
    from collections import Counter
    print(len(C), 'claims', Counter(c['outcome'] for c in C), 'base hit', round(base, 2))
    for s in S:
        print(f"{s['source'][:55]:55} n={s['claims']:2} judged={s['judged']} truth~{s['truth_rate_shrunk']} tested={s['tested']} held={s['held']} failed={s['failed']} cov={s['covered']+s['covered_checked']} cand={s['candidate']} know={s['knowledge']} hit~{s['hit_rate_shrunk']}")
    for c in C:
        if c['verdict'] is not None:
            print(' ', c['id'], c['verdict'], c['source'][:30], '|', c['idea'][:70])
    lab.save('h6_claims.json', {'base_hit_rate': base, 'sources': S, 'claims': C})
