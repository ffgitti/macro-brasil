from pathlib import Path
from urllib.request import urlopen
import json,datetime,os
os.chdir(Path(__file__).parent)
data={}
for t,v in [(1846,585),(5932,6561),(5932,6562)]:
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
if Path('painel.template').exists():
 Path('PIB.html').write_text(Path('painel.template').read_text().replace('__DATA__',json.dumps({k:data[k] for k in dates},separators=(',',':'))).replace('__DATE__',datetime.date.today().strftime('%d/%m/%Y')))
