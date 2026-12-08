"""Trim Ramp's public AI Index token chart data to weekly totals per model maker.

Ramp publishes token spend and volume by model and week as one large JSON file
(https://ramp.com/data/ai-index). This keeps the weekly sum per maker, so the
result is small enough for tools with a response-size limit.
Data: Ramp AI Index, Ramp Economics Lab (https://ramp.com/data/ai-index).
"""
import json
import re
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone

PAGE = 'https://ramp.com/data/ai-index'
UA = {'User-Agent': 'ramp-ai-index-weekly/1.0'}
KEEP = ('anthropic', 'openai', 'google', 'xai')


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read().decode('utf-8')


def version():
    m = re.search(r'dataVersion[^A-Za-z0-9]{1,8}([A-Za-z0-9_-]{8,})', get(PAGE))
    return m.group(1) if m else None


def sig(x):
    return float(f'{x:.5g}')


def main(out):
    v = version()
    rows = json.loads(get(PAGE + '/chart-data/tokenVolumes' + (f'?version={v}' if v else '')))
    if not isinstance(rows, list) or not rows:
        raise SystemExit('no rows')
    kind = 'maker' if any(r.get('dimension_type') == 'maker' for r in rows) else 'model'
    weeks = {}
    vals = {m: defaultdict(lambda: defaultdict(float)) for m in ('token_spend', 'token_volume')}
    for r in rows:
        if r.get('period_grain') != 'weekly' or r.get('dimension_type', 'model') != kind or r['metric_key'] not in vals:
            continue
        weeks[r['period_end']] = r['period_start']
        maker = (r.get('model_maker') or 'other').lower()
        vals[r['metric_key']][r['period_end']][maker if maker in KEEP else 'other'] += r['metric_value']
    ends = sorted(weeks)
    if len(ends) < 10:
        raise SystemExit('too few weeks: %d' % len(ends))
    makers = KEEP + ('other',)
    doc = {
        'source': PAGE, 'credit': 'Ramp AI Index, Ramp Economics Lab', 'data_version': v,
        'records': kind, 'checked_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'through': ends[-1], 'week_start': [weeks[e] for e in ends], 'week_end': ends,
        'spend': {m: [sig(vals['token_spend'][e].get(m, 0.)) for e in ends] for m in makers},
        'volume': {m: [sig(vals['token_volume'][e].get(m, 0.)) for e in ends] for m in makers},
    }
    text = json.dumps(doc, separators=(',', ':'))
    if len(text) > 60000:
        raise SystemExit('output too large: %d bytes' % len(text))
    old = None
    try:
        old = json.load(open(out, encoding='utf-8'))
    except (OSError, ValueError):
        pass
    if old and {k: old.get(k) for k in doc if k != 'checked_at'} == {k: doc[k] for k in doc if k != 'checked_at'}:
        print('unchanged through', doc['through'])
        return
    open(out, 'w', encoding='utf-8', newline='\n').write(text + '\n')
    print('wrote', out, len(text), 'bytes through', doc['through'])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'ramp_weekly.json')
