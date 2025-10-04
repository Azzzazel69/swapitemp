from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.db.models import User
from app.db.schemas import UserCreate

class CRUDUser:
    def create_user(self, db: Session, user: User) -> User:
        user.created_at = datetime.now()
        user.updated_at = datetime.now()
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def get_user(self, db: Session, user_id: str) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def update_user(self, db: Session, user_id: str, user: User) -> Optional[User]:
        db_user = db.query(User).filter(User.id == user_id).first()
        if db_user:
            for key, value in user.dict(exclude_unset=True).items():
                setattr(db_user, key, value)
            db_user.updated_at = datetime.now() # Update updated_at on modification
            db.commit()
            db.refresh(db_user)
        return db_user

    def delete_user(self, db: Session, user_id: str) -> bool:
        db_user = db.query(User).filter(User.id == user_id).first()
        if db_user:
            db.delete(db_user)
            db.commit()
            return True
        return False

user_crud = CRUDUser()


