from typing import Optional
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


@router.get("/order-distribution")
@limiter.limit("20/minute")
def get_order_distribution(
    request: Request,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    data = stats_service.get_order_status_distribution(db)
    
    return success_response(
        data=data,
        message="获取订单状态分布成功"
    )


@router.get("/data-comparison")
@limiter.limit("20/minute")
def get_data_comparison(
    request: Request,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    data = stats_service.get_data_comparison(db)
    
    return success_response(
        data=data,
        message="获取数据对比成功"
    )


@router.get("/daily-trend")
@limiter.limit("20/minute")
def get_daily_trend(
    request: Request,
    days: int = Query(7, ge=1, le=30),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    data = stats_service.get_daily_trend(db, days=days)
    
    return success_response(
        data=data,
        message="获取每日趋势成功"
    )


@router.get("/monthly-trend")
@limiter.limit("20/minute")
def get_monthly_trend(
    request: Request,
    months: int = Query(6, ge=1, le=12),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    data = stats_service.get_monthly_trend(db, months=months)
    
    return success_response(
        data=data,
        message="获取月度趋势成功"
    )


@router.get("/dashboard")
@limiter.limit("20/minute")
def get_dashboard_stats(
    request: Request,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    data = stats_service.get_dashboard_stats(db)
    
    return success_response(
        data=data,
        message="获取仪表盘统计成功"
    )
