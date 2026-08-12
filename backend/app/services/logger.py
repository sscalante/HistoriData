import logging
import sys
from pathlib import Path

from app.config import LOG_PATH


def setup_logger(nombre: str = "historidata", nivel: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(nombre)
    logger.setLevel(nivel)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(str(LOG_PATH), encoding="utf-8")
        fh.setLevel(nivel)
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    except Exception:
        pass

    sh = logging.StreamHandler(sys.stdout)
    sh.setLevel(nivel)
    sh.setFormatter(formatter)
    logger.addHandler(sh)

    return logger
