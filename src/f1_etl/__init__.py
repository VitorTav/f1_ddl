# f1_etl package
import os, time, requests
from typing import Dict, Any, Iterable, Optional
from .config import settings
from requests.adapters import HTTPAdapter
#from urllib.util.retry import Retry

class ErgastCliente:
    def __init__(
        self,
        primary: Optional[str] = None,
        faallback: Optional[str] = None,
        limit: Optional[int] = None,    
    ):
        self.primary = (primary or settings.api_base_fallback).rstrip("/")
        self.fallback = (faallback or settings. api_base_fallback)
        self.limit = limit or settings.api.limit


        
        
        

