import urllib.request, re
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36', 'Accept-Language': 'ja,en;q=0.8'}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=15) as r: return r.read().decode('utf-8', 'replace')
out = []
b = get('https://finance.yahoo.co.jp/quote/2563.T/history')
i = b.find('2026/12/10'); out.append('YJH@12/10: ' + re.sub(r'\s+', ' ', b[max(0, i - 200):i + 700]))
j = b.find('2026/12/09'); out.append('YJH@12/09: ' + re.sub(r'\s+', ' ', b[max(0, j - 100):j + 500]))
m = get('https://finance.yahoo.co.jp/quote/2563.T')
for key in ('前日終値', '"price"', 'priceDateTime', '"name":"iシェアーズ'):
    i = m.find(key)
    if i >= 0: out.append(f'YJ@{key}: ' + re.sub(r'\s+', ' ', m[max(0, i - 150):i + 350]))
open('prices/probe.log', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
