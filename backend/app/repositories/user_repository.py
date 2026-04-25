from typing import Optional, List, Dict, Any, Union, Tuple
from datetime import datetime
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, or_

from app.models.user import User
from app.models.user_follow import UserFollow
from app.models.pet import Pet, PetComment
from app.models.video import PetVideo, VideoComment
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User, None, None]):
    def __init__(self):
        super().__init__(User)

    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username).first()

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def get_by_phone(self, db: Session, phone: str) -> Optional[User]:
        return db.query(User).filter(User.phone == phone).first()

    def get_by_username_or_email(
        self,
        db: Session,
        username: str,
        email: str
    ) -> Optional[User]:
        return db.query(User).filter(
            or_(User.username == username, User.email == email)
        ).first()

    def search_users(
        self,
        db: Session,
        keyword: Optional[str] = None,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[User]:
        query = db.query(User)
        
        if keyword:
            query = query.filter(
                or_(
                    User.username.contains(keyword),
                    User.email.contains(keyword),
                    User.nickname.contains(keyword)
                )
            )
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        return query.order_by(desc(User.created_at)).offset(skip).limit(limit).all()

    def count_users(
        self,
        db: Session,
        keyword: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> int:
        query = db.query(User)
        
        if keyword:
            query = query.filter(
                or_(
                    User.username.contains(keyword),
                    User.email.contains(keyword),
                    User.nickname.contains(keyword)
                )
            )
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        return query.count()

    def follow_user(
        self,
        db: Session,
        follower_id: int,
        following_id: int
    ) -> bool:
        if follower_id == following_id:
            return False
        
        existing = db.query(UserFollow).filter(
            UserFollow.follower_id == follower_id,
            UserFollow.following_id == following_id
        ).first()
        
        if existing:
            return False
        
        follow = UserFollow(
            follower_id=follower_id,
            following_id=following_id
        )
        db.add(follow)
        
        follower = db.query(User).filter(User.id == follower_id).first()
        following = db.query(User).filter(User.id == following_id).first()
        
        if follower:
            follower.following_count = (follower.following_count or 0) + 1
        if following:
            following.follower_count = (following.follower_count or 0) + 1
        
        db.commit()
        return True

    def unfollow_user(
        self,
        db: Session,
        follower_id: int,
        following_id: int
    ) -> bool:
        follow = db.query(UserFollow).filter(
            UserFollow.follower_id == follower_id,
            UserFollow.following_id == following_id
        ).first()
        
        if not follow:
            return False
        
        db.delete(follow)
        
        follower = db.query(User).filter(User.id == follower_id).first()
        following = db.query(User).filter(User.id == following_id).first()
        
        if follower:
            follower.following_count = max(0, (follower.following_count or 0) - 1)
        if following:
            following.follower_count = max(0, (following.follower_count or 0) - 1)
        
        db.commit()
        return True

    def is_following(
        self,
        db: Session,
        follower_id: int,
        following_id: int
    ) -> bool:
        follow = db.query(UserFollow).filter(
            UserFollow.follower_id == follower_id,
            UserFollow.following_id == following_id
        ).first()
        return follow is not None

    def get_following_list(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[User], int]:
        query = db.query(User).join(
            UserFollow, UserFollow.following_id == User.id
        ).filter(
            UserFollow.follower_id == user_id
        )
        
        total = query.count()
        users = query.order_by(desc(UserFollow.created_at)).offset(skip).limit(limit).all()
        
        return users, total

    def get_follower_list(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[User], int]:
        query = db.query(User).join(
            UserFollow, UserFollow.follower_id == User.id
        ).filter(
            UserFollow.following_id == user_id
        )
        
        total = query.count()
        users = query.order_by(desc(UserFollow.created_at)).offset(skip).limit(limit).all()
        
        return users, total

    def get_user_activities(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        activities = []
        
        pets = db.query(Pet).filter(
            Pet.owner_id == user_id
        ).order_by(desc(Pet.created_at)).offset(skip).limit(limit // 3).all()
        
        for pet in pets:
            activities.append({
                "id": pet.id,
                "type": "pet",
                "title": pet.name,
                "image_url": pet.image_url,
                "description": pet.description,
                "likes_count": pet.likes_count,
                "comments_count": pet.comments_count,
                "created_at": pet.created_at
            })
        
        videos = db.query(PetVideo).filter(
            PetVideo.user_id == user_id,
            PetVideo.status == "approved"
        ).order_by(desc(PetVideo.created_at)).offset(skip).limit(limit // 3).all()
        
        for video in videos:
            activities.append({
                "id": video.id,
                "type": "video",
                "title": video.title,
                "image_url": video.thumbnail_url,
                "description": video.description,
                "likes_count": video.likes_count,
                "comments_count": video.comments_count,
                "views_count": video.views_count,
                "created_at": video.created_at
            })
        
        pet_comments = db.query(PetComment).filter(
            PetComment.user_id == user_id,
            PetComment.parent_id.is_(None)
        ).order_by(desc(PetComment.created_at)).offset(skip).limit(limit // 3).all()
        
        for comment in pet_comments:
            activities.append({
                "id": comment.id,
                "type": "pet_comment",
                "title": "评论了宠物",
                "content": comment.content,
                "pet_id": comment.pet_id,
                "likes_count": comment.likes_count,
                "created_at": comment.created_at
            })
        
        activities.sort(key=lambda x: x["created_at"], reverse=True)
        return activities[:limit]

    def get_following_activities(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        following_ids = db.query(UserFollow.following_id).filter(
            UserFollow.follower_id == user_id
        ).all()
        
        following_ids = [fid[0] for fid in following_ids]
        
        if not following_ids:
            return []
        
        activities = []
        
        pets = db.query(Pet).filter(
            Pet.owner_id.in_(following_ids)
        ).options(joinedload(Pet.owner)).order_by(desc(Pet.created_at)).offset(skip).limit(limit // 2).all()
        
        for pet in pets:
            activities.append({
                "id": pet.id,
                "type": "pet",
                "title": pet.name,
                "image_url": pet.image_url,
                "description": pet.description,
                "likes_count": pet.likes_count,
                "comments_count": pet.comments_count,
                "created_at": pet.created_at,
                "user": {
                    "id": pet.owner.id,
                    "username": pet.owner.username,
                    "nickname": pet.owner.nickname,
                    "avatar_url": pet.owner.avatar_url
                }
            })
        
        videos = db.query(PetVideo).filter(
            PetVideo.user_id.in_(following_ids),
            PetVideo.status == "approved"
        ).options(joinedload(PetVideo.user)).order_by(desc(PetVideo.created_at)).offset(skip).limit(limit // 2).all()
        
        for video in videos:
            activities.append({
                "id": video.id,
                "type": "video",
                "title": video.title,
                "image_url": video.thumbnail_url,
                "description": video.description,
                "likes_count": video.likes_count,
                "comments_count": video.comments_count,
                "views_count": video.views_count,
                "created_at": video.created_at,
                "user": {
                    "id": video.user.id,
                    "username": video.user.username,
                    "nickname": video.user.nickname,
                    "avatar_url": video.user.avatar_url
                }
            })
        
        activities.sort(key=lambda x: x["created_at"], reverse=True)
        return activities[:limit]

    def get_user_public_info(
        self,
        db: Session,
        user_id: int,
        current_user_id: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return None
        
        is_following = False
        if current_user_id and current_user_id != user_id:
            is_following = self.is_following(db, current_user_id, user_id)
        
        pet_count = db.query(Pet).filter(Pet.owner_id == user_id).count()
        video_count = db.query(PetVideo).filter(
            PetVideo.user_id == user_id,
            PetVideo.status == "approved"
        ).count()
        
        return {
            "id": user.id,
            "username": user.username,
            "nickname": user.nickname,
            "avatar_url": user.avatar_url,
            "background_url": user.background_url,
            "bio": user.bio,
            "tagline": user.tagline,
            "city": user.city,
            "province": user.province,
            "following_count": user.following_count or 0,
            "follower_count": user.follower_count or 0,
            "pet_count": pet_count,
            "video_count": video_count,
            "is_following": is_following,
            "is_self": current_user_id == user_id,
            "created_at": user.created_at
        }


user_repository = UserRepository()
