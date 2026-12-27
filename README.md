# Macro Brasil

[Abrir painel do PIB brasileiro](https://ffgitti.github.io/macro-brasil/)

Séries trimestrais do IBGE desde 1996. A oferta e a demanda usam o PIB nominal como denominador. O crescimento real compara o mesmo período do ano anterior.

- [Valores correntes](https://sidra.ibge.gov.br/tabela/1846)
- [Variações reais](https://sidra.ibge.gov.br/tabela/5932)

Instale `python3 -m pip install duckdb==1.4.3`. Execute `python3 atualizar_pib.py` para gerar PIB.html. O GitHub Actions consulta o SIDRA diariamente às 15h37 UTC e valida os dados antes de publicar. Também é possível iniciar a publicação na aba Actions.

O coletor opcional coletar.py salva séries de PIB e IPCA em CSV e JSON para estudo local.

## [Biblioteca](https://ffgitti.github.io/macro-brasil/#biblioteca)

Para cada nova aula, copie biblioteca/modelo.json para biblioteca/04-tema.json, incrementando a numeração. O gerador lê arquivos JSON iniciados por número em ordem alfabética. Use identificadores únicos em minúsculas. Separe parágrafos com duas quebras de linha e inicie fórmulas com =. Use texto simples e links HTTPS confiáveis.

O primeiro campo identifica a aula. Cada tópico tem identificador, título e texto. Para vinculá-lo a um gráfico, use o mesmo identificador no atributo data-topic do h2 correspondente em painel.template. Confira os links nos dois sentidos e registre as fontes, a data dos exemplos, a aplicação e a métrica do experimento com IA. A publicação ocorre no push para main e na coleta diária.
