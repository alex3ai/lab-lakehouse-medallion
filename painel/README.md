# Painel mínimo — frescura / completude

Gerado por `python3 painel/gerar_painel.py --saida painel/frescura_completude.json`.

- `frescura`: `max(ingerido_em)` por tabela/partição; sem dados = `PENDENTE`.
- `completude`: `1 - nulos/total_celulas` no bronze; sem dados = `PENDENTE`.
- `sla`: sempre `PENDENTE` nesta fase — SLA é medido, não prometido.

Ver `frescura_completude.json` (versionado após cada backfill).
