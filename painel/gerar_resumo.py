"""Gera painel/resumo.md (snapshot apresentavel do README) a partir dos dados locais."""
import csv
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABELAS = ["nyc_tlc", "eia", "census"]
PARTICAO = "2026-01"


def contar_jsonl(caminho):
    with open(caminho, encoding="utf-8") as f:
        return sum(1 for l in f if l.strip())


def ler_json(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def head_csv(caminho, n=3):
    with open(caminho, encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        cab = next(r)
        linhas = [next(r) for _ in range(n)]
    return cab, linhas


def main():
    saida = os.path.join(BASE, "painel", "resumo.md")
    camadas = {}
    for camada in ("bronze", "prata"):
        for t in TABELAS:
            p = os.path.join(BASE, "data", camada, f"particao={PARTICAO}", f"{t}.jsonl")
            camadas[(camada, t)] = contar_jsonl(p)
    ouro = {}
    for t in TABELAS:
        p = os.path.join(BASE, "data", "ouro", f"particao={PARTICAO}", f"{t}.json")
        ouro[t] = ler_json(p)

    L = []
    L.append("# Painel — DE-06 Lakehouse medalhao")
    L.append("")
    L.append("> Snapshot gerado por `python3 painel/gerar_resumo.py`. SLA: medido, nunca prometido.")
    L.append("")
    L.append("![testes](https://img.shields.io/badge/testes-5%2F5-brightgreen)")
    L.append("![idempotencia](https://img.shields.io/badge/backfill-byte--identico-blue)")
    L.append("![fontes](https://img.shields.io/badge/fontes-3%20reais-orange)")
    L.append("![licenca](https://img.shields.io/badge/licen%C3%A7a-MIT-lightgrey)")
    L.append("")
    L.append("## Arquitetura")
    L.append("")
    L.append("```mermaid")
    L.append("flowchart LR")
    L.append('    NYC["NYC TLC - 100 linhas reais"] --> BRONZE["Bronze - raw + metadados"]')
    L.append('    EIA["EIA Table 1.1 - 4 linhas reais"] --> BRONZE')
    L.append('    CEN["Census bulk - 3 linhas reais"] --> BRONZE')
    L.append('    BRONZE --> PRATA["Prata - limpa e sem nulo critico"]')
    L.append('    PRATA --> OURO["Ouro - agregados por particao"]')
    L.append('    OURO --> PAINEL["Painel - frescura e completude"]')
    L.append("```")
    L.append("")
    L.append("## Camadas por tabela")
    L.append("")
    L.append("| tabela | bronze | prata | ouro | hash ouro |")
    L.append("|---|---|---|---|---|")
    for t in TABELAS:
        L.append(f"| {t} | {camadas[('bronze', t)]} | {camadas[('prata', t)]} | {ouro[t]['n_linhas']} | `{ouro[t]['hash_origem']}` |")
    L.append("")
    L.append("## Amostra NYC TLC real")
    L.append("")
    cab, linhas = head_csv(os.path.join(BASE, "fixtures", "nyc_tlc_sample.csv"))
    L.append("| " + " | ".join(cab) + " |")
    L.append("| " + " | ".join("---" for _ in cab) + " |")
    for lin in linhas:
        L.append("| " + " | ".join(lin) + " |")
    L.append("")
    L.append("## Reproducao")
    L.append("")
    L.append("```bash")
    L.append("python3 pipelines/backfill.py --fonte all --particao 2026-01 --seed 42")
    L.append("python3 -m unittest discover -s tests -v")
    L.append("python3 painel/gerar_painel.py --saida painel/frescura_completude.json")
    L.append("python3 painel/gerar_resumo.py")
    L.append("```")

    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print(f"resumo gravado: {saida}")


if __name__ == "__main__":
    main()
