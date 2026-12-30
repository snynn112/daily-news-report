import json, urllib.request, urllib.error
H={'User-Agent':'Mozilla/5.0'}
out=[]
def P(*a): out.append(' '.join(str(x) for x in a)); print(out[-1])
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=20).read().decode()
# 네이버: 시장별 코드 후보
for code in ['4063.T','6857.T','9104.T','00700.HK','0700.HK','09988.HK','00981.HK','01211.HK','300124.SZ','300750.SZ','SHEL.L','GLEN.L','SHEL.N','SPCX.O','IONQ.N','PL.N','TSM.N','NVDA.O','GE.N']:
    try:
        d=json.loads(get(f'https://api.stock.naver.com/stock/{code}/price?page=1&pageSize=3'))
        P('NAVER',code,'OK',json.dumps(d[0],ensure_ascii=False)[:420])
    except Exception as e: P('NAVER',code,'FAIL',e)
# TradingView
def tv(market,names,cols):
    body=json.dumps({"filter":[{"left":"name","operation":"in_range","right":names}],"columns":cols,"range":[0,50]}).encode()
    req=urllib.request.Request(f'https://scanner.tradingview.com/{market}/scan',data=body,headers={'User-Agent':H['User-Agent'],'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(req,timeout=20))
base=["name","close","change","change_abs","volume","average_volume_30d_calc","currency","exchange","type"]
for mk,names in [('america',['NVDA','SPCX','PL','IONQ','GE','V','BA','DE','MP','TSM','IGV','PAVE','IHI']),('japan',['4063','6857','9104','6861','6273','6954']),('hongkong',['700','9988','981','1211']),('china',['300124','300750']),('uk',['SHEL','GLEN'])]:
    try:
        r=tv(mk,names,base); P('TV',mk,len(r['data']))
        for it in r['data']: P('  ',it['s'],it['d'])
    except Exception as e: P('TV',mk,'FAIL',e)
for extra in ['time','last_bar_update_time','update_mode','Perf.1M','market_cap_basic','relative_volume_10d_calc','average_volume_10d_calc','average_volume_60d_calc']:
    try:
        r=tv('america',['NVDA'],['name','close',extra]); P('COL',extra,r['data'][0]['d'])
    except Exception as e: P('COL',extra,'FAIL',e)
open('prices/probe.log','w').write('\n'.join(out)+'\n')
