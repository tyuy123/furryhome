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
        pet = pet_repository.get_pet_by_id_with_owner(db, pet_id)
        if not pet:
            raise NotFoundException("宠物不存在")
        return pet

    def get_pets(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        search: Optional[str] = None,
        sort_by: Optional[str] = "heat",
        owner_id: Optional[int] = None
    ) -> List[Pet]:
        pets, _ = pet_repository.get_pets(
            db,
            skip=skip,
            limit=limit,
            is_featured=is_featured,
            search=search,
            sort_by=sort_by,
            owner_id=owner_id
        )
        return pets

    def get_pets_with_count(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        search: Optional[str] = None,
        sort_by: Optional[str] = "heat",
        owner_id: Optional[int] = None
    ) -> Tuple[List[Pet], int]:
        return pet_repository.get_pets(
            db,
            skip=skip,
            limit=limit,
            is_featured=is_featured,
            search=search,
            sort_by=sort_by,
            owner_id=owner_id
        )

    def get_featured_pets(
        self,
        db: Session,
        limit: int = 8,
        sort_by: Optional[str] = "heat"
    ) -> List[Pet]:
        return pet_repository.get_featured_pets(db, limit=limit, sort_by=sort_by)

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
            comments_count=0,
            views_count=0,
            heat_score=0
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
        
        if pet_repository.check_is_liked(db, pet_id, user_id):
            return {
                "liked": True,
                "likes_count": pet.likes_count,
                "heat_score": pet.heat_score
            }
        
        liked, likes_count, heat_score = pet_repository.toggle_like(db, pet_id, user_id)
        
        return {
            "liked": liked,
            "likes_count": likes_count,
            "heat_score": heat_score
        }
    
    def unlike(
        self,
        db: Session,
        pet_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        pet = self.get_by_id(db, pet_id)
        
        if not pet_repository.check_is_liked(db, pet_id, user_id):
            return {
                "liked": False,
                "likes_count": pet.likes_count,
                "heat_score": pet.heat_score
            }
        
        liked, likes_count, heat_score = pet_repository.toggle_like(db, pet_id, user_id)
        
        return {
            "liked": liked,
            "likes_count": likes_count,
            "heat_score": heat_score
        }
    
    def check_is_liked(
        self,
        db: Session,
        pet_id: int,
        user_id: Optional[int]
    ) -> bool:
        return pet_repository.check_is_liked(db, pet_id, user_id)
    
    def toggle_like(
        self,
        db: Session,
        pet_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        pet = self.get_by_id(db, pet_id)
        
        liked, likes_count, heat_score = pet_repository.toggle_like(db, pet_id, user_id)
        
        return {
            "liked": liked,
            "likes_count": likes_count,
            "heat_score": heat_score
        }

    def increment_views(
        self,
        db: Session,
        pet_id: int,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> Tuple[int, int]:
        self.get_by_id(db, pet_id)
        return pet_repository.increment_views(db, pet_id, user_id=user_id, session_id=session_id)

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
    ) -> Dict[str, Any]:
        from sqlalchemy.orm import joinedload
        from app.models.user import User
        from app.models.pet import PetComment
        
        pet = self.get_by_id(db, pet_id)
        
        comment = pet_repository.create_comment(
            db,
            pet_id=pet_id,
            user_id=user_id,
            content=comment_data.content,
            parent_id=comment_data.parent_id,
            reply_to_user_id=comment_data.reply_to_user_id
        )
        
        return {
            "id": comment.id,
            "pet_id": comment.pet_id,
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
        return pet_repository.delete_comment(db, comment_id, user_id, is_admin)

    def toggle_comment_like(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        from app.core.exceptions import NotFoundException
        try:
            return pet_repository.toggle_comment_like(db, comment_id, user_id)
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
            return pet_repository.toggle_comment_dislike(db, comment_id, user_id)
        except ValueError as e:
            raise NotFoundException(str(e))

    def get_comment_like_status(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        return pet_repository.get_comment_like_status(db, comment_id, user_id)

    def get_all_comments(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        pet_id: Optional[int] = None
    ) -> Tuple[List[Any], int]:
        return pet_repository.get_all_comments(
            db,
            skip=skip,
            limit=limit,
            pet_id=pet_id
        )

    def toggle_featured(
        self,
        db: Session,
        pet_id: int
    ) -> Dict[str, Any]:
        pet = self.get_by_id(db, pet_id)
        
        is_featured, message = pet_repository.toggle_featured(db, pet_id)
        
        return {
            "is_featured": is_featured,
            "message": message
        }

    def get_user_pets_with_count(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Pet], int]:
        return pet_repository.get_user_pets(db, user_id, skip, limit)


pet_service = PetService()
