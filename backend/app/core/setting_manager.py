from typing import Optional, Dict, Any
from sqlalchemy.orm import Session


DEFAULT_LOG_INFO_ENABLED: bool = False
DEFAULT_LOG_REQUEST_ENABLED: bool = False


class SettingManager:
    _instance: Optional['SettingManager'] = None
    _cache: Dict[str, Any] = {}
    _initialized: bool = False

    def __new__(cls) -> 'SettingManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._cache = {
                "log_info_enabled": DEFAULT_LOG_INFO_ENABLED,
                "log_request_enabled": DEFAULT_LOG_REQUEST_ENABLED
            }
        return cls._instance

    def _parse_bool(self, value: str) -> bool:
        return value.lower() in ("true", "1", "yes") if value else False

    def refresh_from_db(self, db: Session) -> None:
        from app.repositories import system_setting_repository
        
        info_setting = system_setting_repository.get_by_key(db, "log_info_enabled")
        if info_setting:
            self._cache["log_info_enabled"] = self._parse_bool(info_setting.value)
        
        request_setting = system_setting_repository.get_by_key(db, "log_request_enabled")
        if request_setting:
            self._cache["log_request_enabled"] = self._parse_bool(request_setting.value)
        
        self._initialized = True

    def get_bool(self, key: str, default_value: bool = True) -> bool:
        return self._cache.get(key, default_value)

    def set_bool(self, key: str, value: bool) -> None:
        self._cache[key] = value

    @property
    def is_log_info_enabled(self) -> bool:
        return self.get_bool("log_info_enabled", DEFAULT_LOG_INFO_ENABLED)

    @property
    def is_log_request_enabled(self) -> bool:
        return self.get_bool("log_request_enabled", DEFAULT_LOG_REQUEST_ENABLED)


setting_manager = SettingManager()


def refresh_settings(db: Session) -> None:
    setting_manager.refresh_from_db(db)


def is_log_info_enabled() -> bool:
    return setting_manager.is_log_info_enabled


def is_log_request_enabled() -> bool:
    return setting_manager.is_log_request_enabled
