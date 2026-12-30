#!/usr/bin/env python3
"""분기 리뷰용 자료 집계: python3 scripts/quarter_data.py [YYYY-Qn]
companies/·prices/*-companies.json 을 모아 quarterly/ID-data.json 을 만든다(AI가 읽을 압축 통계)."""
import json, glob, os, sys, datetime as dt
from collections import Counter, defaultdict
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(R, p), encoding='utf-8'))
today = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=9)
if len(sys.argv) > 1: y, q = sys.argv[1].split('-Q'); y, q = int(y), int(q)
else: y, q = today.year, (today.month - 1) // 3 + 1
QID = f'{y}-Q{q}'
s = dt.date(y, 3 * q - 2, 1)
e = (dt.date(y + (q == 4), (3 * q) % 12 + 1, 1) - dt.timedelta(days=1))
S, E_ = s.isoformat(), e.isoformat()
W = J('watch.json'); CO = {c['ticker']: c for c in W['companies']}
ser = defaultdict(dict)  # ticker -> {tradeDate: close}
chg3 = Counter(); vol2 = Counter(); pdays = set()
for f in sorted(glob.glob(os.path.join(R, 'prices', '*-companies.json'))):
    d = os.path.basename(f)[:10]
    if not (S <= d <= E_): continue
    pdays.add(d)
    for r in J(f'prices/{d}-companies.json').get('rows', []):
        if not r.get('ok') or r.get('carried') or r.get('close') is None: continue
        t = r['ticker']; ser[t][r.get('date') or d] = r['close']
        if abs(r.get('chg') or 0) >= 3: chg3[t] += 1
        if (r.get('volx') or 0) >= 2: vol2[t] += 1
marks = defaultdict(Counter); cand = {}; issues = []; rdays = []
for f in sorted(glob.glob(os.path.join(R, 'companies', '*.json'))):
    d = os.path.basename(f)[:10]
    if not (S <= d <= E_) or d.startswith('index'): continue
    C = J(f'companies/{d}.json'); rdays.append(d)
    for t, n in (C.get('notes') or {}).items(): marks[t][n.get('mark', '－')] += 1
    for c in C.get('candidates') or []:
        k = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
        v = cand.setdefault(k, {'text': k, 'count': 0, 'last': d}); v['count'] += 1; v['last'] = d
    for i in C.get('issues') or []: issues.append({'date': d, 'title': i.get('title', ''), 'companies': i.get('companies', [])})
rows = []
for t, c in CO.items():
    dts = sorted(ser.get(t, {}))
    ret = round((ser[t][dts[-1]] / ser[t][dts[0]] - 1) * 100, 2) if len(dts) >= 2 else None
    m = marks.get(t, Counter())
    rows.append({'ticker': t, 'ko': c['ko'], 'sec': c['sec'], 'ret': ret, 'obs': len(dts), 'big': m['●'], 'mid': m['△'], 'unk': m['－'],
                 'move3': chg3[t], 'vol2': vol2[t], 'from': dts[0] if dts else None, 'to': dts[-1] if dts else None})
secs = []
for sc in W['sectors']:
    rs = [r for r in rows if r['sec'] == sc['no']]; rr = [r['ret'] for r in rs if r['ret'] is not None]
    secs.append({'no': sc['no'], 'name': sc['name'], 'etf': sc.get('etf', []), 'avg': round(sum(rr) / len(rr), 2) if rr else None,
                 'big': sum(r['big'] for r in rs), 'n': len(rs)})
ok = [r for r in rows if r['ret'] is not None]
out = {'quarter': QID, 'start': S, 'end': E_, 'priceDays': len(pdays), 'reportDays': len(rdays), 'generatedAt': today.strftime('%Y-%m-%dT%H:%M:%S+09:00'),
       'sectors': secs, 'companies': rows,
       'top': [r['ticker'] for r in sorted(ok, key=lambda r: -r['ret'])[:5]], 'bottom': [r['ticker'] for r in sorted(ok, key=lambda r: r['ret'])[:5]],
       'hot': [r['ticker'] for r in sorted(rows, key=lambda r: -(r['big'] * 2 + r['mid']))[:8] if r['big'] + r['mid']],
       'unresearched': [r['ticker'] for r in rows if r['unk'] and r['unk'] >= max(1, len(rdays) // 2)],
       'candidates': sorted(cand.values(), key=lambda v: -v['count'])[:15], 'issues': issues[-60:]}
os.makedirs(os.path.join(R, 'quarterly'), exist_ok=True)
json.dump(out, open(os.path.join(R, 'quarterly', f'{QID}-data.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'{QID}: 시세일 {len(pdays)}일, 리포트일 {len(rdays)}일, 기업 {len(ok)}/57 수익률 계산, 후보 {len(cand)}개, 이슈 {len(issues)}건')
