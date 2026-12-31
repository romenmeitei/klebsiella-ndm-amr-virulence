"""Run in this directory. Uses released aggregate data only."""
import numpy as np,pandas as pd
import matplotlib.pyplot as plt
p=pd.read_csv('epoch_pooled_counts.csv')
g=pd.read_csv('epoch_eligible_project_counts.csv')
assert len(g)==874 and g.Total.min()>=10 and not g.duplicated(['Epoch','Epoch_project_index']).any()
assert p[p.Analysis=='Raw'].Total.tolist()==[13704,44643,45991,4127]
keys=['NDM','KPC','Ybt_Aerobactin_Carb']
labels=['NDM','KPC','Triple co-detection']
rng=np.random.default_rng(20261231)
rows=[]
for ep,group in g.groupby('Epoch',sort=True):
 x=p[p.Epoch==ep].set_index('Analysis')
 for m in [10,25,50,100]:
  t=group[group.Total>=m]
  idx=rng.integers(len(t),size=(10000,len(t)))
  for k,label in zip(keys,labels):
   raw=x.loc['Raw'];rem=x.loc['Without_annual_dominant']
   assert (t[k]<=t.Total).all() and t.Total.sum()<=raw.Total
   v=100*t[k].to_numpy()/t.Total.to_numpy()
   ci=np.percentile(v[idx].mean(axis=1),[2.5,97.5])
   rows.append([ep,label,m,raw.Total,raw[k],100*raw[k]/raw.Total,rem.Total,rem[k],100*rem[k]/rem.Total,len(t),t.Total.sum(),t[k].sum(),100*t[k].sum()/t.Total.sum(),v.mean(),*ci])
s=pd.DataFrame(rows,columns='period outcome minimum n positive pooled retained_n retained_positive retained_pct projects eligible_n eligible_positive eligible_pct mean_pct low high'.split())
s.to_csv('Table_S1.csv',index=False)
v=s.set_index(['period','outcome','minimum'])[['pooled','retained_pct','eligible_pct','mean_pct']]
d=v.loc['2020-2024']-v.loc['2010-2014']
d.to_csv('Table_S2.csv')
print(s[s.minimum==10].round(2).to_string(index=False));print(d.round(2));print(s[s.outcome=='NDM'].pivot(index='period',columns='minimum',values='projects'))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'text.color':'#14374D'})
colors=['#144f79','#bc501c','#008477']
for figid in [1,2]:
 fig,ax=plt.subplots(1,3,figsize=(9.5,4.1),sharey=True)
 for i,(a,label) in enumerate(zip(ax,labels)):
  z=s[s.outcome==label];w=z[z.minimum==10]
  a.set_title('('+ 'abc'[i]+')'+'   '+label,loc='left',fontsize=11,fontweight='bold');a.grid(axis='y',color='#dfe6ea');a.set_axisbelow(True)
  if figid==1:
   for j,(key,lab) in enumerate(zip(['pooled','eligible_pct','mean_pct'],['All assemblies','Eligible assemblies','Equal project weights'])):
    a.plot(np.arange(4)+(j-1)*.15,w[key],['o','s','^'][j],color=colors[j],label=lab,ms=6)
   a.axvline(2.5,ls=':',color='#aaa');a.set_xticks(range(4),['2010–14','2015–19','2020–24','2025'],fontsize=8);a.set_xlim(-.45,3.45)
  else:
   for j,ep in enumerate(['2010-2014','2020-2024']):
    b=z[z.period==ep];a.errorbar(np.arange(4)+.14*j,b.mean_pct,yerr=[b.mean_pct-b.low,b.high-b.mean_pct],fmt=['o','s'][j],capsize=3,color=colors[j],label=ep)
   a.set_xticks(np.arange(4)+.07,['10','25','50','100']);a.set_xlim(-.5,3.6);a.set_xlabel('Minimum assemblies per project',fontsize=9)
 ax[0].set_ylabel('Detection (%)' if figid==1 else 'Mean project detection (%)')
 ax[0].set_ylim(bottom=0)
 fig.subplots_adjust(bottom=.25,wspace=.1)
 fig.legend(*ax[0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False)
 for ext in ['png','pdf']:fig.savefig('Figure'+str(figid)+'.'+ext,bbox_inches='tight',dpi=400)
 plt.close()
