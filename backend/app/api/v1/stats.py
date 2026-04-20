from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    get_current_active_admin,
    limiter
)
from app.services import stats_service


router = APIRouter(prefix="/stats", tags=["数据统计"])


@router.get("")
@router.get("/")
@limiter.limit("20/minute")
def get_stats(
    request: Request,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    stats = stats_service.get_basic_stats(db)
    
    return success_response(
        data=stats,
        message="获取统计数据成功"
    )


@router.get("/summary")
@limiter.limit("20/minute")
def get_summary(
    request: Request,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    summary = stats_service.get_summary_stats(db)
    
    return success_response(
        data=summary,
        message="获取统计汇总成功"
    )
