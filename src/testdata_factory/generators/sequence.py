"""Sequence-based generators for auto-incrementing values."""

import uuid
from typing import Any, Optional

from .base import BaseGenerator


class SequenceGenerator(BaseGenerator):
    """Generator for sequential integer values."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize sequence generator.

        Args:
            config: Configuration with 'start' and 'step' keys
            seed: Random seed (not used for sequences)
        """
        super().__init__(config, seed)
        self.start = config.get("start", 1)
        self.step = config.get("step", 1)
        self.current = self.start

    def generate(self) -> int:
        """Generate next sequential value."""
        value = self.current
        self.current += self.step
        return value

    def reset(self) -> None:
        """Reset sequence to start value."""
        self.current = self.start


class UUIDGenerator(BaseGenerator):
    """Generator for UUID values."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize UUID generator.

        Args:
            config: Configuration (supports 'version' key, default is 4)
            seed: Random seed (not applicable for UUID v4)
        """
        super().__init__(config, seed)
        self.version = config.get("version", 4)

    def generate(self) -> str:
        """Generate UUID value."""
        if self.version == 4:
            return str(uuid.uuid4())
        elif self.version == 1:
            return str(uuid.uuid1())
        else:
            raise ValueError(f"Unsupported UUID version: {self.version}")


class IncrementalDateGenerator(BaseGenerator):
    """Generator for incrementing date/datetime values."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize incremental date generator.

        Args:
            config: Configuration with 'start_date', 'increment_days' keys
            seed: Random seed (not used)
        """
        super().__init__(config, seed)
        from datetime import datetime, timedelta

        self.start_date = config.get("start_date", datetime.now())
        if isinstance(self.start_date, str):
            self.start_date = datetime.fromisoformat(self.start_date)

        self.increment_days = config.get("increment_days", 1)
        self.current_date = self.start_date

    def generate(self) -> Any:
        """Generate next date value."""
        from datetime import timedelta

        value = self.current_date
        self.current_date += timedelta(days=self.increment_days)
        return value

    def reset(self) -> None:
        """Reset to start date."""
        self.current_date = self.start_date
