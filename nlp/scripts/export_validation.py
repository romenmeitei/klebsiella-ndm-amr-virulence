"""Private-source exporter. No review text, identifiers, dates or reviewer details exported."""
import argparse, pathlib, hashlib, json, zipfile, io
import pandas as pd
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--phase5d',required=True);p.add_argument('--phase5f',required=True);p.add_argument('--r1c',required=True);p.add_argument('--out',required=True);a=p.parse_args();out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=False)
d=pd.read_excel(a.phase5d,sheet_name='Review_Queue');f=pd.read_excel(a.phase5f,sheet_name='Review_Queue');m=pd.read_excel(a.phase5f,sheet_name='_Internal_Model_Data');keys=['Validation_Record_ID','Phase4_v3_Evidence_ID','Evidence_Category'];f=f.merge(m,on=keys,validate='one_to_one',sort=False);assert len(d)==len(f)==450 and d.Validation_Record_ID.is_unique and f.Validation_Record_ID.is_unique
assert not set(d.Phase4_v3_Evidence_ID)&set(f.Phase4_v3_Evidence_ID)
# Normalize PMID the same way for overlap; never export identifiers.
assert not d.PMID.isna().any() and not f.PMID.isna().any()
shared=set(d.PMID.astype(str))&set(f.PMID.astype(str))
assert len(shared)==164
categories=['Accept','Correct','Reject','Insufficient_Evidence','Not_Applicable'];rows=[]
for stage,x,col in [('5D',d,'Validation_Stratum'),('5F',f,'_Internal_Stratum')]:
 assert set(x.Reviewer_Decision)<=set(categories)
 for (s,c),g in x.groupby([col,'Evidence_Category'],sort=True):
  rows.append(dict(Stage=stage,Stratum=s,Category=c,**{k:int((g.Reviewer_Decision==k).sum()) for k in categories}))
pd.DataFrame(rows).to_csv(out/'outcome_counts.csv',index=False)
# Frozen source-stratum sizes documented in the Phase5F historical report and manuscript;
# not independently reconstructed from the unavailable 6,368-record prediction ledger.
pop={'Antibiotic_AST':51,'Resistance_Gene':389};auto=f[f._Internal_Stratum.eq('Auto_Retained_Primary')].copy();sample=auto.Evidence_Category.value_counts().to_dict();assert sample=={'Resistance_Gene':265,'Antibiotic_AST':35}
pd.DataFrame([{'Category':k,'Population':v,'Sample':sample[k]} for k,v in pop.items()]).to_csv(out/'sampling_counts.csv',index=False)
valid=f[f.Reviewer_Decision.isin(categories[:3])].copy();valid['Semantic_valid']=valid.Reviewer_Decision.isin(categories[:2]).astype(int)
valid.groupby(['NLP_v32_Probability','Semantic_valid'],sort=True).size().rename('Count').reset_index().to_csv(out/'score_counts.csv',index=False,float_format='%.17g')
# Separate group-local counts, preserving first appearance order for the seeded bootstrap.
# No crosswalk to score counts or publications is released.
auto=auto[auto.Reviewer_Decision.isin(categories[:3])];grows=[]
for i,(_,g) in enumerate(auto.groupby('PMID',sort=False),1):
 for c,h in g.groupby('Evidence_Category',sort=True):grows.append({'Group':i,'Category':c,**{k:int((h.Reviewer_Decision==k).sum()) for k in categories[:3]}})
pd.DataFrame(grows).to_csv(out/'bootstrap_group_counts.csv',index=False)
with zipfile.ZipFile(a.r1c) as z: metadata=pd.read_csv(io.BytesIO(z.read('03_R1C_Metadata_Recovery.csv')))
metadata.to_csv(out/'metadata_counts.csv',index=False)
summary={'phase5d_rows':len(d),'phase5f_rows':len(f),'shared_pmids':len(shared),'phase5f_records_with_shared_pmid':int(f.PMID.astype(str).isin(shared).sum()),'phase5d_pmids':d.PMID.nunique(),'phase5f_pmids':f.PMID.nunique(),'record_id_overlap':0,'source_sha256':{k:hashlib.sha256(pathlib.Path(v).read_bytes()).hexdigest() for k,v in [('phase5d',a.phase5d),('phase5f',a.phase5f),('r1c',a.r1c)]},'scope':'Workbook-derived outcomes and score frequencies; source population sizes are frozen historical reported counts. No text or original identifiers exported.'};(out/'export_report.json').write_text(json.dumps(summary,indent=2)+'\n')
