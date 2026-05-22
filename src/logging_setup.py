"""Logger JSON estruturado."""
import logging
from pythonjsonlogger import jsonlogger


def get_logger(name: str, run_id: str | None = None) -> logging.Logger:
    log = logging.getLogger(name)
    if log.handlers:
        return log
    log.setLevel(logging.INFO)
    h = logging.StreamHandler()
    fmt = jsonlogger.JsonFormatter("%(asctime)s %(name)s %(levelname)s %(message)s")
    h.setFormatter(fmt)
    log.addHandler(h)
    if run_id:
        log = logging.LoggerAdapter(log, {"run_id": run_id})
    return log
