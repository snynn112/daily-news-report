#!/usr/bin/env python3
"""관심 종목 18개의 종가를 Yahoo Finance 차트 API에서 받아 prices/<리포트이름>.json 으로 저장한다.
사용: EDITION=morning|evening python3 scripts/fetch_prices.py
값을 받지 못한 종목은 row 를 유지하고 value 를 '확인 불가' 로 둔다(앱이 리포트의 검색 값으로 대신 채운다)."""
import json, os, sys, time, urllib.request, urllib.error, datetime as dt

KST = dt.timezone(dt.timedelta(hours=9))
# (표시 이름, Yahoo 심볼 또는 None, 통화 표기)
N = {
 'spym': ('SPYM · S&P500', 'SPYM', 'usd'),
 'jp_h': ('iShares S&P500 엔화헤지', None, 'jpy'),
 'sppe': ('SPPE', 'SPPE.DE', 'eur'),
 'qqqm': ('QQQM · 나스닥100', 'QQQM', 'usd'),
 'spmo': ('SPMO · S&P500 모멘텀', 'SPMO', 'usd'),
 'schd': ('SCHD · 미국 배당', 'SCHD', 'usd'),
 'idev': ('IDEV · 선진국', 'IDEV', 'usd'),
 'iemg': ('IEMG · 신흥국', 'IEMG', 'usd'),
 'sgov': ('SGOV · 미국 초단기국채 0-3M', 'SGOV', 'usd'),
 'vglt': ('VGLT · 미국 장기국채', 'VGLT', 'usd'),
 'gold': ('금 99.99_1kg (KRX 금시장·원/g)', None, 'krwg'),
 't500': ('TIGER 미국S&P500 (360750)', '360750.KS', 'krw'),
 't100': ('TIGER 미국나스닥100 (133690)', '133690.KS', 'krw'),
 'tdiv': ('TIGER 미국배당다우존스 (458730)', '458730.KS', 'krw'),
 'kofr': ('KODEX KOFR금리액티브(합성)', '423160.KS', 'krw'),
 'kcd':  ('KODEX CD금리액티브(합성)', None, 'krw'),
 'kmom': ('KIWOOM 미국S&P500모멘텀 (0137V0)', '0137V0.KS', 'krw'),
 'ace':  ('ACE 미국나스닥100미국채혼합50액티브 (438100)', '438100.KS', 'krw'),
 'smh':  ('SMH · 반도체', 'SMH', 'usd'),
 'dtcr': ('DTCR · 데이터센터·디지털 인프라', 'DTCR', 'usd'),
 'qtum': ('QTUM · 양자컴퓨팅·머신러닝', 'QTUM', 'usd'),
 'grid': ('GRID · 스마트그리드·전력망', 'GRID', 'usd'),
 'ura':  ('URA · 원자력·우라늄', 'URA', 'usd'),
 'copx': ('COPX · 구리', 'COPX', 'usd'),
 'remx': ('REMX · 희토류·전략광물', 'REMX', 'usd'),
 'fiw':  ('FIW · 수자원·수처리', 'FIW', 'usd'),
 'moo':  ('MOO · 농업·식량', 'MOO', 'usd'),
 'botz': ('BOTZ · 로봇·자동화', 'BOTZ', 'usd'),
 'shld': ('SHLD · 첨단 방위산업', 'SHLD', 'usd'),
 'cibr': ('CIBR · 사이버보안', 'CIBR', 'usd'),
 'ufo':  ('UFO · 우주산업·위성', 'UFO', 'usd'),
 'xbi':  ('XBI · 바이오테크놀로지', 'XBI', 'usd'),
 'boat': ('BOAT · 해운·물류', 'BOAT', 'usd'),
 'btc':  ('BTC · 비트코인 (USD)', None, 'usd'),
 'eth':  ('ETH · 이더리움 (USD)', None, 'usd'),
}
ALT = {  # 대체 출처: (stooq 심볼, 네이버 종목코드)
 'spym':(None,None),'qqqm':(None,None),'spmo':(None,None),'schd':(None,None),'idev':(None,None),
 'iemg':(None,None),'sgov':(None,None),'vglt':(None,None),
 'kcd':(None,'459580'),'t500':(None,'360750'),'t100':(None,'133690'),'tdiv':(None,'458730'),'kofr':(None,'423160'),'kmom':(None,'0137V0'),'ace':(None,'438100'),
}
CRYPTO = {'btc': ('BTC-USD', 'XBTUSD'), 'eth': ('ETH-USD', 'ETHUSD')}
GOOG = {'sppe': 'SPPE:ETR', 'spym': 'SPYM:NYSEARCA', 'qqqm': 'QQQM:NASDAQ', 'spmo': 'SPMO:NYSEARCA', 'schd': 'SCHD:NYSEARCA', 'idev': 'IDEV:NYSEARCA', 'iemg': 'IEMG:NYSEARCA', 'sgov': 'SGOV:NYSEARCA', 'vglt': 'VGLT:NASDAQ'}
REGIONS = [
 ('core', '해외투자(코어)', ['spym','jp_h','sppe','qqqm','spmo','schd','idev','iemg']),
 ('hedge', '해외투자(헤지 및 방어)', ['sgov','vglt','gold']),
 ('isa', '국내투자(ISA)', ['t500','t100','tdiv']),
 ('reserve', '국내투자(예비자금)', ['kofr','kcd']),
 ('pension', '국내투자(연금저축)', ['tdiv','t500','kmom','t100']),
 ('irp', '국내투자(IRP)', ['tdiv','t500','kmom','ace']),
 ('etf', '주요 ETF', [('1. 첨단 연산', ['smh','dtcr','qtum']), ('2. 에너지·전력', ['grid','ura']), ('3. 자원안보', ['copx','remx','fiw','moo']),
                    ('4. 첨단 제조', ['botz']), ('5. 국가안보', ['shld','cibr','ufo']), ('6. 생명과학', ['xbi']), ('7. 글로벌 공급망', ['boat'])]),
 ('crypto', '가상화폐', ['btc','eth']),
]
HDR = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36', 'Accept': 'application/json'}

_YH = [0]
def get_chart(sym):
    if _YH[0] >= 3: raise RuntimeError('Yahoo 429 반복(이번 실행에서 건너뜀)')
    time.sleep(0.5)
    last = None
    for host in ('query2', 'query1', 'query2'):
        url = f'https://{host}.finance.yahoo.com/v8/finance/chart/{sym}?range=1mo&interval=1d&includePrePost=false'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=12) as r:
                return json.load(r)['chart']['result'][0]
        except Exception as e:
            last = e; time.sleep(2 if '429' in str(e) else 0.5)
    _YH[0] += 1 if '429' in str(last) else 0
    raise last

def http(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': HDR['User-Agent']}), timeout=15) as r:
        return r.read().decode('utf-8', 'replace')

def stooq_bars(sym):
    rows = [l.split(',') for l in http(f'https://stooq.com/q/d/l/?s={sym}&i=d').strip().splitlines()[1:]]
    return [(dt.date.fromisoformat(r[0]), float(r[4])) for r in rows if len(r) >= 5 and r[4] not in ('', 'null')][-12:]

def us_last_close_date():
    """미국 정규장(뉴욕 16:00) 종료 후 가장 최근 거래일(공휴일은 반영하지 않음)."""
    et = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=5)
    d = et.date() if et.hour >= 16 else et.date() - dt.timedelta(days=1)
    while d.weekday() >= 5: d -= dt.timedelta(days=1)
    return d

def naver_world_bars(sym):
    """네이버 해외주식 일별 시세(종가·거래일 포함). 거래소 접미사(.K 아멕스/.O 나스닥/.N 뉴욕)를 차례로 시도."""
    last = None
    for suf in ('.K', '.O', '.N'):
        try:
            data = json.loads(http(f'https://api.stock.naver.com/stock/{sym}{suf}/price?page=1&pageSize=8'))
            out = []
            for r in data:
                d = dt.date.fromisoformat(str(r['localTradedAt'])[:10]); out.append((d, float(str(r['closePrice']).replace(',', ''))))
            out = sorted(set(out))
            if len(out) >= 2: return out
        except Exception as e:
            last = e
    raise last or ValueError('값 없음')

_TV = {}
def tv_bars(sym):
    """TradingView 시세 조회(한 번에 모든 종목). 날짜는 미국 직전 거래일로 계산한다."""
    if not _TV:
        names = [v[1] for v in N.values() if v[1] and v[2] == 'usd']
        body = json.dumps({"filter": [{"left": "name", "operation": "in_range", "right": names}],
                           "columns": ["name", "close", "change_abs", "type"], "range": [0, 100]}).encode()
        req = urllib.request.Request('https://scanner.tradingview.com/america/scan', data=body,
                                     headers={'User-Agent': HDR['User-Agent'], 'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=15) as r:
            for it in json.load(r)['data']:
                n, c, ch, ty = it['d']
                if ty == 'fund' and c is not None and ch is not None: _TV.setdefault(n, (float(c), float(ch)))
    c, ch = _TV[sym]
    d = us_last_close_date(); p = d - dt.timedelta(days=1)
    while p.weekday() >= 5: p -= dt.timedelta(days=1)
    return [(p, c - ch), (d, c)]

_NQ_DEAD = [False]
def _nq(fn):
    def w(*a):
        if _NQ_DEAD[0]: raise RuntimeError('Nasdaq 응답 없음(이번 실행에서 건너뜀)')
        try: return fn(*a)
        except Exception as e:
            if 'timed out' in str(e): _NQ_DEAD[0] = True
            raise
    return w

def nasdaq_info_bars(sym):
    """Nasdaq info: 정규장 마감 직후부터 'Closed at ...' 값(종가·전일 대비)이 나온다(일별 이력보다 훨씬 빠름)."""
    import re
    req = urllib.request.Request(f'https://api.nasdaq.com/api/quote/{sym}/info?assetclass=etf',
        headers={'User-Agent': HDR['User-Agent'], 'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/'})
    with urllib.request.urlopen(req, timeout=15) as r: j = json.load(r)['data']
    for blk in (j.get('secondaryData'), j.get('primaryData')):
        t = (blk or {}).get('lastTradeTimestamp') or ''
        m = re.search(r'Closed at ([A-Za-z]{3})[a-z]* (\d{1,2}), (\d{4})', t)
        if not m: continue
        mon = ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'].index(m.group(1).lower()) + 1
        d1 = dt.date(int(m.group(3)), mon, int(m.group(2)))
        c1 = float(blk['lastSalePrice'].replace('$', '').replace(',', '')); diff = float(blk['netChange'].replace(',', ''))
        return [(d1 - dt.timedelta(days=1), c1 - diff), (d1, c1)]
    raise ValueError('종가 표시 없음(장중이거나 형식 변경)')

def nasdaq_bars(sym):
    end = dt.datetime.now(KST).date(); start = end - dt.timedelta(days=25)
    req = urllib.request.Request(f'https://api.nasdaq.com/api/quote/{sym}/historical?assetclass=etf&fromdate={start.isoformat()}&todate={end.isoformat()}&limit=15',
        headers={'User-Agent': HDR['User-Agent'], 'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/'})
    with urllib.request.urlopen(req, timeout=15) as r: j = json.load(r)
    rows = ((j.get('data') or {}).get('tradesTable') or {}).get('rows') or []
    out = []
    for w in rows:
        m, d, y = w['date'].split('/')
        out.append((dt.date(int(y), int(m), int(d)), float(w['close'].replace('$', '').replace(',', ''))))
    return sorted(out)

def yjp_bars(code):
    import re
    b = http(f'https://finance.yahoo.co.jp/quote/{code}/history')
    out = []
    for m in re.finditer(r'<th[^>]*>(\d{4})/(\d{2})/(\d{2})</th>(.*?)</tr>', b, re.S):
        v = re.findall(r'_StyledNumber__value_\w+">([\d,.]+)<', m.group(4))
        if len(v) >= 4: out.append((dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))), float(v[3].replace(',', ''))))
    return sorted(out)[-12:]

def naver_gold_bars():
    j = json.loads(http('https://api.stock.naver.com/marketindex/metals/M04020000/prices?page=1&pageSize=8'))
    return sorted((dt.date.fromisoformat(w['localTradedAt'][:10]), float(w['closePrice'].replace(',', ''))) for w in j)

def prev_weekday(d):
    d -= dt.timedelta(days=1)
    while d.weekday() >= 5: d -= dt.timedelta(days=1)
    return d

def sppe_row(today, ed):
    """Xetra SPPE: 마감(현지 17:30 이후) 뒤면 마지막 가격, 장중이면 전 거래일 종가를 쓴다."""
    j = json.loads(http('https://api.boerse-frankfurt.de/v1/data/price_information/single?isin=IE00BYYW2V44&mic=XETR'))
    ts = dt.datetime.fromisoformat(j['timestampLastPrice']); d = ts.date()
    last, prev = float(j['lastPrice']), float(j['closingPricePrevTradingDay'])
    if ts.hour * 60 + ts.minute >= 17 * 60 + 30:
        diff = last - prev; pct = diff / prev * 100; sg = '+' if diff >= 0 else '-'
        return dict(value=f'€{last:,.2f}', change=f'{sg}{abs(pct):.2f}% ({sg}{abs(diff):.2f})', period=f'{d.isoformat()} 종가')
    old = f'prices/{today}.json'  # 장중: 같은 날 Morning 파일(마감 후 수집)에 같은 날짜 종가가 있으면 그 줄을 그대로 쓴다
    pd_ = prev_weekday(d)
    try:
        for reg in json.load(open(old, encoding='utf-8'))['dashboard']:
            for t in reg['tables']:
                for w in t['rows']:
                    if w['name'] == N['sppe'][0] and w['value'] != '확인 불가' and w['period'].startswith(pd_.isoformat()):
                        return dict(value=w['value'], change=w['change'], period=w['period'])
    except Exception: pass
    return dict(value=f'€{prev:,.2f}', change='', period=f'{pd_.isoformat()} 종가')

def coinbase_bars(pair):
    j = json.loads(http(f'https://api.exchange.coinbase.com/products/{pair}/candles?granularity=86400'))
    today_utc = dt.datetime.now(dt.timezone.utc).date()  # 오늘(UTC) 막대는 진행 중이라 뺀다
    out = [(dt.datetime.fromtimestamp(c[0], dt.timezone.utc).date(), float(c[4])) for c in j]
    return sorted(x for x in out if x[0] < today_utc)[-10:]

def coinbase_24h(pair, name):
    """가상화폐는 24시간 거래라서 '실행 시점 가격'과 24시간 전 대비 변동을 쓴다(일봉 종가는 UTC 기준이라 한국 아침에는 하루 늦다)."""
    now = time.time()
    last = float(json.loads(http(f'https://api.exchange.coinbase.com/products/{pair}/ticker'))['price'])
    cs = json.loads(http(f'https://api.exchange.coinbase.com/products/{pair}/candles?granularity=3600'))  # 최근 300시간, 최신순
    ref = None
    for c in sorted(cs, key=lambda x: x[0]):
        if c[0] <= now - 86400: ref = float(c[3])  # 24시간 전 시각 캔들의 시가
    if ref is None: raise ValueError('24시간 전 캔들 없음')
    diff = last - ref; pct = diff / ref * 100; sg = '+' if diff >= 0 else '-'
    t = dt.datetime.fromtimestamp(now, KST)
    return dict(name=name, value=f'${last:,.2f}', change=f'{sg}{abs(pct):.2f}% ({sg}{abs(diff):,.2f})',
                period=f'{t:%Y-%m-%d %H:%M} KST 기준 (24시간 변동)', source='Coinbase', url=f'https://www.coinbase.com/price/{pair.split("-")[0].lower()}')

def kraken_bars(pair):
    j = json.loads(http(f'https://api.kraken.com/0/public/OHLC?pair={pair}&interval=1440'))['result']
    rows = next(v for k, v in j.items() if k != 'last')
    today_utc = dt.datetime.now(dt.timezone.utc).date()
    out = [(dt.datetime.fromtimestamp(r[0], dt.timezone.utc).date(), float(r[4])) for r in rows]
    return sorted(x for x in out if x[0] < today_utc)[-10:]

def google_bars(q):
    import re
    t = http(f'https://www.google.com/finance/quote/{q}?hl=en')
    m = re.search(r'data-last-price="([\d.]+)"', t); ts = re.search(r'data-last-normal-market-timestamp="(\d+)"', t)
    pv = re.search(r'Previous close.*?class="P6K39c">[^\d]*([\d,]+\.?\d*)', t, re.S)
    if not (m and ts and pv): raise ValueError('값 없음(구조 변경 또는 동의 화면)')
    d1 = dt.datetime.fromtimestamp(int(ts.group(1)), dt.timezone.utc).date()
    return [(d1 - dt.timedelta(days=1), float(pv.group(1).replace(',', ''))), (d1, float(m.group(1)))]

NAMECHK = {'kcd': 'CD금리'}  # 코드가 확실하지 않은 종목은 종목명을 확인한 뒤에만 값을 쓴다
def naver_check(code, must):
    nm = json.loads(http(f'https://m.stock.naver.com/api/stock/{code}/basic')).get('stockName', '')
    if must not in nm: raise ValueError(f'종목명 불일치: {nm}')

def naver_bars(code):
    import re
    end = dt.datetime.now(KST).date(); start = end - dt.timedelta(days=30)
    t = http(f'https://api.finance.naver.com/siseJson.naver?symbol={code}&requestType=1&startTime={start:%Y%m%d}&endTime={end:%Y%m%d}&timeframe=day')
    out = []
    for m in re.finditer(r'\[\s*"(\d{8})"\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)', t):
        d = m.group(1); out.append((dt.date(int(d[:4]), int(d[4:6]), int(d[6:])), float(m.group(5))))
    return out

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
    if cur in ('krw', 'krwg'):
        v = f'{round(c1):,}원' + ('/g' if cur == 'krwg' else ''); chg = f'{sg}{abs(pct):.2f}% ({sg}{abs(round(diff)):,})'
    elif cur == 'usd':
        v = f'${c1:,.2f}'; chg = f'{sg}{abs(pct):.2f}% ({sg}{abs(diff):.2f})'
    elif cur == 'eur':
        v = f'€{c1:,.2f}'; chg = f'{sg}{abs(pct):.2f}% ({sg}{abs(diff):.2f})'
    else:
        v = f'¥{c1:,.1f}'; chg = f'{sg}{abs(pct):.2f}% ({sg}{abs(diff):.1f})'
    return dict(name=N[key][0], value=v, change=chg, period=f'{d1.isoformat()} 종가',
                source='Yahoo Finance', url=f'https://finance.yahoo.com/quote/{sym}')

import re as _re
def tidy_row(r):
    """표시 통일: 이름 끝 '(미국)' 등 국가 표기 삭제, 유로·엔 → € · ¥ 기호."""
    if not isinstance(r, dict): return r
    n = r.get('name')
    if isinstance(n, str):
        n = _re.sub(r'\s*\((?:미국|일본 상장·엔|독일 상장·유로)\)$', '', n)
        r['name'] = n
    v = r.get('value')
    if isinstance(v, str):
        m = _re.fullmatch(r'([\d,\.]+)(유로|엔)', v.strip())
        if m: r['value'] = ('€' if m.group(2) == '유로' else '¥') + m.group(1)
    return r

def prev_rows(name):
    """오늘 못 받은 종목은 최근 7일 안의 마지막 정상값을 그대로 보여 준다(period 에 원래 기준일이 남는다)."""
    import glob
    files = []
    for f in glob.glob('prices/20*.json'):
        if os.path.basename(f)[:-5] == name: continue
        try:
            d = json.load(open(f, encoding='utf-8')); files.append((d.get('generatedAt', ''), d))
        except Exception: pass
    out = {}
    lim = (dt.datetime.now(KST) - dt.timedelta(days=7)).isoformat()
    for g, d in sorted(files, key=lambda x: x[0], reverse=True):
        if g < lim: break
        for reg in d.get('dashboard', []):
            for t in reg.get('tables', []):
                for r in t.get('rows', []):
                    if r.get('value') and r['value'] != '확인 불가':
                        tidy_row(r); out.setdefault(r['name'], r)
    return out

def main():
    ed = os.environ.get('EDITION', 'morning')
    today = dt.datetime.now(KST).date().isoformat()
    name = today + ('-evening' if ed == 'evening' else '')
    global T0
    T0 = time.time()
    if os.environ.get('FORCE') != '1':  # 같은 이름의 파일이 이미 완성돼 있으면 다시 받지 않는다(여러 번 예약해 둔 실행이 중복 커밋하지 않게)
        try:
            old = json.load(open(f'prices/{name}.json', encoding='utf-8'))
            if old.get('fresh', old.get('ok', 0)) >= old.get('total', 1) - 2:
                print(f'이미 있음: prices/{name}.json ok={old["ok"]}/{old["total"]} — 건너뜀'); return
        except Exception:
            pass
    rows, log = {}, []
    prev = prev_rows(name); carried = 0
    for key, (nm, sym, cur) in N.items():
        row = None
        srcs = []
        if sym: srcs.append(('yahoo', sym, lambda s=sym: closes(get_chart(s))[0], f'https://finance.yahoo.com/quote/{sym}', 'Yahoo Finance'))
        st, nv = ALT.get(key, (None, None))
        if st: srcs.append(('stooq', st, lambda s=st: stooq_bars(s), f'https://stooq.com/q/?s={st}', 'Stooq'))
        if key in CRYPTO:
            try:
                row = coinbase_24h(CRYPTO[key][0], nm); log.append(f'OK   {key:5} coinbase-24h {row["value"]} {row["period"]}')
            except Exception as e: log.append(f'FAIL {key} coinbase-24h {type(e).__name__}: {str(e)[:80]}')
        if key in CRYPTO and not row:
            cb, kr = CRYPTO[key]
            srcs.append(('coinbase', cb, lambda c=cb: coinbase_bars(c), f'https://www.coinbase.com/price/{cb.split("-")[0].lower()}', 'Coinbase'))
            srcs.append(('kraken', kr, lambda c=kr: kraken_bars(c), 'https://www.kraken.com/prices', 'Kraken'))
        if cur == 'usd' and sym:
            srcs.append(('naver-world', sym, lambda s=sym: naver_world_bars(s), f'https://m.stock.naver.com/worldstock/etf/{sym}', '네이버 증권(해외)'))
            srcs.append(('tradingview', sym, lambda s=sym: tv_bars(s), f'https://www.tradingview.com/symbols/{sym}/', 'TradingView'))
        if cur == 'usd' and sym: srcs.append(('nasdaq-info', sym, lambda s=sym: _nq(nasdaq_info_bars)(s), f'https://www.nasdaq.com/market-activity/etf/{sym.lower()}', 'Nasdaq'))
        if cur == 'usd' and sym: srcs.append(('nasdaq', sym, lambda s=sym: _nq(nasdaq_bars)(s), f'https://www.nasdaq.com/market-activity/etf/{sym.lower()}', 'Nasdaq'))
        if key in GOOG: srcs.append(('google', GOOG[key], lambda q=GOOG[key]: google_bars(q), f'https://www.google.com/finance/quote/{GOOG[key]}', 'Google Finance'))
        if nv: srcs.append(('naver', nv, lambda c=nv, k=key: (naver_check(c, NAMECHK[k]) if k in NAMECHK else None) or naver_bars(c), f'https://finance.naver.com/item/main.naver?code={nv}', '네이버 증권'))
        if key == 'jp_h': srcs.append(('yahoojp', '2563.T', lambda: yjp_bars('2563.T'), 'https://finance.yahoo.co.jp/quote/2563.T', 'Yahoo!ファイナンス'))
        if key == 'gold': srcs.append(('naver', 'M04020000', naver_gold_bars, 'https://m.stock.naver.com/marketindex/metals/M04020000', '네이버 증권(국내 금)'))
        if key == 'sppe':
            try:
                r = sppe_row(today, ed); row = dict(name=nm, source='Deutsche Börse', url='https://live.deutsche-boerse.com/en/etf/ie00byyw2v44', **r)
                log.append(f'OK   {key:5} boerse-frankfurt {row["value"]} {row["period"]}')
            except Exception as e: log.append(f'FAIL {key} boerse-frankfurt {type(e).__name__}: {str(e)[:80]}')
            if row: srcs = []
        if not srcs and not row and key != 'sppe': log.append(f'SKIP {key} (심볼 없음)')
        for kind, code, fn, url, label in srcs:
            if time.time() - T0 > 480: log.append(f'TIME {key} 시간 초과'); break
            try:
                bars = fn()
                if len(bars) < 2: log.append(f'FEW  {key} {kind}:{code} bars={len(bars)}'); continue
                age = (dt.date.fromisoformat(today) - bars[-1][0]).days
                if age > 10: log.append(f'STALE {key} {kind}:{code} last={bars[-1][0]}'); continue
                row = fmt(key, bars, code); row['source'] = label; row['url'] = url
                log.append(f'OK   {key:5} {kind}:{code} {row["value"]} {row["period"]}'); break
            except Exception as e:
                log.append(f'FAIL {key} {kind}:{code} {type(e).__name__}: {str(e)[:80]}')
        if not row and nm in prev:
            row = dict(prev[nm]); carried += 1; log.append(f'KEEP {key} 이전 수집값 사용 {row["value"]} {row.get("period","")}')
        rows[key] = row or dict(name=nm, value='확인 불가', change='', period='최신값 확인 못함', source='', url='')
    def tbls(ks):
        if ks and isinstance(ks[0], tuple): return [dict(name=tn, rows=[rows[k] for k in kk]) for tn, kk in ks]
        return [dict(name='시세', rows=[rows[k] for k in ks])] if ks else []
    dash = [dict(id=i, name=n, tables=tbls(ks)) for i, n, ks in REGIONS]
    out = dict(date=today, edition=ed, generatedAt=dt.datetime.now(KST).isoformat(timespec='seconds'),
               ok=sum(1 for r in rows.values() if r['value'] != '확인 불가'), total=len(rows), dashboard=dash)
    for reg in out.get('dashboard', []):
        for t in reg.get('tables', []):
            for r in t.get('rows', []): tidy_row(r)
    out['fresh'] = out['ok'] - carried
    os.makedirs('prices', exist_ok=True)
    with open(f'prices/{name}.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    if out['fresh'] >= out['total'] - 2:  # 앱이 오늘 파일을 못 찾을 때 쓰는 최신본(날짜가 3일 안일 때만 사용)
        with open(f'prices/latest-{"evening" if ed == "evening" else "morning"}.json', 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
    msg = '\n'.join(log) + f'\n-> prices/{name}.json ok={out["ok"]}/{out["total"]} fresh={out["fresh"]}'
    print(msg)
    open('prices/last.log', 'w', encoding='utf-8').write(dt.datetime.now(KST).isoformat(timespec='seconds') + ' ' + ed + '\n' + msg + '\n')

if __name__ == '__main__':
    main()
