"""Ingestor nyc_tlc: fixture -> bronze (deterministico, seed fixo)."""
import csv
import hashlib
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED_PADRAO = 42


def ingerir(particao="2026-01", seed=SEED_PADRAO, ingerido_em="2026-01-10T00:00:00Z"):
    src = os.path.join(BASE, "fixtures", "nyc_tlc_sample.csv")
    out_dir = os.path.join(BASE, "data", "bronze", f"particao={particao}")
    os.makedirs(out_dir, exist_ok=True)
    registros = []
    with open(src, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("particao") != particao:
                continue
            row["trip_distance"] = float(row["trip_distance"])
            row["fare_amount"] = float(row["fare_amount"])
            row["fonte"] = "nyc_tlc"
            row["ingerido_em"] = ingerido_em
            row["seed"] = seed
            base = json.dumps({k: row[k] for k in sorted(row) if k != "hash_linha"}, sort_keys=True)
            row["hash_linha"] = hashlib.sha256(f"{base}|{seed}".encode()).hexdigest()[:16]
            registros.append(row)
    # ordena para byte-identidade
    registros.sort(key=lambda r: r["hash_linha"])
    try:
        from contracts import validar_bronze
    except ImportError:
        from pipelines.contracts import validar_bronze
    validar_bronze("nyc_tlc", registros)
    out = os.path.join(out_dir, "nyc_tlc.jsonl")
    with open(out, "w", encoding="utf-8") as f:
        for r in registros:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return out, len(registros)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--particao", default="2026-01")
    ap.add_argument("--seed", type=int, default=SEED_PADRAO)
    a = ap.parse_args()
    caminho, n = ingerir(a.particao, a.seed)
    print(f"{caminho} n={n} seed={a.seed}")
