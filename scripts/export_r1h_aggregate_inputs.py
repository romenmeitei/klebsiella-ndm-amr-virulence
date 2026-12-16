"""Export review-only, aggregate manuscript inputs from the original private archives.
Requires pandas 2.2.3, numpy 2.3.5. No raw genome rows with features are exported.
The corrected CSV is the restricted-reader reference verified against standard PyArrow
in the reported R1E execution; this export does not rerun the Parquet reader.
"""
import argparse, hashlib, io, json, re, zipfile
from pathlib import Path
import pandas as pd
import numpy as np

KIT='GLOBAL_AMR_R1D_Standard_Reader_Reproduction.zip'
KIT_SHA='347da96e79b8a3488b3e0a88547e3281a28a0497c8ffee3247c21a5765f97fa8'
R1H_SHA='185b6485a4f391c35a8ab2a749d0dbd59dd59c5fec9eba3b8c741b904be45a15'
FEATURES=['Any_carbapenemase','KPC','NDM','OXA48_like','VIM','IMP','Yersiniabactin','Aerobactin','Colibactin','RmpADC','rmpA2','Aerobactin_Carb','Ybt_Aerobactin_Carb','Ybt_Clb_Aerobactin_Carb']
TEMP=['Aerobactin','Any_carbapenemase','KPC','NDM','OXA48_like','is_ST11','is_ST147','is_ST258','is_ST307','Ybt_Aerobactin_Carb']
LINE=['Any_carbapenemase','KPC','NDM','OXA48_like','Yersiniabactin','Aerobactin','Ybt_Aerobactin_Carb']
SECTOR=['Aerobactin','Any_carbapenemase','KPC','NDM','OXA48_like','Ybt_Aerobactin_Carb']

def digest(b): return hashlib.sha256(b).hexdigest()
def read(z,n,**kw):
    return pd.read_csv(z.open(n),**kw)
def counts(d,keys,features):
    g=d.groupby(keys,sort=True,dropna=False)
    return g[features].sum().join(g.size().rename('Total')).reset_index()
def epoch(y):
    return np.select([y.between(2010,2014),y.between(2015,2019),y.between(2020,2024),y.eq(2025)],['2010-2014','2015-2019','2020-2024','2025'],default='')

def main():
    p=argparse.ArgumentParser();p.add_argument('--kit',type=Path,required=True);p.add_argument('--r1h',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    assert digest(a.kit.read_bytes())==KIT_SHA
    assert digest(a.r1h.read_bytes())==R1H_SHA
    with zipfile.ZipFile(a.kit) as k, zipfile.ZipFile(a.r1h) as r:
        assert k.testzip() is None and r.testzip() is None
        for ln in k.read('BUNDLE_SHA256.txt').decode().splitlines():
            h,n=ln.split(None,1);assert digest(k.read(n.strip()))==h,n
        c=read(k,'restricted_reader_reference.csv',low_memory=False)
        with zipfile.ZipFile(io.BytesIO(k.read('GLOBAL_AMR_R1D_Analysis_Inputs.zip'))) as z:
            base='phase9_descriptive/Phase9_FREEZE/tables/'
            f=read(z,base+'Phase9C_Genome_Carbapenemase_Family_Profile.tsv',sep='\t',usecols=['strain','ST','K_locus','Carb_family_profile']+FEATURES,low_memory=False)
            m=read(z,base+'Phase9D_Genomic_Metadata_Integrated.tsv',sep='\t',usecols=['strain','Assembly_Accession','BioProject_Accession'],low_memory=False)
        with zipfile.ZipFile(io.BytesIO(k.read('GLOBAL_AMR_R1C_Corrected_Metadata.zip'))) as z:
            ex=read(z,'06_R1C_Acquisition_Only_Assemblies.csv',usecols=['Assembly_Accession'])
        t3=read(r,'tables/Table3.csv');t4=read(r,'tables/Table4.csv')
    assert f.strain.is_unique and m.strain.is_unique and c.Assembly_Accession.is_unique
    assert len(f)==len(m)==len(c)==124063 and set(f.strain)==set(m.strain)==set(c.Assembly_Accession)
    d=f.merge(m,on='strain',validate='one_to_one').merge(c,on='Assembly_Accession',validate='one_to_one')
    assert d.strain.eq(d.Assembly_Accession).all()
    assert not d.BioProject_Accession.isna().any()
    assert len(ex)==18 and ex.Assembly_Accession.is_unique and not set(ex.Assembly_Accession)&set(d.Assembly_Accession)
    for col in FEATURES:
        assert d[col].isin([True,False]).all(),col
        d[col]=d[col].astype('int64')
    d['Year']=pd.to_numeric(d.Collection_Year_R1C,errors='raise');d['Epoch']=epoch(d.Year)
    for st in ['ST11','ST147','ST258','ST307']:d['is_'+st]=d.ST.eq(st).astype('int64')
    # Rank preserves the original lexicographic dominant-project tie-break.
    rank={k:i+1 for i,k in enumerate(sorted(d.BioProject_Accession.unique()))}
    d['Project_rank']=d.BioProject_Accession.map(rank)
    w=d.loc[d.Epoch.ne('')].copy();w['Year']=w.Year.astype(int)
    yp=counts(w,['Year','Project_rank'],TEMP)
    yp=yp[['Year','Project_rank','Total']+TEMP]
    yp['Epoch']=epoch(yp.Year)
    top=yp.sort_values(['Year','Total','Project_rank'],ascending=[True,False,True]).drop_duplicates('Year').set_index('Year').Project_rank
    keep=yp.Project_rank.ne(yp.Year.map(top))
    pooled=pd.concat([yp.groupby('Epoch')[['Total']+TEMP].sum().assign(Analysis='Raw'),yp.loc[keep].groupby('Epoch')[['Total']+TEMP].sum().assign(Analysis='Without_annual_dominant')]).reset_index()
    ep_projects=yp.groupby(['Epoch','Project_rank'])[['Total']+TEMP].sum().reset_index()
    ep_projects=ep_projects.loc[ep_projects.Total>=10].copy()
    ep_projects['Epoch_project_index']=ep_projects.groupby('Epoch').cumcount()+1
    ep_projects=ep_projects[['Epoch','Epoch_project_index','Total']+TEMP]
    # Export only pooled totals and eligible project groups, without identifiers.
    # Separate sector-local project indices; do not publish the project mapping.
    d['Sector']=d.One_Health_Sector_Conservative_R1C.fillna('MISSING')
    d.loc[d.Sector_Host_Review_Flag,'Sector']='FLAGGED_UNRESOLVED'
    s=counts(d,['Sector','BioProject_Accession'],SECTOR)
    sector_totals=s.groupby('Sector')[['Total']+SECTOR].sum().reset_index()
    s=s.loc[(s.Total>=10)&~s.Sector.isin(['MISSING','FLAGGED_UNRESOLVED'])].copy()
    s['Sector_project_index']=s.groupby('Sector').cumcount()+1
    s=s[['Sector','Sector_project_index','Total']+SECTOR]
    totals={'Total genomes':len(d),'Collection year available':d.Year.notna().sum(),'One Health sector available':d.One_Health_Sector_R1C.notna().sum(),'Country available':d.Country_ISO3_R1C.notna().sum(),'Host available':d.Host_R1A.notna().sum(),'Isolation source available':d.Isolation_Source_R1C.notna().sum(),'Classified host candidate':d.Host_Category_R1C.notna().sum(),'One Health conservative candidate':d.One_Health_Sector_Conservative_R1C.notna().sum(),'Country and year candidate':(d.Country_ISO3_R1C.notna()&d.Year.notna()).sum()}
    mp={'Any carbapenemase':'Any_carbapenemase','KPC':'KPC','NDM':'NDM','OXA-48-like':'OXA48_like','VIM':'VIM','IMP':'IMP','Yersiniabactin':'Yersiniabactin','Aerobactin':'Aerobactin','Colibactin':'Colibactin','RmpADC':'RmpADC','rmpA2':'rmpA2','Aerobactin + carbapenemase':'Aerobactin_Carb','Yersiniabactin + aerobactin + carbapenemase':'Ybt_Aerobactin_Carb','Yersiniabactin + colibactin + aerobactin + carbapenemase':'Ybt_Clb_Aerobactin_Carb'}
    totals.update({k:d[v].sum() for k,v in mp.items()})
    lc=[];modes=[]
    for st,ep in t3[['ST','Epoch']].itertuples(index=False,name=None):
        g=w.loc[w.ST.eq(st)&w.Epoch.eq(ep)]
        lc.append({'ST':st,'Epoch':ep,'Total':len(g),'Number_of_BioProjects':g.BioProject_Accession.nunique(),**{f:g[f].sum() for f in LINE}})
        for field in ['K_locus','Carb_family_profile']:
            # Keep historical pandas value_counts order to resolve any ties.
            v=g[field].value_counts();modes.append({'ST':st,'Epoch':ep,'Field':field,'Label':v.index[0],'Count':v.iloc[0]})
    ar=[]
    for row in t4.itertuples():
        g=d.loc[d.Ybt_Aerobactin_Carb.eq(1)&d.ST.eq(row.ST)&d.K_locus.eq(row.K_locus)&d.Carb_family_profile.eq(row.Carb_family_profile)]
        ar.append({'ST':row.ST,'K_locus':row.K_locus,'Carb_family_profile':row.Carb_family_profile,'Total':len(g),'First_year':g.Year.min(),'Last_year':g.Year.max()})
    manifest=pd.concat([d[['Assembly_Accession']].assign(Included=True),ex.assign(Included=False)],ignore_index=True).sort_values('Assembly_Accession')
    assert manifest.Assembly_Accession.str.fullmatch(r'GC[AF]_\d+\.\d+').all()
    assert manifest.Assembly_Accession.is_unique and len(manifest)==124081 and manifest.Included.sum()==124063
    a.out.mkdir(parents=True,exist_ok=False)
    outputs={'cohort_accessions.tsv':manifest,'cohort_metric_counts.csv':pd.DataFrame(list(totals.items()),columns=['Metric','Count']),'epoch_pooled_counts.csv':pooled,'epoch_eligible_project_counts.csv':ep_projects,'sector_pooled_counts.csv':sector_totals,'sector_eligible_project_counts.csv':s,'lineage_epoch_counts.csv':pd.DataFrame(lc),'lineage_modal_counts.csv':pd.DataFrame(modes),'architecture_year_bounds.csv':pd.DataFrame(ar)}
    for n,df in outputs.items(): df.to_csv(a.out/n,index=False,sep='\t' if n.endswith('.tsv') else ',')
    report={'status':'EXPORT_COMPLETE','source_kit_sha256':KIT_SHA,'source_r1h_sha256':R1H_SHA,'reference_reader':'Archived restricted-reader CSV, compared against standard PyArrow in reported R1E; not reread here','cohort_included':124063,'cohort_excluded':18,'export_rows':{n:len(df) for n,df in outputs.items()},'python':__import__('sys').version,'pandas':pd.__version__,'numpy':np.__version__,'scope':'Private review candidate; accession-only manifest separate from grouped statistics. Pooled counts plus eligible groups (>=10); modal labels selected during export. No anonymization or redistribution claim.'}
    (a.out/'export_report.json').write_text(json.dumps(report,indent=2)+'\n')
    (a.out/'SHA256SUMS.txt').write_text(''.join(f'{digest(f.read_bytes())}  {f.name}\n' for f in sorted(a.out.iterdir()) if f.is_file()))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
