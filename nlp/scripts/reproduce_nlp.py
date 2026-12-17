"""Recalculate reporting statistics from minimized inputs, not retrain NLP models."""
import argparse,json,pathlib,sys,math
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,roc_curve,precision_recall_curve
p=argparse.ArgumentParser();p.add_argument('--inputs',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);T=a.out/'tables';F=a.out/'figures';T.mkdir();F.mkdir();I=a.inputs
counts=pd.read_csv(I/'outcome_counts.csv',dtype={'Stage':str});weights=pd.read_csv(I/'sampling_counts.csv').set_index('Category');weights['w']=weights.Population/weights.Sample;groups=pd.read_csv(I/'bootstrap_group_counts.csv');scores=pd.read_csv(I/'score_counts.csv',float_precision='round_trip');history=pd.read_csv(I/'historical_counts.csv');meta=pd.read_csv(I/'metadata_counts.csv');ex=json.loads((I/'export_report.json').read_text())
A='Auto_Retained_Primary';M='Manual_Abstention_Audit';outcomes=['Accept','Correct','Reject','Insufficient_Evidence','Not_Applicable'];counts['Reviewed']=counts[outcomes].sum(axis=1);counts['Evaluable']=counts[outcomes[:3]].sum(axis=1);counts['Semantic']=counts.Accept+counts.Correct
for stage in ['5D','5F']: assert counts.loc[counts.Stage.eq(stage),'Reviewed'].sum()==450
f=counts[counts.Stage.eq('5F')].copy();auto=f[f.Stratum.eq(A)].copy();manual=f[f.Stratum.eq(M)].copy();assert auto.Reviewed.sum()==300 and manual.Reviewed.sum()==150
assert dict(zip(auto.Category,auto.Reviewed))==weights.Sample.to_dict();assert weights.Population.sum()==440
w=auto.Category.map(weights.w);den=np.dot(w,auto.Evaluable);point={k:float(np.dot(w,auto[c])/den) for k,c in [('Semantic PPV','Semantic'),('Exact PPV','Accept'),('Correction rate','Correct'),('Rejection rate','Reject')]}
# Reconstruct group-level sufficient statistics using the original category weights.
groups['w']=groups.Category.map(weights.w);assert groups.w.notna().all();assert groups[outcomes[:3]].sum().tolist()==auto[outcomes[:3]].sum().tolist()
groups['den']=groups[outcomes[:3]].sum(axis=1)*groups.w;groups['sem']=(groups.Accept+groups.Correct)*groups.w;groups['exact']=groups.Accept*groups.w;groups['corr']=groups.Correct*groups.w
G=groups.groupby('Group',sort=True)[['den','sem','exact','corr']].sum().to_numpy();rng=np.random.default_rng(20260812);draws=rng.choice(np.arange(len(G)),size=(5000,len(G)),replace=True);sums=G[draws].sum(axis=1);boot=sums[:,1:]/sums[:,0,None];ci=np.quantile(boot,[.025,.975],axis=0)
y=np.repeat(scores.Semantic_valid.to_numpy(),scores.Count.to_numpy());s=np.repeat(scores.NLP_v32_Probability.to_numpy(),scores.Count.to_numpy());assert len(y)==437 and y.sum()==306
roc=roc_auc_score(y,s);ap=average_precision_score(y,s);brier=brier_score_loss(y,s)
rel=pd.DataFrame({'p':s,'y':y});rel['Bin']=pd.cut(rel.p,np.linspace(0,1,6),include_lowest=True);rel=rel.groupby('Bin',observed=False).agg(N=('y','size'),Mean_score=('p','mean'),Semantic_fraction=('y','mean')).reset_index();rel['Bin']=rel.Bin.astype(str)

def wilson(k,n):
 z=1.959963984540054;ph=k/n;v=1+z*z/n;mid=(ph+z*z/(2*n))/v;rad=z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/v;return mid-rad,mid+rad
rows=[]
def metric(name,value,lo=None,hi=None,gate=None,op=None,scope=''):
 rows.append(dict(Metric=name,Estimate=value,CI_low=lo,CI_high=hi,Criterion=gate,Direction=op,Gate_result='' if gate is None else ('PASS' if (value>=gate if op=='>=' else value<=gate) else 'FAIL'),Scope=scope))
metric('Weighted semantic PPV',point['Semantic PPV'],*ci[:,0],.95,'>=','Automatic; IPW, grouped bootstrap')
metric('Lower grouped-bootstrap PPV bound',ci[0,0],gate=.90,op='>=',scope='Automatic; IPW')
metric('Weighted correction rate',point['Correction rate'],*ci[:,2],.05,'<=','Automatic; IPW, grouped bootstrap')
metric('Evaluable fraction',auto.Evaluable.sum()/300,gate=.95,op='>=',scope='Automatic; 291/300')
metric('Weighted exact PPV',point['Exact PPV'],*ci[:,1],scope='Automatic; IPW, grouped bootstrap')
metric('Weighted rejection rate',point['Rejection rate'],scope='Automatic; IPW')
for name,g,k in [('Raw semantic PPV',auto,'Semantic'),('Raw exact PPV',auto,'Accept'),('Raw correction rate',auto,'Correct'),('Abstention semantic yield',manual,'Semantic')]:
 n=int(g.Evaluable.sum());x=int(g[k].sum());metric(name,x/n,*wilson(x,n),scope=f'{x}/{n}; unweighted Wilson interval')
for name,v in [('ROC-AUC',roc),('Average precision',ap),('Brier score',brier)]:metric(name,v,scope='All 437 evaluable records; unweighted')
t6=pd.DataFrame(rows);assert t6.Gate_result.tolist()[:4]==['FAIL','FAIL','FAIL','PASS'];t6.to_csv(T/'Table6.csv',index=False)
history[history.Stage.eq('Phase4')].to_csv(T/'TableS8.csv',index=False)
# Development results are archived notebook values, not model retraining.
dev=history[history.Stage.isin(['Phase5C','Phase5D','Phase5E'])].copy(); extra=[]
for stage in ['5D','5F']:
 g=counts[(counts.Stage.eq(stage))&(counts.Stratum.eq(A))];n=g.Evaluable.sum();k=g.Semantic.sum()
 for name,value in [('Fresh/held-out automatic reviewed',g.Reviewed.sum()),('Automatic evaluable',n),('Raw semantic PPV',k/n),('Raw exact PPV',g.Accept.sum()/n),('Raw correction rate',g.Correct.sum()/n)]:extra.append({'Stage':'Phase'+stage,'Metric':name,'Value':value,'Source':'Recomputed from validation workbook outcomes'})
dev=pd.concat([dev,pd.DataFrame(extra)],ignore_index=True);dev.to_csv(T/'TableS9.csv',index=False)
f['Semantic_PPV']=f.Semantic/f.Evaluable;f['Exact_PPV']=f.Accept/f.Evaluable;f['Correction_rate']=f.Correct/f.Evaluable;f['Population_auto']=f.Category.map(weights.Population).where(f.Stratum.eq(A));f['IPW_auto']=f.Category.map(weights.w).where(f.Stratum.eq(A));f.to_csv(T/'TableS10.csv',index=False)
meta['Denominator']=124063;meta['Original_percent']=100*meta.Original_N/meta.Denominator;meta['Revised_percent']=100*meta.Revised_N/meta.Denominator;assert (meta.Revised_N-meta.Original_N==meta.Net_Change).all();assert (meta.Newly_Available-meta.Newly_Unavailable==meta.Net_Change).all();meta.to_csv(T/'TableS11.csv',index=False)
integ=counts.groupby('Stage')[outcomes+['Reviewed','Semantic']].sum().reset_index();integ['Reviewer_provenance']=['Reviewer_03 (identity unresolved)','GPT-5.6 Pro (AI-labelled reviewer)'];integ['Publication_or_cohort_scope']=integ.Semantic;integ['Direct_genome_level']=0;integ['Scope_basis']='Reconstructed from workbook fields and historical Phase 5G scope rule; not re-execution of original integration ledger';assert integ.Semantic.sum()==635;integ.to_csv(T/'TableS12.csv',index=False)
rel.to_csv(T/'calibration_source.csv',index=False);fpr,tpr,_=roc_curve(y,s);pr,re,_=precision_recall_curve(y,s);pd.DataFrame({'FPR':fpr,'TPR':tpr}).to_csv(T/'ROC_source.csv',index=False);pd.DataFrame({'Recall':re,'Precision':pr}).to_csv(T/'PR_source.csv',index=False)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':9,'axes.titlesize':10,'pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white','figure.facecolor':'white'})
def save(fig,name):
 for fmt in ('pdf','svg','tiff','png'):
  kw={'dpi':600} if fmt=='tiff' else ({'dpi':200} if fmt=='png' else {})
  if fmt=='tiff':kw['pil_kwargs']={'compression':'tiff_lzw'}
  fig.savefig(F/(name+'.'+fmt),bbox_inches='tight',pad_inches=.12,**kw)
 plt.close(fig)
# Integrated workflow, separate acquisition and literature tracks; no causal claim of NLP enrichment.
fig,ax=plt.subplots(figsize=(7.5,5.7));ax.set(xlim=(0,10),ylim=(0,10));ax.axis('off')
def node(x,y,w,h,title,sub,fc='#edf4f8'):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.07,rounding_size=.13',facecolor=fc,edgecolor='#486272',linewidth=.8));ax.text(x+w/2,y+h*.68,title,ha='center',va='center',weight='bold',fontsize=9);ax.text(x+w/2,y+h*.29,sub,ha='center',va='center',fontsize=8)
def arrow(x,y,x2,y2):ax.annotate('',xy=(x2,y2),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',color='#536875',lw=1.1))
node(2.6,8.8,4.8,.85,'NCBI assembly records','165,485 initial records');arrow(5,8.8,5,8.15);node(2.6,7.3,4.8,.85,'Selection and deduplication','124,081 acquisition-eligible assemblies');arrow(5,7.3,2.5,6.55);arrow(5,7.3,7.5,6.55)
node(.25,5.45,4.5,1.1,'Literature mining and NLP','534 abstracts; 6,569 initial evidence rows');node(5.25,5.45,4.5,1.1,'Genome acquisition and QC','Taxonomy, AMR and virulence profiling');arrow(2.5,5.45,2.5,4.85);arrow(7.5,5.45,7.5,4.85)
node(.25,3.75,4.5,1.1,'Validation of NLP v3.2','450 records; 3 of 4 gates failed','#fff1dc');node(5.25,3.75,4.5,1.1,'Final analytical cohort','124,063 included; 18 excluded');arrow(2.5,3.75,2.5,3.05);arrow(7.5,3.75,7.5,3.05)
node(.25,1.95,4.5,1.1,'Repository metadata restoration','No automated NLP genome enrichment');node(5.25,1.95,4.5,1.1,'Frozen genomic feature profiles','Assembly-level co-detection flags');arrow(2.5,1.95,4.5,1.25);arrow(7.5,1.95,5.5,1.25);node(1.25,.25,7.5,1,'Sampling-aware genomic epidemiology','Temporal trends, lineages, One Health and project sensitivity');save(fig,'Figure6_workflow')
fig,axs=plt.subplots(1,3,figsize=(10,3.25),layout='constrained');ax=axs[0];ax.plot(fpr,tpr,lw=1.8);ax.plot([0,1],[0,1],ls='--',color='gray',lw=.8);ax.set(xlabel='False-positive rate',ylabel='True-positive rate',title=f'A  ROC (AUC = {roc:.3f})',xlim=(0,1),ylim=(0,1.02));ax=axs[1];ax.step(re,pr,where='post',lw=1.8);ax.axhline(y.mean(),ls='--',color='gray',lw=.8);ax.set(xlabel='Recall',ylabel='Precision',title=f'B  PR (AP = {ap:.3f})',xlim=(0,1),ylim=(0,1.02));ax=axs[2];ax.plot([0,1],[0,1],ls='--',color='gray',lw=.8);r=rel.dropna();ax.plot(r.Mean_score,r.Semantic_fraction,'o-',lw=1.6);[ax.annotate(f'n={int(row.N)}',(row.Mean_score,row.Semantic_fraction),xytext=(3,-12 if row.Mean_score>.7 else 6),textcoords='offset points',fontsize=7) for row in r.itertuples()];ax.set(xlabel='Mean predicted probability',ylabel='Observed semantic validity',title=f'C  Calibration (Brier = {brier:.3f})',xlim=(0,1),ylim=(0,1.02));save(fig,'FigureS6_discrimination_calibration')
fig,axs=plt.subplots(2,2,figsize=(7.3,4.5),layout='constrained')
for j,(ax,row) in enumerate(zip(axs.flat,rows[:4])):
 v=row['Estimate']*100;gate=row['Criterion']*100;ok=row['Gate_result']=='PASS';ax.barh([0],[v],height=.45,color='#317a9c' if not ok else '#3b8763');ax.axvline(gate,color='#222',ls='--',lw=1.2);ax.set_xlim(0,15 if j==2 else 105);ax.set_ylim(-.55,.85);ax.set_yticks([]);ax.set_xlabel('Percent');ax.set_title('ABCD'[j]+'  '+['Weighted semantic PPV','Lower PPV confidence bound','Weighted correction rate','Primary evaluability'][j],loc='left',weight='bold');ax.text(.01,.92,f'{v:.2f}%  |  {row["Gate_result"]}  |  target {row["Direction"]}{gate:g}%',transform=ax.transAxes,fontsize=8,va='top');ax.grid(axis='x',alpha=.16)
save(fig,'FigureS7_acceptance_gates')
fig,ax=plt.subplots(figsize=(7.5,3.7),layout='constrained');sub=meta.iloc[:4];x=np.arange(4);w=.34
for off,c,label in [(-w/2,'Original_percent','Historical normalized metadata'),(w/2,'Revised_percent','Corrected candidate')]:
 bars=ax.bar(x+off,sub[c],w,label=label);ax.bar_label(bars,labels=[f'{v:.1f}%' for v in sub[c]],padding=3,fontsize=8)
ax.set(xticks=x,xticklabels=['Country','Collection year','Recorded host','Isolation source'],ylabel='Assemblies with recorded value (%)',ylim=(0,118));ax.legend(frameon=False,loc='upper center',ncols=2);ax.grid(axis='y',alpha=.18);save(fig,'FigureS8_metadata_restoration')
report={'status':'PASS','automatic_evaluable':int(auto.Evaluable.sum()),'all_evaluable':len(y),'group_count':len(G),'weighted_semantic_ppv':point['Semantic PPV'],'weighted_semantic_ci':ci[:,0].tolist(),'weighted_correction_rate':point['Correction rate'],'weighted_exact_ppv':point['Exact PPV'],'roc_auc':roc,'average_precision':ap,'brier':brier,'gates_passed':1,'reviewed_semantic_entries':int(integ.Semantic.sum()),'scope':'Outcome arithmetic, grouped bootstrap, score-based discrimination and calibration; historical counts and source-stratum sizes are frozen. No model retraining, original ledger replay or independent human review.','python':sys.version.split()[0],'numpy':np.__version__,'pandas':pd.__version__,'matplotlib':matplotlib.__version__}
assert np.allclose(ci[:,0],[.7686335850797675,.8788014125429647],atol=1e-12,rtol=0);assert abs(point['Semantic PPV']-.8246927864)<1e-9;assert abs(roc-.759866)<1e-6 and abs(ap-.832887)<1e-6 and abs(brier-.170326)<1e-6
(a.out/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
