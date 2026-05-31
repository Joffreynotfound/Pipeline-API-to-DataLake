"""Configuration centralisée du pipeline ETL."""

from pathlib import Path

# API Configuration
API_URL = "https://api.coingecko.com/api/v3/coins/markets"
REQUEST_TIMEOUT_SECONDS = 30
PER_PAGE = 50
MAX_PAGES = 3

# Data Configuration
MIN_RECORDS = 100

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_LAKE_DIR = PROJECT_ROOT / "data_lake"
RAW_DATA_DIR = DATA_LAKE_DIR / "raw"
PROCESSED_DATA_DIR = DATA_LAKE_DIR / "processed"
LOGS_DIR = DATA_LAKE_DIR / "logs"

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

# HTTP Retry Configuration
HTTP_RETRY_TOTAL = 3
HTTP_RETRY_CONNECT = 3
HTTP_RETRY_READ = 3
HTTP_RETRY_BACKOFF_FACTOR = 1
HTTP_RETRY_STATUS_FORCELIST = (429, 500, 502, 503, 504)
