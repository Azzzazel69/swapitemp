from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.models import Item
from app.db.schemas import ItemCreate

class CRUDItem:
    def create_item(self, db: Session, item: ItemCreate, user_id: str) -> Item:
        db_item = Item(**item.dict(), user_id=user_id)
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        return db_item

    def get_item(self, db: Session, item_id: str) -> Optional[Item]:
        return db.query(Item).filter(Item.id == item_id).first()

    def get_all_items(self, db: Session) -> List[Item]:
        return db.query(Item).all()

    def update_item(self, db: Session, item_id: str, item: ItemCreate) -> Optional[Item]:
        db_item = db.query(Item).filter(Item.id == item_id).first()
        if db_item:
            for key, value in item.dict(exclude_unset=True).items():
                setattr(db_item, key, value)
            db.commit()
            db.refresh(db_item)
        return db_item

    def delete_item(self, db: Session, item_id: str) -> bool:
        db_item = db.query(Item).filter(Item.id == item_id).first()
        if db_item:
            db.delete(db_item)
            db.commit()
            return True
        return False

item_crud = CRUDItem()


