from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.system_setting import SystemSetting
from app.repositories import system_setting_repository


DEFAULT_SETTINGS: Dict[str, Dict[str, Any]] = {
    "log_info_enabled": {
        "value": "false",
        "description": "是否开启 info.log 日志记录"
    },
    "log_request_enabled": {
        "value": "false",
        "description": "是否开启 request.log 请求日志记录"
    }
}


class SystemSettingService:
    def init_default_settings(self, db: Session):
        for key, default_data in DEFAULT_SETTINGS.items():
            existing = system_setting_repository.get_by_key(db, key)
            if not existing:
                system_setting_repository.set_value(
                    db,
                    key=key,
                    value=default_data["value"],
                    description=default_data["description"]
                )

    def get_all_settings(self, db: Session) -> List[SystemSetting]:
        self.init_default_settings(db)
        return system_setting_repository.get_all_settings(db)

    def get_setting(self, db: Session, key: str) -> Optional[SystemSetting]:
        self.init_default_settings(db)
        return system_setting_repository.get_by_key(db, key)

    def get_value(self, db: Session, key: str, default_value: str = "") -> str:
        self.init_default_settings(db)
        return system_setting_repository.get_value(db, key, default_value)

    def get_bool(self, db: Session, key: str, default_value: bool = True) -> bool:
        self.init_default_settings(db)
        return system_setting_repository.get_bool(db, key, default_value)

    def update_setting(self, db: Session, key: str, value: str, description: str = "") -> SystemSetting:
        self.init_default_settings(db)
        return system_setting_repository.set_value(db, key, value, description)

    def is_log_info_enabled(self, db: Session) -> bool:
        return self.get_bool(db, "log_info_enabled", True)

    def is_log_request_enabled(self, db: Session) -> bool:
        return self.get_bool(db, "log_request_enabled", True)


system_setting_service = SystemSettingService()
