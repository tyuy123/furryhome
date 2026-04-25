from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, Request, Body
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    get_current_active_admin,
    limiter
)
from app.services import system_setting_service
from app.core.setting_manager import setting_manager


router = APIRouter(prefix="/settings", tags=["系统设置"])


class SettingUpdateRequest(BaseModel):
    key: str
    value: str


@router.get("")
@router.get("/")
@limiter.limit("20/minute")
def get_settings(
    request: Request,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    system_setting_service.init_default_settings(db)
    setting_manager.refresh_from_db(db)
    
    settings = system_setting_service.get_all_settings(db)
    
    result = {}
    for setting in settings:
        result[setting.key] = {
            "value": setting.value,
            "description": setting.description or ""
        }
    
    return success_response(
        data=result,
        message="获取系统设置成功"
    )


@router.get("/{key}")
@limiter.limit("20/minute")
def get_setting(
    key: str,
    request: Request,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    system_setting_service.init_default_settings(db)
    setting = system_setting_service.get_setting(db, key)
    
    if setting:
        return success_response(
            data={
                "key": setting.key,
                "value": setting.value,
                "description": setting.description or ""
            },
            message="获取设置成功"
        )
    else:
        return success_response(
            data={"key": key, "value": "", "description": ""},
            message="设置不存在，使用默认值"
        )


@router.post("")
@router.post("/")
@limiter.limit("10/minute")
def update_setting(
    request: Request,
    setting_data: SettingUpdateRequest,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    system_setting_service.init_default_settings(db)
    setting = system_setting_service.update_setting(
        db,
        key=setting_data.key,
        value=setting_data.value
    )
    
    setting_manager.refresh_from_db(db)
    
    return success_response(
        data={
            "key": setting.key,
            "value": setting.value,
            "description": setting.description or ""
        },
        message="更新设置成功"
    )


@router.post("/batch")
@limiter.limit("10/minute")
def update_settings_batch(
    request: Request,
    settings_data: Dict[str, str],
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    system_setting_service.init_default_settings(db)
    
    results = {}
    for key, value in settings_data.items():
        setting = system_setting_service.update_setting(db, key=key, value=value)
        results[key] = {
            "value": setting.value,
            "description": setting.description or ""
        }
    
    setting_manager.refresh_from_db(db)
    
    return success_response(
        data=results,
        message="批量更新设置成功"
    )
