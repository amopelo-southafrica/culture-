from pathlib import Path
import csv, datetime as dt, math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def read(n):
    with (ROOT/'Data'/n).open() as f: return list(csv.DictReader(f))
def write(n,rows):
    with (ROOT/'Data'/n).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
r=[r for r in read('instagram.csv') if r['venue']=='Pablo']; d=[dt.date.fromisoformat(r['date']) for r in r]; y=np.array([int(r['followers']) for r in r]); x=np.array([(v-d[0]).days for v in d]); slope,intercept=np.polyfit(x,y,1); train=np.polyfit(x[:-2],y[:-2],1); mae=np.mean(abs(np.polyval(train,x[-2:])-y[-2:])); h=(dt.date(2027,12,31)-d[-1]).days; fit=slope*x[-1]+intercept
rows=[]
for case,f in [('worst',.5),('conservative',1),('best',1.5)]:
    v=fit+h*slope*f;rows.append(dict(case=case,forecast=round(v),daily_slope=round(slope*f,3),drama_growth_threshold_pct=round(100*(v/26500-1),2)))
write('forecast.csv',rows)
print('OLS slope',slope,'intercept',intercept,'holdout MAE',mae,'R2',np.corrcoef(x,y)[0,1]**2,'growth',y[-1]/y[0]-1)
t=read('tiktok_creator_sample.csv'); v=np.array([int(r['views']) for r in t]); l=np.array([int(r['likes']) for r in t]); print('creator r',np.corrcoef(v,l)[0,1],'weighted likes/views',l.sum()/v.sum())
for r in read('reviews.csv'):
    a=np.array([int(r['stars_'+str(i)]) for i in range(1,6)]);print(r['venue'],a.sum(),np.dot(a,np.arange(1,6))/a.sum(),(a[3]+a[4])/a.sum())
rows=[]
for case,attendance,spend in [('worst',300,250),('conservative',500,350),('best',650,450)]:
    entry=50; cm=.6; fixed=65000; booking=30000; contribution=attendance*(entry+cm*spend); revenue=attendance*(entry+spend); surplus=contribution-fixed-booking
    rows.append(dict(case=case,attendance=attendance,spend=spend,entry=entry,contribution_margin=cm,other_cost=fixed,artist_cost=booking,revenue=revenue,surplus=surplus,break_even=math.ceil((fixed+booking)/(entry+cm*spend)),maximum_booking_budget=contribution-fixed))
write('economics_scenarios.csv',rows)
