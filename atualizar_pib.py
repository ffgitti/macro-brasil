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
    for year in range(1996,today.year+1,9) if code==432 else [1996]:
        end = min(datetime.date(year+8,12,31),today) if code==432 else today
        url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial=01/01/{year}&dataFinal={end:%d/%m/%Y}'
        for row in json.load(urlopen(url,timeout=40)):
            day = datetime.datetime.strptime(row['data'],'%d/%m/%Y').date()
            if day.month%3==0 and day<=today:
                key=f'{day.year}0{day.month//3}'
                if key in data and (key not in values or day>values[key][0]):
                    values[key]=(day,float(row['valor']))
    assert dates[-1] in values,code
    for key,(_,val) in values.items():
        data[key][str(code)]=val
    print(code,len(values),values[dates[-1]])
with ThreadPoolExecutor(3) as pool:
    list(pool.map(macro,[13522,432,24369]))
for k in dates:
    assert data[k]['584']['90707']>0
if Path('painel.template').exists():
 Path('PIB.html').write_text(Path('painel.template').read_text().replace('__DATA__',json.dumps({k:data[k] for k in dates},separators=(',',':'))).replace('__DATE__',datetime.date.today().strftime('%d/%m/%Y')))

