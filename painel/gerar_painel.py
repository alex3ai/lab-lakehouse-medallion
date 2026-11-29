"""Painel minimo frescura/completude (sem promessa de SLA)."""
import argparse
import datetime
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def medir(particao="2026-01"):
    tabelas = {}
    for t in ["nyc_tlc", "eia", "census"]:
        info = {"frescura": "PENDENTE", "completude": "PENDENTE", "n_bronze": "PENDENTE", "n_prata": "PENDENTE", "n_ouro": "PENDENTE"}
        try:
            for camada, chave in [("bronze", "n_bronze"), ("prata", "n_prata")]:
                p = os.path.join(BASE, "data", camada, f"particao={particao}", f"{t}.jsonl")
                if os.path.exists(p):
                    with open(p, encoding="utf-8") as f:
                        linhas = [json.loads(l) for l in f if l.strip()]
                    info[chave] = len(linhas)
                    if camada == "bronze" and linhas:
                        nulos = sum(1 for r in linhas for v in r.values() if v is None)
                        total = sum(len(r) for r in linhas)
                        info["completude"] = round(1 - nulos / total, 4) if total else "PENDENTE"
                        info["frescura"] = max(str(r.get("ingerido_em", "PENDENTE")) for r in linhas)
            po = os.path.join(BASE, "data", "ouro", f"particao={particao}", f"{t}.json")
            if os.path.exists(po):
                with open(po, encoding="utf-8") as f:
                    agg = json.load(f)
                info["n_ouro"] = agg.get("n_linhas", "PENDENTE")
        except Exception:
            pass
        tabelas[t] = info
    return {"particao": particao,
            "gerado_em": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sla": "PENDENTE (sem promessa de SLA; valores medidos, nao prometidos)",
            "tabelas": tabelas}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--particao", default="2026-01")
    ap.add_argument("--saida", default=os.path.join(BASE, "painel", "frescura_completude.json"))
    a = ap.parse_args()
    painel = medir(a.particao)
    with open(a.saida, "w", encoding="utf-8") as f:
        json.dump(painel, f, indent=2, sort_keys=True)
    print(json.dumps(painel, indent=2, sort_keys=True))
