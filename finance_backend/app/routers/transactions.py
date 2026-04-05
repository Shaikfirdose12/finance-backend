from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date
from typing import Optional
from app.db.session import get_db
from app.services.transaction_service import (
    create_transaction, get_transactions, update_transaction, delete_transaction
)
from app.core.dependencies import require_roles, get_current_user
from app.models.user import Role, User
from app.models.transaction import TransactionType

router = APIRouter()

class TransactionCreate(BaseModel):
    amount: float
    type: TransactionType
    category: str
    date: date
    notes: Optional[str] = None

# Viewers and analysts can read; admins can do everything
@router.get("/")
def read_transactions(
    type: Optional[TransactionType] = None,
    category: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_transactions(db, type=type, category=category, from_date=from_date, to_date=to_date)

@router.post("/", dependencies=[Depends(require_roles(Role.admin))])
def add_transaction(payload: TransactionCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return create_transaction(db, payload, current_user.id)

@router.put("/{txn_id}", dependencies=[Depends(require_roles(Role.admin))])
def edit_transaction(txn_id: int, payload: TransactionCreate, db: Session = Depends(get_db)):
    return update_transaction(db, txn_id, payload)

@router.delete("/{txn_id}", dependencies=[Depends(require_roles(Role.admin))])
def remove_transaction(txn_id: int, db: Session = Depends(get_db)):
    return delete_transaction(db, txn_id)