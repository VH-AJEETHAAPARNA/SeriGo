"""Explicit allowlist of locally callable agent tools."""

from collections.abc import Callable


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., object]] = {}

    def register(self, name: str, function: Callable[..., object]) -> None:
        if not name or name in self._tools:
            raise ValueError(f"Tool name is empty or already registered: {name}")
        self._tools[name] = function

    def call(self, name: str, **kwargs: object) -> object:
        if name not in self._tools:
            raise ValueError(f"Tool is not allowlisted: {name}")
        return self._tools[name](**kwargs)

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._tools))
