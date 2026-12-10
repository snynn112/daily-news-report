import urllib.request, json
H = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36', 'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/'}
def g(u, h=H):
    with urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=15) as r: return r.read().decode('utf-8', 'replace')
out = []
try:
    j = json.loads(g('https://api.nasdaq.com/api/quote/SPYM/info?assetclass=etf'))['data']
    out.append('INFO status=' + str(j.get('marketStatus')) + ' primary=' + json.dumps(j.get('primaryData'), ensure_ascii=False)[:420])
    out.append('INFO secondary=' + json.dumps(j.get('secondaryData'), ensure_ascii=False)[:300])
    out.append('INFO keyStats=' + json.dumps(j.get('keyStats'), ensure_ascii=False)[:400])
except Exception as e: out.append('INFO FAIL ' + str(e))
try:
    j = json.loads(g('https://api.nasdaq.com/api/quote/SPYM/historical?assetclass=etf&fromdate=2026-12-01&todate=2026-12-12&limit=5'))
    out.append('HIST ' + json.dumps(j['data']['tradesTable']['rows'][:3], ensure_ascii=False))
except Exception as e: out.append('HIST FAIL ' + str(e))
try:
    j = json.loads(g('https://api.nasdaq.com/api/quote/SPYM/chart?assetclass=etf&fromdate=2026-12-08&todate=2026-12-11'))
    d = j['data']; out.append('CHART keys=' + str(list(d.keys())) + ' prev=' + str(d.get('previousClose')) + ' last=' + json.dumps(d.get('chart', [])[-2:], ensure_ascii=False)[:300])
except Exception as e: out.append('CHART FAIL ' + str(e))
try:
    j = json.loads(g('https://api.exchange.coinbase.com/products/BTC-USD/stats', {'User-Agent': H['User-Agent']}))
    out.append('CB stats ' + json.dumps(j)[:250])
except Exception as e: out.append('CB FAIL ' + str(e))
open('prices/probe.log', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
