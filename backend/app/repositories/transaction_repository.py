from sqlalchemy.orm import Session
from app.models.transaction import Transaction

class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_for_user(self, user_id: int):
        return (self.db.query(Transaction)
                .filter(Transaction.user_id == user_id)
                .order_by(Transaction.created_at.desc()).all())

    def get_for_user(self, transaction_id: str, user_id: int):
        return (self.db.query(Transaction)
                .filter(Transaction.transaction_id == transaction_id,
                        Transaction.user_id == user_id).first())
