from typing import Any

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.crud.user import user_crud
from app.db.schemas import User, UserCreate
from app.db.models import User as DBUser # Import the SQLAlchemy User model
from app.core.security import get_password_hash, verify_password, create_access_token
from app.db.session import get_db

router = APIRouter()

@router.post("/users/", response_model=User)
def create_user(user_in: UserCreate, db: Session = Depends(get_db)) -> Any:
    db_user = user_crud.get_user_by_email(db, email=user_in.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = get_password_hash(user_in.password)
    user_obj = DBUser(email=user_in.email, hashed_password=hashed_password) # Create DBUser object
    return user_crud.create_user(db=db, user=user_obj)

@router.post("/login/access-token")
def login_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> Any:
    user = user_crud.get_user_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    return {
        "access_token": create_access_token(data={"sub": user.email}),
        "token_type": "bearer",
    }

@router.get("/users/{user_id}", response_model=User)
def read_user(user_id: str, db: Session = Depends(get_db)) -> Any:
    user = user_crud.get_user(db, user_id=user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/users/{user_id}", response_model=User)
def update_user(user_id: str, user: User, db: Session = Depends(get_db)) -> Any:
    db_user = user_crud.update_user(db, user_id=user_id, user=user)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@router.delete("/users/{user_id}", response_model=dict)
def delete_user(user_id: str, db: Session = Depends(get_db)) -> Any:
    if not user_crud.delete_user(db, user_id=user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}


