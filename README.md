# DE-06 — Lakehouse medalhão (sandbox educacional)

![testes](https://img.shields.io/badge/testes-5%2F5-brightgreen)
![idempotencia](https://img.shields.io/badge/backfill-byte--identico-blue)
![fontes](https://img.shields.io/badge/fontes-3%20reais-orange)
![licenca](https://img.shields.io/badge/licen%C3%A7a-MIT-lightgrey)

> Charter DE-06 do portfólio Alex-Defender (`trilhas/esteira-projetos/charters-completos-83.md`). Execução pública de aprendizagem; sem afiliação oficial com as fontes citadas.

## O que é

Um **lakehouse local em miniatura** no padrão medalhão (bronze → prata → ouro): 3 ingestores leem amostras reais de fontes públicas, contratos fail-closed validam cada camada, um backfill reproduzível promove os dados e uma bateria de 5 testes prova qualidade **e** idempotência (reprocessar a mesma partição gera saída byte-idêntica). Tudo com seed fixo, tudo rastreável por hash.

## Para quem é — e o que não é

- **É para** quem estuda engenharia de dados: ver um ciclo completo (ingerir → validar → limpar → agregar → medir) funcionando de verdade, com dado real, em minutos, sem nuvem.
- **Não é** produto, demo comercial ou pipeline de produção: roda só local, 1 partição, amostras pequenas, SLA apenas medido (nunca prometido). Sem PII, sem segredos, sem escrita em produção.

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

Fonte do diagrama: `painel/arquitetura.mmd`.

## As 3 fontes (100% públicas)

| fonte | arquivo real (fatiado) | o que foi feito | licença |
|---|---|---|---|
| `nyc_tlc` | `yellow_tripdata_2024-01.parquet` (oficial, via link da página NYC TLC; 2,96M linhas) | 100 primeiras linhas válidas, datetimes reais de 2024-01-01 preservados | dados abertos NYC / AWS Open Data |
| `eia` | `table_1_01.xlsx` (Table 1.1 oficial EIA) | 4 linhas: Jan/Fev 2024 × Carvão/Gás (MWh ×1000) | domínio público US (17 U.S.C. § 105) |
| `census` | `co-est2023-alldata` + `est23all` + `2024_gaz_counties_36` (bulks oficiais) | 3 counties NY (New York, Kings, Bronx) com população e renda 2023 | domínio público US (17 U.S.C. § 105) |

Detalhes (URL exata, data de acesso, `sha256sum`): [`SOURCES.md`](SOURCES.md). As APIs EIA/Census exigem chave (403/302 provados em 2026-11-30) — por isso usamos bulk oficial, sem nenhuma chave no repo. Backup das fixtures sintéticas originais em `fixtures_sinteticas_backup/`.

## Como os dados fluem

1. **Ingestão → bronze:** cada ingestor (`pipelines/ingest_*.py`) lê a fixture e grava `data/bronze/particao=2026-01/<tabela>.jsonl` com metadados (`fonte`, `ingerido_em`, `hash_linha`, `seed`). O contrato bronze rejeita campo ausente, tipo errado e partição inválida — nulo e duplicata são **permitidos aqui** (quarentena na prata).
2. **Promoção → prata:** `bronze_para_prata` descarta nulos críticos, normaliza tipos, remove duplicatas pela **chave natural** (NYC: pickup+dropoff+distância+tarifa; EIA: period+respondent+fueltype; Census: geoid) e grava ordenado de forma determinística. O contrato prata **bloqueia** qualquer violação (nulo crítico, duplicata, valor negativo).
3. **Agregação → ouro:** `prata_para_ouro` calcula `n_linhas`, métricas e `hash_origem` (sha256 do conteúdo) e grava 1 JSON por tabela. Só a prata válida alimenta o ouro.
4. **Backfill:** `pipelines/backfill.py --fonte all --particao 2026-01 --seed 42` reconstrói a partição do zero; rodar 2x gera resultado **byte-idêntico** (seed fixo `42`).

## Qualidade: a bateria 5/5

`tests/test_qualidade_idempotencia.py` (comando canônico abaixo):

| teste | o que prova |
|---|---|
| 01 ingestão gera bronze | as 3 tabelas materializam com n > 0 |
| 02 bronze fail-closed | schema quebrado é **rejeitado**, não absorvido |
| 03 prata fail-closed | nulo crítico e duplicata **bloqueiam** a promoção |
| 04 qualidade prata | zero nulo em qualquer coluna da prata |
| 05 idempotência | 2 backfills seguidos produzem hashes iguais |

## Resultados

| tabela | bronze | prata | ouro | hash ouro |
|---|---|---|---|---|
| nyc_tlc | 100 | 100 | 100 | `34c81328e1ac1194bbc7a94dd4c967c1` |
| eia | 4 | 4 | 4 | `b8a6008f1ffe9846fc6c85d446721989` |
| census | 3 | 3 | 3 | `fb6218edc6bceec60bcfdff823fcf587` |

Snapshot completo (diagrama, tabelas, amostra real, reprodução) em [`painel/resumo.md`](painel/resumo.md), gerado por `python3 painel/gerar_resumo.py` — números vêm do código, nunca digitados à mão.

## Painel

`python3 painel/gerar_painel.py` mede por tabela: `n_bronze`, `n_prata`, `n_ouro`, `completude` (1 − nulos/total) e `frescura` (maior `ingerido_em`). Saída em `painel/frescura_completude.json` (gerado localmente, não versionado). Completude atual: **1.0** nas 3 tabelas. SLA: **medido, nunca prometido**.

## Estrutura do repositório

```
lab-lakehouse-medallion/
├── README.md · SOURCES.md · LICENSE
├── fixtures/                  # amostras REAIS fatiadas (usadas pelo backfill)
├── fixtures_reais/            # cópia idêntica das reais (proveniência)
├── fixtures_sinteticas_backup/# fixtures sintéticas originais (histórico)
├── schemas/                   # contratos bronze/silver/gold (fail-closed)
├── pipelines/                 # ingest_* · contracts · promote · backfill
├── tests/                     # bateria 5/5 + gabarito
├── painel/                    # gerar_painel.py · gerar_resumo.py · resumo.md · arquitetura.mmd
└── data/                      # bronze/prata/ouro (gerado local, não versionado)
```

## Reprodução

Pré-requisitos: Python 3.12+ (sem dependências externas — só stdlib).

```bash
python3 pipelines/backfill.py --fonte all --particao 2026-01 --seed 42
python3 -m unittest discover -s tests -v
python3 painel/gerar_painel.py --saida painel/frescura_completude.json
python3 painel/gerar_resumo.py
```

O esperado: `nyc_tlc: bronze=100 ouro_n=100`, `eia: 4/4`, `census: 3/3`, `Ran 5 tests ... OK`, e o segundo backfill repetindo os mesmos hashes.

## Limites honestos

- Amostras pequenas, 1 partição (`2026-01` é o rótulo de processamento; os datetimes NYC reais são de 2024-01-01).
- EIA/Census via bulk oficial porque as APIs exigem chave — declarado em `SOURCES.md`, não escondido.
- Métricas do ouro são agregados simples da amostra (ex.: média dos numéricos), não estatísticas populacionais.
- Invocação direta de `tests/test_qualidade_idempotencia.py` falha por path (`pipelines` fora do `sys.path`); o comando canônico é o `discover` acima.

## Histórico

- **Fase 1 (2026-11-29):** esqueleto + fixtures sintéticas + bateria verde (Prime daemon) → repo público criado → `aceito`.
- **F1 (2026-11-30):** sintético trocado por amostras reais fatiadas (Prime `20261130_de06_f1_fontes_reais`, parcial honesto pelo bulk) → revalidado localmente → publicado.
- **Apresentação:** README com painel (`cd55b60`) e esta versão explicativa.

## Licença

MIT — ver [`LICENSE`](LICENSE).
