from typing import Optional, List, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from app.models.video import PetVideo, VideoLike, VideoStatus, VideoView, VideoComment
from app.repositories.base import BaseRepository


LIKE_HEAT_BONUS = 10
VIEW_HEAT_BONUS = 1


class VideoRepository(BaseRepository[PetVideo, None, None]):
    def __init__(self):
        super().__init__(PetVideo)

    def get_approved_videos(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        user_id: Optional[int] = None
    ) -> Tuple[List[PetVideo], int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(PetVideo).options(
            joinedload(PetVideo.user)
        ).filter(PetVideo.status == VideoStatus.APPROVED.value)
        
        if user_id is not None:
            query = query.filter(PetVideo.user_id == user_id)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    PetVideo.title.ilike(search_term),
                    PetVideo.description.ilike(search_term)
                )
            )
        
        total = query.count()
        
        if sort_by == "heat":
            videos = query.order_by(
                desc(PetVideo.heat_score),
                desc(PetVideo.created_at)
            ).offset(skip).limit(limit).all()
        elif sort_by == "views":
            videos = query.order_by(
                desc(PetVideo.views_count),
                desc(PetVideo.created_at)
            ).offset(skip).limit(limit).all()
        elif sort_by == "likes":
            videos = query.order_by(
                desc(PetVideo.likes_count),
                desc(PetVideo.created_at)
            ).offset(skip).limit(limit).all()
        else:
            videos = query.order_by(
                desc(PetVideo.heat_score),
                desc(PetVideo.created_at)
            ).offset(skip).limit(limit).all()
        
        return videos, total

    def get_user_videos(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None
    ) -> Tuple[List[PetVideo], int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(PetVideo).options(
            joinedload(PetVideo.user)
        ).filter(PetVideo.user_id == user_id)
        
        if status:
            query = query.filter(PetVideo.status == status)
        
        total = query.count()
        videos = query.order_by(desc(PetVideo.created_at)).offset(skip).limit(limit).all()
        
        return videos, total

    def get_videos_for_review(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None
    ) -> Tuple[List[PetVideo], int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(PetVideo).options(
            joinedload(PetVideo.user)
        )
        
        if status:
            query = query.filter(PetVideo.status == status)
        
        total = query.count()
        videos = query.order_by(desc(PetVideo.created_at)).offset(skip).limit(limit).all()
        
        return videos, total

    def get_video_with_user(self, db: Session, video_id: int) -> Optional[PetVideo]:
        from sqlalchemy.orm import joinedload
        return db.query(PetVideo).options(
            joinedload(PetVideo.user)
        ).filter(PetVideo.id == video_id).first()

    def update_status(
        self,
        db: Session,
        video_id: int,
        status: str,
        review_by: int,
        review_comment: Optional[str] = None
    ) -> Optional[PetVideo]:
        video = db.query(PetVideo).filter(PetVideo.id == video_id).first()
        if not video:
            return None
        
        video.status = status
        video.review_by = review_by
        video.reviewed_at = datetime.utcnow()
        if review_comment:
            video.review_comment = review_comment
        
        db.commit()
        db.refresh(video)
        return video

    def check_has_viewed(
        self,
        db: Session,
        video_id: int,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> bool:
        query = db.query(VideoView).filter(VideoView.video_id == video_id)
        
        if user_id:
            query = query.filter(VideoView.user_id == user_id)
        elif session_id:
            query = query.filter(
                VideoView.user_id.is_(None),
                VideoView.session_id == session_id
            )
        else:
            return False
        
        return query.first() is not None

    def record_view(
        self,
        db: Session,
        video_id: int,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> Tuple[int, int]:
        video = db.query(PetVideo).filter(PetVideo.id == video_id).first()
        if not video:
            return 0, 0
        
        video_view = VideoView(
            video_id=video_id,
            user_id=user_id,
            session_id=session_id
        )
        db.add(video_view)
        
        video.views_count += 1
        video.heat_score += VIEW_HEAT_BONUS
        
        db.commit()
        db.refresh(video)
        
        return video.views_count, video.heat_score

    def increment_views(
        self,
        db: Session,
        video_id: int,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> Tuple[int, int]:
        if self.check_has_viewed(db, video_id, user_id, session_id):
            video = db.query(PetVideo).filter(PetVideo.id == video_id).first()
            if video:
                return video.views_count, video.heat_score
            return 0, 0
        
        return self.record_view(db, video_id, user_id, session_id)

    def toggle_like(
        self,
        db: Session,
        video_id: int,
        user_id: int
    ) -> Tuple[bool, int, int]:
        video = db.query(PetVideo).filter(PetVideo.id == video_id).first()
        if not video:
            raise ValueError("视频不存在")
        
        existing_like = db.query(VideoLike).filter(
            VideoLike.video_id == video_id,
            VideoLike.user_id == user_id
        ).first()
        
        if existing_like:
            db.delete(existing_like)
            video.likes_count = max(0, video.likes_count - 1)
            video.heat_score = max(0, video.heat_score - LIKE_HEAT_BONUS)
            liked = False
        else:
            new_like = VideoLike(video_id=video_id, user_id=user_id)
            db.add(new_like)
            video.likes_count += 1
            video.heat_score += LIKE_HEAT_BONUS
            liked = True
        
        db.commit()
        db.refresh(video)
        
        return liked, video.likes_count, video.heat_score

    def check_is_liked(
        self,
        db: Session,
        video_id: int,
        user_id: Optional[int]
    ) -> bool:
        if not user_id:
            return False
        
        existing_like = db.query(VideoLike).filter(
            VideoLike.video_id == video_id,
            VideoLike.user_id == user_id
        ).first()
        
        return existing_like is not None

    def init_heat_score(self, db: Session, video_id: int) -> int:
        video = db.query(PetVideo).filter(PetVideo.id == video_id).first()
        if not video:
            return 0
        
        video.heat_score = (
            video.views_count * VIEW_HEAT_BONUS +
            video.likes_count * LIKE_HEAT_BONUS
        )
        db.commit()
        db.refresh(video)
        
        return video.heat_score

    def get_comments(
        self,
        db: Session,
        video_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[VideoComment], int]:
        from sqlalchemy.orm import joinedload
        from app.models.user import User
        
        query = db.query(VideoComment).options(
            joinedload(VideoComment.user)
        ).filter(
            VideoComment.video_id == video_id,
            VideoComment.parent_id.is_(None)
        )
        
        total = query.count()
        comments = query.order_by(desc(VideoComment.created_at)).offset(skip).limit(limit).all()
        
        all_comments = db.query(VideoComment).options(
            joinedload(VideoComment.user)
        ).filter(
            VideoComment.video_id == video_id
        ).all()
        
        parent_comments_dict = {c.id: c for c in comments}
        for comment in comments:
            comment.replies = []
        
        for comment in all_comments:
            if comment.parent_id and comment.parent_id in parent_comments_dict:
                parent_comments_dict[comment.parent_id].replies.append(comment)
        
        user_ids = set()
        for comment in all_comments:
            if comment.reply_to_user_id:
                user_ids.add(comment.reply_to_user_id)
        
        users_dict = {}
        if user_ids:
            users = db.query(User).filter(User.id.in_(user_ids)).all()
            users_dict = {u.id: u for u in users}
        
        for comment in all_comments:
            if comment.reply_to_user_id and comment.reply_to_user_id in users_dict:
                comment.reply_to_user = users_dict[comment.reply_to_user_id]
            else:
                comment.reply_to_user = None
        
        for comment in comments:
            if comment.replies:
                comment.replies.sort(key=lambda x: x.created_at)
        
        return comments, total

    def create_comment(
        self,
        db: Session,
        video_id: int,
        user_id: int,
        content: str,
        parent_id: Optional[int] = None,
        reply_to_user_id: Optional[int] = None
    ) -> VideoComment:
        from sqlalchemy.orm import joinedload
        from app.models.user import User
        
        video = db.query(PetVideo).filter(PetVideo.id == video_id).first()
        if not video:
            raise ValueError("视频不存在")
        
        if parent_id:
            parent_comment = db.query(VideoComment).filter(
                VideoComment.id == parent_id
            ).first()
            if not parent_comment:
                raise ValueError("父评论不存在")
            if parent_comment.video_id != video_id:
                raise ValueError("父评论不属于该视频")
        
        new_comment = VideoComment(
            video_id=video_id,
            user_id=user_id,
            parent_id=parent_id,
            reply_to_user_id=reply_to_user_id,
            content=content
        )
        
        db.add(new_comment)
        video.comments_count += 1
        db.commit()
        db.refresh(new_comment)
        
        comment_with_user = db.query(VideoComment).options(
            joinedload(VideoComment.user)
        ).filter(VideoComment.id == new_comment.id).first()
        
        if comment_with_user.reply_to_user_id:
            reply_to_user = db.query(User).filter(
                User.id == comment_with_user.reply_to_user_id
            ).first()
            comment_with_user.reply_to_user = reply_to_user
        else:
            comment_with_user.reply_to_user = None
        
        return comment_with_user

    def delete_comment(
        self,
        db: Session,
        comment_id: int,
        user_id: int,
        is_admin: bool = False
    ) -> bool:
        comment = db.query(VideoComment).filter(VideoComment.id == comment_id).first()
        if not comment:
            raise ValueError("评论不存在")
        
        if comment.user_id != user_id and not is_admin:
            raise ValueError("权限不足")
        
        video = db.query(PetVideo).filter(PetVideo.id == comment.video_id).first()
        if video:
            video.comments_count = max(0, video.comments_count - 1)
        
        db.delete(comment)
        db.commit()
        return True

    def toggle_comment_like(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> dict:
        from app.models.video import VideoCommentLike
        
        comment = db.query(VideoComment).filter(VideoComment.id == comment_id).first()
        if not comment:
            raise ValueError("评论不存在")
        
        existing_like = db.query(VideoCommentLike).filter(
            VideoCommentLike.comment_id == comment_id,
            VideoCommentLike.user_id == user_id
        ).first()
        
        if existing_like:
            if existing_like.is_like == 1:
                db.delete(existing_like)
                comment.likes_count = max(0, comment.likes_count - 1)
                is_liked = False
            else:
                existing_like.is_like = 1
                comment.dislikes_count = max(0, comment.dislikes_count - 1)
                comment.likes_count = comment.likes_count + 1
                is_liked = True
        else:
            new_like = VideoCommentLike(
                comment_id=comment_id,
                user_id=user_id,
                is_like=1
            )
            db.add(new_like)
            comment.likes_count = comment.likes_count + 1
            is_liked = True
        
        db.commit()
        db.refresh(comment)
        
        return {
            "is_liked": is_liked,
            "is_disliked": False,
            "likes_count": comment.likes_count,
            "dislikes_count": comment.dislikes_count
        }

    def toggle_comment_dislike(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> dict:
        from app.models.video import VideoCommentLike
        
        comment = db.query(VideoComment).filter(VideoComment.id == comment_id).first()
        if not comment:
            raise ValueError("评论不存在")
        
        existing_like = db.query(VideoCommentLike).filter(
            VideoCommentLike.comment_id == comment_id,
            VideoCommentLike.user_id == user_id
        ).first()
        
        if existing_like:
            if existing_like.is_like == 0:
                db.delete(existing_like)
                comment.dislikes_count = max(0, comment.dislikes_count - 1)
                is_disliked = False
            else:
                existing_like.is_like = 0
                comment.likes_count = max(0, comment.likes_count - 1)
                comment.dislikes_count = comment.dislikes_count + 1
                is_disliked = True
        else:
            new_like = VideoCommentLike(
                comment_id=comment_id,
                user_id=user_id,
                is_like=0
            )
            db.add(new_like)
            comment.dislikes_count = comment.dislikes_count + 1
            is_disliked = True
        
        db.commit()
        db.refresh(comment)
        
        return {
            "is_liked": False,
            "is_disliked": is_disliked,
            "likes_count": comment.likes_count,
            "dislikes_count": comment.dislikes_count
        }

    def get_comment_like_status(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> dict:
        from app.models.video import VideoCommentLike
        
        like = db.query(VideoCommentLike).filter(
            VideoCommentLike.comment_id == comment_id,
            VideoCommentLike.user_id == user_id
        ).first()
        
        return {
            "is_liked": like.is_like == 1 if like else False,
            "is_disliked": like.is_like == 0 if like else False
        }

    def get_all_comments(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        video_id: Optional[int] = None
    ) -> Tuple[List[VideoComment], int]:
        from sqlalchemy.orm import joinedload
        from app.models.video import PetVideo
        
        query = db.query(VideoComment).options(
            joinedload(VideoComment.user),
            joinedload(VideoComment.reply_to_user)
        )
        
        if video_id:
            query = query.filter(VideoComment.video_id == video_id)
        
        total = query.count()
        comments = query.order_by(desc(VideoComment.created_at)).offset(skip).limit(limit).all()
        
        video_ids = {c.video_id for c in comments}
        videos_dict = {}
        if video_ids:
            videos = db.query(PetVideo).filter(PetVideo.id.in_(video_ids)).all()
            videos_dict = {v.id: v for v in videos}
        
        for comment in comments:
            comment.video = videos_dict.get(comment.video_id)
        
        return comments, total


video_repository = VideoRepository()
