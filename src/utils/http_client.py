"""Client HTTP avec gestion des retry."""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.config import (
    HTTP_RETRY_BACKOFF_FACTOR,
    HTTP_RETRY_CONNECT,
    HTTP_RETRY_READ,
    HTTP_RETRY_STATUS_FORCELIST,
    HTTP_RETRY_TOTAL,
)


def build_http_session() -> requests.Session:
    """Créer une session requests avec gestion des retry pour les échecs transitoires."""
    retry_strategy = Retry(
        total=HTTP_RETRY_TOTAL,
        connect=HTTP_RETRY_CONNECT,
        read=HTTP_RETRY_READ,
        backoff_factor=HTTP_RETRY_BACKOFF_FACTOR,
        status_forcelist=HTTP_RETRY_STATUS_FORCELIST,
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
