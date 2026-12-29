"""Band-change alerts with hysteresis, a minimum time in the new band, dedupe and a weekly digest (board upgrade B5).

Run by the refresh Action after the sanity check. Keeps data/alert-state.json (committed with the data):
the confirmed band of every headline reading, any band it is moving into, the events of the last 60 days
and what was posted.

A reading's band changes (an "event") only when
  - its score is at least HYST (3) points past the line: Hold -> Trim needs 68+, Buy -> Strong buy 17 or lower,
    so 19.8 -> 20.2 (Solana) is not a change; and
  - it has stayed there on MIN_DAYS (3) separate days, so a price-driven reading flipping every day
    (natural gas) never confirms. Entering Strong buy or Exit confirms on the first day past the line.
Immediately (GitHub issue, Telegram if set): only events into Strong buy or Exit.
Weekly digest (Monday, IST, or 7 days after the last one): every other event and parabolic flags of the week,
with what moved each score (scripts/why_moved.py). Same text is never posted twice (fingerprint), and when a new
alert or digest is opened, the earlier ones this script opened are closed as superseded. Issues opened by the
old version of this script are not touched.
Only headline readings are checked (not the ~450 Nifty 500 stocks outside the Nifty 50 and the watchlist).
Best effort: never fails the Action. Standard library only.
"""
import datetime, hashlib, json, os, subprocess, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://harshitgsharma-sketch.github.io/Asset-Classes/'
STATE = os.path.join(ROOT, 'data', 'alert-state.json')
BANDS = ['Strong buy', 'Buy', 'Accumulate', 'Hold', 'Trim', 'Exit']
LINES = [20, 35, 50, 65, 80]
HYST, MIN_DAYS, KEEP_DAYS = 3.0, 3, 60
EXTREME = {'Strong buy', 'Exit'}
MARK = '<!-- board-alert v2 -->'


def band(s):
    return None if s is None else BANDS[sum(s > l for l in LINES)]


def held_band(score, confirmed):
    """The band the score is in once the HYST margin is applied around the confirmed band."""
    if confirmed not in BANDS:
        return band(score)
    c = BANDS.index(confirmed)
    up, down = band(score - HYST), band(score + HYST)
    if BANDS.index(up) > c:
        return up
    if BANDS.index(down) < c:
        return down
    return confirmed


def headline(i):
    if i.get('model') != 'stocks':
        return True
    m = i.get('meta') or {}
    return m.get('Universe') == 'Nifty 50' or i.get('watch')


def why_text(i, n=3):
    w = i.get('why') or {}
    return ', '.join(f"{t['name']} {t['delta']:+.1f}" for t in (w.get('top') or [])[:n])


def update(state, signals, today):
    """Advance the state with today's signals. Returns (state, new events)."""
    st = state.setdefault('items', {})
    first_run = not st
    events = []
    d = today.isoformat()
    for i in signals.get('items', []):
        if not headline(i) or i.get('score') is None:
            continue
        s, iid = i['score'], i['id']
        cur = st.get(iid)
        para = (i.get('parabolic') or {}).get('status', 'Normal')
        if cur is None:
            st[iid] = {'band': band(s), 'score': s, 'since': d, 'para': para}
            continue
        if para != 'Normal' and cur.get('para', 'Normal') == 'Normal' and not first_run:
            events.append({'date': d, 'id': iid, 'name': i['name'], 'kind': 'parabolic', 'score': s,
                           'text': f"{i['name']}: parabolic flag on ({para}, {round(100 * i['parabolic']['gap'])}% above the 150-day EMA)"})
        cur['para'] = para
        h = held_band(s, cur['band'])
        if h == cur['band']:
            cur.pop('cand', None); cur.pop('cand_days', None)
            cur['score'] = s
            continue
        if cur.get('cand') != h:
            cur['cand'], cur['cand_days'] = h, []
        if d not in cur['cand_days']:
            cur['cand_days'].append(d)
        if h in EXTREME or len(cur['cand_days']) >= MIN_DAYS:
            events.append({'date': d, 'id': iid, 'name': i['name'], 'kind': 'band', 'from': cur['band'], 'to': h,
                           'prev_score': cur.get('score'), 'score': s, 'why': why_text(i),
                           'text': f"{i['name']}: {cur['band']} ({cur.get('score')}) -> {h} ({s})" + (f"; moved by {why_text(i)}" if why_text(i) else '')})
            st[iid] = {'band': h, 'score': s, 'since': d, 'para': para}
        else:
            cur['score_now'] = s
    cutoff = (today - datetime.timedelta(days=KEEP_DAYS)).isoformat()
    state['events'] = [e for e in state.get('events', []) if e['date'] >= cutoff] + events
    return state, events


def digest_due(state, today):
    last = state.get('last_digest')
    if last and last >= today.isoformat():
        return False
    return today.weekday() == 0 or (last is not None and (today - datetime.date.fromisoformat(last)).days >= 7)


def digest(state, today):
    """Events since the last digest that were not sent immediately."""
    since = state.get('last_digest') or '0000'
    return [e for e in state.get('events', []) if e['date'] > since and not (e['kind'] == 'band' and e['to'] in EXTREME)]


def fingerprint(title, body):
    return hashlib.sha1((title + '\n' + body).encode()).hexdigest()[:16]


# ------------------------------------------------------------------ delivery
def gh(method, path, payload=None):
    repo, tok = os.environ.get('GITHUB_REPOSITORY'), os.environ.get('GH_TOKEN')
    if not (repo and tok):
        return None
    req = urllib.request.Request(f'https://api.github.com/repos/{repo}{path}', method=method,
                                 data=None if payload is None else json.dumps(payload).encode(),
                                 headers={'Authorization': f'Bearer {tok}', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def github_issue(title, body, labels=('band-alert',)):
    """Open an issue; returns its number (None when not configured). Kept for monthly_summary.py."""
    r = gh('POST', '/issues', {'title': title, 'body': body, 'labels': list(labels)})
    if r:
        print('issue opened:', r.get('html_url'))
        return r.get('number')
    return None


def close_superseded(new_number, kind):
    """Close the earlier open issues of this kind that this version opened (marked in the body)."""
    if not new_number:
        return
    issues = gh('GET', '/issues?state=open&labels=band-alert&per_page=100') or []
    for it in issues:
        body = it.get('body') or ''
        if it['number'] != new_number and MARK in body and f'kind:{kind}' in body:
            gh('POST', f"/issues/{it['number']}/comments", {'body': f'Superseded by #{new_number}.'})
            gh('PATCH', f"/issues/{it['number']}", {'state': 'closed', 'state_reason': 'completed'})
            print('closed superseded issue', it['number'])


def telegram(text):
    tok, chat = os.environ.get('TELEGRAM_BOT_TOKEN'), os.environ.get('TELEGRAM_CHAT_ID')
    if not (tok and chat):
        return
    data = urllib.parse.urlencode({'chat_id': chat, 'text': text, 'disable_web_page_preview': 'true'}).encode()
    urllib.request.urlopen(f'https://api.telegram.org/bot{tok}/sendMessage', data=data, timeout=20)
    print('telegram sent')


def send(state, title, lines, kind, today):
    body = '\n'.join('- ' + x for x in lines) + f'\n\n{SITE}\n\nNot investment advice.\n\n{MARK} kind:{kind}'
    fp = fingerprint(title, '\n'.join(lines))
    posted = state.setdefault('posted', {})
    if fp in posted:
        print('already sent:', title)
        return
    print(title + '\n' + body)
    num = None
    try:
        num = github_issue(title, body)
        close_superseded(num, kind)
    except Exception as e:
        print(f'WARN github: {type(e).__name__}: {e}')
    try:
        telegram(title + '\n' + '\n'.join('- ' + x for x in lines) + '\n' + SITE)
    except Exception as e:
        print(f'WARN telegram: {type(e).__name__}: {e}')
    posted[fp] = today.isoformat()
    cutoff = (today - datetime.timedelta(days=KEEP_DAYS)).isoformat()
    state['posted'] = {k: v for k, v in posted.items() if v >= cutoff}


def today_ist():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)).date()


def run(signals, state, today):
    """Pure part of main(): returns (state, [(title, lines, kind)]) to send."""
    state, events = update(state, signals, today)
    out = []
    now = [e for e in events if e['kind'] == 'band' and e['to'] in EXTREME]
    if now:
        out.append((f"Board: {len(now)} reading{'s' if len(now) > 1 else ''} into Strong buy or Exit ({today.isoformat()})",
                    [e['text'] for e in now], 'extreme'))
    if digest_due(state, today):
        wk = digest(state, today)
        if wk:
            out.append((f"Board weekly: {sum(e['kind'] == 'band' for e in wk)} band change(s), "
                        f"{sum(e['kind'] == 'parabolic' for e in wk)} flag(s) (week to {today.isoformat()})",
                        [f"{e['date']} {e['text']}" for e in wk], 'digest'))
        state['last_digest'] = today.isoformat()
    return state, out


def main():
    new = json.load(open(os.path.join(ROOT, 'data', 'signals.json')))
    try:
        state = json.load(open(STATE))
    except Exception:
        state = {'about': 'Band-alert state (scripts/band_alerts.py). Confirmed band per headline reading; edit only to reset.'}
    today = today_ist()
    first = not state.get('items')
    state, msgs = run(new, state, today)
    if first:
        print(f"alert state initialised with {len(state['items'])} readings; no alerts on the first run")
        msgs = []
        state.setdefault('last_digest', today.isoformat())
    for title, lines, kind in msgs:
        send(state, title, lines, kind, today)
    if not msgs:
        pend = sum(1 for v in state['items'].values() if v.get('cand'))
        print(f'no alerts; {pend} reading(s) moving towards a new band, not yet confirmed')
    json.dump(state, open(STATE, 'w'), indent=0, separators=(',', ':'))


if __name__ == '__main__':
    main()
