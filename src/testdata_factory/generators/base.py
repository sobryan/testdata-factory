"""Base generator interface."""

from abc import ABC, abstractmethod
from typing import Any, Optional


class BaseGenerator(ABC):
    """Abstract base class for value generators."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize generator.

        Args:
            config: Generator-specific configuration
            seed: Random seed for reproducibility
        """
        self.config = config
        self.seed = seed

    @abstractmethod
    def generate(self) -> Any:
        """
        Generate a single value.

        Returns:
            Generated value
        """
        pass

    def generate_batch(self, count: int) -> list[Any]:
        """
        Generate multiple values.

        Args:
            count: Number of values to generate

        Returns:
            List of generated values
        """
        return [self.generate() for _ in range(count)]

    def reset(self) -> None:
        """Reset generator state (for stateful generators like sequences)."""
        pass
