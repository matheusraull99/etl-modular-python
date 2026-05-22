"""Extractors: csv, rest, postgres."""
from pathlib import Path
import pandas as pd
import requests
from sqlalchemy import create_engine
from tenacity import retry, stop_after_attempt, wait_exponential


def csv(path: str, read_options: dict | None = None) -> pd.DataFrame:
    return pd.read_csv(path, **(read_options or {}))


@retry(stop=stop_after_attempt(5), wait=wait_exponential(min=1, max=30))
def rest(url: str, params: dict | None = None) -> pd.DataFrame:
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return pd.json_normalize(r.json())


def postgres(url: str, query: str) -> pd.DataFrame:
    return pd.read_sql(query, create_engine(url))


REGISTRY = {"csv": csv, "rest": rest, "postgres": postgres}
