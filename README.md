# ETL Modular em Python

Framework leve de ETL configurável via **YAML**, com:

- Plugins de **Extractor** (CSV, REST API, Postgres)
- Plugins de **Transformer** (rename, filter, derive, join)
- Plugins de **Loader** (Postgres, Parquet local)
- **Retry exponencial** com `tenacity`
- **Logging estruturado** em JSON (compatível com Datadog/Loki)
- **Métricas**: linhas in/out, duração, taxa de erro por step
- Testes pytest com mocks de fonte/destino

## Quando usar este padrão

Pra ETLs de complexidade média (dezenas de pipelines, sem precisar de Airflow). Pipeline declarativo em YAML é mais fácil de revisar em PR do que código Python para cada um.

## Como rodar

```bash
docker compose up -d postgres        # sobe Postgres em :5432
pip install -r requirements.txt
python -m etl.run --config config/pipeline_vendas.yaml
pytest tests/
```

## Exemplo de pipeline (YAML)

```yaml
name: vendas_diario
schedule: "0 5 * * *"

extract:
  type: csv
  path: data/vendas_raw.csv
  read_options: { sep: ";", encoding: latin-1 }

transform:
  - type: rename
    map: { COD_CLIENTE: cliente_id, VLR: valor }
  - type: filter
    expr: "valor > 0"
  - type: derive
    columns:
      mes: "data.dt.to_period('M').astype(str)"
      faixa_valor: "pd.cut(valor, [0,100,500,np.inf], labels=['baixo','medio','alto'])"

load:
  type: postgres
  table: stg.vendas
  if_exists: append
  conflict_keys: [cliente_id, data]
```

## Decisões técnicas

- **Sem Airflow nem Dagster**: o objetivo é mostrar a arquitetura de pipeline modular antes de adotar um orchestrator. Pra rodar em produção, basta chamar `python -m etl.run` via cron ou systemd.
- **Pandas, não PySpark**: até ~5M linhas, Pandas + chunking compete com Spark sem o overhead. Datasets maiores → trocar `extractor.csv` por `extractor.parquet` particionado.
- **Tenacity**: retry com backoff exponencial em loaders de Postgres (deadlock) e extractors HTTP (5xx).
- **Logging**: `python-json-logger` para correlacionar com `run_id` em todos os steps.

## Estrutura

```
etl/
├── __init__.py
├── run.py              CLI entrypoint
├── pipeline.py         Orquestrador (carrega YAML, executa steps)
├── extractors.py       CSV, REST, Postgres
├── transformers.py     rename, filter, derive, join
├── loaders.py          Postgres, Parquet
└── logging_setup.py    JSON logger + métricas
config/
└── pipeline_vendas.yaml
tests/
└── test_pipeline.py
```
