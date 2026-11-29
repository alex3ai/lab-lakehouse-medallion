"""Promocao bronze -> prata -> ouro (fail-closed, deterministica)."""
import hashlib
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PRATA_COLS = {
    "nyc_tlc": ["tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance", "fare_amount", "particao"],
    "eia": ["period", "respondent", "fueltype", "megawatthours", "particao"],
    "census": ["geoid", "name", "population", "median_household_income", "particao"],
}


def _ler_jsonl(caminho):
    with open(caminho, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def bronze_para_prata(tabela, particao):
    try:
        from contracts import validar_prata
    except ImportError:
        from pipelines.contracts import validar_prata
    src = os.path.join(BASE, "data", "bronze", f"particao={particao}", f"{tabela}.jsonl")
    registros = _ler_jsonl(src)
    cols = PRATA_COLS[tabela]
    # limpa: remove nulo critico, normaliza tipos, dedup preservando 1a ocorrencia ordenada
    vistos = set()
    prata = []
    chaves = {"nyc_tlc": ("tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance", "fare_amount"),
              "eia": ("period", "respondent", "fueltype"),
              "census": ("geoid",)}[tabela]
    for r in sorted(registros, key=lambda x: x["hash_linha"]):
        rec = {c: r.get(c) for c in cols}
        if any(rec[c] is None for c in cols):
            continue  # quarentena: descarta nulo
        chave = tuple(str(rec[c]) for c in chaves)
        if chave in vistos:
            continue  # dedup
        vistos.add(chave)
        prata.append(rec)
    validar_prata(tabela, prata)  # fail-closed: levanta se violar
    prata.sort(key=lambda r: json.dumps(r, sort_keys=True))
    out_dir = os.path.join(BASE, "data", "prata", f"particao={particao}")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{tabela}.jsonl")
    with open(out, "w", encoding="utf-8") as f:
        for r in prata:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return out, len(prata)


def prata_para_ouro(tabela, particao, seed=42):
    try:
        from contracts import validar_ouro
    except ImportError:
        from pipelines.contracts import validar_ouro
    src = os.path.join(BASE, "data", "prata", f"particao={particao}", f"{tabela}.jsonl")
    registros = _ler_jsonl(src)
    h = hashlib.sha256()
    for r in registros:
        h.update(json.dumps(r, sort_keys=True).encode())
    metricas = {"tabelas": [tabela]}
    nums = []
    for r in registros:
        for v in r.values():
            if isinstance(v, (int, float)):
                nums.append(float(v))
    metricas["media_numericos"] = (sum(nums) / len(nums)) if nums else 0.0
    agg = {"tabela": tabela, "particao": particao, "n_linhas": len(registros),
           "metricas": metricas, "seed": seed, "hash_origem": h.hexdigest()[:32]}
    validar_ouro([agg])
    out_dir = os.path.join(BASE, "data", "ouro", f"particao={particao}")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{tabela}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(agg, f, sort_keys=True, indent=2)
    return out, agg


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--particao", default="2026-01")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    for t in ["nyc_tlc", "eia", "census"]:
        p, n = bronze_para_prata(t, a.particao)
        print(f"prata {p} n={n}")
        o, agg = prata_para_ouro(t, a.particao, a.seed)
        print(f"ouro {o} n={agg['n_linhas']} hash={agg['hash_origem']}")
