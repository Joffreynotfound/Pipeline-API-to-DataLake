"""Transformation des données de marché des cryptomonnaies."""

from datetime import timezone

import pandas as pd

from src.utils.logging import setup_logging

logger = setup_logging("transformation")


def transform_market_data(records: list[dict]) -> pd.DataFrame:
    """Aplatir et nettoyer les données de marché des cryptomonnaies extraites."""
    logger.info("Début de la transformation de %s enregistrements", len(records))

    df = pd.json_normalize(records, sep="_")
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^0-9a-zA-Z_]+", "_", regex=True)
        .str.strip("_")
    )

    if "id" not in df.columns:
        raise ValueError("Les données transformées ne contiennent pas la colonne requise: id")

    df = df.drop_duplicates(subset=["id"]).reset_index(drop=True)

    # Conversion des colonnes de date
    timestamp_columns = [
        column
        for column in df.columns
        if column.endswith("_date") or column.endswith("_updated") or column == "last_updated"
    ]
    for column in timestamp_columns:
        df[column] = pd.to_datetime(df[column], errors="coerce", utc=True)

    # Conversion des colonnes numériques
    numeric_candidates = [
        "current_price",
        "market_cap",
        "market_cap_rank",
        "fully_diluted_valuation",
        "total_volume",
        "high_24h",
        "low_24h",
        "price_change_24h",
        "price_change_percentage_24h",
        "market_cap_change_24h",
        "market_cap_change_percentage_24h",
        "circulating_supply",
        "total_supply",
        "max_supply",
        "ath",
        "ath_change_percentage",
        "atl",
        "atl_change_percentage",
        "price_change_percentage_24h_in_currency",
        "price_change_percentage_7d_in_currency",
        "roi_times",
        "roi_percentage",
    ]
    for column in numeric_candidates:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    df["etl_loaded_at"] = pd.Timestamp.now(tz=timezone.utc)

    ordered_columns = sorted(df.columns)
    df = df[ordered_columns]

    logger.info(
        "Transformation réussie avec %s lignes et %s colonnes", df.shape[0], df.shape[1]
    )
    return df
