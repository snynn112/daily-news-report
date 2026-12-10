import urllib.request, re, datetime as dt
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36', 'Accept-Language': 'en,ko;q=0.8,ja;q=0.7,de;q=0.6'}
C = [
 ('jp-kabutan', 'https://kabutan.jp/stock/kabuka?code=2563', r'(?:20)?26/12/\d\d.{0,300}'),
 ('jp-yahoojp', 'https://finance.yahoo.co.jp/quote/2563.T', r'(?:前日比|現在値|終値).{0,200}'),
 ('jp-yahoojp-hist', 'https://finance.yahoo.co.jp/quote/2563.T/history', r'2026年12月.{0,300}'),
 ('jp-google', 'https://www.google.com/finance/quote/2563:TYO?hl=en', r'data-last-price="[^"]+"'),
 ('jp-tv', 'https://www.tradingview.com/symbols/TSE-2563/', r'"lp":[\d.]+.{0,100}'),
 ('de-justetf', 'https://www.justetf.com/en/etf-profile.html?isin=IE00BYYW2V44', r'(?:Quote|quote).{0,300}'),
 ('de-bf-api', 'https://api.boerse-frankfurt.de/v1/data/price_information/single?isin=IE00BYYW2V44&mic=XETR', r'.{0,300}'),
 ('de-yahoo-de', 'https://de.finance.yahoo.com/quote/SPPE.DE/', r'regularMarketPrice.{0,150}'),
 ('de-tv', 'https://www.tradingview.com/symbols/XETR-SPPE/', r'"lp":[\d.]+.{0,100}'),
 ('de-ariva', 'https://www.ariva.de/etf/state_street_spdr_s_p_500_eur_hdg_ucits_etf_acc', r'(?:Letzter|Kurs).{0,200}'),
 ('au-naver-m', 'https://m.stock.naver.com/marketindex/metals/M04020000', r'.{0,200}'),
 ('au-naver-api', 'https://api.stock.naver.com/marketindex/metals/M04020000/prices?page=1&pageSize=5', r'.{0,400}'),
 ('au-naver-daily', 'https://finance.naver.com/marketindex/goldDailyQuote.naver', r'<td class="date">.{0,400}'),
 ('au-naver-main', 'https://finance.naver.com/marketindex/', r'국내 금.{0,400}'),
]
out = []
for k, u, pat in C:
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=15) as r:
            b = r.read().decode('utf-8', 'replace'); m = re.search(pat, b, re.S)
            out.append(f'{k} HTTP {r.status} len={len(b)} :: ' + (re.sub(r'\s+', ' ', m.group(0))[:300] if m else 'NO-MATCH head=' + re.sub(r'\s+', ' ', b[:120])))
    except Exception as e:
        out.append(f'{k} FAIL {type(e).__name__}: {str(e)[:100]}')
open('prices/probe.log', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
