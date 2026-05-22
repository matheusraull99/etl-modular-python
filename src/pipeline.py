"""Orquestrador: carrega YAML e executa extract -> transform -> load."""
from __future__ import annotations
import time
import uuid
from pathlib import Path

import pandas as pd
import yaml

from .extractors import REGISTRY as EXTRACTORS
from .transformers import REGISTRY as TRANSFORMERS
from .loaders import REGISTRY as LOADERS
from .logging_setup import get_logger


class Pipeline:
    def __init__(self, config_path: str):
        self.cfg = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
        self.run_id = uuid.uuid4().hex[:8]
        self.log = get_logger(self.cfg["name"], self.run_id)

    def run(self) -> dict:
        t0 = time.perf_counter()
        self.log.info("pipeline_start", extra={"name": self.cfg["name"]})

        # extract
        ex = self.cfg["extract"]
        extractor = EXTRACTORS[ex.pop("type")]
        df: pd.DataFrame = extractor(**ex)
        self.log.info("extract_done", extra={"rows": len(df)})

        # transform
        for step in self.cfg.get("transform", []):
            kind = step.pop("type")
            df = TRANSFORMERS[kind](df, **step)
            self.log.info("transform_done", extra={"step": kind, "rows": len(df)})

        # load
        ld = self.cfg["load"]
        loader = LOADERS[ld.pop("type")]
        n = loader(df, **ld)

        elapsed = round(time.perf_counter() - t0, 2)
        self.log.info("pipeline_end", extra={"rows_loaded": n, "elapsed_s": elapsed})
        return {"run_id": self.run_id, "rows": n, "elapsed_s": elapsed}
