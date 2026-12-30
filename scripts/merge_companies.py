#!/usr/bin/env python3
"""parts/DATE-company1·2.json + parts/DATE-company-final.json → companies/DATE.json 을 만들고 index.json 을 갱신한다.
사용: python3 scripts/merge_companies.py DATE [--root DIR]"""
import json, os, sys, re, datetime, collections
from urllib.parse import urlparse
a = sys.argv[1:]; root = '.'
if '--root' in a:
    i = a.index('--root'); root = a[i + 1]; del a[i:i + 2]
date = a[0]; P = lambda *x: os.path.join(root, *x)
load = lambda p: json.load(open(p, encoding='utf-8'))
def dump(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')
KST = datetime.timezone(datetime.timedelta(hours=9)); now = datetime.datetime.now(KST).replace(microsecond=0)
W = load(P('watch.json')); tickers = [c['ticker'] for c in W['companies']]
notes, sectors, W_ = {}, {}, []
for n in (1, 2):
    f = P('parts', f'{date}-company{n}.json')
    if not os.path.exists(f): W_.append(f'parts/{date}-company{n}.json 없음'); continue
    d = load(f); notes.update(d.get('notes', {})); sectors.update(d.get('sectors', {}))
fin = P('parts', f'{date}-company-final.json'); F = load(fin) if os.path.exists(fin) else {}
if not F: W_.append('company-final.json 없음(종합 없음)')
BAD = ['fool.com', 'stocktitan', 'closingprint', 'investing.com', 'fxstreet', 'investmentnews', 'benzinga', 'seekingalpha', 'prnewswire', 'businesswire', 'globenewswire', 'tldr.tech', 'yahoo.com', 'msn.com', 'globaltimes', 'rt.com', 'kcna']
MEMO = ['확인하지 못', '대체함', '대체했', '재게재', '배경으로 포함']
miss = [t for t in tickers if t not in notes]; extra = [t for t in notes if t not in tickers]
if miss: W_.append(f'기업 누락 {len(miss)}: ' + ','.join(miss))
if extra: W_.append('목록에 없는 티커: ' + ','.join(extra))
doms = collections.Counter()
def chk(links, where):
    for l in links or []:
        u = l.get('url', '')
        if not u.startswith('https://'): W_.append(f'https 아님: {where}')
        d = urlparse(u).netloc.lower().removeprefix('www.'); doms[d] += 1
        if any(b in d for b in BAD): W_.append(f'쓰지 않는 출처: {d} ({where})')
for t, n in notes.items():
    if n.get('mark') not in ('●', '○', '△', '－'): W_.append(f'mark 오류: {t}')
    if n.get('mark') in ('●', '△') and not (n.get('text') and n.get('links')): W_.append(f'text/링크 없음: {t}')
    if any(m in (n.get('text', '') + n.get('cause', '')) for m in MEMO): W_.append(f'작업 메모 의심: {t}')
    chk(n.get('links'), t)
    if len(n.get('text','')) > 110 or len(n.get('cause','')) > 110: W_.append(f'너무 김(한 문장 110자 이내): {t}')
    if n.get('mark') == '○' and (n.get('cause') or n.get('links')): W_.append(f'○ 기업에 cause/links 불필요: {t}')
for i in F.get('issues', []): chk(i.get('links'), 'issue:' + i.get('title', '')[:16])
if len(F.get('issues', [])) > 5: W_.append('핵심 이슈 5개 초과')
if len(F.get('linkage', [])) > 3: W_.append('산업 간 연계 3개 초과')
for k, v in sectors.items():
    if len(v) > 200: W_.append(f'섹터 동향이 너무 김(200자 이내): {k}')
miss_s = [f'{i:02d}' for i in range(1, 17) if f'{i:02d}' not in sectors]
pass  # 특이사항 없는 섹터는 키를 생략하는 것이 정상
tot = sum(doms.values()) or 1
for d, c in doms.most_common(3):
    if tot >= 20 and c / tot > 0.25: W_.append(f'한 매체 25% 초과: {d} {c}/{tot}')
status = 'complete' if not miss and not extra and F else 'partial'
out = {'date': date, 'generatedAt': now.isoformat(), 'status': status, 'issues': F.get('issues', []), 'linkage': F.get('linkage', []),
       'schedule': F.get('schedule', []), 'candidates': F.get('candidates', []), 'sectors': sectors, 'notes': notes}
dump(P('companies', date + '.json'), out)
idx = load(P('index.json')); lst = idx.setdefault('companies', [])
if date not in lst: lst.insert(0, date)
idx['latestCompanies'] = lst[0]; idx['updated'] = now.isoformat(); dump(P('index.json'), idx)
print(f'companies/{date}.json: status={status} notes={len(notes)}/57 issues={len(out["issues"])} sectors={len(sectors)}')
print('경고 %d건' % len(W_)); [print(' -', w) for w in W_[:40]]
