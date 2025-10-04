from typing import Any, List

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.crud.item import item_crud
from app.db.schemas import Item, ItemCreate # Import Pydantic schemas
from app.db.session import get_db

router = APIRouter()

@router.post("/items/", response_model=Item)
def create_item(item: ItemCreate, db: Session = Depends(get_db)) -> Any:
    # Using a fixed user_id for demo purposes
    user_id = "user_123"
    return item_crud.create_item(db=db, item=item, user_id=user_id)

@router.get("/items/{item_id}", response_model=Item)
def read_item(item_id: str, db: Session = Depends(get_db)) -> Any:
    item = item_crud.get_item(db, item_id=item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.get("/items/", response_model=List[Item])
def read_all_items(db: Session = Depends(get_db)) -> Any:
    return item_crud.get_all_items(db)

@router.put("/items/{item_id}", response_model=Item)
def update_item(item_id: str, item: ItemCreate, db: Session = Depends(get_db)) -> Any:
    db_item = item_crud.update_item(db, item_id=item_id, item=item)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item

@router.delete("/items/{item_id}", response_model=dict)
def delete_item(item_id: str, db: Session = Depends(get_db)) -> Any:
    if not item_crud.delete_item(db, item_id=item_id):
        raise HTTPException(status_code=404, detail="Item not found")
    return {"message": "Item deleted successfully"}


