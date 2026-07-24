"""
Shared helper for loading the pipeline's YAML config and setting up
consistent structured logging across every script in the pipeline.

Usage:
    from pipeline_common import load_config, get_logger

    config = load_config()
    logger = get_logger(__name__, config)

    logger.info("Starting transform for %s", target_date)
"""

import logging
import os
from pathlib import Path

import yaml

_CONFIG_CACHE = None


def load_config(config_path: str = "config/pipeline_config.yaml") -> dict:
    """Load and cache the pipeline YAML config. Safe to call repeatedly."""
    global _CONFIG_CACHE
    if _CONFIG_CACHE is not None:
        return _CONFIG_CACHE

    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Pipeline config not found at {config_path}. "
            "Run scripts from the project root, or pass an explicit path."
        )

    with open(path) as f:
        _CONFIG_CACHE = yaml.safe_load(f)

    return _CONFIG_CACHE


def get_db_config(config: dict = None) -> dict:
    """Build a psycopg2-ready connection dict from config + env vars.
    Password always comes from an environment variable, never from YAML.
    """
    config = config or load_config()
    db = config["database"]
    return dict(
        host=os.environ.get(db["host_env_var"], db["default_host"]),
        port=db["port"],
        dbname=db["dbname"],
        user=db["user"],
        password=os.environ.get("DB_PASSWORD", "dataeng"),
    )


def get_logger(name: str, config: dict = None) -> logging.Logger:
    """Return a logger configured per the pipeline's logging config.
    Logs to console always; also to a file under paths.logs if
    logging.log_to_file is true in the config.
    """
    config = config or load_config()
    log_cfg = config.get("logging", {})
    level = getattr(logging, log_cfg.get("level", "INFO").upper(), logging.INFO)
    fmt = log_cfg.get("format", "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid duplicate handlers if get_logger() is called multiple times
    # for the same logger name (e.g. across repeated imports).
    if logger.handlers:
        return logger

    formatter = logging.Formatter(fmt)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if log_cfg.get("log_to_file", False):
        log_dir = Path(config.get("paths", {}).get("logs", "logs"))
        log_dir.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_dir / f"{name.replace('.', '_')}.log")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    logger.propagate = False
    return logger