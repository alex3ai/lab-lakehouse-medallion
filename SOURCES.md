# Fontes públicas — declaração + hash (DE-06 fase 1, F1 fontes reais 2026-11-30)

> F1: fixtures sintéticas substituídas por AMOSTRAS REAIS FATIADAS e pequenas.
> Backup do sintético em `fixtures_sinteticas_backup/` (hashes originais preservados).
> Reais em `fixtures_reais/` promovidos a `fixtures/` para backfill/bateria.
> Hash abaixo = `sha256sum fixtures/*` e `fixtures_reais/*` (idênticos, 2026-11-30).

## 1. nyc_tlc — NYC TLC Trip Record Data (amostra REAL, 100 linhas)

- Página oficial: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
- Espelho AWS Open Data: https://registry.opendata.aws/nyc-tlc-trip-records-pds/
- Arquivo real baixado (1x, fatiado, integral removido): https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet (49.961.641 bytes, 2.964.624 linhas Jan-2024, acesso 2026-11-30)
- Fatiamento: primeiras 100 linhas válidas (trip_distance>=0, fare_amount>=0, sem nulos, 0 duplicatas na chave), datetimes reais 2024-01-01 preservados em ISO `YYYY-MM-DDTHH:MM:SS`, `particao` re-rotulada para `2026-01` (partição de processamento).
- Licença: dados abertos municipais NYC / AWS Open Data (ver termos nos links;
  amostra anonimizada, sem PII). Base federal análoga em domínio
  público (17 U.S.C. § 105: https://www.law.cornell.edu/uscode/text/17/105).
- Fixture local: `fixtures/nyc_tlc_sample.csv` + `fixtures_reais/nyc_tlc_sample.csv` (shape: tpep_pickup_datetime,
  tpep_dropoff_datetime, trip_distance, fare_amount, particao).
- Uso: bronze.nlc_tlc.

## 2. eia — EIA Electricity Data (amostra REAL, 4 linhas, SEM chave)

- Portal: https://www.eia.gov/opendata/
- Browser: https://www.eia.gov/electricity/data/browser/
- Arquivo real bulk (sem chave, acesso 2026-11-30): https://www.eia.gov/electricity/monthly/xls/table_1_01.xlsx (Table 1.1 Net Generation by Energy Source, 22KB)
- Fatiamento: Jan/Fev 2024 × Coal/Natural Gas → respondent `US` (total nacional), fueltype `COL`/`NG` (códigos reais EIA), megawatthours = thousand MWh ×1000 (ex.: Jan Coal 75618×1000=75618000), period real `2024-01`/`2024-02`, `particao=2026-01`.
- Prova chave: `GET https://api.eia.gov/v2/electricity/rto/fuel-type-data/` sem `api_key` → `403 {"code":"API_KEY_MISSING"}` em 2026-11-30; por isso bulk estático (parcial aceitável por briefing §11). Nenhuma chave no repo.
- Licença: obra do governo federal US, domínio público (17 U.S.C. § 105).
  Trecho: "Copyright protection under this title is not available for any
  work of the United States Government".
  Termos: https://www.law.cornell.edu/uscode/text/17/105
- Fixture local: `fixtures/eia_sample.json` + `fixtures_reais/eia_sample.json` (shape: period, respondent,
  fueltype, megawatthours, particao).
- Uso: bronze.eia. Sem chave de API no repo; fixture é fatia estática real
  (sem chamada em teste/backfill padrão).

## 3. census — U.S. Census (amostra REAL, 3 linhas, bulk sem chave)

- Portal: https://data.census.gov/
- Arquivos reais bulk (sem chave, acesso 2026-11-30):
  - População: https://www2.census.gov/programs-surveys/popest/datasets/2020-2023/counties/totals/co-est2023-alldata.csv (POPESTIMATE2023)
  - Renda: https://www2.census.gov/programs-surveys/saipe/datasets/2023/2023-state-and-county/est23all.xls (Median Household Income 2023)
  - Geografia/nomes: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_gaz_counties_36.txt (GEOID, NAME NY)
- Fatiamento: 3 counties NY — 36061 New York (pop 1597451, renda 100869), 36047 Kings (2561225, 76353), 36005 Bronx (1356476, 46894); name no formato API `"<CTYNAME>, New York"`, `particao=2026-01`.
- Prova chave: `GET https://api.census.gov/data/2023/acs/acs5?...` sem chave → `302 location: https://api.census.gov/data/missing_key.html` + `x-datawebapi-keyerror: 1` em 2026-11-30; por isso bulk estático (mesmo regime do EIA).
- Licença: obra do governo federal US, domínio público (17 U.S.C. § 105).
  Termos: https://www.law.cornell.edu/uscode/text/17/105
- Fixture local: `fixtures/census_sample.json` + `fixtures_reais/census_sample.json` (shape: geoid, name, population,
  median_household_income, particao).
- Uso: bronze.census. Sem chave; fixture é fatia real de bulk.

## Hashes registrados (sha256 dos fixtures REAIS + backup sintético)

> Gerado por `sha256sum fixtures/* fixtures_reais/* fixtures_sinteticas_backup/*` em 2026-11-30.

- `fixtures/nyc_tlc_sample.csv` = `fixtures_reais/nyc_tlc_sample.csv`: `03a2f17912c46f4ce55aedaccbd2ed9cd69c789527d79538142cdc84c253ec96` (`sha256sum`, 2026-11-30, 100 linhas reais)
- `fixtures/eia_sample.json` = `fixtures_reais/eia_sample.json`: `7bcef05a7e5a53b458265ec8654f5a756de129570988e26edb870c8d0297bc27` (`sha256sum`, 2026-11-30, 4 linhas reais)
- `fixtures/census_sample.json` = `fixtures_reais/census_sample.json`: `27843f5cdd5481f7a297ef9f1a95938d99bbd8511727d5484ded539059a64f8a` (`sha256sum`, 2026-11-30, 3 linhas reais)
- Backup sintético (preservado, NÃO apagar): `fixtures_sinteticas_backup/nyc_tlc_sample.csv` `c27b49616fb3609181783fcec417b838645b0cc48f850876c16dc70e405c688a`, `fixtures_sinteticas_backup/eia_sample.json` `6d43d9cee2e5373ae52530cb5806ede972fdf275bec03cb6ad83688022f50ca2`, `fixtures_sinteticas_backup/census_sample.json` `8c2dc39613b6c28ed347b062a2d57eb7192f6e8f60dd535efd1fbdba5094302e` (originais 2026-11-29).

Nota: logs completos de backfill+bateria+sha256 colados em
`resultado.json > validacao.logs`. Nenhum hash inventado.
