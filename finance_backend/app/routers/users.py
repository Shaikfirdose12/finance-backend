from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from app.db.session import get_db
from app.services.user_service import create_user, list_users, update_user_role, deactivate_user
from app.core.dependencies import require_roles, get_current_user
from app.models.user import Role

router = APIRouter()

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: Role = Role.viewer

class RoleUpdate(BaseModel):
    role: Role

# Only admins can create users
@router.post("/", dependencies=[Depends(require_roles(Role.admin))])
def add_user(payload: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, payload.name, payload.email, payload.password, payload.role)

# Admins can see all users
@router.get("/", dependencies=[Depends(require_roles(Role.admin))])
def get_users(db: Session = Depends(get_db)):
    return list_users(db)

# Only admin can change roles
@router.patch("/{user_id}/role", dependencies=[Depends(require_roles(Role.admin))])
def change_role(user_id: int, payload: RoleUpdate, db: Session = Depends(get_db)):
    return update_user_role(db, user_id, payload.role)

# Only admin can deactivate
@router.delete("/{user_id}", dependencies=[Depends(require_roles(Role.admin))])
def remove_user(user_id: int, db: Session = Depends(get_db)):
    return deactivate_user(db, user_id)