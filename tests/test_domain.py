import pytest

from app.domain.result import Result
from app.domain.exceptions import (
    AppException,
    NotFoundException,
    AlreadyExistsException,
    UnauthorizedException,
    ForbiddenException,
    ValidationException,
)


class TestResult:
    def test_ok_creation(self):
        result = Result.ok("success")
        assert result.is_ok
        assert not result.is_err
        assert result.value == "success"

    def test_err_creation(self):
        error = NotFoundException("User", "1")
        result = Result.err(error)
        assert result.is_err
        assert not result.is_ok
        assert result.error == error

    def test_unwrap_success(self):
        result = Result.ok(42)
        assert result.unwrap() == 42

    def test_unwrap_error_raises(self):
        error = NotFoundException("User", "1")
        result = Result.err(error)
        with pytest.raises(NotFoundException):
            result.unwrap()

    def test_unwrap_or_success(self):
        result = Result.ok(42)
        assert result.unwrap_or(0) == 42

    def test_unwrap_or_error(self):
        error = NotFoundException("User", "1")
        result = Result.err(error)
        assert result.unwrap_or(0) == 0

    def test_map_success(self):
        result = Result.ok(5)
        mapped = result.map(lambda x: x * 2)
        assert mapped.value == 10

    def test_map_error(self):
        error = NotFoundException("User", "1")
        result = Result.err(error)
        mapped = result.map(lambda x: x * 2)
        assert mapped.is_err

    def test_value_error_on_none(self):
        result = Result.ok(None)
        with pytest.raises(ValueError, match="Value is None"):
            _ = result.value


class TestExceptions:
    def test_not_found_exception(self):
        exc = NotFoundException("User", "123")
        assert exc.message == "User with id '123' not found"
        assert exc.code == "NOT_FOUND"
        assert exc.status_code == 404

    def test_already_exists_exception(self):
        exc = AlreadyExistsException("User", "email", "test@example.com")
        assert exc.message == "User with email 'test@example.com' already exists"
        assert exc.code == "ALREADY_EXISTS"
        assert exc.status_code == 409

    def test_unauthorized_exception(self):
        exc = UnauthorizedException()
        assert exc.message == "Unauthorized"
        assert exc.code == "UNAUTHORIZED"
        assert exc.status_code == 401

    def test_forbidden_exception(self):
        exc = ForbiddenException()
        assert exc.message == "Forbidden"
        assert exc.code == "FORBIDDEN"
        assert exc.status_code == 403

    def test_validation_exception(self):
        exc = ValidationException("Invalid input", errors=[{"field": "email", "msg": "invalid"}])
        assert exc.code == "VALIDATION_ERROR"
        assert exc.status_code == 422
        assert len(exc.details["errors"]) == 1


class TestEntity:
    def test_entity_creation(self):
        from app.domain.entities.base import Entity

        entity = Entity()
        assert entity.id is not None
        assert entity.created_at is not None
        assert entity.updated_at is None
        assert entity.deleted_at is None
