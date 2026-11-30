from pathlib import Path
import csv, statistics as st
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
def read(name):
    with (ROOT/'Data'/name).open() as f: return list(csv.DictReader(f))
def write(name, rows):
    with (ROOT/'Data'/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def holt(y,alpha=.5,beta=.5):
    l,b=y[0],y[1]-y[0]
    for v in y[1:]:
        n=alpha*v+(1-alpha)*(l+b);b=beta*(n-l)+(1-beta)*b;l=n
    return l,b
artists=read('artists.csv'); top={r['artist'] for r in read('top10.csv')};groups=defaultdict(list)
for r in artists: groups[r['label']].append(r)
summary=[]
for label,rs in groups.items():
    vals=[int(r['monthly_listeners']) for r in rs];total=sum(vals)
    social=[int(r[k]) for r in rs for k in ('instagram','tiktok','youtube') if r[k]]
    summary.append(dict(label=label,n=len(rs),listeners=total,spotify_followers=sum(int(r['spotify_followers']) for r in rs),social_observed=sum(social) if social else '',social_cells=len(social),social_expected=3*len(rs),top10_observed=sum(r['artist'] in top for r in rs),mean=round(st.mean(vals)),median=round(st.median(vals)),hhi=round(sum((v/total)**2 for v in vals),4),largest_artist_share=round(max(vals)/total,4),after_largest_exit=total-max(vals)))
write('portfolio_results.csv',sorted(summary,key=lambda r:-r['listeners']))
hist=defaultdict(list)
for r in read('history.csv'): hist[r['label']].append(r)
results=[]
for label,rs in hist.items():
    y=[sum(int(r['w'+str(i)]) for r in rs) for i in range(5)]
    l,b=holt(y[:3]);mae=st.mean(abs(y[i]-(l+(i-2)*b)) for i in (3,4));l,b=holt(y)
    h=57 if rs[0]['first_date']=='2026-11-01' else 58
    base=max(0,l+h*b);lo=max(0,l+h*(b-.005*y[-1]));hi=max(0,l+h*(b+.005*y[-1]))
    results.append(dict(label=label,n=len(rs),first=y[0],last=y[-1],four_week_growth=round(y[-1]/y[0]-1,5),weekly_trend=round(b),holdout_mae=round(mae),horizon_weeks=h,raw_linear=round(l+h*b),worst=round(lo),conservative=round(base),best=round(hi)))
write('forecast_results.csv',results)
