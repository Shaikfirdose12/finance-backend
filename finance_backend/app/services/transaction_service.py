from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.transaction import Transaction, TransactionType
from datetime import date
from typing import Optional

def create_transaction(db: Session, data, created_by: int):
    txn = Transaction(
        amount=data.amount,
        type=data.type,
        category=data.category,
        date=data.date,
        notes=data.notes,
        created_by=created_by
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn

def get_transactions(db: Session, type=None, category=None, from_date=None, to_date=None):
    query = db.query(Transaction)
    if type:
        query = query.filter(Transaction.type == type)
    if category:
        query = query.filter(Transaction.category.ilike(f"%{category}%"))
    if from_date:
        query = query.filter(Transaction.date >= from_date)
    if to_date:
        query = query.filter(Transaction.date <= to_date)
    return query.order_by(Transaction.date.desc()).all()

def update_transaction(db: Session, txn_id: int, data):
    txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    txn.amount = data.amount
    txn.type = data.type
    txn.category = data.category
    txn.date = data.date
    txn.notes = data.notes
    db.commit()
    db.refresh(txn)
    return txn

def delete_transaction(db: Session, txn_id: int):
    txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(txn)
    db.commit()
    return {"message": "Transaction deleted"}