from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Request, Cookie
from sqlalchemy.orm import Session
import uuid

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    get_current_active_admin,
    get_optional_current_user,
    limiter
)
from app.services import video_service
from app.schemas.video import (
    VideoCreate, VideoUpdate, VideoReview,
    VideoResponse, VideoPublic,
    VideoCommentCreate, VideoCommentResponse
)

router = APIRouter(prefix="/videos", tags=["视频"])


def get_or_create_session_id(session_id: Optional[str] = Cookie(None)) -> str:
    if not session_id:
        return str(uuid.uuid4())
    return session_id


@router.get("")
@router.get("/")
@limiter.limit("30/minute")
def get_approved_videos(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, min_length=1),
    sort_by: Optional[str] = Query("heat", description="排序方式: heat(热度), views(观看数), likes(点赞数), time(时间)"),
    user_id: Optional[int] = Query(None, ge=1, description="按用户ID筛选视频"),
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    sort_map = {
        "heat": "heat",
        "views": "views",
        "likes": "likes",
        "time": "time"
    }
    sort_param = sort_map.get(sort_by, "heat")
    
    videos, total = video_service.get_approved_videos(
        db,
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_param,
        user_id=user_id
    )
    
    video_list = []
    for video in videos:
        video_data = VideoPublic.model_validate(video)
        video_data.is_liked = video_service.check_is_liked(
            db, video.id, current_user.id if current_user else None
        )
        video_list.append(video_data)
    
    return pagination_response(
        data=video_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/my")
@limiter.limit("30/minute")
def get_my_videos(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    videos, total = video_service.get_user_videos(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status
    )
    
    video_list = []
    for video in videos:
        video_data = VideoResponse.model_validate(video)
        video_data.is_liked = video_service.check_is_liked(db, video.id, current_user.id)
        video_list.append(video_data)
    
    return pagination_response(
        data=video_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/review")
@limiter.limit("30/minute")
def get_videos_for_review(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    videos, total = video_service.get_videos_for_review(
        db,
        skip=skip,
        limit=limit,
        status=status
    )
    
    video_list = [VideoResponse.model_validate(v) for v in videos]
    
    return pagination_response(
        data=video_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/{video_id}")
@limiter.limit("30/minute")
def get_video_detail(
    request: Request,
    video_id: int,
    current_user: Optional[User] = Depends(get_optional_current_user),
    session_id: str = Depends(get_or_create_session_id),
    db: Session = Depends(get_db)
):
    video = video_service.get_by_id(db, video_id)
    
    if video.status != "approved" and current_user:
        if current_user.id != video.user_id and not current_user.is_admin:
            from app.core.exceptions import ForbiddenException
            raise ForbiddenException("该视频尚未通过审核")
    
    user_id = current_user.id if current_user else None
    video_service.increment_views(db, video_id, user_id=user_id, session_id=session_id)
    
    video_data = VideoPublic.model_validate(video)
    video_data.is_liked = video_service.check_is_liked(
        db, video_id, current_user.id if current_user else None
    )
    
    return success_response(
        data=video_data,
        message="获取视频详情成功"
    )


@router.post("/{video_id}/like")
@limiter.limit("30/minute")
def like_video(
    request: Request,
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = video_service.like(db, video_id, current_user.id)
    
    return success_response(
        data=result,
        message="点赞成功"
    )


@router.delete("/{video_id}/like")
@limiter.limit("30/minute")
def unlike_video(
    request: Request,
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = video_service.unlike(db, video_id, current_user.id)
    
    return success_response(
        data=result,
        message="取消点赞成功"
    )


@router.put("/{video_id}")
@limiter.limit("20/minute")
def update_video(
    request: Request,
    video_id: int,
    video_data: VideoUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    video = video_service.update_video(db, video_id, video_data, current_user)
    
    return success_response(
        data=VideoResponse.model_validate(video),
        message="更新视频成功"
    )


@router.delete("/{video_id}", status_code=204)
@limiter.limit("20/minute")
def delete_video(
    request: Request,
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    video_service.delete_video(db, video_id, current_user)
    
    return success_response(
        message="删除视频成功",
        status_code=204
    )


@router.post("/{video_id}/approve")
@limiter.limit("20/minute")
def approve_video(
    request: Request,
    video_id: int,
    review_data: Optional[VideoReview] = None,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    review_comment = review_data.review_comment if review_data else None
    
    video = video_service.approve_video(
        db,
        video_id=video_id,
        admin_id=current_user.id,
        review_comment=review_comment
    )
    
    return success_response(
        data=VideoResponse.model_validate(video),
        message="视频审核通过"
    )


@router.post("/{video_id}/reject")
@limiter.limit("20/minute")
def reject_video(
    request: Request,
    video_id: int,
    review_data: Optional[VideoReview] = None,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    review_comment = review_data.review_comment if review_data else None
    
    video = video_service.reject_video(
        db,
        video_id=video_id,
        admin_id=current_user.id,
        review_comment=review_comment
    )
    
    return success_response(
        data=VideoResponse.model_validate(video),
        message="视频审核拒绝"
    )


@router.get("/{video_id}/comments")
@limiter.limit("30/minute")
def get_video_comments(
    request: Request,
    video_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    comments, total = video_service.get_comments(
        db,
        video_id=video_id,
        skip=skip,
        limit=limit
    )
    return pagination_response(
        data=[VideoCommentResponse.model_validate(c) for c in comments],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.post("/{video_id}/comments", status_code=201)
@limiter.limit("20/minute")
def create_video_comment(
    request: Request,
    video_id: int,
    comment_data: VideoCommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    comment = video_service.create_comment(
        db,
        video_id=video_id,
        user_id=current_user.id,
        content=comment_data.content,
        parent_id=comment_data.parent_id,
        reply_to_user_id=comment_data.reply_to_user_id
    )
    
    return success_response(
        data=comment,
        message="评论成功",
        status_code=201
    )


@router.delete("/comments/{comment_id}", status_code=204)
@limiter.limit("20/minute")
def delete_video_comment(
    request: Request,
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    video_service.delete_comment(
        db,
        comment_id=comment_id,
        user_id=current_user.id,
        is_admin=current_user.is_admin
    )
    
    return success_response(
        message="删除评论成功",
        status_code=204
    )


@router.post("/comments/{comment_id}/like")
@limiter.limit("30/minute")
def like_video_comment(
    request: Request,
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = video_service.toggle_comment_like(db, comment_id, current_user.id)
    
    return success_response(
        data=result,
        message="操作成功"
    )


@router.post("/comments/{comment_id}/dislike")
@limiter.limit("30/minute")
def dislike_video_comment(
    request: Request,
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = video_service.toggle_comment_dislike(db, comment_id, current_user.id)
    
    return success_response(
        data=result,
        message="操作成功"
    )


@router.get("/comments/all")
@limiter.limit("30/minute")
def get_all_video_comments(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    video_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    comments, total = video_service.get_all_comments(
        db,
        skip=skip,
        limit=limit,
        video_id=video_id
    )
    
    comment_list = []
    for comment in comments:
        comment_data = {
            "id": comment.id,
            "video_id": comment.video_id,
            "user_id": comment.user_id,
            "parent_id": comment.parent_id,
            "reply_to_user_id": comment.reply_to_user_id,
            "content": comment.content,
            "likes_count": comment.likes_count,
            "dislikes_count": comment.dislikes_count,
            "created_at": comment.created_at,
            "user": {
                "id": comment.user.id,
                "username": comment.user.username,
                "nickname": comment.user.nickname,
                "avatar_url": comment.user.avatar_url
            } if comment.user else None,
            "reply_to_user": {
                "id": comment.reply_to_user.id,
                "username": comment.reply_to_user.username,
                "nickname": comment.reply_to_user.nickname,
                "avatar_url": comment.reply_to_user.avatar_url
            } if comment.reply_to_user else None,
            "video": {
                "id": comment.video.id,
                "title": comment.video.title,
                "thumbnail_url": comment.video.thumbnail_url
            } if comment.video else None
        }
        comment_list.append(comment_data)
    
    return pagination_response(
        data=comment_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )
