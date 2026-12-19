from __future__ import annotations

import logging
import random
import time

from collections.abc import Callable
from typing import TypeVar


logger = logging.getLogger(__name__)

T = TypeVar("T")


class RetryError(Exception):
    """Все попытки выполнения действия исчерпаны."""


class RetryPolicy:

    def __init__(
        self,
        max_attempts: int,
        base_delay: float,
        max_delay: float,
        backoff_factor: float = 2.0,
        jitter: float = 0.1,
        sleep: Callable[[float], None] = time.sleep,
        retry_on: tuple[type[Exception], ...] = (Exception,),
    ) -> None:

        if max_attempts < 1:
            raise ValueError("max_attempts must be >= 1")

        if base_delay < 0:
            raise ValueError("base_delay cannot be negative")

        if max_delay < 0:
            raise ValueError("max_delay cannot be negative")

        if backoff_factor < 1:
            raise ValueError("backoff_factor must be >= 1")

        if not 0 <= jitter <= 1:
            raise ValueError("jitter must be between 0 and 1")

        if not retry_on:
            raise ValueError("retry_on cannot be empty")

        self._max_attempts = max_attempts
        self._base_delay = base_delay
        self._max_delay = max_delay
        self._backoff_factor = backoff_factor
        self._jitter = jitter
        self._sleep = sleep
        self._retry_on = retry_on

    def execute(self, fn: Callable[[], T]) -> T:
        for attempt in range(1, self._max_attempts + 1):

            try:
                return fn()

            except self._retry_on as exc:

                if attempt == self._max_attempts:
                    logger.error(
                        "Действие не удалось после %d попыток: %s",
                        self._max_attempts,
                        exc,
                    )

                    raise RetryError(
                        f"Действие не удалось после "
                        f"{self._max_attempts} попыток"
                    ) from exc

                delay = self._backoff_delay(attempt)

                logger.warning(
                    "Сбой попытки %d/%d (%s); повтор через %.2fs",
                    attempt,
                    self._max_attempts,
                    exc,
                    delay,
                )

                self._sleep(delay)

        raise RuntimeError("Unexpected retry state")

    def _backoff_delay(self, attempt: int) -> float:

        base = self._base_delay * (
            self._backoff_factor ** (attempt - 1)
        )

        jittered = base * random.uniform(
            1.0 - self._jitter,
            1.0 + self._jitter,
        )

        return min(jittered, self._max_delay)
