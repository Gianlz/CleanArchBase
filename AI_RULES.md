# AI Development Guidelines

## Project Overview

This is a **FastAPI Clean Architecture** production-grade base project.

## Architecture

```
app/
├── config/           # Settings, logging configuration
├── di/              # Dependency injection helpers
├── domain/          # Business logic layer
│   ├── entities/    # Domain models (User, etc.)
│   ├── exceptions/  # Custom exceptions (AppException hierarchy)
│   ├── repositories/ # Repository interfaces/contracts
│   └── result.py    # Result<T> type for functional error handling
├── application/     # Use cases, DTOs, ports
├── infrastructure/  # External implementations
│   └── database/   # SQLAlchemy session, repositories
└── presentation/   # API layer
    ├── api/       # Route handlers (v1/)
    ├── exceptions/ # Exception handlers
    ├── middleware/ # Request ID, timing, CORS
    └── schemas/    # Response DTOs
```

### Clean Architecture Layers (Dependency Rule)

```
┌─────────────────────────────────────┐
│     Presentation (API Routes)       │  ← Depends on
├─────────────────────────────────────┤
│     Application (Use Cases)         │  ← Depends on
├─────────────────────────────────────┤
│     Domain (Entities, Exceptions)   │  ← NO dependencies
├─────────────────────────────────────┤
│     Infrastructure (DB, Cache)      │  ← Injected into
└─────────────────────────────────────┘
```

**Key Principle**: Domain layer has NO external dependencies. Infrastructure depends on Domain interfaces.

## Technology Stack

- **Python**: 3.11+
- **Framework**: FastAPI
- **Database**: SQLAlchemy 2.0 (async)
- **Testing**: pytest + pytest-asyncio
- **Package Manager**: uv (NEVER use pip)

## Development Rules

### Package Manager (MANDATORY)

```bash
# ALWAYS use uv or uvx - NEVER pip or python3

# Install dependencies
uv sync

# Add dependency
uv add package_name

# Add dev dependency
uv add --dev package_name

# Run commands
uv run pytest
uv run uvicorn app.main:app --reload

# Run without installing
uvx pytest
uvx uvicorn app.main:app --reload
```

### Test-Driven Development (TDD)

Follow the TDD cycle:

1. **RED**: Write a failing test first
2. **GREEN**: Write minimal code to pass
3. **REFACTOR**: Improve code while keeping tests passing

```python
# Example: TDD for a user service

# 1. Write test FIRST (tests/test_services.py)
async def test_get_user_by_id():
    result = await user_service.get_by_id(user_id)
    assert result.is_ok
    assert result.value.email == "test@example.com"

# 2. Implement minimal code to pass (app/application/services/user.py)
async def get_by_id(self, user_id: UUID) -> Result[User]:
    return Result.ok(User(email="test@example.com"))  # Hardcoded first

# 3. Refactor - add real implementation
async def get_by_id(self, user_id: UUID) -> Result[User]:
    user = await self.repository.get(user_id)
    if not user:
        return Result.err(NotFoundException("User", str(user_id)))
    return Result.ok(user)
```

### Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Files | snake_case | `user_service.py`, `health_check.py` |
| Classes | PascalCase | `UserService`, `HealthRouter` |
| Functions | snake_case | `get_user_by_id`, `create_user` |
| Variables | snake_case | `user_id`, `is_active` |
| Constants | UPPER_SNAKE | `MAX_RETRY_COUNT`, `DEFAULT_PAGE_SIZE` |
| Async functions | prefix with `async_` when ambiguous | `async_get_user` |

### Error Handling

Use `Result[T]` pattern for operations that can fail:

```python
from app.domain.result import Result
from app.domain.exceptions import NotFoundException

async def get_user(user_id: UUID) -> Result[User]:
    user = await self.repository.get(user_id)
    if not user:
        return Result.err(NotFoundException("User", str(user_id)))
    return Result.ok(user)

# Usage in route handler
@router.get("/users/{user_id}")
async def get_user(user_id: UUID):
    result = await user_service.get_user(user_id)
    if result.is_err:
        raise result.error  # Automatic exception handling
    return result.value
```

### Dependency Injection

Use FastAPI's `Depends()` with type annotations:

```python
from typing import Annotated
from fastapi import Depends

async def get_users(
    db: AsyncSession = Depends(get_db),
    logger: Logger = Depends(get_logger),
    current_user: User = Depends(get_current_user),
):
    ...
```

### Database Sessions

Always use the session context manager for proper transaction handling:

```python
from app.infrastructure.database.session import db_manager

async def create_user(dto: CreateUserDTO) -> User:
    async with db_manager.session() as session:
        user = User(**dto.model_dump())
        session.add(user)
        await session.flush()
        await session.refresh(user)
        return user
    # Commit happens automatically on context exit
```

### API Route Structure

```python
from fastapi import APIRouter, Depends, status
from app.infrastructure.database.session import get_db

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("", status_code=status.HTTP_200_OK)
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    ...

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_user(
    dto: CreateUserDTO,
    db: AsyncSession = Depends(get_db),
):
    ...
```

### Health Check Endpoints

- `/health` - Public, basic status (no DB)
- `/health/live` - Public, liveness probe
- `/health/ready` - Admin only (requires `X-Admin-Token` header), readiness probe with DB check

## File Organization Rules

1. **One file per logical unit** - Don't cram multiple classes into one file
2. **Init files for packages** - Use `__init__.py` to define public exports
3. **Tests mirror app structure**:
   ```
   app/application/services/user.py
   tests/test_application/test_services/test_user.py
   ```

## Import Order

```python
# 1. Standard library
import os
from typing import Optional
from uuid import UUID

# 2. Third-party
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

# 3. Local application
from app.config.settings import settings
from app.domain.entities.user import User
from app.domain.result import Result
from app.infrastructure.database.session import get_db
```

## Testing Rules

1. **Always write tests** for new features
2. **Use fixtures** from `conftest.py`
3. **Mock external dependencies** (DB, cache, external APIs)
4. **Test both success and failure paths**
5. **Run tests before commits**: `uv run pytest`

## Code Quality

- **Type hints everywhere** - No `Any` unless necessary
- **Pydantic v2** - Use `model_config`, `Field`, validation aliases
- **Async/await** - Never block the event loop
- **Logging** - Use structured logging with context
- **Environment variables** - All config in `.env`, never hardcode

## Checklist Before Submitting

- [ ] All tests pass: `uv run pytest`
- [ ] No new lint errors: `uv run ruff check .`
- [ ] Type checking passes: `uv run mypy .`
- [ ] Application starts: `uv run uvicorn app.main:app --reload`
- [ ] API docs accessible: http://localhost:8000/docs
