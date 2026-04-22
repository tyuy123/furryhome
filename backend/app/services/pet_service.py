from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.pet import Pet, PetLike, PetComment
from app.models.user import User
from app.repositories import pet_repository
from app.schemas.pet import PetCreate, PetUpdate, CommentCreate
from app.core.exceptions import (
    NotFoundException,
    ForbiddenException,
    BadRequestException
)


class PetService:
    def get_by_id(self, db: Session, pet_id: int) -> Optional[Pet]:
        pet = pet_repository.get(db, id=pet_id)
        if not pet:
            raise NotFoundException("宠物不存在")
        return pet

    def get_pets(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        search: Optional[str] = None
    ) -> List[Pet]:
        pets, _ = pet_repository.get_pets(
            db,
            skip=skip,
            limit=limit,
            is_featured=is_featured,
            search=search
        )
        return pets

    def get_pets_with_count(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Pet], int]:
        return pet_repository.get_pets(
            db,
            skip=skip,
            limit=limit,
            is_featured=is_featured,
            search=search
        )

    def get_featured_pets(self, db: Session, limit: int = 8) -> List[Pet]:
        return pet_repository.get_featured_pets(db, limit=limit)

    def create_pet(
        self,
        db: Session,
        pet_data: PetCreate,
        owner_id: int
    ) -> Pet:
        pet = Pet(
            name=pet_data.name,
            image_url=pet_data.image_url,
            description=pet_data.description,
            is_featured=0,
            owner_id=owner_id,
            likes_count=0,
            comments_count=0
        )
        
        db.add(pet)
        db.commit()
        db.refresh(pet)
        
        return pet

    def update_pet(
        self,
        db: Session,
        pet_id: int,
        pet_data: PetUpdate,
        current_user: User
    ) -> Pet:
        pet = self.get_by_id(db, pet_id)
        
        if pet.owner_id != current_user.id and not current_user.is_admin:
            raise ForbiddenException("权限不足")
        
        update_data = pet_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(pet, key, value)
        
        db.commit()
        db.refresh(pet)
        
        return pet

    def delete_pet(
        self,
        db: Session,
        pet_id: int,
        current_user: User
    ) -> None:
        pet = self.get_by_id(db, pet_id)
        
        if pet.owner_id != current_user.id and not current_user.is_admin:
            raise ForbiddenException("权限不足")
        
        db.delete(pet)
        db.commit()

    def like(
        self,
        db: Session,
        pet_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        pet = self.get_by_id(db, pet_id)
        
        existing_like = db.query(PetLike).filter(
            PetLike.pet_id == pet_id,
            PetLike.user_id == user_id
        ).first()
        
        if existing_like:
            return {
                "liked": True,
                "likes_count": pet.likes_count
            }
        
        new_like = PetLike(pet_id=pet_id, user_id=user_id)
        db.add(new_like)
        pet.likes_count += 1
        
        db.commit()
        
        return {
            "liked": True,
            "likes_count": pet.likes_count
        }
    
    def unlike(
        self,
        db: Session,
        pet_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        pet = self.get_by_id(db, pet_id)
        
        existing_like = db.query(PetLike).filter(
            PetLike.pet_id == pet_id,
            PetLike.user_id == user_id
        ).first()
        
        if not existing_like:
            return {
                "liked": False,
                "likes_count": pet.likes_count
            }
        
        db.delete(existing_like)
        pet.likes_count = max(0, pet.likes_count - 1)
        
        db.commit()
        
        return {
            "liked": False,
            "likes_count": pet.likes_count
        }
    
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
    
    def toggle_like(
        self,
        db: Session,
        pet_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        pet = self.get_by_id(db, pet_id)
        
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
        
        return {
            "liked": liked,
            "likes_count": pet.likes_count
        }

    def get_comments(
        self,
        db: Session,
        pet_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[PetComment]:
        self.get_by_id(db, pet_id)
        
        comments, _ = pet_repository.get_comments(
            db,
            pet_id=pet_id,
            skip=skip,
            limit=limit
        )
        return comments

    def get_comments_with_count(
        self,
        db: Session,
        pet_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[PetComment], int]:
        self.get_by_id(db, pet_id)
        
        return pet_repository.get_comments(
            db,
            pet_id=pet_id,
            skip=skip,
            limit=limit
        )

    def create_comment(
        self,
        db: Session,
        pet_id: int,
        comment_data: CommentCreate,
        user_id: int
    ) -> PetComment:
        pet = self.get_by_id(db, pet_id)
        
        return pet_repository.create_comment(
            db,
            pet_id=pet_id,
            user_id=user_id,
            content=comment_data.content
        )

    def delete_comment(
        self,
        db: Session,
        comment_id: int,
        current_user: User
    ) -> None:
        comment = db.query(PetComment).filter(PetComment.id == comment_id).first()
        if not comment:
            raise NotFoundException("评论不存在")
        
        if comment.user_id != current_user.id and not current_user.is_admin:
            raise ForbiddenException("权限不足")
        
        pet = db.query(Pet).filter(Pet.id == comment.pet_id).first()
        if pet:
            pet.comments_count = max(0, pet.comments_count - 1)
        
        db.delete(comment)
        db.commit()

    def toggle_featured(self, db: Session, pet_id: int) -> Dict[str, Any]:
        pet = self.get_by_id(db, pet_id)
        
        pet.is_featured = 1 if pet.is_featured == 0 else 0
        db.commit()
        
        return {
            "is_featured": pet.is_featured,
            "message": "成功更新精选状态"
        }


pet_service = PetService()
