"""Step-limited LLM execution with timeout and Pydantic schema validation."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from typing import TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


class AgentError(RuntimeError):
    """Raised when an optional agent exceeds a guardrail or returns invalid data."""


class GuardedAgent:
    def __init__(self, *, max_steps: int = 1, timeout_seconds: float = 10.0) -> None:
        if max_steps < 1 or timeout_seconds <= 0:
            raise ValueError("Agent step cap and timeout must be positive")
        self.max_steps = max_steps
        self.timeout_seconds = timeout_seconds
        self._steps = 0

    def run(
        self,
        operation: Callable[[], str],
        output_model: type[T],
    ) -> T:
        if self._steps >= self.max_steps:
            raise AgentError("Agent step limit exceeded")
        self._steps += 1
        executor = ThreadPoolExecutor(max_workers=1)
        future = executor.submit(operation)
        try:
            raw = future.result(timeout=self.timeout_seconds)
            return output_model.model_validate_json(raw)
        except FutureTimeout as error:
            future.cancel()
            raise AgentError("Agent request timed out") from error
        except ValidationError as error:
            raise AgentError("Agent response failed schema validation") from error
        finally:
            executor.shutdown(wait=False, cancel_futures=True)
