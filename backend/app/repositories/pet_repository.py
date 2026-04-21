from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from app.models.pet import Pet, PetLike, PetComment
from app.repositories.base import BaseRepository


class PetRepository(BaseRepository[Pet, None, None]):
    def __init__(self):
        super().__init__(Pet)

    def get_featured_pets(
        self,
        db: Session,
        limit: int = 8
    ) -> List[Pet]:
        return db.query(Pet).filter(
            Pet.is_featured == 1
        ).order_by(desc(Pet.created_at)).limit(limit).all()

    def get_pets(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Pet], int]:
        query = db.query(Pet)
        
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
        
        total = query.count()
        pets = query.order_by(desc(Pet.created_at)).offset(skip).limit(limit).all()
        
        return pets, total

    def get_pet_by_id_with_owner(self, db: Session, pet_id: int) -> Optional[Pet]:
        from sqlalchemy.orm import joinedload
        return db.query(Pet).options(
            joinedload(Pet.owner)
        ).filter(Pet.id == pet_id).first()

    def toggle_like(
        self,
        db: Session,
        pet_id: int,
        user_id: int
    ) -> Tuple[bool, int]:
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
            liked = False
        else:
            new_like = PetLike(pet_id=pet_id, user_id=user_id)
            db.add(new_like)
            pet.likes_count += 1
            liked = True
        
        db.commit()
        return liked, pet.likes_count

    def get_comments(
        self,
        db: Session,
        pet_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[PetComment], int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(PetComment).options(
            joinedload(PetComment.user)
        ).filter(PetComment.pet_id == pet_id)
        
        total = query.count()
        comments = query.order_by(desc(PetComment.created_at)).offset(skip).limit(limit).all()
        
        return comments, total

    def create_comment(
        self,
        db: Session,
        pet_id: int,
        user_id: int,
        content: str
    ) -> PetComment:
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            raise ValueError("宠物不存在")
        
        new_comment = PetComment(
            pet_id=pet_id,
            user_id=user_id,
            content=content
        )
        
        db.add(new_comment)
        pet.comments_count += 1
        db.commit()
        db.refresh(new_comment)
        
        return new_comment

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


pet_repository = PetRepository()
