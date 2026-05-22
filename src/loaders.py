"""Loaders: postgres, parquet."""
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text
from tenacity import retry, stop_after_attempt, wait_exponential


@retry(stop=stop_after_attempt(5), wait=wait_exponential(min=1, max=30))
def postgres(df: pd.DataFrame, url: str, table: str, if_exists: str = "append") -> int:
    eng = create_engine(url)
    schema, name = table.split(".") if "." in table else (None, table)
    if schema:
        with eng.begin() as c:
            c.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema}"))
    df.to_sql(name, eng, schema=schema, if_exists=if_exists, index=False, chunksize=5000, method="multi")
    return len(df)


def parquet(df: pd.DataFrame, path: str, partition_cols: list | None = None) -> int:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, partition_cols=partition_cols, index=False)
    return len(df)


REGISTRY = {"postgres": postgres, "parquet": parquet}
