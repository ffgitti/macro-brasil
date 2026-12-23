# Macro Brasil

[Abrir painel do PIB brasileiro](https://ffgitti.github.io/macro-brasil/)

Séries trimestrais do IBGE desde 1996. A oferta e a demanda usam o PIB nominal como denominador. O crescimento real compara o mesmo período do ano anterior.

- [Valores correntes](https://sidra.ibge.gov.br/tabela/1846)
- [Variações reais](https://sidra.ibge.gov.br/tabela/5932)

Execute `python3 atualizar_pib.py` para gerar PIB.html. O GitHub Actions consulta o SIDRA diariamente às 15h37 UTC e valida os dados antes de publicar. Também é possível iniciar a publicação na aba Actions.

O coletor opcional coletar.py salva séries de PIB e IPCA em CSV e JSON para estudo local.
