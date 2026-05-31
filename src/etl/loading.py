"""Chargement des données transformées."""

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import RAW_DATA_DIR
from src.utils.logging import setup_logging

logger = setup_logging("loading")


def load_to_parquet(df: pd.DataFrame) -> Path:
    """Écrire le DataFrame transformé dans le data lake en tant que Parquet."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    run_timestamp = datetime.now(tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = RAW_DATA_DIR / f"coingecko_markets_{run_timestamp}.parquet"

    logger.info("Écriture du fichier Parquet dans %s", output_path)
    df.to_parquet(output_path, engine="pyarrow", index=False)
    logger.info("Chargement réussi: %s lignes écrites dans %s", len(df), output_path)
    return output_path
