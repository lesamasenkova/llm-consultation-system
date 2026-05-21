from app.core.exceptions import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.users import UsersRepository
from app.schemas.auth import TokenResponse
from app.schemas.user import UserPublic


class AuthUseCase:
    def __init__(self, repo: UsersRepository):
        self.repo = repo

    async def register(self, email: str, password: str) -> UserPublic:
        """Регистрация нового пользователя."""
        existing = await self.repo.get_by_email(email)
        if existing:
            raise UserAlreadyExistsError()

        hashed = hash_password(password)
        user = await self.repo.create(email=email, password_hash=hashed)
        return UserPublic.model_validate(user)

    async def login(self, email: str, password: str) -> TokenResponse:
        """Вход: проверка пароля и выдача JWT."""
        user = await self.repo.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError()

        token = create_access_token(sub=str(user.id), role=user.role)
        return TokenResponse(access_token=token)

    async def me(self, user_id: int) -> UserPublic:
        """Получение профиля по user_id из токена."""
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundError()
        return UserPublic.model_validate(user)
