"""Mini ETL pipeline extracting public cryptocurrency market data.

The pipeline extracts paginated data from the free CoinGecko public API,
flattens nested JSON fields with pandas, cleans the result, and writes it as
Parquet into a local raw data lake folder.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


API_URL = "https://api.coingecko.com/api/v3/coins/markets"
OUTPUT_DIR = Path("data_lake/raw")
MIN_RECORDS = 100
PER_PAGE = 50
MAX_PAGES = 3
REQUEST_TIMEOUT_SECONDS = 30


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("etl_pipeline")


def build_http_session() -> requests.Session:
    """Create a requests session with retry handling for transient failures."""
    retry_strategy = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)

    session = requests.Session()
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update(
        {
            "Accept": "application/json",
            "User-Agent": "mini-etl-pipeline/1.0",
        }
    )
    return session


def extract_market_data(session: requests.Session) -> list[dict[str, Any]]:
    """Extract cryptocurrency market records with page-based pagination."""
    logger.info("Starting extraction from CoinGecko API")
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
        logger.info("Extracting page %s with %s records per page", page, PER_PAGE)

        response = session.get(API_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        page_records = response.json()

        if not isinstance(page_records, list):
            raise ValueError(f"Unexpected API response type: {type(page_records).__name__}")

        if not page_records:
            logger.info("No records returned for page %s; stopping pagination", page)
            break

        records.extend(page_records)

        if len(records) >= MIN_RECORDS:
            logger.info("Minimum record threshold reached: %s records", len(records))
            break

    if len(records) < MIN_RECORDS:
        raise RuntimeError(
            f"Extraction returned {len(records)} records; expected at least {MIN_RECORDS}"
        )

    logger.info("Extraction succeeded with %s records", len(records))
    return records


def transform_market_data(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Flatten and clean extracted cryptocurrency market data."""
    logger.info("Starting transformation of %s records", len(records))

    df = pd.json_normalize(records, sep="_")
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^0-9a-zA-Z_]+", "_", regex=True)
        .str.strip("_")
    )

    if "id" not in df.columns:
        raise ValueError("Transformed data does not contain required column: id")

    df = df.drop_duplicates(subset=["id"]).reset_index(drop=True)

    timestamp_columns = [
        column
        for column in df.columns
        if column.endswith("_date") or column.endswith("_updated") or column == "last_updated"
    ]
    for column in timestamp_columns:
        df[column] = pd.to_datetime(df[column], errors="coerce", utc=True)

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
        "Transformation succeeded with %s rows and %s columns", df.shape[0], df.shape[1]
    )
    return df


def load_to_parquet(df: pd.DataFrame) -> Path:
    """Write the transformed DataFrame to the raw data lake as Parquet."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    run_timestamp = datetime.now(tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = OUTPUT_DIR / f"coingecko_markets_{run_timestamp}.parquet"

    logger.info("Writing Parquet file to %s", output_path)
    df.to_parquet(output_path, engine="pyarrow", index=False)
    logger.info("Load succeeded: %s rows written to %s", len(df), output_path)
    return output_path


def run_pipeline() -> Path:
    """Run the complete extract-transform-load workflow."""
    session = build_http_session()
    records = extract_market_data(session)
    df = transform_market_data(records)
    return load_to_parquet(df)


def main() -> None:
    """Entry point with clean exception handling and logging."""
    try:
        logger.info("ETL pipeline started")
        output_path = run_pipeline()
        logger.info("ETL pipeline completed successfully: %s", output_path)
    except Exception:
        logger.exception("ETL pipeline failed")
        raise


if __name__ == "__main__":
    main()
