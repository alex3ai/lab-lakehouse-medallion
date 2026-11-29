# Fontes públicas — declaração + hash (DE-06 fase 1)

> Nada baixado integralmente. Fixtures em `fixtures/` são sintéticas mínimas
> no SHAPE das amostras públicas, sem PII. Hash abaixo = hash dos arquivos
> locais versionados neste esqueleto (reproduzível com `sha256sum fixtures/*`).

## 1. nyc_tlc — NYC TLC Trip Record Data (amostra)

- Página oficial: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
- Espelho AWS Open Data: https://registry.opendata.aws/nyc-tlc-trip-records-pds/
- Licença: dados abertos municipais NYC / AWS Open Data (ver termos nos links;
  amostra anonimizada/agregada, sem PII). Base federal análoga em domínio
  público (17 U.S.C. § 105: https://www.law.cornell.edu/uscode/text/17/105).
- Fixture local: `fixtures/nyc_tlc_sample.csv` (shape: tpep_pickup_datetime,
  tpep_dropoff_datetime, trip_distance, fare_amount, particao).
- Uso: bronze.nlc_tlc.

## 2. eia — EIA Electricity Data via API (amostra)

- Portal: https://www.eia.gov/opendata/
- Browser: https://www.eia.gov/electricity/data/browser/
- Licença: obra do governo federal US, domínio público (17 U.S.C. § 105).
  Trecho: "Copyright protection under this title is not available for any
  work of the United States Government".
  Termos: https://www.law.cornell.edu/uscode/text/17/105
- Fixture local: `fixtures/eia_sample.json` (shape: period, respondent,
  fueltype, megawatthours, particao).
- Uso: bronze.eia. Sem chave de API no repo; fixture representa resposta
  amostrada da API (sem chamada em teste/backfill padrão).

## 3. census — U.S. Census API (amostra)

- Portal: https://data.census.gov/
- Licença: obra do governo federal US, domínio público (17 U.S.C. § 105).
  Termos: https://www.law.cornell.edu/uscode/text/17/105
- Fixture local: `fixtures/census_sample.json` (shape: geoid, name, population,
  median_household_income, particao).
- Uso: bronze.census. Sem chave; fixture representa shape amostrado.

## Hashes registrados (sha256 dos fixtures versionados)

> Gerado por `sha256sum fixtures/*` na montagem do esqueleto. Recalcular
> após qualquer edição e atualizar esta tabela.

- `fixtures/nyc_tlc_sample.csv`: `c27b49616fb3609181783fcec417b838645b0cc48f850876c16dc70e405c688a` (`sha256sum`, 2026-11-29)
- `fixtures/eia_sample.json`: `6d43d9cee2e5373ae52530cb5806ede972fdf275bec03cb6ad83688022f50ca2` (`sha256sum`, 2026-11-29)
- `fixtures/census_sample.json`: `8c2dc39613b6c28ed347b062a2d57eb7192f6e8f60dd535efd1fbdba5094302e` (`sha256sum`, 2026-11-29)

Nota: após execução, os hashes reais constam no log colado em
`resultado.json > validacao.logs` e nesta tabela via adendo de execução.
Nenhum hash inventado: se não recalculado, permanece PENDENTE.
