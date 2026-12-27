from pathlib import Path
from urllib.request import urlopen
import json,datetime,os
os.chdir(Path(__file__).parent)
data={}
for t,v in [(1846,585),(1621,584),(5932,6561),(5932,6562)]:
 url=f'https://apisidra.ibge.gov.br/values/t/{t}/n1/all/v/{v}/p/all/c11255/all'
 for x in json.load(urlopen(url,timeout=60))[1:]:
  try: val=float(x['V'])
  except ValueError: continue
  data.setdefault(x['D3C'],{}).setdefault(str(v),{})[x['D4C']]=val
dates=sorted(k for k in data if '585' in data[k])
print(dates[0],dates[-1],len(dates),data[dates[-1]])
for k in dates:
 if k >= "199701": assert len(data[k]["6561"]) >= 22
 if k >= "199704": assert len(data[k]["6562"]) >= 22
 a=data[k]['585']
 assert len(a)==23,(k,len(a))
 def check(*codes):
  assert abs(sum(a[str(i)] for i in codes)-a['90707'])<=4,k
 check(90687,90691,90696,90706)
 assert abs(sum(a[str(i)] for i in (93404,93405,93406,102880,93407))-a['93408']-a['90707'])<=4,k
# macro
from concurrent.futures import ThreadPoolExecutor
def macro(code):
    today = datetime.date.today()
    values = {}
    for year in range(1996,today.year+1,9) if code in (432,4389,1178) else [1996]:
        end = min(datetime.date(year+8,12,31),today) if code in (432,4389,1178) else today
        url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial=01/01/{year}&dataFinal={end:%d/%m/%Y}'
        for row in json.load(urlopen(url,timeout=40)):
            day = datetime.datetime.strptime(row['data'],'%d/%m/%Y').date()
            if day<=today:
                key=day.strftime('%Y-%m')
                if key not in values or day>values[key][0]:
                    values[key]=(day,float(row['valor']))
    assert values,code
    return {k:v[1] for k,v in values.items()}
codes=[13522,432,24369,24364,10844,11426,11427,4390,27863,27864,4449,21379,433,4389,1178]
with ThreadPoolExecutor(3) as pool:
    raw=dict(zip(codes,pool.map(macro,codes)))
from urllib.parse import urlencode
from urllib.request import urlopen
import json
def focus(ind):
    query=urlencode({'$format':'json','$filter':f"Indicador eq '{ind}' and DataReferencia eq '2027' and baseCalculo eq 0",'$select':'Data,Mediana','$orderby':'Data desc','$top':2000}).replace('+','%20')
    url='https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais?'+query
    rows=json.load(urlopen(url,timeout=45))['value']
    print(ind,len(rows),rows[:1])
    return {x['Data']:x['Mediana'] for x in rows}
import math
expect=[focus(ind) for ind in ['PIB Total','IPCA','Selic']]
assert all(expect)
monthly={}
def annual(code,i):
    vals=[raw[code].get(m) for m in months[i-11:i+1]]
    if len(vals)==12 and None not in vals:
        return 100*(math.prod(1+x/100 for x in vals)-1)
months=sorted(raw[13522])
for i,m in enumerate(months):
    y,n=map(int,m.split('-'))
    q=data.get(f'{y}0{n//3}',{}) if n%3==0 else {}
    ibc=raw[24364].get(m)
    prior=raw[24364].get(f'{y-1}-{n:02}')
    nominal=annual(4390,i)
    ipca=raw[13522][m]
    real=100*((100+nominal)/(100+ipca)-1) if nominal is not None else None
    vals=[ipca,raw[432].get(m),raw[24369].get(m),q.get('6561',{}).get('90707'),
          100*(ibc/prior-1) if ibc and prior else None,annual(10844,i),annual(11426,i),annual(11427,i),real]
    monthly[m]=[round(v,5) if v is not None else None for v in vals]
print(months[-1],monthly[months[-1]])
assert all(any(row[j] is not None for row in list(monthly.values())[-4:]) for j in range(9))
extra=json.dumps([monthly,expect],separators=(',',':'))
for k in dates:
    assert data[k]['584']['90707']>0
import json
from urllib.request import urlopen
ip={}
groups='7169,7170,7445,7486,7558,7625,7660,7712,7766,7786'
for t in [1419,7060]:
 rows=json.load(urlopen(f'https://apisidra.ibge.gov.br/values/t/{t}/n1/all/v/63,66,69,2265/p/all/c315/{groups}',timeout=60))[1:]
 print(t,len(rows),rows[0]['D3C'],rows[-1]['D3C'])
 for r in rows:
  try:v=float(r['V'])
  except ValueError:continue
  ip.setdefault(r['D3C'],{}).setdefault(r['D4C'],{})[r['D2C']]=v
basket={m:[[g[c].get(k) for k in ['66','63','69','2265']] for c in groups.split(',')] for m,g in sorted(ip.items())}

for i,(month,rows) in enumerate(basket.items()):
    assert int(month[:4])*12+int(month[4:])==2012*12+1+i
    assert abs(sum(x[0] for x in rows[1:])-100)<.002
    assert abs(sum(x[0]*x[1]/100 for x in rows[1:])-rows[0][1])<.02
    assert all(x[2] is not None for x in rows)
assert len(basket)>=179
analysis=[]
for m in basket:
    month=m[:4]+'-'+m[4:]
    rates=[]
    for code in [433,10844,27863,27864,4449,11426,11427]:
        vals=[raw[code].get(s) for s in months if s<=month][-12:]
        if not vals or month not in raw[code]:
            rates.append([None]*3)
            continue
        def compounded(n):
            part=vals[-n:]
            if len(part)==n and None not in part:
                return round((math.prod(1+v/100 for v in part)**(12//n)-1)*100,5)
        rates.append([vals[-1],compounded(12),compounded(3)])
    diffusion=raw[21379].get(month)
    assert diffusion is None or 0<=diffusion<=100
    analysis.append([rates,diffusion])
assert all(any(a[0][i][1]!=None for a in analysis[-3:]) for i in range(7))
assert any(a[1]!=None for a in analysis[-3:])
print(analysis[-1])
from tempfile import TemporaryDirectory
from bisect import bisect_left,bisect_right
import duckdb
from shutil import copyfileobj
from collections import defaultdict

def di_data():
    with TemporaryDirectory() as folder:
        path=Path(folder)/'di.parquet'
        with urlopen('https://github.com/crdcj/pyield-data/releases/latest/download/b3_futures.parquet',timeout=100) as src,path.open('wb') as dst:
            copyfileobj(src,dst)
        return duckdb.sql("""select TradDt,TckrSymb,AdjstdQt,AdjstdQtTax from read_parquet(?)
          where TckrSymb like 'DI1%' and AdjstdQtTax>0 and AdjstdQt between 1 and 100000
          order by TradDt""",params=[str(path)]).fetchall()

query=urlencode({'$filter':"Indicador eq 'IPCA' and Suavizada eq 'S' and baseCalculo eq 0 and Data ge '2017-12-01'",'$select':'Data,Mediana','$orderby':'Data desc','$format':'json','$top':10000}).replace('+','%20')
url='https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoInflacao12Meses?'+query
survey={x['Data']:x['Mediana'] for x in json.load(urlopen(url,timeout=60))['value'] if x['Mediana'] is not None}
survey_dates=sorted(survey)
points=defaultdict(dict)
for day,ticker,price,rate in di_data():
    if day>datetime.date.today() or not math.isfinite(rate): continue
    du=round(252*math.log(100000/price)/math.log1p(rate/100))
    if du>0: points[day.isoformat()][du]=rate
tenors=[1,3,6,9,12,18,24,36,48,60,72,84,96,108,120]
def interpolate(p,t):
    if t in p: return p[t]
    keys=sorted(p)
    k=bisect_left(keys,t)
    if k==0 or k==len(keys): return None
    a,b=keys[k-1:k+1]
    x=a*math.log1p(p[a]/100)
    y=b*math.log1p(p[b]/100)
    return round(100*math.expm1((x+(y-x)*(t-a)/(b-a))/t),4)
curves={d:[interpolate(p,n*21) for n in tenors] for d,p in points.items() if len(p)>5}
assert len(curves)>1000 and curves[max(curves)][4] is not None
history={}
for m in sorted(raw[432]):
    if m<'2000-01':continue
    history[m]=[raw[c].get(m) for c in (432,1178,4389,13522)]+[monthly.get(m,[None]*9)[8],None,None,None,None,None]
for d,curve in curves.items():
    m=d[:7]
    pos=bisect_right(survey_dates,d)-1
    if m not in history or pos<0 or curve[4] is None:continue
    ref=survey_dates[pos]
    if (datetime.date.fromisoformat(d)-datetime.date.fromisoformat(ref)).days>10:continue
    exp=survey[ref]
    history[m][5:]=[round(100*((100+curve[4])/(100+exp)-1),4),curve[4],exp,ref,d]
assert any(r[5]!=None for r in list(history.values())[-2:])
print(len(curves),min(curves),max(curves),curves[max(curves)],list(history.items())[-2:])
rates=json.dumps([history,curves,tenors],separators=(',',':'),allow_nan=False)
books=[json.loads(p.read_text()) for p in sorted(Path('biblioteca').glob('[0-9]*.json'))]
assert len(books)>=3
slugs=[t[0] for book in books for t in book[3]]
assert len(slugs)==len(set(slugs))
import re
assert set(re.findall(r'<h2[^>]* data-topic="([^"]+)"',Path('painel.template').read_text()))<=set(slugs)
if Path('painel.template').exists():
 Path('PIB.html').write_text(Path('painel.template').read_text().replace('__BOOKS__',json.dumps(books).replace('<',r'\u003c')).replace('__TRENDS__',json.dumps(analysis,separators=(',',':'))).replace('__RATES__',rates).replace('__BASKET__',json.dumps(basket,separators=(',',':'))).replace('__EXTRA__',extra).replace('__DATA__',json.dumps({k:data[k] for k in dates},separators=(',',':'))).replace('__DATE__',datetime.date.today().strftime('%d/%m/%Y')))




