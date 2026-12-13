from app.repositories.transaction_repository import TransactionRepository

class TransactionService:
    def __init__(self, repository: TransactionRepository):
        self.repository = repository

    def list_transactions(self, user_id: int):
        return self.repository.list_for_user(user_id)

    def get_transaction(self, transaction_id: str, user_id: int):
        return self.repository.get_for_user(transaction_id, user_id)
