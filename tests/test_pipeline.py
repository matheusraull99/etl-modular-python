"""Testes do pipeline com extractor/loader em memória."""
import pandas as pd
import pytest

from src.transformers import rename, filter_, derive


def test_rename():
    df = pd.DataFrame({"A": [1], "B": [2]})
    assert list(rename(df, {"A": "a"}).columns) == ["a", "B"]


def test_filter():
    df = pd.DataFrame({"v": [1, -1, 5]})
    assert len(filter_(df, "v > 0")) == 2


def test_derive():
    df = pd.DataFrame({"valor": [100, 200]})
    out = derive(df, {"dobro": "valor * 2"})
    assert out["dobro"].tolist() == [200, 400]
