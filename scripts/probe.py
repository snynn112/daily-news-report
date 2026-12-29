import urllib.request, json, time, sys
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
out=[]
def t(name,url,data=None,hdr=None,to=15):
    h={'User-Agent':UA,'Accept':'*/*'};h.update(hdr or {})
    t0=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,data=data,headers=h),timeout=to);b=r.read(1500).decode('utf-8','replace')
        out.append(f'OK   {name} {r.status} {time.time()-t0:.1f}s {b[:420]!r}')
    except Exception as e:
        out.append(f'FAIL {name} {type(e).__name__}: {str(e)[:80]} {time.time()-t0:.1f}s')
body=json.dumps({"filter":[{"left":"name","operation":"in_range","right":["SPYM","QQQM","URA","CIBR","QTUM","IDEV"]}],"columns":["name","close","change","change_abs","exchange","type","subtype","update_mode","currency"],"range":[0,40]}).encode()
t('tv-scan','https://scanner.tradingview.com/america/scan',body,{'Content-Type':'application/json'})
t('tv-scan-tickers','https://scanner.tradingview.com/america/scan',json.dumps({"symbols":{"tickers":["AMEX:SPYM","NASDAQ:QQQM","AMEX:URA"]},"columns":["close","change","change_abs"]}).encode(),{'Content-Type':'application/json'})
for s in ['SPYM.K','QQQM.O','URA.K','VGLT.O']:
    t('naver-api '+s,f'https://api.stock.naver.com/stock/{s}/basic')
    t('naver-m '+s,f'https://m.stock.naver.com/api/stock/{s}/basic')
t('naver-poll','https://polling.finance.naver.com/api/realtime/worldstock/stock/SPYM.K')
t('naver-price','https://api.stock.naver.com/stock/SPYM.K/price?page=1&pageSize=3')
t('cboe','https://cdn.cboe.com/api/global/delayed_quotes/quotes/SPYM.json')
t('yahoo-q2','https://query2.finance.yahoo.com/v8/finance/chart/SPYM?range=5d&interval=1d')
t('yahoo-spark','https://query1.finance.yahoo.com/v7/finance/spark?symbols=SPYM&range=5d&interval=1d')
t('stooq','https://stooq.com/q/l/?s=spym.us&f=sd2t2ohlcv&h&e=csv')
t('nasdaq-25s','https://api.nasdaq.com/api/quote/SPYM/info?assetclass=etf',None,{'Origin':'https://www.nasdaq.com','Referer':'https://www.nasdaq.com/'},25)
t('marketwatch','https://www.marketwatch.com/investing/fund/spym')
t('ft','https://markets.ft.com/data/etfs/tearsheet/summary?s=SPYM:PCQ:USD')
t('morningstar','https://www.morningstar.com/etfs/arcx/spym/quote')
open('prices/probe.log','w').write('\n'.join(out)+'\n');print('\n'.join(out))
