# Painel — DE-06 Lakehouse medalhao

> Snapshot gerado por `python3 painel/gerar_resumo.py`. SLA: medido, nunca prometido.

![testes](https://img.shields.io/badge/testes-5%2F5-brightgreen)
![idempotencia](https://img.shields.io/badge/backfill-byte--identico-blue)
![fontes](https://img.shields.io/badge/fontes-3%20reais-orange)
![licenca](https://img.shields.io/badge/licen%C3%A7a-MIT-lightgrey)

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

## Camadas por tabela

| tabela | bronze | prata | ouro | hash ouro |
|---|---|---|---|---|
| nyc_tlc | 100 | 100 | 100 | `34c81328e1ac1194bbc7a94dd4c967c1` |
| eia | 4 | 4 | 4 | `b8a6008f1ffe9846fc6c85d446721989` |
| census | 3 | 3 | 3 | `fb6218edc6bceec60bcfdff823fcf587` |

## Amostra NYC TLC real

| tpep_pickup_datetime | tpep_dropoff_datetime | trip_distance | fare_amount | particao |
| --- | --- | --- | --- | --- |
| 2024-01-01T00:57:55 | 2024-01-01T01:17:43 | 1.72 | 17.7 | 2026-01 |
| 2024-01-01T00:03:00 | 2024-01-01T00:09:36 | 1.8 | 10.0 | 2026-01 |
| 2024-01-01T00:17:06 | 2024-01-01T00:35:01 | 4.7 | 23.3 | 2026-01 |

## Reproducao

```bash
python3 pipelines/backfill.py --fonte all --particao 2026-01 --seed 42
python3 -m unittest discover -s tests -v
python3 painel/gerar_painel.py --saida painel/frescura_completude.json
python3 painel/gerar_resumo.py
```
