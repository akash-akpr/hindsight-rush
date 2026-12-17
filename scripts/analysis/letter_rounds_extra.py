import json,random,statistics as st,sys
sys.path.insert(0,'scripts/analysis')
d=json.load(open('data/prompts.json'));P=d['prompts'];PERS=[p['id'] for p in d['periods']]
ST=2500;W={1:8,2:3,3:1}
pay=lambda r,l:max(-ST,round(ST*r*l))
items=lambda p,per:[(it[3][per][0],it[3][per][1]) for it in p['items'] if per in it[3]]
L=[p for p in P if p.get('letter')];N=[p for p in P if not p.get('letter')]
g=random.Random(2)
def pk(its,k,w):
    pool=its[:];t=0
    for _ in range(min(k,len(pool))):
        i=g.choices(range(len(pool)),[W[x[1]] if w else 1 for x in pool])[0];x=pool.pop(i);t+=pay(*x)
    return t
def q(a,f):a=sorted(a);return a[int(f*len(a))]
for per in PERS:
    nb=sorted(max(pay(*x) for x in items(p,per)) for p in N if items(p,per))
    lb=sorted(max(pay(*x) for x in items(p,per)) for p in L)
    # day: crowd either 1-4 in letter, or 3-8 in letter
    def crowd(kl):
        r=[]
        for _ in range(1500):
            ps=[g.choice(N) for _ in range(4)]
            t=sum(pk(items(p,per),g.randint(1,4),1) for p in ps)+pk(items(g.choice(L),per),g.randint(*kl),1);r.append(t)
        return r
    def player(k):
        r=[]
        for _ in range(1500):
            ps=[g.choice(N) for _ in range(4)]
            t=sum(pk(items(p,per),3,1) for p in ps)+pk(items(g.choice(L),per),k,1);r.append(t)
        return r
    c14=crowd((1,4));c38=crowd((3,8))
    out=[f'{per}: best normal-round answer median {nb[len(nb)//2]:+}, p90 {q(nb,.9):+}, max {nb[-1]:+}; letter best median {lb[3]:+}']
    for k in (4,8,12):
        p=player(k);med=q(p,.5)
        out.append(f'  player 3/rd normal + {k} in letter (famous-weighted): median {med:+}; beats {100*sum(x<med for x in c14)/1500:.0f}% of crowd 1-4, {100*sum(x<med for x in c38)/1500:.0f}% of crowd 3-8')
    print('\n'.join(out))
