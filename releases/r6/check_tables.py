"""Independent arithmetic check using released aggregate inputs. Run with the extracted R6 statistics directory as argument."""
import csv,sys,math,statistics,hashlib
from pathlib import Path
import numpy as np
base=Path(sys.argv[1])
def check(v,where):
    if not v: raise ValueError(where)
def read(f):
    with open(base/f,encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
for f in ['epoch_pooled_counts.csv','epoch_eligible_project_counts.csv','Table_S1.csv','Table_S2.csv']:
    print(f,hashlib.sha256((base/f).read_bytes()).hexdigest())
p=read('epoch_pooled_counts.csv');g=read('epoch_eligible_project_counts.csv')
s=read('Table_S1.csv');d=read('Table_S2.csv')
check([len(t) for t in [p,g,s,d]]==[8,874,48,12],'input dimensions')
check(len({(r['Epoch'],r['Epoch_project_index']) for r in g})==874,'duplicate index')
periods=['2010-2014','2015-2019','2020-2024','2025']
names={'NDM':'NDM','KPC':'KPC','Triple co-detection':'Ybt_Aerobactin_Carb'}
rng=np.random.default_rng(20261231)
def single(rows,**filters):
    hits=[r for r in rows if all(r[k]==str(v) for k,v in filters.items())]
    check(len(hits)==1,filters)
    return hits[0]
def verify(row,values):
    for key,value in values.items():
        check(math.isclose(float(row[key]),value,rel_tol=0,abs_tol=1e-9),(key,row,value))
def summary(group,k):
    total=sum(int(r['Total']) for r in group)
    pos=sum(int(r[k]) for r in group)
    check(all(0<=int(r[k])<=int(r['Total']) for r in group),k)
    return total,pos,100*pos/total
contrasts={}
for ep,expected in zip(periods,[13704,44643,45991,4127]):
    raw=single(p,Epoch=ep,Analysis='Raw')
    cut=single(p,Epoch=ep,Analysis='Without_annual_dominant')
    check(int(raw['Total'])==expected,ep)
    for m in (10,25,50,100):
        group=[r for r in g if r['Epoch']==ep and int(r['Total'])>=m]
        size=len(group)
        # Reconstruct frequency weights instead of indexing outcome vectors
        draws=rng.integers(size,size=(10000,size))
        freq=np.array([np.bincount(row,minlength=size) for row in draws])
        for name,k in names.items():
            n,x,v=summary([raw],k);a,b,c=summary([cut],k);i,j,z=summary(group,k)
            check(0<=x-j<=n-i and 0<=x-b<=n-a,(name,ep,m))
            percentages=[100*int(r[k])/int(r['Total']) for r in group]
            mean=statistics.fmean(percentages)
            dist=sorted(freq.dot(percentages)/size)
            def q(frac):
                index=frac*(len(dist)-1);u=int(index)
                return dist[u]+(index-u)*(dist[u+1]-dist[u])
            values=dict(n=n,positive=x,pooled=v,retained_n=a,retained_positive=b,retained_pct=c,projects=size,eligible_n=i,eligible_positive=j,eligible_pct=z,mean_pct=mean,low=q(.025),high=q(.975))
            verify(single(s,period=ep,outcome=name,minimum=m),values)
            contrasts[ep,name,m]=values
for name in names:
    for m in (10,25,50,100):
        changes={k:contrasts[periods[2],name,m][k]-contrasts[periods[0],name,m][k] for k in ['pooled','retained_pct','eligible_pct','mean_pct']}
        verify(single(d,outcome=name,minimum=m),changes)
print('PASS: 48 S1 estimates with 96 bootstrap limits and 12 S2 rows with 48 contrasts matched within 1e-9.')
print('Scope: arithmetic conditional on the R6 aggregate inputs and published sampling rules. No primary source validation or adjusted model.')
