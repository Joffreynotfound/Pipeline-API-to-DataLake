"""Extraction des données de l'API CoinGecko."""

from typing import Any

import requests

from src.config import API_URL, MAX_PAGES, MIN_RECORDS, PER_PAGE, REQUEST_TIMEOUT_SECONDS
from src.utils.logging import setup_logging

logger = setup_logging("extraction")


def extract_market_data(session: requests.Session) -> list[dict[str, Any]]:
    """Extraire les données de marché des cryptomonnaies avec pagination."""
    logger.info("Début de l'extraction depuis l'API CoinGecko")
    records: list[dict[str, Any]] = []

    for page in range(1, MAX_PAGES + 1):
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": PER_PAGE,
            "page": page,
            "sparkline": "false",
            "price_change_percentage": "24h,7d",
        }
        logger.info("Extraction de la page %s avec %s enregistrements par page", page, PER_PAGE)

        response = session.get(API_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        page_records = response.json()

        if not isinstance(page_records, list):
            raise ValueError(f"Type de réponse API inattendu: {type(page_records).__name__}")

        if not page_records:
            logger.info("Aucun enregistrement retourné pour la page %s; arrêt de la pagination", page)
            break

        records.extend(page_records)

        if len(records) >= MIN_RECORDS:
            logger.info("Seuil minimum atteint: %s enregistrements", len(records))
            break

    if len(records) < MIN_RECORDS:
        raise RuntimeError(
            f"L'extraction a retourné {len(records)} enregistrements; attendu au moins {MIN_RECORDS}"
        )

    logger.info("Extraction réussie avec %s enregistrements", len(records))
    return records
