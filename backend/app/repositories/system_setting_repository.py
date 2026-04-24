from typing import Optional, List
from sqlalchemy.orm import Session

from app.models.system_setting import SystemSetting
from app.repositories.base import BaseRepository


class SystemSettingRepository(BaseRepository[SystemSetting, None, None]):
    def __init__(self):
        super().__init__(SystemSetting)

    def get_by_key(self, db: Session, key: str) -> Optional[SystemSetting]:
        return db.query(SystemSetting).filter(SystemSetting.key == key).first()

    def get_all_settings(self, db: Session) -> List[SystemSetting]:
        return db.query(SystemSetting).all()

    def set_value(self, db: Session, key: str, value: str, description: str = "") -> SystemSetting:
        setting = self.get_by_key(db, key)
        if setting:
            setting.value = value
            if description:
                setting.description = description
        else:
            setting = SystemSetting(
                key=key,
                value=value,
                description=description
            )
            db.add(setting)
        db.commit()
        db.refresh(setting)
        return setting

    def get_value(self, db: Session, key: str, default_value: str = "") -> str:
        setting = self.get_by_key(db, key)
        return setting.value if setting else default_value

    def get_bool(self, db: Session, key: str, default_value: bool = True) -> bool:
        setting = self.get_by_key(db, key)
        if not setting:
            return default_value
        return setting.value.lower() in ("true", "1", "yes")


system_setting_repository = SystemSettingRepository()
