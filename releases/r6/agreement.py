import csv
with open('review_counts.csv',newline='') as f:
    data=list(csv.DictReader(f))
with open('Table_S3.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(list(data[0])+['agreement_pct','lower95_pct','upper95_pct','disagreement_pct','disagreement_upper95_pct'])
    for r in data:
        n=int(r['reviewed'])
        if n<=0 or n!=int(r['agree']) or any(int(r[k]) for k in ('disagree','unclear','unavailable')):
            raise ValueError('This formula applies only to fully evaluable groups with perfect agreement')
        low=100*0.025**(1/n)
        w.writerow(list(r.values())+[100,round(low,2),100,0,round(100-low,2)])
