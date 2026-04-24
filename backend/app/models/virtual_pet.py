from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from app.database import Base


class VirtualPet(Base):
    __tablename__ = "virtual_pets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)
    name = Column(String(100), default="小橘猫")
    hunger = Column(Integer, default=80)
    last_feed_time = Column(DateTime, default=datetime.utcnow)
    last_update_time = Column(DateTime, default=datetime.utcnow)
    is_dead = Column(Boolean, default=False)
    died_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    pet_type = Column(String(20), default="cat")

    def get_hunger_status(self) -> str:
        if self.is_dead:
            return "dead"
        if self.hunger >= 80:
            return "full"
        elif self.hunger >= 30:
            return "normal"
        elif self.hunger > 0:
            return "hungry"
        else:
            return "dead"

    def calculate_current_hunger(self) -> int:
        if self.is_dead:
            return 0
        
        if not self.last_update_time:
            return self.hunger
        
        try:
            now = datetime.utcnow()
            minutes_passed = int((now - self.last_update_time).total_seconds() / 60)
            
            if minutes_passed <= 0:
                return self.hunger
            
            new_hunger = max(0, self.hunger - minutes_passed)
            return new_hunger
        except Exception:
            return self.hunger

    def __repr__(self):
        return f"<VirtualPet {self.name}>"
