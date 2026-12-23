"""Execute com python3 coletar.py. Cada coleta gera uma pasta datada."""
import csv, json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

pasta = Path(__file__).resolve().parent / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
pasta.mkdir()
def baixar(nome, url):
    with urlopen(url, timeout=30) as resposta:
        dados = resposta.read()
    (pasta / (nome+'.json')).write_bytes(dados)
    return json.loads(dados)

def salvar(nome, linhas):
    with (pasta / (nome+'.csv')).open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['periodo','variacao_percentual'])
        writer.writerows(linhas)
    print(nome,len(linhas),linhas[-3:])

pib = baixar('pib','https://apisidra.ibge.gov.br/values/t/5932/n1/all/v/6564/p/all/c11255/90707')[1:]
print(pib[-1]['D2N'],pib[-1]['D4N'])
salvar('pib_trimestral_ajustado',sorted((r['D3C'][:4]+'T'+r['D3C'][-1],float(r['V'])) for r in pib if r['V'] not in ('...','..','-','X')))
ipca = baixar('ipca','https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json')
mensal = sorted((datetime.strptime(r['data'],'%d/%m/%Y').strftime('%Y-%m'),float(r['valor'])) for r in ipca)
salvar('ipca_mensal',mensal)
acumulado = []
for i in range(11,len(mensal)):
    fator = 1
    for mes,taxa in mensal[i-11:i+1]:
        fator *= 1+taxa/100
    acumulado.append((mes,round(100*(fator-1),2)))
salvar('ipca_12m_aproximado',acumulado)
