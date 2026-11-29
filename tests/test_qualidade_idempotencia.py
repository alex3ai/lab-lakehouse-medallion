"""Bateria unica: qualidade + idempotencia por particao (seed fixo 42)."""
import hashlib
import json
import os
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 42
PARTICAO = "2026-01"


def sha_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


class TestQualidadeIdempotencia(unittest.TestCase):
    def test_01_ingestao_gera_bronze(self):
        from pipelines.backfill import backfill
        res = backfill("all", PARTICAO, SEED)
        self.assertEqual(len(res), 3)
        for r in res:
            self.assertGreater(r["n"], 0, f"tabela {r['tabela']} vazia")

    def test_02_bronze_fail_closed_rejeita_schema_quebrado(self):
        from pipelines.contracts import validar_bronze
        ruim = [{"fonte": "nyc_tlc", "particao": "2026-01", "seed": SEED}]
        with self.assertRaises(ValueError):
            validar_bronze("nyc_tlc", ruim)

    def test_03_prata_fail_closed_rejeita_nulo_e_duplicata(self):
        from pipelines.contracts import validar_prata
        base = {"period": "2026-01-03", "respondent": "X", "fueltype": "NG",
                "megawatthours": 10.0, "particao": PARTICAO}
        with self.assertRaises(ValueError):
            validar_prata("eia", [dict(base, megawatthours=None)])
        with self.assertRaises(ValueError):
            validar_prata("eia", [dict(base), dict(base)])

    def test_04_qualidade_prata_sem_nulo_critico(self):
        for t in ["nyc_tlc", "eia", "census"]:
            p = os.path.join(BASE, "data", "prata", f"particao={PARTICAO}", f"{t}.jsonl")
            self.assertTrue(os.path.exists(p), f"prata ausente {t}")
            with open(p, encoding="utf-8") as f:
                linhas = [json.loads(l) for l in f if l.strip()]
            self.assertGreater(len(linhas), 0)
            for r in linhas:
                for k, v in r.items():
                    self.assertIsNotNone(v, f"nulo em {t}.{k}")

    def test_05_idempotencia_por_particao_byte_identico(self):
        from pipelines.backfill import backfill
        ouro = [os.path.join(BASE, "data", "ouro", f"particao={PARTICAO}", f"{t}.json") for t in ["nyc_tlc", "eia", "census"]]
        antes = {c: sha_arquivo(c) for c in ouro}
        backfill("all", PARTICAO, SEED)  # reprocessa mesma particao + seed
        depois = {c: sha_arquivo(c) for c in ouro}
        self.assertEqual(antes, depois, "reprocessamento NAO idempotente")


if __name__ == "__main__":
    unittest.main(verbosity=2)
