# FastAPI Production Architecture

A production-ready FastAPI application with clean architecture, proper error handling, and best practices for 2026.

## Features

- **Clean Architecture**: Domain, Application, Infrastructure, and Presentation layers
- **Modern Dependency Injection**: Using Python's `annotated` with `Depends()`
- **Error Handling**: Custom exceptions with proper HTTP status codes and error responses
- **Result Type**: Functional error handling with `Result[T]` type
- **Structured Logging**: Configurable JSON or console logging with request IDs
- **Database**: Async SQLAlchemy with proper session management
- **Validation**: Pydantic v2 with strict typing
- **Middleware**: Request ID, timing, CORS
- **Health Checks**: Liveness and readiness probes
- **Testing**: Pytest with async support and fixtures
- **Docker**: Multi-stage build with Docker Compose

## Project Structure

```
app/
├── config/           # Settings, logging
├── domain/           # Entities, repositories interfaces, exceptions, result type
├── application/     # DTOs, services (use cases), ports
├── infrastructure/  # Database, repositories implementations
├── presentation/    # API routes, middleware, exception handlers, schemas
├── di/              # Dependency injection
└── main.py          # App entrypoint

tests/               # Test files with fixtures
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload

# Run with Docker
docker-compose up --build

# Run tests
pytest
```

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health: http://localhost:8000/api/v1/health

## Environment Variables

See `.env` file for all available configuration options.

## Key Design Patterns

### Result Type
```python
from app.domain.result import Result

def get_user(id: UUID) -> Result[User]:
    user = await repo.get(id)
    if not user:
        return Result.err(NotFoundException("User", str(id)))
    return Result.ok(user)
```

### Dependency Injection
```python
from typing import Annotated
from fastapi import Depends

async def get_users(
    db: AsyncSession = Depends(get_db),
    logger: Logger = Depends(get_logger),
):
    ...
```

### Custom Exceptions
```python
from app.domain.exceptions import NotFoundException, ValidationException

raise NotFoundException("User", str(user_id))
raise ValidationException("Invalid email", errors=[...])
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app
```

## Production Deployment

```bash
# Build Docker image
docker build -t fastapi-app .

# Run production
docker-compose -f docker-compose.prod.yml up --build
```
