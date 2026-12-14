from fastapi import HTTPException, status
from app.repositories.user_repository import UserRepository
from app.utils.security import hash_password, verify_password, create_access_token

class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    def register(self, name: str, email: str, password: str):
        if self.repository.get_by_email(email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
        return self.repository.create(name, email, hash_password(password))

    def login(self, email: str, password: str):
        user = self.repository.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
        return {"access_token": create_access_token(user.id), "token_type": "bearer", "user": user}
