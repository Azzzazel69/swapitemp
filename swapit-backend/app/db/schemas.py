from typing import Optional
from datetime import datetime

from pydantic import BaseModel

class UserBase(BaseModel):
    email: str
    phone_number: Optional[str] = None
    location: Optional[str] = None

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: str
    hashed_password: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ItemBase(BaseModel):
    title: str
    description: str
    category: str
    status: Optional[str] = "available"
    image_url: Optional[str] = None

class ItemCreate(ItemBase):
    pass

class Item(ItemBase):
    id: str
    user_id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


