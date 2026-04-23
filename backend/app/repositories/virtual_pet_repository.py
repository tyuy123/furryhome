from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.virtual_pet import VirtualPet


class VirtualPetRepository:
    def get_by_user_id(self, db: Session, user_id: int) -> Optional[VirtualPet]:
        return db.query(VirtualPet).filter(VirtualPet.user_id == user_id).first()
    
    def create(self, db: Session, user_id: int, name: Optional[str] = None) -> VirtualPet:
        pet = VirtualPet(
            user_id=user_id,
            name=name or "小橘猫",
            hunger=80,
            last_feed_time=datetime.utcnow(),
            last_update_time=datetime.utcnow(),
            is_dead=False,
            pet_type="cat"
        )
        db.add(pet)
        db.commit()
        db.refresh(pet)
        return pet
    
    def update_hunger(self, db: Session, pet: VirtualPet, new_hunger: int) -> VirtualPet:
        pet.hunger = new_hunger
        pet.last_update_time = datetime.utcnow()
        
        if new_hunger <= 0 and not pet.is_dead:
            pet.is_dead = True
            pet.died_at = datetime.utcnow()
        
        db.commit()
        db.refresh(pet)
        return pet
    
    def feed(self, db: Session, pet: VirtualPet, amount: int = 1) -> VirtualPet:
        hunger_increase = amount * 20
        new_hunger = min(100, pet.hunger + hunger_increase)
        
        pet.hunger = new_hunger
        pet.last_feed_time = datetime.utcnow()
        pet.last_update_time = datetime.utcnow()
        
        db.commit()
        db.refresh(pet)
        return pet
    
    def rename(self, db: Session, pet: VirtualPet, new_name: str) -> VirtualPet:
        pet.name = new_name
        db.commit()
        db.refresh(pet)
        return pet


virtual_pet_repository = VirtualPetRepository()
