#!/usr/bin/env python3
"""Regenerate R1H figures from verified R1E-equivalent CSV source tables."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent
T=ROOT/'tables'; F=ROOT/'figures'; S=ROOT/'figure_source_data'
F.mkdir(exist_ok=True); S.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelsize':10,'legend.fontsize':9,'svg.fonttype':'none','pdf.fonttype':42,'axes.axisbelow':True})
colors=['#0072B2','#D55E00','#009E73','#CC79A7','#6D597A']
markers=['o','s','^','D','v']; styles=['-','--','-.',':','-']
epochs=['2010-2014','2015-2019','2020-2024','2025']; labels=['2010–14','2015–19','2020–24','2025*']
qc=[]
def load(n): return pd.read_csv(T/n)
def export(fig,n):
 for fmt in ['png','svg','pdf']:
  fig.savefig(F/f'{n}.{fmt}',dpi=600 if fmt=='png' else 150,facecolor='white')
 plt.close(fig)
def setup(ax,title,ylabel,ylim=None):
 ax.set_title(title,loc='left',fontsize=12,pad=10); ax.set_ylabel(ylabel);ax.grid(axis='y',alpha=.18);ax.set_xticks(range(4),labels);ax.set_xlim(-.18,3.23)
 ax.axvline(2.5,color='#B8BEC4',lw=.9,ls='--');ax.set_ylim(bottom=0)
 if ylim: ax.set_ylim(0,ylim)
def line(ax,ys,label,i,panel,rows):
 ys=np.asarray(ys,float); assert len(ys)==4 and np.isfinite(ys).all()
 l=ax.plot(range(3),ys[:3],color=colors[i],marker=markers[i],linestyle=styles[i],lw=1.9,ms=5,label=label)[0]
 p=ax.plot([3],ys[3:],color=colors[i],marker=markers[i],ls='None',ms=5)[0]
 assert np.array_equal(l.get_ydata(),ys[:3]) and np.array_equal(p.get_ydata(),ys[3:])
 qc.append({'Figure_panel':panel,'Series':label,'Points':4,'Status':'PASS'})
 for e,y in zip(epochs,ys):rows.append({'Panel':panel,'Series':label,'Epoch':e,'Percent':y})
# Figure 1: same metrics as archived figure; 2025 separated visually.
d=load('Table2.csv'); assert not d.duplicated(['Display_Feature','Epoch']).any()
fig,axs=plt.subplots(2,2,figsize=(11.6,8.4));rows=[]
for ax,panel,title,features in [(axs[0,0],'A','Carbapenemase-family trends',['Any carbapenemase','KPC','NDM','OXA-48-like']),(axs[0,1],'B','Virulence and convergence',['Aerobactin','Ybt + aerobactin + carbapenemase'])]:
 setup(ax,panel+'  '+title,'Genome-level proportion (%)',100 if panel=='A' else 40)
 for i,k in enumerate(features):line(ax,d[d.Display_Feature==k].set_index('Epoch').loc[epochs,'Percent'],k,i,'Figure1'+panel,rows)
 ax.legend(loc='upper left',frameon=False)
for ax,panel,title,k in [(axs[1,0],'C','NDM sampling sensitivity','NDM'),(axs[1,1],'D','Convergence sampling sensitivity','Ybt + aerobactin + carbapenemase')]:
 setup(ax,panel+'  '+title,'Proportion (%)',60 if panel=='C' else 30)
 g=d[d.Display_Feature==k].set_index('Epoch').loc[epochs]
 for i,(col,name) in enumerate([('Percent','Genome-level'),('Mean_Project_Prevalence','Equal-weight BioProject mean'),('Percent_without_annual_dominant_projects','Annual dominant projects removed')]):line(ax,g[col],name,i,'Figure1'+panel,rows)
 ax.legend(loc='upper left',frameon=False)
fig.subplots_adjust(left=.085,right=.98,top=.94,bottom=.11,wspace=.28,hspace=.35)
fig.text(.5,.035,'*2025 is shown separately from the three completed five-year epochs.',ha='center',fontsize=9)
pd.DataFrame(rows).to_csv(S/'Figure1_points.csv',index=False);export(fig,'Figure1')
# Figure 2: same lineages and panel grouping as archived figure.
d=load('Table3.csv');assert not d.duplicated(['ST','Epoch']).any();rows=[]
fig,axs=plt.subplots(1,2,figsize=(11.6,4.9))
for ax,panel,title,sts,ylim in [(axs[0],'A','Lineages with substantial convergence',['ST11','ST147','ST45','ST231','ST395'],100),(axs[1],'B','Other major high-risk lineages',['ST15','ST23','ST307','ST16','ST258'],50)]:
 setup(ax,panel+'  '+title,'Ybt + aerobactin + carbapenemase (%)',ylim)
 for i,st in enumerate(sts):
  ys=d[d.ST==st].set_index('Epoch').loc[epochs,'Ybt_Aerobactin_Carb_Percent'];assert ys.max()<=ylim
  line(ax,ys,st,i,'Figure2'+panel,rows)
 ax.legend(loc='upper left',frameon=False);ax.set_xlabel('Collection epoch')
fig.subplots_adjust(left=.09,right=.98,top=.9,bottom=.22,wspace=.30)
fig.text(.5,.055,'Within-ST and epoch denominators. Panel B uses a 0–50% scale. *2025 shown separately.',ha='center',fontsize=9)
pd.DataFrame(rows).to_csv(S/'Figure2_points.csv',index=False);export(fig,'Figure2')
# Figure S1: eight classified sectors; unresolved and missing outside plotted strata.
d=load('Table5.csv'); assert not d.duplicated(['Sector','Feature']).any()
sectors=['Human-clinical','Human-unspecified','Human-colonization','Hospital-environment','Wastewater','Environment','Animal','Food']
fig,axs=plt.subplots(2,2,figsize=(12.2,8.6));rows=[]
for ax,(panel,k,name,xlim) in zip(axs.flat,[('A','Any_carbapenemase','Any carbapenemase',100),('B','NDM','NDM',36),('C','Aerobactin','Aerobactin',40),('D','Ybt_Aerobactin_Carb','Ybt + aerobactin + carbapenemase',24)]):
 g=d[d.Feature==k].set_index('Sector').loc[sectors]; ys=g.Percent.to_numpy(); nn=g.Genome_count.to_numpy(); den=g.Total.to_numpy()
 assert np.allclose(ys,100*nn/den,atol=1e-9)
 bars=ax.barh(range(len(sectors)),ys,color=colors[0],height=.68)
 assert np.allclose([b.get_width() for b in bars],ys)
 ax.set_yticks(range(len(sectors)),sectors);ax.invert_yaxis();ax.set_xlim(0,xlim);ax.set_title(panel+'  '+name,loc='left',fontsize=12,pad=10);ax.set_xlabel('Genome-level proportion (%)');ax.grid(axis='x',alpha=.18)
 for j,(n,t,v) in enumerate(zip(nn,den,ys)):
  ax.text(v+xlim*.015,j,f'{int(n):,}/{int(t):,}',va='center',fontsize=8)
  rows.append({'Panel':panel,'Sector':sectors[j],'Feature':k,'Genome_count':int(n),'Total':int(t),'Percent':v})
 qc.append({'Figure_panel':'FigureS1'+panel,'Series':name,'Points':len(ys),'Status':'PASS'})
fig.subplots_adjust(left=.18,right=.98,top=.94,bottom=.17,wspace=.65,hspace=.4)
fig.text(.5,.035,'Conservative classified sectors: n = 113,247. Excluded: 239 flagged assignments and 10,577 missing sectors.\nRepository-cohort proportions, not population prevalence.',ha='center',fontsize=9)
pd.DataFrame(rows).to_csv(S/'FigureS1_points.csv',index=False);export(fig,'FigureS1')
pd.DataFrame(qc).to_csv(ROOT/'figure_numeric_qc.csv',index=False)
(ROOT/'figure_environment.json').write_text(json.dumps({'python':sys.version,'pandas':pd.__version__,'numpy':np.__version__,'matplotlib':matplotlib.__version__,'backend':matplotlib.get_backend(),'point_checks':sum(x['Points'] for x in qc)},indent=2))
print('PASS:',sum(x['Points'] for x in qc),'plotted values')
