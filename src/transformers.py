"""Transformers: rename, filter, derive, join."""
import numpy as np  # noqa: F401  (usado em derive expressions)
import pandas as pd


def rename(df: pd.DataFrame, map: dict) -> pd.DataFrame:
    return df.rename(columns=map)


def filter_(df: pd.DataFrame, expr: str) -> pd.DataFrame:
    return df.query(expr)


def derive(df: pd.DataFrame, columns: dict) -> pd.DataFrame:
    out = df.copy()
    for col, expr in columns.items():
        out[col] = pd.eval(expr, target=out, local_dict={"pd": pd, "np": np})
    return out


def join(df: pd.DataFrame, right_path: str, on: list, how: str = "left") -> pd.DataFrame:
    right = pd.read_csv(right_path)
    return df.merge(right, on=on, how=how)


REGISTRY = {"rename": rename, "filter": filter_, "derive": derive, "join": join}
