from typing import Generic, TypeVar, Callable, Any

from app.domain.exceptions import AppException

T = TypeVar("T")


class Result(Generic[T]):
    def __init__(self, value: T | None = None, error: AppException | None = None):
        self._value: T | None = value
        self._error: AppException | None = error

    @property
    def is_ok(self) -> bool:
        return self._error is None

    @property
    def is_err(self) -> bool:
        return self._error is not None

    @property
    def value(self) -> T:
        if self._error:
            raise ValueError("Cannot get value from error result")
        if self._value is None:
            raise ValueError("Value is None")
        return self._value

    @property
    def error(self) -> AppException:
        if not self._error:
            raise ValueError("Cannot get error from success result")
        return self._error

    @classmethod
    def ok(cls, value: T) -> "Result[T]":
        return cls(value=value)

    @classmethod
    def err(cls, error: AppException) -> "Result[T]":
        return cls(error=error)

    def map(self, fn: Callable[[T], T]) -> "Result[T]":
        if self.is_ok and self._value is not None:
            return Result.ok(fn(self._value))
        return self

    def map_err(self, fn: Callable[[AppException], AppException]) -> "Result[T]":
        if self.is_err and self._error:
            return Result.err(fn(self._error))
        return self

    def unwrap(self) -> T:
        if self.is_err and self._error:
            raise self._error
        return self.value

    def unwrap_or(self, default: T) -> T:
        if self.is_ok:
            return self.value
        return default
