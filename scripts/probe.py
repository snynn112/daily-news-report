import urllib.request, re
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36', 'Accept-Language': 'ja,en;q=0.8'}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=15) as r: return r.read().decode('utf-8', 'replace')
out = []
try: out.append('BF ' + get('https://api.boerse-frankfurt.de/v1/data/price_information/single?isin=IE00BYYW2V44&mic=XETR')[:700])
except Exception as e: out.append('BF FAIL ' + str(e))
for k, u in (('YJ', 'https://finance.yahoo.co.jp/quote/2563.T'), ('YJH', 'https://finance.yahoo.co.jp/quote/2563.T/history')):
    try:
        b = get(u)
        for pat in (r'"previousPrice[^,]{0,40}', r'"price":"[^"]{0,20}"', r'"priceDate[^,]{0,40}', r'"previousPriceDate[^,]{0,40}', r'"changePrice[^,]{0,30}', r'"changePriceRate[^,]{0,30}', r'20\d\d/\d\d/\d\d[^<]{0,80}', r'"closePrice[^,]{0,30}', r'"histories?"[^\]]{0,300}', r'"date":"[^"]+"[^}]{0,120}'):
            ms = re.findall(pat, b)[:4]
            if ms: out.append(f'{k} {pat[:22]} -> ' + ' || '.join(m[:150] for m in ms))
    except Exception as e: out.append(f'{k} FAIL {e}')
open('prices/probe.log', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
