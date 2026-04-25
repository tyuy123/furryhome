from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.video import PetVideo, VideoStatus
from app.models.user import User
from app.repositories import video_repository
from app.schemas.video import VideoCreate, VideoUpdate, VideoReview
from app.core.exceptions import (
    NotFoundException,
    ForbiddenException,
    BadRequestException
)


class VideoService:
    def get_by_id(self, db: Session, video_id: int) -> Optional[PetVideo]:
        video = video_repository.get_video_with_user(db, video_id)
        if not video:
            raise NotFoundException("视频不存在")
        return video

    def get_approved_videos(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        user_id: Optional[int] = None
    ) -> Tuple[List[PetVideo], int]:
        return video_repository.get_approved_videos(
            db,
            skip=skip,
            limit=limit,
            search=search,
            sort_by=sort_by,
            user_id=user_id
        )

    def get_user_videos(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None
    ) -> Tuple[List[PetVideo], int]:
        return video_repository.get_user_videos(
            db,
            user_id=user_id,
            skip=skip,
            limit=limit,
            status=status
        )

    def get_videos_for_review(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None
    ) -> Tuple[List[PetVideo], int]:
        return video_repository.get_videos_for_review(
            db,
            skip=skip,
            limit=limit,
            status=status
        )

    def create_video(
        self,
        db: Session,
        video_data: VideoCreate,
        user_id: int
    ) -> PetVideo:
        video = PetVideo(
            title=video_data.title,
            description=video_data.description,
            video_url=video_data.video_url,
            thumbnail_url=video_data.thumbnail_url,
            user_id=user_id,
            pet_id=video_data.pet_id,
            status=VideoStatus.PENDING.value,
            likes_count=0,
            views_count=0,
            heat_score=0,
            duration=video_data.duration,
            file_size=video_data.file_size
        )
        
        db.add(video)
        db.commit()
        db.refresh(video)
        
        return video

    def update_video(
        self,
        db: Session,
        video_id: int,
        video_data: VideoUpdate,
        current_user: User
    ) -> PetVideo:
        video = self.get_by_id(db, video_id)
        
        if video.user_id != current_user.id and not current_user.is_admin:
            raise ForbiddenException("权限不足")
        
        if video.status != VideoStatus.PENDING.value:
            raise BadRequestException("只能编辑待审核的视频")
        
        update_data = video_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(video, key, value)
        
        db.commit()
        db.refresh(video)
        
        return video

    def delete_video(
        self,
        db: Session,
        video_id: int,
        current_user: User
    ) -> None:
        video = self.get_by_id(db, video_id)
        
        if video.user_id != current_user.id and not current_user.is_admin:
            raise ForbiddenException("权限不足")
        
        db.delete(video)
        db.commit()

    def approve_video(
        self,
        db: Session,
        video_id: int,
        admin_id: int,
        review_comment: Optional[str] = None
    ) -> PetVideo:
        video = video_repository.update_status(
            db,
            video_id=video_id,
            status=VideoStatus.APPROVED.value,
            review_by=admin_id,
            review_comment=review_comment
        )
        
        if not video:
            raise NotFoundException("视频不存在")
        
        return video

    def reject_video(
        self,
        db: Session,
        video_id: int,
        admin_id: int,
        review_comment: Optional[str] = None
    ) -> PetVideo:
        video = video_repository.update_status(
            db,
            video_id=video_id,
            status=VideoStatus.REJECTED.value,
            review_by=admin_id,
            review_comment=review_comment
        )
        
        if not video:
            raise NotFoundException("视频不存在")
        
        return video

    def increment_views(
        self,
        db: Session,
        video_id: int,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> Tuple[int, int]:
        self.get_by_id(db, video_id)
        return video_repository.increment_views(db, video_id, user_id, session_id)

    def check_is_liked(
        self,
        db: Session,
        video_id: int,
        user_id: Optional[int]
    ) -> bool:
        return video_repository.check_is_liked(db, video_id, user_id)

    def toggle_like(
        self,
        db: Session,
        video_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        self.get_by_id(db, video_id)
        
        liked, likes_count, heat_score = video_repository.toggle_like(db, video_id, user_id)
        
        return {
            "liked": liked,
            "likes_count": likes_count,
            "heat_score": heat_score
        }

    def like(
        self,
        db: Session,
        video_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        self.get_by_id(db, video_id)
        
        if video_repository.check_is_liked(db, video_id, user_id):
            video = self.get_by_id(db, video_id)
            return {
                "liked": True,
                "likes_count": video.likes_count,
                "heat_score": video.heat_score
            }
        
        liked, likes_count, heat_score = video_repository.toggle_like(db, video_id, user_id)
        
        return {
            "liked": liked,
            "likes_count": likes_count,
            "heat_score": heat_score
        }

    def unlike(
        self,
        db: Session,
        video_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        self.get_by_id(db, video_id)
        
        if not video_repository.check_is_liked(db, video_id, user_id):
            video = self.get_by_id(db, video_id)
            return {
                "liked": False,
                "likes_count": video.likes_count,
                "heat_score": video.heat_score
            }
        
        liked, likes_count, heat_score = video_repository.toggle_like(db, video_id, user_id)
        
        return {
            "liked": liked,
            "likes_count": likes_count,
            "heat_score": heat_score
        }

    def get_comments(
        self,
        db: Session,
        video_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Any], int]:
        self.get_by_id(db, video_id)
        return video_repository.get_comments(db, video_id, skip, limit)

    def create_comment(
        self,
        db: Session,
        video_id: int,
        user_id: int,
        content: str,
        parent_id: Optional[int] = None,
        reply_to_user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        from app.models.video import VideoComment
        from sqlalchemy.orm import joinedload
        
        comment = video_repository.create_comment(
            db, 
            video_id=video_id, 
            user_id=user_id, 
            content=content,
            parent_id=parent_id,
            reply_to_user_id=reply_to_user_id
        )
        
        return {
            "id": comment.id,
            "video_id": comment.video_id,
            "user_id": comment.user_id,
            "parent_id": comment.parent_id,
            "reply_to_user_id": comment.reply_to_user_id,
            "content": comment.content,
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
            } if comment.reply_to_user else None
        }

    def delete_comment(
        self,
        db: Session,
        comment_id: int,
        user_id: int,
        is_admin: bool = False
    ) -> bool:
        return video_repository.delete_comment(db, comment_id, user_id, is_admin)

    def toggle_comment_like(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        from app.core.exceptions import NotFoundException
        try:
            return video_repository.toggle_comment_like(db, comment_id, user_id)
        except ValueError as e:
            raise NotFoundException(str(e))

    def toggle_comment_dislike(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        from app.core.exceptions import NotFoundException
        try:
            return video_repository.toggle_comment_dislike(db, comment_id, user_id)
        except ValueError as e:
            raise NotFoundException(str(e))

    def get_comment_like_status(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        return video_repository.get_comment_like_status(db, comment_id, user_id)

    def get_all_comments(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        video_id: Optional[int] = None
    ) -> Tuple[List[Any], int]:
        return video_repository.get_all_comments(
            db,
            skip=skip,
            limit=limit,
            video_id=video_id
        )


video_service = VideoService()
