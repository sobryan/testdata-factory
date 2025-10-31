"""Pattern-based generators using regex and templates."""

import random
import re
import string
from typing import Any, Optional

from .base import BaseGenerator


class PatternGenerator(BaseGenerator):
    """Generator for pattern-based values using format strings."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize pattern generator.

        Args:
            config: Configuration with 'pattern' key
                   Pattern can contain placeholders:
                   - {YYYY}: 4-digit year
                   - {MM}: 2-digit month
                   - {DD}: 2-digit day
                   - {HH}: 2-digit hour
                   - {random:N}: N random digits
                   - {alpha:N}: N random letters
                   - {alnum:N}: N random alphanumeric characters
                   - {sequential:N}: N-digit sequential number
            seed: Random seed for reproducibility
        """
        super().__init__(config, seed)
        self.pattern = config.get("pattern")
        if not self.pattern:
            raise ValueError("Pattern generator requires 'pattern' in config")

        if seed is not None:
            random.seed(seed)

        self.sequence_counter = config.get("sequence_start", 1)

    def generate(self) -> str:
        """Generate value matching the pattern."""
        from datetime import datetime

        result = self.pattern
        now = datetime.now()

        # Replace date/time placeholders
        result = result.replace("{YYYY}", now.strftime("%Y"))
        result = result.replace("{MM}", now.strftime("%m"))
        result = result.replace("{DD}", now.strftime("%d"))
        result = result.replace("{HH}", now.strftime("%H"))

        # Replace random placeholders
        result = re.sub(
            r"\{random:(\d+)\}",
            lambda m: "".join(random.choices(string.digits, k=int(m.group(1)))),
            result,
        )

        result = re.sub(
            r"\{alpha:(\d+)\}",
            lambda m: "".join(random.choices(string.ascii_uppercase, k=int(m.group(1)))),
            result,
        )

        result = re.sub(
            r"\{alnum:(\d+)\}",
            lambda m: "".join(
                random.choices(string.ascii_uppercase + string.digits, k=int(m.group(1)))
            ),
            result,
        )

        # Replace sequential placeholders
        def replace_sequential(match: re.Match) -> str:
            width = int(match.group(1))
            value = str(self.sequence_counter).zfill(width)
            self.sequence_counter += 1
            return value

        result = re.sub(r"\{sequential:(\d+)\}", replace_sequential, result)

        return result

    def reset(self) -> None:
        """Reset sequence counter."""
        self.sequence_counter = self.config.get("sequence_start", 1)


class EnumGenerator(BaseGenerator):
    """Generator for enum/choice values."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize enum generator.

        Args:
            config: Configuration with 'values' list and optional 'weights'
            seed: Random seed for reproducibility
        """
        super().__init__(config, seed)
        self.values = config.get("values")
        if not self.values:
            raise ValueError("Enum generator requires 'values' in config")

        self.weights = config.get("weights")
        if seed is not None:
            random.seed(seed)

    def generate(self) -> Any:
        """Generate random choice from enum values."""
        if self.weights:
            return random.choices(self.values, weights=self.weights, k=1)[0]
        return random.choice(self.values)


class RangeGenerator(BaseGenerator):
    """Generator for numeric values in a range."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize range generator.

        Args:
            config: Configuration with 'min', 'max', and optional 'type' (int/float)
            seed: Random seed for reproducibility
        """
        super().__init__(config, seed)
        self.min_value = config.get("min", 0)
        self.max_value = config.get("max", 100)
        self.value_type = config.get("type", "int")

        if seed is not None:
            random.seed(seed)

    def generate(self) -> Any:
        """Generate random value in range."""
        if self.value_type == "int":
            return random.randint(self.min_value, self.max_value)
        elif self.value_type == "float":
            return random.uniform(self.min_value, self.max_value)
        else:
            raise ValueError(f"Unsupported value type: {self.value_type}")


class RegexGenerator(BaseGenerator):
    """Generator for values matching a regex pattern."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize regex generator.

        Args:
            config: Configuration with 'regex' pattern
            seed: Random seed for reproducibility
        """
        super().__init__(config, seed)
        self.regex = config.get("regex")
        if not self.regex:
            raise ValueError("Regex generator requires 'regex' in config")

        # Note: This is a simplified implementation
        # For production, consider using a library like rstr or exrex
        if seed is not None:
            random.seed(seed)

    def generate(self) -> str:
        """
        Generate value matching regex pattern.

        Note: This is a basic implementation that handles simple patterns.
        For complex regex patterns, consider using a dedicated library.
        """
        # This is a placeholder - a real implementation would use
        # a library like rstr or exrex for proper regex-to-string generation
        raise NotImplementedError(
            "Full regex generation not implemented. Use PatternGenerator for simple patterns."
        )
