#!/usr/bin/env python3
"""parts/DATE[-evening]-part1~4.json 을 합쳐 reports/DATE[-evening].json 을 만들고 index.json 을 갱신한다.
사용: python3 scripts/merge_report.py DATE [evening] [--root DIR]
섹션 순서·빈 섹션·주식 골격·note 비우기·counts·status·점검 경고를 모두 이 스크립트가 처리한다.
같은 섹션 id 가 여러 파일에 있으면 기사가 있는 쪽을, 둘 다 있으면 번호가 큰 파일을 쓴다."""
import json, os, sys, re, datetime, collections
from urllib.parse import urlparse

a = [x for x in sys.argv[1:]]
root = '.'
if '--root' in a:
    i = a.index('--root'); root = a[i + 1]; del a[i:i + 2]
date = a[0]; ev = 'evening' in a[1:]
tag = date + ('-evening' if ev else '')
KST = datetime.timezone(datetime.timedelta(hours=9))
now = datetime.datetime.now(KST).replace(microsecond=0)
P = lambda *x: os.path.join(root, *x)
def load(p):
    with open(p, encoding='utf-8') as f: return json.load(f)
def dump(p, o):
    with open(p, 'w', encoding='utf-8') as f: json.dump(o, f, ensure_ascii=False, indent=2); f.write('\n')

REG = ['정치 및 외교', '경제', '사회 및 문화', '사건사고']
R2 = '2. 권역별 뉴스'
SPEC = [
 ('headline', '1. 헤드라인', '헤드라인', ['오늘의 헤드라인']),
 ('asia-pacific', R2, '1) 아시아-태평양', REG), ('china', R2, '2) 중국', REG), ('usa', R2, '3) 미국', REG),
 ('eu-east', R2, '4) 유럽 (1) 동유럽', REG), ('eu-west', R2, '4) 유럽 (2) 서유럽', REG),
 ('latam', R2, '5) 중남미', REG), ('middle-east', R2, '6) 중동', REG), ('africa', R2, '7) 아프리카', REG),
 ('economy', '3. 경제', '경제', ['헤드라인', '한국 주식시장', '미국 주식시장', '주요 기업']),
 ('stocks', '4. 주식', '주식', []),
 ('tech', '5. 기술과학', '기술과학', ['주요 기사']),
]
STK = [('core', '해외투자(코어)'), ('hedge', '해외투자(헤지 및 방어)'), ('isa', '국내투자(ISA)'), ('reserve', '국내투자(예비자금)'),
       ('pension', '국내투자(연금저축)'), ('irp', '국내투자(IRP)'), ('etf', '주요 ETF'), ('crypto', '가상화폐')]
def n_items(s): return sum(len(g.get('items', [])) for g in s.get('groups', []))

found = {}
files = [f for f in os.listdir(P('parts')) if re.fullmatch(re.escape(tag) + r'-part\d+\.json', f)]
files.sort(key=lambda f: int(re.search(r'part(\d+)', f).group(1)))
if not files: sys.exit('parts 파일이 없습니다: ' + tag)
for f in files:
    for s in load(P('parts', f)).get('sections', []):
        old = found.get(s['id'])
        if old is None or n_items(s) > 0 or n_items(old) == 0: found[s['id']] = s

sections, missing = [], []
for sid, part, name, gnames in SPEC:
    s = found.get(sid)
    if s is None:
        s = {'id': sid, 'part': part, 'name': name, 'groups': [{'name': g, 'items': [], 'note': ''} for g in gnames], 'note': ''}
        if sid != 'stocks': missing.append(sid)
    s['part'], s['name'] = part, name
    s['note'] = ''
    for g in s.get('groups', []): g['note'] = ''
    if sid == 'stocks':
        s['groups'] = []
        s['dashboard'] = [{'id': i, 'name': n, 'tables': []} for i, n in STK]
    if sid == 'economy' and 'dashboard' not in s:
        s['dashboard'] = []; missing.append('economy.dashboard')
    sections.append(s)

items = sum(n_items(s) for s in sections)
empty = sum(1 for s in sections for g in s['groups'] if not g.get('items'))
status = 'complete' if not missing and (ev or empty <= 3) else 'partial'  # Evening 은 새 소식만 담아 빈 칸이 많은 것이 정상
since = None
if ev:
    mp = P('reports', date + '.json')
    since = load(mp).get('generatedAt') if os.path.exists(mp) else date + 'T00:00:00+09:00'
rep = {'date': date}
if ev: rep['edition'] = 'evening'
rep['title'] = date.replace('-', '. ') + '. Daily News Report' + (' · Evening' if ev else '')
if ev: rep['since'] = since
rep.update({'generatedAt': now.isoformat(), 'status': status, 'counts': {'items': items, 'emptyGroups': empty}, 'notes': [], 'sections': sections})
dump(P('reports', tag + '.json'), rep)

idx = load(P('index.json'))
idx['updated'] = now.isoformat()
if ev:
    lst = idx.setdefault('evening', [])
    if date not in lst: lst.insert(0, date)
    idx['latestEvening'] = lst[0]
else:
    lst = idx.setdefault('dates', [])
    if date not in lst: lst.insert(0, date)
    idx['latest'] = lst[0]
dump(P('index.json'), idx)

# ---- 점검 경고 ----
W = []
BAD = ['fool.com', 'stocktitan', 'closingprint', 'investing.com', 'fxstreet', 'investmentnews', 'benzinga', 'seekingalpha', 'prnewswire', 'businesswire',
       'globenewswire', 'tldr.tech', 'yahoo.com', 'msn.com', 'globaltimes', 'rt.com', 'kcna', 'theneuron']
MEMO = ['확인하지 못', '확인되지 않아', '대체함', '대체했', '재게재', '배경으로 포함', '며칠 전 기사']
doms = collections.Counter(); urls = set()
for s in sections:
    for g in s['groups']:
        for it in g.get('items', []):
            t = it.get('title_ko', '?')[:24]
            if not it.get('links'): W.append(f'링크 없음: {s["id"]}/{g["name"]}/{t}')
            if any(m in it.get('summary', '') for m in MEMO): W.append(f'요약에 작업 메모 의심: {s["id"]}/{t}')
            for l in it.get('links', []):
                u = l.get('url', '')
                if not u.startswith('https://'): W.append(f'https 아님: {u[:60]}')
                d = urlparse(u).netloc.lower().removeprefix('www.')
                doms[d] += 1; urls.add(u)
                if any(b in d for b in BAD): W.append(f'쓰지 않는 출처: {d} ({s["id"]}/{t})')
for s in sections:
    if ev or s['id'] in ('headline', 'tech', 'stocks'): continue
    lim = 8 if s['id'] in ('china', 'usa', 'asia-pacific', 'eu-west') else 5
    for g in s['groups']:
        if len(g.get('items', [])) > lim: W.append(f'기사 수 초과: {s["id"]}/{g["name"]} {len(g["items"])}>{lim}')
tot = sum(doms.values()) or 1
for d, c in doms.most_common(3):
    if c / tot > 0.25: W.append(f'한 매체 25% 초과: {d} {c}/{tot}')
if ev and os.path.exists(P('reports', date + '.json')):
    mu = {l.get('url') for s in load(P('reports', date + '.json'))['sections'] for g in s['groups'] for it in g.get('items', []) for l in it.get('links', [])}
    for s in sections:
        for g in s['groups']:
            for it in g.get('items', []):
                if not it.get('update') and any(l.get('url') in mu for l in it.get('links', [])):
                    W.append(f'Morning 과 같은 주소(update 아님): {s["id"]}/{it.get("title_ko","")[:24]}')
eco = next(s for s in sections if s['id'] == 'economy')
if not eco.get('dashboard'): W.append('economy.dashboard 비어 있음')
else:
    for r in eco['dashboard']:
        for t in r.get('tables', []):
            for row in t.get('rows', []):
                for k in ('value', 'period', 'source', 'url'):
                    if not row.get(k): W.append(f'지표 행 {k} 없음: {r["id"]}/{row.get("name")}')
print(f'{tag}: status={status} items={items} emptyGroups={empty} missing={missing or "-"} parts={len(files)}')
print('경고 %d건' % len(W)); [print(' -', w) for w in W[:40]]

# ---- 오래된 중간 파일 정리: parts 는 합친 뒤에는 쓸모가 없어 3일 지난 것은 지운다(저장소 용량·clone 시간 절약) ----
try:
    cut = (now - datetime.timedelta(days=3)).strftime('%Y-%m-%d'); n = 0
    for f in os.listdir(P('parts')):
        m = re.match(r'(\d{4}-\d{2}-\d{2})', f)
        if m and m.group(1) < cut: os.remove(P('parts', f)); n += 1
    if n: print(f'오래된 parts {n}개 삭제')
except Exception as e: print('parts 정리 건너뜀', e)
