"""Orchestration du pipeline ETL complet."""

from pathlib import Path

from src.etl.extraction import extract_market_data
from src.etl.loading import load_to_parquet
from src.etl.transformation import transform_market_data
from src.utils.http_client import build_http_session
from src.utils.logging import setup_logging

logger = setup_logging("pipeline")


def run_pipeline() -> Path:
    """Exécuter le workflow complet extract-transform-load."""
    logger.info("Démarrage du pipeline ETL")
    session = build_http_session()
    records = extract_market_data(session)
    df = transform_market_data(records)
    output_path = load_to_parquet(df)
    logger.info("Pipeline ETL complété avec succès: %s", output_path)
    return output_path
