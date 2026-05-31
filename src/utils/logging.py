"""Configuration du logging."""

import logging

from src.config import LOG_FORMAT, LOG_LEVEL, LOGS_DIR


def setup_logging(module_name: str) -> logging.Logger:
    """Configurer le logging pour un module."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(module_name)
    logger.setLevel(LOG_LEVEL)

    # Handler console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(LOG_LEVEL)
    console_formatter = logging.Formatter(LOG_FORMAT)
    console_handler.setFormatter(console_formatter)

    # Handler fichier
    log_file = LOGS_DIR / f"{module_name}.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(LOG_LEVEL)
    file_handler.setFormatter(console_formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
