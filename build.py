import duckdb as db,pandas as pd,numpy as np
from scipy import stats
from pathlib import Path
import hashlib,zipfile,urllib.request
if not Path('raw/orders.csv').exists():
    urllib.request.urlretrieve('https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip','input.zip')
    assert hashlib.sha256(Path('input.zip').read_bytes()).hexdigest()=='51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e'
    zipfile.ZipFile('input.zip').extractall('raw')
db.sql(Path('clean.sql').read_text())
def sql(q):return db.sql(q).df()
a=[]
for i,q in enumerate(Path('answers.sql').read_text().strip(';\n').split(';')):
    d=sql(q)
    a.append([i+1,' / '.join(d.columns)+' = '+' | '.join(', '.join(map(str,r)) for r in d.values.tolist()),q.strip()])
pd.DataFrame(a,columns=['Q','Answer','DuckDB SQL']).to_csv('answers.csv',index=False)
print(*[r[1] for r in a],sep='\n')
assert db.sql('select count(*)=count(distinct order_id) from valid').fetchall()[0][0]
assert db.sql('select count(*)=count(distinct order_id) and abs(sum(store_cost)-(select sum(fixed) from nights))<0.01 from facts').fetchall()[0][0]
print(sql("""select count(*) n,sum(cm) cm,sum(refunded) refunds,avg(variable_cm) v,avg(cm) m from facts where hr<4"""))
print(sql('select min(n),countif(n=0) from nights'))
print(sql("select count(*) from events where status='DELIVERED' and (hour(created_at::timestamp)<4)<>(hour(ist)<4)"))
print(sql("select band,count(*),sum(cm),countif(delivered_minutes is null) from facts group by all"))
sql("""select coalesce(city,'Total') city,band,count(*) orders,avg(gmv) GMV,avg(discount) disc,avg(delivery_fee) fee,avg(revenue) rev,avg(rider) rider,avg(pack) pack,avg(store_cost) store,avg(cm) CM
from facts group by grouping sets ((city,band),(band)) order by band,city""").round(2).to_csv('economics.csv',index=False)
sql("""select city,band,hr,count(*) orders,avg(gmv) GMV,avg(discount) disc,avg(delivery_fee) fee,avg(revenue) rev,avg(rider) rider,avg(pack) pack,avg(store_cost) store,avg(cm) CM from facts group by all order by city,hr""").round(3).to_csv('hourly.csv',index=False)
u=sql('select * from users').set_index('customer_id')
assert u.index.is_unique and len(u)==42000
f=sql('select * from facts')
n=f[f.hr<4]
pre=sql("select customer_id,count(*) p,sum(gmv) spend from delivered where dt<'2026-09-28' group by 1")
u=u.join(pre.set_index('customer_id')).fillna(0)
t=u.experiment_group.eq('free_delivery')
print('SRM',stats.binomtest(t.sum(),len(t)).pvalue,'city',stats.chi2_contingency(pd.crosstab(u.city,t)).pvalue)
def by(d,col=None):
    g=d.groupby('customer_id')
    return (g[col].sum() if col else g.size()).reindex(u.index,fill_value=0)
rows=[]
def test(name,x,y=None,relative=False):
    if y is None:y=pd.Series(1,index=u.index)
    def arm(b):
        m=x[b].sum()/y[b].sum()
        return m,((x[b]-m*y[b])/y[b].mean()).var()/b.sum()
    c,v=arm(~t); h,w=arm(t)
    diff=h-c; se=np.sqrt(v+w)
    if relative:diff=100*(h/c-1);se=100*np.sqrt(w/c**2+h*h*v/c**4)
    rows.append([name,c,h,diff,diff-1.96*se,diff+1.96*se,2*stats.norm.sf(abs(diff/se))])
k=by(n)
test('Pre orders',u.p);test('Pre GMV',u.spend)
test('Conversion %',100*(k>0));test('Orders/user',k);test('Lift %',k,relative=True)
test('Orders/buyer',k,(k>0)*1);test('AOV',by(n,'gmv'),k)
test('CM/order',by(n,'cm'),k);test('CM/user',by(n,'cm'));test('Variable CM/user',by(n,'variable_cm'))
test('All variable CM/user',by(f,'variable_cm'))
day=by(f[f.hr>=4]);test('Day orders/user',day)
print('day',pd.concat([u.p,day.rename('day')],axis=1).groupby(k>0).mean())
weeks=[]
for i,(_,g) in enumerate(n.groupby('wk')):
    weeks.append(by(g));test('Week '+str(i+1),weeks[-1],relative=True)
test('Late - early', (sum(weeks[4:])-sum(weeks[:4]))/4)
r=pd.DataFrame(rows,columns=['Metric','Control','Free','Delta','Low','High','p'])
print(r.round(5).to_string(index=False))
r.to_csv('experiment.csv',index=False)
print(n.groupby('wk').size(),n.groupby('experiment_group').delivery_fee.value_counts())
# Keep only the dimensions and measures needed for the offline dashboard.
import base64,gzip
out=f[['city','band','wk','experiment_group','store_id','hr','customer_id','gmv','cm','timely']].copy()
out.customer_id=pd.factorize(out.customer_id)[0]
out.hr=out.hr.astype(str).str.zfill(2)+':00'
payload=base64.b64encode(gzip.compress(out.to_json(orient='values',date_format='iso',double_precision=9).encode(),mtime=0)).decode()
Path('NightOwl.html').write_text(Path('template.html').read_text().replace('PAYLOAD',payload))
