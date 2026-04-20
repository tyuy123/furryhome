from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core import success_response, get_current_active_admin
from app.services import stats_service


router = APIRouter(prefix="/stats", tags=["数据统计"])


@router.get("")
@router.get("/")
def get_stats(
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    stats = stats_service.get_basic_stats(db)
    
    return success_response(
        data=stats,
        message="获取统计数据成功"
    )


@router.get("/summary")
def get_summary(
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    summary = stats_service.get_summary_stats(db)
    
    return success_response(
        data=summary,
        message="获取统计汇总成功"
    )
