from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from app.models.pet import Pet, PetLike, PetComment, PetView
from app.repositories.base import BaseRepository


LIKE_HEAT_BONUS = 10
VIEW_HEAT_BONUS = 1


class PetRepository(BaseRepository[Pet, None, None]):
    def __init__(self):
        super().__init__(Pet)

    def get_featured_pets(
        self,
        db: Session,
        limit: int = 8,
        sort_by: Optional[str] = "heat"
    ) -> List[Pet]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(Pet).options(joinedload(Pet.owner)).filter(Pet.is_featured == 1)
        
        if sort_by == "heat":
            query = query.order_by(desc(Pet.heat_score), desc(Pet.created_at))
        elif sort_by == "views":
            query = query.order_by(desc(Pet.views_count), desc(Pet.created_at))
        elif sort_by == "likes":
            query = query.order_by(desc(Pet.likes_count), desc(Pet.created_at))
        else:
            query = query.order_by(desc(Pet.heat_score), desc(Pet.created_at))
        
        return query.limit(limit).all()

    def get_pets(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        search: Optional[str] = None,
        sort_by: Optional[str] = "heat",
        owner_id: Optional[int] = None
    ) -> Tuple[List[Pet], int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(Pet).options(joinedload(Pet.owner))
        
        if is_featured is not None:
            query = query.filter(Pet.is_featured == is_featured)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Pet.name.ilike(search_term),
                    Pet.description.ilike(search_term)
                )
            )
        
        if owner_id is not None:
            query = query.filter(Pet.owner_id == owner_id)
        
        total = query.count()
        
        if sort_by == "heat":
            pets = query.order_by(desc(Pet.heat_score), desc(Pet.created_at)).offset(skip).limit(limit).all()
        elif sort_by == "views":
            pets = query.order_by(desc(Pet.views_count), desc(Pet.created_at)).offset(skip).limit(limit).all()
        elif sort_by == "likes":
            pets = query.order_by(desc(Pet.likes_count), desc(Pet.created_at)).offset(skip).limit(limit).all()
        else:
            pets = query.order_by(desc(Pet.heat_score), desc(Pet.created_at)).offset(skip).limit(limit).all()
        
        return pets, total

    def get_pet_by_id_with_owner(self, db: Session, pet_id: int) -> Optional[Pet]:
        from sqlalchemy.orm import joinedload
        return db.query(Pet).options(
            joinedload(Pet.owner)
        ).filter(Pet.id == pet_id).first()

    def get_user_pets(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Pet], int]:
        query = db.query(Pet).filter(Pet.owner_id == user_id)
        total = query.count()
        pets = query.order_by(desc(Pet.created_at)).offset(skip).limit(limit).all()
        return pets, total

    def check_has_viewed(
        self,
        db: Session,
        pet_id: int,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> bool:
        query = db.query(PetView).filter(PetView.pet_id == pet_id)
        
        if user_id:
            query = query.filter(PetView.user_id == user_id)
        elif session_id:
            query = query.filter(
                PetView.user_id.is_(None),
                PetView.session_id == session_id
            )
        else:
            return False
        
        return query.first() is not None

    def record_view(
        self,
        db: Session,
        pet_id: int,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> Tuple[int, int]:
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return 0, 0
        
        pet_view = PetView(
            pet_id=pet_id,
            user_id=user_id,
            session_id=session_id
        )
        db.add(pet_view)
        
        pet.views_count += 1
        pet.heat_score += VIEW_HEAT_BONUS
        
        db.commit()
        db.refresh(pet)
        
        return pet.views_count, pet.heat_score

    def increment_views(
        self,
        db: Session,
        pet_id: int,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> Tuple[int, int]:
        if self.check_has_viewed(db, pet_id, user_id, session_id):
            pet = db.query(Pet).filter(Pet.id == pet_id).first()
            if pet:
                return pet.views_count, pet.heat_score
            return 0, 0
        
        return self.record_view(db, pet_id, user_id, session_id)

    def toggle_like(
        self,
        db: Session,
        pet_id: int,
        user_id: int
    ) -> Tuple[bool, int, int]:
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            raise ValueError("宠物不存在")
        
        existing_like = db.query(PetLike).filter(
            PetLike.pet_id == pet_id,
            PetLike.user_id == user_id
        ).first()
        
        if existing_like:
            db.delete(existing_like)
            pet.likes_count = max(0, pet.likes_count - 1)
            pet.heat_score = max(0, pet.heat_score - LIKE_HEAT_BONUS)
            liked = False
        else:
            new_like = PetLike(pet_id=pet_id, user_id=user_id)
            db.add(new_like)
            pet.likes_count += 1
            pet.heat_score += LIKE_HEAT_BONUS
            liked = True
        
        db.commit()
        return liked, pet.likes_count, pet.heat_score

    def check_is_liked(
        self,
        db: Session,
        pet_id: int,
        user_id: Optional[int]
    ) -> bool:
        if not user_id:
            return False
        
        existing_like = db.query(PetLike).filter(
            PetLike.pet_id == pet_id,
            PetLike.user_id == user_id
        ).first()
        
        return existing_like is not None

    def get_comments(
        self,
        db: Session,
        pet_id: int,
        skip: int = 0,
        limit: int = 10
    ) -> Tuple[List[PetComment], int]:
        from sqlalchemy.orm import joinedload
        from app.models.user import User
        
        query = db.query(PetComment).options(
            joinedload(PetComment.user)
        ).filter(
            PetComment.pet_id == pet_id,
            PetComment.parent_id.is_(None)
        )
        
        total = query.count()
        comments = query.order_by(desc(PetComment.created_at)).offset(skip).limit(limit).all()
        
        all_comments = db.query(PetComment).options(
            joinedload(PetComment.user)
        ).filter(
            PetComment.pet_id == pet_id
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
        pet_id: int,
        user_id: int,
        content: str,
        parent_id: Optional[int] = None,
        reply_to_user_id: Optional[int] = None
    ) -> PetComment:
        from sqlalchemy.orm import joinedload
        from app.models.user import User
        
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            raise ValueError("宠物不存在")
        
        if parent_id:
            parent_comment = db.query(PetComment).filter(
                PetComment.id == parent_id
            ).first()
            if not parent_comment:
                raise ValueError("父评论不存在")
            if parent_comment.pet_id != pet_id:
                raise ValueError("父评论不属于该宠物")
        
        new_comment = PetComment(
            pet_id=pet_id,
            user_id=user_id,
            parent_id=parent_id,
            reply_to_user_id=reply_to_user_id,
            content=content
        )
        
        db.add(new_comment)
        pet.comments_count += 1
        db.commit()
        db.refresh(new_comment)
        
        comment_with_user = db.query(PetComment).options(
            joinedload(PetComment.user)
        ).filter(PetComment.id == new_comment.id).first()
        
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
        from app.models import User
        
        comment = db.query(PetComment).filter(PetComment.id == comment_id).first()
        if not comment:
            raise ValueError("评论不存在")
        
        if comment.user_id != user_id and not is_admin:
            raise ValueError("权限不足")
        
        pet = db.query(Pet).filter(Pet.id == comment.pet_id).first()
        if pet:
            pet.comments_count = max(0, pet.comments_count - 1)
        
        db.delete(comment)
        db.commit()
        return True

    def toggle_featured(self, db: Session, pet_id: int) -> Tuple[int, str]:
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            raise ValueError("宠物不存在")
        
        pet.is_featured = 1 if pet.is_featured == 0 else 0
        db.commit()
        
        return pet.is_featured, "成功更新精选状态"

    def init_heat_score(self, db: Session, pet_id: int) -> int:
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return 0
        
        pet.heat_score = (
            pet.views_count * VIEW_HEAT_BONUS +
            pet.likes_count * LIKE_HEAT_BONUS
        )
        db.commit()
        db.refresh(pet)
        
        return pet.heat_score

    def toggle_comment_like(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> dict:
        from app.models.pet import PetCommentLike
        
        comment = db.query(PetComment).filter(PetComment.id == comment_id).first()
        if not comment:
            raise ValueError("评论不存在")
        
        existing_like = db.query(PetCommentLike).filter(
            PetCommentLike.comment_id == comment_id,
            PetCommentLike.user_id == user_id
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
            new_like = PetCommentLike(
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
        from app.models.pet import PetCommentLike
        
        comment = db.query(PetComment).filter(PetComment.id == comment_id).first()
        if not comment:
            raise ValueError("评论不存在")
        
        existing_like = db.query(PetCommentLike).filter(
            PetCommentLike.comment_id == comment_id,
            PetCommentLike.user_id == user_id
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
            new_like = PetCommentLike(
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
        from app.models.pet import PetCommentLike
        
        like = db.query(PetCommentLike).filter(
            PetCommentLike.comment_id == comment_id,
            PetCommentLike.user_id == user_id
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
        pet_id: Optional[int] = None
    ) -> Tuple[List[PetComment], int]:
        from sqlalchemy.orm import joinedload
        from app.models.user import User
        from app.models.pet import Pet
        
        query = db.query(PetComment).options(
            joinedload(PetComment.user),
            joinedload(PetComment.reply_to_user)
        )
        
        if pet_id:
            query = query.filter(PetComment.pet_id == pet_id)
        
        total = query.count()
        comments = query.order_by(desc(PetComment.created_at)).offset(skip).limit(limit).all()
        
        pet_ids = {c.pet_id for c in comments}
        pets_dict = {}
        if pet_ids:
            pets = db.query(Pet).filter(Pet.id.in_(pet_ids)).all()
            pets_dict = {p.id: p for p in pets}
        
        for comment in comments:
            comment.pet = pets_dict.get(comment.pet_id)
        
        return comments, total


pet_repository = PetRepository()
