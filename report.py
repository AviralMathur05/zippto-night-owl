from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
import pandas as pd
from pathlib import Path
import os
for key,s in [('R',''),('B','-Bold')]:
    fm.registerFont(TTFont(key,str(Path(os.getenv('FONT_DIR','/usr/share/fonts/truetype/dejavu'))/('DejaVuSans'+s+'.ttf'))))
c=Canvas('NightOwl.pdf',pagesize=(620,842))
navy='#112947';green='#00786d';red='#b03d25'
def txt(x,y,s,size=10,font='R',color=navy,right=False):
    c.setFillColor(color);c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,y,str(s))
def page(i,label,title):
    global y
    if i>1:c.showPage()
    c.setFillColor(navy);c.rect(0,738,620,104,fill=1,stroke=0)
    txt(34,805,'ZIPPTO   /   NIGHT OWL      •      '+label,10,'B','#7fe5cc')
    txt(34,763,title,22,'B','white')
    txt(34,23,'ZIPPTO    /    V1.1      •      28 SEP – 22 NOV 2026      /      IST      /      INR',8,'B',green)
    txt(585,23,f'{i:02d}',9,'B',green,True)
    y=708
def p(s,size=11,font='R',color=navy):
    global y
    for line in simpleSplit(s,font,size,550):
        txt(34,y,line,size,font,color);y-=size*1.48
    y-=9
def h(s):p(s,13,'B',green)
def table(rows,widths,size=9,height=22):
    global y
    for i,row in enumerate(rows):
        c.setFillColor(navy if not i else ('#eaf3f5' if i%2 else '#f6f8fb'))
        c.rect(34,y-height+6,sum(widths),height,fill=1,stroke=0)
        x=34
        for j,(v,w) in enumerate(zip(row,widths)):
            font='R' if i else 'B'
            z=min(size,(w-7)*size/max(1,fm.stringWidth(str(v),font,size)))
            txt(x+(w-5 if j else 5),y-height*.65+3,v,z,font,'white' if not i else red if str(v).startswith('-') else navy,j>0)
            x+=w
        y-=height
    y-=17
page(1,'CFO MEMO','End the waiver. Narrow night service.')
p('Keep a paid pilot in Bengaluru and Mumbai. Consolidate Hyderabad and Gurugram where staffing costs can be avoided. Freeze expansion until each pilot covers its nightly costs for four consecutive weeks.',12,'B')
h('01   The network lost ₹6.32 lakh in eight weeks')
p('Night accounted for 29,343 deliveries, or 16.89% of launch-period volume. Each earned ₹48.71 before store costs. Keeping 16 stores open cost ₹70.23 per order, leaving a ₹21.52 loss. Day orders earned ₹97.17 each.')
h('02   Two cities account for most of the loss')
table([['City','Orders','Orders / store-night','CM / order'],['Bengaluru','10,070','45.0','−₹1.77'],['Mumbai','8,973','40.1','−₹9.41'],['Gurugram','5,239','23.4','−₹50.65'],['Hyderabad','5,061','22.6','−₹52.14']],[150,90,174,136],10,24)
p('At the observed mix, break-even requires 47.2 deliveries per store-night on average (48 whole orders). Hyderabad and Gurugram would need roughly double their current volume at unchanged unit revenue and cost.')
h('03   Free delivery bought a temporary increase')
p('Orders per assigned user rose 14.86% overall, yet the week-eight estimate was flat. Waiving ₹25 reduced night contribution before store costs by ₹12.48 per assigned user. Conversion showed no clear change.')
h('Risks and next decision')
p('Closing a store saves money only if its operating cost can be removed. Consolidation may lengthen trips and undermine the 80.31% on-time rate. Randomize comparable store catchments to shorter hours versus paid nights. Track total contribution, refunds and on-time delivery before committing.')
print(y)
page(2,'OPERATIONS','Store costs erase the night margin')
p('Average rupees per delivered order. Night runs from midnight up to 04:00 IST. Revenue equals 22% of discounted GMV plus the collected fee.')
e=pd.read_csv('economics.csv')
for band in ['Night','Day']:
    h(band+'   /   unit economics')
    table([['City','Orders','GMV','Disc.','Fee','Revenue','Rider','Pack','Store','CM']]+[[r.city,f'{r.orders:,}']+[f'{v:.2f}' for v in list(r)[3:]] for r in e[e.band==band].itertuples(index=False)],[86,58,54,47,44,62,47,42,54,56],9,21)
h('How fixed costs enter the result')
p('The calendar crosses 16 enabled stores with 56 nights. All 896 store-nights had orders (minimum 10). Each costs ₹2,300, totaling ₹20,60,800. Divide by that store’s nightly volume. Any idle cost is retained in its city-week. The hourly file shows all observed city and hour combinations.',10.5)
p('Riders cost ₹58 at night, ₹42 at 04–05 and 22–23, and ₹34 otherwise. Packaging is ₹7. The cost sheet supplies no daytime store charge. These are contribution figures before unlisted overhead.',10.5)
h('Refund sensitivity')
p('Refunds reduce net GMV. The supplied revenue rule uses GMV less discounts, so the base margin excludes refunds. Applying 22% to the ₹378,998 of night refunds as an additional loss lowers CM to −₹24.36 per order. Actual recovery terms are unknown.',10.5)
print(y)
page(3,'EXPERIMENT','More orders from a similar buyer base')
p('All 42,000 assigned users enter the analysis, including zero-order users. Control had 20,902 users and free delivery had 21,098. Every delivered night order had the expected fee, ₹25 or ₹0 respectively.',10.5)
r=pd.read_csv('experiment.csv')
def stats(rows):
    a=[['Outcome','Control','Free','Difference','95% interval','p']]
    for name,v,w,d,l,u,s in rows.itertuples(index=False):
        a.append([name,f'{v:.4f}',f'{w:.4f}',f'{d:+.4f}',f'{l:.4f} to {u:.4f}',f'{s:.3f}' if s>=.001 else '<.001'])
    table(a,[131,71,70,77,151,50],9,20)
stats(r.iloc[:12])
p('Free minus control. Lift reports relative % change in orders per user. Conversion differences are percentage points. All outcomes cover night except pre-period, all-hours and day rows. Buyer frequency and AOV describe the observed mix, which treatment can change.',9.8)
h('What the randomization supports')
p('The 50/50 split passes an exact binomial check (p = .341). City composition is similar (chi-square p = .492), as are pre-launch orders and spend. Balance supports the design but cannot rule out spillovers through shared riders or stores.',10.5)
p('The primary measure is orders per assigned user. Two-sided normal tests use independent user totals and arm-specific variance. Ratio estimates use the delta method with users as clusters. Intervals are pointwise. Secondary tests are exploratory, without multiplicity correction.',10.5)
p('For pricing, use variable contribution per assigned user. Fixed costs are shared and their allocation changes with demand. Allocated CM comparisons condition on observed store volumes. The experiment identifies the fee effect while nights operate. It cannot identify the effect of launching nights.',10.5)
print(y)
page(4,'RETENTION & DEMAND','The lift faded by week eight')
p('Weekly night orders per assigned user. Differences and intervals in the first eight rows are relative lifts (%). The final row tests the change in absolute weekly rates from weeks 1–4 to weeks 5–8.',10.5)
stats(r.iloc[12:])
p('Each user contributes one late-minus-early difference. The treatment effect fell by 0.0119 orders per user per week (p < .001). That pattern is consistent with novelty. Week eight still allows a roughly 7.5% effect in either direction.',10.5)
h('Do night buyers order more by day?')
p('Night buyers placed 3.439 day orders each after launch versus 3.437 for other assigned users. Before launch those groups averaged 3.454 and 3.399 orders. These self-selected groups show little daytime advantage. The randomized day estimate is +0.033 orders per user (95% CI −0.026 to +0.091).',10.5)
p('85.72% of night buyers ordered at least twice during the eight weeks. Repeat within the window cannot establish persistence after the waiver ends. Late entrants also had less time to repeat.',10.5)
h('Four-week forecast   /   unchanged service and fees')
table([['Week starting','23 Nov','30 Nov','7 Dec','14 Dec','Total'],['Night orders','3,570','3,570','3,570','3,570','14,280']],[130,84,84,84,84,84],10)
p('Use the last four weeks’ mean after the initial spike. The last four actuals ranged from 3,538 to 3,637. With only eight weeks, holiday demand and fee changes are untested. A ±10% planning scenario spans 12,852–15,708 orders. This is a scenario range, not a statistical interval.',10.5)
print(y)
page(5,'QUALITY CONTROL','From 340,249 rows to 316,981 orders')
table([['Operation','Affected','Rows remaining'],['Raw order events','—','340,249'],['Convert legacy Z timestamps to IST','102,224','340,249'],['Replace city aliases with store city','102,359','340,249'],['Collapse normalized duplicates','3,702','336,547'],['Exclude test events','900','335,647'],['Exclude cancelled events','8,661','326,986'],['Attach refund events to deliveries','10,005','316,981'],['Select launch period','143,255 prior','173,726']],[293,115,142],10,24)
h('Why the order of operations matters')
p('238,025 app timestamps were already local. Add 5 hours 30 minutes only to legacy UTC rows before filtering. A naive clock would misclassify 15,820 raw delivered rows by day or night. Use the store lookup to resolve 13 spellings to four cities, including BLR, Bombay, Gurgaon and Hyd.',10.5)
p('Only 1,133 rows were identical before normalization. The other 2,569 repeated IDs differed in city or timestamp representation. After normalization the records agree. The SQL filters tests first for efficiency (917 raw rows, including 17 repeats). The audit above counts duplicate IDs first.',10.5)
p('Test exclusions comprise 870 deliveries and 30 cancellations. Strip the trailing -R from refund IDs, aggregate positive refund amounts, then join to the original order. All 10,005 linked, totaling ₹3,374,553.45. Refunds inherit the original city, week and band. All launch deliveries have delivery times. On time includes equality.',10.5)
h('AI judgment and verification')
p('AI drafted SQL, statistical code and the dashboard. Its initial DuckDB checks used fetchone() on a relation, which failed in version 2.0.1. Switching to fetchall()[0] let the checks run. Independent pandas counts confirmed the ID duplicates and delivered total. The build checks unique orders and reconciles fixed costs. Dashboard spot checks used night and Hyderabad results.',10.5)
print(y)
a=pd.read_csv('answers.csv')
for i,(start,end) in enumerate([(0,6),(6,12)]):
    page(6+i,'ANSWER TABLE   /   '+str(i+1)+' OF 2','The twelve business questions')
    p('Run clean.sql first. Money is in INR. Percentages are shown on a 0–100 scale.',10)
    for no,ans,q in a.iloc[start:end].itertuples(index=False):
        p(str(no).zfill(2)+'    '+ans.replace('_',' '),10.5,'B',green)
        p(q,9.5)
        y-=12
    print(y)
c.save()
