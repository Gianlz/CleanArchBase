from app.domain.entities.base import Entity


class User(Entity):
    email: str
    username: str
    full_name: str
    is_active: bool = True
    is_verified: bool = False
    hashed_password: str
