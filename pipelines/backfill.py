"""Backfill reproduzivel por particao (idempotente, seed fixo)."""
import argparse
import os
import shutil
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from ingest_nyc_tlc import ingerir as ing_tlc
    from ingest_eia import ingerir as ing_eia
    from ingest_census import ingerir as ing_census
    from promote import bronze_para_prata, prata_para_ouro
except ImportError:
    from pipelines.ingest_nyc_tlc import ingerir as ing_tlc
    from pipelines.ingest_eia import ingerir as ing_eia
    from pipelines.ingest_census import ingerir as ing_census
    from pipelines.promote import bronze_para_prata, prata_para_ouro

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTES = {"nyc_tlc": ing_tlc, "eia": ing_eia, "census": ing_census}


def backfill(fonte="all", particao="2026-01", seed=42):
    alvos = list(FONTES) if fonte == "all" else [fonte]
    # rebuild da particao: apaga prata/ouro da particao para reprocesso limpo
    for camada in ("prata", "ouro"):
        d = os.path.join(BASE, "data", camada, f"particao={particao}")
        if os.path.isdir(d):
            shutil.rmtree(d)
    resultados = []
    for t in alvos:
        c, n = FONTES[t](particao=particao, seed=seed)
        p, np = bronze_para_prata(t, particao)
        o, agg = prata_para_ouro(t, particao, seed)
        resultados.append({"tabela": t, "bronze": c, "prata": p, "ouro": o, "n": agg["n_linhas"], "hash": agg["hash_origem"]})
        print(f"{t}: bronze={n} ouro_n={agg['n_linhas']} hash={agg['hash_origem']}")
    return resultados


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Backfill reproduzivel do lakehouse (seed fixo).")
    ap.add_argument("--fonte", default="all", choices=["all", "nyc_tlc", "eia", "census"])
    ap.add_argument("--particao", default="2026-01")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    backfill(a.fonte, a.particao, a.seed)
