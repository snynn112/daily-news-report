#!/usr/bin/env python3
"""관심 종목 18개의 종가를 Yahoo Finance 차트 API에서 받아 prices/<리포트이름>.json 으로 저장한다.
사용: EDITION=morning|evening python3 scripts/fetch_prices.py
값을 받지 못한 종목은 row 를 유지하고 value 를 '확인 불가' 로 둔다(앱이 리포트의 검색 값으로 대신 채운다)."""
import json, os, sys, time, urllib.request, urllib.error, datetime as dt

KST = dt.timezone(dt.timedelta(hours=9))
# (표시 이름, Yahoo 심볼 또는 None, 통화 표기)
N = {
 'spym': ('SPYM · S&P500 (미국)', 'SPYM', 'usd'),
 'jp_h': ('iShares S&P500 엔화헤지 (일본 상장·엔)', None, 'jpy'),
 'sppe': ('SPPE (독일 상장·유로)', 'SPPE.DE', 'eur'),
 'qqqm': ('QQQM · 나스닥100 (미국)', 'QQQM', 'usd'),
 'spmo': ('SPMO · S&P500 모멘텀 (미국)', 'SPMO', 'usd'),
 'schd': ('SCHD · 미국 배당 (미국)', 'SCHD', 'usd'),
 'idev': ('IDEV · 선진국 (미국)', 'IDEV', 'usd'),
 'iemg': ('IEMG · 신흥국 (미국)', 'IEMG', 'usd'),
 'sgov': ('SGOV · 미국 초단기국채 0-3M (미국)', 'SGOV', 'usd'),
 'vglt': ('VGLT · 미국 장기국채 (미국)', 'VGLT', 'usd'),
 'gold': ('금 99.99_1kg (KRX 금시장·원/g)', None, 'krw'),
 't500': ('TIGER 미국S&P500 (360750)', '360750.KS', 'krw'),
 't100': ('TIGER 미국나스닥100 (133690)', '133690.KS', 'krw'),
 'tdiv': ('TIGER 미국배당다우존스 (458730)', '458730.KS', 'krw'),
 'kofr': ('KODEX KOFR금리액티브(합성)', '423160.KS', 'krw'),
 'kcd':  ('KODEX CD금리액티브(합성)', None, 'krw'),
 'kmom': ('KIWOOM 미국S&P500모멘텀 (0137V0)', '0137V0.KS', 'krw'),
 'ace':  ('ACE 미국나스닥100미국채혼합50액티브 (438100)', '438100.KS', 'krw'),
}
REGIONS = [
 ('core', '해외투자(코어)', ['spym','jp_h','sppe','qqqm','spmo','schd','idev','iemg']),
 ('hedge', '해외투자(헤지 및 방어)', ['sgov','vglt','gold']),
 ('isa', '국내투자(ISA)', ['t500','t100','tdiv']),
 ('reserve', '국내투자(예비자금)', ['kofr','kcd']),
 ('pension', '국내투자(연금저축)', ['tdiv','t500','kmom','t100']),
 ('irp', '국내투자(IRP)', ['tdiv','t500','kmom','ace']),
 ('etf', '주요 ETF', []),
 ('crypto', '가상화폐', []),
]
HDR = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36', 'Accept': 'application/json'}

def get_chart(sym):
    last = None
    for host in ('query1', 'query2'):
        url = f'https://{host}.finance.yahoo.com/v8/finance/chart/{sym}?range=1mo&interval=1d&includePrePost=false'
        for t in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=20) as r:
                    return json.load(r)['chart']['result'][0]
            except Exception as e:
                last = e; time.sleep(2 * (t + 1))
    raise last

def closes(res):
    meta = res['meta']; ts = res.get('timestamp') or []
    cl = res['indicators']['quote'][0].get('close') or []
    off = meta.get('gmtoffset', 0)
    bars = [(dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date(), c) for t, c in zip(ts, cl) if c is not None]
    end = ((meta.get('currentTradingPeriod') or {}).get('regular') or {}).get('end')
    if bars and end and time.time() < end:  # 장중이면 오늘 막대는 종가가 아니므로 뺀다
        if bars[-1][0] == dt.datetime.fromtimestamp(end + off, dt.timezone.utc).date():
            bars = bars[:-1]
    return bars, meta

def fmt(key, bars, sym):
    cur = N[key][2]
    (d1, c1), (d0, c0) = bars[-1], bars[-2]
    diff = c1 - c0; pct = diff / c0 * 100
    sg = '+' if diff >= 0 else '-'
    if cur == 'krw':
        v = f'{round(c1):,}원'; chg = f'{sg}{abs(pct):.2f}% ({sg}{abs(round(diff)):,})'
    elif cur == 'usd':
        v = f'${c1:,.2f}'; chg = f'{sg}{abs(pct):.2f}% ({sg}{abs(diff):.2f})'
    elif cur == 'eur':
        v = f'{c1:,.2f}유로'; chg = f'{sg}{abs(pct):.2f}% ({sg}{abs(diff):.2f})'
    else:
        v = f'{c1:,.1f}엔'; chg = f'{sg}{abs(pct):.2f}% ({sg}{abs(diff):.1f})'
    return dict(name=N[key][0], value=v, change=chg, period=f'{d1.isoformat()} 종가',
                source='Yahoo Finance', url=f'https://finance.yahoo.com/quote/{sym}')

def main():
    ed = os.environ.get('EDITION', 'morning')
    today = dt.datetime.now(KST).date().isoformat()
    name = today + ('-evening' if ed == 'evening' else '')
    rows, log = {}, []
    for key, (nm, sym, cur) in N.items():
        row = None
        if sym:
            try:
                bars, meta = closes(get_chart(sym))
                if len(bars) >= 2:
                    age = (dt.date.fromisoformat(today) - bars[-1][0]).days
                    if age <= 10:
                        row = fmt(key, bars, sym); log.append(f'OK   {key:5} {sym:10} {row["value"]} {row["period"]}')
                    else:
                        log.append(f'STALE {key} {sym} last={bars[-1][0]}')
                else:
                    log.append(f'FEW  {key} {sym} bars={len(bars)}')
            except Exception as e:
                log.append(f'FAIL {key} {sym} {type(e).__name__}: {e}')
        else:
            log.append(f'SKIP {key} (심볼 없음)')
        rows[key] = row or dict(name=nm, value='확인 불가', change='', period='최신값 확인 못함', source='', url='')
    dash = [dict(id=i, name=n, tables=([dict(name='시세', rows=[rows[k] for k in ks])] if ks else [])) for i, n, ks in REGIONS]
    out = dict(date=today, edition=ed, generatedAt=dt.datetime.now(KST).isoformat(timespec='seconds'),
               ok=sum(1 for r in rows.values() if r['value'] != '확인 불가'), total=len(rows), dashboard=dash)
    os.makedirs('prices', exist_ok=True)
    with open(f'prices/{name}.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n'.join(log)); print(f'-> prices/{name}.json ok={out["ok"]}/{out["total"]}')
    if out['ok'] == 0:
        sys.exit(1)

if __name__ == '__main__':
    main()
