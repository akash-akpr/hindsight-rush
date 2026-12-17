import json,random,statistics as st
d=json.load(open('data/prompts.json'));P=d['prompts'];PERS=[p['id'] for p in d['periods']]
ST=2500;W={1:8,2:3,3:1}
def pay(r,l):return max(-ST,round(ST*r*l))
def items(p,per):return [(it[0],it[3][per][0],it[3][per][1]) for it in p['items'] if per in it[3]]
def q(a,f):a=sorted(a);return a[min(len(a)-1,int(f*len(a)))]
def pick(its,k,mode,g):
    pool=its[:]
    if mode=='fam':pool=[i for i in pool if i[2]==1]
    if mode=='deep':pool=[i for i in pool if i[2]>1]
    out=[]
    for _ in range(min(k,len(pool))):
        w=[W[i[2]] if mode in('crowd','all') and mode=='crowd' else 1 for i in pool]
        i=g.choices(range(len(pool)),w)[0];out.append(pool.pop(i))
    return out
def rsum(its,k,mode,g):return sum(pay(i[1],i[2]) for i in pick(its,k,mode,g))
g=random.Random(1);N=3000
L=[p for p in P if p.get('letter')];Nn=[p for p in P if not p.get('letter')]
out=[]
def stats(p,per):
    its=items(p,per);pp=[pay(r,l) for _,r,l in its]
    up=sum(1 for x in pp if x>0);deep=[x for x in its if x[2]>1]
    best=max(range(len(its)),key=lambda i:pp[i]);
    return dict(n=len(its),up=up,mean=st.mean(pp),best=pp[best],bt=its[best][0],bl=its[best][2],worst=min(pp),deep=len(deep),deepup=sum(1 for x in deep if pay(x[1],x[2])>0),
      fam=sum(1 for x in its if x[2]==1),famup=sum(1 for x in its if x[2]==1 and pay(x[1],1)>0),fmean=st.mean([pay(r,l) for _,r,l in its if l==1] or [0]),
      top2=sorted(pp)[-2] if len(pp)>1 else 0,sumpos=sum(x for x in pp if x>0))
S=[('crowd(1-4)',2.5,'crowd'),('famous6',6,'fam'),('type10 any',10,'all'),('deep6',6,'deep')]
def rd(p,per,k,mode):
    its=items(p,per);r=[rsum(its,k,mode,g) for _ in range(N)];return q(r,.1),q(r,.5),q(r,.9),st.mean(r)
for per in PERS:
    out.append(f'\n### Period {per}\n')
    out.append('| letter round | n | up/down | 1x | deep (pay) | best | 2nd best | worst | mean/pick | 1x mean/pick |');out.append('|---|---|---|---|---|---|---|---|---|---|')
    for p in L:
        s=stats(p,per);out.append(f"| {p['letter']} | {s['n']} | {s['up']}/{s['n']-s['up']} | {s['fam']} ({s['famup']} up) | {s['deep']} ({s['deepup']}) | {s['best']:+} {s['bt']} {s['bl']}x | {s['top2']:+} | {s['worst']} | {s['mean']:+.0f} | {s['fmean']:+.0f} |")
    ns=[stats(p,per) for p in Nn if len(items(p,per))>=3]
    ups=[s['up']/s['n'] for s in ns]
    out.append(f"\nNormal rounds ({len(ns)}): median n={st.median(s['n'] for s in ns)}, up share median {st.median(ups):.2f} (p10 {q(ups,.1):.2f}, p90 {q(ups,.9):.2f}), mean/pick median {st.median(s['mean'] for s in ns):+.0f} (p10 {q([s['mean'] for s in ns],.1):+.0f}, p90 {q([s['mean'] for s in ns],.9):+.0f}), 1x mean/pick median {st.median(s['fmean'] for s in ns):+.0f}")
    out.append('\nPer-round results by strategy (p10 / p50 / p90, mean), $:\n')
    out.append('| strategy | letter rounds (avg of 7) | normal rounds (avg, sample 40) |');out.append('|---|---|---|')
    samp=g.sample([p for p in Nn if len(items(p,per))>=3],40)
    for name,k,mode in S:
        def avg(ps):
            r=[]
            for p in ps:
                kk=g.choice([1,2,3,4]) if name.startswith('crowd') else k
                r.append(rd(p,per,kk,mode))
            return ' / '.join(f'{st.mean(x[i] for x in r):+.0f}' for i in range(3))+f', mean {st.mean(x[3] for x in r):+.0f}'
        out.append(f'| {name} | {avg(L)} | {avg(samp)} |')
    # day level: crowd of 5 normal vs 4 normal + letter; player types 10 in letter
    def day(lets,pl):
        res=[]
        for _ in range(1500):
            ps=[g.choice(Nn) for _ in range(4)]+[g.choice(L)] if lets else [g.choice(Nn) for _ in range(5)]
            ps=[p for p in ps if items(p,per)]
            res.append(sum(rsum(items(p,per),g.choice([1,2,3,4]),'crowd',g) for p in ps))
        return res
    def daystrat(lets,mode,kl,kn):
        res=[]
        for _ in range(1500):
            ps=[g.choice(Nn) for _ in range(4)]+([g.choice(L)] if lets else [g.choice(Nn)])
            t=0
            for j,p in enumerate(ps):
                its=items(p,per)
                if not its:continue
                isl=lets and j==4
                t+=rsum(its,kl if isl else kn,mode,g)
            res.append(t)
        return res
    c0=day(False,0);c1=day(True,0)
    out.append('\nWhole-day P&L (5 rounds, excluding the $10k start), p10/p50/p90:\n')
    out.append('| scenario | p10 | p50 | p90 | beats % of crowd (same day type) |');out.append('|---|---|---|---|---|')
    def beat(r,c):return 100*sum(1 for x in c if x<r)/len(c)
    for nm,r,c in [('crowd, no letter',c0,c0),('crowd, with letter',c1,c1)]:
        out.append(f'| {nm} | {q(r,.1):+.0f} | {q(r,.5):+.0f} | {q(r,.9):+.0f} | - |')
    for nm,lets,mode,kl,kn in [('skilled: famous 5/rd, no letter',False,'fam',5,5),('skilled: famous 5/rd, letter rd types 10 any',True,'fam',10,5),('type everything: 10 any/rd, letter day',True,'all',10,10),('deep cuts only 5/rd, letter day',True,'deep',5,5),('famous only 5/rd, letter day',True,'fam',5,5)]:
        r=daystrat(lets,mode,kl,kn);c=c1 if lets else c0
        if nm.startswith('skilled: famous 5/rd, letter'):
            r2=[]
            for _ in range(1500):
                ps=[g.choice(Nn) for _ in range(4)]+[g.choice(L)];t=0
                for j,p in enumerate(ps):
                    its=items(p,per)
                    if its:t+=rsum(its,10 if j==4 else 5,'fam' if j<4 else 'all',g)
                r2.append(t)
            r=r2
        out.append(f'| {nm} | {q(r,.1):+.0f} | {q(r,.5):+.0f} | {q(r,.9):+.0f} | {beat(q(r,.5),c):.0f} (median player) |')
    # share of day variance from letter round
    lr=[rsum(items(g.choice(L),per),g.choice([1,2,3,4]),'crowd',g) for _ in range(3000)]
    nr=[rsum(items(g.choice(Nn),per),g.choice([1,2,3,4]),'crowd',g) for _ in range(3000)]
    out.append(f'\nCrowd single-round sd: letter {st.pstdev(lr):.0f} vs normal {st.pstdev(nr):.0f}; mean letter {st.mean(lr):+.0f} vs normal {st.mean(nr):+.0f}')
print('\n'.join(out))
