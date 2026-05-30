"""
Base Agent — abstract class all agents inherit from.
Defines the contract every agent must satisfy.
"""
import time
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseAgent(ABC):
    """
    Abstract base class for all AMIA agents.

    Every agent must implement `process()` which takes the shared
    pipeline state dict and returns an enriched version of it.
    """

    name: str = "BaseAgent"

    def __init__(self):
        self._last_duration_ms: float = 0.0
        self._last_error: str | None = None
        self._status: str = "idle"  # idle | running | error

    @abstractmethod
    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the pipeline state and return enriched state.

        Args:
            state: Shared PipelineState dictionary

        Returns:
            Updated state dictionary with this agent's outputs added
        """
        ...

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Wrapper that times execution and tracks status."""
        self._status = "running"
        start = time.monotonic()
        try:
            result = await self.process(state)
            self._status = "idle"
            self._last_error = None
            return result
        except Exception as e:
            self._status = "error"
            self._last_error = str(e)
            # Log error into state so Explainability Agent can note it
            state.setdefault("errors", []).append({
                "agent": self.name,
                "error": str(e),
            })
            return state
        finally:
            self._last_duration_ms = (time.monotonic() - start) * 1000

    @property
    def status(self) -> str:
        return self._status

    @property
    def last_duration_ms(self) -> float:
        return self._last_duration_ms

    @property
    def last_error(self) -> str | None:
        return self._last_error
