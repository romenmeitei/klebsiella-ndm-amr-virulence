"""Recalculate specified R1H reporting values from aggregate review inputs.
Uses frozen tables as row/column templates and comparison references only,
except Table4, where all fields other than count and date bounds are carried.
Does not recreate upstream annotations, the panel, or historical S2–S7.
"""
import argparse, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

def epoch(y):
    return np.select([y.between(2010,2014),y.between(2015,2019),y.between(2020,2024),y.eq(2025)],['2010-2014','2015-2019','2020-2024','2025'],default='')
def project_stats(x,feat):
    x=x.loc[x.Total>=10];p=100*x[feat]/x.Total
    return [len(p),p.mean(),p.median(),p.quantile(.25),p.quantile(.75)] if len(p) else [np.nan]*5

def verify_manifest(root,manifest):
    for line in manifest.read_text().splitlines():
        h,n=line.split(None,1);p=(root/n.strip()).resolve()
        if not p.is_relative_to(root.resolve()):raise ValueError(n)
        if hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('Checksum mismatch: '+n)

def main():
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--reference',type=Path,required=True,help='R1H tables directory');p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    data=a.inputs
    if (data/'SHA256SUMS.txt').exists():verify_manifest(data,data/'SHA256SUMS.txt')
    def read(n):return pd.read_csv(data/n)
    def ref(n):return pd.read_csv(a.reference/n)
    ac=pd.read_csv(data/'cohort_accessions.tsv',sep='\t');assert ac.Assembly_Accession.is_unique and ac.Assembly_Accession.str.fullmatch(r'GC[AF]_\d+\.\d+').all();assert len(ac)==124081 and ac.Included.sum()==124063
    out={};total=ac.Included.sum()
    # Table1: recalculate every N, denominator and percentage; retain display labels and notes.
    t=ref('Table1.csv');c=read('cohort_metric_counts.csv').set_index('Metric').Count;assert c.index.is_unique and set(c.index)==set(t.Metric);t['N']=t.Metric.map(c);t['Denominator']=total;t['Percent']=(100*t.N/total).round(3);out['Table1.csv']=t
    # Table2: raw epoch, project-balanced epoch, annual dominant project removal.
    pooled=read('epoch_pooled_counts.csv').set_index(['Epoch','Analysis']);assert pooled.index.is_unique
    ep_projects=read('epoch_eligible_project_counts.csv');assert not ep_projects.duplicated(['Epoch','Epoch_project_index']).any() and (ep_projects.Total>=10).all()
    features={'Any carbapenemase':'Any_carbapenemase','OXA-48-like':'OXA48_like','Ybt + aerobactin + carbapenemase':'Ybt_Aerobactin_Carb',**{s:'is_'+s for s in ['ST11','ST147','ST258','ST307']}}
    t2=ref('Table2.csv');rows=[]
    for r in t2[['Display_Feature','Epoch']].itertuples(index=False,name=None):
        label,ep=r;f=features.get(label,label);x=pooled.loc[(ep,'Raw')];q=ep_projects.loc[ep_projects.Epoch.eq(ep)];z=pooled.loc[(ep,'Without_annual_dominant')];n=x[f];den=x.Total;rows.append([label,ep,n,den,100*n/den,*project_stats(q,f),100*z[f]/z.Total])
    out['Table2.csv']=pd.DataFrame(rows,columns=t2.columns).round(4)
    # Table3: aggregate lineage features and archived category count order.
    l=read('lineage_epoch_counts.csv').set_index(['ST','Epoch']);m=read('lineage_modal_counts.csv');assert l.index.is_unique and not m.duplicated(['ST','Epoch','Field']).any()
    lf=['Any_carbapenemase','KPC','NDM','OXA48_like','Yersiniabactin','Aerobactin','Ybt_Aerobactin_Carb'];rows=[]
    t3=ref('Table3.csv')
    for st,ep in t3[['ST','Epoch']].itertuples(index=False,name=None):
        x=l.loc[(st,ep)];n=x.Total;r={'ST':st,'Epoch':ep,'Genome_count':n,'Number_of_BioProjects':x.Number_of_BioProjects}
        for f in lf:r[f+'_N']=x[f];r[f+'_Percent']=round(100*x[f]/n,3)
        for field,label in [('K_locus','Dominant_K_locus'),('Carb_family_profile','Dominant_Carb_Profile')]:
            q=m.loc[m.ST.eq(st)&m.Epoch.eq(ep)&m.Field.eq(field)];assert len(q)==1;v=q.iloc[0];r[label]=v.Label;r[label+'_N']=v.Count;r[label+'_Percent']=round(100*v.Count/n,3)
        rows.append(r)
    out['Table3.csv']=pd.DataFrame(rows)[t3.columns]
    # Table4: verify only count, first/last year. All other fields are intentionally carried.
    t4=ref('Table4.csv');b=read('architecture_year_bounds.csv').set_index(['ST','K_locus','Carb_family_profile']);assert b.index.is_unique
    for i,r in t4.iterrows():
        x=b.loc[(r.ST,r.K_locus,r.Carb_family_profile)];t4.at[i,'Genome_count']=x.Total;t4.at[i,'First_year']=x.First_year;t4.at[i,'Last_year']=x.Last_year
    out['Table4.csv']=t4
    # Table5: raw and project-balanced proportions, no project summaries for unresolved sectors.
    s=read('sector_eligible_project_counts.csv');sp=read('sector_pooled_counts.csv').set_index('Sector');assert not s.duplicated(['Sector','Sector_project_index']).any() and (s.Total>=10).all() and sp.Total.sum()==total
    t5=ref('Table5.csv');rows=[]
    for sec,f in t5[['Sector','Feature']].itertuples(index=False,name=None):
        x=s.loc[s.Sector.eq(sec)];n=sp.loc[sec,f];den=sp.loc[sec,'Total'];ps=[np.nan]*5 if sec in ['MISSING','FLAGGED_UNRESOLVED'] else project_stats(x,f);rows.append([sec,f,n,den,100*n/den,*ps])
    out['Table5.csv']=pd.DataFrame(rows,columns=t5.columns)
    # TableS1: calculate differences from reproduced Table3, with original row order.
    t=ref('TableS1.csv');q=out['Table3.csv'].set_index(['ST','Epoch']);mp={'AnyCarb':'Any_carbapenemase','KPC':'KPC','NDM':'NDM','OXA48':'OXA48_like','Aerobactin':'Aerobactin','Convergence':'Ybt_Aerobactin_Carb'}
    for i,r in t.iterrows():
        for e,k in [('2010-2014','2010_2014'),('2020-2024','2020_2024')]:
            v=q.loc[(r.ST,e)];t.at[i,'N_'+k]=v.Genome_count
            for name,f in mp.items():t.at[i,name+'_'+k]=v[f+'_Percent']
        for name in mp:t.at[i,name+'_change_pp']=t.at[i,name+'_2020_2024']-t.at[i,name+'_2010_2014']
    out['TableS1.csv']=t
    checks=[]
    for name,x in out.items():
        y=ref(name);assert x.columns.tolist()==y.columns.tolist() and x.shape==y.shape,(name,x.shape,y.shape)
        for col in y:
            if pd.api.types.is_numeric_dtype(y[col]):
                ok=np.isclose(pd.to_numeric(x[col]),y[col],rtol=0,atol=1e-9,equal_nan=True)
            else:ok=x[col].fillna('').astype(str).eq(y[col].fillna('').astype(str)).to_numpy()
            if not ok.all():raise AssertionError((name,col,x.loc[~ok,col].tolist(),y.loc[~ok,col].tolist()))
        checks.append({'table':name,'rows':len(y),'columns':len(y.columns),'status':'PASS','scope':'group count and first/last year only; remaining fields carried' if name=='Table4.csv' else 'reporting values recalculated from pre-aggregated counts; frozen display labels/order retained'})
    a.out.mkdir(parents=True,exist_ok=False)
    for name,x in out.items():x.to_csv(a.out/name,index=False)
    report={'status':'PASS','tables':checks,'included':int(total),'excluded':int(len(ac)-total),'numeric_tolerance_absolute':1e-9,'python':__import__('sys').version,'numpy':np.__version__,'pandas':pd.__version__,'scope':'Aggregate reporting arithmetic only; project eligibility, dominant-project removal, distinct-project counts and modal labels were calculated in the export, not independently reselected by this wrapper. No genome annotation, metadata validity, Table4 carry-forward, S2–S7 or panel replay verification.'}
    (a.out/'aggregate_reproduction_report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
