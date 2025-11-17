import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

class Config:
    def __init__(self):
        self.api_football_key = self._get_required_env('API_FOOTBALL_KEY', allow_demo=True)
        self.whatsapp_token = self._get_optional_env('WHATSAPP_TOKEN')
        self.whatsapp_phone_id = self._get_optional_env('WHATSAPP_PHONE_ID')
        self.whatsapp_verify_token = self._get_optional_env('WHATSAPP_VERIFY_TOKEN', 'sports_jarvis_verify')
        self.news_api_key = self._get_optional_env('NEWS_API_KEY', allow_demo=True)
        self.default_league_id = int(self._get_optional_env('DEFAULT_LEAGUE_ID', '39'))
        self.default_season = int(self._get_optional_env('DEFAULT_SEASON', '2024'))
        
    def _get_required_env(self, key: str, allow_demo: bool = False) -> str:
        value = os.getenv(key)
        if not value:
            if allow_demo:
                print(f"⚠️  {key} not configured, using demo mode")
                return 'demo_key'
            raise ValueError(f"Required environment variable {key} is not set")
        return value
    
    def _get_optional_env(self, key: str, default: str = '', allow_demo: bool = False) -> str:
        value = os.getenv(key)
        if not value:
            if allow_demo:
                print(f"⚠️  {key} not configured, using demo mode")
                return default or 'demo_key'
            return default
        return value
    
    @property
    def is_api_football_configured(self) -> bool:
        return self.api_football_key != 'demo_key'
    
    @property
    def is_whatsapp_configured(self) -> bool:
        return bool(self.whatsapp_token and self.whatsapp_phone_id)
    
    @property
    def is_news_configured(self) -> bool:
        return self.news_api_key != 'demo_key'

config = Config()
