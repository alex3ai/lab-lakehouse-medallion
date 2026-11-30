# DE-06 — Lakehouse medalhão (sandbox educacional)

![testes](https://img.shields.io/badge/testes-5%2F5-brightgreen)
![idempotencia](https://img.shields.io/badge/backfill-byte--identico-blue)
![fontes](https://img.shields.io/badge/fontes-3%20reais-orange)
![licenca](https://img.shields.io/badge/licen%C3%A7a-MIT-lightgrey)

> Charter DE-06 do portfólio Alex-Defender (`trilhas/esteira-projetos/charters-completos-83.md`). Execução pública de aprendizagem; sem afiliação oficial com as fontes citadas.

Esqueleto versionado bronze → prata → ouro com 3 ingestores a partir de
fontes públicas licenciadas, contratos fail-closed e bateria de testes.
Sandbox local: sem produção, sem PII, sem dado não-público. Status: experimento educacional, não produto.

## Arquitetura

```mermaid
flowchart LR
    NYC["NYC TLC - 100 linhas reais"] --> BRONZE["Bronze - raw + metadados"]
    EIA["EIA Table 1.1 - 4 linhas reais"] --> BRONZE
    CEN["Census bulk - 3 linhas reais"] --> BRONZE
    BRONZE --> PRATA["Prata - limpa e sem nulo critico"]
    PRATA --> OURO["Ouro - agregados por particao"]
    OURO --> PAINEL["Painel - frescura e completude"]
```

## Resultados

| tabela | bronze | prata | ouro | hash ouro |
|---|---|---|---|---|
| nyc_tlc | 100 | 100 | 100 | `34c81328e1ac1194bbc7a94dd4c967c1` |
| eia | 4 | 4 | 4 | `b8a6008f1ffe9846fc6c85d446721989` |
| census | 3 | 3 | 3 | `fb6218edc6bceec60bcfdff823fcf587` |

Snapshot completo em [`painel/resumo.md`](painel/resumo.md) (gerado por `python3 painel/gerar_resumo.py`; fonte: `painel/arquitetura.mmd`).

## Fontes (3, públicas)

1. `nyc_tlc` — NYC TLC Trip Record Data (amostra).
   https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
   Espelho: https://registry.opendata.aws/nyc-tlc-trip-records-pds/
2. `eia` — EIA Open Data (Electricity). https://www.eia.gov/opendata/
3. `census` — U.S. Census Data. https://data.census.gov/

Base legal: obra do governo US (federal/municipal aberta), domínio público
nos EUA (17 U.S.C. § 105). F1 (2026-11-30): `fixtures/` traz AMOSTRAS REAIS
fatiadas (NYC 100 linhas, EIA 4, Census 3); backup sintético em
`fixtures_sinteticas_backup/`; hashes em `SOURCES.md`.

## Reprodução

```bash
python3 pipelines/backfill.py --fonte all --particao 2026-01 --seed 42
python3 -m unittest discover -s tests -v
python3 painel/gerar_painel.py --saida painel/frescura_completude.json
python3 painel/gerar_resumo.py
```

Seed fixo: `42`. Reprocessar a mesma partição gera saída byte-idêntica
(verificado: 5/5 testes, hashes iguais entre execuções).

## Evidência

Bateria `tests/test_qualidade_idempotencia.py`: 5/5 OK (qualidade por camada
+ idempotência). Painel `painel/frescura_completude.json` é gerado localmente
(não versionado). SLA: medido, nunca prometido.
