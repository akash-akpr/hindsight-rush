"""Balance report: flagged rounds, tier shifts against an older answer key, and a
simulated crowd and strategies on random daily sets.
  python3 scripts/analysis/balance.py OLD_PROMPTS.json   (from the repo root)
START, STAKE and the crowd weights W are read from src/index.html, so this always
matches the game. Daily sets are sampled at random (not all 5-category combinations,
which no longer fit in memory). Categories in OLD that are gone or renamed are
skipped with a warning.
"""
import json,random,re,sys,statistics as st
_src=open('src/index.html').read()
def _const(name):
    m=re.search(r'\b'+name+r'=(\d+)',_src)
    if not m: sys.exit(f"balance.py: can't find {name}= in src/index.html")
    return int(m.group(1))
STAKE=_const('STAKE');START=_const('START')
W={int(k):int(v) for k,v in re.findall(r'(\d):(\d+)',re.search(r'const W=\{([^}]*)\}',_src).group(1))}
print(f"stake ${STAKE:,}, start ${START:,}, crowd weights {W}")
new=json.load(open('data/prompts.json'));old=json.load(open(sys.argv[1]))
PER=[p['id'] for p in new['periods']]
pnl=lambda r,l:max(-STAKE,STAKE*r*l)
def items(c,p): return [(it[0],it[1],it[3][p][0],it[3][p][1],it[4] if len(it)>4 else 0) for it in c['items'] if p in it[3]]
def q(v,f):
    v=sorted(v);return v[min(len(v)-1,int(f*len(v)))]
print("== flagged rounds (cat x period)")
flags=[]
rows={}
for c in new['prompts']:
  for p in PER:
    its=items(c,p);n=len(its)
    if not n: continue
    L=sum(1 for i in its if i[2]<0);Wn=n-L
    pn=sorted([(pnl(i[2],i[3]),i) for i in its],key=lambda x:-x[0],reverse=True)
    pos=[x for x in pn if x[0]>0];best=sum(x[0] for x in pos)
    top=pos[0] if pos else (0,None);share=top[0]/best if best else 0
    deep=sum(1 for i in its if i[3]>=2);d3=sum(1 for i in its if i[3]==3)
    dshare=deep/n
    dpay=sum(1 for i in its if i[3]>=2 and i[2]>0)
    f=[]
    if L<4:f.append(f'losers={L}')
    if Wn<4:f.append(f'winners={Wn}')
    if share>0.40:f.append(f'top {top[1][0]} {share:.0%}')
    if dshare>=0.30:f.append(f'deep {dshare:.0%}')
    if n<8:f.append(f'n={n}')
    rows[(c['id'],p)]=(n,L,Wn,deep,d3,dpay,share,top[1][0] if top[1] else '',top[0],best)
    if f:flags.append((c['id'],p,n,L,Wn,round(dshare,2),round(share,2),top[1][0] if top[1] else '','; '.join(f)))
print("cat|per|n|L|W|deep%|topshare|top|flags")
for f in flags:print(*f,sep='|')
import collections
cnt=collections.Counter()
for f in flags:
  for t in f[-1].split('; '):cnt[(f[1],t.split('=')[0].split(' ')[0])]+=1
print(sorted(cnt.items()))
print("total cells",len(rows),"flagged",len(flags))
print("== per-period flags summary: share of cats with deep>=30%, top>40%")
for p in PER:
  r=[v for k,v in rows.items() if k[1]==p]
  print(p,"cats",len(r),"deep>=30%:",sum(1 for v in r if v[3]/v[0]>=.3),"top>40%:",sum(1 for v in r if v[6]>.4),"L<4:",sum(1 for v in r if v[1]<4),"W<4:",sum(1 for v in r if v[2]<4),"median n",st.median(v[0] for v in r),"median top share %.2f"%st.median(v[6] for v in r))
# tier shift
print("== tier shift on old 113 tickers")
oldt={}
for c in old['prompts']:
  for it in c['items']:
    for p,(r,l) in it[3].items(): oldt[(it[0],p)]=(r,l)
newt={}
for c in new['prompts']:
  for it in c['items']:
    for p,(r,l) in it[3].items(): newt[(it[0],p)]=(r,l)
tick={k[0] for k in oldt}
print("old tickers",len(tick))
for p in PER:
  ks=[k for k in oldt if k[1]==p and k in newt]
  ch=[k for k in ks if oldt[k][1]!=newt[k][1]]
  ret=[k for k in ks if abs(oldt[k][0]-newt[k][0])>1e-4]
  up=sum(1 for k in ch if newt[k][1]>oldt[k][1]);dn=len(ch)-up
  print(p,"n",len(ks),"changed",len(ch),f"(more leveraged {up}, less {dn})","ret changed",len(ret),"by 2+ tiers",sum(1 for k in ch if abs(oldt[k][1]-newt[k][1])==2))
  if p in('5y','2025'):print("  ",[(k[0],oldt[k][1],newt[k][1]) for k in ch][:40])
# distribution of tiers
for nm,dd in(('old',oldt),('new',newt)):
  for p in PER:
    c=collections.Counter(l for (t,pp),(r,l) in dd.items() if pp==p);print(nm,p,dict(sorted(c.items())))
# sim
def simround(its,g,k=None):
    pool=its[:];k=k or 1+int(g.random()*4);t=0
    for _ in range(min(k,len(pool))):
        tot=sum(W[i[3]] for i in pool);r=g.random()*tot;x=0
        while True:
            r-=W[pool[x][3]]
            if r<=0:break
            x+=1
        t+=pnl(pool[x][2],pool[x][3]);pool.pop(x)
    return t
def strat(its,kind,g):
    # famous: top-3 by 1x; everything: all names (typing limit 30s -> ~8); deep: only 2x/3x up to 4
    if kind=='famous':
        pool=[i for i in its if i[3]==1] or its;g.shuffle(pool);return sum(pnl(i[2],i[3]) for i in pool[:3])
    if kind=='everything':
        pool=its[:];g.shuffle(pool);return sum(pnl(i[2],i[3]) for i in pool[:10])
    if kind=='deep':
        pool=[i for i in its if i[3]>=2];g.shuffle(pool);return sum(pnl(i[2],i[3]) for i in pool[:4])
    if kind=='best':  # hindsight oracle w/ 4 picks
        return sum(sorted([pnl(i[2],i[3]) for i in its],reverse=True)[:4])
    if kind=='skilled': # knows ~6 names incl. mix, picks 5 unbiased (no weight)
        pool=its[:];g.shuffle(pool);return sum(pnl(i[2],i[3]) for i in pool[:5])
def game(cats,p,g,kind=None):
    b=START
    for c in cats:
        its=items(c,p)
        b+= simround(its,g) if kind is None else strat(its,kind,g)
    return b
def dist(v):return f"p10 {q(v,.1):.0f} p50 {q(v,.5):.0f} p90 {q(v,.9):.0f} sd {st.pstdev(v):.0f}"
g=random.Random(7)
newd_={c['id']:c for c in new['prompts']}
qmap={c['q']:c['id'] for c in new['prompts']}
# Match old categories to new ones by title (old files may predate ids); skip any that are gone or renamed.
keep=[]
for c in old['prompts']:
    cid=qmap.get(c['q']) or (c.get('id') if c.get('id') in newd_ else None)
    if cid is None:print(f"warning: old category {c['q']!r} not in the new data (renamed or removed); skipped",file=sys.stderr);continue
    c['id']=cid;keep.append(c)
old['prompts']=keep
oldids=[c['id'] for c in old['prompts']][:5];print('old cats (first 5 used as the fixed set)',oldids)
newd={c['id']:c for c in new['prompts']}
oldset=[newd[i] for i in oldids if i in newd]
oldraw={c['id']:c for c in old['prompts']}
print("== focus rounds")
for cid,p in [('ai','5y'),('pay-monthly','5y'),('ballpark','5y'),('drinks','5y'),('ai','2023'),('ai','2024')]:
    if cid not in newd_ or p not in PER:print('skip focus round',cid,p,'(not in the data)');continue
    c=newd_[cid];its=sorted(items(c,p),key=lambda i:-pnl(i[2],i[3]))
    print(cid,p,len(its),'top6:',[(i[0],round(i[2],2),i[3],round(pnl(i[2],i[3]))) for i in its[:6]],'bottom3:',[(i[0],round(i[2],2),i[3]) for i in its[-3:]],'best4 sum',sum(round(pnl(i[2],i[3])) for i in its[:4]),'max share of best4 %.0f%%'%(100*pnl(its[0][2],its[0][3])/sum(pnl(i[2],i[3]) for i in its[:4])))
print("== sim crowd: fixed old-5 (old data) / fixed old-5 (new data) / daily random 5 (new data, all days)")
IDS=sorted(newd)
def pick5(g):return random.Random(g.random()).sample(IDS,min(5,len(IDS)))  # one random daily set
for p in PER:
    o=[game([oldraw[i] for i in oldids],p,g) for _ in range(4000)]
    n5=[game(oldset,p,g) for _ in range(4000)]
    dl=[game([newd[i] for i in pick5(g)],p,g) for _ in range(6000)]
    print(p,"| old5/old data:",dist(o));print("  old5/new data:",dist(n5));print("  daily:",dist(dl))
print("== strategies, daily sets")
for p in PER:
    out=[]
    for kind in('crowd','famous','everything','deep','skilled','best'):
        v=[game([newd[i] for i in pick5(g)],p,g,None if kind=='crowd' else kind) for _ in range(4000)]
        out.append(f"{kind}: {q(v,.1):.0f}/{q(v,.5):.0f}/{q(v,.9):.0f}")
    print(p,' | '.join(out))
# per-day-set extremes: mean sim by set
print("== per-set mean crowd score (analytic via mc) extremes")
for p in PER:
    res=[]
    r1=random.Random(1)
    for cs in (tuple(sorted(r1.sample(IDS,min(5,len(IDS))))) for _ in range(500)):
        v=[game([newd[i] for i in cs],p,g) for _ in range(40)];res.append((st.mean(v),cs))
    res.sort();ms=[r[0] for r in res]
    print(p,"set-mean p5 %.0f p50 %.0f p95 %.0f min %.0f max %.0f"%(q(ms,.05),q(ms,.5),q(ms,.95),ms[0],ms[-1]),"worst",res[0][1],"best",res[-1][1])
