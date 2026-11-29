"""Validador fail-closed dos contratos de schema (bronze/prata/ouro)."""
import json
import re

SCHEMAS_DIR = __file__.replace("pipelines/contracts.py", "schemas/")


def _load(camada):
    import os
    base = os.path.join(os.path.dirname(os.path.dirname(__file__)), "schemas", f"{camada}.contract.json")
    with open(base, encoding="utf-8") as f:
        return json.load(f)


def validar_bronze(tabela, registros):
    contract = _load("bronze")
    spec = contract["tabelas"].get(tabela)
    if spec is None:
        raise ValueError(f"bronze: tabela desconhecida {tabela}")
    rx = re.compile(spec["particao_regex"])
    for i, r in enumerate(registros):
        for campo in spec["requeridos"]:
            if campo not in r:
                raise ValueError(f"bronze.{tabela}[{i}]: campo ausente {campo} -> BLOQUEADO")
        if not rx.match(str(r.get("particao", ""))):
            raise ValueError(f"bronze.{tabela}[{i}]: particao invalida -> BLOQUEADO")
        for campo, tipo in spec.get("tipos", {}).items():
            v = r.get(campo)
            if v is None:
                continue  # nulo permitido no bronze
            if tipo == "number" and not isinstance(v, (int, float)):
                raise ValueError(f"bronze.{tabela}[{i}]: {campo} nao-numerico -> BLOQUEADO")
            if tipo == "integer" and not isinstance(v, int):
                raise ValueError(f"bronze.{tabela}[{i}]: {campo} nao-inteiro -> BLOQUEADO")
    return True


def validar_prata(tabela, registros):
    contract = _load("silver")
    spec = contract["tabelas"].get(tabela)
    if spec is None:
        raise ValueError(f"prata: tabela desconhecida {tabela}")
    vistos = set()
    for i, r in enumerate(registros):
        for campo in spec["requeridos"]:
            if campo not in r:
                raise ValueError(f"prata.{tabela}[{i}]: campo ausente {campo} -> BLOQUEADO")
        for campo in spec.get("nulos_proibidos", []):
            if r.get(campo) is None:
                raise ValueError(f"prata.{tabela}[{i}]: nulo em {campo} -> BLOQUEADO")
        for campo, regra in spec.get("regras", {}).items():
            if r.get(campo) is not None and "min" in regra and r[campo] < regra["min"]:
                raise ValueError(f"prata.{tabela}[{i}]: {campo} abaixo do minimo -> BLOQUEADO")
        chave = tuple(str(r.get(c)) for c in spec["chave_natural"])
        if chave in vistos:
            raise ValueError(f"prata.{tabela}[{i}]: duplicata {chave} -> BLOQUEADO")
        vistos.add(chave)
    return True


def validar_ouro(registros):
    contract = _load("gold")
    spec = contract["tabelas"]["agg_particao"]
    for i, r in enumerate(registros):
        for campo in spec["requeridos"]:
            if campo not in r:
                raise ValueError(f"ouro[{i}]: campo ausente {campo} -> BLOQUEADO")
        for campo in spec.get("nulos_proibidos", []):
            if r.get(campo) is None:
                raise ValueError(f"ouro[{i}]: nulo em {campo} -> BLOQUEADO")
        if r.get("n_linhas", 0) < 1:
            raise ValueError(f"ouro[{i}]: n_linhas < 1 -> BLOQUEADO")
    return True
