from typing import Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.virtual_pet import VirtualPet
from app.repositories.virtual_pet_repository import virtual_pet_repository
from app.core.logger import logger


class VirtualPetService:
    def get_pet_with_current_hunger(self, db: Session, user_id: int) -> Optional[VirtualPet]:
        pet = virtual_pet_repository.get_by_user_id(db, user_id)
        if not pet:
            return None
        
        if pet.is_dead:
            return pet
        
        try:
            current_hunger = pet.calculate_current_hunger()
            
            if current_hunger != pet.hunger:
                pet = virtual_pet_repository.update_hunger(db, pet, current_hunger)
        except Exception as e:
            logger.error(f"Error calculating hunger for pet {pet.id}: {str(e)}")
            pass
        
        return pet
    
    def adopt(self, db: Session, user_id: int, name: Optional[str] = None) -> Tuple[bool, str, Optional[VirtualPet]]:
        existing_pet = virtual_pet_repository.get_by_user_id(db, user_id)
        if existing_pet:
            try:
                if existing_pet.is_dead:
                    return False, "您的宠物已经饿死了，请重新领养", None
                return False, "您已经领养了一只宠物", None
            except Exception as e:
                logger.error(f"Error checking existing pet: {str(e)}")
                return False, "您已经领养了一只宠物", None
        
        pet = virtual_pet_repository.create(db, user_id, name)
        return True, "领养成功！", pet
    
    def feed(self, db: Session, user_id: int, amount: int = 1) -> Tuple[bool, str, int, int]:
        pet = self.get_pet_with_current_hunger(db, user_id)
        if not pet:
            return False, "您还没有领养宠物", 0, 0
        
        if pet.is_dead:
            return False, "您的宠物已经饿死了", 0, 0
        
        hunger_before = pet.hunger
        
        pet = virtual_pet_repository.feed(db, pet, amount)
        
        status_msg = self._get_feed_message(pet.hunger)
        
        return True, status_msg, hunger_before, pet.hunger
    
    def _get_feed_message(self, hunger: int) -> str:
        if hunger >= 80:
            return "宠物吃得很饱，开心地喵喵叫~"
        elif hunger >= 50:
            return "宠物吃饱了，满足地舔了舔嘴~"
        elif hunger >= 30:
            return "宠物吃了一些，看起来还想吃~"
        else:
            return "宠物饿坏了，狼吞虎咽地吃了起来！"
    
    def rename(self, db: Session, user_id: int, new_name: str) -> Tuple[bool, str]:
        pet = virtual_pet_repository.get_by_user_id(db, user_id)
        if not pet:
            return False, "您还没有领养宠物"
        
        if pet.is_dead:
            return False, "您的宠物已经饿死了"
        
        virtual_pet_repository.rename(db, pet, new_name)
        return True, f"宠物成功改名为 {new_name}！"
    
    def get_minutes_to_starve(self, pet: VirtualPet) -> Optional[int]:
        if pet.is_dead:
            return 0
        return max(0, pet.hunger)


virtual_pet_service = VirtualPetService()
