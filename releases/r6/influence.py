"""Period-specific omission sensitivity. No linkage across periods."""
from csv import DictReader,DictWriter
from math import fsum,isclose
from statistics import fmean
from itertools import product
def read(file):
    with open(file, newline='') as f: return list(DictReader(f))
projects=read('epoch_eligible_project_counts.csv')
summaries=read('Table_S2.csv')
rows=[]
for row in summaries:
    outcome=row['outcome']
    name={'Triple co-detection':'Ybt_Aerobactin_Carb'}.get(outcome,outcome)
    m=int(row['minimum'])
    means=[]; ranges=[]; sizes=[]
    for period in ('2010-2014','2020-2024'):
        v=[100*int(x[name])/int(x['Total']) for x in projects if x['Epoch']==period and int(x['Total'])>=m]
        n=len(v)
        assert n>=2
        # Allow either no omission or any single omission within a period
        mean=fmean(v)
        variants=[mean]+[(fsum(v)-q)/(n-1) for q in v]
        # Verify with direct re-averaging
        assert all(isclose(fmean(v[:i]+v[i+1:]),variants[i+1],abs_tol=1e-10) for i in range(n))
        sizes.append(n);means.append(mean);ranges.append(variants)
    delta=means[1]-means[0]
    assert isclose(delta,float(row['mean_pct']),abs_tol=1e-10)
    lo=min(ranges[1])-max(ranges[0]);hi=max(ranges[1])-min(ranges[0])
    variants=[late-early for early,late in product(*ranges)]
    assert lo==min(variants) and hi==max(variants)
    pooled=float(row['pooled']);restricted=float(row['eligible_pct'])
    rows.append(dict(outcome=outcome,minimum=m,early_n=sizes[0],late_n=sizes[1],pooled=pooled,eligibility_change=restricted-pooled,weight_change=delta-restricted,project_contrast=delta,lower_omission=lo,upper_omission=hi,includes_zero_in_range=lo<=0<=hi))
with open('Table_S4.csv','w',newline='') as f:
    out=DictWriter(f,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
import matplotlib.pyplot as plt
plt.rcParams['pdf.fonttype']=42
fig,ax=plt.subplots(figsize=(8.8,5.4))
ax.axvline(0,color='#435664',ls='--',lw=1)
for k,(name,col) in enumerate(zip(['NDM','KPC','Triple co-detection'],['#00695d','#9d4716','#184c83'])):
    block=[r for r in rows if r['outcome']==name]
    for j,r in enumerate(block):
        y=13-5*k-j
        low,high=r['lower_omission'],r['upper_omission']
        ax.hlines(y,low,high,color=col,linewidth=1.9)
        ax.plot([low,high],[y,y],color=col,marker='|',ms=8,ls='none')
        ax.scatter(r['project_contrast'],y,s=33,color=col,zorder=3)
        ax.text(1.02,y,format(r['project_contrast'],'+.2f'),transform=ax.get_yaxis_transform(),ha='left',va='center',fontsize=10,color=col)
    if k<2:ax.axhline(9-5*k,color='#dfe6eb',lw=1)
ax.set_yticks([13-5*i-j for i in range(3) for j in range(4)],[f"{r['outcome']}   ≥{r['minimum']}" for r in sorted(rows,key=lambda r:(['NDM','KPC','Triple co-detection'].index(r['outcome']),r['minimum']))])
ax.set_xlim(-35,27);ax.set_ylim(-.75,13.8)
ax.set_axisbelow(True);ax.grid(axis='x',lw=.6,color='#e0e7ed');ax.spines[['top','right','left']].set_visible(False)
ax.tick_params(axis='y',length=0,pad=8);ax.set_xlabel('Change in mean detection (percentage points)',labelpad=8)
ax.text(1.02,1.025,'Estimate',transform=ax.transAxes,fontsize=10,fontweight='bold')
fig.subplots_adjust(left=.29,right=.89,bottom=.14,top=.9)
for ext in ('pdf','png'):fig.savefig('Figure3.'+ext,dpi=400,bbox_inches='tight')
