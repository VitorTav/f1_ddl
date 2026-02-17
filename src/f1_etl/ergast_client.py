import os, time, requests
from typing import Dict, Any, Iterable, Optional
from .config import settings
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

class ErgastClient:
    def __init__(
        self,
        primary: Optional[str] = None,
        fallback: Optional[str] = None,
        limit: Optional[int] = None,
    ):
        self.primary = (primary or settings.api_base_primary).rstrip("/")
        self.fallback = (fallback or settings.api_base_fallback).rstrip("/")
        self.limit = limit or settings.api_limit

        self.rate_delay = float(os.getenv("REQUEST_DELAY", "0.35"))  # delay entre chamadas
        self.max_429_retries = int(os.getenv("MAX_429_RETRIES", "8"))

        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "f1-etl/1.0"})

        # Retry automático para erros transitórios (inclui 429)
        retry = Retry(
            total=5,
            backoff_factor=1.0,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=frozenset(["GET"]),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _do_get(self, base: str, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{base}/{path.lstrip('/')}.json"
        # Retry manual para 429 respeitando Retry-After
        for attempt in range(self.max_429_retries + 1):
            resp = self.session.get(url, params=params, timeout=60)
            if resp.status_code == 429 and attempt < self.max_429_retries:
                retry_after = resp.headers.get("Retry-After")
                wait = int(retry_after) if retry_after and retry_after.isdigit() else (2 * (attempt + 1))
                time.sleep(wait)
                continue
            resp.raise_for_status()
            data = resp.json()
            time.sleep(self.rate_delay)  # pequeno throttle entre chamadas
            return data
        # se saiu do loop, última resposta era 429
        resp.raise_for_status()

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        params = params or {}
        try:
            return self._do_get(self.primary, path, params)
        except Exception:
            # fallback (pode falhar, mas tentamos)
            return self._do_get(self.fallback, path, params)

    def paginate(self, path: str, params: Optional[Dict[str, Any]] = None) -> Iterable[Dict[str, Any]]:
        params = dict(params or {})
        params.setdefault("limit", self.limit)
        offset = 0
        while True:
            params["offset"] = offset
            data = self.get(path, params)
            mr = data.get("MRData", {})
            total = int(mr.get("total", 0))
            yield data
            offset += params["limit"]
            if offset >= total:
                break
