# config.example.md

Configuration for the weekly inventory ritual. Copy this file to `config.md`, adjust the
values, and pass it via `--config`. The pipeline reads the first ```yaml block found in
the file, so you can keep prose and notes around it.

Parameters (names in pt-BR, matching the domain language of the pipeline):

- **COLECAO_VIGENTE**: code of the current collection. Anything else (and not permanent) is classified as old stock.
- **LIMITES_REPOSICAO**: restock thresholds per product type. A SKU whose total stock is at or below its limit becomes a restock candidate.
- **SALDAO_DIAS_ATENCAO_MIN**: days without a sale before an old-collection SKU enters the "atenção" bucket.
- **SALDAO_DIAS_DESCONTINUAR**: days without a sale before an old-collection SKU is flagged "descontinuar".
- **SALDAO_GRADE_DESCONTINUAR_MAX**: an old SKU with this many (or fewer) sizes left in the size run is also flagged "descontinuar".
- **TOP_N_BRIEFING**: how many rows each table in the markdown briefing shows.
- **PERMANENTE_MULTIPLICADOR**: permanent (never-out) items are flagged for restock below `multiplier × limit` instead of the plain limit.

```yaml
COLECAO_VIGENTE: INV26
LIMITES_REPOSICAO:
  vestuario: 6
  calcado: 3
  bijuteria_acessorios: 3
SALDAO_DIAS_ATENCAO_MIN: 15
SALDAO_DIAS_DESCONTINUAR: 60
SALDAO_GRADE_DESCONTINUAR_MAX: 2
TOP_N_BRIEFING: 15
PERMANENTE_MULTIPLICADOR: 2
```
