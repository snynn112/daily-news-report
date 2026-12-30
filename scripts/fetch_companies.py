#!/usr/bin/env python3
"""주요기업 57개 + 보조 ETF 3개의 최근 정규장 종가·등락률·거래량·현지 거래일을 TradingView 에서 받아
prices/<DATE>-companies.json 으로 저장한다(Morning 전용). 사용: python3 scripts/fetch_companies.py  (FORCE=1 이면 이미 있어도 다시 받음)
받지 못한 종목은 최근 7일 안의 마지막 정상값을 carried=true 로 이어 쓰고, 그것도 없으면 ok=false."""
import json, os, glob, datetime as dt, urllib.request
from zoneinfo import ZoneInfo
KST = ZoneInfo('Asia/Seoul')
TZ = {'america': 'America/New_York', 'japan': 'Asia/Tokyo', 'hongkong': 'Asia/Hong_Kong', 'china': 'Asia/Shanghai', 'uk': 'Europe/London'}
now = dt.datetime.now(KST)
DATE = now.strftime('%Y-%m-%d')
OUT = f'prices/{DATE}-companies.json'
W = json.load(open('watch.json', encoding='utf-8'))
LOG = []
def log(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print(s)

def scan(market, names):
    body = json.dumps({"filter": [{"left": "name", "operation": "in_range", "right": names}],
                       "columns": ["name", "close", "change", "volume", "average_volume_30d_calc", "currency", "time"],
                       "range": [0, 300]}).encode()
    req = urllib.request.Request(f'https://scanner.tradingview.com/{market}/scan', data=body,
                                 headers={'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'})
    for k in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r: return {it['s']: it['d'] for it in json.load(r)['data']}
        except Exception as e:
            log('scan 실패', market, k + 1, repr(e)[:80])
    return {}

def fmt_price(v, cur):
    if cur == 'USD': return f'${v:,.2f}'
    if cur == 'JPY': return f'{v:,.0f}엔' if v == int(v) else f'{v:,.1f}엔'
    if cur == 'HKD': return f'HK${v:,.2f}'
    if cur == 'CNY': return f'{v:,.2f}위안'
    if cur == 'GBX': return f'{v:,.1f}펜스(GBX)'
    return f'{v:,.2f} {cur}'

want = [(c['ticker'], c['tv'], c['mk'], c['no']) for c in W['companies']] + [(e['t'], e['tv'], 'america', 0) for e in W['etfs'] if e['grp'] == 'aux']
byM = {}
for t, tv, mk, no in want: byM.setdefault(mk, []).append(tv)
data = {}
for mk, tvs in byM.items():
    data.update(scan(mk, [x.split(':')[1] for x in tvs]))

# 이전 값(carry-forward)
prev = {}
for f in sorted(glob.glob('prices/*-companies.json'), reverse=True):
    if f == OUT: continue
    try:
        d = json.load(open(f, encoding='utf-8'))
        age = (now.date() - dt.date.fromisoformat(d['date'])).days
        if age > 7: continue
        for r in d['rows']:
            if r.get('ok') and r['ticker'] not in prev: prev[r['ticker']] = r
    except Exception: pass

rows = []
for t, tv, mk, no in want:
    d = data.get(tv); row = {'ticker': t, 'no': no, 'ok': False}
    try:
        n, close, chg, vol, avg, cur, ts = d
        if close is None or ts is None: raise ValueError('값 없음')
        day = dt.datetime.fromtimestamp(ts, ZoneInfo(TZ[mk])).strftime('%Y-%m-%d')
        row.update(ok=True, close=close, cur=cur, value=fmt_price(close, cur), chg=round(chg, 2) if chg is not None else None,
                   change=(f'{chg:+.2f}%' if chg is not None else ''), vol=vol, avg=avg,
                   volx=round(vol / avg, 2) if vol and avg else None, date=day, src='TradingView')
    except Exception as e:
        p = prev.get(t)
        if p: row = {**p, 'carried': True}; log('KEEP', t, '이전값', p.get('date'))
        else: log('FAIL', t, repr(e)[:60] if d is None else repr(e)[:60])
    rows.append(row)
ok = sum(1 for r in rows if r.get('ok')); fresh = sum(1 for r in rows if r.get('ok') and not r.get('carried'))
if os.path.exists(OUT) and os.environ.get('FORCE') != '1':
    try:
        old = json.load(open(OUT, encoding='utf-8'))
        if old.get('fresh', 0) >= fresh: log('이미 더 좋은 파일이 있어 건너뜀', old.get('fresh'), '>=', fresh); raise SystemExit(0)
    except SystemExit: raise
    except Exception: pass
res = {'date': DATE, 'generatedAt': now.replace(microsecond=0).isoformat(), 'ok': ok, 'fresh': fresh, 'total': len(rows), 'rows': rows}
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if fresh >= 40: json.dump(res, open('prices/latest-companies.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open('prices/last-companies.log', 'w').write('\n'.join(LOG) + f'\n-> {OUT} ok={ok}/{len(rows)} fresh={fresh}\n')
print(f'-> {OUT} ok={ok}/{len(rows)} fresh={fresh}')
