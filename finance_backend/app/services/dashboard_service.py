from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.transaction import Transaction, TransactionType

def get_summary(db: Session):
    total_income = db.query(func.sum(Transaction.amount)).filter(Transaction.type == TransactionType.income).scalar() or 0
    total_expense = db.query(func.sum(Transaction.amount)).filter(Transaction.type == TransactionType.expense).scalar() or 0
    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expense, 2),
        "net_balance": round(total_income - total_expense, 2)
    }

def get_category_breakdown(db: Session):
    rows = db.query(Transaction.category, Transaction.type, func.sum(Transaction.amount)).group_by(Transaction.category, Transaction.type).all()
    return [{"category": r[0], "type": r[1], "total": round(r[2], 2)} for r in rows]

def get_monthly_trend(db: Session):
    rows = db.query(
        extract("year", Transaction.date).label("year"),
        extract("month", Transaction.date).label("month"),
        Transaction.type,
        func.sum(Transaction.amount)
    ).group_by("year", "month", Transaction.type).order_by("year", "month").all()
    return [{"year": int(r[0]), "month": int(r[1]), "type": r[2], "total": round(r[3], 2)} for r in rows]

def get_recent_activity(db: Session):
    rows = db.query(Transaction).order_by(Transaction.date.desc()).limit(10).all()
    return [{"id": r.id, "amount": r.amount, "type": r.type, "category": r.category, "date": str(r.date), "notes": r.notes} for r in rows]